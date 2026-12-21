#!/usr/bin/env python3
"""Replay two bounded global fits with 1, 2, 4 and 8 workers on the same host.

Run with --output NEW_DIRECTORY. Each route/worker pair uses its own process
and separate synthetic input directories. The warmup observes the real DE
calls, including rejected trials, before removing the observers for timing.
The normal fit timer excludes fixture construction and report serialization.
RSS is a process high-water mark through the last fit, including warmup and
imports, not a per-fit allocation or a delta. The separate scheduler probe
replays the observed DE batch shapes with a trivial score on a reused pool.
It is not subtracted from the elapsed fit time.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from dataclasses import asdict, replace
from pathlib import Path
from statistics import median
from threading import Lock, get_ident
from time import perf_counter
from unittest.mock import patch

import numpy as np
import scipy

import xrr_fitter.api as api
from xrr_fitter.fit import global_search, joint_solvers
from xrr_fitter.fit.population_map import population_objective
from xrr_fitter.services.parallel import OrderedTaskRunner

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools import benchmark_fit_strategy as fixtures  # noqa: E402

ROUTES = {"single": 1, "custom-joint": 2}
WORKERS = (1, 2, 4, 8)
THREAD_LIMITS = ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS")


def _digest(value):
    def encode(item):
        if isinstance(item, np.ndarray):
            return [item.dtype.str, item.shape, hashlib.sha256(item.tobytes()).hexdigest()]
        return asdict(item)

    data = json.dumps(value, default=encode, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def _member(item):
    fit = item.fit_result
    winner = fit.best_candidate
    if winner is None or fit.skipped_stages:
        raise RuntimeError(f"incomplete fit for {item.dataset_id}: {fit.warnings}")
    return {
        "dataset_id": item.dataset_id,
        "winner": winner.candidate_id,
        "objective": winner.objective,
        "unit_vector": winner.unit_vector.tolist(),
        "child_seeds": list(fit.child_seeds),
        "stage_nfev": {stage.stage: stage.total_nfev for stage in fit.stage_summaries},
        "stages_sha256": _digest(fit.stage_summaries),
        "candidates_sha256": _digest(
            [
                (
                    c.candidate_id,
                    c.objective,
                    c.ranking_objective,
                    c.unit_vector,
                    c.model_normalized,
                    c.residuals,
                    c.nfev,
                    c.stop_reason,
                )
                for c in fit.candidates
            ]
        ),
        "confidence": fit.confidence.value,
        "warnings": list(fit.warnings),
    }


def _fit(route, workers, path):
    fixture = fixtures.build_fixture(path, ROUTES[route], skip_profiles=True)
    row = fixtures.default_work_row(route=route, workers=workers, strategy="global", skip_profiles=True)
    project = fixtures._project_for_row(fixture, row)
    config = project.fit_config
    # The recovery fixtures normally stop after initialization. Exercise a trial too.
    budget = replace(config.budget, short_de_maxiter=1, full_de_maxiter=1)
    project = replace(project, fit_config=replace(config, budget=budget))
    progress = []
    start = perf_counter()
    result = api.fit_project(
        project,
        strategy="global",
        batch_fit_mode=config.batch_fit_mode,
        history_read=False,
        history_write=False,
        progress_callback=progress.append,
    )
    elapsed = perf_counter() - start
    mode = "joint" if route == "custom-joint" else "independent"
    if result.cancelled or result.mode != mode or len(result.datasets) != ROUTES[route]:
        raise RuntimeError(f"unexpected {route} outcome: {result.mode}, {result.warnings}")
    signature = {
        "mode": result.mode,
        "source_sha256": [dataset.source_sha256 for dataset in project.datasets],
        "budget": asdict(budget),
        "members": [_member(item) for item in result.datasets],
        "progress_count": len(progress),
        "progress_sha256": _digest(progress),
    }
    return {"fit_seconds": elapsed, "result": signature}


class _Probe:
    """Count simultaneous DE scores, not waiting dataset or dispatcher threads."""

    def __init__(self, module):
        self.scipy_de = module.differential_evolution
        self.lock = Lock()
        self.active = self.peak = 0
        self.threads = set()
        self.rows = []
        self.generations = []

    def objective(self, score, commit, poll, runner):
        def observed(row):
            with self.lock:
                self.threads.add(get_ident())
                self.active += 1
                self.peak = max(self.active, self.peak)
            try:
                return score(row)
            finally:
                with self.lock:
                    self.active -= 1

        def record(row, cost):
            self.rows.append((row.tobytes().hex(), float(cost).hex()))
            commit(row, cost)

        return population_objective(observed, record, poll, runner)

    def de(self, *args, **kwargs):
        self.rows.clear()
        size = len(kwargs["init"])
        result = self.scipy_de(*args, **kwargs)
        if len(self.rows) != result.nfev or result.nfev != size * (1 + result.nit) or not result.nit:
            raise RuntimeError("missing or incomplete DE generations")
        self.generations.append(
            [{"rows": size, "sha256": _digest(self.rows[i : i + size])} for i in range(0, result.nfev, size)]
        )
        return result


def _stats(seconds):
    return {"min": min(seconds), "median": median(seconds), "max": max(seconds)}


def _scheduler(workers, generations, repeat):
    rows = [np.zeros((group["rows"], 1)) for seed in generations for group in seed]
    times = []
    with OrderedTaskRunner(workers) as runner:
        score, mapper = population_objective(lambda row: float(row[0]), lambda *_: None, lambda: None, runner.run)
        dispatch = map if mapper == 1 else mapper
        for _ in range(repeat + 1):
            start = perf_counter()
            for batch in rows:
                list(dispatch(score, batch))
            times.append(perf_counter() - start)
    return {**_stats(times[1:]), "samples": times[1:], "warmup": times[0]}


def _environment():
    return {
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "blas": [lib.show_config(mode="dicts")["Build Dependencies"]["blas"]["name"] for lib in (np, scipy)],
        "thread_limits": {key: os.getenv(key) for key in THREAD_LIMITS},
        "observed_blas_threads": None,
        "kernel": sys.modules["xrr_fitter.physics._kernel"].__file__,
    }


def measure(route, workers, repeat, path):
    module = global_search if route == "single" else joint_solvers
    probe = _Probe(module)
    with (
        patch.object(module, "population_objective", probe.objective),
        patch.object(module, "differential_evolution", probe.de),
    ):
        warmup = _fit(route, workers, path / "warmup")
    if not probe.generations or not 1 <= probe.peak <= workers or probe.active:
        raise RuntimeError(f"invalid DE concurrency: {probe.peak} of {workers}")
    samples = [_fit(route, workers, path / f"run-{i + 1}") for i in range(repeat)]
    peak = fixtures._process_peak_rss_bytes()
    return {
        "route": route,
        "workers": workers,
        "pid": os.getpid(),
        "environment": _environment(),
        "warmup": warmup,
        "samples": samples,
        "process_peak_rss_bytes": peak,
        "peak_de_scores": probe.peak,
        "de_threads": len(probe.threads),
        "generations": probe.generations,
        "scheduler_seconds": _scheduler(workers, probe.generations, repeat),
    }


def differences(reference, cell):
    """Compare every run against the serial warmup, including the serial repeats."""
    expected = reference["warmup"]["result"]
    errors = [] if cell["generations"] == reference["generations"] else ["generations"]
    if cell["warmup"]["result"] != expected:
        errors.append("warmup")
    errors.extend(f"sample-{i}" for i, row in enumerate(cell["samples"], 1) if row["result"] != expected)
    return errors


def _write(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False, indent=2, sort_keys=True)
        file.write("\n")


def run_child(route, workers, repeat, path):
    path.mkdir()
    env = dict(os.environ, XRR_HISTORY_DIR=str(path / "history"), **dict.fromkeys(THREAD_LIMITS, "1"))
    subprocess.run(
        [
            sys.executable,
            str(Path(__file__).resolve()),
            "--output",
            str(path),
            "--repeat",
            str(repeat),
            "--child",
            route,
            str(workers),
        ],
        check=True,
        env=env,
    )
    return json.loads((path / "samples.json").read_text(encoding="utf-8"))


def run_matrix(output, repeat):
    if repeat < 3:
        raise ValueError("at least 3 timed runs required")
    output.mkdir(parents=True, exist_ok=False)
    cells = []
    for route in ROUTES:
        for workers in WORKERS:
            cell = run_child(route, workers, repeat, output / f"{route}-{workers}")
            if workers == 1:
                reference = cell
            cell["differences"] = differences(reference, cell)
            cell["fit_seconds"] = _stats([s["fit_seconds"] for s in cell["samples"]])
            cells.append(cell)
    report = {
        "equivalent": not any(c["differences"] for c in cells),
        "cells": cells,
        "repeat": repeat,
        "seed": fixtures.MASTER_SEED,
        "strategy": "global",
        "history": "off",
        "skip_profiles": True,
        "rss_scope": "per route/workers child through final fit, including imports and instrumented warmup",
        "scheduler_scope": "trivial DE scores replaying warmup batch sizes, separate from fit_seconds",
    }
    _write(output / "report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--child", nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.child:
        route, workers = args.child
        _write(args.output / "samples.json", measure(route, int(workers), args.repeat, args.output))
        return 0
    report = run_matrix(args.output, args.repeat)
    for cell in report["cells"]:
        print(cell["route"], cell["workers"], cell["fit_seconds"], cell["process_peak_rss_bytes"], cell["differences"])
    return int(not report["equivalent"])


if __name__ == "__main__":
    raise SystemExit(main())
