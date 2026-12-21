"""Search intent and finite transitions between full-grid search stages."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from math import isfinite

from xrr_fitter.model.fitting import FitConfig, FitProgress, candidate_selection_objective
from xrr_fitter.model.progress import search_terminated_early
from xrr_fitter.model.search import RefinementDecision, refinement_action
from xrr_fitter.services.strategy_comparison import unresolved_multistart


@dataclass(frozen=True, slots=True)
class RefinementAssessment:
    reason: str
    raw_reasons: tuple[str, ...]


def effective_strategy(config: FitConfig, automatic: bool) -> str:
    return config.effective_strategy(automatic)


def next_action(strategy: str, stage: str, reason: str) -> str:
    if reason in {"needs_support", "retryable"}:
        if strategy == "local":
            return "ask"
        if strategy != "smart":
            return "review"
    return refinement_action(stage, (reason,))


def _primary(result):
    return result[0] if isinstance(result, tuple) else result


def _prefer_earlier(first, global_search, problem, compare_results, *, raw_reasons=(), score_joint_starts=None):
    previous, current = _primary(first), _primary(global_search)
    # An interrupted global run owns its incomplete evidence and checkpoint.
    if search_terminated_early(current.skipped_stages) or previous.best_candidate is None:
        return False
    if current.best_candidate is None:
        return True
    if compare_results is None:
        earlier = candidate_selection_objective(previous.best_candidate)
        later = candidate_selection_objective(current.best_candidate)
    else:
        earlier, later = compare_results(problem, first, global_search)
    if not isfinite(earlier):
        return False
    return earlier <= later or (
        "distinct_equivalent_clusters" in raw_reasons
        and unresolved_multistart(problem, first, earlier, later, score_joint_starts)
    )


def _record_assessment(request, results, stage, assessments, progress):
    reasons = tuple(item.reason for item in assessments)
    if progress is None:
        return refinement_action(stage, reasons)
    summary = _primary(results).stage_summaries[-1]
    members = request.problem.dataset_ids if isinstance(results, tuple) else (request.dataset_id,)
    raw = tuple(item.raw_reasons for item in assessments)
    decision = RefinementDecision(stage, members, reasons, summary.search_evidence, raw)
    message = (
        f"{stage}: {', '.join(reasons)} -> {decision.action}; "
        f"nfev={decision.optimizer_nfev}/{decision.optimizer_nfev_limit}, remaining={decision.remaining_nfev}"
    )
    progress(
        FitProgress(
            members[0] if len(members) == 1 else None,
            "search-decision",
            1,
            1,
            summary.best_objective,
            message,
            decision=decision,
        )
    )
    return decision.action


def joint_search_with_strategy(
    request,
    *,
    stages,
    assess,
    run,
    compare_results: Callable[[object, object, object], tuple[float, float]],
    score_joint_starts: Callable,
    checkpoint=None,
    **options,
):
    """Keep each member attached to the same joint winner, including on regression."""
    for results in stages:
        if not request.problem.global_variables:
            return results
        stage = results[0].stage_summaries[-1].stage
        assessments = assess(request.problem, results, cancelled=options.get("cancelled"))
        action = _record_assessment(request, results, stage, assessments, options.get("progress"))
        if action not in {"multistart", "global"}:
            return results
    deep = run(request, checkpoint=checkpoint, **options)
    raw_reasons = tuple(reason for assessment in assessments for reason in assessment.raw_reasons)
    if not _prefer_earlier(
        results, deep, request.problem, compare_results, raw_reasons=raw_reasons, score_joint_starts=score_joint_starts
    ):
        return deep
    if checkpoint is not None:
        checkpoint((None,) * len(results))
    return results


def search_with_strategy(
    request,
    *,
    run,
    extend,
    assess,
    compare_results: Callable[[object, object, object], tuple[float, float]] | None = None,
    checkpoint=None,
    **options,
):
    """Assess only completed solves. Global resume never reselects a local start."""
    if request.strategy != "smart":
        return run(request, checkpoint=checkpoint, **options)
    global_request = replace(request, strategy="global")
    if request.resume_checkpoint is not None:
        return run(global_request, checkpoint=checkpoint, **options)
    local = replace(request, strategy="local")
    search = run(local, **options)
    if not request.problem.variables:
        return search
    assessment = assess(request, search, **options)
    if _record_assessment(request, search, "local", (assessment,), options.get("progress")) != "multistart":
        return search
    search = extend(local, search, **options)
    assessment = assess(request, search, **options)
    if _record_assessment(request, search, "multistart", (assessment,), options.get("progress")) != "global":
        return search
    deep = run(global_request, checkpoint=checkpoint, **options)
    if not _prefer_earlier(search, deep, request.problem, compare_results, raw_reasons=assessment.raw_reasons):
        return deep
    if checkpoint is not None:
        checkpoint(None)
    return search


def run_local_multistart_once(request, *, run, extend, cancelled=None, progress=None, task_runner=None):
    """Run one local refinement and its bounded multistart cross-check.

    This is a one-off operation: it does not assess for or launch global search,
    and it does not create a saved strategy or checkpoint.
    """
    local = replace(request, strategy="local")
    options = {"cancelled": cancelled, "progress": progress, "task_runner": task_runner}
    search = run(local, **options)
    if not request.problem.variables:
        return search
    return extend(local, search, **options)
