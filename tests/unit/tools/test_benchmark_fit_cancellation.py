"""Check the observer's clock and failure accounting independently of solver speed.

The scripted worker advances only when polled. The clock also includes time
spent starting the job. Real process smoke tests below exercise both sides of
the same public interface without requiring a specific machine speed.
"""

import json
import os
from types import SimpleNamespace

import pytest


class Job:
    pid = 1234

    def __init__(self, stream):
        self.stream = iter(stream)
        self.calls = []
        self.is_running = True

    def poll(self):
        assert self.is_running
        kinds = next(self.stream, ())
        if isinstance(kinds, Exception):
            raise kinds
        self.calls.extend(kinds)
        self.is_running = "stopped" not in kinds
        return tuple(
            SimpleNamespace(
                kind=kind,
                progress=SimpleNamespace(stage="search"),
                cancellation="force_stop" if "force" in self.calls else "requested",
                error=SimpleNamespace(exception_type="RuntimeError", message="worker failure"),
            )
            for kind in kinds
        )

    def cancel(self):
        self.calls.append("cancel")

    def force_stop(self):
        self.calls.append("force")

    def close(self):
        assert not self.is_running
        self.calls.append("close")


PROGRESS = ("progress",)
STOP = ("cancelled", "stopped")


@pytest.fixture
def tool(load_tool_module, monkeypatch):
    module = load_tool_module("benchmark_fit_cancellation")
    clock = [100.0]

    def tick(seconds):
        clock[0] += seconds

    monkeypatch.setattr(module, "monotonic", lambda: clock[0])
    monkeypatch.setattr(module, "sleep", tick)
    monkeypatch.setattr(module, "rss_bytes", lambda pid: 8192 if pid == Job.pid else 4096)
    monkeypatch.setattr(module, "pid_exited", lambda pid: True)
    return module


def observe(tool, monkeypatch, stream, **limits):
    job = Job(stream)

    def start(project, *, history_read, history_write):
        assert not history_read and not history_write
        tool.sleep(0.25)
        return job

    monkeypatch.setattr(tool.api, "start_fit_job", start)
    return job.calls, tool.measure(None, tool.Budget(**limits))


def test_cancel_once_only_after_progress_then_observe_exit_after_close(tool, monkeypatch):
    job = Job([(), PROGRESS, PROGRESS, STOP])
    monkeypatch.setattr(tool.api, "start_fit_job", lambda *a, **kw: job)

    def exited(pid):
        assert pid == job.pid and job.calls[-1] == "close"
        return True

    monkeypatch.setattr(tool, "pid_exited", exited)
    row = tool.measure(None, tool.Budget())
    assert job.calls == ["progress", "cancel", "progress", "cancelled", "stopped", "close"]
    assert row["status"] == "passed" and row["cancellation"] == "requested"
    assert row["cancel_request_seconds"] >= row["first_progress_seconds"] > 0
    assert row["cancel_to_stopped_seconds"] == pytest.approx(row["stopped_seconds"] - row["cancel_request_seconds"])
    assert 0 < row["cancel_to_stopped_seconds"] <= row["cancel_to_closed_seconds"]
    assert row["worker_sampled_peak_rss_bytes"] == 8192
    assert row["parent_before_rss_bytes"] == row["parent_after_rss_bytes"] == 4096
    assert row["pid_exited_after_close"] and row["worker_after_close_rss_bytes"] is None
    assert row["released_bytes"] is None


def test_zero_grace_is_failure_despite_cancelled_event_and_verified_exit(tool, monkeypatch):
    calls, row = observe(tool, monkeypatch, [PROGRESS, STOP], cancel_seconds=0)
    assert calls == ["progress", "cancel", "force", "cancelled", "stopped", "close"]
    assert row["status"] == "failed" and "cancel_timeout" in row["failures"]
    assert row["force_stop_seconds"] >= row["cancel_request_seconds"] >= 0.25
    assert row["cancellation"] == "force_stop" and row["pid_exited_after_close"]


def test_late_requested_terminal_is_still_a_timeout_and_counted_in_timings(tool, monkeypatch):
    # A worker may queue a cooperative acknowledgement just before force_stop.
    # That terminal label cannot override the observer's expired deadline.
    job = Job([PROGRESS, (), (), (), STOP])
    monkeypatch.setattr(tool.api, "start_fit_job", lambda *a, **kw: job)
    monkeypatch.setattr(job, "force_stop", lambda: job.calls.append("late-force"))
    row = tool.measure(None, tool.Budget(cancel_seconds=0.005))
    assert row["cancellation"] == "requested" and "late-force" in job.calls
    assert row["status"] == "failed" and "cancel_timeout" in row["failures"]
    summary = tool._summary([row])
    assert summary["timed_out"] == summary["forced"] == summary["failed"] == 1
    assert summary["cancel_to_stopped_seconds"]["median"] == pytest.approx(0.005)


def test_startup_counts_toward_deadline_and_never_invents_a_cancel_latency(tool, monkeypatch):
    calls, row = observe(tool, monkeypatch, [STOP], progress_seconds=0.1)
    assert calls == ["force", "cancelled", "stopped", "close"]
    assert "progress_timeout" in row["failures"]
    assert row["first_progress_seconds"] is row["cancel_request_seconds"] is row["cancel_to_stopped_seconds"] is None


def test_memory_breach_forces_cleanup_and_cannot_pass(tool, monkeypatch):
    calls, row = observe(tool, monkeypatch, [(), STOP], rss_bytes=8191)
    assert "force" in calls and calls[-1] == "close"
    assert row["status"] == "failed" and "memory_limit" in row["failures"]
    assert row["worker_sampled_peak_rss_bytes"] == 8192
    assert tool._summary([row])["over_memory"] == 1


@pytest.mark.parametrize("kinds", [("progress", "fit_result", "stopped"), ("error", "stopped")])
def test_already_finished_or_failed_is_not_a_cancel(tool, monkeypatch, kinds):
    calls, row = observe(tool, monkeypatch, [kinds])
    assert "cancel" not in calls and calls[-1] == "close"
    assert row["status"] == "failed" and row["terminal"] == kinds[-2]
    assert row["cancel_to_stopped_seconds"] is None


def test_poll_exception_still_forces_and_closes(tool, monkeypatch):
    calls, row = observe(tool, monkeypatch, [RuntimeError("poll failed"), STOP])
    assert calls == ["force", "cancelled", "stopped", "close"]
    assert row["status"] == "failed" and "poll failed" in str(row["failures"])


def test_unresponsive_worker_has_bounded_drain_and_no_false_close(tool, monkeypatch):
    calls, row = observe(tool, monkeypatch, [PROGRESS], cancel_seconds=0, reap_seconds=0.01)
    assert calls == ["progress", "cancel", "force"]
    assert "reap_timeout" in row["failures"]
    assert row["cancel_to_stopped_seconds"] is row["closed_seconds"] is row["pid_exited_after_close"] is None


@pytest.mark.parametrize("exited,expected", [(False, "failed"), (None, "unverified"), (True, "unverified")])
def test_unobserved_memory_or_exit_cannot_pass(tool, monkeypatch, exited, expected):
    monkeypatch.setattr(tool, "pid_exited", lambda pid: exited)
    monkeypatch.setattr(tool, "rss_bytes", lambda pid: None)
    _, row = observe(tool, monkeypatch, [PROGRESS, STOP])
    assert row["status"] == expected and row["pid_exited_after_close"] is exited
    assert row["worker_sampled_peak_rss_bytes"] is row["worker_after_close_rss_bytes"] is None


@pytest.mark.parametrize("output,expected", [(b"  512\n", 512 * 1024), (b"", None), (b"0", None)])
def test_rss_converts_kib_without_treating_a_missing_sample_as_zero(load_tool_module, monkeypatch, output, expected):
    module = load_tool_module("benchmark_fit_cancellation")
    monkeypatch.setattr(module.sys, "platform", "darwin")
    monkeypatch.setattr(module.subprocess, "check_output", lambda *a, **kw: output)
    assert module.rss_bytes(123) == expected


def test_close_failure_cannot_be_reported_as_an_exited_pid(tool, monkeypatch):
    job = Job([PROGRESS, STOP])
    monkeypatch.setattr(tool.api, "start_fit_job", lambda *a, **kw: job)

    def fail():
        raise OSError("close failed")

    monkeypatch.setattr(job, "close", fail)
    row = tool.measure(None, tool.Budget())
    assert row["status"] == "failed" and "close failed" in str(row["failures"])
    assert row["closed_seconds"] is row["pid_exited_after_close"] is None


def test_failed_runs_remain_in_denominator_with_separate_warmup(tool, monkeypatch, tmp_path):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path))
    monkeypatch.setenv("XRR_APPROVED_DATA_ROOT", "not-an-input")
    streams = iter([[PROGRESS, STOP], [PROGRESS, STOP], [("error", "stopped")], [PROGRESS, STOP]])

    def start(project, *, history_read, history_write):
        assert not history_read and not history_write
        assert "XRR_HISTORY_DIR" not in os.environ and "XRR_APPROVED_DATA_ROOT" not in os.environ
        assert project.fit_config.skip_profiles and project.fit_config.local_workers == 1
        return Job(next(streams))

    monkeypatch.setattr(tool.api, "start_fit_job", start)
    target = tmp_path / "baseline.json"
    assert tool.main(["--output", str(target)]) == 1
    report = json.loads(target.read_text(encoding="utf-8"))
    assert report["budget"] == {"progress_seconds": 10, "cancel_seconds": 2, "reap_seconds": 5, "rss_bytes": 512 << 20}
    assert report["warmup"]["status"] == "passed"
    assert len(report["runs"]) == report["summary"]["total"] == 3
    assert report["summary"]["failed"] == 1 and report["summary"]["passed"] == 2
    assert report["summary"]["cancel_to_stopped_seconds"]["observed"] == 2
    assert os.environ["XRR_HISTORY_DIR"] == str(tmp_path)


@pytest.mark.spawn
@pytest.mark.parametrize("grace", [2.0, 0.0])
def test_public_spawn_after_real_progress(load_tool_module, tmp_path, monkeypatch, grace):
    module = load_tool_module("benchmark_fit_cancellation")
    history = tmp_path / "history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(history))
    row = module.measure(module.build_project(tmp_path), module.Budget(cancel_seconds=grace))
    assert row["pid"] != os.getpid() and row["first_progress_stage"]
    assert row["cancel_to_stopped_seconds"] > 0
    assert row["closed_seconds"] >= row["stopped_seconds"] and not history.exists()
    if os.name == "posix":
        assert row["pid_exited_after_close"] is True
    if grace:
        assert row["terminal"] == "cancelled" and row["cancellation"] == "requested" and not row["failures"]
    else:
        assert "cancel_timeout" in row["failures"] and row["force_stop_seconds"] is not None
