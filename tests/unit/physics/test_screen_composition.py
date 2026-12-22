"""Only adequately sampled relative-q screening may leave the exact path."""

import numpy as np
import pytest

from xrr_fitter.model.data import BeamSpec
from xrr_fitter.physics import parratt, reflectivity


@pytest.fixture
def scan():
    from types import SimpleNamespace

    from tests.unit.physics.test_screen_grid import _multilayer

    q = np.geomspace(0.012, 0.16, 600)
    theta = np.rad2deg(np.arcsin(q * BeamSpec("monochromatic").wavelength_a / (4 * np.pi)))
    return SimpleNamespace(q=q, theta=theta, stack=_multilayer())


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ({"relative_sigma": 0.0}, "zero_width"),
        ({"relative_sigma": 1e-14}, "width_undersampled"),
        ({"relative_sigma": 0.11}, "outside_width_study"),
        ({"absolute_sigma_a_inv": 0.001}, "absolute_width"),
        ({"sigma_q_a_inv": np.full(600, 0.002)}, "point_width"),
        ({"relative_sigma": 0.0, "resolution_domain": "theta", "sigma_theta_deg": 0.01}, "theta_domain"),
    ],
)
def test_unsupported_widths_use_exact_instrument(scan, change, expected):
    options = dict(relative_sigma=0.02, emit_warning=False) | change
    args = (scan.theta, scan.stack, BeamSpec("monochromatic"))
    baseline = reflectivity.instrument_reflectivity(*args, **options)
    notes = []
    screened = reflectivity.instrument_reflectivity(*args, **options, screen_decision=notes.append)
    assert notes == [expected]
    np.testing.assert_array_equal(screened, baseline)


def test_default_exact_and_only_explicit_screen_uses_grid(scan, monkeypatch):
    args = (scan.theta, scan.stack, BeamSpec("monochromatic"))
    opts = dict(relative_sigma=0.02, scale=1.8, background=1e-7, footprint_spill_angle_deg=0.4, emit_warning=False)
    calls = []
    original = parratt.screen_grid_reflectivity

    def observed(q, stack, r):
        calls.append(r)
        return original(q, stack, r)

    monkeypatch.setattr(parratt, "screen_grid_reflectivity", observed)
    baseline = reflectivity.instrument_reflectivity(*args, **opts)
    assert not calls
    notes = []
    screened = reflectivity.instrument_reflectivity(*args, **opts, screen_decision=notes.append)
    assert calls == [0.02] and notes == ["grid-gh-v1"]
    np.testing.assert_allclose(screened, baseline, atol=1e-14, rtol=1e-7)


def test_irregular_or_mixed_never_substitutes_grid(scan):
    beam = BeamSpec("monochromatic")
    mixed = BeamSpec("mixed_kalpha")
    irregular = scan.theta.copy()
    irregular[8] += 0.00003
    for theta, source, secondary, reason in [
        (irregular, beam, None, "irregular_grid"),
        (scan.theta[:300], beam, None, "short_grid"),
        (scan.theta, mixed, scan.stack, "mixed_wavelength"),
    ]:
        args = (theta, scan.stack, source, secondary)
        opts = dict(relative_sigma=0.02, emit_warning=False)
        notes = []
        trial = reflectivity.instrument_reflectivity(*args, **opts, screen_decision=notes.append)
        assert notes == [reason]
        np.testing.assert_array_equal(trial, reflectivity.instrument_reflectivity(*args, **opts))


def test_invalid_width_cannot_be_screened(scan):
    with pytest.raises(ValueError, match="relative_sigma"):
        reflectivity.instrument_reflectivity(
            scan.theta, scan.stack, BeamSpec("monochromatic"), relative_sigma=-0.01, screen_decision=print
        )


def test_peak_probe_rejects_unresolved_fringe(scan, monkeypatch):
    middle = np.sqrt(scan.q[210] * scan.q[211])
    monkeypatch.setattr(
        parratt, "parratt_reflectivity", lambda q, stack: 1 + np.exp(-((np.log(q / middle) / 0.001) ** 2))
    )
    records = []
    reflectivity.instrument_reflectivity(
        scan.theta,
        scan.stack,
        BeamSpec("monochromatic"),
        relative_sigma=0.02,
        screen_decision=records.append,
        emit_warning=False,
    )
    assert records == ["peak_undersampled"]


@pytest.mark.parametrize("depth", [100000.0, 99550.0, 25000.0])
def test_weak_contrast_fringes_need_phase_sampling_even_without_visible_peaks(depth):
    from xrr_fitter.model.slab_stack import SlabStack

    q = np.geomspace(0.04, 0.49, 600)
    beam = BeamSpec("monochromatic")
    theta = np.rad2deg(np.arcsin(q * beam.wavelength_a / (4 * np.pi)))
    stack = SlabStack([0, depth, 0], [0j, 1e-5 + 0j, 1.02e-5 + 0j], [0.0, 0.0])
    opts = dict(relative_sigma=0.02, emit_warning=False)
    exact = reflectivity.instrument_reflectivity(theta, stack, beam, **opts)
    notes = []
    trial = reflectivity.instrument_reflectivity(theta, stack, beam, screen_decision=notes.append, **opts)
    assert notes == ["fringe_undersampled"]
    np.testing.assert_array_equal(trial, exact)


def test_phase_guard_uses_total_stack_depth_at_each_candidate(scan):
    from dataclasses import replace

    layers = scan.stack.thickness_a
    events = []
    for scale in (1.0, 2.0, 1.0):
        stack = replace(scan.stack, thickness_a=scale * layers)
        reflectivity.instrument_reflectivity(
            scan.theta,
            stack,
            BeamSpec("monochromatic"),
            relative_sigma=0.02,
            screen_decision=events.append,
            emit_warning=False,
        )
    assert events == ["grid-gh-v1", "fringe_undersampled", "grid-gh-v1"]
