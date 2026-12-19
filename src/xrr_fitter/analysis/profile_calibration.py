"""Eligibility and total-to-display scaling for profile thresholds."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
from scipy.stats import chi2

from xrr_fitter.analysis.covariance import problem_covariance
from xrr_fitter.analysis.diagnostics import build_residual_evidence
from xrr_fitter.evaluation import evaluate_model
from xrr_fitter.model.fitting import FitEvaluationContext


def _unavailable_reason(problem, covariance, residual) -> str | None:
    if problem.scale_prior_center is not None or any(item.prior is not None for item in problem.parameter_definitions):
        return "prior_present"
    if covariance.matrix is None:
        return covariance.unavailable_reason
    return _diagnostic_reason(residual)


def _diagnostic_reason(residual) -> str | None:
    if not residual.executed:
        return residual.unavailable_reason
    blocking_physics = any(item.code != "nevot_croce_applicability_exceeded" for item in residual.diagnostics)
    if any((residual.systematic, residual.autocorrelation, blocking_physics)):
        return "residual_diagnostics_failed"
    return None


def _calibration_evidence(problem, unit, residual, covariance):
    if problem.config.noise_model == "robust_log":
        return "robust_objective_is_not_a_likelihood", ()
    if residual is None:
        evaluation = evaluate_model(problem, unit)
        values = np.full(problem.data.fit_mask.shape, np.nan)
        if evaluation.valid:
            values[problem.data.fit_mask] = evaluation.fit_residuals
        residual = build_residual_evidence(problem, values, evaluation.diagnostics)
    if covariance is None:
        covariance = problem_covariance(problem, unit, (residual,))
    return _unavailable_reason(problem, covariance, residual), covariance.unidentifiable_names


def problem_profile_options(
    problem: FitEvaluationContext,
    unit: np.ndarray,
    *,
    residual_evidence=None,
    covariance_evidence=None,
) -> dict[str, object]:
    reason, excluded = _calibration_evidence(problem, unit, residual_evidence, covariance_evidence)
    options = _options(problem.objective_point_count, reason)
    if reason is None and excluded:
        options["excluded_axes"] = excluded
    return options


def _options(count, reason):
    metadata = {
        "interval_kind": "likelihood_ratio" if reason is None else "loss_support",
        "confidence_level": 0.95 if reason is None else None,
        "method": "chi_square_1df_asymptotic" if reason is None else "objective_tolerance",
        "unavailable_reason": reason,
        "objective_point_count": count,
    }
    delta = float(chi2.ppf(0.95, 1)) / count if reason is None else None
    return {"objective_delta": delta, "interval_options": metadata}


def axis_profile_options(options, *names):
    """Choose a threshold before the scan, without changing sibling plans."""
    selected = dict(options)
    excluded = selected.pop("excluded_axes", ())
    if set(names).intersection(excluded):
        return _options(selected["interval_options"]["objective_point_count"], "profile_axis_unidentifiable")
    return selected


def _trace_reason(profile):
    if not np.all(np.isfinite(profile.objectives)):
        return "nonfinite_profile_trace"
    if np.any(np.diff(profile.values) <= 0):
        return "nonmonotonic_profile_coordinates"
    if not (profile.lower_closed and profile.upper_closed):
        return "open_profile_support"
    included = np.flatnonzero(profile.objectives <= profile.objective_threshold)
    if included.size == 0:
        return "empty_profile_support"
    if np.any(np.diff(included) > 1):
        return "disjoint_profile_support"
    if included[0] == 0 or included[-1] == profile.values.size - 1:
        return "unbracketed_profile_support"
    return None


def qualify_profile(profile):
    """Keep the measured trace and level even when no two-sided LR interval exists."""
    if profile.interval_kind != "likelihood_ratio":
        return profile
    reason = _trace_reason(profile)
    if reason is None:
        return profile
    return replace(profile, interval_kind="loss_support", confidence_level=None, unavailable_reason=reason)
