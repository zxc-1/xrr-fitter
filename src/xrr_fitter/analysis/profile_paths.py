"""Recorded profile support and objective-barrier tests between candidate basins."""

from __future__ import annotations

from collections.abc import Callable
from math import isfinite

import numpy as np
from scipy.optimize import minimize, minimize_scalar

from xrr_fitter.evaluation import EvaluationConstraintError, evaluate_model
from xrr_fitter.model.analysis import ParameterProfile

Scalar = Callable[[np.ndarray], float]


def loss_support_delta(center_objective: float) -> float:
    """Display-objective tolerance for profiles without likelihood calibration."""
    return max(0.02 * abs(center_objective), 1e-5)


def _spill_axes(problems, mappings, unit):
    owners = {}
    for problem, mapping in zip(problems, mappings, strict=True):
        for variable, index in zip(problem.variables, mapping, strict=True):
            if index >= 0:
                definition = problem.parameter_definitions[variable.parameter_index]
                owners.setdefault(index, []).append(
                    variable.name == "instrument.footprint_spill_angle_deg" and definition.lower == 0.0
                )
    return [index for index, flags in owners.items() if all(flags) and unit[index] > 0.0]


def unresolved_spill(names, problems, mappings, unit, objective):
    """Test the physical no-spill hypothesis with all other coordinates fixed.

    A single affected angle can give a large local derivative even though the
    loss supports the entire flat region below the first angle. A feasible
    zero already within tolerance cannot be excluded by profiling. A failed
    probe supplies no evidence. Shared axes use the complete joint objective.
    """
    axes = _spill_axes(problems, mappings, unit)
    if not axes:
        return ()
    center = objective(unit)
    if not isfinite(center):
        return ()
    excluded = []
    for index in axes:
        probe = unit.copy()
        probe[index] = 0.0
        if objective(probe) <= center + loss_support_delta(center):
            excluded.append(names[index])
    return tuple(excluded)


def profile_support_interval(profile: ParameterProfile) -> tuple[float, float] | None:
    """Report only the connected support component containing the profile minimum."""
    order = np.argsort(profile.values, kind="stable")
    x, first = np.unique(profile.values[order], return_index=True)
    y = np.minimum.reduceat(profile.objectives[order], first)
    if not np.any(np.isfinite(y)) or profile.objective_delta is None:
        return None
    y = np.where(np.isfinite(y), y, np.inf)
    best = int(np.argmin(y))
    threshold = profile.objective_threshold
    if threshold is None:
        threshold = float(y[best] + profile.objective_delta)
    if y[best] > threshold:
        return None
    outside = np.flatnonzero(y > threshold)
    left = int(np.max(outside[outside < best], initial=-1) + 1)
    right = int(np.min(outside[outside > best], initial=x.size) - 1)
    lower = x[left] if left == 0 else _support_crossing(x, y, left, left - 1, threshold)
    upper = x[right] if right == x.size - 1 else _support_crossing(x, y, right, right + 1, threshold)
    return float(lower), float(upper)


def profile_threshold(profile: ParameterProfile) -> float:
    """The objective level that closes a support: the recorded one, else minimum plus delta."""
    if profile.objective_threshold is not None:
        return profile.objective_threshold
    return float(np.nanmin(profile.objectives) + profile.objective_delta)


def measured_profile_side(profile: ParameterProfile, value: float, direction: int) -> bool:
    """Require a finite threshold crossing before any failed probe on that side."""
    distances = direction * (profile.values - value)
    order = np.argsort(distances, kind="stable")
    threshold = profile_threshold(profile)
    for index in order[distances[order] > 0.0]:
        objective = profile.objectives[index]
        if not np.isfinite(objective):
            return False
        if objective >= threshold:
            return True
    return False


def _support_crossing(x, y, inside, outside, threshold):
    if not np.isfinite(y[outside]):
        return x[inside]
    minimum = float(np.min(y))
    a, b, target = np.sqrt(np.maximum(0.0, np.array([y[inside], y[outside], threshold]) - minimum))
    return x[inside] + (target - a) / (b - a) * (x[outside] - x[inside])


def profile_covers_value(
    profile: ParameterProfile,
    value: float,
    *,
    objective_delta: float | None = None,
) -> bool:
    values = np.asarray(profile.values, dtype=float)
    objectives = np.asarray(profile.objectives, dtype=float)
    finite = np.isfinite(values) & np.isfinite(objectives)
    if not np.any(finite):
        return False
    order = np.argsort(values[finite], kind="stable")
    x, y = values[finite][order], objectives[finite][order]
    best = float(np.min(y))
    delta = profile.objective_delta if objective_delta is None else objective_delta
    if delta is None:
        return False
    if value < x[0] or value > x[-1]:
        return False
    interpolated = float(np.interp(value, x, np.sqrt(np.maximum(0.0, y - best))))
    return interpolated <= np.sqrt(delta) + 32.0 * np.finfo(float).eps


def _path_objective(problem_or_objective: object) -> Scalar:
    if callable(problem_or_objective):
        return problem_or_objective

    def objective(unit: np.ndarray) -> float:
        evaluation = evaluate_model(problem_or_objective, unit, fit_only=True)
        return evaluation.objective if evaluation.valid else np.inf

    return objective


def default_profile_path_merge(
    problem_or_objective: object,
    first_unit: np.ndarray,
    second_unit: np.ndarray,
    threshold: float,
    *,
    infeasible_reasons: list[str] | None = None,
) -> bool:
    """Prove that two candidate endpoints share a sub-threshold profile path.

    Eleven fixed fractions establish the coarse path. At each fraction SLSQP may
    relax coordinates only on the hyperplane normal to the endpoint direction.
    Bounded scalar maximization then searches every fraction interval for a
    missed objective barrier.
    """
    first, second = np.asarray(first_unit, dtype=float), np.asarray(second_unit, dtype=float)
    direction = second - first
    if direction.shape != first.shape:
        raise ValueError("profile path endpoints must have matching shapes")
    if float(direction @ direction) <= 1e-24:
        return True
    objective = _path_objective(problem_or_objective)
    penalty = threshold + max(1.0, abs(threshold))

    def cost(fraction: float) -> float:
        base = (1.0 - fraction) * first + fraction * second

        def safe(unit: np.ndarray) -> float:
            try:
                value = float(objective(np.asarray(unit, dtype=float)))
            except (EvaluationConstraintError, FloatingPointError, OverflowError, np.linalg.LinAlgError) as error:
                reason = (
                    error.reason if isinstance(error, EvaluationConstraintError) else f"{type(error).__name__}:{error}"
                )
                if infeasible_reasons is not None and reason not in infeasible_reasons:
                    infeasible_reasons.append(reason)
                return penalty
            return value if isfinite(value) else penalty

        direct = safe(base)
        if direct <= threshold:
            return direct
        constraint = {
            "type": "eq",
            "fun": lambda unit: float((np.asarray(unit) - base) @ direction),
        }
        optimized = minimize(
            safe,
            base,
            method="SLSQP",
            bounds=[(0.0, 1.0)] * base.size,
            constraints=(constraint,),
            options={"ftol": 1e-10, "maxiter": 100},
        )
        costs = [direct]
        if optimized.x.shape == base.shape and np.all(np.isfinite(optimized.x)):
            costs.append(safe(np.clip(optimized.x, 0.0, 1.0)))
        return min(costs)

    fractions = np.linspace(0.0, 1.0, 11)
    if any(cost(float(fraction)) > threshold for fraction in fractions):
        return False
    for lower, upper in zip(fractions[:-1], fractions[1:], strict=True):
        maximum = minimize_scalar(
            lambda fraction: -cost(float(fraction)),
            bounds=(float(lower), float(upper)),
            method="bounded",
            options={"xatol": 1e-5, "maxiter": 32},
        )
        if isfinite(maximum.fun) and -float(maximum.fun) > threshold:
            return False
    return True
