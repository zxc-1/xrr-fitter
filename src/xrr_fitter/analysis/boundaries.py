"""Interpret solver box boundaries on the scale resolved by each fit."""

from __future__ import annotations

from math import log, log1p, ulp

import numpy as np

from xrr_fitter.evaluation import constraint_slack_system
from xrr_fitter.model.fitting import FitEvaluationContext
from xrr_fitter.model.instrument import acquisition_angle_scale
from xrr_fitter.model.parameters import ParameterDefinition

ZERO_NUISANCE_NAMES = frozenset(
    {
        "instrument.background",
        "instrument.relative_sigma",
        "instrument.absolute_sigma_a_inv",
        "instrument.sigma_theta_deg",
        "instrument.footprint_spill_angle_deg",
    }
)


def advisory_boundary_hits(problem, values, hits):
    """Physical-zero nuisance limits are distinct from an exhausted upper range."""
    eligible = ZERO_NUISANCE_NAMES.intersection(hits)
    if not eligible:
        return ()
    fraction = problem.config.confidence.boundary_fraction
    return tuple(
        item.name
        for item in problem.parameter_definitions
        if item.name in eligible and item.lower == 0.0 < item.upper and values[item.name] <= fraction * item.upper
    )


def unit_boundary_hits(names: tuple[str, ...], unit: np.ndarray, fraction: float) -> tuple[str, ...]:
    return tuple(name for name, value in zip(names, unit, strict=True) if value <= fraction or value >= 1.0 - fraction)


def _log1p_ratio(value: float, floor: float) -> float:
    if value <= floor:
        return log1p(value / floor)
    return log(value) - log(floor) + log1p(floor / value)


def _resolved_additive_scale(unit: float, upper: float, floor: float, fraction: float) -> bool:
    value = unit * upper
    if value == 0.0:
        return False
    if upper <= floor * ulp(1.0):
        # At this scale the logarithmic coordinate reduces to the linear one.
        return unit > fraction
    return _log1p_ratio(value, floor) > fraction * _log1p_ratio(upper, floor)


def _has_resolved_lower_scale(problem: FitEvaluationContext, definition: ParameterDefinition) -> bool:
    return (
        definition.name in {"instrument.background", "instrument.footprint_spill_angle_deg"}
        and definition.transform == "linear"
        and definition.lower == 0.0 < definition.upper
    )


def _background_noise_floor(problem):
    if problem.config.noise_model == "poisson":
        return 1.0 / problem.data.normalization
    if problem.config.noise_model == "gaussian":
        return float(np.median(problem.data.intensity_sigma_normalized[problem.data.fit_mask]))
    return problem.data.r_floor


def _lower_resolution_scale(problem, definition):
    if definition.name == "instrument.footprint_spill_angle_deg":
        spacing, _maximum = acquisition_angle_scale(problem.data.two_theta_deg, problem.data.import_angle_offset_deg)
        return spacing
    return _background_noise_floor(problem)


def _near_boundary(problem: FitEvaluationContext, index: int, unit: float, fraction: float) -> bool:
    if unit <= 0.0 or unit >= 1.0 - fraction:
        return True
    if not 0.0 < unit <= fraction:
        return False
    definition = problem.parameter_definitions[index]
    if _has_resolved_lower_scale(problem, definition):
        # Background and geometric spill angles span orders of magnitude above
        # zero. Resolve their lower limits against noise and angular sampling.
        return not _resolved_additive_scale(
            unit, definition.upper, _lower_resolution_scale(problem, definition), fraction
        )
    return True


def problem_boundary_hits(problem: FitEvaluationContext, unit: np.ndarray) -> tuple[str, ...]:
    fraction = problem.config.confidence.boundary_fraction
    derived = _local_constraint_tangents(problem, unit)
    constrained_axes = set(np.flatnonzero(np.any(derived != 0.0, axis=0)))
    return tuple(
        coordinate.name
        for index, (coordinate, value) in enumerate(zip(problem.variables, unit, strict=True))
        if index in constrained_axes or _near_boundary(problem, coordinate.parameter_index, float(value), fraction)
    )


def _local_constraint_tangents(problem: FitEvaluationContext, unit: np.ndarray) -> np.ndarray:
    slacks, tangents = constraint_slack_system(problem, unit)
    return tangents[slacks <= 32.0 * ulp(1.0)]


def joint_limit_owners(names, variables, mapping, owners, zero, capped):
    """Collect only direct owners. Scatter derivatives can also move thickness axes."""
    probes = {}
    for variable, index in zip(variables, mapping, strict=True):
        if index < 0 or names[index] not in owners:
            continue
        owners[names[index]].append(variable.name in (*zero, *capped))
        if variable.name in zero:
            probes[variable.name] = names[index]
    return probes


def shared_limits(owners):
    """Relax a global limit only when every direct owner qualifies."""
    return tuple(name for name, flags in owners.items() if flags and all(flags))


def joint_boundary_hits(
    names: tuple[str, ...],
    unit: np.ndarray,
    problems: tuple[FitEvaluationContext, ...],
    scatter_maps: tuple[tuple[int, ...], ...],
) -> tuple[str, ...]:
    """A shared axis hits a solver-box boundary when any direct owner reaches one."""
    fraction = problems[0].config.confidence.boundary_fraction
    hits = set()
    for problem, scatter in zip(problems, scatter_maps, strict=True):
        for coordinate, index in zip(problem.variables, scatter, strict=True):
            if index >= 0 and _near_boundary(problem, coordinate.parameter_index, float(unit[index]), fraction):
                hits.add(index)
    return tuple(name for index, name in enumerate(names) if index in hits)


def derived_joint_boundary_hits(
    names: tuple[str, ...],
    problems: tuple[FitEvaluationContext, ...],
    scatter_maps: tuple[tuple[int, ...], ...],
    local_units: tuple[np.ndarray, ...],
    local_tangents: tuple[np.ndarray, ...],
) -> tuple[str, ...]:
    """Map active derived inequalities to the global axes that move their slack."""
    # The local transform has already resolved the physical box, including any
    # geometry-dependent upper limit. Allow roundoff in this physical projection.
    active_tolerance = 32.0 * ulp(1.0)
    hits = set()
    for problem, scatter, unit, tangent in zip(problems, scatter_maps, local_units, local_tangents, strict=True):
        local_slack_tangents = _local_constraint_tangents(problem, unit) @ tangent
        hits.update(np.flatnonzero(np.any(local_slack_tangents != 0.0, axis=0)))
        for local_index, global_index in enumerate(scatter):
            value = float(unit[local_index])
            if global_index < 0 and min(value, 1.0 - value) <= active_tolerance:
                hits.update(np.flatnonzero(tangent[local_index]))
    return tuple(name for index, name in enumerate(names) if index in hits)
