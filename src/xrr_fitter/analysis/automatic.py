"""Fast automatic quality decisions over persisted analysis evidence."""

from __future__ import annotations

from dataclasses import dataclass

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
    absorption_names: tuple[str, ...]
    profile_names: tuple[str, ...]
    reasons: tuple[str, ...]


def _failed_decision(reason: str) -> AutomaticQualityDecision:
    return AutomaticQualityDecision(False, True, (), (), (reason,))


def _report_concerns(report: object) -> tuple[list[str], set[str]]:
    """Collect report failures and parameters named directly by the report."""
    reasons: list[str] = []
    implicated: set[str] = set()
    if report.systematic_residual is None or report.residual_autocorrelation is None:
        reasons.append("residual diagnostics unavailable")
    if report.boundary_hits:
        reasons.append("parameter boundary hit")
        implicated.update(report.boundary_hits)
    if report.strong_correlations:
        reasons.append("strong parameter correlation")
        for first, second, _value in report.strong_correlations:
            implicated.update((first, second))
    if report.systematic_residual or report.residual_autocorrelation:
        reasons.append("systematic residual")
    if report.diagnostics:
        reasons.append("physical diagnostic")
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


def _absorption_names(
    names: tuple[str, ...],
    report: object,
    evidence: tuple[str, ...],
) -> tuple[str, ...]:
    return tuple(
        name
        for name in names
        if name.endswith(".sld_imag_a2")
        and (report.systematic_residual or any(code in SEARCH_UPGRADE_EVIDENCE for code in evidence))
    )


def _search_upgrade(evidence: tuple[str, ...], budget_exhausted: bool) -> bool:
    return budget_exhausted or any(code in SEARCH_UPGRADE_EVIDENCE for code in evidence)


def _missing_report_decision(evidence: tuple[str, ...]) -> AutomaticQualityDecision:
    failures = tuple(item for item in evidence if item.startswith("analysis_failed:"))
    if failures:
        return AutomaticQualityDecision(False, False, (), (), failures)
    return _failed_decision("missing quality report")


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

    reasons, implicated = _report_concerns(report)
    evidence = tuple(result.classification_evidence)
    reasons.extend(_evidence_reasons(evidence))
    names = tuple(variable.name for variable in problem.variables)
    definition_names = tuple(definition.name for definition in problem.parameter_definitions)
    profiles = _profile_names(
        names,
        _structural_names(names),
        implicated,
        reasons,
        profile_limit,
    )
    absorption = _absorption_names(
        definition_names,
        report,
        evidence,
    )
    budget_exhausted = evaluation_budget_exhausted(best.stop_reason)
    if budget_exhausted:
        reasons.append("optimizer evaluation budget exhausted")
    return AutomaticQualityDecision(
        not reasons,
        _search_upgrade(evidence, budget_exhausted),
        absorption,
        profiles,
        tuple(reasons),
    )
