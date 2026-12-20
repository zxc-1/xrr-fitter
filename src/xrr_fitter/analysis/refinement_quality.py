"""Classify existing quality diagnostics by whether more search can help."""

from xrr_fitter.analysis.automatic import SEARCH_UPGRADE_EVIDENCE, AutomaticQualityDecision

SUPPORT_GAPS = {"insufficient_cluster_support", "two_seed_cluster_support"}
RETRY_REASONS = (SEARCH_UPGRADE_EVIDENCE - SUPPORT_GAPS) | {
    "systematic residual",
    "parameter boundary hit",
    "no valid candidate",
}


def _stop_reason(reasons):
    if any(reason.startswith("analysis_failed:") for reason in reasons):
        return "analysis_error"
    if "optimizer evaluation budget exhausted" in reasons:
        return "budget_exhausted"
    return None


def search_reason(decision: AutomaticQualityDecision, *, preview: bool) -> str:
    reasons = set(decision.reasons)
    if stop := _stop_reason(reasons):
        return stop
    if reasons & RETRY_REASONS:
        return "retryable"
    if preview:
        return "preview_only"
    if reasons & SUPPORT_GAPS:
        return "needs_support"
    return "accepted" if decision.passed else "review_only"
