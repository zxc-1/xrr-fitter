"""Only exact, same-search work may replace a full-grid forward evaluation."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.fit.test_global_solver import _problem
from tests.unit.fit.test_joint_pipeline import _joint_problem

from xrr_fitter.fit import adaptive_review, joint_evaluation
from xrr_fitter.fit.candidates import CandidateStart, candidate_from_evaluation
from xrr_fitter.fit.local_search import SearchCancelled
from xrr_fitter.fit.objective import evaluate_vector


def _solved(source, population, energies):
    return SimpleNamespace(
        population=population,
        population_energies=energies,
        evaluated_problem=source,
        trace=(0.0,) * (2 * len(population)),
        nfev=2 * len(population),
        stop_reason="budget_exhausted",
    )


def _track_calls(monkeypatch, *, joint=False):
    module, name = (joint_evaluation, "evaluate_joint_vector") if joint else (adaptive_review, "evaluate_vector")
    original = getattr(module, name)
    calls = []

    def observed(problem, unit, **kwargs):
        calls.append(tuple(unit))
        return original(problem, unit, **kwargs)

    monkeypatch.setattr(module, name, observed)
    return calls


def _costs(problem, population):
    return np.asarray([evaluate_vector(problem, row, fit_only=True).objective for row in population])


def test_only_verified_costs_are_reused() -> None:
    units = [(0.1,), (0.1,), (0.2,)]
    costs = [2.0, 2.0, np.inf]
    assert adaptive_review.verified_cost_map(units, costs, equivalent=False) == {}
    assert adaptive_review.verified_cost_map(units, costs, equivalent=True) == {(0.1,): 2.0}


def test_verified_population_saves_104_calls_and_preserves_exact_ranking(monkeypatch) -> None:
    problem = _problem()
    population = np.linspace(0.0, 1.0, 104)[:, None]
    energies = _costs(problem, population)
    calls = _track_calls(monkeypatch)
    solved = _solved(None, population, energies)
    reference, baseline = adaptive_review.review_single_population(problem, solved, "E", 17, 208)
    assert len(calls) == baseline.full_review_evaluations == 104
    calls.clear()
    # Stage contexts can be compiled separately from the same full observations.
    solved.evaluated_problem = replace(problem)
    starts, evidence = adaptive_review.review_single_population(problem, solved, "E", 17, 208)
    assert calls == []
    assert evidence.full_review_evaluations == evidence.grid_review_evaluations == 0
    assert evidence.full_review_reuses == 104
    assert evidence.optimizer_nfev == baseline.optimizer_nfev == 208
    assert evidence.reviews[0].full_objectives == baseline.reviews[0].full_objectives == tuple(energies)
    np.testing.assert_array_equal(starts, reference)


def test_invalid_physical_energy_needs_one_exact_check_per_distinct_miss(monkeypatch) -> None:
    problem = _problem()
    population = np.array([[0.2], [0.5], [0.2], [0.5]])
    energies = _costs(problem, population)
    solved = _solved(problem, population, np.where(population[:, 0] == 0.5, np.inf, energies))
    calls = _track_calls(monkeypatch)
    starts, evidence = adaptive_review.review_single_population(problem, solved, "B", 17, 8)
    (review,) = evidence.reviews
    assert calls == [(0.5,)]
    assert review.reuse_reason == "invalid_energy"
    assert len(review.candidate_ids) == 4 and review.full_reuses == review.full_evaluations == 1
    assert review.full_objectives == tuple(energies)
    np.testing.assert_array_equal(starts, population[np.argsort(energies, kind="stable")])


@pytest.mark.parametrize("energies", [[1.0], [np.nan, 1.0], [-np.inf, 1.0], [-1.0, 1.0], [1.0, 1.0000000000000002]])
def test_verified_cost_map_rejects_misalignment_invalid_values_and_exact_conflicts(energies) -> None:
    with pytest.raises(ValueError):
        adaptive_review.verified_cost_map([(0.2,), (0.2,)], energies, equivalent=True)


@pytest.mark.parametrize("row", [[-0.01], [1.01], [np.inf], [np.nan], [0.3, 0.2]])
def test_invalid_population_rejected_before_reuse_or_forward_call(monkeypatch, row) -> None:
    problem = _problem()
    calls = _track_calls(monkeypatch)
    with pytest.raises(ValueError, match="unit|population"):
        adaptive_review.review_single_population(problem, _solved(problem, [row], [1.0]), "B", 17, 2)
    assert not calls


def test_complete_cache_still_polls_inside_review() -> None:
    problem = _problem()
    population = np.linspace(0.0, 1.0, 12)[:, None]
    solved = _solved(problem, population, _costs(problem, population))
    polls = iter([False] * 5 + [True])
    with pytest.raises(SearchCancelled):
        adaptive_review.review_single_population(problem, solved, "B", 17, 24, cancelled=lambda: next(polls))


def _changed_lock(problem):
    definitions = tuple(
        replace(d, initial=1.1, lower=1.1, upper=1.1) if d.name == "instrument.scale" else d
        for d in problem.parameter_definitions
    )
    return replace(problem, parameter_definitions=definitions)


@pytest.mark.parametrize(
    "other",
    [
        lambda p: replace(p, data=replace(p.data, source_row_groups=p.data.source_row_groups[::-1])),
        lambda p: replace(p, data=replace(p.data, intensity_normalized=p.data.intensity_normalized[::-1])),
        lambda p: replace(p, data=replace(p.data, fit_mask=p.data.fit_mask[::-1])),
        lambda p: replace(p, weights=p.weights * 1.001),
        lambda p: replace(p, sampling_multipliers=p.sampling_multipliers * 1.001),
        lambda p: replace(p, objective_point_count=p.objective_point_count + 1),
        lambda p: replace(p, scale_prior_center=2.0),
        lambda p: replace(p, config=replace(p.config, objective_name="approximate")),
        lambda p: replace(p, config=replace(p.config, objective_version="other")),
        lambda p: replace(p, config=replace(p.config, c_decades=0.01)),
        lambda p: replace(p, instrument=replace(p.instrument, resolution_domain="theta")),
        lambda p: replace(p, structure=replace(p.structure, backing_roughness_a=1.0)),
        _changed_lock,
    ],
)
def test_equal_grid_size_does_not_prove_equivalence(monkeypatch, other) -> None:
    base = _problem()
    mask = np.arange(len(base.data.fit_mask)) != 0
    problem = replace(base, data=replace(base.data, fit_mask=mask), objective_point_count=int(mask.sum()))
    population = np.array([[0.5], [0.7]])
    calls = _track_calls(monkeypatch)
    solved = _solved(other(problem), population, [0.0, 0.0])
    _starts, evidence = adaptive_review.review_single_population(problem, solved, "B", 17, 4)
    assert len(calls) == evidence.full_review_evaluations == 2
    assert evidence.reviews[0].full_objectives == tuple(_costs(problem, population))
    assert evidence.reviews[0].reuse_reason == "context_mismatch"


@pytest.mark.parametrize("joint", [False, True])
@pytest.mark.parametrize("missing", ["source", "energies"])
def test_missing_proof_or_energies_evaluates_each_distinct_row_once(monkeypatch, joint, missing) -> None:
    problem = _joint_problem() if joint else _problem()
    population = np.array([[0.5], [0.7], [0.5]])
    calls = _track_calls(monkeypatch, joint=joint)
    solved = _solved(None if missing == "source" else problem, population, None if missing == "energies" else [0.0] * 3)
    review = adaptive_review.review_joint_population if joint else adaptive_review.review_single_population
    _starts, evidence = review(problem, solved, "B", 17, 6)
    assert calls == [(0.5,), (0.7,)]
    assert evidence.full_review_evaluations == 2 and evidence.grid_review_evaluations == 0
    assert evidence.reviews[0].reuse_reason == f"missing_{missing}"
    assert min(evidence.reviews[0].full_objectives) > 0


def test_single_level_downsampled_problem_is_not_a_full_grid(monkeypatch) -> None:
    from tests.unit.fit.test_stage_search import _problem as stage_problem

    (coarse, _full) = adaptive_review.single_grid_contexts(stage_problem(size=160))
    population = np.full((1, len(coarse.variables)), 0.5)
    calls = _track_calls(monkeypatch)
    solved = _solved(coarse, population, [0.0])
    _starts, evidence = adaptive_review.review_single_population(coarse, solved, "B", 17, 2)
    assert len(calls) == evidence.full_review_evaluations == 1
    assert evidence.reviews[0].reuse_reason == "coarse_grid"


@pytest.mark.parametrize("change", ["none", "weights", "scatter", "members", "sharing", "order"])
def test_joint_costs_require_every_member_and_mapping_even_with_same_fingerprint(monkeypatch, change) -> None:
    problem = _joint_problem()
    first, second = problem.problems
    (variable,) = problem.global_variables
    source = {
        "none": replace(problem, problems=(replace(first), replace(second))),
        "weights": replace(problem, problems=(first, replace(second, weights=second.weights * 2.0))),
        "scatter": replace(problem, scatter_maps=((0,), (-1,))),
        "members": replace(problem, global_variables=(replace(variable, members=variable.members[::-1]),)),
        "sharing": replace(problem, sharing_rules=()),
        "order": replace(problem, dataset_ids=problem.dataset_ids[::-1]),
    }[change]
    population = np.array([[0.2], [0.6]])
    energies = [joint_evaluation.evaluate_joint_vector(problem, row, fit_only=True).objective for row in population]
    solved = _solved(source, population, energies if change == "none" else [0.0, 0.0])
    calls = _track_calls(monkeypatch, joint=True)
    starts, evidence = adaptive_review.review_joint_population(problem, solved, "E", 17, 4)
    hits = 2 if change == "none" else 0
    assert len(calls) == evidence.full_review_evaluations == 2 - hits
    assert evidence.full_review_reuses == hits
    assert evidence.reviews[0].full_objectives == tuple(energies)
    np.testing.assert_array_equal(starts[0], population[np.argmin(energies)])


def _stage_rows(problem):
    rows = []
    for index, unit in enumerate(np.array([[0.3], [0.7], [0.3]])):
        result = evaluate_vector(problem, unit)
        start = CandidateStart(tuple((p.name, p.value) for p in result.parameters), f"start-{index}")
        candidate = candidate_from_evaluation(problem, unit, result, f"A-{index}", -1, "evaluated", 1)
        rows.append((start, candidate))
    return rows


@pytest.mark.parametrize("incomplete", [False, True])
def test_stage_a_reuses_complete_candidates_only_and_retains_duplicate_ids(monkeypatch, incomplete) -> None:
    problem = _problem()
    rows = _stage_rows(problem)
    reference, _ = adaptive_review.review_stage_a(problem, rows, 3, None)
    if incomplete:
        start, candidate = rows[1]
        rows[1] = start, replace(candidate, expanded_stack=None)
    calls = _track_calls(monkeypatch)
    actual, evidence = adaptive_review.review_stage_a(problem, rows, 3, None, evaluated_problem=problem)
    assert calls == ([(0.7,)] if incomplete else [])
    assert evidence.grid_review_evaluations == 3 and evidence.full_review_evaluations == len(calls)
    assert evidence.full_review_reuses == 2 - len(calls)
    for (start, candidate), (old_start, old) in zip(actual, reference, strict=True):
        assert (start, candidate.candidate_id, candidate.objective) == (old_start, old.candidate_id, old.objective)
        assert candidate.stop_reason == "full_grid_reviewed" and candidate.expanded_stack is not None
        np.testing.assert_array_equal(candidate.model_normalized, old.model_normalized)
        np.testing.assert_array_equal(candidate.residuals, old.residuals)


def test_stage_a_masked_source_curve_cannot_replace_fit_only_snapshot(monkeypatch) -> None:
    base = _problem()
    mask = np.arange(len(base.data.fit_mask)) != 0
    problem = replace(base, data=replace(base.data, fit_mask=mask), objective_point_count=int(mask.sum()))
    rows = _stage_rows(problem)
    assert np.isfinite(rows[0][1].model_normalized[0])
    calls = _track_calls(monkeypatch)
    actual, evidence = adaptive_review.review_stage_a(problem, rows, 3, None, evaluated_problem=problem)
    assert len(calls) == evidence.full_review_evaluations == 2
    assert evidence.reviews[0].reuse_reason == "fit_only_mask"
    assert all(np.isnan(candidate.model_normalized[0]) for _, candidate in actual)
