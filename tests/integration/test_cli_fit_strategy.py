"""Exercise CLI strategy selection, escalation and opt-out switches."""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from tests.integration.test_cli_workflow import _fast_single_project, _guarded_environment, _run, _write_example_project
from tests.integration.test_joint_fit_workflow import _joint_project
from tests.unit.services.test_automatic_restart_scope import _cancel_at, _mixed_automatic, _two_batches

import xrr_fitter.api as api
from xrr_fitter.cli import commands
from xrr_fitter.cli.main import main

ISOLATED_JSON = ("--json-progress", "--no-history-read", "--no-history-write")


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
    expected = {
        "strategy": "local",
        "batch_fit_mode": "independent",
        "scope": ["single-layer"],
        "members": ["single-layer"],
        "executed_stages": ["local"],
    }
    for record in records:
        assert record["preview"] is True
        assert {key: record[key] for key in expected} == expected
        assert "reasons" in record


def _summaries(stdout):
    return {row["dataset_id"]: row for row in map(json.loads, stdout.splitlines()) if row.get("type") == "fit_summary"}


def _save_cancelled_automatic(project, tmp_path, batch_id):
    def cancel(_event):
        raise InterruptedError("cancelled")

    stopped = api.fit_automatically(
        project, batch_id, progress_callback=cancel, history_read=False, history_write=False
    )
    assert stopped.cancelled and stopped.updated_project.refinement_restart is not None
    path = tmp_path / "stopped.xrrproj.json"
    api.save_project(stopped.updated_project, path)
    return path


@pytest.mark.parametrize("flags", [("--auto",), ()], ids=["auto", "saved-auto-joint"])
def test_cli_automatic_restart_reports_only_the_frozen_batch(tmp_path, flags):
    path = _save_cancelled_automatic(_two_batches(tmp_path, "smart"), tmp_path, "second")
    readiness = api.preflight_automatic_fit(api.load_project(path))
    assert readiness.ready and "本批 second" in readiness.message

    result = _run(("fit", str(path), *flags, *ISOLATED_JSON), _guarded_environment(tmp_path))
    records = list(map(json.loads, result.stdout.splitlines()))
    expected = ["other-left", "other-right"]
    assert any("stage" in row for row in records), result.stderr
    summaries = [row for row in records if row.get("type") == "fit_summary"]
    assert [row["dataset_id"] for row in summaries] == expected
    assert all(row["status"] == row["automatic_status"] == "passed" for row in summaries)
    assert {tuple(row["scope"]) for row in records} == {tuple(expected)}, (result.returncode, result.stderr)
    assert "本次未发布" not in result.stderr
    assert result.returncode == 0, result.stderr


def test_cli_automatic_checkpoint_after_second_cancel_keeps_only_pending_member(tmp_path):
    project = _mixed_automatic(tmp_path)
    batch = project.datasets[0].automation.import_batch_id
    stopped = _cancel_at(project, batch, None, "C", tmp_path / "first.xrrproj.json")
    path = tmp_path / "second.xrrproj.json"
    _cancel_at(stopped, None, None, "D", path)
    result = _run(("fit", str(path), "--auto", *ISOLATED_JSON), _guarded_environment(tmp_path))
    assert result.returncode == 0, result.stderr
    assert list(_summaries(result.stdout)) == ["P2"]
    records = list(map(json.loads, result.stdout.splitlines()))
    assert {tuple(row["scope"]) for row in records} == {("P2",)}
    assert "本次未发布" not in result.stderr


def _save_with_stale_first_source(tmp_path, frozen_batch):
    project = _two_batches(tmp_path, "smart")
    left, *others = project.datasets
    source = tmp_path / "first-left.xy"
    content = Path(left.source_path).read_bytes()
    source.write_bytes(content)
    project = replace(project, datasets=(replace(left, source_path=str(source)), *others))
    if frozen_batch is None:
        path = tmp_path / "whole.xrrproj.json"
        api.save_project(project, path)
    else:
        path = _save_cancelled_automatic(project, tmp_path, frozen_batch)
    source.write_bytes(content + b"\n")
    return path


@pytest.mark.parametrize("flags", [("--auto",), ()], ids=["auto", "saved-auto-joint"])
def test_cli_restart_ignores_stale_source_outside_frozen_batch(tmp_path, capsys, flags):
    path = _save_with_stale_first_source(tmp_path, "second")
    assert api.preflight_automatic_fit(api.load_project(path)).ready
    code = main(["fit", str(path), *flags, *ISOLATED_JSON])
    output = capsys.readouterr()
    assert code == 0, output.err
    assert list(_summaries(output.out)) == ["other-left", "other-right"]


@pytest.mark.parametrize(
    "frozen_batch, flags",
    [("first", ()), (None, ()), ("second", ("--skip-profiles",))],
    ids=["same-batch", "whole-project", "restart-cleared-by-config"],
)
def test_cli_fit_rejects_stale_source_in_scope(tmp_path, capsys, frozen_batch, flags):
    path = _save_with_stale_first_source(tmp_path, frozen_batch)
    assert main(["fit", str(path), "--auto", *flags, *ISOLATED_JSON]) == 3
    output = capsys.readouterr()
    assert "源文件" in output.err
    assert not output.out


@pytest.mark.parametrize(
    "cancelled, batch_id",
    [(False, None), (True, None), (True, "second")],
    ids=["whole-project", "whole-project-restart", "same-batch"],
)
def test_cli_automatic_retry_still_reports_unpublished_failures_in_scope(tmp_path, cancelled, batch_id):
    project = _two_batches(tmp_path, "smart")
    row = project.datasets[-1]
    failed = replace(row.automation, status=api.AutomaticStatus.FAILED, reason="no valid candidate")
    earlier = replace(row, dataset_id="earlier", automation=failed)
    project = replace(project, datasets=(*project.datasets, earlier))
    if cancelled:
        path = _save_cancelled_automatic(project, tmp_path, batch_id)
    else:
        path = tmp_path / "retry.xrrproj.json"
        api.save_project(project, path)

    result = _run(("fit", str(path), "--auto", *ISOLATED_JSON), _guarded_environment(tmp_path))
    expected = ["other-left", "other-right"] if batch_id else ["left", "right", "other-left", "other-right"]
    summaries = _summaries(result.stdout)
    assert list(summaries) == expected, result.stderr
    assert all(row["scope"] == expected and row["status"] == "passed" for row in summaries.values())
    assert [line.split(":")[0] for line in result.stderr.splitlines() if "本次未发布" in line] == ["earlier"]
    assert result.returncode == 1


@pytest.mark.parametrize(
    "build,selected", [(_fast_single_project, ["local", "multistart"]), (_joint_project, list("ABCDE"))]
)
def test_smart_escalation_separates_actual_search_from_selected_report(tmp_path, build, selected):
    project = build()
    path = tmp_path / "smart.xrrproj.json"
    api.save_project(project, path)
    args = ("fit", str(path), "--strategy", "smart", "--skip-profiles", *ISOLATED_JSON)
    result = _run(args, _guarded_environment(tmp_path))
    assert result.returncode in {0, 1}, result.stderr
    members = [dataset.dataset_id for dataset in project.datasets]
    summaries = _summaries(result.stdout)
    assert set(summaries) == set(members)
    for row in summaries.values():
        assert row["stages"] == selected
        assert [d["action"] for d in row["decisions"]] == ["multistart", "global"]
        assert row["executed_stages"] == ["local", "multistart", *"ABCDE"]
        assert row["members"] == members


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
    stdout = capsys.readouterr().out
    summaries = _summaries(stdout)
    assert {key: row["executed_stages"] for key, row in summaries.items()} == {"left": ["local"], "right": ["C"]}
    events = [row for row in map(json.loads, stdout.splitlines()) if "stage" in row]
    assert [row["members"] for row in events] == [["left"], [], ["right"], ["right", "other"], ["left"]]
    assert [row["executed_stages"] for row in events] == [["local"], [], [], ["C"], ["local"]]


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
    args = ("fit", str(_write_example_project(tmp_path)), "--strategy", "local", "--skip-profiles", *ISOLATED_JSON)
    result = _run(args, env)
    assert result.returncode == 1, result.stderr
    assert not history.exists()
    summary = _summaries(result.stdout)["single-layer"]
    assert not {"history_id", "history_initials", "history_rejections"}.intersection(summary)
