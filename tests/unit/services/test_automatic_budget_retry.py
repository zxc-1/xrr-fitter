"""Automatic recovery resumes a budget-limited Stage-E local fit once."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import dataset_project
from tests.unit.analysis.covariance_cases import scale_candidate, scale_problem

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.analysis.report import AnalysisRequest, run_analysis
from xrr_fitter.fit import automatic
from xrr_fitter.fit.local_budget import optimizer_evidence
from xrr_fitter.fit.local_search import LocalSearchResult, solve_local
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.model.fitting import FitSearchResult, FitStageSummary
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.services import fitting
from xrr_fitter.services.fitting_phases.common import PreparedDatasetFit


def _prepared(limit):
    problem = scale_problem()
    budget = replace(problem.config.budget, local_min_nfev=limit)
    problem = replace(problem, config=replace(problem.config, budget=budget))
    dataset = replace(dataset_project("curve"), structure=problem.structure, instrument=problem.instrument)
    return PreparedDatasetFit("curve", 0, dataset, problem)


def _budget_limited_candidate(problem, historical_message):
    baseline = scale_candidate(problem, scale=0.493)
    solved = solve_local(problem, baseline.unit_vector, max_nfev=1)
    assert solved.stop_reason == "max_nfev"
    evidence = optimizer_evidence(baseline.candidate_id, 101, "E-0-local", 1, solved, 0)
    stop = "The maximum number of function evaluations is exceeded." if historical_message else solved.stop_reason
    return replace(
        baseline,
        objective=solved.evaluation.objective,
        ranking_objective=solved.evaluation.objective + 0.002,
        nfev=solved.nfev,
        stop_reason=stop,
        search_evidence=(evidence,),
    )


def _search(problem, *, historical_message=False):
    winner = _budget_limited_candidate(problem, historical_message)
    archived = scale_candidate(problem, scale=0.49, candidate_id="B-0")
    other = scale_candidate(problem, scale=0.52, candidate_id="E-1")
    search = FitSearchResult(
        problem.parameter_definitions,
        (archived, winner, other),
        1,
        ("Stage C skipped by user.",),
        (90, 91, 101, 102),
        (
            FitStageSummary("B", (archived.candidate_id,), archived.objective, archived.nfev, (archived.stop_reason,)),
            FitStageSummary(
                "E",
                (winner.candidate_id, other.candidate_id),
                winner.objective,
                winner.nfev + other.nfev,
                (winner.stop_reason, other.stop_reason),
                winner.search_evidence,
            ),
        ),
        problem.region_labels,
        problem.weights,
        skipped_stages=("C",),
    )
    return replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))


def _recover(prepared, search):
    return fitting._automatic_profile_recovery(
        prepared, search, progress=None, cancelled=None, checkpoint=None, task_runner=None
    )


def test_automatic_retry_reports_start_and_completion_without_changing_solution():
    prepared = _prepared(20)
    search = _search(prepared.problem)
    events = []
    recovered = fitting._automatic_profile_recovery(
        prepared, search, progress=events.append, cancelled=None, checkpoint=None, task_runner=None
    )

    assert [(e.dataset_id, e.stage, e.completed, e.total) for e in events] == [
        ("curve", "basin-recovery", 0, 1),
        ("curve", "basin-recovery", 1, 1),
    ]
    assert events[-1].best_objective < events[0].best_objective
    assert recovered.provenance_sha256 == _recover(prepared, search).provenance_sha256


def test_cancel_at_automatic_recovery_start_prevents_retry(monkeypatch):
    prepared = _prepared(20)
    search = _search(prepared.problem)
    events = []

    def unexpected(*_args, **_kwargs):
        pytest.fail("started a cancelled retry")

    monkeypatch.setattr(fitting, "continue_local_search", unexpected)
    with pytest.raises(InterruptedError, match="cancelled"):
        fitting._automatic_profile_recovery(
            prepared, search, progress=events.append, cancelled=lambda: bool(events), checkpoint=None, task_runner=None
        )
    assert [event.completed for event in events] == [0]


def _assert_preserved_lineage(problem, original, recovered):
    baseline, winner = original.best_candidate, recovered.best_candidate
    assert recovered.candidates[0] is original.candidates[0]
    assert recovered.candidates[2] is original.candidates[2]
    assert (winner.candidate_id, winner.seed_index) == (baseline.candidate_id, baseline.seed_index)
    assert winner.ranking_objective - winner.objective == pytest.approx(0.002)
    assert recovered.stage_summaries[0] is original.stage_summaries[0]
    assert recovered.warnings == original.warnings
    assert recovered.skipped_stages == original.skipped_stages
    assert recovered.child_seeds == original.child_seeds
    assert recovered.provenance_sha256 == fit_search_provenance_sha256(problem, recovered)


def _assert_retry_work(original, recovered, limit):
    baseline, winner = original.best_candidate, recovered.best_candidate
    stage = recovered.stage_summaries[-1]
    assert stage.best_objective == winner.objective
    assert stage.candidate_ids == original.stage_summaries[-1].candidate_ids
    assert stage.stop_reasons == (winner.stop_reason, original.candidates[2].stop_reason)
    assert winner.search_evidence[:-1] == baseline.search_evidence
    assert stage.search_evidence == winner.search_evidence
    (allocation,) = winner.search_evidence[-1].budget_allocations
    assert allocation.lineage_id == winner.candidate_id
    assert allocation.round_index == 1
    assert allocation.max_nfev == limit
    assert (winner.nfev, stage.total_nfev) == (
        baseline.nfev + allocation.nfev,
        original.stage_summaries[-1].total_nfev + allocation.nfev,
    )


@pytest.mark.parametrize("historical_message", [False, True])
def test_automatic_budget_retry_converges_without_thickness_profile(historical_message):
    prepared = _prepared(20)
    problem = prepared.problem
    assert tuple(variable.name for variable in problem.variables) == ("instrument.scale",)
    search = _search(problem, historical_message=historical_message)
    recovered = _recover(prepared, search)
    improvement = search.best_candidate.objective - recovered.best_candidate.objective
    assert 0.0 < improvement < problem.config.confidence.equivalent_cost_floor
    assert "termination condition is satisfied" in recovered.best_candidate.stop_reason
    _assert_preserved_lineage(problem, search, recovered)
    _assert_retry_work(search, recovered, limit=20)


def test_automatic_budget_retry_runs_once_and_keeps_exhausted_result_for_review(monkeypatch):
    prepared = _prepared(1)
    original = _search(prepared.problem)
    limits = []

    def record(problem, start, *, max_nfev, **kwargs):
        limits.append(max_nfev)
        return solve_local(problem, start, max_nfev=max_nfev, **kwargs)

    monkeypatch.setattr(automatic, "solve_local", record)
    monkeypatch.setattr(fitting, "run_fit_search", lambda *_args, **_kwargs: original)
    outcome = fitting.fit_automatic_prepared_dataset(prepared)
    assert limits == [1]
    assert outcome.passed is False
    assert "optimizer evaluation budget exhausted" in outcome.reason
    assert outcome.fit_result.best_candidate.nfev == original.best_candidate.nfev + 1


def test_resumed_budget_retries_have_distinct_allocation_ids() -> None:
    problem = _prepared(1).problem
    search = _search(problem)
    first = automatic.continue_local_search(problem, search)
    second = automatic.continue_local_search(problem, first)
    allocations = tuple(
        allocation for evidence in second.best_candidate.search_evidence for allocation in evidence.budget_allocations
    )
    assert tuple(item.round_index for item in allocations) == (0, 1, 2)
    assert len({item.candidate_id for item in allocations}) == 3


def test_automatic_budget_retry_keeps_existing_basin_recovery_available(monkeypatch):
    prepared = _prepared(1)
    original = _search(prepared.problem)
    calls = []

    def recover_basin(_problem, candidate, **_kwargs):
        calls.append(("detect_basin", candidate.nfev))
        return SimpleNamespace(unit_vector=candidate.unit_vector, parameter_name="component.0.thickness_a")

    def continue_basin(_problem, search, _unit, **_kwargs):
        calls.append(("continue_basin", search.best_candidate.nfev))
        return search

    monkeypatch.setattr(fitting, "recover_profile_basin", recover_basin)
    monkeypatch.setattr(fitting, "continue_profile_basin", continue_basin)
    search = _recover(prepared, original)
    assert calls == [("detect_basin", 2), ("continue_basin", 2)]
    assert search.best_candidate.stop_reason == "budget_retry:max_nfev"


def test_automatic_budget_retry_does_not_replace_baseline_with_a_worse_trial(monkeypatch):
    prepared = _prepared(20)
    problem = prepared.problem
    search = _search(problem)
    worse = scale_candidate(problem, scale=0.8)
    trial = LocalSearchResult(worse.unit_vector, evaluate_vector(problem, worse.unit_vector), "converged", 1)
    monkeypatch.setattr(automatic, "solve_local", lambda *_args, **_kwargs: trial)
    recovered = _recover(prepared, search)
    baseline, winner = search.best_candidate, recovered.best_candidate
    np.testing.assert_array_equal(winner.unit_vector, baseline.unit_vector)
    assert winner.objective == baseline.objective
    result = run_analysis(
        AnalysisRequest(prepared.dataset_id, problem, recovered, profile_names=(), bootstrap_enabled=False)
    )
    decision = assess_automatic_quality(problem, result)
    assert "optimizer evaluation budget exhausted" in decision.reasons
    _assert_preserved_lineage(problem, search, recovered)
    _assert_retry_work(search, recovered, limit=20)
