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


@pytest.mark.parametrize("roughness", [0.0, 1.8, 4.7])
def test_count_refit_can_resolve_backing_roughness_from_a_zero_start(roughness):
    from xrr_fitter.evaluation import encode_physical_vector, values_by_name

    name = "backing.roughness_a"
    problem = _instrument_problem(name)
    truth = encode_physical_vector(problem, {"instrument.scale": 0.5, name: roughness})
    counts = np.rint(1e12 * evaluate_model(problem, truth).model_normalized)
    data = replace(problem.data, normalization=1e12, intensity_raw=counts, intensity_normalized=counts / 1e12)
    revised = count_refinement.count_precision_problem(replace(problem, data=data))
    start = encode_physical_vector(problem, {"instrument.scale": 0.5, name: 0.0})
    result = count_refinement._solve_count(revised, start, 50, None)
    assert 0 < result.nfev <= 50
    assert values_by_name(revised, result.unit_vector)[name] == pytest.approx(roughness, abs=0.01)
    assert result.evaluation.objective <= evaluate_model(revised, start).objective


@pytest.mark.parametrize("initial", [0.0, 1e-9, 0.1])
def test_count_refit_separates_a_nearly_flat_width_from_a_narrow_background(initial):
    from xrr_fitter.evaluation import encode_physical_vector, values_by_name
    from xrr_fitter.fit.problem import compile_fit_problem
    from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting

    base = _problem()
    name = "backing.roughness_a"
    values = {
        name: 3.6,
        "instrument.scale": 0.5,
        "instrument.background": 1e-7,
        "instrument.relative_sigma": 0.004,
        "component.0.roughness_a": 2.5,
    }
    settings = tuple(
        ParameterSetting(d.name, d.initial, d.lower, d.upper, ParameterFreedom.from_locked(d.name not in values))
        for d in base.parameter_definitions
    )
    p = compile_fit_problem(base.data, base.structure, base.instrument, base.config, settings)
    truth = encode_physical_vector(p, values)
    counts = np.rint(1e12 * evaluate_model(p, truth).model_normalized)
    data = replace(p.data, normalization=1e12, intensity_raw=counts, intensity_normalized=counts / 1e12)
    problem = count_refinement.count_precision_problem(replace(p, data=data))
    start = encode_physical_vector(problem, dict(zip(values, (initial, 0.49, 0.0, 0.003, 2.8), strict=True)))
    result = count_refinement._solve_count(problem, start, 50, None)
    assert result.nfev <= 50 and "max_nfev" not in result.stop_reason
    found = values_by_name(problem, result.unit_vector)
    for key, value in values.items():
        assert found[key] == pytest.approx(value, rel=1e-4)


@pytest.mark.parametrize("precision", [5, 7])
def test_count_refit_handles_a_moving_cap_and_near_zero_background(tmp_path, precision):
    from tests.support.default_import_recovery import DEVELOPMENT_CASES, Acquisition, default_count_project

    from xrr_fitter.services.fitting import prepare_dataset_fit

    case = next(item for item in DEVELOPMENT_CASES if item.identifier == "B1")
    project = default_count_project(tmp_path, (case,), Acquisition(data_seed=19, incident_counts=1e6))
    problem = prepare_dataset_fit(project, project.datasets[0].dataset_id, project.fit_config.master_seed).problem
    revised = count_refinement.count_precision_problem(problem)
    # Rounded regional fit at the oxide-dependent roughness cap. Small changes
    # in the start reverse which coordinate system stalls at the active bound.
    start = np.round(
        [
            0.3043492,
            0.7701771,
            0.1468231,
            0.4977040,
            0.7463052,
            0.1552972,
            0.5319555,
            0.5417322,
            1.0,
            0.3364879,
            0.5006570,
            0.0,
            0.0383596,
            0.0,
        ],
        precision,
    )
    start[11] = 4.3e-7
    result = count_refinement._solve_count(revised, start, 80, None)
    assert result.nfev <= 80
    assert "max_nfev" not in result.stop_reason
    assert result.evaluation.valid and result.evaluation.objective < 0.02306


@pytest.mark.parametrize("second_better", [True, False])
def test_count_refit_accounts_for_both_coordinates_and_keeps_the_better_point(monkeypatch, second_better):
    from xrr_fitter.fit.local_search import LocalSearchResult
    from xrr_fitter.model.search import evaluation_budget_exhausted

    p = _instrument_problem("backing.roughness_a")
    start = scale_candidate(p).unit_vector.copy()
    start[0] = np.nextafter(1.0, 0.0)
    evaluation = evaluate_model(p, start)
    calls = []

    def solve(problem, unit, **kwargs):
        np.testing.assert_array_equal(unit, start)
        calls.append((kwargs["max_nfev"], kwargs.get("scaled_widths", ())))
        if len(calls) == 1:
            return LocalSearchResult(unit * 0.9, evaluation, "max_nfev", kwargs["max_nfev"])
        value = evaluation.objective * (0.9 if second_better else 1.1)
        return LocalSearchResult(unit * 0.8, replace(evaluation, objective=value), "ftol", 5)

    monkeypatch.setattr(count_refinement, "solve_local", solve)
    result = count_refinement._solve_count(p, start, 41, None)
    assert len(calls) == 2 and calls[0][1] and not calls[1][1]
    assert calls[0][0] + calls[1][0] == 41
    assert result.nfev == calls[0][0] + 5
    assert evaluation_budget_exhausted(result.stop_reason) == (not second_better)
    np.testing.assert_array_equal(result.unit_vector, start * (0.8 if second_better else 0.9))


@pytest.mark.parametrize("seed", [7831002, 7831029, 7831143, 9041228, 9041398, 9041272, 9041337])
def test_count_widths_can_escape_stalled_faces_within_the_original_budget(tmp_path, seed):
    from tests.support.default_import_metrics import reported_problem, truth_evaluation
    from tests.support.default_import_recovery import DEVELOPMENT_CASES, Acquisition, default_count_project

    from xrr_fitter.evaluation import encode_physical_vector
    from xrr_fitter.model.search import evaluation_budget_exhausted

    case = next(item for item in DEVELOPMENT_CASES if item.identifier == "Z1")
    acquisition = Acquisition(data_seed=seed, incident_counts=1e6, master_seed=725091)
    project = default_count_project(tmp_path, (case,), acquisition)
    problem = count_refinement.count_precision_problem(reported_problem(project, project.datasets[0]))
    start = encode_physical_vector(
        problem,
        {
            "component.0.thickness_a": 147.0,
            "component.0.density_scale": 0.97,
            "component.0.roughness_a": 4.5,
            "component.1.thickness_a": 14.0,
            "component.1.roughness_a": 3.5,
            "backing.roughness_a": 2.5,
            "instrument.background": 2e-7,
            "instrument.relative_sigma": 0.005,
            "instrument.scale": 1.0,
            "instrument.footprint_spill_angle_deg": 0.0,
            "instrument.angle_offset_deg": 0.001,
        },
    )
    maximum = problem.config.budget.local_min_nfev
    result = count_refinement._solve_count(problem, start, maximum, None)
    assert result.nfev <= maximum
    assert not evaluation_budget_exhausted(result.stop_reason)
    assert result.evaluation.valid
    assert result.evaluation.objective <= truth_evaluation(problem, case, acquisition)["objective"]


@pytest.mark.parametrize("improved", [True, False])
def test_new_cap_retry_compares_to_first_fit_and_accounts_for_every_step(monkeypatch, improved):
    from xrr_fitter.fit.local_search import LocalSearchResult

    problem = _instrument_problem("backing.roughness_a")
    start = scale_candidate(problem).unit_vector
    evaluation = evaluate_model(problem, start)
    hit = start.copy()
    hit[0] = 1.0
    calls = []

    def solve(problem, unit, **kwargs):
        calls.append((kwargs["max_nfev"], kwargs["method"]))
        if len(calls) == 1:
            return LocalSearchResult(hit, evaluation, "xtol", 3)
        np.testing.assert_array_equal(unit, start)
        score = evaluation.objective * (0.9 if improved else 1.1)
        return LocalSearchResult(start, replace(evaluation, objective=score), "ftol", 4)

    monkeypatch.setattr(count_refinement, "solve_local", solve)
    result = count_refinement._solve_count(problem, start, 40, None)
    assert [method for _, method in calls] == ["dogbox", "trf"]
    assert result.nfev == 7
    assert calls[1][0] <= 40 - 3
    np.testing.assert_array_equal(result.unit_vector, start if improved else hit)
    assert ("rejected" in result.stop_reason) is not improved


def test_new_cap_does_not_displace_a_better_width_probe(monkeypatch):
    from xrr_fitter.fit.local_search import LocalSearchResult

    problem = _instrument_problem("backing.roughness_a")
    start = scale_candidate(problem).unit_vector
    evaluation = evaluate_model(problem, start)
    hit = start.copy()
    hit[0] = 1.0
    probe = start * 0.9
    calls = []

    def solve(problem, unit, **kwargs):
        calls.append(kwargs["method"])
        if len(calls) == 1:
            return LocalSearchResult(hit, evaluation, "xtol", 3)
        if kwargs["method"] == "trf":
            return LocalSearchResult(start, replace(evaluation, objective=0.9 * evaluation.objective), "ftol", 4)
        return LocalSearchResult(probe, replace(evaluation, objective=0.5 * evaluation.objective), "ftol", 5)

    monkeypatch.setattr(count_refinement, "solve_local", solve)
    monkeypatch.setattr(count_refinement, "_width_probes", lambda _, u: (probe,) if np.array_equal(u, hit) else ())
    monkeypatch.setattr(
        count_refinement, "evaluate_vector", lambda *_: replace(evaluation, objective=0.8 * evaluation.objective)
    )
    result = count_refinement._solve_count(problem, start, 40, None)
    np.testing.assert_array_equal(result.unit_vector, probe)
    assert result.nfev == 9


def test_unspent_work_confirms_the_better_unfinished_solution(monkeypatch):
    from xrr_fitter.fit.local_search import LocalSearchResult

    problem = _instrument_problem("backing.roughness_a")
    start = scale_candidate(problem).unit_vector
    evaluation = evaluate_model(problem, start)
    calls = []

    def solve(problem, unit, **kwargs):
        calls.append(kwargs["max_nfev"])
        if len(calls) == 1:
            return LocalSearchResult(start * 0.9, evaluation, "max_nfev", calls[0])
        if len(calls) == 2:
            return LocalSearchResult(start, replace(evaluation, objective=2 * evaluation.objective), "ftol", 3)
        np.testing.assert_array_equal(unit, start * 0.9)
        return LocalSearchResult(unit, evaluation, "xtol", 2)

    monkeypatch.setattr(count_refinement, "solve_local", solve)
    result = count_refinement._solve_count(problem, start, 40, None)
    assert calls == [20, 6, 17]
    assert result.stop_reason.endswith("xtol")
    assert result.nfev == 25
