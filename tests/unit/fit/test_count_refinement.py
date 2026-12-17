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


def _instrument_problem(name):
    from xrr_fitter.fit.problem import compile_fit_problem
    from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting

    p = _problem()
    settings = tuple(
        ParameterSetting(d.name, d.initial, d.lower, d.upper, ParameterFreedom.from_locked(d.locked and d.name != name))
        for d in p.parameter_definitions
    )
    return compile_fit_problem(p.data, p.structure, p.instrument, p.config, settings)


@pytest.mark.parametrize("width", [0.0, 0.015])
def test_count_refit_distinguishes_zero_width_from_a_stationary_maximum(width):
    from xrr_fitter.evaluation import encode_physical_vector, values_by_name

    name = "instrument.relative_sigma"
    problem = _instrument_problem(name)
    truth = encode_physical_vector(problem, {"instrument.scale": 0.5, name: width})
    model = evaluate_model(problem, truth).model_normalized
    counts = np.rint(1e12 * model)
    data = replace(problem.data, normalization=1e12, intensity_raw=counts, intensity_normalized=counts / 1e12)
    p = replace(problem, data=data)
    before = _search(p, unused=50)
    revised, after = count_refinement.refine_count_search(p, before)
    for old, new in zip(before.candidates, after.candidates, strict=True):
        assert values_by_name(revised, old.unit_vector)[name] == 0.0
        assert values_by_name(revised, new.unit_vector)[name] == pytest.approx(width, abs=1e-5)
        (allocation,) = new.search_evidence[-1].budget_allocations
        assert 0 < new.nfev - old.nfev == allocation.nfev <= allocation.max_nfev <= 50


def test_count_retry_switches_solver_at_zero_background_only(monkeypatch):
    from xrr_fitter.fit import automatic

    methods = []
    original = automatic.solve_local

    def capture(*args, **kwargs):
        methods.append(kwargs.get("method", "trf"))
        return original(*args, **kwargs)

    monkeypatch.setattr(automatic, "solve_local", capture)
    for problem in (_problem(), _instrument_problem("instrument.background")):
        base = _search(problem)
        candidates = tuple(replace(c, stop_reason="max_nfev") for c in base.candidates)
        search = replace(base, candidates=candidates, stage_summaries=(_summary("E", candidates),))
        search = replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))
        result = automatic.continue_local_search(problem, search)
        assert result.best_candidate.objective <= search.best_candidate.objective
    assert methods == ["trf", "dogbox"]


@pytest.mark.parametrize("width", [0.002, 0.03])
def test_count_width_probe_challenges_premature_interior_stops_within_budget(monkeypatch, width):
    from xrr_fitter.evaluation import encode_physical_vector
    from xrr_fitter.fit.local_search import LocalSearchResult

    name = "instrument.relative_sigma"
    p = _instrument_problem(name)
    truth = encode_physical_vector(p, {name: 0.01, "instrument.scale": 0.5})
    counts = np.rint(1e12 * evaluate_model(p, truth).model_normalized)
    data = replace(p.data, normalization=1e12, intensity_raw=counts, intensity_normalized=counts / 1e12)
    p = count_refinement.count_precision_problem(replace(p, data=data))
    start = encode_physical_vector(p, {name: width, "instrument.scale": 0.5})
    point = evaluate_model(p, start)
    stopped = LocalSearchResult(start, point, "xtol", 3)
    original = count_refinement.solve_local
    budgets = []

    def solve(*args, **kwargs):
        budgets.append(kwargs["max_nfev"])
        return stopped if len(budgets) == 1 else original(*args, **kwargs)

    monkeypatch.setattr(count_refinement, "solve_local", solve)
    result = count_refinement._solve_count(p, start, 40, None)
    assert result.evaluation.objective < point.objective
    assert budgets == [40, 35]
    assert 5 < result.nfev <= 40


def test_resolution_probe_polls_cancellation_after_last_evaluation(monkeypatch):
    from xrr_fitter.fit.local_search import LocalSearchResult

    p = _instrument_problem("instrument.relative_sigma")
    start = scale_candidate(p).unit_vector
    original = count_refinement.evaluate_vector
    stopped = LocalSearchResult(start, original(p, start), "xtol", 3)
    monkeypatch.setattr(count_refinement, "solve_local", lambda *_args, **_kwargs: stopped)
    seen = []

    def record(problem, unit):
        seen.append(unit)
        return replace(original(problem, unit), objective=stopped.evaluation.objective + 1.0)

    monkeypatch.setattr(count_refinement, "evaluate_vector", record)
    with pytest.raises(SearchCancelled):
        count_refinement._solve_count(p, start, 40, lambda: bool(seen))


def test_width_check_cannot_exceed_the_last_evaluation(monkeypatch):
    p = _instrument_problem("instrument.relative_sigma")
    start = scale_candidate(p).unit_vector
    monkeypatch.setattr(count_refinement, "evaluate_vector", lambda *_: pytest.fail("unexpected probe"))
    result = count_refinement._solve_count(p, start, 1, None)
    assert result.nfev == 1
    assert result.stop_reason.endswith("max_nfev")
