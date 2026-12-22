#!/usr/bin/env python3
"""Compare separately staged exact kernels on synthetic inputs only.

Run once per XRR_KERNEL_STAGE with --output NEW_DIR, adding --reference
BASE_DIR/report.json on the second invocation. Use --fit-only for reversed
order runs. Fixed-order probes use the Python GH driver, not the fused timer;
their counts are the reconstructed adaptive decisions over all input rows.
The pack probe measures a strided input copy, not pure C execution time.

For a separate instrumented Clang build, run count_probe(1800) once with
LLVM_PROFILE_FILE set. Merge with llvm-profdata and pass the function count
of compute_kz_tangent to check_tangent_calls to test the reuse hypothesis.
The stock kernel is expected to exceed that experimental budget.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

import xrr_fitter.api as api
from xrr_fitter.evaluation import log_residuals
from xrr_fitter.model.slab_stack import SlabStack
from xrr_fitter.physics.derivatives import parratt_reflectivity_jacobian, smear_parratt_jacobian
from xrr_fitter.physics.parratt import parratt_reflectivity
from xrr_fitter.physics.resolution import ORDERS, _smear_parratt_samples, gauss_hermite_values, gh_converged

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tests.support import automatic_recovery as recovery  # noqa: E402
from tools.benchmark_exact_kernel import sample_stacks  # noqa: E402


def count_probe(points):
    stack = sample_stacks(20)[0]
    q = np.linspace(0.005, 0.5, points)
    media = stack.sld_a2.size
    return parratt_reflectivity_jacobian(
        q, stack, np.ones((points, 1)), np.zeros((media, 1)), np.zeros((media, 1), complex), np.zeros((media - 1, 1))
    )[1]


def check_tangent_calls(points, calls):
    # Two substrate media, three wavevectors in the normal cell and four
    # in the explicit first cell. Profile only one unsmeared bilayer scan.
    if points < 1 or calls != 9 * points:
        raise ValueError(f"expected {9 * points} compute_kz_tangent calls, observed {calls}")


def signature(array):
    if not np.isfinite(array).all():
        raise ValueError("expected finite kernel output")
    return [array.dtype.str, list(array.shape), hashlib.sha256(array.tobytes()).hexdigest()]


def differences(reference, current):
    return sorted(
        k
        for k in reference.keys() | current.keys()
        if k not in reference or k not in current or reference[k] != current[k]
    )


def synthetic_project(root):
    layers = (
        api.LayerSpec("Mo", recovery.MOLYBDENUM, 28, roughness_a=3),
        api.LayerSpec("Si", recovery.SILICON, 42, roughness_a=4),
    )
    block = api.PeriodicBlock("MoSi", layers, repeats=20)
    structure = api.StructureSpec(recovery.AIR, (block,), recovery.SILICON, 5)
    source = recovery._write_curve(root / "B1 Mo.xy", structure, seed=1701, noise_decades=0.01, point_count=160)
    project = recovery._import_project((source,), "kernel-hotspots")
    key = project.datasets[0].dataset_id
    project = api.set_structure(project, key, structure)
    project = api.set_instrument(project, key, replace(recovery.INSTRUMENT, relative_sigma=0.004))
    bounds = {"component.0.layer.0.thickness_a": (27.9, 25, 31), "component.0.layer.1.thickness_a": (42.2, 39, 45)}
    project = recovery._configure(project, bounds, workers=1)
    return replace(project, fit_config=replace(project.fit_config, skip_profiles=True))


def fit_once(project):
    started = perf_counter()
    outcome = api.fit_project(project, strategy="local", history_read=False, history_write=False)
    elapsed = perf_counter() - started
    result = outcome.datasets[0].fit_result
    winner = result.best_candidate
    if outcome.cancelled or winner is None or result.skipped_stages:
        raise RuntimeError(f"incomplete fit: {result.warnings}")
    return elapsed, {
        "source": project.datasets[0].source_sha256,
        "winner": winner.candidate_id,
        "nfev": winner.nfev,
        "stages": [[stage.stage, stage.total_nfev] for stage in result.stage_summaries],
        "objective": winner.objective,
        "vector": signature(winner.unit_vector),
        "model": signature(winner.model_normalized),
        "residual": signature(winner.residuals),
        "warnings": list(result.warnings),
        "confidence": result.confidence.value,
    }


def _tangents(q, stack):
    dq = np.zeros((q.size, 4))
    dq[:, 0] = 1
    dt = np.zeros((stack.sld_a2.size, 4))
    dt[1:-1:2, 1] = 1
    ds = np.zeros_like(dt, dtype=complex)
    ds[1:-1:2, 2] = 1e-6 + 1e-7j
    dr = np.zeros((stack.roughness_a.size, 4))
    dr[::2, 3] = 1
    return dq, dt, ds, dr


def _failure(function):
    try:
        function()
    except (ValueError, FloatingPointError) as exc:
        return [type(exc).__name__, str(exc)]
    raise RuntimeError("invalid input was accepted")


def error_cases():
    stack = sample_stacks(20)[0]
    huge = np.array([0.01, 1e200])
    return {
        "arithmetic": _failure(lambda: parratt_reflectivity(huge, stack)),
        "tangent": _failure(lambda: parratt_reflectivity_jacobian(huge, stack, *_tangents(huge, stack))),
        "theta": _failure(lambda: _smear(np.array([181.0]), np.zeros(1), 1.5406, stack)),
    }


def _smear(samples, widths, wavelength, stack):
    diagnostics = []
    values = _smear_parratt_samples(samples, widths, wavelength, stack, diagnostics.append, emit_warning=False)
    return values, [list(item.point_indices) for item in diagnostics]


def _stamp(value):
    if isinstance(value, np.ndarray):
        return signature(value)
    if isinstance(value, tuple):
        return [_stamp(item) for item in value]
    return value


def _probe(case, repeat, name, function):
    expected = _stamp(function())
    case["results"][name] = expected
    seconds = case["seconds"][name] = []
    for _ in range(repeat):
        start = perf_counter()
        value = function()
        seconds.append(perf_counter() - start)
        if _stamp(value) != expected:
            raise RuntimeError(f"unstable {name} result")
    return value


def _quadrature(probe, samples, widths, wavelength, stack):
    def ideal(x):
        q = 4 * np.pi * np.sin(np.deg2rad(x)) / wavelength if wavelength else x
        return parratt_reflectivity(q, stack)

    active = widths > 0
    x, w = samples[active], widths[active]
    values = {}
    for order in ORDERS:
        values[order] = probe(str(order), lambda order=order: gauss_hermite_values(x, w, ideal, order))
    high = ~gh_converged(values[17], values[33])
    unresolved = high & ~gh_converged(values[33], values[65])
    return {
        "zero": samples.size - x.size,
        "17": x.size,
        "33": x.size,
        "65": int(high.sum()),
        "unconverged": int(unresolved.sum()),
    }


def _case(q, stack, wavelength, repeat, pool):
    case = {"seconds": {}, "results": {}}

    def probe(name, function):
        return _probe(case, repeat, name, function)

    samples = np.rad2deg(np.arcsin(q * wavelength / (4 * np.pi))) if wavelength else q
    widths = 0.012 * samples
    widths[::4] = 0
    strided = np.repeat(samples, 2)[::2]
    probe("pack", lambda: np.ascontiguousarray(strided))
    ideal = probe("ideal", lambda: parratt_reflectivity(q, stack))
    case["counts"] = _quadrature(probe, samples, widths, wavelength, stack)
    case["fractions"] = {k: v / q.size for k, v in case["counts"].items()}
    zero = np.zeros_like(widths)
    probe("zero", lambda: _smear(samples, zero, wavelength, stack))

    def mixed(_=None):
        return _smear(samples, widths, wavelength, stack)

    values, _ = probe("mixed", mixed)
    tangents = _tangents(q, stack)
    probe("jacobian", lambda: parratt_reflectivity_jacobian(q, stack, *tangents))
    dw = np.zeros_like(tangents[0])
    dw[:, 0] = widths
    probe(
        "mixed_jacobian",
        lambda: smear_parratt_jacobian(samples, tangents[0], widths, dw, stack, *tangents[1:], wavelength_a=wavelength),
    )
    probe("residual", lambda: log_residuals(values, ideal, 1e-14))
    probe("batch4", lambda: tuple(pool.map(mixed, range(4))))
    return case


def measure(points, repeat):
    if points < 4 or repeat < 1:
        raise ValueError("require at least four points and one repeat")
    q = np.linspace(0.005, 0.5, points)
    single = SlabStack([0, 80, 0], [0j, 25e-6 + 0.2e-6j, 20e-6 + 0.1e-6j], [2, 3])
    stacks = zip(("single", "periodic", "expanded"), (single, *sample_stacks(20)), strict=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        return {
            f"{name}/{domain}": _case(q, stack, wave, repeat, pool)
            for name, stack in stacks
            for domain, wave in (("q", 0.0), ("theta", 1.5406))
        }


def _run(args):
    binary = Path(sys.modules["xrr_fitter.physics._kernel"].__file__).resolve()
    if not binary.is_relative_to(Path(os.environ["XRR_KERNEL_STAGE"]).resolve()):
        raise RuntimeError(f"unexpected kernel: {binary}")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = {} if args.fit_only else measure(args.points, args.repeat)
    checks = {f"{name}/{key}": value for name, case in cases.items() for key, value in case["results"].items()}
    checks.update({f"{name}/counts": case["counts"] for name, case in cases.items()})
    checks.update(error_cases())
    project = synthetic_project(args.output)
    _, checks["fit"] = fit_once(project)
    fits = [fit_once(project) for _ in range(args.fits)]
    if any(result != checks["fit"] for _, result in fits):
        raise RuntimeError("unstable fit")
    seconds = [s for s, _ in fits]
    return {
        "binary": str(binary),
        "sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "checks": checks,
        "fit_seconds": seconds,
        "median": median(seconds),
        "cases": cases,
        "python": sys.version,
        "numpy": np.__version__,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--fit-only", action="store_true")
    parser.add_argument("--points", type=int, default=1800)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--fits", type=int, default=7)
    args = parser.parse_args()
    if args.fits < 3:
        parser.error("at least three timed fits required")
    report = _run(args)
    if args.reference:
        ref = json.loads(args.reference.read_text())
        report["differences"] = differences(ref["checks"], report["checks"])
        report["reference"] = str(args.reference)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(report["binary"], report["median"], report.get("differences"))
    return int(bool(report.get("differences")))


if __name__ == "__main__":
    sys.exit(main())
