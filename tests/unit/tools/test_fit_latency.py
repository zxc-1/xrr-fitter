"""Offline latency tool contracts. Only the manual smoke test launches a fit."""

import json
import os
import sys
from types import SimpleNamespace

import pytest

import xrr_fitter.api as api


@pytest.mark.parametrize("case,points", [("history-mo", 160), ("mo-si-periodic", 1800)])
def test_only_fresh_reproducible_local_inputs(load_tool_module, tmp_path, case, points):
    tool = load_tool_module("benchmark_fit_latency")
    args = tool.parse_args(["--case", case, "--skip-profiles"])
    project = tool.build_project(args, tmp_path / "one")
    (dataset,) = project.datasets
    assert dataset.last_valid_result is dataset.checkpoint is None
    assert len(dataset.fit_mask) == points
    assert project.ui_state.active_dataset_id == dataset.dataset_id
    assert project.ui_state.expert_mode and project.fit_config.skip_profiles
    _check_same_input(tool, case, project, tmp_path)


def _check_same_input(tool, case, project, root):
    other = tool.build_project(tool.parse_args(["--case", case]), root / "two")
    assert not other.fit_config.skip_profiles
    assert other.datasets[0].source_sha256 == project.datasets[0].source_sha256
    assert other.master_seed == project.master_seed
    assert project.fit_config.manual_strategy == "local"
    assert project.fit_config.batch_fit_mode == "independent"


@pytest.mark.parametrize("args", [["--case", "private.json"], ["--timeout", "0"], ["--timeout", "-1"]])
def test_user_projects_and_unbounded_deadlines_are_not_supported(load_tool_module, args):
    tool = load_tool_module("benchmark_fit_latency")
    with pytest.raises(SystemExit):
        tool.parse_args(args)


def test_load_is_observed_only_on_supported_hosts(load_tool_module, monkeypatch):
    tool = load_tool_module("benchmark_fit_latency")
    monkeypatch.setattr(os, "getloadavg", lambda: (0.7, 0.5, 0.2), raising=False)
    assert tool.load_average() == (0.7, 0.5, 0.2)
    monkeypatch.delattr(os, "getloadavg")
    assert tool.load_average() is None


def test_benchmark_disables_user_history_and_never_reports_the_temp_path(load_tool_module, monkeypatch, tmp_path):
    tool = load_tool_module("benchmark_fit_latency")
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path))
    monkeypatch.setenv("XRR_APPROVED_DATA_ROOT", "private")

    def check_cli(project, root, timeout):
        assert not api.fit_history_configured()
        assert "XRR_APPROVED_DATA_ROOT" not in os.environ
        assert root != tmp_path and root.is_dir()
        assert timeout == 15
        assert not project.fit_config.skip_profiles
        return {"terminal_seconds": 1.0, "project_write_seconds": None}

    monkeypatch.setattr(tool, "measure_cli", check_cli)
    report = tool.run_benchmark(tool.parse_args(["--interface", "cli", "--timeout", "15"]))
    assert report["gui"] is None
    assert report["cli"]["project_write_seconds"] is None
    assert report["history"] == "off"
    assert report["cpu_count"] == os.cpu_count()
    assert str(tmp_path) not in json.dumps(report, allow_nan=False)
    assert os.environ["XRR_HISTORY_DIR"] == str(tmp_path)


def test_cli_observes_the_real_line_stream_without_claiming_an_unseen_write(load_tool_module):
    tool = load_tool_module("benchmark_fit_latency")
    # Exercise the stream and exit-code path without running another fit.
    progress = {"dataset_id": "D1", "stage": "local", "completed": 1, "total": 1}
    summary = {"type": "fit_summary", "dataset_id": "D1", "status": "preview", "thickness_a": {"a": 70}}
    script = (
        f"print({json.dumps(progress)!r}, flush=True)\nprint({json.dumps(summary)!r}, flush=True)\nraise SystemExit(1)"
    )
    row = tool.observe_cli([sys.executable, "-c", script], "D1", 5)
    assert 0 <= row["process_start_seconds"] <= row["first_progress_seconds"] <= row["first_result_event_seconds"]
    assert row["first_result_event_seconds"] == row["terminal_seconds"] <= row["process_exit_seconds"]
    assert row["exit_code"] == 1
    assert row["project_write_seconds"] is row["formal_report_seconds"] is None


def test_cli_progress_only_exits_with_null_result_and_terminal(load_tool_module):
    tool = load_tool_module("benchmark_fit_latency")
    row = tool.observe_cli([sys.executable, "-c", "pass"], "D1", 5)
    assert row["terminal_seconds"] is row["first_result_event_seconds"] is None
    assert row["first_progress_seconds"] is row["finalizing_event_seconds"] is None


def test_gui_fast_terminal_without_a_paint_does_not_invent_one(load_tool_module):
    tool = load_tool_module("fit_latency_events")
    probe = tool.GuiObservation("D1", None)
    marker = api.FitProgress("D1", "finalizing", 1, 1, 1.0, "completed")
    probe.observe(SimpleNamespace(kind="progress", progress=marker), 0.6)
    probe.observe(SimpleNamespace(kind="fit_result"), 0.8)
    probe.observe(SimpleNamespace(kind="stopped"), 0.9)
    row = probe.record()
    assert row["finalizing_event_seconds"] == 0.6
    assert row["terminal_seconds"] == 0.8
    assert (
        row["first_paint_seconds"] is row["local_event_seconds"] is row["paint_samples"] is row["paint_source"] is None
    )
    assert row["formal_report_seconds"] is row["project_write_seconds"] is row["history_query_seconds"] is None


def test_observe_actual_api_return_only_and_restore_on_error(load_tool_module, tmp_path):
    tool = load_tool_module("benchmark_fit_latency")
    gui = load_tool_module("fit_latency_gui")
    project = tool.build_project(tool.parse_args([]), tmp_path)
    original = api.preflight_fit
    row = {}
    with gui.observe_return("preflight_fit", row, "preflight_seconds", lambda: 0.1):
        assert api.preflight_fit(project).ready
    assert row == {"preflight_seconds": 0.1}
    assert api.preflight_fit is original
    save = api.save_project
    with (
        pytest.raises(FileNotFoundError),
        gui.observe_return("save_project", row, "project_write_seconds", lambda: 1.0),
    ):
        api.save_project(project, tmp_path / "missing" / "file.json")
    assert "project_write_seconds" not in row
    assert api.save_project is save
