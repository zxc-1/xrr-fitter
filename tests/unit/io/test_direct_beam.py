"""The import detects a direct-beam spike at the detector zero, and nothing else.

Every curve below is a lab scan on the recorded 2θ axis: a footprint rise to the
total-reflection plateau (spill angle 0.3° in θ), a critical edge, and seeded
Poisson counts recorded through a ×100 attenuator above 1e5 counts. Only the beam
term differs between the positive and the negative cases.
"""

from __future__ import annotations

import numpy as np
import pytest

from xrr_fitter.io.direct_beam import BEAM_SHARE_LIMIT, detect_direct_beam
from xrr_fitter.model.data import qz_from_two_theta

WAVELENGTH = 1.5406
ANGLES = np.linspace(0.0, 6.0, 601)


def _specular(two_theta: np.ndarray, spill_two_theta: float = 0.6, plateau: float = 3e6) -> np.ndarray:
    footprint = np.minimum(np.abs(two_theta) / spill_two_theta, 1.0)
    edge = 1.0 / (1.0 + (np.maximum(two_theta, 0.0) / 0.64) ** 8)
    return plateau * footprint * edge + 0.3


def _beam(two_theta: np.ndarray, peak: float = 1.5e6, width: float = 0.02, center: float = 0.0) -> np.ndarray:
    return peak * np.exp(-0.5 * ((two_theta - center) / width) ** 2)


def _counts(rate: np.ndarray, seed: int = 7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.where(rate > 1e5, rng.poisson(rate / 100.0) * 100.0, rng.poisson(rate)).astype(float)


def _detect(two_theta: np.ndarray, intensity: np.ndarray, wavelength: float = WAVELENGTH):
    qz, _ = qz_from_two_theta(two_theta, wavelength, 0.0)
    return detect_direct_beam(two_theta, intensity, qz, np.full(two_theta.shape, np.nan))


@pytest.mark.parametrize("seed", (1, 7, 11))
def test_a_spike_at_the_detector_zero_excludes_exactly_the_points_it_dominates(seed) -> None:
    beam = _beam(ANGLES)
    counts = _counts(_specular(ANGLES) + beam, seed)

    found = _detect(ANGLES, counts)

    assert found is not None
    assert found.width_deg == pytest.approx(0.02, rel=0.05)
    assert abs(found.center_deg) <= 0.0025
    assert found.p_value < 1e-12
    # The true beam share falls through 0.1 % between 2θ = 0.08° and 0.09°.
    assert found.cut_deg in (0.08, 0.09)
    np.testing.assert_array_equal(found.excluded, ANGLES < found.cut_deg)
    kept = ~found.excluded
    assert np.all(beam[kept] <= 2.0 * BEAM_SHARE_LIMIT * counts[kept])


@pytest.mark.parametrize("seed", (1, 7, 11))
def test_a_scan_without_beam_keeps_every_point(seed) -> None:
    assert _detect(ANGLES, _counts(_specular(ANGLES), seed)) is None


@pytest.mark.parametrize(
    ("label", "rate"),
    (
        # Footprint-corrected or simulated data: the plateau starts at 2θ = 0 and
        # falls only at the critical edge, followed by a fringe rise.
        ("plateau and edge", 3e6 / (1.0 + (ANGLES / 0.64) ** 8) * (1.0 + 0.3 * np.cos(ANGLES / 0.05)) + 1.0),
        # A spike on a flat plateau falls but never rises again.
        ("spike on plateau", 3e6 / (1.0 + (ANGLES / 0.64) ** 8) + _beam(ANGLES)),
        # A weak beam only bends the footprint rise; nothing falls.
        ("weak shoulder", _specular(ANGLES) + _beam(ANGLES, peak=3e4)),
    ),
)
def test_shapes_without_a_fall_then_rise_below_the_critical_edge_are_not_a_beam(label, rate) -> None:
    assert _detect(ANGLES, _counts(rate)) is None, label


def test_borderline_grid_winner_cannot_mask_points_after_search_correction():
    # A weak bump passes the former fixed-model F test after searching the grid.
    baseline = 200.0 + 40.0 * ANGLES
    noise = np.random.default_rng(123).normal(0.0, 1.0, ANGLES.size)
    observed = baseline + noise + _beam(ANGLES, peak=20.0, width=0.015)
    assert _detect(ANGLES, observed) is None


def test_a_monotonically_falling_curve_is_not_a_beam() -> None:
    angles = np.arange(60) * 0.01
    assert _detect(angles, 1000.0 / (1.0 + np.arange(60))) is None


def test_a_scan_that_starts_away_from_the_detector_zero_is_not_searched() -> None:
    angles = np.linspace(0.1, 6.0, 591)
    assert _detect(angles, _counts(_specular(angles) + _beam(angles, width=0.05))) is None


def test_a_beam_still_dominant_at_the_subcritical_limit_is_refused() -> None:
    """Separating that spike from a critical edge would need the edge itself."""
    assert _detect(ANGLES, _counts(_specular(ANGLES) + _beam(ANGLES, width=0.08))) is None


@pytest.mark.parametrize("center", (-0.01, 0.01, 0.02))
def test_the_spike_center_is_fitted_rather_than_assumed_at_the_recorded_zero(center) -> None:
    found = _detect(ANGLES, _counts(_specular(ANGLES) + _beam(ANGLES, center=center)))

    assert found is not None
    assert found.center_deg == pytest.approx(center, abs=0.0025)
    assert found.width_deg == pytest.approx(0.02, rel=0.05)
    assert found.cut_deg == pytest.approx(center + 0.085, abs=0.011)


def test_a_footprint_that_saturates_inside_the_search_region_still_shows_the_beam() -> None:
    rate = _specular(ANGLES, spill_two_theta=0.1) + _beam(ANGLES)

    found = _detect(ANGLES, _counts(rate))

    assert found is not None
    assert found.width_deg == pytest.approx(0.02, rel=0.05)


def test_the_decision_does_not_depend_on_the_intensity_unit() -> None:
    counts = _counts(_specular(ANGLES) + _beam(ANGLES))

    in_counts = _detect(ANGLES, counts)
    normalized = _detect(ANGLES, counts / 3e6)

    assert in_counts is not None and normalized is not None
    assert normalized.cut_deg == in_counts.cut_deg
    assert normalized.width_deg == pytest.approx(in_counts.width_deg, rel=1e-6)


def test_declared_uncertainties_weight_the_fit() -> None:
    counts = _counts(_specular(ANGLES) + _beam(ANGLES))
    qz, _ = qz_from_two_theta(ANGLES, WAVELENGTH, 0.0)

    found = detect_direct_beam(ANGLES, counts, qz, 10.0 * np.sqrt(np.maximum(counts, 1.0)))

    assert found is not None
    assert found.width_deg == pytest.approx(0.02, rel=0.05)


def test_the_subcritical_region_follows_the_wavelength() -> None:
    """Mo Kα halves the angles of the same qz, so the same search holds a narrower beam."""
    angles = np.linspace(0.0, 3.0, 601)
    rate = _specular(angles, spill_two_theta=0.3) + _beam(angles, width=0.01)

    found = _detect(angles, _counts(rate), wavelength=0.7107)

    assert found is not None
    assert found.width_deg == pytest.approx(0.01, rel=0.05)
    assert found.cut_deg == pytest.approx(0.045, abs=0.006)


def test_a_scan_crossing_zero_excludes_the_negative_side_of_the_beam_too() -> None:
    angles = np.linspace(-0.1, 6.0, 611)
    found = _detect(angles, _counts(_specular(angles) + _beam(angles)))

    assert found is not None
    np.testing.assert_array_equal(found.excluded, angles < found.cut_deg)
    assert found.excluded[0]
