"""Offline log-q quadrature, with an exact counterpart for every candidate."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from time import perf_counter

import numpy as np
from scipy.signal import find_peaks

from xrr_fitter.physics.resolution import gaussian_smear

type Curve = Callable[[np.ndarray], np.ndarray]

# Conservative experimental limits, not new instrument validation rules.
Q_FLOOR = 1e-10
MAX_R = 0.1
MIN_SIGMA_SAMPLES = 2
MIN_PEAK_SAMPLES = 3
PROBE_FACTOR = 4
PEAK_PROMINENCE_DECADES = 0.05
MAX_PADDING = 65536


@dataclass(frozen=True)
class Comparison:
    exact: np.ndarray
    approximate: np.ndarray
    reason: str
    exact_seconds: float
    screen_seconds: float
    kernel_seconds: float
    min_peak_samples: float | None


def _log_spacing(q: np.ndarray) -> float | None:
    if q.size < 3:
        return None
    steps = np.diff(np.log(q))
    if np.any(steps <= 0.0) or not np.allclose(steps, steps[0], rtol=2e-8, atol=2e-12):
        return None
    return float(np.mean(steps))


def _validated_log_grid(q: np.ndarray, r: float) -> tuple[np.ndarray, float]:
    values = np.asarray(q, dtype=float)
    if values.ndim != 1 or values.size < 3 or np.any(~np.isfinite(values)) or np.any(values <= 0.0):
        raise ValueError("q grid must be positive")
    if not math.isfinite(r) or r <= 0.0:
        raise ValueError("relative width must be positive")
    spacing = _log_spacing(values)
    if spacing is None:
        raise ValueError("q grid must be uniform log q")
    return values, spacing


def _half_width(r: float) -> float:
    # At the upper experimental bound, -8*r would truncate at only -5.5 sigma in q.
    return -math.log1p(-8.0 * r) if r <= MAX_R else 8.0 * r


def _screen_kernel(r: float, spacing: float) -> tuple[np.ndarray, np.ndarray]:
    width = _half_width(r)
    if width / spacing > MAX_PADDING - 1:
        raise ValueError("kernel exceeds grid padding budget")
    half_count = max(128, math.ceil(width / spacing))
    t = np.linspace(-width, width, 2 * half_count + 1)
    # q' = q exp(t). The Jacobian and the reflected negative-q branch both matter.
    exp_t = np.exp(t)
    with np.errstate(over="ignore", under="ignore"):
        direct = np.exp(-0.5 * (np.expm1(t) / r) ** 2)
        reflected = np.exp(-0.5 * ((exp_t + 1.0) / r) ** 2)
    weights = exp_t * (direct + reflected)
    return t, weights / np.trapezoid(weights, t)


def _evaluate(ideal: Curve, values: np.ndarray) -> np.ndarray:
    curve = np.asarray(ideal(values), dtype=float)
    if curve.shape != values.shape or np.any(~np.isfinite(curve)):
        raise ValueError("ideal_reflectivity must return finite values with q shape")
    return curve


def _integrate(q: np.ndarray, ideal: Curve, r: float, refinement: int) -> tuple[np.ndarray, dict]:
    values, step = _validated_log_grid(q, r)
    spacing = step / refinement
    start = perf_counter()
    t, weights = _screen_kernel(r, spacing)
    kernel_seconds = perf_counter() - start
    padding = math.ceil(t[-1] / spacing) + 1
    log_q = np.log(values)
    nodes = log_q[0] + spacing * np.arange(-padding, (q.size - 1) * refinement + padding + 1)
    curve = _evaluate(ideal, np.exp(nodes))
    # Only the ideal grid and kernel are refined. Query locations remain fixed.
    result = np.empty_like(values)
    chunk = max(1, 32768 // t.size)
    for offset in range(0, values.size, chunk):
        window = slice(offset, offset + chunk)
        shifted = np.interp(log_q[window, None] + t, nodes, curve)
        result[window] = np.trapezoid(shifted * weights, t, axis=1)
    return result, {
        "refinement": refinement,
        "padding_per_side": padding,
        "ideal_points": int(nodes.size),
        "kernel_points": int(t.size),
        "kernel_seconds": kernel_seconds,
        "kernel_mass": float(np.trapezoid(weights, t)),
        "kernel_log_mean": float(np.trapezoid(t * weights, t)),
    }


def log_grid_screen(q: np.ndarray, ideal_reflectivity: Curve, relative_sigma: float) -> np.ndarray:
    """Low-level quadrature for a positive, uniform log grid, never a decision path."""
    return _integrate(np.asarray(q), ideal_reflectivity, relative_sigma, 1)[0]


def exact_gaussian_smear(q: np.ndarray, ideal_reflectivity: Curve, relative_sigma: float) -> np.ndarray:
    return gaussian_smear(q, ideal_reflectivity, relative_sigma=relative_sigma, emit_warning=False)


def _restriction(q: np.ndarray, r: float) -> str | None:
    if r == 0.0:
        return "zero_width"
    if r > MAX_R:
        return "outside_width_study"
    if np.any(q <= Q_FLOOR):
        return "near_zero_q"
    spacing = _log_spacing(q)
    if spacing is None:
        return "irregular_grid"
    if r < MIN_SIGMA_SAMPLES * spacing:
        return "width_undersampled"
    if _half_width(r) / spacing > MAX_PADDING - 1:
        return "padding_budget"
    return None


def _peak_samples(q: np.ndarray, ideal: Curve) -> float | None:
    # A denser independent probe catches narrow maxima between input samples.
    fine = np.geomspace(q[0], q[-1], (q.size - 1) * PROBE_FACTOR + 1)
    signal = np.log10(np.maximum(_evaluate(ideal, fine), 1e-300))
    _, properties = find_peaks(signal, prominence=PEAK_PROMINENCE_DECADES, width=(None, None))
    widths = properties["widths"]
    return float(np.min(widths) / PROBE_FACTOR) if widths.size else None


def _eligibility(
    q: np.ndarray,
    ideal: Curve,
    r: float,
    *,
    restriction: str | None = None,
) -> tuple[str | None, float | None]:
    values = np.asarray(q, dtype=float)
    reason = restriction or _restriction(values, r)
    if reason:
        return reason, None
    samples = _peak_samples(values, ideal)
    return ("peak_undersampled" if samples is not None and samples < MIN_PEAK_SAMPLES else None), samples


def eligibility_reason(
    q: np.ndarray,
    ideal: Curve,
    r: float,
    *,
    restriction: str | None = None,
) -> str | None:
    """Return the shared screen eligibility decision without evaluating the exact kernel."""
    return _eligibility(q, ideal, r, restriction=restriction)[0]


def compare_relative(
    q: np.ndarray,
    ideal: Curve,
    r: float,
    *,
    exact_evaluator: Callable[[], np.ndarray] | None = None,
    restriction: str | None = None,
) -> Comparison:
    """Validate via the exact evaluator first, including when screening is impossible."""
    q = np.asarray(q, dtype=float)
    if q.ndim != 1 or q.size == 0:
        raise ValueError("q must be a nonempty vector")
    start = perf_counter()
    exact = exact_gaussian_smear(q, ideal, r) if exact_evaluator is None else exact_evaluator()
    exact_seconds = perf_counter() - start
    start = perf_counter()
    reason, samples = _eligibility(q, ideal, r, restriction=restriction)
    if reason:
        return Comparison(exact, exact, reason, exact_seconds, perf_counter() - start, 0.0, samples)
    curve, info = _integrate(q, ideal, r, 1)
    return Comparison(exact, curve, "eligible", exact_seconds, perf_counter() - start, info["kernel_seconds"], samples)


def grid_convergence(q: np.ndarray, ideal: Curve, r: float) -> list[dict]:
    """Separate grid drift from disagreement with the adaptive 17/33/65 reference."""
    exact = exact_gaussian_smear(q, ideal, r)
    reference = np.log10(np.maximum(exact, 1e-300))
    rows = []
    previous = None
    for refinement in (1, 2, 4):
        start = perf_counter()
        current, row = _integrate(q, ideal, r, refinement)
        row["seconds"] = perf_counter() - start
        log = np.log10(np.maximum(current, 1e-300))
        row["max_log10_error"] = float(np.max(np.abs(log - reference)))
        row["max_log10_change"] = None if previous is None else float(np.max(np.abs(log - previous)))
        previous = log
        rows.append(row)
    return rows
