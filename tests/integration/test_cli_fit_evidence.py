"""Compare live CLI evidence with the published fit and saved checkpoints.

The request owns the scope, events own the work observed in this invocation,
and the result owns the retained stages. These can all differ on a retry.
"""

import json
from dataclasses import replace

import pytest
from tests.integration.test_cli_workflow import _fast_single_project
from tests.integration.test_joint_fit_workflow import _automatic_joint_project, _joint_project
from tests.unit.services.test_history_execution import SINGLE_THICKNESS
from tests.unit.services.test_history_execution import _project as _history_project

import xrr_fitter.api as api
from xrr_fitter.cli.main import main


def _isolated_fit(project, tmp_path, capsys, *flags):
    path = tmp_path / "request.json"
    api.save_project(project, path)
    code = main(["fit", str(path), *flags, "--json-progress", "--no-history-read", "--no-history-write"])
    output = capsys.readouterr()
    assert code in {0, 1}, output.err
    return list(map(json.loads, output.out.splitlines()))


def _terminals(records):
    return [row for row in records if row.get("type") == "fit_summary"]


@pytest.mark.parametrize("build", [_fast_single_project, _joint_project])
def test_smart_progress_reports_scope_and_work_as_it_happens(tmp_path, capsys, build):
    project = build()
    members = [dataset.dataset_id for dataset in project.datasets]
    records = _isolated_fit(project, tmp_path, capsys, "--strategy", "smart", "--skip-profiles")
    assert all(row["scope"] == members for row in records)
    local = next(row for row in records if row.get("stage") == "local" and row["completed"])
    assert local["members"] == members
    assert local["executed_stages"] == ["local"]
    assert local["reasons"] == []
    assert any(
        row.get("stage") == "multistart" and row["executed_stages"] == ["local", "multistart"] for row in records
    )
    _assert_smart_decisions(records, members)


def _assert_smart_decisions(records, members):
    decisions = [row for row in records if row.get("stage") == "search-decision"]
    assert [row["decision"]["stage"] for row in decisions] == ["local", "multistart"]
    assert all(row["members"] == members and row["reasons"] for row in decisions)
    assert decisions[0]["decision"]["action"] == "multistart"
    details = decisions[0]["decision"]["raw_reasons"]
    assert len(details) == len(members)
    assert any("insufficient_cluster_support" in row for row in details)
    summaries = _terminals(records)
    assert len(summaries) == len(members)
    for row in summaries:
        _assert_published_budget(row, decisions)


def _assert_published_budget(row, decisions):
    assert row["decisions"] == [event["decision"] for event in decisions]
    for d in row["decisions"]:
        assert 0 < d["optimizer_nfev"] <= d["optimizer_nfev_limit"]
        assert d["remaining_nfev"] == d["optimizer_nfev_limit"] - d["optimizer_nfev"]


def _mixed_project(tmp_path):
    project = _automatic_joint_project(tmp_path)
    config = project.fit_config
    budget = replace(config.budget, local_min_nfev=70)
    project = api.set_fit_config(project, replace(config, budget=budget, profile_steps=5))
    left, right = project.datasets
    manual = replace(left, dataset_id="manual", automation=api.DatasetAutomation())
    done = replace(left, dataset_id="done", automation=replace(left.automation, status=api.AutomaticStatus.PASSED))
    return replace(project, datasets=(left, manual, done, right))


def test_auto_joint_progress_keeps_original_runnable_scope_and_actual_members(tmp_path, capsys):
    records = _isolated_fit(
        _mixed_project(tmp_path), tmp_path, capsys, "--batch-fit", "auto-joint", "--strategy", "smart"
    )
    assert all(row["scope"] == ["left", "right"] for row in records)
    assert all(row["automatic"] for row in records)
    summaries = _terminals(records)
    assert [row["dataset_id"] for row in summaries] == ["left", "right"]
    for row in summaries:
        _assert_auto_member(row)


def _assert_auto_member(row):
    assert row["members"] == ["left", "right"]
    assert row["strategy"] == "smart"
    assert row["batch_fit_mode"] == "auto-joint"
    assert row["automatic_status"] == row["status"]


def _seed_history(tmp_path, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "private-history"))
    project = _history_project(tmp_path / "private-donor")
    api.fit_project(project, strategy="smart", history_read=False)
    (record,) = api.list_fit_history()
    return project, record


def _local_output(project, tmp_path, capsys, *flags):
    path = tmp_path / "request.json"
    api.save_project(project, path)
    code = main(["fit", str(path), "--strategy", "local", "--no-history-write", *flags])
    output = capsys.readouterr()
    assert code == 1, output
    assert "private-" not in output.out + output.err
    return output


def _history_summary(project, tmp_path, capsys):
    output = _local_output(project, tmp_path, capsys, "--json-progress")
    (summary,) = _terminals(map(json.loads, output.out.splitlines()))
    return summary


def test_history_summary_separates_frozen_initials_from_declarations(tmp_path, monkeypatch, capsys):
    _, record = _seed_history(tmp_path, monkeypatch)
    project = _history_project(tmp_path / "target", shift=True)
    summary = _history_summary(project, tmp_path, capsys)
    assert summary["declared_initials"][SINGLE_THICKNESS] == 70.0
    assert summary["declared_sources"][SINGLE_THICKNESS] == "default"
    assert summary["history_id"] == record.record_id
    assert summary["history_initials"] == {SINGLE_THICKNESS: record.parameters[SINGLE_THICKNESS]}
    assert "history_rejections" not in summary


def test_same_measurement_rejection_is_not_a_quality_reason(tmp_path, monkeypatch, capsys):
    project, _ = _seed_history(tmp_path, monkeypatch)
    summary = _history_summary(project, tmp_path, capsys)
    assert "same_or_unknown_measurement=1" in " ".join(summary["history_rejections"])
    assert "history_id" not in summary
    assert "history_initials" not in summary
    assert not set(summary["history_rejections"]).intersection(summary["reasons"])


def test_text_summary_identifies_history_and_observed_path_on_one_line(tmp_path, monkeypatch, capsys):
    original, record = _seed_history(tmp_path, monkeypatch)
    target = _history_project(tmp_path / "target", shift=True)
    output = _local_output(target, tmp_path, capsys)
    (line,) = output.out.splitlines()
    for label in (
        "范围",
        "实际成员",
        "策略=local",
        "实算路径=local",
        "原因",
        "insufficient_cluster_support",
        "声明",
        "补值",
        record.record_id,
        f"{SINGLE_THICKNESS}=70",
    ):
        assert label in line, line
    rejected = _local_output(original, tmp_path, capsys)
    assert "历史拒绝原因" in rejected.out
    assert "same_or_unknown_measurement=1" in rejected.out


def _checkpoint_project():
    checkpoints = []
    api.fit_project(
        _fast_single_project(),
        strategy="smart",
        checkpoint_callback=checkpoints.append,
        history_read=False,
        history_write=False,
    )
    return next(p for p in checkpoints if p.datasets[0].checkpoint is not None)


def test_resumed_intent_shows_frozen_prefix_separately_from_current_progress(tmp_path, capsys):
    project = _checkpoint_project()
    prefix = project.datasets[0].checkpoint.execution.executed_stages
    (row,) = _terminals(_isolated_fit(project, tmp_path, capsys))
    assert row["strategy"] == "smart"
    assert row["run_stages"][: len(prefix)] == list(prefix)
    assert row["run_stages"][-1] == "E"
    assert "local" not in row["executed_stages"]
