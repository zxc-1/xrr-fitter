"""Physical and budget regressions for count refinements near zero and moving caps."""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.analysis.covariance_cases import scale_candidate
from tests.unit.fit.test_count_refinement import _instrument_problem

from xrr_fitter.evaluation import evaluate_model
from xrr_fitter.fit import count_refinement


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
