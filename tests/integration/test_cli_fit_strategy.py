import json
from pathlib import Path

import pytest
from tests.integration.test_cli_workflow import _fast_single_project, _guarded_environment, _run, _write_example_project
from tests.integration.test_joint_fit_workflow import _joint_project

import xrr_fitter.api as api
from xrr_fitter.cli import commands
from xrr_fitter.cli.main import main


@pytest.mark.parametrize("batch", [(), ("--batch-fit", "independent")])
def test_cli_local_preview_reports_real_search_and_review(tmp_path: Path, batch) -> None:
    project_path = _write_example_project(tmp_path)
    result = _run(
        ("fit", str(project_path), "--strategy", "local", *batch, "--skip-profiles", "--json-progress"),
        _guarded_environment(tmp_path),
    )
    assert result.returncode == 1, result.stdout + result.stderr
    records = list(map(json.loads, result.stdout.splitlines()))
    assert records[0]["stage"] == "local"
    _assert_search_context(records)
    assert records[-1]["status"] in {"preview", "review"}
    assert "insufficient_cluster_support" in records[-1]["reasons"]
    assert records[-1]["stages"] == ["local"]
    assert records[-1]["executed_stages"] == ["local"]


def _assert_search_context(records):
    for record in records:
        assert record["strategy"] == "local"
        assert record["batch_fit_mode"] == "independent"
        assert record["preview"] is True


def _summaries(stdout):
    return {row["dataset_id"]: row for row in map(json.loads, stdout.splitlines()) if row.get("type") == "fit_summary"}


@pytest.mark.parametrize("build", [_fast_single_project, _joint_project])
def test_smart_escalation_separates_actual_search_from_selected_report(tmp_path, build):
    project = build()
    path = tmp_path / "smart.xrrproj.json"
    api.save_project(project, path)
    result = _run(
        (
            "fit",
            str(path),
            "--strategy",
            "smart",
            "--skip-profiles",
            "--json-progress",
            "--no-history-read",
            "--no-history-write",
        ),
        _guarded_environment(tmp_path),
    )
    assert result.returncode in {0, 1}, result.stderr
    summaries = _summaries(result.stdout)
    assert set(summaries) == {dataset.dataset_id for dataset in project.datasets}
    for row in summaries.values():
        assert row["stages"] == list("ABCDE")
        assert row["executed_stages"] == ["local", "multistart", *"ABCDE"]


def test_search_trace_uses_only_members_with_observed_work(tmp_path, monkeypatch, capsys):
    path = tmp_path / "mixed.xrrproj.json"
    api.save_project(_joint_project(), path)

    def replay(project, arguments, sink):
        sink(api.FitProgress("left", "local", 1, 1, 1.0, "local"))
        sink(api.FitProgress(None, "A", 1, 1, 1.0, "unattributed"))
        sink(api.FitProgress("right", "B", 0, 0, 1.0, "skipped"))
        sink(api.FitProgress(None, "C", 1, 1, 1.0, "joint", dataset_objectives=(("right", 1.0), ("other", 1.0))))
        sink(api.FitProgress("left", "local", 1, 1, 1.0, "repeated"))
        return api.fit_project(project, strategy=arguments.strategy, history_read=False, history_write=False)

    monkeypatch.setattr(commands, "_fit_result", replay)
    main(["fit", str(path), "--strategy", "local", "--skip-profiles", "--json-progress"])
    summaries = _summaries(capsys.readouterr().out)
    assert {key: row["executed_stages"] for key, row in summaries.items()} == {"left": ["local"], "right": ["C"]}


def test_history_read_warning_is_in_job_summary_and_stderr(tmp_path):
    history = tmp_path / "history"
    (history / "records").mkdir(parents=True)
    (history / "records" / "invalid.json").write_text("{", encoding="utf-8")
    env = dict(_guarded_environment(tmp_path), XRR_HISTORY_DIR=str(history))
    result = _run(
        ("fit", str(_write_example_project(tmp_path)), "--strategy", "local", "--skip-profiles", "--json-progress"), env
    )
    (warning,) = (line for line in result.stderr.splitlines() if "历史读取失败" in line)
    summary = _summaries(result.stdout)["single-layer"]
    assert warning in summary["job_warnings"]
    assert warning not in summary["reasons"]


def test_cli_explicit_batch_conflict_precedes_fitting(tmp_path: Path) -> None:
    result = _run(
        ("fit", str(_write_example_project(tmp_path)), "--auto", "--batch-fit", "custom-joint"),
        _guarded_environment(tmp_path),
    )
    assert result.returncode == 2
    assert "--auto cannot be used with custom-joint" in result.stderr
    assert not result.stdout


def test_cli_opt_out_disables_both_history_operations(tmp_path):
    history = tmp_path / "history"
    env = dict(_guarded_environment(tmp_path), XRR_HISTORY_DIR=str(history))
    result = _run(
        (
            "fit",
            str(_write_example_project(tmp_path)),
            "--strategy",
            "local",
            "--skip-profiles",
            "--no-history-read",
            "--no-history-write",
            "--json-progress",
        ),
        env,
    )
    assert result.returncode == 1, result.stderr
    assert not history.exists()
