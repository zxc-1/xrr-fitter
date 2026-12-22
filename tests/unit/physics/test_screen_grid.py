"""Synthetic checks for the internal, screen-only q-grid approximation."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest

from xrr_fitter.model.slab_stack import PeriodicSpan, SlabStack
from xrr_fitter.physics import parratt
from xrr_fitter.physics.resolution import C_RULES, smear_parratt_q


def _multilayer(scale: float = 1.0) -> SlabStack:
    return SlabStack(
        np.array([0.0] + [28.0, 42.0] * 20 + [0.0]) * scale,
        [0j] + [55e-6 + 1.4e-6j, 20e-6 + 0.2e-6j] * 20 + [24e-6 + 0.3e-6j],
        [2.5, 4.0] + [3.0, 4.0] * 19 + [5.0],
        (PeriodicSpan(1, 2, 20),),
    )


def test_screen_uses_the_exact_quadrature_rules() -> None:
    for screen, exact in zip(parratt._screen_rules(), C_RULES, strict=True):
        np.testing.assert_array_equal(screen, exact)


@pytest.mark.parametrize("size", [600, 1200])
@pytest.mark.parametrize("sigma", [0.02, 0.1])
def test_screen_preserves_shape_and_tracks_periodic_smearing(size: int, sigma: float) -> None:
    q = np.geomspace(0.012, 0.16, 2 * size)[::2].reshape(10, -1)
    stack = _multilayer()
    exact = smear_parratt_q(q, stack, sigma, emit_warning=False)
    result = parratt.screen_grid_reflectivity(q, stack, sigma)
    assert result.shape == q.shape and result.dtype == np.float64
    assert np.all(np.isfinite(result)) and np.all(result >= 0.0)
    np.testing.assert_allclose(result, exact, rtol=1e-7, atol=1e-14)
    np.testing.assert_array_equal(smear_parratt_q(q, stack, sigma, emit_warning=False), exact)


@pytest.mark.parametrize(
    ("scale", "sigma", "index"),
    [
        (0.9891237791913476, 0.09187140988689786, 298),
        (1.017063013950208, 0.07168634485805421, 264),
        (0.9833835622698459, 0.04431426471217353, 382),
    ],
)
def test_screen_recomputes_ambiguous_33_vs_65_decisions(scale: float, sigma: float, index: int) -> None:
    # With unguarded four-point interpolation the first case jumps from 0.40109 to 0.38806.
    q = np.geomspace(0.012, 0.16, 600)
    stack = _multilayer(scale)
    exact = smear_parratt_q(q, stack, sigma, emit_warning=False)
    result = parratt.screen_grid_reflectivity(q, stack, sigma)
    assert result[index] == exact[index]
    np.testing.assert_allclose(result, exact, rtol=1e-7, atol=1e-14)


def test_screen_handles_sharp_critical_edge_and_concurrent_calls() -> None:
    stack = SlabStack([0, 0], [0j, 24e-6], [0])
    q = np.geomspace(0.012, 0.16, 600)
    exact = smear_parratt_q(q, stack, 0.1, emit_warning=False)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: parratt.screen_grid_reflectivity(q, stack, 0.1), range(8)))
    np.testing.assert_allclose(results[0], exact, rtol=1e-7, atol=1e-14)
    for result in results[1:]:
        np.testing.assert_array_equal(result, results[0])


def test_screen_resolves_weak_substrate_edge_beneath_a_film() -> None:
    # The film attenuates the cusp enough for a smooth fourth-difference estimate to miss it.
    stack = SlabStack([0, 467, 0], [0j, 2.8691499538230273e-5, 24e-6], [1, 1])
    q = np.geomspace(0.02037025351745963, 0.15029221128216838, 1200)
    sigma = 0.04516077267384765
    result = parratt.screen_grid_reflectivity(q, stack, sigma)
    exact = smear_parratt_q(q, stack, sigma, emit_warning=False)
    np.testing.assert_allclose(result, exact, rtol=1e-7, atol=1e-14)


def test_folded_node_at_zero_does_not_force_the_entire_scan_to_exact() -> None:
    # The leftmost 33-point node lies at zero, outside a centered interpolation stencil.
    sigma = -1.0 / (np.sqrt(2.0) * C_RULES[1][0][0])
    q = np.geomspace(0.012, 0.16, 600)
    stack = _multilayer()
    exact = smear_parratt_q(q, stack, sigma, emit_warning=False)
    result = parratt.screen_grid_reflectivity(q, stack, sigma)
    assert np.any(result != exact)
    np.testing.assert_allclose(result, exact, rtol=1e-7, atol=1e-14)


@pytest.mark.parametrize("sigma", [0.0, -0.01, 0.1001, np.nan, np.inf])
def test_screen_rejects_invalid_width(sigma: float) -> None:
    with pytest.raises(ValueError, match="relative_sigma"):
        parratt.screen_grid_reflectivity(np.geomspace(0.012, 0.16, 600), _multilayer(), sigma)


@pytest.mark.parametrize("bad", [0.0, -0.01, np.nan, np.inf, 0.012])
def test_screen_rejects_invalid_q(bad: float) -> None:
    q = np.geomspace(0.012, 0.16, 600)
    q[1] = bad
    with pytest.raises(ValueError, match="qz_a_inv"):
        parratt.screen_grid_reflectivity(q, _multilayer(), 0.02)


def test_screen_rejects_short_scan_and_excessive_grid_before_allocation() -> None:
    with pytest.raises(ValueError, match="600"):
        parratt.screen_grid_reflectivity(np.geomspace(0.012, 0.16, 599), _multilayer(), 0.02)
    with pytest.raises(ValueError, match="grid"):
        parratt.screen_grid_reflectivity(np.geomspace(0.12, 0.120000001, 600), _multilayer(), 0.02)


def test_screen_reports_nonfinite_parratt_arithmetic() -> None:
    with pytest.raises(FloatingPointError, match="nonfinite Parratt"):
        parratt.screen_grid_reflectivity(np.geomspace(1e155, 2e155, 600), _multilayer(), 0.02)
