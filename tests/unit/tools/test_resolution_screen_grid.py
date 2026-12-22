from __future__ import annotations

import numpy as np
import pytest

from xrr_fitter.model.data import BeamSpec
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.resolution import gaussian_smear


def test_real_padding_and_interpolation_converge_at_both_endpoints(load_tool_module):
    tool = load_tool_module("benchmark_resolution_screen")
    q = np.geomspace(0.01, 0.2, 901)
    expected = q**2 * (1 + 0.1**2)
    actual = tool.log_grid_screen(q, np.square, 0.1)
    np.testing.assert_allclose(actual, expected, rtol=6e-6)
    np.testing.assert_allclose(tool.log_grid_screen(q, np.ones_like, 0.1), 1.0, atol=1e-14, rtol=0)
    edge = tool.log_grid_screen(q, lambda x: (x > q[-1]).astype(float), 0.02)
    assert edge[-1] > 0.4 and edge[0] == 0.0


def test_interleaved_widths_never_reuse_the_wrong_kernel(load_tool_module):
    grid = load_tool_module("resolution_screen_grid")
    q = np.geomspace(0.02, 0.18, 801)
    widths = (0.02, 0.0, 0.1, 1e-14, 0.02)
    pairs = [grid.compare_relative(q, np.square, r) for r in widths]
    assert [pair.reason for pair in pairs] == ["eligible", "zero_width", "eligible", "width_undersampled", "eligible"]
    for pair, r in zip(pairs, widths, strict=True):
        if pair.reason == "eligible":
            assert pair.kernel_seconds > 0
            np.testing.assert_allclose(pair.approximate, q**2 * (1 + r**2), rtol=5e-6)
        else:
            assert pair.kernel_seconds == 0
            np.testing.assert_array_equal(pair.approximate, pair.exact)
    np.testing.assert_array_equal(pairs[1].exact, q**2)
    np.testing.assert_array_equal(pairs[0].approximate, pairs[-1].approximate)
    assert not np.array_equal(pairs[0].approximate, pairs[2].approximate)


def test_insufficient_sampling_uses_exact_even_when_peak_is_between_nodes(load_tool_module):
    grid = load_tool_module("resolution_screen_grid")
    q = np.geomspace(0.02, 0.18, 401)
    center = np.sqrt(q[170] * q[171])

    def spike(x):
        return 1.0 + np.exp(-((np.log(x / center) / 0.0005) ** 2))

    for x, ideal, reason in (
        (q, spike, "peak_undersampled"),
        (np.delete(q, 43), np.square, "irregular_grid"),
        (np.geomspace(1e-14, 0.18, 401), np.square, "near_zero_q"),
        (np.r_[0.0, q], np.square, "near_zero_q"),
    ):
        pair = grid.compare_relative(x, ideal, 0.03)
        assert pair.reason == reason and pair.kernel_seconds == 0
        np.testing.assert_array_equal(pair.approximate, gaussian_smear(x, ideal, 0.03, emit_warning=False))


@pytest.mark.parametrize(
    ("options", "reason"),
    [
        ({"absolute_sigma_a_inv": 0.0005}, "absolute_width"),
        ({"sigma_q_a_inv": np.linspace(0.0002, 0.0005, 80)}, "point_width"),
        ({"resolution_domain": "theta", "sigma_theta_deg": 0.01}, "theta_domain"),
        ({"beam": BeamSpec("mixed_kalpha"), "relative_sigma": 0.02}, "mixed_wavelength"),
    ],
)
def test_exact_instrument_fallback_uses_all_beam_and_resolution_parameters(load_tool_module, options, reason):
    study = load_tool_module("resolution_screen_study")
    primary, _ = load_tool_module("benchmark_exact_kernel").sample_stacks(4)
    opts = {"beam": BeamSpec("monochromatic"), **options}
    if reason == "mixed_wavelength":
        opts["secondary_stack"] = load_tool_module("benchmark_exact_kernel").sample_stacks(6)[0]
    theta = np.geomspace(0.15, 2.2, 80)
    expected = instrument_reflectivity(theta, primary, **opts, emit_warning=False)
    pair = study.compare_instrument(theta, primary, **opts)
    assert pair.reason == reason and pair.kernel_seconds == 0
    np.testing.assert_array_equal(pair.exact, expected)
    np.testing.assert_array_equal(pair.approximate, expected)


@pytest.mark.parametrize(
    "bad",
    [
        {"relative_sigma": -0.01},
        {"relative_sigma": np.nan},
        {"sigma_q_a_inv": np.array([0.001, -0.002])},
        {"sigma_q_a_inv": np.array([0.001])},
        {"resolution_domain": "theta", "relative_sigma": 0.02},
        {"beam": BeamSpec("mixed_kalpha")},
    ],
)
def test_invalid_inputs_raise_before_domain_rejection(load_tool_module, bad):
    study = load_tool_module("resolution_screen_study")
    primary, _ = load_tool_module("benchmark_exact_kernel").sample_stacks(3)
    with pytest.raises(ValueError):
        study.compare_instrument(np.array([0.2, 0.4]), primary, **bad)


def test_grid_refinement_measures_drift_on_the_same_queries(load_tool_module):
    grid = load_tool_module("resolution_screen_grid")
    q = np.geomspace(0.01, 0.2, 151)
    rows = grid.grid_convergence(q, np.square, 0.1)
    assert [row["refinement"] for row in rows] == [1, 2, 4]
    assert all(row["padding_per_side"] > 0 and abs(row["kernel_mass"] - 1) < 1e-12 for row in rows)
    assert all(row["kernel_log_mean"] < 0 and row["seconds"] > 0 for row in rows)
    assert rows[-1]["max_log10_error"] < rows[0]["max_log10_error"] / 8
    assert rows[-1]["max_log10_change"] < rows[1]["max_log10_change"]
