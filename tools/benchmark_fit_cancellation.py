#!/usr/bin/env python3
"""Cancel one synthetic global fit after its first observed progress event.

Run once for warmup and three more times with fresh public spawn jobs. The
--zero-grace negative control requests cancellation normally but immediately
expires the wait for stopped. Its nonzero exit status is intentional. No
result is adopted and no history, user project or approved data is needed.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from unittest.mock import patch

import xrr_fitter.api as api

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools.benchmark_history_fixture import build_history_fixture  # noqa: E402
from tools.benchmark_workload import build_identity  # noqa: E402

MEASUREMENT_SEED = 1702
POLL_SECONDS = 0.002
RSS_INTERVAL = 0.025
REPEATS = 3


@dataclass(frozen=True)
class Budget:
    progress_seconds: float = 10.0
    cancel_seconds: float = 2.0
    reap_seconds: float = 5.0
    rss_bytes: int = 512 << 20


def build_project(root: Path) -> api.XrrProject:
    project = build_history_fixture(root, MEASUREMENT_SEED).project
    config = replace(project.fit_config, manual_strategy="global", batch_fit_mode="independent", skip_profiles=True)
    return api.set_fit_config(project, config)


def rss_bytes(pid: int) -> int | None:
    """Read current RSS, not the observer's lifetime high water mark."""
    if sys.platform not in {"darwin", "linux"}:
        return None
    try:
        output = subprocess.check_output(["ps", "-o", "rss=", "-p", str(pid)], stderr=subprocess.DEVNULL, timeout=0.2)
        kib = int(output)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return kib * 1024 if kib > 0 else None


def pid_exited(pid: int) -> bool | None:
    """Check PID absence separately from the job's stopped flag. Never signal on Windows."""
    if os.name != "posix":
        return None
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except OSError:
        return None
    return False


def _elapsed(start, end):
    return None if start is None or end is None else end - start


@dataclass
class Observation:
    pid: int | None = None
    first_progress_stage: str | None = None
    first_progress_seconds: float | None = None
    cancel_request_seconds: float | None = None
    force_stop_seconds: float | None = None
    terminal: str | None = None
    cancellation: str | None = None
    stopped_seconds: float | None = None
    closed_seconds: float | None = None
    pid_exited_after_close: bool | None = None
    worker_sampled_peak_rss_bytes: int | None = None
    worker_after_close_rss_bytes: int | None = None
    rss_samples: int = 0
    rss_attempts: int = 0
    failures: list[str] = field(default_factory=list)

    def record(self, events, now):
        for event in events:
            if event.kind == "progress" and self.first_progress_seconds is None:
                self.first_progress_seconds = now
                self.first_progress_stage = event.progress.stage
            elif event.kind == "stopped":
                self.stopped_seconds = now
            elif event.kind in {"error", "cancelled", "fit_result"}:
                self.terminal = event.kind
                if event.kind == "cancelled":
                    self.cancellation = event.cancellation
                elif event.kind == "error":
                    self.failures.append(f"{event.error.exception_type}: {event.error.message}")

    def sample(self, budget):
        self.rss_attempts += 1
        value = rss_bytes(self.pid)
        if value is None:
            return
        self.rss_samples += 1
        self.worker_sampled_peak_rss_bytes = max(self.worker_sampled_peak_rss_bytes or 0, value)
        if value > budget.rss_bytes and "memory_limit" not in self.failures:
            self.failures.append("memory_limit")

    def check_closed(self, job, started):
        job.close()
        self.closed_seconds = monotonic() - started
        self.pid_exited_after_close = pid_exited(self.pid)
        if self.pid_exited_after_close is False:
            self.failures.append("pid_still_present")
            self.worker_after_close_rss_bytes = rss_bytes(self.pid)

    def status(self):
        if self.failures:
            return "failed"
        if self.pid_exited_after_close is None or self.worker_sampled_peak_rss_bytes is None:
            return "unverified"
        return "passed"

    def report(self, parent_before):
        if self.cancel_request_seconds is None or self.cancellation != "requested" or self.stopped_seconds is None:
            self.failures.append("no_cooperative_cancellation")
        return {
            **asdict(self),
            "status": self.status(),
            "cancel_to_stopped_seconds": _elapsed(self.cancel_request_seconds, self.stopped_seconds),
            "cancel_to_closed_seconds": _elapsed(self.cancel_request_seconds, self.closed_seconds),
            "force_to_stopped_seconds": _elapsed(self.force_stop_seconds, self.stopped_seconds),
            "parent_before_rss_bytes": parent_before,
            "parent_after_rss_bytes": rss_bytes(os.getpid()),
            "released_bytes": None,
        }


def _wait(job, row, started, budget, phase, deadline):
    """Bound each phase even if a poll returns an event after its deadline."""
    next_sample = 0.0
    while job.is_running:
        now = monotonic()
        if now >= deadline:
            row.failures.append(f"{phase}_timeout")
            return
        if now >= next_sample:
            row.sample(budget)
            next_sample = now + RSS_INTERVAL
            if row.failures and phase != "reap":
                return
        events = job.poll()
        now = monotonic()
        row.record(events, now - started)
        if now > deadline:
            row.failures.append(f"{phase}_timeout")
            return
        if phase == "progress" and row.first_progress_seconds is not None:
            return
        if job.is_running:
            sleep(min(POLL_SECONDS, deadline - now))


def _cleanup(job, row, started, budget):
    try:
        if job.is_running:
            forced = monotonic()
            row.force_stop_seconds = forced - started
            job.force_stop()
            _wait(job, row, started, budget, "reap", forced + budget.reap_seconds)
    except Exception as error:
        row.failures.append(f"reap: {error!r}")
    if not job.is_running:
        try:
            row.check_closed(job, started)
        except Exception as error:
            row.failures.append(f"close: {error!r}")


def measure(project, budget):
    row = Observation()
    parent_before = rss_bytes(os.getpid())
    job = None
    started = monotonic()
    try:
        job = api.start_fit_job(project, history_read=False, history_write=False)
        row.pid = job.pid
        _wait(job, row, started, budget, "progress", started + budget.progress_seconds)
        if job.is_running and row.first_progress_seconds is not None and not row.failures:
            requested = monotonic()
            row.cancel_request_seconds = requested - started
            job.cancel()
            _wait(job, row, started, budget, "cancel", requested + budget.cancel_seconds)
    except Exception as error:
        row.failures.append(f"worker: {error!r}")
    finally:
        if job is not None:
            _cleanup(job, row, started, budget)
    return row.report(parent_before)


def _stats(runs, key):
    values = [row[key] for row in runs if row[key] is not None]
    return {
        "observed": len(values),
        "min": min(values, default=None),
        "median": median(values) if values else None,
        "max": max(values, default=None),
    }


def _summary(runs):
    statuses = [row["status"] for row in runs]
    timeouts = {"progress_timeout", "cancel_timeout", "reap_timeout"}
    return {
        "total": len(runs),
        **{key: statuses.count(key) for key in ("passed", "failed", "unverified")},
        "forced": sum(row["force_stop_seconds"] is not None for row in runs),
        "timed_out": sum(not timeouts.isdisjoint(row["failures"]) for row in runs),
        "over_memory": sum("memory_limit" in row["failures"] for row in runs),
        "exited_after_close": sum(row["pid_exited_after_close"] is True for row in runs),
        "first_progress_seconds": _stats(runs, "first_progress_seconds"),
        "cancel_to_stopped_seconds": _stats(runs, "cancel_to_stopped_seconds"),
        "cancel_to_closed_seconds": _stats(runs, "cancel_to_closed_seconds"),
        "force_to_stopped_seconds": _stats(runs, "force_to_stopped_seconds"),
        "worker_sampled_peak_rss_bytes": _stats(runs, "worker_sampled_peak_rss_bytes"),
    }


def run_benchmark(budget):
    with TemporaryDirectory(prefix="xrr-cancel-") as folder, patch.dict(os.environ):
        for key in ("XRR_HISTORY_DIR", "XRR_APPROVED_DATA_ROOT", "XRR_APPROVED_REPORT_DIR"):
            os.environ.pop(key, None)
        project = build_project(Path(folder))
        dataset = project.datasets[0]
        report = {
            "schema": "xrr-fit-cancellation-v1",
            "budget": asdict(budget),
            "case": "synthetic-history-mo",
            "data_sha256": dataset.source_sha256,
            "points": len(dataset.fit_mask),
            "measurement_seed": MEASUREMENT_SEED,
            "fit_config": asdict(project.fit_config),
            "history": "off",
            "platform": platform.platform(),
            "build": build_identity(),
            "clock": "monotonic seconds from before start_fit_job; cancel/force entry to poll(stopped) or close return",
            "poll_seconds": POLL_SECONDS,
            "rss_interval_seconds": RSS_INTERVAL,
            "memory_scope": (
                "ps RSS samples (KiB to bytes), worker PID only, including startup. Not a continuous peak or tree. "
                "Parent snapshots outside timing; PID absence after close is not a measurement of bytes freed."
            ),
            "aggregation": "Formal runs including failures; observed counts exclude only null measurements.",
        }
        warmup = measure(project, budget)
        runs = [measure(project, budget) for _ in range(REPEATS)]
        return {**report, "warmup": warmup, "runs": runs, "summary": _summary(runs)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zero-grace", action="store_true", help="Exercise timeout and force_stop (expected failure)")
    parser.add_argument("--output", type=Path, help="New JSON evidence file; default: stdout")
    args = parser.parse_args(argv)
    report = run_benchmark(Budget(cancel_seconds=0.0) if args.zero_grace else Budget())
    text = json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2)
    if args.output is None:
        print(text)
    else:
        with args.output.open("x", encoding="utf-8") as output:
            print(text, file=output)
    return int(report["summary"]["passed"] != REPEATS or report["warmup"]["status"] != "passed")


if __name__ == "__main__":
    raise SystemExit(main())
