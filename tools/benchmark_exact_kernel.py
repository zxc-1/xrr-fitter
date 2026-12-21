#!/usr/bin/env python3
"""Measure the existing exact C11 Parratt paths on the Mo/Si sample shape."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

from xrr_fitter.model.slab_stack import PeriodicSpan, SlabStack
from xrr_fitter.physics.parratt import parratt_reflectivity
from xrr_fitter.physics.resolution import RULES, gauss_hermite_values, gh_converged, smear_parratt_q


def sample_stacks(repeats: int) -> tuple[SlabStack, SlabStack]:
    if isinstance(repeats, bool) or repeats < 2:
        raise ValueError("repeats must be at least 2")
    thickness = np.array([0.0] + [28.0, 42.0] * repeats + [0.0], dtype=float)
    sld = np.array(
        [0j] + [55e-6 + 1.4e-6j, 20e-6 + 0.2e-6j] * repeats + [24e-6 + 0.3e-6j],
        dtype=np.complex128,
    )
    roughness = np.array([2.5, 4.0] + [3.0, 4.0] * (repeats - 1) + [5.0], dtype=float)
    periodic = SlabStack(thickness, sld, roughness, (PeriodicSpan(1, 2, repeats),))
    expanded = SlabStack(thickness, sld, roughness)
    return periodic, expanded


def _timed(function, repeat_count: int) -> tuple[tuple[float, ...], np.ndarray]:
    if isinstance(repeat_count, bool) or repeat_count <= 0:
        raise ValueError("repeat_count must be positive")
    timings: list[float] = []
    result = np.empty(0, dtype=float)
    for _ in range(repeat_count):
        started = perf_counter()
        result = np.asarray(function(), dtype=float)
        timings.append(perf_counter() - started)
    return tuple(timings), result


def build_report(
    *,
    repeats: int,
    points: int,
    repeat_count: int,
    periodic_seconds: Sequence[float],
    expanded_seconds: Sequence[float],
    max_absolute_difference: float,
    quadrature_seconds: dict[int, Sequence[float]],
    escalation_counts: dict[str, int],
) -> dict[str, object]:
    _validate_report_dimensions(repeats, points, repeat_count)
    periodic = _timing_values(periodic_seconds, repeat_count)
    expanded = _timing_values(expanded_seconds, repeat_count)
    quadrature = _quadrature_medians(quadrature_seconds, repeat_count)
    escalation = _escalation_fractions(escalation_counts, points)
    if max_absolute_difference < 0.0:
        raise ValueError("measurements must be nonnegative")
    return {
        "schema": "xrr-exact-kernel-benchmark-v1",
        "sample": "mo-si-periodic",
        "repeats": int(repeats),
        "points": int(points),
        "repeat_count": int(repeat_count),
        "periodic_seconds": list(periodic),
        "expanded_seconds": list(expanded),
        "periodic_median_seconds": float(median(periodic)),
        "expanded_median_seconds": float(median(expanded)),
        "speedup": float(median(expanded) / median(periodic)) if median(periodic) > 0.0 else None,
        "max_absolute_difference": float(max_absolute_difference),
        "quadrature_median_seconds": quadrature,
        "escalation_fractions": escalation,
    }


def _validate_report_dimensions(repeats: int, points: int, repeat_count: int) -> None:
    if repeats < 2:
        raise ValueError("repeats must be at least 2")
    if points <= 0 or repeat_count <= 0:
        raise ValueError("points and repeat_count must be positive")


def _quadrature_medians(timings: dict[int, Sequence[float]], repeat_count: int) -> dict[str, float]:
    if set(timings) != set(RULES):
        raise ValueError("quadrature timing orders must be 17, 33, and 65")
    return {str(order): float(median(_timing_values(timings[order], repeat_count))) for order in sorted(RULES)}


def _escalation_fractions(counts: dict[str, int], points: int) -> dict[str, float]:
    required = {"17_to_33", "33_to_65", "unconverged_65"}
    if set(counts) != required or any(
        isinstance(count, bool) or count < 0 or count > points for count in counts.values()
    ):
        raise ValueError("escalation counts must be within the measured point count")
    return {name: float(count / points) for name, count in sorted(counts.items())}


def _timing_values(values: Sequence[float], repeat_count: int) -> tuple[float, ...]:
    result = tuple(float(value) for value in values)
    if len(result) != repeat_count:
        raise ValueError("timing samples must match repeat_count")
    if any(value < 0.0 for value in result):
        raise ValueError("measurements must be nonnegative")
    return result


def canonical_json(report: dict[str, object]) -> str:
    return json.dumps(report, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def run_benchmark(repeats: int, points: int, repeat_count: int) -> dict[str, object]:
    periodic, expanded = sample_stacks(repeats)
    q = np.linspace(0.005, 0.5, points)
    periodic_seconds, periodic_values = _timed(lambda: parratt_reflectivity(q, periodic), repeat_count)
    expanded_seconds, expanded_values = _timed(lambda: parratt_reflectivity(q, expanded), repeat_count)
    widths = 0.02 * q
    quadrature_results: dict[int, np.ndarray] = {}
    quadrature_seconds: dict[int, tuple[float, ...]] = {}
    for order in sorted(RULES):
        timings, values = _timed(
            lambda order=order: gauss_hermite_values(
                q, widths, lambda samples: parratt_reflectivity(samples, periodic), order
            ),
            repeat_count,
        )
        quadrature_seconds[order] = timings
        quadrature_results[order] = values
    needs_65 = ~gh_converged(quadrature_results[17], quadrature_results[33])
    unconverged_65 = needs_65 & ~gh_converged(quadrature_results[33], quadrature_results[65])
    report = build_report(
        repeats=repeats,
        points=points,
        repeat_count=repeat_count,
        periodic_seconds=periodic_seconds,
        expanded_seconds=expanded_seconds,
        max_absolute_difference=float(np.max(np.abs(periodic_values - expanded_values))),
        quadrature_seconds=quadrature_seconds,
        escalation_counts={
            "17_to_33": points,
            "33_to_65": int(np.count_nonzero(needs_65)),
            "unconverged_65": int(np.count_nonzero(unconverged_65)),
        },
    )
    smear_widths = (0.0, 0.004, 0.02)
    smear_timings = {}
    for relative_sigma in smear_widths:
        timings, _values = _timed(
            lambda relative_sigma=relative_sigma: smear_parratt_q(
                q,
                periodic,
                relative_sigma=relative_sigma,
                emit_warning=False,
            ),
            repeat_count,
        )
        smear_timings[str(relative_sigma)] = {
            "seconds": list(timings),
            "median_seconds": float(median(timings)),
        }
    report["exact_smear_q"] = smear_timings
    return report


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=20)
    parser.add_argument("--points", type=int, default=1800)
    parser.add_argument("--repeat", type=int, default=5)
    parser.add_argument("--output", type=Path)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    report = run_benchmark(args.repeats, args.points, args.repeat)
    encoded = json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
    if args.output is None:
        print(encoded, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
