"""Search intent and finite transitions between full-grid search stages."""

from dataclasses import replace

from xrr_fitter.model.fitting import FitConfig, candidate_selection_objective


def effective_strategy(config: FitConfig, automatic: bool) -> str:
    return config.effective_strategy(automatic)


def _terminal_action(reason: str) -> str | None:
    if reason in {"cancelled", "skipped"}:
        return reason
    if reason in {"invalid_input", "analysis_error"}:
        return "fail"
    if reason in {"preview_only", "review_only", "budget_exhausted"}:
        return "review"
    if reason == "accepted":
        return "finish"
    return None


def next_action(strategy: str, stage: str, reason: str) -> str:
    if action := _terminal_action(reason):
        return action
    if reason not in {"needs_support", "retryable"}:
        raise ValueError(f"unclassified reason: {reason}")
    if strategy == "local":
        return "ask"
    if strategy == "smart":
        return {"local": "multistart", "multistart": "global"}.get(stage, "review")
    return "review"


def _prefer_earlier(first, global_search):
    if global_search.skipped_stages or first.best_candidate is None:
        return False
    other = global_search.best_candidate
    return other is None or candidate_selection_objective(first.best_candidate) < candidate_selection_objective(other)


def _needs_joint_search(reasons, stage):
    if set(reasons) & {"budget_exhausted", "invalid_input", "analysis_error", "cancelled", "skipped"}:
        return False
    target = "multistart" if stage == "local" else "global"
    return any(next_action("smart", stage, reason) == target for reason in reasons)


def joint_search_with_strategy(request, *, stages, assess, run, checkpoint=None, **options):
    """Keep each member attached to the same joint winner, including on regression."""
    for results in stages:
        if not request.problem.global_variables:
            return results
        stage = results[0].stage_summaries[-1].stage
        reasons = assess(request.problem, results, cancelled=options.get("cancelled"))
        if not _needs_joint_search(reasons, stage):
            return results
    deep = run(request, checkpoint=checkpoint, **options)
    if not _prefer_earlier(results[0], deep[0]):
        return deep
    if checkpoint is not None:
        checkpoint((None,) * len(results))
    return results


def search_with_strategy(request, *, run, extend, assess, checkpoint=None, **options):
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
    reason = assess(request, search, **options)
    if next_action("smart", "local", reason) != "multistart":
        return search
    search = extend(local, search, **options)
    reason = assess(request, search, **options)
    if next_action("smart", "multistart", reason) != "global":
        return search
    deep = run(global_request, checkpoint=checkpoint, **options)
    if not _prefer_earlier(search, deep):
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
