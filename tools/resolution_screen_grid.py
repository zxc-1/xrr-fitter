"""Offline log-q quadrature, with an exact counterpart for every candidate."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from time import perf_counter

import numpy as np

from xrr_fitter.physics.resolution import gaussian_smear
from xrr_fitter.physics.resolution_screen import (
    MAX_PADDING,
    Curve,
    evaluate_ideal,
    kernel_half_width,
    log_spacing,
)
from xrr_fitter.physics.resolution_screen import (
    screen_eligibility as _eligibility,
)


@dataclass(frozen=True)
class Comparison:
    exact: np.ndarray
    approximate: np.ndarray
    reason: str
    exact_seconds: float
    screen_seconds: float
    kernel_seconds: float
    min_peak_samples: float | None


def _validated_log_grid(q: np.ndarray, r: float) -> tuple[np.ndarray, float]:
    values = np.asarray(q, dtype=float)
    if values.ndim != 1 or values.size < 3 or np.any(~np.isfinite(values)) or np.any(values <= 0.0):
        raise ValueError("q grid must be positive")
    if not math.isfinite(r) or r <= 0.0:
        raise ValueError("relative width must be positive")
    spacing = log_spacing(values)
    if spacing is None:
        raise ValueError("q grid must be uniform log q")
    return values, spacing


def _screen_kernel(r: float, spacing: float) -> tuple[np.ndarray, np.ndarray]:
    width = kernel_half_width(r)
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


def _integrate(q: np.ndarray, ideal: Curve, r: float, refinement: int) -> tuple[np.ndarray, dict]:
    values, step = _validated_log_grid(q, r)
    spacing = step / refinement
    start = perf_counter()
    t, weights = _screen_kernel(r, spacing)
    kernel_seconds = perf_counter() - start
    padding = math.ceil(t[-1] / spacing) + 1
    log_q = np.log(values)
    nodes = log_q[0] + spacing * np.arange(-padding, (q.size - 1) * refinement + padding + 1)
    curve = evaluate_ideal(ideal, np.exp(nodes))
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
