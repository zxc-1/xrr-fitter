"""Project the fit's request, observed work and published evidence onto CLI rows.

The request owns the runnable scope before automatic statuses change. Only
the returned row owns its execution, including optional replay membership and
history. A dataset's last valid result can belong to an earlier invocation.
"""

from __future__ import annotations

import xrr_fitter.api as api
from xrr_fitter.cli import exit_codes, progress


def frozen_automatic_batch(project: api.XrrProject) -> str | None:
    """Read the requested batch before a successful fit consumes the restart."""
    restart = project.refinement_restart
    return restart.import_batch_id if restart is not None and restart.automatic else None


def _scope(project, automatic):
    if not automatic:
        return [dataset.dataset_id for dataset in project.datasets]
    batch_id = frozen_automatic_batch(project)
    runnable = {api.AutomaticStatus.PENDING, api.AutomaticStatus.REFINING, api.AutomaticStatus.REVIEW}
    return [
        dataset.dataset_id
        for dataset in project.datasets
        if dataset.automation.role is not api.AutomaticRole.MANUAL
        and dataset.automation.status in runnable
        and (batch_id is None or dataset.automation.import_batch_id == batch_id)
    ]


def _legacy_batch(project, automatic):
    if automatic:
        return "legacy-auto"
    return "legacy-joint" if project.batch_mode == "joint" else "independent"


def search_context(project, automatic, strategy=None, batch=None):
    config = project.fit_config
    batch = batch or config.batch_fit_mode
    automatic = automatic or batch == "auto-joint"
    intent = strategy or (config.automatic_strategy if automatic else config.manual_strategy)
    if not any((intent, batch, config.strategy_defaults)):
        return {}
    return {
        "strategy": intent or config.effective_strategy(automatic),
        "batch_fit_mode": batch or _legacy_batch(project, automatic),
        "preview": config.skip_profiles,
        "automatic": automatic,
        "scope": _scope(project, automatic),
    }


def _manual_status(item, preview):
    if item.residual_review_reasons:
        return "review"
    if preview:
        return "preview"
    return "review" if exit_codes.confidence_exit_code(item.fit_result.confidence) else "manual"


def _status(result, item, dataset, preview):
    if result.cancelled:
        return "cancelled"
    if item.fit_result.best_candidate is None:
        return "failed"
    if result.mode != "automatic":
        return _manual_status(item, preview)
    state = dataset.automation.status
    if preview and state is api.AutomaticStatus.PASSED:
        return "preview"
    return state.value


def _reasons(result, item, dataset):
    fitted = item.fit_result
    reasons = [*fitted.classification_evidence, *item.residual_review_reasons]
    if fitted.best_candidate is None:
        reasons.extend(fitted.warning_messages)
    if result.mode == "automatic" and dataset.automation.reason:
        reasons.extend(dataset.automation.reason.split("; "))
    return list(dict.fromkeys(reasons))


def _frozen_fields(fitted: api.FitResult):
    execution = fitted.execution
    if execution is None:
        return {}
    fields = {
        "strategy": execution.strategy,
        "batch_fit_mode": execution.batch_fit_mode,
        "automatic": execution.automatic,
        "executed_stages": list(execution.executed_stages),
        "declared_sources": dict(execution.declared_sources),
        "declared_initials": {definition.name: definition.initial for definition in fitted.parameter_definitions},
    }
    if execution.replay is not None:
        fields["members"] = list(execution.replay.members)
        fields["member_roles"] = dict(zip(execution.replay.members, execution.replay.roles, strict=True))
    if execution.history_id is not None:
        fields["history_id"] = execution.history_id
        fields["history_initials"] = dict(execution.history_initials)
    if execution.history_alternatives:
        fields["history_alternatives"] = [
            {"history_id": key, "initials": dict(values)} for key, values in execution.history_alternatives
        ]
    if execution.decisions:
        fields["decisions"] = [d.summary() for d in execution.decisions]
    return fields


def _rejected_candidates(detail: str):
    # The service currently publishes rejection details only as warning text.
    # A miss can mean an empty library and adoption can accompany rejections.
    if detail.startswith("首片 "):
        detail = detail.partition("，")[2]
    if not detail.startswith(("采用历史 ", "历史候选", "历史未命中")):
        return ()
    return [part for part in detail.split("; ") if part and not part.startswith(("历史未命中", "采用历史 "))]


def _joint_rejection(message: str) -> bool:
    return message.startswith("联合历史候选未改善") or (message.startswith("联合历史 ") and " 不适用：" in message)


def _rejections(warnings, dataset_id):
    prefix = f"{dataset_id}: "
    owned = []
    joint = []
    for message in warnings:
        if message.startswith(prefix):
            owned.extend(_rejected_candidates(message.removeprefix(prefix)))
        elif _joint_rejection(message):
            joint.append(message)
    fields = {}
    if owned:
        fields["history_rejections"] = owned
    if joint:
        fields["job_history_rejections"] = joint
    return fields


def _execution_fields(item, trace):
    fitted = item.fit_result
    fields = {
        "stages": [s.stage for s in fitted.stage_summaries if s.stage != "uncertainty"],
        "members": [],
        "executed_stages": [],
        **_frozen_fields(fitted),
    }
    if trace is not None:
        observed = trace.stages_for(item.dataset_id)
        if fitted.execution is not None and observed != fields["executed_stages"]:
            fields["run_stages"] = fields["executed_stages"]
        fields["executed_stages"] = observed
    return fields


def _search_fields(result, item, dataset, context, trace):
    execution = item.fit_result.execution
    preview = context["preview"] if execution is None or execution.preview is None else execution.preview
    fields = {
        **context,
        "preview": preview,
        "status": _status(result, item, dataset, preview),
        "reasons": _reasons(result, item, dataset),
        "job_warnings": result.warning_messages,
        **_execution_fields(item, trace),
        **_rejections(result.warnings, item.dataset_id),
    }
    if result.mode == "automatic":
        fields["automatic_status"] = dataset.automation.status.value
        fields["statistics_member"] = not preview and dataset.automation.statistics_member
    return fields


def dataset_summary(result, item, dataset, context, trace):
    candidate = item.fit_result.best_candidate
    parameters = () if candidate is None else candidate.parameters
    summary = {
        "type": "fit_summary",
        "dataset_id": item.dataset_id,
        "status": dataset.automation.status.value if result.mode == "automatic" else "manual",
        "confidence": item.fit_result.confidence.value,
        "thickness_a": {value.name: value.value for value in parameters if value.name.endswith(".thickness_a")},
    }
    if context:
        summary.update(_search_fields(result, item, dataset, context, trace))
    return summary


def empty_summary(result, context):
    return {
        **context,
        "type": "fit_job_summary",
        "status": "cancelled" if result.cancelled else "failed",
        "members": [],
        "executed_stages": [],
        "reasons": ["cancelled" if result.cancelled else "no published results"],
        "job_warnings": result.warning_messages,
    }


def _initial_text(summary):
    sources = summary.get("declared_sources", {})
    for name, value in summary.get("declared_initials", {}).items():
        source = f"（{sources[name]}）" if name in sources else ""
        yield f"{name}={value:.9g}{source}"


def _history_text(summary):
    if summary.get("declared_initials"):
        yield "声明=" + ", ".join(_initial_text(summary))
    if "history_id" in summary:
        yield f"历史匿名 ID={summary['history_id']}"
        yield "补值=" + ", ".join(f"{name}={value:.9g}" for name, value in summary["history_initials"].items())
    for row in summary.get("history_alternatives", ()):
        values = ", ".join(f"{key}={value:.9g}" for key, value in row["initials"].items())
        yield f"复验候选 ID={row['history_id']}，补值={values}"
    if "history_rejections" in summary:
        yield "历史拒绝原因=" + "；".join(summary["history_rejections"])
    if "job_history_rejections" in summary:
        yield "作业联合历史拒绝原因=" + "；".join(summary["job_history_rejections"])


def _reason_text(reason):
    label = api.DatasetAutomation(reason=reason).reason_text
    return reason if label == reason else f"{label}（{reason}）"


def _decision_text(row):
    return (
        f"{row['stage']} 判定={','.join(row['reasons'])} -> {row['action']}，"
        f"求值={row['optimizer_nfev']}/{row['optimizer_nfev_limit']}，剩余={row['remaining_nfev']}"
    )


def _details(summary):
    yield progress.search_text(summary)
    if summary["preview"]:
        yield "预览，非正式通过"
    if "run_stages" in summary:
        yield "完整实算路径=" + " -> ".join(summary["run_stages"])
    if summary["reasons"]:
        yield "原因=" + "；".join(map(_reason_text, summary["reasons"]))
    yield from map(_decision_text, summary.get("decisions", ()))
    yield from _history_text(summary)


def render_text(summary):
    if summary["type"] == "fit_job_summary":
        line = f"作业\t{summary['status']}"
    else:
        layers = ", ".join(f"{name}={value:.8g} Å" for name, value in summary["thickness_a"].items())
        line = f"{summary['dataset_id']}\t{summary['status']}\t{summary['confidence']}\t{layers or '厚度不可用'}"
    if "scope" in summary:
        line += "\t" + "；".join(_details(summary))
    return " ".join(line.splitlines())
