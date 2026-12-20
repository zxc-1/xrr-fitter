"""Bounded automatic dataset search and publication."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from functools import partial

from xrr_fitter.model.analysis import ConfidenceClass, FitResult
from xrr_fitter.model.fitting import (
    FitCheckpoint,
    FitEvaluationContext,
    FitProgress,
    FitSearchResult,
    candidate_selection_objective,
)
from xrr_fitter.model.provenance import residual_owner_sha256
from xrr_fitter.model.search import evaluation_budget_exhausted
from xrr_fitter.services.fit_strategy import effective_strategy
from xrr_fitter.services.parallel import OrderedTaskRunner

from .common import (
    AutomaticPreparedResult,
    CancellationProbe,
    PreparedDatasetFit,
    ProgressCallback,
)


def _no_winner_result(search: FitSearchResult) -> FitResult:
    return FitResult.from_search(
        search,
        confidence=ConfidenceClass.UNTRUSTED,
        uncertainty=None,
    )


def _automatic_failure_result(
    prepared: PreparedDatasetFit,
    search: FitSearchResult,
) -> AutomaticPreparedResult | None:
    if search.terminated_early:
        result = FitResult.from_incomplete_search(search)
        return AutomaticPreparedResult(prepared, result, False, result.classification_evidence[0])
    winner = search.best_candidate
    if winner is None:
        return AutomaticPreparedResult(
            prepared,
            _no_winner_result(search),
            False,
            "no valid candidate",
        )
    if not winner.valid:
        return AutomaticPreparedResult(
            prepared,
            _no_winner_result(search),
            False,
            "no valid candidate",
        )
    return None


def _automatic_reason(decision: object) -> str | None:
    if decision.passed:
        return None
    return "; ".join(decision.reasons) or "automatic quality review required"


def _completed_automatic_result(
    prepared: PreparedDatasetFit,
    fit_result: FitResult,
    decision: object,
    cancelled: CancellationProbe | None,
) -> AutomaticPreparedResult:
    if cancelled is not None and cancelled():
        raise InterruptedError("cancelled")
    return AutomaticPreparedResult(
        prepared,
        fit_result,
        decision.passed,
        _automatic_reason(decision),
    )


def _cached_residual(prepared, search, previous_result):
    if previous_result is None or previous_result.uncertainty is None:
        return None
    members = previous_result.uncertainty.member_residuals
    if len(members) != 1:
        return None
    owner = residual_owner_sha256(prepared.problem, search.best_candidate, prepared.dataset_id)
    return members[0] if members[0].owner_sha256 == owner else None


def _automatic_analysis(
    prepared: PreparedDatasetFit,
    search: FitSearchResult,
    *,
    progress: ProgressCallback | None,
    cancelled: CancellationProbe | None,
    task_runner: Callable,
    analysis_request: Callable,
    run_analysis: Callable,
    previous_result: FitResult | None = None,
    profile_names: tuple[str, ...] = (),
) -> FitResult:
    return run_analysis(
        analysis_request(
            prepared.dataset_id,
            prepared.problem,
            search,
            profile_names=profile_names,
            bootstrap_enabled=False,
            parameter_priors=prepared.updated_dataset.parameter_priors,
            residual_evidence=_cached_residual(prepared, search, previous_result),
        ),
        cancelled=cancelled,
        progress=progress,
        task_runner=task_runner,
    )


def _recovery_event(prepared, candidate, progress, cancelled, completed, total, message):
    if cancelled is not None and cancelled():
        raise InterruptedError("cancelled")
    if progress is not None:
        objective = candidate_selection_objective(candidate)
        progress(FitProgress(prepared.dataset_id, "basin-recovery", completed, total, objective, message))
        if cancelled is not None and cancelled():
            raise InterruptedError("cancelled")


def _automatic_profile_recovery(
    prepared: PreparedDatasetFit,
    search: FitSearchResult,
    *,
    progress: ProgressCallback | None,
    cancelled: CancellationProbe | None,
    checkpoint: Callable[[FitCheckpoint], None] | None,
    task_runner: Callable,
    recover_profile_basin: Callable,
    continue_profile_basin: Callable,
    continue_local_search: Callable,
) -> FitSearchResult:
    candidate = search.best_candidate
    if candidate is None or search.terminated_early:
        return search
    total = 1 + sum(v.name.endswith(".thickness_a") for v in prepared.problem.variables)
    _recovery_event(prepared, candidate, progress, cancelled, 0, total, "checking profile basins")
    if evaluation_budget_exhausted(candidate.stop_reason):
        search = continue_local_search(prepared.problem, search, cancelled=cancelled)
        candidate = search.best_candidate

    def scanning(position, count, name):
        _recovery_event(prepared, candidate, progress, cancelled, position + 1, count + 1, f"checking {name}")

    decision = recover_profile_basin(
        prepared.problem,
        candidate,
        cancelled=cancelled,
        progress=scanning,
    )
    if decision is not None:
        search = continue_profile_basin(
            prepared.problem,
            search,
            decision.unit_vector,
            parameter_name=decision.parameter_name,
            cancelled=cancelled,
            checkpoint=checkpoint,
            task_runner=task_runner,
        )
    _recovery_event(prepared, search.best_candidate, progress, cancelled, total, total, "basin recovery completed")
    return search


def _with_checkpoint(prepared, search, completed_search_checkpoint):
    if search.stage_summaries[-1].stage != "E":
        return prepared
    checkpoint = completed_search_checkpoint(prepared.problem, search)
    return replace(prepared, updated_dataset=replace(prepared.updated_dataset, checkpoint=checkpoint))


def _with_profiles(prepared, search, result, decision, analyze, assess):
    if not decision.profile_names or prepared.problem.config.skip_profiles:
        return result, decision
    profiled = analyze(prepared, search, previous_result=result, profile_names=decision.profile_names)
    return profiled, assess(prepared.problem, profiled)


def _worker_count(prepared, local_workers):
    workers = prepared.problem.config.local_workers if local_workers is None else local_workers
    if local_workers is not None and local_workers > prepared.problem.config.local_workers:
        raise ValueError("local_workers must fit within the configured worker budget")
    return workers


def fit_automatic_prepared_dataset(
    prepared: PreparedDatasetFit,
    *,
    progress: ProgressCallback | None = None,
    cancelled: CancellationProbe | None = None,
    checkpoint: Callable[[FitCheckpoint], None] | None = None,
    local_workers: int | None = None,
    fit_search_request: Callable,
    run_fit_search: Callable,
    analysis_request: Callable,
    run_analysis: Callable,
    assess_automatic_quality: Callable,
    automatic_profile_recovery: Callable,
    completed_search_checkpoint: Callable[[FitEvaluationContext, FitSearchResult], FitCheckpoint],
    count_recovery: Callable | None = None,
    task_runner_factory: Callable = OrderedTaskRunner,
) -> AutomaticPreparedResult:
    """Run the bounded automatic search, quality gates, and final report."""
    workers = _worker_count(prepared, local_workers)
    with task_runner_factory(workers) as runner:
        search = run_fit_search(
            fit_search_request(
                prepared.dataset_id,
                prepared.problem,
                prepared.updated_dataset.checkpoint,
                strategy=effective_strategy(prepared.problem.config, True),
            ),
            cancelled=cancelled,
            progress=progress,
            checkpoint=checkpoint,
            task_runner=runner.run,
        )
        failure = _automatic_failure_result(prepared, search)
        if failure is not None:
            return failure
        original_search = search
        analyze = partial(
            _automatic_analysis,
            progress=progress,
            cancelled=cancelled,
            task_runner=runner.run,
            analysis_request=analysis_request,
            run_analysis=run_analysis,
        )
        fast_result = analyze(prepared, search)
        decision = assess_automatic_quality(prepared.problem, fast_result)
        global_search = search.stage_summaries[-1].stage == "E"
        if global_search and decision.search_upgrade and not prepared.problem.config.skip_profiles:
            search = automatic_profile_recovery(
                prepared,
                search,
                progress=progress,
                cancelled=cancelled,
                checkpoint=checkpoint,
                task_runner=runner.run,
            )
        # Recovery returns the original immutable search when no new evidence was accepted.
        if search is not original_search:
            fast_result = analyze(prepared, search, previous_result=fast_result)
            decision = assess_automatic_quality(prepared.problem, fast_result)
            prepared = _with_checkpoint(prepared, search, completed_search_checkpoint)
        fast_result, decision = _with_profiles(
            prepared, search, fast_result, decision, analyze, assess_automatic_quality
        )
        if count_recovery is not None and search.stage_summaries[-1].stage in {"E", "multistart"}:
            revised = count_recovery(prepared, search, fast_result, decision.reasons, cancelled=cancelled)
            if revised is not None:
                problem, search = revised
                prepared = _with_checkpoint(replace(prepared, problem=problem), search, completed_search_checkpoint)
                fast_result = analyze(prepared, search)
                fast_result, decision = _with_profiles(
                    prepared,
                    search,
                    fast_result,
                    assess_automatic_quality(problem, fast_result),
                    analyze,
                    assess_automatic_quality,
                )
        return _completed_automatic_result(prepared, fast_result, decision, cancelled)
