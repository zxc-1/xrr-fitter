"""Recorded profile support and objective-barrier tests between candidate basins."""

from __future__ import annotations

from collections.abc import Callable
from math import isfinite

import numpy as np
from scipy.optimize import minimize, minimize_scalar

from xrr_fitter.evaluation import EvaluationConstraintError, evaluate_model, values_by_name
from xrr_fitter.model.analysis import ParameterProfile
from xrr_fitter.model.fitting import FitEvaluationContext
from xrr_fitter.model.profile import connected_support

Scalar = Callable[[np.ndarray], float]
SPILL_ANGLE = "instrument.footprint_spill_angle_deg"


def spill_sampling(problem: FitEvaluationContext, unit: np.ndarray) -> tuple[float, float] | None:
    """First illuminated angle and typical sample spacing, in the free axis' unit coordinates."""
    variable = next((v for v in problem.variables if v.name == SPILL_ANGLE), None)
    if variable is None or variable.transform != "linear" or problem.config.noise_model != "robust_log":
        return None
    definition = problem.parameter_definitions[variable.parameter_index]
    if definition.lower != 0.0 or definition.upper <= 0.0:
        return None
    offset = values_by_name(problem, unit)["instrument.angle_offset_deg"]
    theta = np.unique(problem.data.two_theta_deg[problem.data.fit_mask] * 0.5 + offset)
    if theta.size < 2 or not 0.0 < theta[0] < definition.upper:
        return None
    return float(theta[0] / definition.upper), float(np.median(np.diff(theta)) / definition.upper)


def spill_grid(center: float, steps: int, sampling: tuple[float, float]) -> np.ndarray:
    """Resolve the flat onset and a fitted interior angle without truncating the physical domain."""
    first, spacing = sampling
    anchor = max(first, center)
    small, large = sorted((anchor, spacing))
    count = steps - 3

    def distances(n: int) -> np.ndarray:
        # Keep the finest increment representable even for very large user grids.
        start = max(np.spacing(anchor), np.ldexp(small, -min(n - 1, 1022)))
        return np.geomspace(start, large, n)

    if center > first + spacing:
        offsets = np.concatenate((-distances(count // 2), distances(count - count // 2)))
    else:
        offsets = distances(count)
    return np.unique(np.clip(np.r_[0.0, first, center, anchor + offsets, 1.0], 0.0, 1.0))


def loss_support_delta(center_objective: float) -> float:
    """Display-objective tolerance for profiles without likelihood calibration."""
    return max(0.02 * abs(center_objective), 1e-5)


def flat_spill_support(problem, unit):
    """Report only a feasible inner range when all nuisance-solve slots are occupied.

    Below the first retained angle the hard-edge factor is identically one.
    A constraint reading the spill angle could change another parameter, so
    this argument is restricted to independent coordinates.
    """
    sampling = spill_sampling(problem, unit)
    if sampling is None or problem.constraint_rules:
        return None
    index = next(i for i, axis in enumerate(problem.variables) if axis.name == SPILL_ANGLE)
    first, _ = sampling
    center = evaluate_model(problem, unit, fit_only=True)
    probe = unit.copy()
    probe[index] = 0.0
    zero = evaluate_model(problem, probe, fit_only=True)
    if not (center.valid and zero.valid):
        return None
    delta = loss_support_delta(center.objective)
    if zero.objective > center.objective + delta:
        return None
    upper = problem.parameter_definitions[problem.variables[index].parameter_index].upper
    # The edge is part of the plateau. Do not infer a crossing beyond it.
    return ParameterProfile(
        SPILL_ANGLE,
        np.array([0.0, first * upper]),
        np.full(2, zero.objective),
        False,
        False,
        method="flat_footprint_at_fixed_parameters",
        unavailable_reason="spill_flat_region_only",
        delta_total=delta * problem.objective_point_count,
        objective_point_count=problem.objective_point_count,
        objective_threshold=center.objective + delta,
    )


def _spill_axes(problems, mappings, unit):
    owners = {}
    for problem, mapping in zip(problems, mappings, strict=True):
        for variable, index in zip(problem.variables, mapping, strict=True):
            if index >= 0:
                definition = problem.parameter_definitions[variable.parameter_index]
                owners.setdefault(index, []).append(variable.name == SPILL_ANGLE and definition.lower == 0.0)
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


def supported_points(objectives: np.ndarray, threshold: float) -> np.ndarray:
    return np.isfinite(objectives) & (objectives <= threshold)


def support_envelope(
    values: np.ndarray,
    objectives: np.ndarray,
    delta: float,
) -> tuple[float, float] | None:
    """Interpolate the outer reported interval supported within ``delta``.

    Crossing interpolation occurs in square-root objective height, matching the
    likelihood-ratio scale used by profile closure. Stable sorting permits
    derived values whose physical ordering differs from unit-grid ordering.
    """
    finite = np.isfinite(values) & np.isfinite(objectives)
    if not np.any(finite):
        return None
    order = np.argsort(values[finite], kind="stable")
    reported = values[finite][order]
    costs = objectives[finite][order]
    best = float(np.min(costs))
    supported = supported_points(costs, best + delta)
    indices = np.flatnonzero(supported[:-1] != supported[1:])
    left_heights = np.sqrt(np.maximum(0.0, costs[indices] - best))
    right_heights = np.sqrt(np.maximum(0.0, costs[indices + 1] - best))
    with np.errstate(divide="ignore", invalid="ignore"):
        fractions = (np.sqrt(delta) - left_heights) / (right_heights - left_heights)
    fractions = np.where(np.isfinite(fractions), fractions, np.where(supported[indices], 0.0, 1.0))
    fractions = np.clip(fractions, 0.0, 1.0)
    crossings = reported[indices] + fractions * (reported[indices + 1] - reported[indices])
    supported_values = reported[supported]
    lower = np.concatenate((supported_values, crossings[~supported[indices]]))
    upper = np.concatenate((supported_values, crossings[supported[indices]]))
    return float(np.min(lower)), float(np.max(upper))


def refinement_revealed_gap(
    original: tuple[np.ndarray, np.ndarray, np.ndarray],
    refined: tuple[np.ndarray, np.ndarray, np.ndarray],
) -> bool:
    """Keep an infeasible probe between two formerly adjacent feasible points."""
    units, _, objectives = original
    invalid = refined[0][~np.isfinite(refined[2])]
    right = np.searchsorted(units, invalid, side="right")
    right = right[(0 < right) & (right < units.size)]
    feasible = np.isfinite(objectives)
    return bool(np.any(feasible[right - 1] & feasible[right]))


def transition_indices(
    values: np.ndarray, objectives: np.ndarray, supported: np.ndarray, *, measured_only: bool
) -> np.ndarray:
    """Find support transitions with an interior representable midpoint."""
    transitions = supported[:-1] != supported[1:]
    if measured_only:
        # Further fixed-coordinate bisections need two measured endpoints.
        # A failed slice must remain a gap, even if a more distant solve succeeded.
        transitions &= np.isfinite(objectives[:-1]) & np.isfinite(objectives[1:])
    midpoint = 0.5 * (values[:-1] + values[1:])
    return np.flatnonzero(transitions & (values[:-1] < midpoint) & (midpoint < values[1:]))


def profile_support_interval(profile: ParameterProfile) -> tuple[float, float] | None:
    """Report only the connected support component containing the profile minimum."""
    return profile.support_interval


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


def profile_covers_value(
    profile: ParameterProfile,
    value: float,
    *,
    objective_delta: float | None = None,
) -> bool:
    """Use the published component unless a different minimum-relative delta is requested."""
    bounds = connected_support(profile, objective_delta)
    return bounds is not None and bounds[0] <= value <= bounds[1]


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
