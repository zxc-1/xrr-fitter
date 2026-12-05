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
