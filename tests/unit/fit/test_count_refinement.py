"""A count-sensitive refit owns consistent candidates, weights and work records."""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.analysis.covariance_cases import scale_candidate, scale_problem

from xrr_fitter.evaluation import evaluate_model
from xrr_fitter.fit import count_refinement
from xrr_fitter.fit.local_search import SearchCancelled
from xrr_fitter.fit.stages import _summary
from xrr_fitter.model.fitting import FitSearchResult
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.model.search import SearchAllocation, SearchEvidence


def _problem():
    base = scale_problem("poisson")
    data = replace(base.data, intensity_sigma_raw=None, intensity_sigma_normalized=None)
    return replace(base, data=data, config=replace(base.config, noise_model="robust_log"))


def _search(problem, unused=25, *, local=True):
    def candidate(i, value):
        name = f"E-{i}"
        item = scale_candidate(problem, scale=value, candidate_id=name)
        allocation = SearchAllocation(name, f"{name}-local-0" if local else name, int(local), 1 + unused, 1)
        evidence = SearchEvidence(name, i, (), (allocation,), item.stop_reason)
        return replace(item, nfev=1, seed_index=i, search_evidence=(evidence,))

    candidates = tuple(candidate(i, value) for i, value in enumerate((0.48, 0.49, 0.51, 0.52)))
    search = FitSearchResult(
        problem.parameter_definitions,
        candidates,
        int(np.argmin([c.objective for c in candidates])),
        (),
        (1, 2, 3, 4),
        (_summary("E", candidates),),
        problem.region_labels,
        problem.weights,
    )
    return replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))


def test_count_refinement_preserves_independent_starts_and_rebuilds_evidence():
    problem = _problem()
    before = _search(problem)
    revised, after = count_refinement.refine_count_search(problem, before)
    assert revised.config == problem.config
    assert not np.array_equal(before.region_weights, after.region_weights)
    np.testing.assert_array_equal(revised.weights, after.region_weights)
    assert np.linalg.norm(revised.weights) == pytest.approx(np.linalg.norm(problem.weights))
    assert after.provenance_sha256 == fit_search_provenance_sha256(revised, after)
    assert after.stage_summaries[-1] == _summary("E", after.candidates)
    for old, new in zip(before.candidates, after.candidates, strict=True):
        _assert_refined(revised, old, new)


def _assert_refined(revised, old, new):
    assert (new.candidate_id, new.seed_index) == (old.candidate_id, old.seed_index)
    assert old.search_evidence == new.search_evidence[:-1]
    assert new.objective == pytest.approx(evaluate_model(revised, new.unit_vector).objective)
    assert 1 < new.nfev <= 26
    assert new.search_evidence[-1].budget_allocations[0].max_nfev <= 25


def test_count_refinement_requires_remaining_work_and_checks_cancellation():
    problem = _problem()
    assert count_refinement.refine_count_search(problem, _search(problem, unused=0)) is None
    with pytest.raises(SearchCancelled):
        count_refinement.refine_count_search(problem, _search(problem), cancelled=lambda: True)


def test_count_refinement_rejects_stale_source_evidence():
    problem = _problem()
    with pytest.raises(ValueError, match="provenance"):
        count_refinement.refine_count_search(problem, replace(_search(problem), provenance_sha256="a" * 64))


@pytest.mark.parametrize("case", ["sigma", "fractional", "merged", "normalization"])
def test_count_weights_reject_incompatible_observations(case):
    problem = _problem()
    data = problem.data
    changes = {
        "sigma": dict(intensity_sigma_raw=np.ones_like(data.intensity_raw)),
        "fractional": dict(intensity_raw=data.intensity_raw + 0.5),
        "merged": dict(source_row_groups=((0, 1), *data.source_row_groups[1:])),
        "normalization": dict(normalization=2.0 * data.normalization),
    }
    with pytest.raises(ValueError, match="count"):
        count_refinement.count_precision_problem(replace(problem, data=replace(data, **changes[case])))


def test_a_local_refit_cannot_spend_unused_global_evaluations():
    problem = _problem()
    search = _search(problem, local=False)
    assert count_refinement.refine_count_search(problem, search) is None


def test_count_weights_are_idempotent_even_without_a_saved_checkpoint():
    first = count_refinement.count_precision_problem(_problem())
    second = count_refinement.count_precision_problem(first)
    np.testing.assert_array_equal(second.weights, first.weights)


def test_count_refit_cannot_spend_one_allocation_twice():
    problem = _problem()
    row = _search(problem).candidates[0]
    duplicate = replace(row, search_evidence=row.search_evidence * 2)
    assert count_refinement._unused(duplicate) == count_refinement._unused(row)
