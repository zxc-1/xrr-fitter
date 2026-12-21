#!/usr/bin/env python3
"""Bounded single-layer recipe lookup benchmark on synthetic, in-memory snapshots.

Each seed fixes both the noisy query and a nested history prefix. The one
eligible planted thickness is known from the generator, not inferred from the
shortlist. Rivals have synthetic fringe summaries, not archived solver results.
No full-library objective scan, fit, history store or user input is involved.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import tracemalloc
from math import tau
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from unittest.mock import patch

from xrr_fitter.model.fit_history import QUALITY_VERSION, FitHistoryRecord
from xrr_fitter.model.project import ALGORITHM_VERSION
from xrr_fitter.services import recipe_execution, recipe_snapshot
from xrr_fitter.services.datasets import service_seed_branches
from xrr_fitter.services.fitting import prepare_dataset_fit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools.benchmark_history_fixture import build_history_fixture  # noqa: E402

SIZES = (0, 1_000, 10_000)
SEEDS = {"development": tuple(range(5401, 5409)), "holdout": tuple(range(5501, 5509))}
THICKNESS = "component.0.thickness_a"
REPEATS = 3


def make_query(root, seed):
    fixture = build_history_fixture(root, seed)
    project = fixture.project
    (target,) = fixture.targets
    branch = service_seed_branches(project)[0][target.dataset_id]
    return prepare_dataset_fit(project, target.dataset_id, branch), dict(target.parameters)[THICKNESS]


def _features(window, thickness, full, rng):
    # These are proxy summaries on a common instrument grid. The planted
    # record has independent jitter too; it never copies the query's fringes.
    q_min, q_max = window
    scale = tau / thickness * rng.uniform(0.99, 1.01)
    return {
        "q_min": q_min,
        "q_max": q_max if full else q_max * rng.uniform(0.80, 0.99),
        "fringe_scale": scale,
        "period_candidates": (tau / scale,),
    }


def make_records(prepared, truth, seed, size):
    if size == 0:
        return ()
    key, payload = recipe_snapshot._record_signature(prepared)
    definition = next(d for d in prepared.problem.parameter_definitions if d.name == THICKNESS)
    curve = recipe_snapshot._current_features(prepared)
    window = curve["q_min"], curve["q_max"]
    rng = Random(seed)
    plant = _features(window, truth, True, rng)
    measurement = recipe_snapshot._measurement_id(prepared)

    def record(index):
        # The first five rows include one valid truth, three ineligible near
        # matches and a retry. All other usable values miss truth by >= 0.5 A.
        if index < 5:
            value = (truth, truth + 0.01, truth - 0.01, truth + 0.02, truth)[index]
            features = dict(plant)
        else:
            value = rng.uniform(definition.lower, definition.upper - 1.0)
            value += float(value >= truth - 0.5)
            features = _features(window, value, index % 8 == 5, rng)
        if index == 3:
            features.update(q_min=1.0, q_max=2.0)
        origin = 0 if index == 4 else index
        source = measurement if index == 1 else f"synthetic-{seed}-{origin}"
        identifier = f"{seed}-{index:05d}"
        return FitHistoryRecord(
            record_id=identifier,
            run_id=f"run-{identifier}",
            model_signature={"key": key, "payload": payload},
            parameters={THICKNESS: value},
            parameter_metadata={THICKNESS: {"unit": definition.unit, "transform": definition.transform}},
            matching_features={"feature_version": 1, "noise_model": prepared.problem.config.noise_model, **features},
            quality_summary={"objective": 0.0 if index == 5 else 0.1},
            source_summary={"measurement_id": source, "source_id": source},
            status="complete",
            quality="passed",
            trusted=True,
            evidence_complete=True,
            algorithm_version=ALGORITHM_VERSION,
            quality_version=QUALITY_VERSION,
            excluded=index == 2,
        )

    return tuple(record(index) for index in range(size))


def _observed_selection(prepared, records, candidates):
    """Observe one untimed call, forwarding every evaluation to the real objective."""
    objective = recipe_execution._objective
    calls = []

    def observed(problem, values):
        score = objective(problem, values)
        calls.append((values.get(THICKNESS), score))
        return score

    with patch.object(recipe_execution, "_objective", observed):
        chosen, _ = recipe_execution.select_start(prepared, records)
    historical = [value for value, _ in calls if value is not None]
    if len(historical) > 8:
        raise AssertionError("more than eight historical starts evaluated")
    expected = [values[THICKNESS] for _, values in candidates]
    if sorted(historical) != sorted(expected) or len(calls) != len(expected) + bool(expected):
        raise AssertionError("objective calls disagree with the shortlist and declared-start budget")
    return chosen, dict(calls)


def audit(prepared, records, truth):
    candidates, rejected = recipe_snapshot.candidate_values_with_rejections(prepared, records)
    chosen, scores = _observed_selection(prepared, records, candidates)
    shortlist = [
        {"id": identifier, "thickness_a": values[THICKNESS], "objective": scores[values[THICKNESS]]}
        for identifier, values in candidates
    ]
    rank = next((i for i, item in enumerate(shortlist, 1) if item["thickness_a"] == truth), None)
    selected = dict(chosen.initials).get(THICKNESS)
    # Independent positive control, outside both the production budget and timing.
    reference = recipe_execution._objective(prepared.problem, {THICKNESS: truth}) if records else None
    return {
        "size": len(records),
        "rejected": rejected,
        "deduplicated": len(records) - sum(rejected.values()) - len(candidates),
        "shortlist": shortlist,
        "history_evaluations": len(scores) - int(None in scores),
        "declared_evaluations": int(None in scores),
        "declared_objective": scores.get(None),
        "truth_a": truth,
        "truth_objective": reference,
        "truth_rank": rank,
        "selected_id": chosen.history_id,
        "selected_history_a": selected,
        "selected_objective": scores.get(selected),
    }


def _rate(numerator, denominator):
    return numerator / denominator if denominator else None


def _prefix_counts(ranks):
    return {str(k): sum(rank <= k for rank in ranks) for k in (1, 2, 4, 8)}


def quality(rows):
    eligible = [r for r in rows if r["size"]]
    picked = [r for r in eligible if r["selected_id"] is not None]
    ranks = [r["truth_rank"] for r in eligible if r["truth_rank"] is not None]
    wrong = sum(r["selected_history_a"] != r["truth_a"] for r in picked)
    return {
        "queries": len(rows),
        "eligible_truths": len(eligible),
        "retained_at_k": _prefix_counts(ranks),
        "retained": len(ranks),
        "retention_rate": _rate(len(ranks), len(eligible)),
        "history_picks": len(picked),
        "wrong_picks": wrong,
        "wrong_pick_rate": _rate(wrong, len(picked)),
        "wrong_per_query": _rate(wrong, len(eligible)),
    }


def _measure(prepared, records):
    """Warm once. Keep observation and allocation tracing out of wall times."""
    if tracemalloc.is_tracing():
        raise RuntimeError("run without an existing tracemalloc session")
    warm, _ = recipe_execution.select_start(prepared, records)
    timings = []
    for _ in range(REPEATS):
        start = perf_counter_ns()
        result, _message = recipe_execution.select_start(prepared, records)
        timings.append((perf_counter_ns() - start) / 1e6)
        if result.history_id != warm.history_id:
            raise AssertionError("selection changed across repeated lookups")
    tracemalloc.start()
    try:
        recipe_execution.select_start(prepared, records)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return {"query_ms": timings, "peak_bytes": peak}


def _trials(root):
    for split, seeds in SEEDS.items():
        for seed in seeds:
            prepared, truth = make_query(root / str(seed), seed)
            history = make_records(prepared, truth, seed, max(SIZES))
            for size in SIZES:
                records = history[:size]
                measurement = _measure(prepared, records)
                yield {"split": split, "seed": seed, **measurement, **audit(prepared, records, truth)}


def _costs(rows):
    return {
        "median_query_ms": median(median(r["query_ms"]) for r in rows),
        "max_peak_bytes": max(r["peak_bytes"] for r in rows),
        "max_history_evaluations": max(r["history_evaluations"] for r in rows),
    }


def _summary(trials):
    for split in SEEDS:
        for size in SIZES:
            rows = [r for r in trials if r["split"] == split and r["size"] == size]
            yield {"split": split, "size": size, **quality(rows), **_costs(rows)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args(argv).output
    with TemporaryDirectory(dir=output.parent) as root:
        trials = list(_trials(Path(root)))
    protocol = {
        "seeds": SEEDS,
        "sizes": SIZES,
        "algorithm_version": ALGORITHM_VERSION,
        "quality_version": QUALITY_VERSION,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "query": "recipe_execution.select_start: synthetic Mo, 160 points, robust_log, declared 70 A",
        "includes_io": False,
        "timing": "one warmup, three uninstrumented calls; median of per-seed medians",
        "memory": "separate tracemalloc peak per query; excludes frozen inputs, not process RSS",
        "history": "nested prefixes; full window truth and 1/8 rivals; synthetic 2*pi/t fringe jitter +/-1%",
        "truth": "one eligible 73.5 A per nonempty query, rivals >=0.5 A away; not an exhaustive cost optimum",
        "retention": "planted thickness among production shortlist / eligible truths; rank null if absent",
        "wrong_pick": "adopted non-truth / all history adoptions; declared fallback is not an adoption",
        "cutoff": "production feature order after mapping and deduplication; k prefixes counted without reranking",
        "limit": recipe_snapshot.MAX_CANDIDATES,
    }
    report = {"protocol": protocol, "trials": trials, "summary": list(_summary(trials))}
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
