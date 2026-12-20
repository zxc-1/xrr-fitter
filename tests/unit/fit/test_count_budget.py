"""Budget ownership for direct and deep count-sensitive refits."""

from dataclasses import replace

import pytest
from tests.unit.fit.test_count_refinement import _problem, _search

from xrr_fitter.fit import count_refinement
from xrr_fitter.fit.local_search import SearchCancelled
from xrr_fitter.fit.pipeline import FitSearchRequest, extend_refinement, run_fit_search
from xrr_fitter.fit.stages import _summary
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.model.search import SearchAllocation


def test_global_count_refit_keeps_the_lineages_remaining_restart_budget():
    problem = _problem()
    search = _search(problem)
    candidate = search.candidates[0]
    evidence = replace(
        candidate.search_evidence[0],
        budget_allocations=(SearchAllocation(candidate.candidate_id, f"{candidate.candidate_id}-restart-0", 0, 26, 1),),
    )
    altered = replace(candidate, search_evidence=(evidence,))
    search = replace(search, candidates=(altered, *search.candidates[1:]))
    search = replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))
    _, refined = count_refinement.refine_count_search(problem, search)
    assert refined.candidates[0].search_evidence[-1].budget_allocations[0].max_nfev <= 25


def test_multistart_count_refit_uses_real_starts_and_never_charges_the_first_twice():
    problem = _problem()
    request = FitSearchRequest("counts", problem, strategy="local")
    first = run_fit_search(request)
    assert count_refinement.refine_count_search(problem, first) is None
    search = extend_refinement(request, first)
    with pytest.raises(SearchCancelled):
        count_refinement.refine_count_search(problem, search, cancelled=lambda: True)
    revised, after = count_refinement.refine_count_search(problem, search)
    assert tuple(s.stage for s in after.stage_summaries) == ("local", "multistart")
    assert sum(s.total_nfev for s in after.stage_summaries) == sum(c.nfev for c in after.candidates)
    assert tuple(e for s in after.stage_summaries for e in s.search_evidence) == tuple(
        e for c in after.candidates for e in c.search_evidence
    )
    for old, new in zip(search.candidates, after.candidates, strict=True):
        initial = old.search_evidence[0].budget_allocations[0]
        refit = new.search_evidence[-1].budget_allocations[0]
        assert refit.lineage_id == old.candidate_id
        assert refit.max_nfev <= initial.max_nfev - initial.nfev
        assert new.nfev == old.nfev + refit.nfev
    assert count_refinement.refine_count_search(revised, after) is None


def test_count_refit_requires_matching_parent_lineage_for_every_candidate():
    problem = _problem()
    search = _search(problem)
    candidate = search.candidates[0]
    allocation = candidate.search_evidence[0].budget_allocations[0]
    evidence = replace(candidate.search_evidence[0], budget_allocations=(replace(allocation, lineage_id="other"),))
    altered = replace(candidate, search_evidence=(evidence,))
    search = replace(search, candidates=(altered, *search.candidates[1:]))
    search = replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))
    assert count_refinement.refine_count_search(problem, search) is None


def test_count_refit_requires_the_fixed_four_candidate_contract():
    problem = _problem()
    problem = replace(problem, config=replace(problem.config, final_seed_count=3))
    base = _search(problem)
    candidates = base.candidates[:3]
    search = replace(
        base,
        candidates=candidates,
        best_index=0,
        stage_summaries=(_summary("E", candidates),),
    )
    search = replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))
    assert count_refinement.refine_count_search(problem, search) is None


def test_count_refit_records_only_new_evaluations_after_the_first_local_call():
    problem = _problem()
    search = _search(problem, unused=25)
    candidates = []
    for candidate in search.candidates:
        allocation = candidate.search_evidence[0].budget_allocations[0]
        candidates.append(
            replace(
                candidate,
                nfev=7,
                search_evidence=(
                    replace(candidate.search_evidence[0], budget_allocations=(replace(allocation, nfev=7),)),
                ),
            )
        )
    search = replace(search, candidates=tuple(candidates))
    search = replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))
    _, refined = count_refinement.refine_count_search(problem, search)
    for old, new in zip(search.candidates, refined.candidates, strict=True):
        allocation = new.search_evidence[-1].budget_allocations[0]
        assert allocation.max_nfev == 19
        assert new.nfev == old.nfev + allocation.nfev
