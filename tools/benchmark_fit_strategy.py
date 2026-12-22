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
evaluations. Use --observe-work to count native array calls and solver
invocations. These runs are NOT interchangeable with uninstrumented timings.
First-result time measures the first complete local curve callback, not paint.
Every run separately times independent dataset tasks, including automatic
routes resolved to singletons. Their wait is measured from the fit-call
clock to each worker return; their elapsed time starts at worker entry.
Joint projections and automatic prefits do not establish point completion.
Maxima require all selected points and exclude warmup and history seeding.
Automatic group labels describe routing and do not establish that a joint
solver ran. Joint execution, prefit counts, cache reuse, and other unsupported
measurements therefore remain null with an explanatory reason where needed.
History read and write are explicitly disabled for every API call when the
requested history mode is ``off``. Empty and hit modes use a temporary
history directory, and hit status requires history identity and initial-value
evidence returned by the fitting API.

Optional resource budgets grade formal observations after each solve. Elapsed
time includes timed fixture preparation and the API call. RSS is the process
high-water mark including warmup, not a separate per-solve allocation.
Over-budget observations stay in the distribution and fail acceptance without
changing the solver's work, stopping conditions or selected candidate.
"""

from __future__ import annotations

import argparse
import json
import math
import os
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
from unittest.mock import patch

import xrr_fitter.api as api

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from benchmark_fit_metrics import BenchmarkSample, point_maxima, progress_stage_spans, validate_sample  # noqa: E402
from benchmark_fit_metrics import sample_from_result as _sample_from_result  # noqa: E402
from benchmark_fit_probe import FitProgressLog, observe_points, observe_work  # noqa: E402
from benchmark_fit_resources import assess_resources  # noqa: E402
from benchmark_history_fixture import build_history_fixture as _build_history_fixture  # noqa: E402
from benchmark_workload import physical_results, workload  # noqa: E402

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
    "observe_work",
)


def _positive_integer(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("value must be positive")
    return parsed


def _positive_seconds(value: str) -> float:
    parsed = float(value)
    if not math.isfinite(parsed) or parsed <= 0:
        raise argparse.ArgumentTypeError("seconds must be finite and positive")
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
    parser.add_argument("--case", choices=("history-mo",))
    parser.add_argument("--workers", type=_positive_integer, default=1)
    parser.add_argument("--skip-profiles", action="store_true")
    parser.add_argument("--observe-work", action="store_true")
    parser.add_argument("--wall-budget-seconds", type=_positive_seconds, help="elapsed time limit per formal run")
    parser.add_argument("--rss-budget-mib", type=_positive_integer, help="process high-water limit in MiB")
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
        "observe_work": False,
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
    """Return every measured dimension needed for an equivalent comparison."""

    return complete_work_key(row)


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
            skip_profiles=bool(row["skip_profiles"]),
            local_workers=int(row["workers"]),
            manual_strategy=str(row["strategy"]),
            automatic_strategy=str(row["strategy"]),
            batch_fit_mode=(
                "custom-joint"
                if row["route"] == "custom-joint"
                else "auto-joint"
                if row["route"] == "auto-joint"
                else "independent"
            ),
        )
        project = replace(project, fit_config=config)
    route = str(row["route"])
    if route != "custom-joint":
        return project
    if not hasattr(project, "datasets"):
        return project
    key, parameter = _shared_parameter(row["case"])
    members = tuple(api.ParameterReference(dataset.dataset_id, parameter) for dataset in project.datasets)
    rule = api.SharingRule(key, members)
    if hasattr(project, "fit_config"):
        return replace(project, sharing_rules=(rule,))
    values = vars(project)
    return SimpleNamespace(**{**values, "sharing_rules": (rule,)})


def _work_ledger(project, route):
    if not isinstance(project, api.XrrProject) or route != "auto-joint":
        return None
    from tests.support.automatic_recovery import AutomaticWorkLedger

    return AutomaticWorkLedger()


def _observed_sample(sample, project, result, ledger):
    if not isinstance(project, api.XrrProject):
        return sample
    sample = replace(sample, workload=workload(project, result), physical_results=physical_results(result))
    if ledger is not None:
        ledger.observe(result.updated_project)
        stages, bootstraps, profiles = ledger.metrics()
        return replace(
            sample,
            stage_nfev=stages,
            solver_nfev=sum(n for _, n in stages),
            bootstrap_count=bootstraps,
            profile_count=profiles,
        )
    return _manual_analysis(sample, result)


def _manual_analysis(sample, result):
    reports = [d.last_valid_result.uncertainty for d in result.updated_project.datasets if d.last_valid_result]
    if result.mode == "joint":
        reports = reports[:1]
    return replace(
        sample,
        bootstrap_count=sum(int(r.bootstrap_performed) for r in reports if r),
        profile_count=sum(len(r.profiles) for r in reports if r),
    )


def _run_one(
    row: Mapping[str, object], root: Path, repeat_index: int, *, fixture_override: object | None = None
) -> BenchmarkSample:
    """Build one isolated fixture and execute the selected public API route."""
    count = int(row["points"])
    started = monotonic()
    fixture = fixture_override or build_fixture(root, count, skip_profiles=bool(row["skip_profiles"]))
    project = _project_for_row(fixture, row)
    fixture_seconds = monotonic() - started
    with observe_work(row["observe_work"]) as probe, observe_points(monotonic) as point_timer:
        sample = _measure(row, repeat_index, fixture, project, fixture_seconds, point_timer)
    return probe.attach(sample) if probe else sample


def _measure(row, repeat_index, fixture, project, fixture_seconds, point_timer):
    count = int(row["points"])
    run_id = f"{repeat_index}-{row['route']}-{count}"
    fit_started = monotonic()
    started = fit_started - fixture_seconds
    record_progress = FitProgressLog(fit_started, monotonic)
    history_read, history_write = _history_flags(str(row["history"]))
    ledger = _work_ledger(project, row["route"])
    try:
        route = str(row["route"])
        if route == "auto-joint":
            result = api.fit_automatically(
                project,
                fixture.import_batch_id,
                strategy=str(row["strategy"]),
                batch_fit_mode="auto-joint",
                history_read=history_read,
                history_write=history_write,
                progress_callback=record_progress,
                **({"checkpoint_callback": ledger.observe} if ledger is not None else {}),
            )
        else:
            result = api.fit_project(
                project,
                strategy=str(row["strategy"]),
                batch_fit_mode="custom-joint" if route == "custom-joint" else "independent",
                history_read=history_read,
                history_write=history_write,
                progress_callback=record_progress,
            )
    except Exception as error:  # noqa: BLE001 - retain benchmark failure evidence
        fit_call_seconds = monotonic() - fit_started
        return BenchmarkSample(
            run_id=run_id,
            elapsed_seconds=monotonic() - started,
            route=str(row["route"]),
            status="failed",
            point_count=count,
            group_count=None,
            fixture_seconds=fixture_seconds,
            fit_call_seconds=fit_call_seconds,
            process_peak_rss_bytes=_process_peak_rss_bytes(),
            error=f"{type(error).__name__}: {error}",
        )
    fit_call_seconds = monotonic() - fit_started
    sample = _sample_from_result(
        result,
        route=str(row["route"]),
        point_count=count,
        run_id=run_id,
        elapsed_seconds=monotonic() - started,
        project=project,
        progress_events=record_progress.events,
    )
    sample = replace(
        sample,
        fixture_seconds=fixture_seconds,
        fit_call_seconds=fit_call_seconds,
        process_peak_rss_bytes=_process_peak_rss_bytes(),
        progress_span_seconds=progress_stage_spans(record_progress.observations),
        first_result_seconds=record_progress.first_completed_curve,
        point_timings=point_timer.for_result(result, fit_started),
    )
    validate_sample(row, sample)
    return _observed_sample(sample, project, result, ledger)


def _process_peak_rss_bytes() -> int | None:
    if sys.platform not in {"darwin", "linux"}:
        return None
    import resource

    raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(raw if sys.platform == "darwin" else raw * 1024)


def _history_flags(history: str) -> tuple[bool, bool]:
    if history == "off":
        return False, False
    if history == "empty":
        return True, False
    if history == "seed":
        return False, True
    if history == "hit":
        return True, False
    raise ValueError(f"unsupported history mode: {history}")


def build_report(row: Mapping[str, object], samples: Sequence[BenchmarkSample]) -> dict[str, object]:
    """Preserve every formal sample and calculate its wall-clock summary."""
    if not samples:
        raise ValueError("benchmark requires at least one sample")
    for sample in samples:
        validate_sample(row, sample)
    runs = []
    for sample in samples:
        run = asdict(sample) | point_maxima((sample,))
        run["members"] = list(sample.members)
        run["shared_parameters"] = list(sample.shared_parameters)
        run["joint_members"] = list(sample.joint_members)
        run["history_initials"] = [list(value) for value in sample.history_initials]
        run["executed_stages"] = list(sample.executed_stages)
        run["final_objectives"] = [list(value) for value in sample.final_objectives]
        run["stage_nfev"] = [list(value) for value in sample.stage_nfev]
        run["progress_span_seconds"] = [list(value) for value in sample.progress_span_seconds]
        run["confidences"] = [list(value) for value in sample.confidences]
        run["skipped_stages"] = list(sample.skipped_stages)
        run["warnings"] = list(sample.warnings)
        run["physical_results"] = list(sample.physical_results)
        runs.append(run)
    return {
        "schema": "xrr-fit-strategy-benchmark-v1",
        "work_key": list(work_key(row)),
        "complete_work_key": list(complete_work_key(row)),
        "point_timing": {
            "clock": "monotonic",
            "origin": "fit_call_seconds start, after fixture and before callback setup and API dispatch",
            "start_seconds": "origin to services.batch._dataset_fit entry",
            "elapsed_seconds": "_dataset_fit entry to successful task return, excluding queue time",
            "wait_seconds": "origin to that return, including preflight and queue, excluding publication and paint",
            "coverage": "independent and automatic singleton tasks only; incomplete coverage gives null maxima",
            "summary": "maximum across all formal points and repeats, excluding warmup and history seeding",
        },
        **_statistics(samples),
        "runs": runs,
    }


def canonical_json(report: Mapping[str, object]) -> str:
    return json.dumps(report, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def _case(args):
    case = args.case or ("history-mo" if args.history == "hit" else None)
    if case == "history-mo":
        _check_history_route(args)
    return case or ("direct-sld" if args.points == 1 else "shared-local")


def _check_history_route(args):
    if args.route == "single" and args.points != 1:
        raise ValueError("single history-mo requires --points 1")
    if args.route in {"auto-joint", "custom-joint"} and (args.points < 2 or args.history == "hit"):
        raise ValueError("joint history-mo requires multiple targets and cannot use a single-point donor")


def _shared_parameter(case):
    # The Mo fixture contains independent noisy measurements of one 73.5 A layer.
    if case == "history-mo":
        return "benchmark-thickness", "component.0.thickness_a"
    return "benchmark-density-scale", "component.0.density_scale"


def _benchmark_row(args: argparse.Namespace) -> dict[str, object]:
    case = _case(args)
    return default_work_row(
        run_id=f"0-{args.route}-{args.points}",
        case=case,
        seed=args.seed,
        skip_profiles=args.skip_profiles,
        strategy=args.strategy,
        history=args.history,
        workers=args.workers,
        observe_work=args.observe_work,
        route=args.route,
        points=args.points,
        batch_fit_mode=args.route if args.route in {"auto-joint", "custom-joint"} else "independent",
        members=["D1"] if args.points == 1 else [f"P{index + 1}" for index in range(args.points)],
        shared_layout=(":".join(_shared_parameter(case)) if args.route == "custom-joint" else "none"),
    )


def _hot_fixture(row, args, root, history_path):
    if args.strategy == "global" or args.skip_profiles:
        raise ValueError("history hit requires --strategy local or smart with profiles enabled")
    seed = _build_history_fixture(root / "history-seed", MASTER_SEED)
    target = _build_history_fixture(root / "history-target", MASTER_SEED + 1, args.points)
    seed_digest = seed.project.datasets[0].source_sha256
    digests = [dataset.source_sha256 for dataset in target.project.datasets]
    seed_row = dict(row, history="seed", strategy="smart", route="single", points=1)
    sample = _run_one(seed_row, root / "history-seed-run", -2, fixture_override=seed)
    details = {
        "seed_status": sample.status,
        "seed_records": len(tuple((history_path / "records").glob("*.json"))),
        "seed_ids": [record.record_id for record in api.list_fit_history()],
        "seed_data_sha256": seed_digest,
        "target_data_sha256": digests[0],
        "target_data_sha256s": digests,
        "different_measurement": len({seed_digest, *digests}) == args.points + 1,
        "seed_confidences": [list(value) for value in sample.confidences],
        "seed_executed_stages": list(sample.executed_stages),
        "seed_skipped_stages": list(sample.skipped_stages),
        "seed_warnings": list(sample.warnings),
    }
    return target, details


def _record_hits(details, samples):
    point_hits = [
        len(
            {
                point["dataset"]
                for point in sample.physical_results
                if point["history_id"] in details["seed_ids"] and point["history_initials"]
            }
        )
        for sample in samples
    ]
    hits = sum(n == sample.point_count for n, sample in zip(point_hits, samples, strict=True))
    matched = details["seed_records"] > 0 and details["different_measurement"] and hits == len(samples)
    details.update(
        actual_hits=hits,
        point_hits=point_hits,
        target_runs=len(samples),
        status="hit" if matched else "miss",
        miss_reason=None if matched else "seed_record_or_target_history_evidence_missing",
    )


def _run_samples(
    row: Mapping[str, object], args: argparse.Namespace
) -> tuple[BenchmarkSample, list[BenchmarkSample], dict[str, object]]:
    samples = []
    with TemporaryDirectory(prefix="xrr-fit-history-") as history_directory:
        with TemporaryDirectory(prefix="xrr-fit-strategy-") as fixture_directory:
            root = Path(args.output) if args.output is not None else Path(fixture_directory)
            root.mkdir(parents=True, exist_ok=True)
            history_path = Path(history_directory)
            if history_path == root or history_path in root.parents:
                raise RuntimeError("history isolation directory overlaps benchmark output")
            with patch.dict(os.environ, {"XRR_HISTORY_DIR": str(history_path)}):
                history_details: dict[str, object] = {}
                options = {}
                if args.history == "hit":
                    target, history_details = _hot_fixture(row, args, root, history_path)
                    options["fixture_override"] = target
                elif row["case"] == "history-mo":
                    options["fixture_override"] = _build_history_fixture(
                        root / "history-target", MASTER_SEED + 1, args.points
                    )
                warmup = _run_one(row, root / f"-1-{args.route}-{args.points}", -1, **options)
                for repeat_index in range(args.repeat):
                    sample_root = root / f"{repeat_index}-{args.route}-{args.points}"
                    samples.append(_run_one(row, sample_root, repeat_index, **options))
                if history_details:
                    _record_hits(history_details, (warmup, *samples))
    return warmup, samples, history_details


def _statistics(samples: Sequence[BenchmarkSample]) -> dict[str, object]:
    elapsed = [sample.elapsed_seconds for sample in samples]
    return {
        "sample_count": len(samples),
        "median_seconds": median(elapsed),
        "minimum_seconds": min(elapsed),
        "maximum_seconds": max(elapsed),
        **point_maxima(samples),
    }


def _add_run_metadata(
    report: dict[str, object],
    warmup: BenchmarkSample,
    samples: Sequence[BenchmarkSample],
    history: str,
    history_details: Mapping[str, object],
) -> dict[str, object]:
    report["warmup"] = asdict(warmup) | point_maxima((warmup,))
    if history == "off":
        status, read, write = "off", False, False
    elif history == "empty":
        status, read, write = "empty", True, False
    elif history == "hit":
        status = str(history_details.get("status", "miss"))
        read, write = True, False
    else:
        status, read, write = "unsupported", None, None
    report["history"] = {
        "requested": history,
        "status": status,
        "cache_hit": status == "hit" if history == "hit" else None,
        "read": read,
        "write": write,
        "isolation": "temporary-history-directory",
        **history_details,
    }
    report["memory"] = {
        "scope": "process_high_water_mark",
        "warmup_peak_rss_bytes": warmup.process_peak_rss_bytes,
        "run_peak_rss_bytes": [sample.process_peak_rss_bytes for sample in samples],
        "per_run_peak_available": False,
    }
    report["statistics"] = _statistics(samples)
    return report


def run_benchmark(args: argparse.Namespace) -> dict[str, object]:
    """Run one warmup and the requested formal repeats for a preview row."""
    row = _benchmark_row(args)
    warmup, samples, history_details = _run_samples(row, args)
    if warmup.workload is not None:
        if any(sample.workload != warmup.workload for sample in samples if sample.status != "failed"):
            raise ValueError("benchmark workload changed between warmup and repeats")
        row.update(warmup.workload)
    report = build_report(row, tuple(samples))
    if warmup.workload is not None:
        report["kernel_path"] = sys.modules["xrr_fitter.physics._kernel"].__file__
    report = _add_run_metadata(report, warmup, samples, args.history, history_details)
    assess_resources(report, args.wall_budget_seconds, args.rss_budget_mib)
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
        violations = run.get("resources", {}).get("violations", ())
        print(
            f"{run['run_id']}: {run['elapsed_seconds']:.6f}s, "
            f"points={run['point_count']}, status={run['status']}, "
            f"nfev={run['solver_nfev']}" + (f", incomplete: {', '.join(violations)}" if violations else "")
        )


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    report = run_benchmark(args)
    _print_report(report, args.as_json)
    if report.get("resource_budget", {}).get("failed_samples"):
        return 1
    return 0 if all(run["status"] in {"passed", "completed"} for run in report["runs"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
