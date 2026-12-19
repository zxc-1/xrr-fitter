"""First-order intensity-weighting sensitivity of an independent robust-log fit."""

from __future__ import annotations

import numpy as np
from scipy.optimize import lsq_linear

from xrr_fitter.analysis.covariance import RANK_RTOL
from xrr_fitter.analysis.derivatives import physical_parameter_jacobian
from xrr_fitter.analysis.profile_paths import measured_profile_side, profile_support_interval
from xrr_fitter.analysis.roughness_quality import NORMAL_95, at_moving_cap, resolved_zero_roughness
from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    _scale_prior_jacobian,
    _scale_prior_residual,
    evaluate_model,
    evaluate_model_jacobian,
    region_weights,
    roughness_dynamic_uppers,
)
from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.model.data import has_count_observations
from xrr_fitter.model.fitting import FitEvaluationContext


def _linear_system(problem, best):
    data = problem.data
    unit = best.unit_vector
    prediction = best.model_normalized[data.fit_mask]
    # Undo d log10(R + floor) / dR. The variance proxy stops shrinking below
    # the measured floor. The count scale retains the original scale-prior row.
    weights = np.sqrt(data.normalization / np.maximum(prediction, data.r_floor))
    residual_jacobian = evaluate_model_jacobian(problem, unit)
    matrix = residual_jacobian * (weights * (prediction + data.r_floor) * np.log(10.0))[:, None]
    target = weights * (data.intensity_normalized[data.fit_mask] - prediction)
    if problem.scale_prior_center is not None:
        prior = _scale_prior_residual(problem, evaluate_model(problem, unit, fit_only=True))
        matrix = np.vstack((matrix, _scale_prior_jacobian(problem, unit)))
        target = np.append(target, -prior)
    return matrix, target


def _bounded_step(matrix, target, scale, unit):
    """Use the same identifiable residual directions inside the box and on its faces."""
    scaled = matrix / scale
    proposal, _, rank, _ = np.linalg.lstsq(scaled, target, rcond=np.sqrt(RANK_RTOL))
    lower, upper = -unit * scale, (1.0 - unit) * scale
    if np.all((lower <= proposal) & (proposal <= upper)):
        return proposal / scale
    if rank < min(scaled.shape):
        # Remove weak directions from the bounded solve too. Otherwise an arbitrarily
        # small slope along a discarded axis can send a correlated pair to its limits.
        left, singular, right = np.linalg.svd(scaled, full_matrices=False)
        scaled = singular[:rank, None] * right[:rank]
        target = left[:, :rank].T @ target
    return _solve_at_limits(scaled, target, lower, upper) / scale


def _solve_at_limits(scaled, target, lower, upper):
    # A vanishing roughness derivative can put a bound a few ulps from zero.
    # Solve this linear subproblem by active sets so it cannot stall other axes.
    solved = lsq_linear(scaled, target, bounds=(lower, upper), method="bvls", tol=1e-11)
    if not solved.success or not np.all(np.isfinite(solved.x)):
        raise FloatingPointError("bounded count sensitivity did not converge")
    return solved.x


def _normalized_step(matrix, target, unit):
    scale = np.linalg.norm(matrix, axis=0)
    scale[scale == 0.0] = 1.0
    return _bounded_step(matrix, target, scale, unit)


def _physical_shifts(problem, best):
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        matrix, target = _linear_system(problem, best)
        # The rank cutoff is on the information matrix, whose eigenvalues
        # are squared singular values of the column-normalized Jacobian.
        step = _normalized_step(matrix, target, best.unit_vector)
        shifts = physical_parameter_jacobian(problem, best.unit_vector) @ step
    if not np.all(np.isfinite(shifts)):
        raise FloatingPointError("nonfinite count weighting sensitivity")
    return {v.name: delta for v, delta in zip(problem.variables, shifts, strict=True)}


def _resolution(name, value):
    """Require a practically meaningful shift as well as a statistical discrepancy."""
    if name.endswith(".thickness_a"):
        return max(1.0, 0.02 * abs(value))
    if name == "instrument.angle_offset_deg":
        return 0.003
    return None


def _regional_weights(problem):
    mask = problem.data.fit_mask
    return np.array_equal(problem.weights[mask], region_weights(problem.region_labels[mask]))


def _native_oxide_review_axes(problem, covariance):
    """Use a normal half-width only with identifiable structural coordinates."""
    # A zero or capped roughness needs its physical profile. Its unavailable
    # covariance row cannot describe the coupled oxide/roughness trade-off.
    if any(name.endswith(".roughness_a") for name in covariance.unidentifiable_names):
        return set()
    data = problem.data
    if data.intensity_sigma_raw is not None or data.intensity_sigma_normalized is not None:
        return set()
    if not _regional_weights(problem):
        return set()
    return {
        f"component.{index}.thickness_a"
        for index, layer in enumerate(problem.structure.components)
        if layer.name == "SiO2 native oxide"
    }


def _sensitive_axes(best, covariance, shifts, oxide_axes):
    values = {item.name: item.value for item in best.parameters}
    for name, variance in zip(covariance.names, np.diag(covariance.matrix), strict=True):
        if name not in shifts or not np.isfinite(variance):
            continue
        tolerance = _resolution(name, values[name])
        if tolerance is None or abs(shifts[name]) <= tolerance:
            continue
        radius = NORMAL_95 * np.sqrt(variance)
        # A broad normal interval can conceal a practically resolved shift.
        # Recheck weak native oxide estimates against the 3 Å precision target.
        if abs(shifts[name]) > radius or (name in oxide_axes and radius > 3.0):
            yield "count weighting sensitive: " + name


def count_weighting_concerns(problem: FitEvaluationContext, best, report) -> tuple[str, ...]:
    """Screen single fits and prefits, never compare local shifts to pooled errors."""
    if report.parameter_members is not None or not isinstance(problem, FitEvaluationContext):
        return ()
    if problem.config.noise_model != "robust_log":
        return ()
    covariance = report.covariance_evidence
    if covariance is None or covariance.matrix is None or not has_count_observations(problem.data):
        return ()
    try:
        shifts = _physical_shifts(problem, best)
    except (EvaluationConstraintError, FloatingPointError, np.linalg.LinAlgError) as error:
        return (f"analysis_failed:count_weighting:{type(error).__name__}: {error}",)
    return tuple(_sensitive_axes(best, covariance, shifts, _native_oxide_review_axes(problem, covariance)))


def _hits_moving_cap(problem, best, report):
    hits = {name for name in report.boundary_hits if name.endswith(".roughness_a")}
    if not hits:
        return False
    caps = roughness_dynamic_uppers(problem, best.unit_vector)
    values = {item.name: item.value for item in best.parameters}
    fraction = problem.config.confidence.boundary_fraction
    return any(
        at_moving_cap(item, values[item.name], caps[item.name], fraction)
        for item in problem.parameter_definitions
        if item.name in hits and item.name in caps
    )


def _has_count_concern(reasons):
    return any(reason.startswith("count weighting sensitive: ") for reason in reasons)


def _broad_support(profile):
    """A support wider than twice the 1.5 Å precision target cannot resolve a single estimate."""
    bounds = profile_support_interval(profile)
    return bounds is not None and bounds[1] - bounds[0] > 2.0 * 1.5


def _background_coupled(report, free):
    # Reweighting reduces high-angle leverage. Keep it when the background
    # already trades off with the fitted interfaces.
    for first, second, _ in report.strong_correlations:
        pair = {first, second}
        if "instrument.background" in pair and pair & free:
            return True
    return False


def _free_roughness(problem):
    return {axis.name for axis in problem.variables if axis.transform == "roughness_fraction"}


def _weak_roughness(problem, report):
    if report is None or report.parameter_members is not None or not _regional_weights(problem):
        return False
    free = _free_roughness(problem)
    if _background_coupled(report, free):
        return False
    return any(_broad_support(p) for p in report.profiles if p.name in free and p.interval_kind == "loss_support")


def _unresolved_layers_only(problem, reasons):
    allowed = {
        "unresolved parameter uncertainty: " + axis.name
        for axis in problem.variables
        if axis.name.startswith("component.") and axis.name.endswith((".thickness_a", ".density_scale"))
    }
    return bool(reasons) and set(reasons) <= allowed


def _broad_zero_profiles(problem, report):
    hits = _free_roughness(problem).intersection(report.boundary_hits)
    return {
        p.name: p
        for p in report.profiles
        if p.name in hits and p.interval_kind == "loss_support" and p.upper_closed and _broad_support(p)
    }


def _spans_layer_target(bounds, value):
    return bounds is not None and bounds[0] <= value <= bounds[1] and bounds[1] - bounds[0] > 2.0 * 3.0


def _broad_layer(profile, value):
    """Require a measured thickness trade-off wider than twice the 3 Å target."""
    if profile.interval_kind != "loss_support" or not (profile.lower_closed and profile.upper_closed):
        return False
    if not _spans_layer_target(profile_support_interval(profile), value):
        return False
    return all(measured_profile_side(profile, value, side) for side in (-1, 1))


def _free_thicknesses(problem):
    return {
        axis.name
        for axis in problem.variables
        if axis.name.startswith("component.") and axis.name.endswith(".thickness_a")
    }


def _coupled_layer(problem, report, values):
    coupled = {name for name in _free_thicknesses(problem) if _background_coupled(report, {name})}
    return any(p.name in coupled and _broad_layer(p, values[p.name]) for p in report.profiles)


def _requires_precision_recovery(problem, best, report, reasons):
    """Test a measured zero-width trade-off without clearing unrelated blockers."""
    if reasons and not _unresolved_layers_only(problem, reasons):
        return False
    if report is None or report.parameter_members is not None or not _regional_weights(problem):
        return False
    values = {item.name: item.value for item in best.parameters}
    if not reasons and not _coupled_layer(problem, report, values):
        return False
    profiles = _broad_zero_profiles(problem, report)
    return bool(resolved_zero_roughness(problem, values, profiles))


def count_recovery_mode(role, problem, best, report, reasons):
    """A passing prefit keeps the original weights until shared axes are pooled."""
    if role is AutomaticRole.JOINT:
        if not reasons:
            return None
    elif role is AutomaticRole.SINGLE:
        if _requires_precision_recovery(problem, best, report, reasons):
            return "propagated"
    else:
        return None
    return "geometric" if requires_count_recovery(problem, best, report, reasons) else None


def requires_count_recovery(problem, best, report, reasons):
    """A moving cap can mask a count shift. Re-estimate once and require every gate again."""
    sensitive = "count weighting sensitive: "
    allowed = ("optimizer evaluation budget exhausted", "parameter boundary hit")
    if not reasons:
        return _weak_roughness(problem, report)
    if any(reason not in allowed and not reason.startswith(sensitive) for reason in reasons):
        return False
    if _has_count_concern(reasons):
        return True
    if "parameter boundary hit" in reasons and _hits_moving_cap(problem, best, report):
        return True
    return _has_count_concern(count_weighting_concerns(problem, best, report))
