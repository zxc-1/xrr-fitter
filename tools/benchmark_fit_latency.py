#!/usr/bin/env python3
"""Observe one offline local fit per interface on the same synthetic input.

Run with Python 3.12 and the repository's staged extension on PYTHONPATH.
Default: one small single-layer fit. To reproduce the periodic preview use
``--interface gui --case mo-si-periodic --skip-profiles``. JSON goes to
stdout. No input paths, history library or persistent outputs are needed.

Times are independent elapsed offsets, never additive phase durations.
The CLI flushes its candidate summary *after* saving, not at write completion.
The GUI explicitly saves the accepted result once the controller stops.
"""

import argparse
import json
import os
import platform
import subprocess
import sys
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Timer
from time import monotonic
from unittest.mock import patch

import xrr_fitter.api as api

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools.benchmark_history_fixture import build_history_fixture  # noqa: E402
from tools.benchmark_workload import build_identity  # noqa: E402
from tools.fit_latency_events import CliEvents, verify_saved_result  # noqa: E402

MEASUREMENT_SEED = 1702


def load_average():
    return os.getloadavg() if hasattr(os, "getloadavg") else None


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interface", choices=("both", "gui", "cli"), default="both")
    parser.add_argument("--case", choices=("history-mo", "mo-si-periodic"), default="history-mo")
    parser.add_argument("--skip-profiles", action="store_true", help="Preview only; no formal report time")
    parser.add_argument("--timeout", type=int, default=30, help="Per-fit deadline in seconds")
    args = parser.parse_args(argv)
    if not 1 <= args.timeout <= 3600:
        parser.error("--timeout must be between 1 and 3600 seconds")
    return args


def build_project(args, root):
    if args.case == "history-mo":
        project = build_history_fixture(root, MEASUREMENT_SEED).project
    else:
        project = api.load_project(ROOT / "examples" / "mo-si-periodic.xrrproj.json")
    (dataset,) = project.datasets
    if dataset.checkpoint is not None or dataset.last_valid_result is not None:
        raise ValueError("latency fixture must be unfitted")
    config = replace(
        project.fit_config, manual_strategy="local", batch_fit_mode="independent", skip_profiles=args.skip_profiles
    )
    configured = api.set_fit_config(project, config)
    return api.set_expert_mode(api.select_active_dataset(configured, dataset.dataset_id), True)


def _read_stream(process, events, started, timeout):
    # stderr is inherited, never left in an undrained pipe. A blocked readline
    # must also be interrupted if the CLI emits no lines at all.
    deadline = Timer(timeout, process.kill)
    deadline.start()
    try:
        for line in process.stdout:
            received = monotonic() - started
            events.observe(json.loads(line), received)
        code = process.wait()
        exited = monotonic() - started
        if deadline.finished.is_set():
            raise TimeoutError("CLI fit exceeded the deadline")
        return code, exited
    finally:
        deadline.cancel()
        deadline.join()
        if process.poll() is None:
            process.kill()


def observe_cli(command, dataset_id, timeout):
    events = CliEvents(dataset_id)
    environment = dict(os.environ, PYTHONIOENCODING="utf-8")
    started = monotonic()
    with subprocess.Popen(command, stdout=subprocess.PIPE, env=environment) as process:
        launched = monotonic() - started
        code, exited = _read_stream(process, events, started, timeout)
    return {
        **asdict(events),
        "origin": "before Popen; process_start is Popen return, not application readiness",
        "process_start_seconds": launched,
        "process_ready_seconds": None,
        "process_exit_seconds": exited,
        "exit_code": code,
        "preflight_seconds": None,
        "history_query_seconds": None,
        "formal_report_seconds": None,
        "project_write_seconds": None,
        "saved_candidate": None,
    }


def measure_cli(project, root, timeout):
    source, target = root / "input.xrrproj.json", root / "cli.xrrproj.json"
    api.save_project(project, source)
    command = [
        sys.executable,
        "-m",
        "xrr_fitter.cli.main",
        "fit",
        str(source),
        "--strategy",
        "local",
        "--batch-fit",
        "independent",
        "--no-history-read",
        "--no-history-write",
        "--json-progress",
        "--output",
        str(target),
    ]
    dataset_id = project.ui_state.active_dataset_id
    row = observe_cli(command, dataset_id, timeout)
    if target.is_file():
        verify_saved_result(row, api.load_project(target), dataset_id)
    return row


def _report(project, args):
    (dataset,) = project.datasets
    config = project.fit_config
    return {
        "schema": "xrr-fit-latency-v1",
        "case": args.case,
        "data_sha256": dataset.source_sha256,
        "points": len(dataset.fit_mask),
        "measurement_seed": MEASUREMENT_SEED if args.case == "history-mo" else None,
        "seed": project.master_seed,
        "strategy": config.manual_strategy,
        "batch_fit_mode": config.batch_fit_mode,
        "skip_profiles": config.skip_profiles,
        "workers": config.local_workers,
        "history": "off",
        "build": build_identity(),
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "load_before": load_average(),
        "clock": "monotonic elapsed seconds at observer; null = not observed or not applicable",
        "formal_report": "finalizing completion received, confirmed by a saved non-preview uncertainty report",
        "cli_result": "first fit_summary with thickness; no CLI write-complete or ready event",
        "gui": None,
        "cli": None,
    }


def run_benchmark(args):
    with TemporaryDirectory(prefix="xrr-fit-latency-") as folder, patch.dict(os.environ):
        root = Path(folder)
        for key in ("XRR_HISTORY_DIR", "XRR_APPROVED_DATA_ROOT", "XRR_APPROVED_REPORT_DIR"):
            os.environ.pop(key, None)
        project = build_project(args, root)
        report = _report(project, args)
        if args.interface in {"both", "gui"}:
            from tools.fit_latency_gui import measure_gui

            report["gui"] = measure_gui(project, root, args.timeout)
        if args.interface in {"both", "cli"}:
            report["cli"] = measure_cli(project, root, args.timeout)
        return report


def main(argv=None):
    report = run_benchmark(parse_args(argv))
    print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    gui, cli = report["gui"], report["cli"]
    if gui and not gui["saved_candidate"]:
        return 1
    if cli and (
        cli["exit_code"] not in (0, 1) or not cli["saved_candidate"] or cli["first_result_event_seconds"] is None
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
