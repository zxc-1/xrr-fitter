"""Validation and aggregation for deterministic bootstrap samples."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Protocol

import numpy as np
from scipy.stats import beta

from xrr_fitter.model.analysis import MIN_BOOTSTRAP_SUCCESS, BootstrapResult
from xrr_fitter.model.bootstrap import bootstrap_calibration_reason
from xrr_fitter.model.bootstrap_intervals import JOINT_POISSON_INTERVAL_METHOD, bootstrap_interval_method

BootstrapFit = Callable[[np.random.Generator, int], np.ndarray | str | None]
BootstrapProgress = Callable[[int, int], None]


class TaskRunner(Protocol):
    def __call__[T](
        self,
        tasks: tuple[Callable[[], T], ...],
        /,
    ) -> tuple[T, ...]: ...


def run_tasks[T](
    tasks: tuple[Callable[[], T], ...],
    task_runner: TaskRunner | None,
) -> tuple[T, ...]:
    results = tuple(task() for task in tasks) if task_runner is None else tuple(task_runner(tasks))
    if len(results) != len(tasks):
        raise RuntimeError("task runner returned an unexpected result count")
    return results


def bootstrap_failure_blocks(report: object) -> bool:
    """Only an interval-capable sampling plan can supply a failure-rate veto.

    The threshold uses attempted draws, so failed refits cannot erase the
    existing gate for a requested statistical run of 200 or more samples.
    Smaller diagnostic runs retain every failure and unavailable interval.
    """
    return report.bootstrap_failure_rate > 0.20 and report.bootstrap_sample_count >= MIN_BOOTSTRAP_SUCCESS


def validated_bootstrap_names(
    parameter_names: tuple[str, ...],
) -> tuple[str, ...]:
    names = tuple(parameter_names)
    if not names or any(not isinstance(name, str) or not name for name in names):
        raise ValueError("bootstrap parameter_names must be nonempty strings")
    return names


def validated_sample_count(sample_count: int) -> int:
    valid = not isinstance(sample_count, bool) and isinstance(sample_count, (int, np.integer)) and sample_count >= 1
    if not valid:
        raise ValueError("bootstrap sample_count must be a positive integer")
    return int(sample_count)


def _collect_bootstrap_samples(
    names: tuple[str, ...],
    fitted_values: Iterable[np.ndarray | str | None],
    count: int,
    progress: BootstrapProgress | None,
) -> tuple[np.ndarray, tuple[tuple[int, str], ...]]:
    samples: list[np.ndarray] = []
    failures = []
    observed = 0
    for sample_index, fitted in enumerate(fitted_values):
        if sample_index >= count:
            raise RuntimeError("bootstrap produced too many fitted samples")
        observed += 1
        if fitted is None or isinstance(fitted, str):
            failures.append((sample_index, "fit_failed" if fitted is None else fitted))
        else:
            samples.append(_validated_sample(fitted, len(names)))
        if progress is not None:
            progress(sample_index + 1, count)
    if observed != count:
        raise RuntimeError("bootstrap produced an unexpected fitted sample count")
    matrix = np.vstack(samples) if samples else np.empty((0, len(names)), dtype=float)
    return matrix, tuple(failures)


def _validated_sample(fitted: object, width: int) -> np.ndarray:
    vector = np.asarray(fitted, dtype=float)
    if vector.shape != (width,) or np.any(~np.isfinite(vector)):
        raise ValueError("bootstrap fit returned an invalid parameter vector")
    return vector


def _stable_percentiles(matrix: np.ndarray) -> np.ndarray:
    probabilities = (0.025, 0.975)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore", under="ignore"):
        result = np.percentile(
            matrix,
            tuple(value * 100.0 for value in probabilities),
            axis=0,
        )
    if np.all(np.isfinite(result)):
        return result
    ordered = np.sort(matrix, axis=0)
    for row, probability in enumerate(probabilities):
        position = probability * (ordered.shape[0] - 1)
        lower_index = int(position)
        upper_index = min(lower_index + 1, ordered.shape[0] - 1)
        fraction = position - lower_index
        unstable = ~np.isfinite(result[row])
        left = ordered[lower_index, unstable]
        right = ordered[upper_index, unstable]
        scale = np.maximum(np.abs(left), np.abs(right))
        with np.errstate(over="ignore", invalid="ignore", divide="ignore", under="ignore"):
            left_scaled = np.divide(
                left,
                scale,
                out=np.zeros_like(left),
                where=scale > 0.0,
            )
            right_scaled = np.divide(
                right,
                scale,
                out=np.zeros_like(right),
                where=scale > 0.0,
            )
            weighted = (1.0 - fraction) * left_scaled + fraction * right_scaled
            result[row, unstable] = scale * np.clip(weighted, -1.0, 1.0)
    if np.any(~np.isfinite(result)):
        raise ValueError("bootstrap percentile bounds are not representable")
    return result


def _finite_mc_ranks(count: int) -> tuple[int, int]:
    """Narrowest symmetric order interval with 95% assurance of 96% content.

    This is a statement about finite draws from the bootstrap distribution,
    not a theorem of fixed-parameter plug-in bootstrap coverage.
    """
    lower, upper = 0, (count + 1) // 2
    while upper - lower > 1:
        rank = (lower + upper) // 2
        probability = float(beta.cdf(0.96, count + 1 - 2 * rank, 2 * rank))
        if not np.isfinite(probability):
            raise ValueError("bootstrap content assurance is not representable")
        if probability <= 0.05:
            lower = rank
        else:
            upper = rank
    if lower == 0:
        raise ValueError("bootstrap sample count cannot support the declared content assurance")
    return lower, count + 1 - lower


def _bootstrap_intervals(
    names: tuple[str, ...],
    matrix: np.ndarray,
    failure_rate: float,
    interval_method: str,
) -> tuple[tuple[tuple[str, float, float], ...], tuple[int, int] | None]:
    if failure_rate > 0.20 or matrix.shape[0] < MIN_BOOTSTRAP_SUCCESS:
        return (), None
    ranks = None
    if interval_method == JOINT_POISSON_INTERVAL_METHOD:
        ranks = _finite_mc_ranks(matrix.shape[0])
        lower, upper = np.sort(matrix, axis=0)[np.asarray(ranks) - 1]
    else:
        lower, upper = _stable_percentiles(matrix)
    intervals = tuple((name, float(lower[index]), float(upper[index])) for index, name in enumerate(names))
    return intervals, ranks


def bootstrap_result_from_fits(
    names: tuple[str, ...],
    fitted_values: Iterable[np.ndarray | str | None],
    count: int,
    progress: BootstrapProgress | None,
    *,
    method: str = "custom_resampling",
) -> BootstrapResult:
    matrix, failures = _collect_bootstrap_samples(
        names,
        fitted_values,
        count,
        progress,
    )
    failure_rate = len(failures) / count
    policy = bootstrap_interval_method(method)
    intervals, ranks = _bootstrap_intervals(names, matrix, failure_rate, policy)
    reason = bootstrap_calibration_reason(matrix.shape[0], failure_rate)
    return BootstrapResult(
        names,
        matrix,
        intervals,
        float(failure_rate),
        count,
        failures,
        method,
        reason,
        interval_method=policy,
        interval_ranks=ranks,
    )


def bootstrap_local(
    fit_sample: BootstrapFit,
    parameter_names: tuple[str, ...],
    *,
    sample_count: int,
    child_seed: int,
    progress: BootstrapProgress | None = None,
) -> BootstrapResult:
    """Aggregate callback fits in index order using one deterministic stream."""
    names = validated_bootstrap_names(parameter_names)
    count = validated_sample_count(sample_count)
    rng = np.random.default_rng(child_seed)

    def fitted_values():
        for sample_index in range(count):
            yield fit_sample(rng, sample_index)

    return bootstrap_result_from_fits(names, fitted_values(), count, progress)


__all__ = [
    "BootstrapFit",
    "BootstrapProgress",
    "TaskRunner",
    "bootstrap_local",
    "bootstrap_result_from_fits",
    "run_tasks",
    "validated_bootstrap_names",
    "validated_sample_count",
]
