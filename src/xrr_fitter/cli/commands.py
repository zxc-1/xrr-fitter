"""One handler per CLI subcommand, reaching domain behavior only through api."""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import xrr_fitter.api as api
from xrr_fitter.cli import exit_codes
from xrr_fitter.cli import progress as progress_module


class CommandError(Exception):
    """A user-facing failure carrying its own exit code."""

    def __init__(self, message: str, code: int) -> None:
        super().__init__(message)
        self.code = code


def _load(path: str) -> api.XrrProject:
    target = Path(path)
    if not target.is_file():
        raise CommandError(f"工程文件不存在：{target}", exit_codes.INVALID_INPUT)
    try:
        return api.load_project(target)
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise CommandError(f"工程文件不合法：{error}", exit_codes.INVALID_INPUT) from error


def _save_project_or_error(project: api.XrrProject, path: str | Path) -> None:
    try:
        api.save_project(project, path)
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise CommandError(f"工程写回失败：{error}", exit_codes.INVALID_INPUT) from error


def _require_fresh_sources(project: api.XrrProject) -> None:
    validation = api.inspect_sources(project)
    if not validation.valid:
        detail = "；".join(item.message for item in validation.issues) or "源文件校验失败"
        raise CommandError(detail, exit_codes.STALE_SOURCE)


def _progress_sink(as_json: bool, **context: object) -> Callable[[api.FitProgress], None]:
    if as_json:
        return lambda event: print(progress_module.render_json(event, **context), flush=True)
    return lambda event: print(progress_module.render_text(event), file=sys.stderr, flush=True)


def _noise_mode_message(noise_model: str) -> str:
    requirements = {
        "robust_log": (
            "稳健对数（探索）；输入要求：拟合点归一化强度有限，且强度加稳定下限后大于 0（允许零强度）；"
            "稳健评分不是正式似然。"
        ),
        "gaussian": "Gaussian（已知标准差）；输入要求：每个拟合点提供有限、严格为正且与强度同单位的标准差 sigma。",
        "poisson": (
            "Poisson（原始整数计数）；输入要求：未合并的原始非负整数计数；不能使用归一化强度、计数率或背景扣除值。"
        ),
    }
    return f"噪声模式：{noise_model}；{requirements[noise_model]}"


def run_validate(arguments) -> int:
    """Check sources and fit readiness without running any optimizer."""
    project = _load(arguments.project)
    _require_fresh_sources(project)
    readiness = api.preflight_fit(project)
    print(readiness.message)
    return exit_codes.SUCCESS if readiness.ready else exit_codes.INVALID_INPUT


def run_fit(arguments) -> int:
    """Run the fit pipeline, resuming automatically from any stored checkpoint."""
    project = _load(arguments.project)
    _require_fresh_sources(project)
    if arguments.noise_model is not None:
        project = api.set_fit_config(project, replace(project.fit_config, noise_model=arguments.noise_model))
    if getattr(arguments, "skip_profiles", False):
        project = api.set_fit_config(project, replace(project.fit_config, skip_profiles=True))
    print(_noise_mode_message(project.fit_config.noise_model), file=sys.stderr, flush=True)
    context = _search_context(
        project, arguments.auto, getattr(arguments, "strategy", None), getattr(arguments, "batch_fit", None)
    )
    sink = _progress_sink(arguments.json_progress, **context)
    trace = progress_module.SearchTrace(sink) if arguments.json_progress and context else None
    result = _fit_result(project, arguments, trace or sink)
    if arguments.output is not None:
        _save_project_or_error(result.updated_project, arguments.output)
    _print_fit_summaries(result, as_json=arguments.json_progress, trace=trace)
    return exit_codes.fit_exit_code(result)


def _search_context(project, automatic, strategy=None, batch=None):
    config = project.fit_config
    batch = batch or config.batch_fit_mode
    automatic = automatic or batch == "auto-joint"
    intent = strategy or (config.automatic_strategy if automatic else config.manual_strategy)
    if not any((intent, batch, config.strategy_defaults)):
        return {}
    if batch is None:
        batch = "legacy-auto" if automatic else ("custom-joint" if project.batch_mode == "joint" else "independent")
    return {
        "strategy": intent or config.effective_strategy(automatic),
        "batch_fit_mode": batch,
        "preview": config.skip_profiles,
    }


def _fit_summary(result, item):
    dataset = next(value for value in result.updated_project.datasets if value.dataset_id == item.dataset_id)
    candidate = item.fit_result.best_candidate
    parameters = () if candidate is None else candidate.parameters
    summary = {
        "type": "fit_summary",
        "dataset_id": item.dataset_id,
        "status": dataset.automation.status.value if result.mode == "automatic" else "manual",
        "confidence": item.fit_result.confidence.value,
        "thickness_a": {value.name: value.value for value in parameters if value.name.endswith(".thickness_a")},
    }
    automatic = result.mode == "automatic"
    context = _search_context(result.updated_project, automatic)
    if context:
        summary.update(context)
        summary.update(_search_summary(item, dataset, automatic, context["preview"]))
    return summary


def _search_summary(item, dataset, automatic, preview):
    fitted = item.fit_result
    stages = [s.stage for s in fitted.stage_summaries if s.stage != "uncertainty"]
    reasons = [*fitted.classification_evidence, *item.residual_review_reasons]
    if automatic and dataset.automation.reason:
        reasons.extend(dataset.automation.reason.split("; "))
    fields = {"stages": stages, "reasons": list(dict.fromkeys(reasons))}
    if fitted.best_candidate is None:
        fields["status"] = "failed"
    elif automatic:
        fields["statistics_member"] = dataset.automation.statistics_member
    elif item.residual_review_reasons:
        fields["status"] = "review"
    elif preview:
        fields["status"] = "preview"
    elif exit_codes.confidence_exit_code(fitted.confidence):
        fields["status"] = "review"
    return fields


def _print_text_summary(item, summary):
    layers = ", ".join(f"{name}={value:.8g} Å" for name, value in summary["thickness_a"].items())
    print(f"{item.dataset_id}\t{summary['status']}\t{summary['confidence']}\t{layers or '厚度不可用'}", flush=True)
    if summary.get("reasons"):
        print(f"{item.dataset_id}: {', '.join(summary['reasons'])}", file=sys.stderr)


def _print_fit_summaries(result, *, as_json, trace: progress_module.SearchTrace | None = None):
    warnings = result.warning_messages
    for warning in warnings:
        print(warning, file=sys.stderr)
    if result.mode == "automatic":
        for dataset in exit_codes.unpublished_automatic_issues(result):
            state = dataset.automation
            reason = f"（{state.reason_text}）" if state.reason_text else ""
            print(f"{dataset.dataset_id}: 本次未发布，当前状态为{state.status_label}{reason}", file=sys.stderr)
    for item in result.datasets:
        if result.mode != "automatic" and (message := item.residual_review_message):
            print(f"{item.dataset_id}: {message}", file=sys.stderr)
        summary = _fit_summary(result, item)
        if as_json:
            if trace is not None:
                summary.update(executed_stages=trace.stages_for(item.dataset_id), job_warnings=warnings)
            print(json.dumps(summary, ensure_ascii=False, allow_nan=False), flush=True)
        else:
            _print_text_summary(item, summary)


def _fit_result(project, arguments, sink) -> api.ProjectFitResult:
    options = {}
    if getattr(arguments, "strategy", None) is not None:
        options["strategy"] = arguments.strategy
    if getattr(arguments, "batch_fit", None) is not None:
        options["batch_fit_mode"] = arguments.batch_fit
    history = {
        f"history_{mode}": False for mode in ("read", "write") if getattr(arguments, f"no_history_{mode}", False)
    }
    if arguments.auto:
        try:
            return api.fit_automatically(project, progress_callback=sink, **options, **history)
        except (ValueError, TypeError, KeyError) as error:
            raise CommandError(f"自动拟合失败：{error}", exit_codes.INVALID_INPUT) from error
    readiness = api.preflight_fit(project, **options)
    if not readiness.ready:
        raise CommandError(readiness.message, exit_codes.INVALID_INPUT)
    return api.fit_project(project, progress_callback=sink, **options, **history)


def run_mcmc(arguments) -> int:
    """Sample the selected candidate and persist the augmented project."""
    project = _load(arguments.project)
    _require_fresh_sources(project)
    try:
        config = api.McmcConfig(
            walkers=arguments.walkers,
            burn_in=arguments.burn_in,
            production_steps=arguments.steps,
        )
        updated = api.run_mcmc(
            project,
            arguments.dataset,
            arguments.candidate,
            config,
            progress_callback=_progress_sink(arguments.json_progress),
        )
    except (ValueError, TypeError, KeyError) as error:
        raise CommandError(f"MCMC 失败：{error}", exit_codes.INVALID_INPUT) from error
    _save_project_or_error(updated, arguments.output or arguments.project)
    return exit_codes.SUCCESS


def _export_manifest_record(manifest: api.ExportManifest):
    records = tuple(record for record in manifest.root_files if record.path == "export_manifest.json")
    if len(records) != 1:
        raise RuntimeError("export result must contain exactly one root export_manifest.json record")
    return records[0]


def run_export(arguments) -> int:
    """Publish an existing project's results atomically."""
    project = _load(arguments.project)
    _require_fresh_sources(project)
    # ``--ort`` stays a flag on the command line -- that is the shape a shell user
    # already scripted against -- and is translated here into the format set the API
    # takes. The default set is spelled by the API rather than restated, so adding a
    # default format never leaves this call publishing the older tree.
    formats = (*api.DEFAULT_FORMATS, *((api.ExportFormat.ORT,) if arguments.ort else ()))
    try:
        manifest = api.export_result(project, arguments.output_dir, formats=formats)
        record = _export_manifest_record(manifest)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as error:
        raise CommandError(f"结果导出失败：{error}", exit_codes.INVALID_INPUT) from error
    print(manifest.run_directory)
    print(f"manifest: {manifest.run_directory / record.path}")
    print(f"manifest_sha256: {record.sha256}")
    return exit_codes.SUCCESS
