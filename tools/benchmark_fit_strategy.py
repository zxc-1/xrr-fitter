#!/usr/bin/env python3
"""Measure reproducible single and small batch XRR fitting runs.

This is an offline benchmark helper. It writes no project data outside the
caller supplied output directory and reports unavailable measurements as
explicit ``null`` values instead of inferring them.

Each route is executed through the supported public fitting API. ``single``
fits one generated curve; ``batch-independent`` fits each curve independently;
``auto-joint`` asks the automatic router to choose a joint path; and
``custom-joint`` supplies an explicit shared density-scale rule. A warmup is
kept outside the requested repeat statistics, while each formal run remains
available in the JSON report beside median and range values.

The report distinguishes solver-reported ``nfev`` from actual forward-model
evaluations. It records the latter only when the result exposes that count.
Automatic group labels describe routing and do not establish that a joint
solver ran. Joint execution, prefit counts, cache reuse, and other unsupported
measurements therefore remain null with an explanatory reason where needed.
History read and write are explicitly disabled for every API call when the
requested history mode is ``off``. Other history modes are reported as
unimplemented until the API exposes a benchmarkable history contract.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, replace
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import monotonic
from types import SimpleNamespace

import xrr_fitter.api as api

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
import benchmark_fit_metrics as _metrics  # noqa: E402

BenchmarkSample = _metrics.BenchmarkSample
validate_sample = _metrics.validate_sample
_accepted_members = _metrics._accepted_members
_progress_joint_members = _metrics._progress_joint_members
_stage_metrics = _metrics.stage_metrics
_joint_evidence = _metrics.joint_evidence
_sample_from_result = _metrics.sample_from_result

ROOT = Path(__file__).resolve().parents[1]
MASTER_SEED = 1701
WORK_KEY_FIELDS = (
    "case",
    "seed",
    "skip_profiles",
    "strategy",
    "history",
    "workers",
    "route",
    "points",
)
COMPLETE_WORK_KEY_FIELDS = WORK_KEY_FIELDS + (
    "device",
    "build",
    "data_digest",
    "initial_digest",
    "bounds_digest",
    "budget",
    "noise",
    "resolution",
    "instrument",
    "analysis",
    "members",
    "shared_layout",
    "batch_fit_mode",
)


def _positive_integer(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be positive")
    return parsed


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--route",
        choices=("single", "batch-independent", "auto-joint", "custom-joint"),
        default="single",
    )
    parser.add_argument("--points", type=_positive_integer, default=1)
    parser.add_argument("--repeat", type=_positive_integer, default=3)
    parser.add_argument("--seed", type=int, default=MASTER_SEED)
    parser.add_argument("--strategy", choices=("local", "smart", "global"), default="global")
    parser.add_argument("--history", choices=("off", "empty", "hit"), default="off")
    parser.add_argument("--workers", type=_positive_integer, default=1)
    parser.add_argument("--skip-profiles", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--json", action="store_true", dest="as_json")
    return parser.parse_args(argv)


def default_work_row(**overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "run_id": "0-single-1",
        "case": "direct-sld",
        "seed": MASTER_SEED,
        "skip_profiles": False,
        "strategy": "global",
        "history": "off",
        "workers": 1,
        "route": "single",
        "batch_fit_mode": "independent",
        "points": 1,
        "device": platform.platform(),
        "build": "unknown",
        "data_digest": "fixture:direct-sld",
        "initial_digest": "fixture:default",
        "bounds_digest": "fixture:default",
        "budget": "fixture:bounded",
        "noise": "fixture:bounded",
        "resolution": "fixture:default",
        "instrument": "automatic-recovery",
        "analysis": "profiles-skipped" if overrides.get("skip_profiles", False) else "profiles-enabled",
        "members": [f"P{index + 1}" for index in range(int(overrides.get("points", 1)))],
        "shared_layout": "none",
    }
    row.update(overrides)
    return row


def work_key(row: Mapping[str, object]) -> tuple[object, ...]:
    """Return the compact key used for preview/history/route comparisons."""

    try:
        return tuple(row[field] for field in WORK_KEY_FIELDS)
    except KeyError as error:
        raise ValueError(f"work row is missing key field: {error.args[0]}") from error


def complete_work_key(row: Mapping[str, object]) -> tuple[object, ...]:
    """Return the complete reproducibility key for one benchmark sample."""

    try:
        return tuple(row[field] for field in COMPLETE_WORK_KEY_FIELDS)
    except KeyError as error:
        raise ValueError(f"work row is missing complete key field: {error.args[0]}") from error


def _hashable(value: object) -> object:
    if isinstance(value, Mapping):
        return tuple(sorted((key, _hashable(item)) for key, item in value.items()))
    if isinstance(value, (list, tuple)):
        return tuple(_hashable(item) for item in value)
    if isinstance(value, set):
        return tuple(sorted(_hashable(item) for item in value))
    return value


def group_rows(rows: Iterable[Mapping[str, object]]) -> dict[tuple[object, ...], list[Mapping[str, object]]]:
    groups: dict[tuple[object, ...], list[Mapping[str, object]]] = defaultdict(list)
    for row in rows:
        groups[tuple(_hashable(value) for value in complete_work_key(row))].append(row)
    return dict(groups)


def build_fixture(root: Path, count: int, *, skip_profiles: bool = False):
    root.mkdir(parents=True, exist_ok=True)
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from tests.support import automatic_recovery

    if count == 1:
        fixture = automatic_recovery.build_direct_sld_fixture(root)
    elif count <= 4:
        fixture = automatic_recovery.build_shared_local_fixture(root)
        fixture = replace(
            fixture,
            project=replace(fixture.project, datasets=fixture.project.datasets[:count]),
            targets=fixture.targets[:count],
        )
    else:
        paths = tuple(
            automatic_recovery._write_curve(
                root / f"P{index} Zr.xy",
                automatic_recovery._structure(
                    automatic_recovery.ZIRCONIUM,
                    90.0 + 10.0 * index,
                    density_scale=0.93,
                ),
                seed=100 + index,
                noise_decades=0.01,
            )
            for index in range(1, count + 1)
        )
        project = automatic_recovery._configure(
            automatic_recovery._import_project(paths, f"automatic-recovery-shared-local-{count}"),
            {
                "component.0.thickness_a": (100.0, 60.0, 220.0),
                "component.0.density_scale": (0.90, 0.70, 1.10),
            },
            workers=min(4, count),
        )
        fixture = automatic_recovery.RecoveryFixture(
            "shared-local",
            project,
            f"automatic-recovery-shared-local-{count}",
            tuple(
                automatic_recovery.RecoveryTarget(
                    f"P{index}",
                    (
                        ("component.0.thickness_a", 90.0 + 10.0 * index),
                        ("component.0.density_scale", 0.93),
                    ),
                )
                for index in range(1, count + 1)
            ),
        )
    project = replace(
        fixture.project,
        fit_config=replace(fixture.project.fit_config, skip_profiles=skip_profiles),
    )
    return automatic_recovery.RecoveryFixture(
        fixture.case_id,
        project,
        fixture.import_batch_id,
        fixture.targets,
    )


def _project_for_row(fixture: object, row: Mapping[str, object]) -> object:
    project = fixture.project
    if hasattr(project, "fit_config"):
        config = replace(
            project.fit_config,
            master_seed=int(row["seed"]),
            local_workers=int(row["workers"]),
        )
        project = replace(project, fit_config=config)
    route = str(row["route"])
    if route != "custom-joint":
        return project
    if not hasattr(project, "datasets"):
        return project
    members = tuple(
        api.ParameterReference(dataset.dataset_id, "component.0.density_scale") for dataset in project.datasets
    )
    rule = api.SharingRule("benchmark-density-scale", members)
    if hasattr(project, "fit_config"):
        return replace(project, sharing_rules=(rule,))
    values = vars(project)
    return SimpleNamespace(**{**values, "sharing_rules": (rule,)})


def _run_one(row: Mapping[str, object], root: Path, repeat_index: int) -> BenchmarkSample:
    """Build one isolated fixture and execute the selected public API route."""
    count = int(row["points"])
    fixture = build_fixture(root, count, skip_profiles=bool(row["skip_profiles"]))
    project = _project_for_row(fixture, row)
    run_id = f"{repeat_index}-{row['route']}-{count}"
    started = monotonic()
    progress_events = []

    def record_progress(event: object) -> None:
        progress_events.append(event)

    try:
        route = str(row["route"])
        if route == "auto-joint":
            result = api.fit_automatically(
                project,
                fixture.import_batch_id,
                strategy=str(row["strategy"]),
                batch_fit_mode="auto-joint",
                history_read=False,
                history_write=False,
                progress_callback=record_progress,
            )
        else:
            result = api.fit_project(
                project,
                strategy=str(row["strategy"]),
                batch_fit_mode="custom-joint" if route == "custom-joint" else "independent",
                history_read=False,
                history_write=False,
                progress_callback=record_progress,
            )
    except Exception as error:  # noqa: BLE001 - retain benchmark failure evidence
        elapsed = monotonic() - started
        return BenchmarkSample(
            run_id=run_id,
            elapsed_seconds=elapsed,
            route=str(row["route"]),
            status="failed",
            point_count=count,
            group_count=None,
            error=f"{type(error).__name__}: {error}",
        )
    elapsed = monotonic() - started
    sample = _sample_from_result(
        result,
        route=str(row["route"]),
        point_count=count,
        run_id=run_id,
        elapsed_seconds=elapsed,
        project=project,
        progress_events=progress_events,
    )
    validate_sample(row, sample)
    return sample


def build_report(row: Mapping[str, object], samples: Sequence[BenchmarkSample]) -> dict[str, object]:
    """Preserve every formal sample and calculate its wall-clock summary."""
    if not samples:
        raise ValueError("benchmark requires at least one sample")
    for sample in samples:
        validate_sample(row, sample)
    elapsed = [sample.elapsed_seconds for sample in samples]
    runs = []
    for sample in samples:
        run = asdict(sample)
        run["members"] = list(sample.members)
        run["shared_parameters"] = list(sample.shared_parameters)
        run["joint_members"] = list(sample.joint_members)
        runs.append(run)
    return {
        "schema": "xrr-fit-strategy-benchmark-v1",
        "work_key": list(work_key(row)),
        "complete_work_key": list(complete_work_key(row)),
        "sample_count": len(samples),
        "median_seconds": median(elapsed),
        "minimum_seconds": min(elapsed),
        "maximum_seconds": max(elapsed),
        "runs": runs,
    }


def canonical_json(report: Mapping[str, object]) -> str:
    return json.dumps(report, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def _benchmark_row(args: argparse.Namespace) -> dict[str, object]:
    return default_work_row(
        run_id=f"0-{args.route}-{args.points}",
        case="direct-sld" if args.points == 1 else "shared-local",
        seed=args.seed,
        skip_profiles=args.skip_profiles,
        strategy=args.strategy,
        history=args.history,
        workers=args.workers,
        route=args.route,
        points=args.points,
        batch_fit_mode=args.route if args.route in {"auto-joint", "custom-joint"} else "independent",
        members=["D1"] if args.points == 1 else [f"P{index + 1}" for index in range(args.points)],
        shared_layout=("benchmark-density-scale:component.0.density_scale" if args.route == "custom-joint" else "none"),
    )


def _run_samples(row: Mapping[str, object], args: argparse.Namespace) -> tuple[BenchmarkSample, list[BenchmarkSample]]:
    samples = []
    with TemporaryDirectory(prefix="xrr-fit-history-off-") as history_directory:
        with TemporaryDirectory(prefix="xrr-fit-strategy-") as fixture_directory:
            root = Path(args.output) if args.output is not None else Path(fixture_directory)
            root.mkdir(parents=True, exist_ok=True)
            warmup = _run_one(row, root / f"-1-{args.route}-{args.points}", -1)
            for repeat_index in range(args.repeat):
                sample_root = root / f"{repeat_index}-{args.route}-{args.points}"
                samples.append(_run_one(row, sample_root, repeat_index))
            history_path = Path(history_directory)
            if history_path == root or history_path in root.parents:
                raise RuntimeError("history isolation directory overlaps benchmark output")
    return warmup, samples


def _statistics(samples: Sequence[BenchmarkSample]) -> dict[str, object]:
    elapsed = [sample.elapsed_seconds for sample in samples]
    return {
        "sample_count": len(samples),
        "median_seconds": median(elapsed),
        "minimum_seconds": min(elapsed),
        "maximum_seconds": max(elapsed),
    }


def _add_run_metadata(
    report: dict[str, object], warmup: BenchmarkSample, samples: Sequence[BenchmarkSample], history: str
) -> dict[str, object]:
    report["warmup"] = asdict(warmup)
    report["history"] = {
        "requested": history,
        "status": "off" if history == "off" else "unimplemented",
        "cache_hit": None,
        "read": False if history == "off" else None,
        "write": False if history == "off" else None,
        "isolation": "api-flags" if history == "off" else None,
    }
    report["statistics"] = _statistics(samples)
    return report


def run_benchmark(args: argparse.Namespace) -> dict[str, object]:
    """Run one warmup and the requested formal repeats for a preview row."""
    row = _benchmark_row(args)
    warmup, samples = _run_samples(row, args)
    report = build_report(row, tuple(samples))
    report = _add_run_metadata(report, warmup, samples, args.history)
    if args.output is not None:
        (args.output / "benchmark.json").write_text(canonical_json(report) + "\n", encoding="utf-8")
    return report


def _print_report(report: Mapping[str, object], as_json: bool) -> None:
    if as_json:
        print(canonical_json(report))
        return
    print(f"route: {report['runs'][0]['route']}")
    print(f"samples: {report['sample_count']}")
    print(f"median_seconds: {report['median_seconds']:.6f}")
    for run in report["runs"]:
        print(
            f"{run['run_id']}: {run['elapsed_seconds']:.6f}s, "
            f"points={run['point_count']}, status={run['status']}, "
            f"nfev={run['solver_nfev']}"
        )


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    report = run_benchmark(args)
    _print_report(report, args.as_json)
    return 0 if all(run["status"] in {"passed", "completed"} for run in report["runs"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
