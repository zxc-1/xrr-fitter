"""Default-import acceptance must expose failed checks and save resumable work."""

import json
from types import SimpleNamespace

import pytest


def test_default_matrix_returns_failure_when_an_acceptance_row_fails(tmp_path, monkeypatch, load_tool_module):
    module = load_tool_module("default_import_corpus")
    monkeypatch.setattr(module, "source_identity", lambda: {"commit": "a" * 40})
    monkeypatch.setattr(module, "_groups", lambda selected: (("sample", ()),))
    monkeypatch.setattr(module, "write_table", lambda output: None)
    monkeypatch.setattr(
        module,
        "run_group",
        lambda *args: {
            "rows": [{"case": "sample", "status": "review", "acceptance_passed": False}],
            "elapsed_s": 0.1,
            "load_after": [1, 1, 1],
        },
    )
    assert module.run_matrix(tmp_path, None, False) == 1


def test_default_cli_propagates_matrix_exit_status(tmp_path, monkeypatch, load_tool_module):
    module = load_tool_module("default_import_corpus")
    monkeypatch.setattr(module, "run_matrix", lambda *args: 1)
    assert module.main(["--output", str(tmp_path)]) == 1


@pytest.mark.parametrize(
    ("row_changes", "uniformity_counts", "member_count", "expected_status"),
    (
        ({}, (4,), 4, 0),
        ({"role": "independent"}, (4,), 4, 1),
        ({"statistics_member": False}, (4,), 4, 1),
        ({}, (), 4, 1),
        ({}, (3,), 4, 1),
        ({"parameters": {"component.0.thickness_a": 170.0}}, (4,), 4, 1),
        ({}, (4,), 3, 1),
    ),
    ids=("complete", "not-joint", "excluded-member", "no-uniformity", "wrong-count", "wrong-trend", "missing-row"),
)
def test_batch_matrix_requires_joint_statistics_and_ordered_thickness(
    tmp_path, monkeypatch, load_tool_module, row_changes, uniformity_counts, member_count, expected_status
):
    module = load_tool_module("default_import_corpus")
    rows = [
        {
            "case": case.identifier,
            "status": "passed",
            "acceptance_passed": True,
            "role": "joint",
            "statistics_member": True,
            "parameters": {"component.0.thickness_a": case.films[0][1]},
        }
        for case in module.BATCH_CASES[:member_count]
    ]
    rows[0].update(row_changes)
    uniformity = [{"count": count} for count in uniformity_counts]
    payload = {"rows": rows, "uniformity": uniformity, "elapsed_s": 0.1, "load_after": [1, 1, 1]}
    monkeypatch.setattr(module, "source_identity", lambda: {"commit": "a" * 40})
    monkeypatch.setattr(module, "_groups", lambda selected: (("batch", module.BATCH_CASES),))
    monkeypatch.setattr(module, "run_group", lambda *args: payload)
    monkeypatch.setattr(module, "write_table", lambda output: None)

    assert module.run_matrix(tmp_path, None, False) == expected_status
    record = json.loads((tmp_path / "results.jsonl").read_text())
    assert record["acceptance_passed"] is (expected_status == 0)
    assert bool(record["acceptance_errors"]) is (expected_status != 0)


def test_default_table_reports_batch_acceptance_failure(tmp_path, load_tool_module):
    module = load_tool_module("default_import_corpus")
    record = {
        "group": "batch",
        "acquisition": {"name": "development"},
        "rows": [],
        "acceptance_errors": ["batch uniformity count incomplete"],
    }
    (tmp_path / "results.jsonl").write_text(json.dumps(record) + "\n")

    module.write_table(tmp_path)

    summary = (tmp_path / "results.md").read_text()
    assert "ACCEPTANCE FAILED" in summary
    assert "batch uniformity count incomplete" in summary


def test_default_group_saves_checkpoints_before_analysis_returns(tmp_path, monkeypatch, load_tool_module):
    module = load_tool_module("default_import_corpus")
    project = SimpleNamespace(fit_config=SimpleNamespace(local_workers=4))
    saves = []
    monkeypatch.setattr(module, "default_count_project", lambda *args: project)
    monkeypatch.setattr(module.api, "save_project", lambda value, path: saves.append(path.name))
    monkeypatch.setattr(module.api, "summarize_automatic_results", lambda value: SimpleNamespace(uniformity=()))
    event = SimpleNamespace(
        dataset_id="sample",
        stage="E",
        message="local",
        completed=1,
        total=2,
        nfev=8,
        best_objective=1.0,
        iteration=1,
        step_size=0.1,
    )

    def fit(value, **kwargs):
        assert "checkpoint_callback" in kwargs
        kwargs["checkpoint_callback"](project)
        kwargs["progress_callback"](event)
        kwargs["progress_callback"](event)
        return SimpleNamespace(updated_project=project)

    monkeypatch.setattr(module.api, "fit_automatically", fit)
    module.run_group(tmp_path, (), module.Acquisition())
    assert saves == ["input.xrrproj.json", "checkpoint.xrrproj.json", "output.xrrproj.json"]
    events = [json.loads(line) for line in (tmp_path / "progress.jsonl").read_text().splitlines()]
    assert len(events) == 2
    assert all(row["nfev"] == 8 and row["best_objective"] == 1.0 for row in events)


def test_default_group_refuses_to_overwrite_existing_evidence(tmp_path, load_tool_module):
    module = load_tool_module("default_import_corpus")
    original = tmp_path / "input.xrrproj.json"
    original.write_text("original evidence")
    with pytest.raises(FileExistsError, match="existing"):
        module.run_group(tmp_path, (), module.Acquisition())
    assert original.read_text() == "original evidence"
