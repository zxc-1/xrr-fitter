"""Result metrics shared by the fit strategy benchmark tool.

The measurement unit is a solve, not an exported curve. A manual joint
result has one set of stage summaries projected onto all its members. For
automatic runs the final reports can omit prefits; the caller observes those
intermediate publications with the recovery work ledger as well.

Keep three populations separate: selected measurements, actual joint trial
members and accepted measurements. Routing labels alone cannot prove a trial
ran, and trials that failed quality checks do not grow the accepted count.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass


def _nonnegative_finite(value: float, name: str) -> float:
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be finite and nonnegative")
    return value


def _validate_optional_counts(sample: object) -> None:
    names = (
        "actual_joint_count",
        "prefit_count",
        "joint_denominator",
        "solver_nfev",
        "forward_evaluations",
        "cache_reuses",
        "bootstrap_count",
        "profile_count",
    )
    for name in names:
        value = getattr(sample, name)
        if value is not None and (isinstance(value, bool) or value < 0):
            raise ValueError(f"{name} must be nonnegative or None")


@dataclass(frozen=True, slots=True)
class BenchmarkSample:
    """One raw route execution, with unavailable counters kept as ``None``."""

    run_id: str
    elapsed_seconds: float
    route: str = "single"
    status: str = "unknown"
    point_count: int = 1
    group_count: int | None = None
    actual_joint_count: int | None = None
    prefit_count: int | None = None
    joint_denominator: int | None = None
    joint_members: tuple[str, ...] = ()
    joint_reason: str | None = None
    solver_nfev: int | None = None
    forward_evaluations: int | None = None
    cache_reuses: int | None = None
    bootstrap_count: int | None = None
    profile_count: int | None = None
    members: tuple[str, ...] = ()
    shared_parameters: tuple[str, ...] = ()
    history_id: str | None = None
    history_initials: tuple[tuple[str, float], ...] = ()
    executed_stages: tuple[str, ...] = ()
    final_objectives: tuple[tuple[str, float], ...] = ()
    stage_nfev: tuple[tuple[str, int], ...] = ()
    progress_span_seconds: tuple[tuple[str, float], ...] = ()
    confidences: tuple[tuple[str, str], ...] = ()
    skipped_stages: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    process_start_seconds: float | None = None
    first_result_seconds: float | None = None
    report_seconds: float | None = None
    write_seconds: float | None = None
    fixture_seconds: float | None = None
    fit_call_seconds: float | None = None
    process_peak_rss_bytes: int | None = None
    workload: dict | None = None
    physical_results: tuple[dict, ...] = ()
    observed_work: dict | None = None
    error: str | None = None
    point_timings: dict[str, dict[str, float] | None] | None = None

    def __post_init__(self) -> None:
        if not self.run_id:
            raise ValueError("run_id must identify one sample")
        _nonnegative_finite(self.elapsed_seconds, "elapsed_seconds")
        if self.point_count <= 0:
            raise ValueError("point_count must be positive")
        if self.group_count is not None and self.group_count < 0:
            raise ValueError("group_count must be nonnegative or None")
        if self.process_peak_rss_bytes is not None and self.process_peak_rss_bytes < 0:
            raise ValueError("process_peak_rss_bytes must be nonnegative or None")
        for name in ("fixture_seconds", "fit_call_seconds"):
            value = getattr(self, name)
            if value is not None:
                _nonnegative_finite(value, name)
        _validate_optional_counts(self)


def _complete_timings(sample: BenchmarkSample) -> bool:
    timings = sample.point_timings
    return (
        timings is not None
        and len(timings) == sample.point_count
        and timings.keys() == set(sample.members)
        and None not in timings.values()
    )


def point_maxima(samples: Sequence[BenchmarkSample]) -> dict[str, float | None]:
    """An observed subset is not a bound on the slowest requested point."""
    if not samples or not all(map(_complete_timings, samples)):
        return {"max_point_wait_seconds": None, "max_point_elapsed_seconds": None}
    points = [point for sample in samples for point in sample.point_timings.values()]
    return {
        "max_point_wait_seconds": max(p["wait_seconds"] for p in points),
        "max_point_elapsed_seconds": max(p["elapsed_seconds"] for p in points),
    }


def validate_sample(row: dict[str, object], sample: BenchmarkSample) -> None:
    points = row.get("points")
    if points != sample.point_count:
        raise ValueError(f"point_count mismatch: expected {points}, got {sample.point_count}")
    if row.get("route") != sample.route:
        raise ValueError(f"route mismatch: expected {row.get('route')}, got {sample.route}")
    _validate_groups(sample)


def _validate_groups(sample: BenchmarkSample) -> None:
    if sample.status == "failed" and sample.error and sample.group_count is None:
        return
    expected = _expected_group_count(sample.point_count, sample.route)
    if expected is not None and sample.group_count != expected:
        raise ValueError(f"group_count mismatch: expected {expected}, got {sample.group_count}")


def _expected_group_count(points: object, route: object) -> object:
    if points == 1:
        return 1
    return points if route == "batch-independent" else None


def _solve_rows(result):
    rows = getattr(getattr(result, "updated_project", None), "datasets", ())
    return rows[:1] if getattr(result, "mode", None) == "joint" else rows


def _summaries(result):
    for row in _solve_rows(result):
        yield from getattr(getattr(row, "last_valid_result", None), "stage_summaries", ())


def stage_metrics(result: object) -> tuple[int | None, int | None]:
    updated = getattr(result, "updated_project", None)
    if updated is None:
        return None, None
    nfev = sum(summary.total_nfev for summary in _summaries(result))
    explicit = getattr(result, "actual_forward_evaluations", None)
    return nfev, explicit if explicit is not None else getattr(updated, "actual_forward_evaluations", None)


def stage_nfev(result: object) -> tuple[tuple[str, int], ...]:
    totals: dict[str, int] = {}
    for summary in _summaries(result):
        totals[summary.stage] = totals.get(summary.stage, 0) + int(summary.total_nfev)
    return tuple(sorted(totals.items()))


def progress_stage_spans(observations: Sequence[tuple[str, float]]) -> tuple[tuple[str, float], ...]:
    bounds: dict[str, tuple[float, float]] = {}
    for stage, timestamp in observations:
        if not stage or not math.isfinite(timestamp) or timestamp < 0.0:
            raise ValueError("progress observations require named stages and finite nonnegative times")
        first, last = bounds.get(stage, (timestamp, timestamp))
        bounds[stage] = min(first, timestamp), max(last, timestamp)
    return tuple((stage, last - first) for stage, (first, last) in sorted(bounds.items()))


def _result_status(datasets: tuple[object, ...]) -> str:
    statuses = tuple(getattr(getattr(item, "automation", None), "status", None) for item in datasets)
    if statuses and all(getattr(item, "value", None) == "passed" for item in statuses):
        return "passed"
    if datasets and all(getattr(item, "last_valid_result", None) is not None for item in datasets):
        return "completed"
    return "unknown"


def _group_count(updated: object, datasets: tuple[object, ...]) -> int | None:
    if getattr(updated, "batch_mode", None) == "joint":
        return 1 if datasets else None
    groups = {getattr(item.automation, "fit_group_id", None) or item.dataset_id for item in datasets}
    return len(groups) or None


def _accepted_members(datasets: tuple[object, ...]) -> tuple[tuple[str, ...], int | None]:
    flags = tuple(getattr(getattr(item, "automation", None), "statistics_member", None) for item in datasets)
    accepted = tuple(str(item.dataset_id) for item, flag in zip(datasets, flags, strict=True) if flag is True)
    return accepted, len(accepted) if all(isinstance(flag, bool) for flag in flags) else None


def _progress_joint_members(progress_events: Sequence[object]) -> tuple[str, ...]:
    return tuple(
        dict.fromkeys(
            str(dataset_id)
            for event in progress_events
            for dataset_id, _objective in (getattr(event, "dataset_objectives", None) or ())
        )
    )


def _joint_reason(datasets: tuple[object, ...], denominator: int | None) -> str:
    if denominator is None:
        return "unavailable:accepted_statistics_member_count_not_exposed"
    if any(getattr(getattr(item, "automation", None), "fit_group_id", None) for item in datasets):
        return "no_verified_joint_execution:fit_group_id_only"
    return "unavailable:result_does_not_expose_joint_execution_evidence"


def _explicit_joint_evidence(result: object, candidates: tuple[object, ...]):
    count = getattr(result, "actual_joint_count", None)
    if not isinstance(count, int) or isinstance(count, bool):
        return None
    members = tuple(str(member) for member in getattr(result, "actual_joint_members", ()))
    reason = getattr(result, "joint_reason", None) or "result_exposes_actual_joint_count"
    all_datasets = getattr(getattr(result, "updated_project", None), "datasets", ())
    complete = all(
        isinstance(getattr(getattr(item, "automation", None), "statistics_member", None), bool) for item in all_datasets
    )
    denominator = len(candidates) if complete else None
    return count, getattr(result, "prefit_count", None), members, denominator, reason


def _manual_joint_evidence(
    result: object, members: tuple[str, ...], datasets: tuple[object, ...], denominator: int | None
):
    if getattr(result, "mode", None) == "joint" and len(datasets) > 1:
        return 1, None, members, denominator, "project_fit_result_mode:joint"
    return 0, None, (), denominator, "route_does_not_request_automatic_joint"


def _automatic_joint_evidence(
    result: object,
    datasets: tuple[object, ...],
    denominator: int | None,
    accepted: tuple[str, ...],
    progress_events: Sequence[object],
):
    observed = _progress_joint_members(progress_events)
    if observed:
        return 1, None, observed, denominator, "progress_dataset_objectives"
    candidates = tuple(item for item in datasets if item.dataset_id in accepted)
    explicit = _explicit_joint_evidence(result, candidates)
    return explicit if explicit is not None else (None, None, (), denominator, _joint_reason(datasets, denominator))


def joint_evidence(
    result: object,
    route: str,
    members: tuple[str, ...],
    datasets: tuple[object, ...],
    progress_events: Sequence[object] = (),
):
    accepted, denominator = _accepted_members(datasets)
    if route == "auto-joint":
        return _automatic_joint_evidence(result, datasets, denominator, accepted, progress_events)
    return _manual_joint_evidence(result, members, datasets, denominator)


def _executions(datasets):
    executions = tuple(getattr(getattr(item, "last_valid_result", None), "execution", None) for item in datasets)
    return tuple(value for value in executions if value is not None)


def _execution_metrics(datasets):
    executions = _executions(datasets)
    history_ids = tuple(dict.fromkeys(value.history_id for value in executions if value.history_id is not None))
    history_initials = tuple(
        (str(name), float(value)) for execution in executions for name, value in execution.history_initials
    )
    executed_stages = tuple(dict.fromkeys(stage for execution in executions for stage in execution.executed_stages))
    return history_ids, history_initials, executed_stages


def _quality_metrics(datasets):
    objectives, confidences = [], []
    for item in datasets:
        result = getattr(item, "last_valid_result", None)
        if (winner := getattr(result, "best_candidate", None)) is not None:
            objectives.append((str(item.dataset_id), float(winner.objective)))
        confidence = getattr(getattr(result, "confidence", None), "value", None)
        if confidence is not None:
            confidences.append((str(item.dataset_id), str(confidence)))
    return tuple(objectives), tuple(confidences)


def sample_from_result(
    result: object,
    *,
    route: str,
    point_count: int,
    run_id: str,
    elapsed_seconds: float = 0.0,
    project: object | None = None,
    progress_events: Sequence[object] = (),
) -> BenchmarkSample:
    nfev, evaluations = stage_metrics(result)
    updated = getattr(result, "updated_project", None)
    datasets = tuple(getattr(updated, "datasets", ()))
    members = tuple(str(item.dataset_id) for item in datasets)
    actual, prefit, joint_members, denominator, reason = joint_evidence(
        result, route, members, datasets, progress_events
    )
    shared = tuple(
        f"{rule.sharing_key}:{member.parameter_name}"
        for rule in getattr(project, "sharing_rules", ())
        for member in rule.members
    )
    history_ids, history_initials, executed_stages = _execution_metrics(datasets)
    objectives, confidences = _quality_metrics(datasets)
    skipped_stages = tuple(
        dict.fromkeys(
            str(stage)
            for item in datasets
            for stage in getattr(getattr(item, "last_valid_result", None), "skipped_stages", ())
        )
    )
    return BenchmarkSample(
        run_id=run_id,
        elapsed_seconds=elapsed_seconds,
        route=route,
        status=_result_status(datasets),
        point_count=point_count,
        group_count=_group_count(updated, datasets),
        actual_joint_count=actual,
        prefit_count=prefit,
        joint_denominator=denominator,
        joint_members=joint_members,
        joint_reason=reason,
        solver_nfev=nfev,
        forward_evaluations=evaluations,
        members=members,
        shared_parameters=shared,
        history_id=history_ids[0] if len(history_ids) == 1 else None,
        history_initials=history_initials,
        executed_stages=executed_stages,
        final_objectives=objectives,
        stage_nfev=stage_nfev(result),
        confidences=confidences,
        skipped_stages=skipped_stages,
        warnings=tuple(str(value) for value in getattr(result, "warnings", ())),
    )


__all__ = (
    "BenchmarkSample",
    "point_maxima",
    "validate_sample",
    "stage_metrics",
    "stage_nfev",
    "progress_stage_spans",
    "joint_evidence",
    "sample_from_result",
    "_accepted_members",
    "_progress_joint_members",
)
