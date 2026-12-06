"""Require measured physical roughness support when a local normal interval fails.

The profile solver reports fixed physical angstrom coordinates. A finite
threshold crossing is different from an optimizer failure or the end of the
representable domain; only the former establishes a measured upper limit. A
support that runs out of representable models instead, every probe beyond the
thickest admissible geometry's cap, is complete but unmeasured: the roughness is
reported as weak over its whole representable range, never as a measured limit
that could clear a moving-cap boundary hit.
"""

from __future__ import annotations

import numpy as np

from xrr_fitter.analysis.profile_paths import profile_support_interval
from xrr_fitter.evaluation import roughness_domain_uppers, roughness_dynamic_uppers


def resolved_roughness_profile(profile, value, domain_upper=None):
    """Resolve the support by data, or above the value also by an exhausted domain."""
    if profile.interval_kind == "unavailable":
        return False
    bounds = profile_support_interval(profile)
    if bounds is None or not bounds[0] <= value <= bounds[1]:
        return False
    measured = profile.upper_closed and _measured_profile_side(profile, value, 1)
    if not measured and not _domain_limited_upper(profile, value, domain_upper):
        return False
    if profile.lower_closed:
        return _measured_profile_side(profile, value, -1)
    return bounds[0] == 0.0


def _domain_limited_upper(profile, value, domain_upper):
    """Accept an upper side whose support reaches every representable roughness.

    A probe above ``domain_upper`` has no model in any admissible geometry, so its
    missing objective is not an optimizer failure. Every probe in between must be
    finite and inside the support; otherwise a failure or crossing may still hide
    an unresolved solution, and a scan that never left the domain proves nothing.
    """
    if domain_upper is None:
        return False
    above = profile.values > value
    outside = above & (profile.values > domain_upper)
    inside = above & ~outside
    objectives = profile.objectives
    supported = np.isfinite(objectives[inside]) & (objectives[inside] < _profile_threshold(profile))
    return bool(np.any(outside) and np.all(supported) and not np.any(np.isfinite(objectives[outside])))


def roughness_domain_limits(problem, profiles, values):
    """Compute representable roughness limits only when a profile ran out of models."""
    exhausted = any(
        np.any((profile.values > values[name]) & ~np.isfinite(profile.objectives))
        for name, profile in profiles.items()
        if name in values
    )
    return roughness_domain_uppers(problem) if exhausted else {}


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
    domain = roughness_domain_limits(problem, profiles, values)
    return tuple(
        item.name
        for item in problem.parameter_definitions
        if item.name in profiles
        and item.lower == 0.0
        and values[item.name] <= fraction * item.upper
        and _supported_zero_limit(profiles[item.name], values[item.name], domain.get(item.name))
    )


def _supported_zero_limit(profile, value, domain_upper):
    """A physical zero is a notice when its support is measured or fills the domain."""
    if profile.lower_closed or not resolved_roughness_profile(profile, value, domain_upper):
        return False
    bounds = profile_support_interval(profile)
    return bounds is not None and bounds[0] == 0.0


def resolved_cap_roughness(problem, best, profiles, hits):
    """Clear a moving-cap boundary hit only where the fixed-Å profile resolves it.

    The cap is 49 percent of the thinnest neighbouring layer, so it moves with
    the fitted thicknesses, and the fixed-Å profile re-optimizes those
    thicknesses while it holds the physical roughness. A measured crossing above
    the value then bounds the interval by the data rather than by the cap, and a
    profile minimum within one objective delta of the published fit shows that
    the cap did not hide a materially better solution. A declared upper bound is
    a box the profile cannot cross and stays blocking.
    """
    selected = tuple(item for item in problem.parameter_definitions if item.name in hits and item.name in profiles)
    if not selected:
        return ()
    fraction = problem.config.confidence.boundary_fraction
    values = {item.name: item.value for item in best.parameters}
    caps = roughness_dynamic_uppers(problem, best.unit_vector)
    return tuple(
        item.name
        for item in selected
        if at_moving_cap(item, values[item.name], caps.get(item.name, item.upper), fraction)
        and _resolved_profile_minimum(profiles[item.name], values[item.name])
    )


def at_moving_cap(definition, value, cap, fraction):
    """A geometry cap below the declared upper bound, reached within the boundary fraction."""
    return cap < definition.upper and value - definition.lower >= (1.0 - fraction) * (cap - definition.lower)


def _resolved_profile_minimum(profile, value):
    if not resolved_roughness_profile(profile, value):
        return False
    # The closure threshold is the published objective plus one objective delta.
    published = _profile_threshold(profile) - profile.objective_delta
    return float(np.min(profile.objectives[np.isfinite(profile.objectives)])) >= published - profile.objective_delta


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
