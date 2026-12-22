"""Sampling requirements for experimental relative-q coarse scores."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
from scipy.signal import find_peaks

from xrr_fitter.model.fit_intent import GRID_GH
from xrr_fitter.physics import parratt

type Curve = Callable[[np.ndarray], np.ndarray]

# Conservative experimental limits, not new instrument validation rules.
Q_FLOOR = 1e-10
MAX_R = 0.1
MIN_SIGMA_SAMPLES = 2
MIN_PEAK_SAMPLES = 3
MIN_FRINGE_SAMPLES = 6
PROBE_FACTOR = 4
PEAK_PROMINENCE_DECADES = 0.05
MAX_PADDING = 65536


def log_spacing(q: np.ndarray) -> float | None:
    if q.size < 3:
        return None
    steps = np.diff(np.log(q))
    if np.any(steps <= 0.0) or not np.allclose(steps, steps[0], rtol=2e-8, atol=2e-12):
        return None
    return float(np.mean(steps))


def kernel_half_width(r: float) -> float:
    # At the upper experimental bound, -8*r would truncate at only -5.5 sigma in q.
    return -math.log1p(-8.0 * r) if r <= MAX_R else 8.0 * r


def evaluate_ideal(ideal: Curve, values: np.ndarray) -> np.ndarray:
    curve = np.asarray(ideal(values), dtype=float)
    if curve.shape != values.shape or np.any(~np.isfinite(curve)):
        raise ValueError("ideal_reflectivity must return finite values with q shape")
    return curve


def _restriction(q: np.ndarray, r: float) -> str | None:
    if r == 0.0:
        return "zero_width"
    if r > MAX_R:
        return "outside_width_study"
    if np.any(q <= Q_FLOOR):
        return "near_zero_q"
    spacing = log_spacing(q)
    if spacing is None:
        return "irregular_grid"
    if r < MIN_SIGMA_SAMPLES * spacing:
        return "width_undersampled"
    if kernel_half_width(r) / spacing > MAX_PADDING - 1:
        return "padding_budget"
    return None


def _peak_samples(q: np.ndarray, ideal: Curve) -> float | None:
    # A denser independent probe catches narrow maxima between input samples.
    fine = np.geomspace(q[0], q[-1], (q.size - 1) * PROBE_FACTOR + 1)
    signal = np.log10(np.maximum(evaluate_ideal(ideal, fine), 1e-300))
    _, properties = find_peaks(signal, prominence=PEAK_PROMINENCE_DECADES, width=(None, None))
    widths = properties["widths"]
    return float(np.min(widths) / PROBE_FACTOR) if widths.size else None


def screen_eligibility(
    q: np.ndarray,
    ideal: Curve,
    r: float,
    *,
    restriction: str | None = None,
    depth_a: float = 0.0,
) -> tuple[str | None, float | None]:
    values = np.asarray(q, dtype=float)
    reason = restriction or _restriction(values, r)
    if reason:
        return reason, None
    # Weak fringes can evade prominence and fourth-difference checks at the
    # same time. Bound the phase step q*d on the coarsest source interval,
    # using the full expanded film (including every period) for each trial.
    if depth_a > math.tau / (MIN_FRINGE_SAMPLES * float(np.max(np.diff(values)))):
        return "fringe_undersampled", None
    samples = _peak_samples(values, ideal)
    return ("peak_undersampled" if samples is not None and samples < MIN_PEAK_SAMPLES else None), samples


def _instrument_restriction(beam, resolution, point) -> str | None:
    domain, relative, absolute, angular = resolution
    if beam.kind != "monochromatic":
        return "mixed_wavelength"
    if domain != "q" or angular != 0.0:
        return "theta_domain"
    if point is not None:
        return "point_width"
    if absolute != 0.0:
        return "absolute_width"
    if not math.isfinite(relative) or relative < 0.0:
        raise ValueError("relative_sigma must be finite and nonnegative")
    return None


def screen_reason(q, stack, beam, resolution, point) -> str | None:
    """Check this candidate's instrument and sampling before touching the screen kernel."""
    reason = _instrument_restriction(beam, resolution, point)
    if reason:
        return reason
    if q.size < 600:
        return "short_grid"
    if q.size > 2500 or q[-1] - q[0] < 0.1 * q[-1]:
        return "outside_grid_study"
    with np.errstate(over="ignore"):
        depth = float(np.sum(stack.thickness_a[1:-1]))
    return screen_eligibility(q, lambda x: parratt.parratt_reflectivity(x, stack), resolution[1], depth_a=depth)[0]


def try_screen(q, stack, beam, resolution, point, record):
    reason = screen_reason(q, stack, beam, resolution, point)
    if reason is not None:
        record(reason)
        return None
    curve = parratt.screen_grid_reflectivity(q, stack, resolution[1])
    record(GRID_GH)
    return curve
