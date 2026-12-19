"""Measured support and covariance exceptions for weakly determined parameters.

Section 3.3 of the corpus brief replaces point accuracy by "truth inside the reported
uncertainty interval" for any parameter that the truth-point information shows to be
unmeasurable at the acquisition's noise; the SiO2/Si roughness is its example, and a
native oxide between low-contrast neighbours is another.
"""

from __future__ import annotations

import numpy as np

from xrr_fitter.analysis.covariance import covariance_from_matrices
from xrr_fitter.analysis.derivatives import physical_parameter_jacobian
from xrr_fitter.analysis.profile_paths import profile_support_interval
from xrr_fitter.evaluation import encode_physical_vector, statistical_information

# Two-sided 95 % normal quantile, the level of the reported covariance interval below.
NORMAL_95 = 1.959963984540054


def truth_sigmas(problem, truth):
    if truth["objective"] is None:
        return {}
    unit = encode_physical_vector(problem, truth["parameters"])
    names = tuple(item.name for item in problem.variables)
    data, prior, meat = statistical_information(problem, unit)
    evidence = covariance_from_matrices(
        names, data, prior, meat, physical_parameter_jacobian(problem, unit), method="truth_model_score_information"
    )
    return _finite_sigmas(evidence)


def _finite_sigmas(evidence):
    if evidence.matrix is None:
        return {}
    return {
        name: float(sigma) if np.isfinite(sigma) else None
        for name, sigma in zip(evidence.names, np.sqrt(np.diag(evidence.matrix)), strict=True)
    }


def demonstrated_weak(truth_sigma, tolerance):
    """Truth information too weak for ±tolerance: an exact estimator misses it over 5 % of the time."""
    return truth_sigma is not None and NORMAL_95 * truth_sigma > tolerance


def weak_interval_measurement(row, truth_sigma, profiles, *, report=None, dataset_id=None):
    """Only a demonstrated weak parameter may replace point accuracy by support coverage."""
    if row["passed"] or not demonstrated_weak(truth_sigma, row["tolerance"]):
        return row
    name = row["name"]
    if report is not None and report.parameter_members is not None:
        axis = _member_axis(report, name, dataset_id)
        if axis is None:
            return row
        name = report.correlation_names[axis]
    profile, bounds = _reported_support(name, profiles)
    if bounds is None:
        return row
    return row | {
        "passed": bounds[0] <= row["truth"] <= bounds[1],
        "criterion": "reported_support_interval",
        "truth_sigma": truth_sigma,
        "reported_interval": bounds,
        "interval_kind": profile.interval_kind,
        "confidence_level": profile.confidence_level,
    }


def _reported_support(name, profiles):
    profile = next((item for item in profiles if item.name == name), None)
    return profile, None if profile is None else profile_support_interval(profile)


def weak_covariance_measurement(row, truth_sigma, report, definitions, dynamic_uppers, dataset_id):
    """Use an interior normal approximation only when a measured profile is absent."""
    if not _weak_row(row, truth_sigma):
        return row
    if not _covariance_report_usable(report):
        return row
    bounds = _covariance_interval(row, report, definitions, dynamic_uppers, dataset_id)
    if bounds is None:
        return row
    return row | {
        "passed": bounds[0] <= row["truth"] <= bounds[1],
        "criterion": "reported_covariance_interval",
        "truth_sigma": truth_sigma,
        "reported_interval": bounds,
        "interval_kind": "asymptotic_covariance",
        "confidence_level": None,
        "nominal_probability": 0.95,
        "advisory": "weak parameter; covariance normal approximation is not calibrated coverage",
    }


def _weak_row(row, truth_sigma):
    return not row["passed"] and "criterion" not in row and demonstrated_weak(truth_sigma, row["tolerance"])


def _covariance_report_usable(report):
    if report is None or report.systematic_residual is not False or report.residual_autocorrelation is not False:
        return False
    covariance = report.covariance_evidence
    return covariance is not None and covariance.matrix is not None


def _covariance_parameter_index(report, name, dataset_id):
    """Return the covariance axis of a fitted parameter, or None for a derived or fixed one."""
    if report.parameter_members is None:
        names = report.covariance_evidence.names
        return names.index(name) if name in names else None
    return _member_axis(report, name, dataset_id)


def _member_axis(report, name, dataset_id):
    """Resolve a local parameter by ownership, even without a covariance matrix."""
    return next(
        (
            index
            for index, references in enumerate(report.parameter_members)
            if any(ref.dataset_id == dataset_id and ref.parameter_name == name for ref in references)
        ),
        None,
    )


def _covariance_interval(row, report, definitions, dynamic_uppers, dataset_id):
    index = _covariance_parameter_index(report, row["name"], dataset_id)
    if index is None:
        return None
    variance = report.covariance_evidence.matrix[index, index]
    if not np.isfinite(variance):
        return None
    radius = NORMAL_95 * np.sqrt(variance)
    lower, upper = row["value"] - radius, row["value"] + radius
    definition = next(item for item in definitions if item.name == row["name"])
    # Wald intervals that encounter a physical boundary require the measured profile.
    if lower <= definition.lower or upper >= min(definition.upper, dynamic_uppers.get(row["name"], definition.upper)):
        return None
    return float(lower), float(upper)
