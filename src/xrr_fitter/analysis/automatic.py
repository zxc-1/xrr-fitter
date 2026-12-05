"""Fast automatic quality decisions over persisted analysis evidence."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from xrr_fitter.analysis.boundaries import ZERO_NUISANCE_NAMES, advisory_boundary_hits
from xrr_fitter.analysis.classification import converged_numerical_witness
from xrr_fitter.analysis.profile_paths import profile_support_interval
from xrr_fitter.model.diagnostic_calibration import RESIDUAL_ADVISORY_CODES
from xrr_fitter.model.fitting import candidate_selection_objective
from xrr_fitter.model.search import evaluation_budget_exhausted

SEARCH_UPGRADE_EVIDENCE = frozenset(
    {
        "distinct_equivalent_clusters",
        "profile_path_merge_failed",
        "insufficient_cluster_support",
    }
)
PROFILE_REVIEW_EVIDENCE = frozenset({"primary_profile_open"})


@dataclass(frozen=True, slots=True)
class AutomaticQualityDecision:
    passed: bool
    search_upgrade: bool
    profile_names: tuple[str, ...]
    reasons: tuple[str, ...]


def _failed_decision(reason: str) -> AutomaticQualityDecision:
    return AutomaticQualityDecision(False, True, (), (reason,))


def _blocking_boundaries(problem, best, report):
    hits = report.boundary_hits
    roughness_limits = _roughness_limits(report)
    if not ZERO_NUISANCE_NAMES.intersection(hits) and not roughness_limits:
        return hits
    values = {item.name: item.value for item in best.parameters}
    advisory = advisory_boundary_hits(problem, values, hits)
    resolved = _resolved_lower_roughness(problem, values, roughness_limits)
    return tuple(name for name in hits if name not in (*advisory, *resolved))


def _roughness_limits(report):
    limits = []
    for profile in report.profiles:
        if not profile.name.endswith("roughness_a") or profile.lower_closed or not profile.upper_closed:
            continue
        bounds = profile_support_interval(profile)
        if bounds is not None and bounds[0] == 0.0:
            limits.append(profile.name)
    return tuple(limits)


def _resolved_lower_roughness(problem, values, names):
    fraction = problem.config.confidence.boundary_fraction
    return tuple(
        item.name
        for item in problem.parameter_definitions
        if item.name in names and item.lower == 0.0 and values[item.name] <= fraction * item.upper
    )


def _roughness_profile_names(best, report):
    covariance = report.covariance_evidence
    if covariance is None or covariance.matrix is None:
        return ()
    values = {item.name: item.value for item in best.parameters}
    sigma = np.sqrt(np.diag(covariance.matrix))
    return tuple(
        name
        for name, spread in zip(covariance.names, sigma, strict=True)
        if name.endswith("roughness_a") and values[name] <= 1.96 * spread
    )


def _identifiable_pair(report, pair):
    covariance = report.covariance_evidence
    if covariance is None or covariance.matrix is None:
        return False
    if not set(pair[:2]) <= set(covariance.names):
        return False
    indices = [covariance.names.index(name) for name in pair[:2]]
    return bool(np.all(np.isfinite(covariance.matrix[np.ix_(indices, indices)])))


def _blocking_correlations(report):
    return tuple(
        pair
        for pair in report.strong_correlations
        if not all(name.startswith("instrument.") for name in pair[:2]) and not _identifiable_pair(report, pair)
    )


def _physical_concern(best, report):
    diagnostics = report.diagnostics + tuple(
        item for item in best.diagnostics if item.code not in RESIDUAL_ADVISORY_CODES
    )
    return any(item.code != "nevot_croce_applicability_exceeded" for item in diagnostics)


def _report_concerns(problem, best, report: object) -> tuple[list[str], set[str]]:
    """Keep measured correlations and zero nuisance limits as visible advisories."""
    hits = _blocking_boundaries(problem, best, report)
    correlations = _blocking_correlations(report)
    conditions = (
        (
            report.systematic_residual is None or report.residual_autocorrelation is None,
            "residual diagnostics unavailable",
        ),
        (bool(hits), "parameter boundary hit"),
        (bool(correlations), "strong parameter correlation"),
        (report.systematic_residual or report.residual_autocorrelation, "systematic residual"),
        (_physical_concern(best, report), "physical diagnostic"),
    )
    reasons = [message for present, message in conditions if present]
    implicated = set(hits)
    for first, second, _value in correlations:
        implicated.update((first, second))
    return reasons, implicated


def _evidence_reasons(evidence: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(code for code in evidence if code in SEARCH_UPGRADE_EVIDENCE or code in PROFILE_REVIEW_EVIDENCE)


def _structural_names(names: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(
        name
        for name in names
        if any(fragment in name for fragment in ("thickness", "sld_", "roughness")) or name.startswith("instrument.")
    )


def _profile_names(
    names: tuple[str, ...],
    structural: tuple[str, ...],
    implicated: set[str],
    reasons: list[str],
    limit: int,
) -> tuple[str, ...]:
    """Prefer explicit report parameters, falling back to structural variables."""
    if reasons and not implicated:
        implicated.update(structural)
    return tuple(name for name in names if name in implicated)[:limit]


def _search_upgrade(evidence: tuple[str, ...], budget_exhausted: bool) -> bool:
    return budget_exhausted or any(code in SEARCH_UPGRADE_EVIDENCE for code in evidence)


def _missing_report_decision(evidence: tuple[str, ...]) -> AutomaticQualityDecision:
    failures = tuple(item for item in evidence if item.startswith("analysis_failed:"))
    if failures:
        return AutomaticQualityDecision(False, False, (), failures)
    return _failed_decision("missing quality report")


def _unstable_budget_limit(result):
    best = result.best_candidate
    if not evaluation_budget_exhausted(best.stop_reason):
        return False
    candidates = _final_candidates(result)
    winner = next((i for i, item in enumerate(candidates) if item.candidate_id == best.candidate_id), None)
    return winner is None or not _converged_witness(candidates, winner)


def _final_candidates(result):
    final_ids = next((item.candidate_ids for item in reversed(result.stage_summaries) if item.stage == "E"), ())
    return tuple(item for item in result.candidates if item.candidate_id in final_ids)


def _converged_witness(candidates, winner):
    return converged_numerical_witness(
        tuple(item.unit_vector for item in candidates),
        tuple(candidate_selection_objective(item) for item in candidates),
        tuple(item.valid for item in candidates),
        tuple(item.stop_reason for item in candidates),
        winner,
    )


def assess_automatic_quality(
    problem: object,
    result: object,
    profile_limit: int = 4,
) -> AutomaticQualityDecision:
    """Translate fast report evidence into bounded automatic follow-up work."""
    if profile_limit < 0:
        raise ValueError("profile_limit must be nonnegative")
    best = result.best_candidate
    if best is None or not best.valid:
        return _failed_decision("no valid candidate")
    report = result.uncertainty
    if report is None:
        return _missing_report_decision(result.classification_evidence)

    reasons, implicated = _report_concerns(problem, best, report)
    implicated.update(_roughness_profile_names(best, report))
    evidence = tuple(result.classification_evidence)
    reasons.extend(_evidence_reasons(evidence))
    names = tuple(variable.name for variable in problem.variables)
    profiles = _profile_names(
        names,
        _structural_names(names),
        implicated,
        reasons,
        profile_limit,
    )
    budget_exhausted = _unstable_budget_limit(result)
    if budget_exhausted:
        reasons.append("optimizer evaluation budget exhausted")
    return AutomaticQualityDecision(
        not reasons,
        _search_upgrade(evidence, budget_exhausted),
        profiles,
        tuple(reasons),
    )
