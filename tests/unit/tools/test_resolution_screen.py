from __future__ import annotations

import numpy as np
import pytest


def test_screen_is_never_used_for_reports(load_tool_module) -> None:
    module = load_tool_module("benchmark_resolution_screen")
    cfg = dict(q_only=True, constant_relative=True, peaks_resolved=True, r=0.02)

    assert module.screen_allowed("screen", **cfg)
    for purpose in ("local", "review", "profile", "mcmc", "export"):
        assert not module.screen_allowed(purpose, **cfg)
    assert not module.screen_allowed("screen", **(cfg | {"r": 0.0}))
    for key in ("q_only", "constant_relative", "peaks_resolved"):
        assert not module.screen_allowed("screen", **(cfg | {key: False}))


@pytest.mark.parametrize(
    ("q", "r", "message"),
    (
        (np.array([0.01, 0.021, 0.04]), 0.02, "uniform log q"),
        (np.array([0.01, 0.02, 0.04]), 0.0, "positive"),
        (np.array([0.01, -0.02, 0.04]), 0.02, "positive"),
    ),
)
def test_screen_convolution_rejects_unsupported_grid(load_tool_module, q, r, message) -> None:
    module = load_tool_module("benchmark_resolution_screen")

    with pytest.raises(ValueError, match=message):
        module.log_grid_screen(q, lambda values: values**2, r)


def test_log_grid_screen_matches_exact_gaussian_smear_for_smooth_curve(load_tool_module) -> None:
    module = load_tool_module("benchmark_resolution_screen")
    q = np.geomspace(0.005, 0.5, 1200)
    r = 0.02

    def ideal(values):
        return np.exp(-3.0 * values) + 0.2 * values**2

    exact = module.exact_gaussian_smear(q, ideal, r)
    screened = module.log_grid_screen(q, ideal, r)

    np.testing.assert_allclose(screened[40:-40], exact[40:-40], rtol=4e-4, atol=2e-8)


def test_screen_report_keeps_exact_values_for_decision(load_tool_module) -> None:
    module = load_tool_module("benchmark_resolution_screen")

    report = module.build_comparison_report(
        q=np.array([0.01, 0.02]),
        exact=np.array([1.0, 0.5]),
        approximate=np.array([1.1, 0.4]),
        exact_seconds=2.0,
        approximate_seconds=1.0,
        top_k=1,
    )

    assert report["decision_source"] == "exact"
    assert report["top_k_retained"] == 1
    assert report["max_absolute_error"] == pytest.approx(0.1)


def test_report_records_candidate_objective_ranking_retention(load_tool_module) -> None:
    module = load_tool_module("benchmark_resolution_screen")

    report = module.build_comparison_report(
        q=np.array([0.01, 0.02, 0.03]),
        exact=np.array([1.0, 0.5, 0.2]),
        approximate=np.array([0.9, 0.6, 0.1]),
        exact_seconds=2.0,
        approximate_seconds=1.0,
        top_k=1,
        candidate_exact_scores=np.array([0.1, 0.2, 0.3, 0.4]),
        candidate_approximate_scores=np.array([0.3, 0.1, 0.2, 0.4]),
        candidate_top_k=2,
    )

    assert report["candidate_top_k_retained"] == 1
    assert report["candidate_top_k_retention_fraction"] == pytest.approx(0.5)


def test_screen_kernel_direction_and_single_peak_location(load_tool_module) -> None:
    module = load_tool_module("benchmark_resolution_screen")
    q = np.geomspace(0.03, 0.3, 3001)
    peak_center = 0.11

    def ideal(values):
        return np.exp(-(((np.log(values) - np.log(peak_center)) / 0.025) ** 2))

    t, weights = module._screen_kernel(0.05, float(np.diff(np.log(q))[0]))

    assert np.trapezoid(t * weights, t) < 0.0
    exact = module.exact_gaussian_smear(q, ideal, 0.05)
    screened = module.log_grid_screen(q, ideal, 0.05)
    assert q[int(np.argmax(screened))] == pytest.approx(q[int(np.argmax(exact))], rel=0.02)
