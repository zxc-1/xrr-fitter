"""Result metrics shared by the fit strategy benchmark tool."""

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
    process_start_seconds: float | None = None
    first_result_seconds: float | None = None
    report_seconds: float | None = None
    write_seconds: float | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if not self.run_id:
            raise ValueError("run_id must identify one sample")
        _nonnegative_finite(self.elapsed_seconds, "elapsed_seconds")
        if self.point_count <= 0:
            raise ValueError("point_count must be positive")
        if self.group_count is not None and self.group_count < 0:
            raise ValueError("group_count must be nonnegative or None")
        _validate_optional_counts(self)


def validate_sample(row: dict[str, object], sample: BenchmarkSample) -> None:
    points = row.get("points")
    if points != sample.point_count:
        raise ValueError(f"point_count mismatch: expected {points}, got {sample.point_count}")
    if row.get("route") != sample.route:
        raise ValueError(f"route mismatch: expected {row.get('route')}, got {sample.route}")
    expected = _expected_group_count(points, row.get("route"))
    if expected is not None and sample.group_count != expected:
        raise ValueError(f"group_count mismatch: expected {expected}, got {sample.group_count}")


def _expected_group_count(points: object, route: object) -> object:
    if points == 1:
        return 1
    return points if route == "batch-independent" else None


def stage_metrics(result: object) -> tuple[int | None, int | None]:
    updated = getattr(result, "updated_project", None)
    if updated is None:
        return None, None
    summaries = []
    for dataset in getattr(updated, "datasets", ()):
        fit_result = getattr(dataset, "last_valid_result", None)
        summaries.extend(getattr(fit_result, "stage_summaries", ()))
    nfev = sum(getattr(summary, "total_nfev", 0) for summary in summaries)
    explicit = getattr(result, "actual_forward_evaluations", None)
    return nfev, explicit if explicit is not None else getattr(updated, "actual_forward_evaluations", None)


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
    shared = (
        tuple(
            f"{rule.sharing_key}:{member.parameter_name}"
            for rule in getattr(project, "sharing_rules", ())
            for member in rule.members
        )
        if project is not None
        else ()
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
    )


__all__ = (
    "BenchmarkSample",
    "validate_sample",
    "stage_metrics",
    "joint_evidence",
    "sample_from_result",
    "_accepted_members",
    "_progress_joint_members",
)
