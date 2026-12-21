#!/usr/bin/env python3
"""Compare a log-q resolution screen with the exact adaptive quadrature.

The screen in this module is an experiment only.  It is deliberately not
imported by any production fitting or reporting path.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
from collections.abc import Callable, Sequence
from pathlib import Path
from time import perf_counter

import numpy as np

from xrr_fitter.physics.parratt import parratt_reflectivity
from xrr_fitter.physics.resolution import gaussian_smear
from xrr_fitter.physics.stack import expand_structure

MAX_SCREEN_QUERY_VALUES = 8192


def screen_allowed(
    purpose: str,
    *,
    q_only: bool,
    constant_relative: bool,
    peaks_resolved: bool,
    r: float,
) -> bool:
    """Return whether the experimental screen may be used for one purpose."""

    return purpose == "screen" and q_only and constant_relative and peaks_resolved and math.isfinite(r) and r > 0.0


def _validated_log_grid(q: np.ndarray, r: float) -> tuple[np.ndarray, float]:
    values = np.asarray(q, dtype=float)
    if values.ndim != 1 or values.size < 3 or np.any(~np.isfinite(values)) or np.any(values <= 0.0):
        raise ValueError("q grid must be positive")
    if not math.isfinite(r) or r <= 0.0:
        raise ValueError("relative width must be positive")
    log_q = np.log(values)
    spacing = np.diff(log_q)
    if np.any(spacing <= 0.0) or not np.allclose(spacing, spacing[0], rtol=2e-8, atol=2e-12):
        raise ValueError("q grid must be uniform log q")
    return values, float(spacing[0])


def _screen_kernel(r: float, spacing: float) -> tuple[np.ndarray, np.ndarray]:
    half_width = max(8.0 * r, 8.0 * spacing)
    count = max(257, int(math.ceil(2.0 * half_width / spacing)) + 1)
    count = count if count % 2 else count + 1
    t = np.linspace(-half_width, half_width, count)
    exp_t = np.exp(t)
    with np.errstate(over="ignore", under="ignore"):
        weights = exp_t * (np.exp(-((exp_t - 1.0) ** 2) / (2.0 * r**2)) + np.exp(-((exp_t + 1.0) ** 2) / (2.0 * r**2)))
    weights /= np.trapezoid(weights, t)
    return t, weights


def log_grid_screen(
    q: np.ndarray,
    ideal_reflectivity: Callable[[np.ndarray], np.ndarray],
    relative_sigma: float,
) -> np.ndarray:
    """Approximate q-domain Gaussian smearing on a uniform log-q grid."""

    values, spacing = _validated_log_grid(q, relative_sigma)
    ideal = np.asarray(ideal_reflectivity(values), dtype=float)
    if ideal.shape != values.shape or np.any(~np.isfinite(ideal)):
        raise ValueError("ideal_reflectivity must return finite values with q shape")
    t, weights = _screen_kernel(relative_sigma, spacing)
    log_q = np.log(values)
    result = np.zeros_like(values)
    chunk_size = max(1, MAX_SCREEN_QUERY_VALUES // t.size)
    for start in range(0, values.size, chunk_size):
        stop = min(start + chunk_size, values.size)
        shifted = np.interp(
            (log_q[start:stop, None] + t).ravel(),
            log_q,
            ideal,
            left=ideal[0],
            right=ideal[-1],
        ).reshape(stop - start, t.size)
        result[start:stop] = np.trapezoid(shifted * weights, t, axis=1)
    return result


def exact_gaussian_smear(
    q: np.ndarray,
    ideal_reflectivity: Callable[[np.ndarray], np.ndarray],
    relative_sigma: float,
) -> np.ndarray:
    """Evaluate the existing adaptive 17/33/65 point resolution path."""

    values = np.asarray(q, dtype=float)
    return gaussian_smear(values, ideal_reflectivity, relative_sigma=relative_sigma, emit_warning=False)


def _relative_error(approximate: np.ndarray, exact: np.ndarray) -> np.ndarray:
    scale = np.maximum(np.abs(exact), 1e-300)
    return np.abs(approximate - exact) / scale


def _feature_error(exact: np.ndarray, approximate: np.ndarray, index: int) -> dict[str, float]:
    return {
        "index": float(index),
        "exact": float(exact[index]),
        "approximate": float(approximate[index]),
        "absolute_error": float(abs(approximate[index] - exact[index])),
        "log10_error": float(abs(math.log10(max(approximate[index], 1e-300)) - math.log10(max(exact[index], 1e-300)))),
    }


def build_comparison_report(
    *,
    q: np.ndarray,
    exact: np.ndarray,
    approximate: np.ndarray,
    exact_seconds: float,
    approximate_seconds: float,
    top_k: int,
    candidate_exact_scores: np.ndarray | None = None,
    candidate_approximate_scores: np.ndarray | None = None,
    candidate_top_k: int | None = None,
) -> dict[str, object]:
    q_values = np.asarray(q, dtype=float)
    exact_values = np.asarray(exact, dtype=float)
    approximate_values = np.asarray(approximate, dtype=float)
    if exact_values.shape != q_values.shape or approximate_values.shape != q_values.shape:
        raise ValueError("q, exact, and approximate arrays must have the same shape")
    if isinstance(top_k, bool) or top_k <= 0 or top_k > q_values.size:
        raise ValueError("top_k must be within the q grid")
    candidate_retention = _candidate_retention(
        candidate_exact_scores,
        candidate_approximate_scores,
        candidate_top_k,
    )
    absolute = np.abs(approximate_values - exact_values)
    relative = _relative_error(approximate_values, exact_values)
    exact_order = np.argsort(exact_values)
    approximate_order = np.argsort(approximate_values)
    exact_top = set(exact_order[:top_k].tolist())
    approximate_top = set(approximate_order[:top_k].tolist())
    feature_indices = {
        "critical_low_q": 0,
        "bragg_peak": int(np.argmax(exact_values)),
        "deepest_valley": int(np.argmin(exact_values)),
    }
    return {
        "schema": "xrr-resolution-screen-experiment-v1",
        "decision_source": "exact",
        "production_screen_enabled": False,
        "sample_count": int(q_values.size),
        "top_k": int(top_k),
        "top_k_retained": int(len(exact_top & approximate_top)),
        "top_k_retention_fraction": float(len(exact_top & approximate_top) / top_k),
        "max_absolute_error": float(np.max(absolute)),
        "median_absolute_error": float(np.median(absolute)),
        "max_relative_error": float(np.max(relative)),
        "median_relative_error": float(np.median(relative)),
        "max_log10_error": float(
            np.max(
                np.abs(np.log10(np.maximum(approximate_values, 1e-300)) - np.log10(np.maximum(exact_values, 1e-300)))
            )
        ),
        "exact_seconds": float(exact_seconds),
        "approximate_seconds": float(approximate_seconds),
        "speedup": float(exact_seconds / approximate_seconds) if approximate_seconds > 0.0 else None,
        "feature_errors": {
            name: _feature_error(exact_values, approximate_values, index) for name, index in feature_indices.items()
        },
        **candidate_retention,
    }


def _candidate_retention(
    exact_scores: np.ndarray | None,
    approximate_scores: np.ndarray | None,
    top_k: int | None,
) -> dict[str, int | float | None]:
    if exact_scores is None and approximate_scores is None and top_k is None:
        return {"candidate_top_k": None, "candidate_top_k_retained": None, "candidate_top_k_retention_fraction": None}
    exact_values, approximate_values = _validated_candidate_scores(exact_scores, approximate_scores, top_k)
    exact_top = set(np.argsort(exact_values)[:top_k].tolist())
    approximate_top = set(np.argsort(approximate_values)[:top_k].tolist())
    retained = len(exact_top & approximate_top)
    return {
        "candidate_top_k": int(top_k),
        "candidate_top_k_retained": retained,
        "candidate_top_k_retention_fraction": float(retained / top_k),
    }


def _validated_candidate_scores(
    exact_scores: np.ndarray | None,
    approximate_scores: np.ndarray | None,
    top_k: int | None,
) -> tuple[np.ndarray, np.ndarray]:
    if exact_scores is None or approximate_scores is None or top_k is None:
        raise ValueError("candidate scores and candidate_top_k must be provided together")
    exact_values = np.asarray(exact_scores, dtype=float)
    approximate_values = np.asarray(approximate_scores, dtype=float)
    _validate_candidate_arrays(exact_values, approximate_values)
    _validate_candidate_top_k(top_k, exact_values.size)
    return exact_values, approximate_values


def _validate_candidate_arrays(exact: np.ndarray, approximate: np.ndarray) -> None:
    if exact.ndim != 1 or exact.shape != approximate.shape or exact.size == 0:
        raise ValueError("candidate scores must be matching finite one-dimensional arrays")
    if np.any(~np.isfinite(exact)) or np.any(~np.isfinite(approximate)):
        raise ValueError("candidate scores must be matching finite one-dimensional arrays")


def _validate_candidate_top_k(top_k: int, candidate_count: int) -> None:
    if isinstance(top_k, bool) or top_k <= 0 or top_k > candidate_count:
        raise ValueError("candidate_top_k must be within the candidate count")


def _candidate_scores(
    q: np.ndarray,
    observed: np.ndarray,
    ideal: Callable[[np.ndarray], np.ndarray],
    relative_sigma: float,
    q_scales: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, float, float]:
    exact_scores = np.empty(q_scales.size, dtype=float)
    approximate_scores = np.empty(q_scales.size, dtype=float)
    exact_started = perf_counter()
    for index, scale in enumerate(q_scales):
        curve = exact_gaussian_smear(q, lambda values, scale=scale: ideal(values * scale), relative_sigma)
        exact_scores[index] = np.mean(np.square(np.log10(np.maximum(curve, 1e-300)) - np.log10(observed)))
    exact_seconds = perf_counter() - exact_started
    approximate_started = perf_counter()
    for index, scale in enumerate(q_scales):
        curve = log_grid_screen(q, lambda values, scale=scale: ideal(values * scale), relative_sigma)
        approximate_scores[index] = np.mean(np.square(np.log10(np.maximum(curve, 1e-300)) - np.log10(observed)))
    approximate_seconds = perf_counter() - approximate_started
    return exact_scores, approximate_scores, exact_seconds, approximate_seconds


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sample_curve(
    sample: Path, points: int, relative_sigma: float
) -> tuple[np.ndarray, Callable[[np.ndarray], np.ndarray], dict[str, object]]:
    import xrr_fitter.api as api

    project = api.load_project(sample)
    dataset = project.datasets[0]
    stack = expand_structure(dataset.structure, dataset.beam.effective_wavelength_a)
    source = sample.with_name(dataset.source_path)
    raw = np.loadtxt(source, comments="#", usecols=(0,))
    theta = np.asarray(raw, dtype=float)
    q = 4.0 * np.pi * np.sin(np.deg2rad(theta / 2.0)) / dataset.beam.effective_wavelength_a
    q = np.geomspace(float(np.min(q[q > 0.0])), float(np.max(q)), points)

    def ideal(values: np.ndarray) -> np.ndarray:
        return parratt_reflectivity(values, stack)

    metadata = {
        "sample": str(sample),
        "sample_sha256": _digest(sample),
        "source": str(source),
        "source_sha256": _digest(source),
        "dataset_id": dataset.dataset_id,
        "wavelength_a": float(dataset.beam.effective_wavelength_a),
        "relative_sigma": float(relative_sigma),
    }
    return q, ideal, metadata


def run_benchmark(sample: Path, points: int, relative_sigma: float, top_k: int) -> dict[str, object]:
    q, ideal, metadata = _sample_curve(sample, points, relative_sigma)
    started = perf_counter()
    exact = exact_gaussian_smear(q, ideal, relative_sigma)
    exact_seconds = perf_counter() - started
    started = perf_counter()
    approximate = log_grid_screen(q, ideal, relative_sigma)
    approximate_seconds = perf_counter() - started
    candidate_scales = np.linspace(0.98, 1.02, 41)
    candidate_exact, candidate_approximate, candidate_exact_seconds, candidate_approximate_seconds = _candidate_scores(
        q, exact, ideal, relative_sigma, candidate_scales
    )
    report = build_comparison_report(
        q=q,
        exact=exact,
        approximate=approximate,
        exact_seconds=exact_seconds,
        approximate_seconds=approximate_seconds,
        top_k=top_k,
        candidate_exact_scores=candidate_exact,
        candidate_approximate_scores=candidate_approximate,
        candidate_top_k=min(top_k, candidate_scales.size),
    )
    report.update(
        {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "q_min": float(q[0]),
            "q_max": float(q[-1]),
            "candidate_parameter": "synthetic_q_scale",
            "candidate_count": int(candidate_scales.size),
            "candidate_exact_seconds": candidate_exact_seconds,
            "candidate_approximate_seconds": candidate_approximate_seconds,
            **metadata,
        }
    )
    return report


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, default=Path("examples/mo-si-periodic.xrrproj.json"))
    parser.add_argument("--points", type=int, default=1200)
    parser.add_argument("--relative-sigma", type=float, default=0.02)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--output", type=Path)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    report = run_benchmark(args.sample, args.points, args.relative_sigma, args.top_k)
    encoded = json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
    if args.output is None:
        print(encoded, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
