"""Require measured physical roughness support when a local normal interval fails.

The profile solver reports fixed physical angstrom coordinates. A finite
threshold crossing is different from an optimizer failure or the end of the
feasible scan domain; only the former establishes a measured upper limit.
"""

from __future__ import annotations

import numpy as np

from xrr_fitter.analysis.profile_paths import profile_support_interval
from xrr_fitter.evaluation import roughness_dynamic_uppers


def resolved_roughness_profile(profile, value):
    if profile.interval_kind == "unavailable":
        return False
    bounds = profile_support_interval(profile)
    if bounds is None or not bounds[0] <= value <= bounds[1]:
        return False
    if not profile.upper_closed or not _measured_profile_side(profile, value, 1):
        return False
    if profile.lower_closed:
        return _measured_profile_side(profile, value, -1)
    return bounds[0] == 0.0


def _measured_profile_side(profile, value, direction):
    """Require a finite threshold crossing before any failed probe on that side."""
    distances = direction * (profile.values - value)
    order = np.argsort(distances, kind="stable")
    threshold = _profile_threshold(profile)
    for index in order[distances[order] > 0.0]:
        objective = profile.objectives[index]
        if not np.isfinite(objective):
            return False
        if objective >= threshold:
            return True
    return False


def _profile_threshold(profile):
    if profile.objective_threshold is not None:
        return profile.objective_threshold
    return float(np.nanmin(profile.objectives) + profile.objective_delta)


def resolved_zero_roughness(problem, values, profiles):
    fraction = problem.config.confidence.boundary_fraction
    return tuple(
        item.name
        for item in problem.parameter_definitions
        if item.name in profiles
        and item.lower == 0.0
        and values[item.name] <= fraction * item.upper
        and _measured_zero_limit(profiles[item.name], values[item.name])
    )


def _measured_zero_limit(profile, value):
    if profile.lower_closed or not resolved_roughness_profile(profile, value):
        return False
    bounds = profile_support_interval(profile)
    return bounds is not None and bounds[0] == 0.0


def roughness_profile_names(problem, best, spreads):
    if not spreads:
        return ()
    values = {item.name: item.value for item in best.parameters}
    upper = roughness_dynamic_uppers(problem, best.unit_vector)
    return tuple(
        item.name
        for item in problem.parameter_definitions
        if item.name in spreads
        and min(values[item.name] - item.lower, min(item.upper, upper[item.name]) - values[item.name])
        <= 1.96 * spreads[item.name]
    )
