"""Fast automatic quality decisions over persisted analysis evidence."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from xrr_fitter.analysis.bootstrap_samples import bootstrap_failure_blocks
from xrr_fitter.analysis.boundaries import ZERO_NUISANCE_NAMES, advisory_boundary_hits
from xrr_fitter.analysis.classification import converged_numerical_witness
from xrr_fitter.analysis.roughness_quality import (
    resolved_cap_roughness,
    resolved_roughness_profile,
    resolved_zero_roughness,
    roughness_domain_limits,
    roughness_profile_names,
)
from xrr_fitter.model.diagnostic_calibration import RESIDUAL_ADVISORY_CODES
from xrr_fitter.model.fitting import candidate_selection_objective
from xrr_fitter.model.search import evaluation_budget_exhausted

SEARCH_UPGRADE_EVIDENCE = frozenset(
    {
        "distinct_equivalent_clusters",
        "profile_path_merge_failed",
        "insufficient_cluster_support",
        "invalid_candidate_evidence",
        "missing_candidate_clusters",
        "no_active_candidates",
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


def _axis_references(report, name):
    return report.parameter_members[report.correlation_names.index(name)]


def _owned_names(report, name):
    """Read local parameter identities without relabeling shared numerical axes."""
    if report.parameter_members is None:
        return (name,)
    if len(report.member_residuals) != 1:
        raise ValueError("joint automatic quality requires exactly one owned member")
    dataset_id = report.member_residuals[0].dataset_id
    return tuple(
        reference.parameter_name for reference in _axis_references(report, name) if reference.dataset_id == dataset_id
    )


def _nuisance_axis(report, name):
    names = (
        (name,)
        if report.parameter_members is None
        else tuple(reference.parameter_name for reference in _axis_references(report, name))
    )
    return all(value.startswith("instrument.") for value in names)


def _blocking_boundaries(problem, best, report):
    hits = _local_boundary_hits(report)
    profiles = _roughness_profiles(report)
    if not ZERO_NUISANCE_NAMES.intersection(hits) and not profiles:
        return hits
    values = {item.name: item.value for item in best.parameters}
    cleared = (*advisory_boundary_hits(problem, values, hits), *resolved_zero_roughness(problem, values, profiles))
    remaining = tuple(name for name in hits if name not in cleared)
    capped = resolved_cap_roughness(problem, best, profiles, remaining)
    return tuple(name for name in remaining if name not in capped)


def _local_boundary_hits(report):
    return tuple(local for name in report.boundary_hits for local in _owned_names(report, name))


def _roughness_profiles(report):
    return {
        name: profile
        for profile in report.profiles
        for name in _owned_names(report, profile.name)
        if name.endswith("roughness_a")
    }


def _unresolved_roughness_profiles(problem, best, report):
    profiles = _roughness_profiles(report)
    required = set(roughness_profile_names(problem, best, _roughness_spreads(report))) | set(profiles)
    values = {item.name: item.value for item in best.parameters}
    domain = roughness_domain_limits(problem, profiles, values)
    return tuple(
        name
        for name in values
        if name in required
        and (name not in profiles or not resolved_roughness_profile(profiles[name], values[name], domain.get(name)))
    )


def _roughness_spreads(report):
    covariance = report.covariance_evidence
    if covariance is None or covariance.matrix is None:
        return {}
    sigma = np.sqrt(np.diag(covariance.matrix))
    return {
        local: spread
        for name, spread in zip(covariance.names, sigma, strict=True)
        for local in _owned_names(report, name)
        if local.endswith("roughness_a") and np.isfinite(spread)
    }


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
        if not all(_nuisance_axis(report, name) for name in pair[:2]) and not _identifiable_pair(report, pair)
    )


def _physical_concern(best, report):
    diagnostics = report.diagnostics + tuple(
        item for item in best.diagnostics if item.code not in RESIDUAL_ADVISORY_CODES
    )
    return any(item.code != "nevot_croce_applicability_exceeded" for item in diagnostics)


def _unidentified_structure(problem, best, report):
    """Name structural axes without first-order information, except resolved physical zeros.

    A roughness enters the reflectivity through sigma squared, so its first-order
    information vanishes exactly at zero and the local rank test cannot see the
    curvature that bounds it. A fixed-Å profile that resolves that zero is the
    evidence for the coordinate; every other unidentified structural axis blocks.
    """
    covariance = report.covariance_evidence
    if covariance is None:
        return ()
    names = tuple(
        dict.fromkeys(
            local
            for name in covariance.unidentifiable_names
            for local in _owned_names(report, name)
            if not local.startswith("instrument.")
        )
    )
    if covariance.matrix is not None:
        # Structural rank deficiency withholds the matrix, so a structural name listed
        # beside one is a roughness limit; the boundary evidence decides it.
        listed = set(_local_boundary_hits(report))
        names = tuple(name for name in names if name not in listed)
    profiles = _roughness_profiles(report)
    if not profiles.keys() & set(names):
        return names
    values = {item.name: item.value for item in best.parameters}
    resolved = set(resolved_zero_roughness(problem, values, profiles))
    return tuple(name for name in names if name not in resolved)


def _covariance_failures(report):
    covariance = report.covariance_evidence
    if covariance is None or covariance.unavailable_reason is None:
        return ()
    reason = covariance.unavailable_reason
    failures = ("EvaluationConstraintError:", "StatisticalUnavailableError:", "FloatingPointError:", "LinAlgError:")
    return ("analysis_failed:covariance:" + reason,) if reason.startswith(failures) else ()


def _coupled_nuisance(report):
    covariance = report.covariance_evidence
    return covariance is not None and covariance.unavailable_reason == "unidentifiable_nuisance_constraint_coupling"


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
        (bootstrap_failure_blocks(report), "bootstrap failure rate exceeds 20%"),
    )
    reasons = [message for present, message in conditions if present]
    reasons.extend(_covariance_failures(report))
    implicated = set(hits)
    if _coupled_nuisance(report):
        reasons.append("unidentifiable nuisance constraint coupling")
        # The covariance evidence names the unresolved source, not its targets.
        implicated.update(item.name for item in problem.variables if not item.name.startswith("instrument."))
    unidentified = _unidentified_structure(problem, best, report)
    if unidentified:
        reasons.append("unidentifiable structural parameters: " + ", ".join(unidentified))
        implicated.update(unidentified)
    for first, second, _value in correlations:
        implicated.update(_owned_names(report, first))
        implicated.update(_owned_names(report, second))
    return reasons, implicated


def _evidence_reasons(evidence: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(code for code in evidence if _blocking_evidence(code))


def _blocking_evidence(code):
    return code in SEARCH_UPGRADE_EVIDENCE or code in PROFILE_REVIEW_EVIDENCE or code.startswith("analysis_failed:")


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
    if result.uncertainty.parameter_members is not None:
        # A matching local projection cannot certify the other joint dimensions.
        return "optimizer_budget_exhausted_stable" not in result.classification_evidence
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
    unresolved = _unresolved_roughness_profiles(problem, best, report)
    implicated.update(unresolved)
    reasons.extend("unresolved roughness profile: " + name for name in unresolved)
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
