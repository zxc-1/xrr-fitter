"""Screening scores are temporary and can never certify a full-grid cost."""

import pickle
from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure
from tests.unit.fit.test_full_grid_reuse import _costs, _solved, _stage_rows, _track_calls
from tests.unit.fit.test_global_solver import _population, _problem

from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit import adaptive_review, global_search, stages
from xrr_fitter.fit.candidates import CandidateStart
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.data import BeamSpec
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.physics import parratt
from xrr_fitter.services.parallel import OrderedTaskRunner


def _enabled(problem):
    return replace(problem, config=replace(problem.config, resolution_screen="grid-gh-v1"))


def _log_scan(*, masked=False):
    q = np.geomspace(0.012, 0.16, 600)
    angles = 2 * np.rad2deg(np.arcsin(q * BeamSpec("monochromatic").wavelength_a / (4 * np.pi)))
    mask = np.arange(600) % 23 != 0 if masked else np.ones(600, dtype=bool)
    y = np.random.default_rng(13).uniform(1, 100, 600)
    data = prepared_data(600, two_theta_deg=angles, intensity_raw=y, fit_mask=mask)
    inst = InstrumentSpec(footprint_mode="none", relative_sigma=0.02)
    p = compile_fit_problem(data, simple_structure(), inst, FitConfig.fast(703))
    settings = []
    for item in p.parameter_definitions:
        if item.name == "component.0.thickness_a":
            settings.append(ParameterSetting(item.name, 20.0, 18.0, 22.0))
        else:
            value = item.initial
            settings.append(ParameterSetting(item.name, value, value, value, freedom=ParameterFreedom.FIXED))
    return _enabled(compile_fit_problem(data, p.structure, inst, p.config, tuple(settings)))


@pytest.mark.parametrize("masked", [True, False])
def test_coarse_score_never_reaches_stage_a_progress_or_snapshot(monkeypatch, masked):
    problem = _log_scan(masked=masked)
    unit = encode_physical_vector(problem, {})
    precise = evaluate_vector(problem, unit)
    original = parratt.screen_grid_reflectivity
    invoked = []

    def biased(q, stack, r):
        invoked.append(r)
        return 0.25 * original(q, stack, r)

    monkeypatch.setattr(parratt, "screen_grid_reflectivity", biased)
    progress = []
    pool = (CandidateStart((), "declared-baseline"),)
    evaluated, rejected, invalid = stages._evaluate_stage_a_pool(problem, "curve", pool, progress.append, None)
    assert not rejected and not invalid
    assert invoked == [0.02]
    assert evaluated[0][1].objective != precise.objective
    assert progress[0].best_objective == precise.objective
    assert progress[0].preview_model_normalized is not None
    reviewed, evidence = adaptive_review.review_stage_a(problem, evaluated, 1, None, evaluated_problem=problem)
    assert evidence.full_review_reuses == 0 and evidence.full_review_evaluations == 1
    assert "grid-gh-v1" in evidence.reviews[0].reuse_reason
    result = reviewed[0][1]
    assert result.objective == precise.objective and result.stop_reason == "full_grid_reviewed"
    mask = problem.data.fit_mask
    np.testing.assert_array_equal(result.model_normalized[mask], precise.model_normalized[mask])
    assert invoked == [0.02]


def test_exact_source_identity_cannot_override_screened_stage_a_score(monkeypatch):
    problem = _enabled(_problem())
    rows = _stage_rows(problem)
    start, candidate = rows[1]
    rows[1] = (start, replace(candidate, objective=0.0, stop_reason="grid-gh-v1"))
    calls = _track_calls(monkeypatch)
    ranked, evidence = adaptive_review.review_stage_a(problem, rows, 3, None, evaluated_problem=problem)
    assert (0.7,) in calls
    assert min(evidence.reviews[0].full_objectives) > 0.0
    assert all(c.objective > 0 for _, c in ranked)


@pytest.mark.parametrize("workers", (1, 3))
def test_de_screen_counts_are_local_and_only_exact_scores_are_reusable(monkeypatch, workers):
    p = _log_scan(masked=True)
    population = np.linspace(0.1, 0.9, 12)[:, None]
    with OrderedTaskRunner(workers) as runner:
        solved = global_search.solve_global(
            p, population[0], population=population, seed=234, maxiter=1, task_runner=runner.run
        )
    assert solved.evaluated_problem is None
    assert solved.screen_counts == (("grid-gh-v1", solved.nfev),)
    assert solved.evaluation.objective == evaluate_vector(p, solved.unit_vector).objective
    assert pickle.loads(pickle.dumps(solved)).screen_counts == solved.screen_counts
    calls = _track_calls(monkeypatch)
    poisoned = replace(solved, evaluated_problem=p, population_energies=np.zeros(len(population)))
    starts, evidence = adaptive_review.review_single_population(p, poisoned, "E", 234, 24)
    assert evidence.full_review_reuses == 0
    assert evidence.full_review_evaluations == len(calls) == len(set(calls)) >= 8
    assert "grid-gh-v1" in evidence.reviews[0].reuse_reason
    energies = _costs(p, starts)
    assert np.all(np.diff(energies) >= 0) and min(energies) > 0
    assert min(evidence.reviews[0].full_objectives) == energies[0]


def test_expanded_review_preserves_eighth_distinct_finalist_and_diversity(monkeypatch):
    p = _enabled(_problem())
    population = np.array(
        [[0.01], [0.01], [0.02], [0.03], [0.04], [0.05], [0.06], [0.07], [0.08], [0.25], [0.5], [0.75], [1.0]]
    )
    costs = population[:, 0].copy()
    solved = _solved(p, population, costs)
    solved.screen_counts = (("grid-gh-v1", len(population)),)
    monkeypatch.setattr(adaptive_review, "single_grid_contexts", lambda problem: (p, p))

    def observed(problem, unit, **kwargs):
        return replace(evaluate_vector(problem, unit, **kwargs), objective=0.0 if unit[0] == 0.08 else float(unit[0]))

    monkeypatch.setattr(adaptive_review, "evaluate_vector", observed)
    starts, evidence = adaptive_review.review_single_population(p, solved, "B", 17, 26)
    selected = evidence.reviews[0].candidate_ids
    assert "B-population-0008" in selected and "B-population-0012" in selected
    assert starts[0][0] == 0.08
    assert evidence.full_review_reuses == 0


def test_default_exact_and_opted_in_fallback_have_same_trace_and_cache():
    p = _problem()

    def solve(problem):
        return global_search.solve_global(problem, _population()[0], population=_population(), seed=19, maxiter=1)

    baseline, trial = solve(p), solve(_enabled(p))
    assert baseline.screen_counts == ()
    assert trial.screen_counts == (("short_grid", trial.nfev),)
    assert trial.trace == baseline.trace and trial.evaluated_problem is not None
    _, evidence = adaptive_review.review_single_population(_enabled(p), trial, "B", 19, 10)
    assert evidence.full_review_evaluations == 0 and "short_grid" in evidence.reviews[0].reuse_reason


def test_screen_numerical_failure_rechecks_exact_and_does_not_hide_programming_errors(monkeypatch):
    p = _log_scan(masked=True)

    def fail(*args):
        raise FloatingPointError("unstable probe")

    monkeypatch.setattr(parratt, "screen_grid_reflectivity", fail)
    solved = global_search.solve_global(p, _population()[0], population=_population(), seed=23, maxiter=0)
    assert solved.screen_counts == (("numeric_fallback", 5),)
    np.testing.assert_array_equal(solved.population_energies, _costs(p, solved.population))

    def bug(*args):
        raise RuntimeError("bad screen state")

    monkeypatch.setattr(parratt, "screen_grid_reflectivity", bug)
    with pytest.raises(RuntimeError, match="bad screen state"):
        global_search.solve_global(p, _population()[0], population=_population(), seed=23, maxiter=0)


def test_screened_starts_do_not_spend_local_slots_on_duplicate_units():
    p = _enabled(_problem())
    population = np.array([[0.1], [0.1], [0.1], [0.1], [0.2], [0.3], [0.4]])
    solved = _solved(None, population, np.zeros(len(population)))
    solved.screen_counts = (("grid-gh-v1", 7),)
    starts, evidence = adaptive_review.review_single_population(p, solved, "E", 5, 14)
    assert len({tuple(x) for x in starts[:4]}) == 4
    assert len(evidence.reviews[0].candidate_ids) == 7
    assert evidence.full_review_evaluations == 4


def test_exact_consumers_ignore_enabled_setting_and_never_call_screen(monkeypatch):
    from xrr_fitter.evaluation import problem_log_probability
    from xrr_fitter.fit.joint_evaluation import evaluate_joint_vector
    from xrr_fitter.fit.joint_problem import compile_joint_problem
    from xrr_fitter.fit.pipeline import FitSearchRequest, run_fit_search

    p = _log_scan()
    unit = encode_physical_vector(p, {})
    reference = evaluate_vector(p, unit)
    joint = compile_joint_problem(("left", "right"), (p, p), ())
    monkeypatch.setattr(parratt, "screen_grid_reflectivity", lambda *_: pytest.fail("unexpected screen"))
    assert evaluate_joint_vector(joint, np.tile(unit, 2)).objective == pytest.approx(reference.objective)
    assert np.isfinite(problem_log_probability(p, unit))
    local = run_fit_search(FitSearchRequest("curve", p, strategy="local"))
    assert all(s.stage == "local" for s in local.stage_summaries)
    for candidate in local.candidates:
        exact = evaluate_vector(p, candidate.unit_vector)
        np.testing.assert_array_equal(candidate.model_normalized, exact.model_normalized)


def _screened_stages(result):
    return {
        stage.stage
        for stage in result.stage_summaries
        for search in stage.search_evidence
        for review in search.reviews
        if "screened" in (review.reuse_reason or "")
    }


def test_screened_global_search_roundtrips_review_evidence_and_exact_curves():
    from tests.unit.fit.test_resume import _assert_equivalent_results

    from xrr_fitter.fit.pipeline import FitSearchRequest, run_fit_search
    from xrr_fitter.io.codec_results import _checkpoint_from_dict, _checkpoint_to_dict
    from xrr_fitter.model.fitting import SearchBudget

    base = _log_scan(masked=True)
    p = replace(base, config=replace(base.config, budget=SearchBudget(0, 0, 4, 1, 1), local_workers=1))
    checkpoints = []
    fresh = run_fit_search(FitSearchRequest("curve", p, strategy="global"), checkpoint=checkpoints.append)
    assert _screened_stages(fresh) == {"A", "B", "E"}
    for cand in fresh.candidates:
        exact = evaluate_vector(p, cand.unit_vector)
        np.testing.assert_array_equal(cand.model_normalized, exact.model_normalized)
        assert cand.objective == exact.objective
    saved = next(x for x in checkpoints if x.stage == "D")
    restored = _checkpoint_from_dict(_checkpoint_to_dict(saved))
    resumed = run_fit_search(FitSearchRequest("curve", p, restored, strategy="global"))
    _assert_equivalent_results(fresh, resumed)


def test_ineligible_masked_de_keeps_exact_fit_only_physics(monkeypatch):
    from xrr_fitter.fit import objective
    from xrr_fitter.physics import reflectivity

    p = _log_scan(masked=True)
    angles = p.data.two_theta_deg.copy()
    angles[9] *= 1.0001
    p = replace(p, data=replace(p.data, two_theta_deg=angles))
    calls = []
    precise = reflectivity._single_wavelength

    def record(theta, *args):
        calls.append(len(theta))
        return precise(theta, *args)

    monkeypatch.setattr(reflectivity, "_single_wavelength", record)
    unit = encode_physical_vector(p, {})
    result, reason = objective.evaluate_screen_trial(p, unit, fit_only=True)
    assert reason == "irregular_grid"
    assert calls == [np.count_nonzero(p.data.fit_mask)]
    assert result.objective == evaluate_vector(p, unit, fit_only=True).objective
