"""Immutable profile traces with explicit total-objective threshold semantics."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

import numpy as np

from xrr_fitter.model.fitting import _pickle_values


def _readonly(value: object, dtype: type, field: str, ndim: int) -> np.ndarray:
    array = np.array(value, dtype=dtype, copy=True)
    if array.ndim != ndim:
        raise ValueError(f"{field} must be {ndim}-dimensional")
    array.setflags(write=False)
    return array


def _evidence_count(value: int, field: str) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(f"{field} must be a nonnegative integer")


@dataclass(frozen=True, slots=True)
class ParameterProfile:
    """Profile coordinates, objective evidence, and closure flags."""

    name: str
    values: np.ndarray
    objectives: np.ndarray
    lower_closed: bool
    upper_closed: bool
    interval_kind: str = "loss_support"
    confidence_level: float | None = None
    method: str = "objective_tolerance"
    unavailable_reason: str | None = None
    delta_total: float | None = None
    objective_point_count: int = 1
    objective_threshold: float | None = None

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("profile name must not be empty")
        values = _readonly(self.values, float, "profile values", 1)
        objectives = _readonly(self.objectives, float, "profile objectives", 1)
        if values.shape != objectives.shape:
            raise ValueError("profile values and objectives must have the same shape")
        if values.size == 0 or np.any(~np.isfinite(values)):
            raise ValueError("profile arrays contain invalid values")
        object.__setattr__(self, "values", values)
        object.__setattr__(self, "objectives", objectives)
        self._validate_interval()

    def _validate_interval(self) -> None:
        if self.interval_kind not in {"loss_support", "likelihood_ratio", "unavailable"}:
            raise ValueError("unsupported profile interval_kind")
        if not self.method:
            raise ValueError("profile method must not be empty")
        self._validate_threshold()
        self._validate_confidence_level()

    def _validate_threshold(self) -> None:
        if self.objective_threshold is not None and not isfinite(self.objective_threshold):
            raise ValueError("profile objective threshold must be finite")
        _evidence_count(self.objective_point_count, "objective_point_count")
        if self.objective_point_count == 0:
            raise ValueError("objective_point_count must be positive")
        if self.delta_total is not None and (not isfinite(self.delta_total) or self.delta_total <= 0.0):
            raise ValueError("profile delta_total must be positive and finite")

    def _validate_confidence_level(self) -> None:
        if self.interval_kind == "likelihood_ratio":
            if self.confidence_level != 0.95 or self.delta_total is None or self.unavailable_reason is not None:
                raise ValueError("likelihood profile requires a calibrated threshold and confidence level")
        elif self.confidence_level is not None:
            raise ValueError("support profiles cannot declare a confidence level")

    @property
    def objective_delta(self) -> float | None:
        return None if self.delta_total is None else self.delta_total / self.objective_point_count

    @property
    def support_interval(self) -> tuple[float, float] | None:
        """The connected range around the minimum at the recorded objective level."""
        return connected_support(self, None)

    @property
    def successful_samples(self) -> int:
        return int(np.count_nonzero(np.isfinite(self.objectives)))

    def __reduce__(self) -> tuple[object, tuple[object, ...]]:
        return type(self), _pickle_values(self)


def _support_level(profile: ParameterProfile, minimum: float, objective_delta: float | None) -> float | None:
    """An explicit delta is relative to the sampled minimum and overrides the saved level."""
    if objective_delta is None and profile.objective_threshold is not None:
        return profile.objective_threshold
    delta = profile.objective_delta if objective_delta is None else objective_delta
    if delta is None or not isfinite(delta) or delta < 0.0:
        return None
    level = minimum + delta
    return level if isfinite(level) else None


def connected_support(profile: ParameterProfile, objective_delta: float | None) -> tuple[float, float] | None:
    """Interpolate only within the measured component containing the minimum."""
    if profile.interval_kind == "unavailable":
        return None
    order = np.argsort(profile.values, kind="stable")
    x, first = np.unique(profile.values[order], return_index=True)
    # An unmeasured probe cannot erase a successful solve at the same coordinate.
    costs = np.where(np.isfinite(profile.objectives), profile.objectives, np.inf)
    y = np.minimum.reduceat(costs[order], first)
    best = int(np.argmin(y))
    if not isfinite(y[best]):
        return None
    threshold = _support_level(profile, float(y[best]), objective_delta)
    if threshold is None or y[best] > threshold:
        return None
    outside = np.flatnonzero(y > threshold)
    left = int(np.max(outside[outside < best], initial=-1) + 1)
    right = int(np.min(outside[outside > best], initial=x.size) - 1)
    lower = x[left] if left == 0 else _support_crossing(x, y, left, left - 1, threshold)
    upper = x[right] if right == x.size - 1 else _support_crossing(x, y, right, right + 1, threshold)
    return float(lower), float(upper)


def _support_crossing(x: np.ndarray, y: np.ndarray, inside: int, outside: int, threshold: float) -> float:
    if not np.isfinite(y[outside]):
        return x[inside]
    minimum = float(np.min(y))
    a, b, target = np.sqrt(np.maximum(0.0, np.array([y[inside], y[outside], threshold]) - minimum))
    return x[inside] + (target - a) / (b - a) * (x[outside] - x[inside])
