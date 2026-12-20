from types import SimpleNamespace

import pytest


@pytest.mark.parametrize(
    "preview,reasons,expected",
    [
        (True, ("insufficient_cluster_support", "profiles_skipped"), "preview_only"),
        (True, ("systematic residual", "insufficient_cluster_support"), "retryable"),
        (False, ("insufficient_cluster_support",), "needs_support"),
        (False, ("residual diagnostics unavailable",), "review_only"),
        (False, ("analysis_failed: profile",), "analysis_error"),
        (False, ("distinct_equivalent_clusters",), "retryable"),
        (False, ("optimizer evaluation budget exhausted",), "budget_exhausted"),
        (False, (), "accepted"),
    ],
)
def test_quality_uses_existing_diagnostics_not_sample_costs(preview, reasons, expected):
    from xrr_fitter.analysis.refinement_quality import search_reason

    assert search_reason(SimpleNamespace(reasons=reasons, passed=not reasons), preview=preview) == expected
