"""Synthetic instrument comparisons only; no fitter or production cache access."""

from __future__ import annotations

import hashlib
import platform
from collections import Counter
from dataclasses import dataclass, replace
from time import perf_counter

import numpy as np
from tools.benchmark_exact_kernel import sample_stacks
from tools.resolution_screen_grid import Comparison, compare_relative, grid_convergence
from tools.resolution_screen_metrics import (
    LOCAL_SLOTS,
    R_FLOOR,
    objective,
    rank_rows,
    region_error,
    region_masks,
    region_summary,
)

from xrr_fitter.model.data import BeamSpec
from xrr_fitter.model.slab_stack import SlabStack
from xrr_fitter.physics.parratt import parratt_reflectivity
from xrr_fitter.physics.reflectivity import instrument_reflectivity, qz_from_theta_deg
from xrr_fitter.physics.resolution_screen import (
    MAX_R,
    MIN_PEAK_SAMPLES,
    MIN_SIGMA_SAMPLES,
    PEAK_PROMINENCE_DECADES,
    PROBE_FACTOR,
    Q_FLOOR,
)

MONO = BeamSpec("monochromatic")


def _instrument_restriction(beam: BeamSpec, domain: str, absolute: float, point: np.ndarray | None) -> str | None:
    if beam.kind != "monochromatic":
        return "mixed_wavelength"
    if domain != "q":
        return "theta_domain"
    if point is not None:
        return "point_width"
    if absolute != 0:
        return "absolute_width"
    return None


def compare_instrument(
    theta: np.ndarray,
    stack: SlabStack,
    *,
    beam: BeamSpec = MONO,
    secondary_stack: SlabStack | None = None,
    resolution_domain: str = "q",
    relative_sigma: float = 0.0,
    absolute_sigma_a_inv: float = 0.0,
    sigma_theta_deg: float = 0.0,
    sigma_q_a_inv: np.ndarray | None = None,
    diagnostics=None,
) -> Comparison:
    def exact() -> np.ndarray:
        return instrument_reflectivity(
            theta,
            stack,
            beam,
            secondary_stack,
            resolution_domain=resolution_domain,
            relative_sigma=relative_sigma,
            absolute_sigma_a_inv=absolute_sigma_a_inv,
            sigma_theta_deg=sigma_theta_deg,
            sigma_q_a_inv=sigma_q_a_inv,
            diagnostic_callback=diagnostics,
            emit_warning=False,
        )

    return compare_relative(
        qz_from_theta_deg(theta, beam.effective_wavelength_a),
        lambda x: parratt_reflectivity(x, stack),
        relative_sigma,
        exact_evaluator=exact,
        restriction=_instrument_restriction(beam, resolution_domain, absolute_sigma_a_inv, sigma_q_a_inv),
    )


def _probes(stack: SlabStack) -> dict:
    theta = np.geomspace(0.15, 1.5, 128)
    options = (
        {"absolute_sigma_a_inv": 0.0002},
        {"sigma_q_a_inv": np.linspace(0.0001, 0.0003, theta.size)},
        {"resolution_domain": "theta", "sigma_theta_deg": 0.01},
        {"beam": BeamSpec("mixed_kalpha"), "secondary_stack": stack, "relative_sigma": 0.02},
    )
    pairs = [compare_instrument(theta, stack, **opts) for opts in options]
    q = np.geomspace(0.02, 0.18, 401)
    center = np.sqrt(q[170] * q[171])
    pairs.extend(
        [
            compare_relative(q, np.square, 0.0),
            compare_relative(q, np.square, 1e-14),
            compare_relative(q, lambda x: 1 + np.exp(-((np.log(x / center) / 0.0005) ** 2)), 0.03),
            compare_relative(np.delete(q, 43), np.square, 0.03),
            compare_relative(np.geomspace(1e-14, 0.18, 401), np.square, 0.03),
        ]
    )
    return {
        p.reason: {
            "exact_reused": p.approximate is p.exact,
            "exact_seconds": p.exact_seconds,
            "kernel_seconds": p.kernel_seconds,
            "min_peak_samples": p.min_peak_samples,
        }
        for p in pairs
    }


@dataclass(frozen=True)
class Scan:
    q: np.ndarray
    theta: np.ndarray
    observed: np.ndarray
    mask: np.ndarray
    stack: SlabStack

    def subset(self, step: int) -> Scan:
        return Scan(self.q[::step], self.theta[::step], self.observed[::step], self.mask[::step], self.stack)

    def regions(self) -> dict:
        # Refracted first-order Bragg position for the repeated Mo/Si bilayer.
        thickness = self.stack.thickness_a[1:3]
        sld = np.average(self.stack.sld_a2[1:3].real, weights=thickness)
        critical = np.sqrt(16 * np.pi * sld)
        bragg = np.hypot(critical, 2 * np.pi / thickness.sum())
        return region_masks(self.q, parratt_reflectivity(self.q, self.stack), self.mask, critical, bragg)


def _scan(points: int, seed: int, truth: float) -> Scan:
    if points < 600:
        raise ValueError("synthetic study requires at least 600 points")
    if not 0.0 <= truth <= MAX_R:
        raise ValueError("synthetic relative_sigma must be in [0, 0.1]")
    stack = sample_stacks(20)[0]
    q = np.geomspace(0.012, 0.16, points)
    theta = np.rad2deg(np.arcsin(q * MONO.wavelength_a / (4 * np.pi)))
    reference = instrument_reflectivity(theta, stack, MONO, relative_sigma=truth, emit_warning=False)
    noise = np.random.default_rng(seed).normal(0.0, 0.01, points)
    return Scan(q, theta, reference * 10.0**noise, np.arange(points) % 23 != 0, stack)


def _trials() -> list[tuple[float, float]]:
    # Index 4 repeats index 1 across a maximum and a sub-grid width. It is not a second start.
    trials = [(1.0, r) for r in (0.0, 0.02, MAX_R, 1e-14, 0.02)]
    for scale in np.linspace(0.98, 1.02, 11):
        for r in (0.02, MAX_R, 0.01, 0.05):
            if (scale, r) not in trials:
                trials.append((float(scale), r))
    return trials


def _candidate(scan: Scan, regions: dict, index: int, scale: float, r: float) -> dict:
    stack = replace(scan.stack, thickness_a=scan.stack.thickness_a * scale)
    diagnostics = []
    pair = compare_instrument(scan.theta, stack, relative_sigma=r, diagnostics=diagnostics.append)
    start = perf_counter()
    exact_score = objective(pair.exact, scan.observed, scan.mask)
    exact_seconds = pair.exact_seconds + (perf_counter() - start)
    start = perf_counter()
    approximate_score = (
        objective(pair.approximate, scan.observed, scan.mask) if pair.reason == "eligible" else exact_score
    )
    screen_seconds = pair.screen_seconds + (perf_counter() - start)
    return {
        "id": index,
        "repeat_of": 1 if index == 4 else None,
        "thickness_scale": scale,
        "relative_sigma": r,
        "reason": pair.reason,
        "min_peak_samples": pair.min_peak_samples,
        "kernel_seconds": pair.kernel_seconds,
        "exact_seconds": exact_seconds,
        "screen_seconds": screen_seconds,
        "exact_score": exact_score,
        "approximate_score": approximate_score,
        "gh_unconverged": sum(len(d.point_indices) for d in diagnostics if d.code == "gauss_hermite_unconverged"),
        "regions": {
            name: region_error(pair.exact, pair.approximate, scan.observed, selected)
            for name, selected in regions.items()
        },
    }


def _timings(rows: list[dict]) -> dict:
    fallback = sum(row["exact_seconds"] for row in rows if row["reason"] != "eligible")
    screen = sum(row["screen_seconds"] for row in rows)
    return {
        "exact_seconds": sum(row["exact_seconds"] for row in rows),
        "kernel_seconds": sum(row["kernel_seconds"] for row in rows),
        "screen_seconds": screen,
        "fallback_exact_seconds": fallback,
        "screen_with_fallback_seconds": screen + fallback,
    }


def _rank_unique(rows: list[dict]) -> list[dict]:
    unique = [row for row in rows if row["repeat_of"] is None]
    for source in ("exact", "approximate"):
        ordered = sorted(unique, key=lambda row, key=source + "_score": row[key])
        ranks = {row["id"]: rank for rank, row in enumerate(ordered, start=1)}
        for row in rows:
            row[source + "_rank"] = ranks.get(row["id"])
    return unique


def _stage(scan: Scan) -> dict:
    regions = scan.regions()
    rows = [_candidate(scan, regions, index, *trial) for index, trial in enumerate(_trials())]
    unique = _rank_unique(rows)
    eligible = [row for row in unique if row["reason"] == "eligible"]
    counts = Counter(row["reason"] for row in rows)
    return {
        "points": int(scan.q.size),
        "mask_count": int(scan.mask.sum()),
        "reasons": dict(counts),
        "eligible_count": counts["eligible"],
        "eligible_fraction": counts["eligible"] / len(rows),
        **_timings(rows),
        "ranking": rank_rows(unique),
        "eligible_ranking": rank_rows(eligible),
        "regions": region_summary(scan.q, regions, eligible),
        "candidates": rows,
    }


def _controls(scan: Scan, seed: int, truth: float) -> dict:
    return {
        "seed": seed,
        "relative_sigma_bounds": [0.0, MAX_R],
        "initial_relative_sigma": 0.0,
        "truth_relative_sigma": truth,
        "thickness_scale_bounds": [0.98, 1.02],
        "q_bounds": [float(scan.q[0]), float(scan.q[-1])],
        "stack": "sample_stacks(20)[0]",
        "noise_sigma_decades": 0.01,
        "objective": "robust_log_cost, unit weights",
        "r_floor": R_FLOOR,
        "mask_sha256": hashlib.sha256(scan.mask.tobytes()).hexdigest(),
        "observed_sha256": hashlib.sha256(scan.observed.tobytes()).hexdigest(),
        "q_floor": Q_FLOOR,
        "min_sigma_samples": MIN_SIGMA_SAMPLES,
        "min_peak_samples": MIN_PEAK_SAMPLES,
        "peak_probe_factor": PROBE_FACTOR,
        "peak_prominence_decades": PEAK_PROMINENCE_DECADES,
        "local_slots": LOCAL_SLOTS,
        "slot_source": "Stage E population_starts[:4], excluding incumbents",
        "ranking_policy": "unique candidates only; null if fewer than K; exact fallbacks included only in full ranking",
        "timing_policy": "screen_seconds includes checks, kernels and scoring; exact fallback cost listed separately",
        "region_policy": "maxima across eligible unique candidates, fixed on control geometry",
    }


def run_synthetic(points: int, seed: int, truth: float) -> dict:
    scan = _scan(points, seed, truth)
    stages = {name: _stage(scan.subset(step)) for name, step in (("A", 4), ("B", 2), ("E", 1))}
    return {
        "schema": "xrr-resolution-screen-synthetic-v2",
        "scope": "paired synthetic 4/2/1 stride replay; not production stage traces or a local fit",
        "platform": platform.platform(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "decision_source": "exact",
        "production_screen_enabled": False,
        "controls": _controls(scan, seed, truth),
        "stages": stages,
        "local_start_ids": stages["E"]["ranking"]["exact_top_ids"],
        "probes": _probes(scan.stack),
        "convergence": {
            str(r): grid_convergence(scan.q, lambda q: parratt_reflectivity(q, scan.stack), r) for r in (0.02, MAX_R)
        },
    }
