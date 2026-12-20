import json
from dataclasses import replace

import numpy as np
import pytest
from tests.integration.test_automatic_publication_roundtrip import SINGLE_THICKNESS, _synthetic_project

import xrr_fitter.api as api
from xrr_fitter.evaluation import values_by_name
from xrr_fitter.fit import direct_refinement
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.io.xy import xy_bytes
from xrr_fitter.services.fit_execution import ExecutionLog


def test_stage_evidence_only_records_observed_work_with_member_ownership(tmp_path):
    capture = ExecutionLog(_project(tmp_path / "routing"), False, None)
    capture(api.FitProgress("left", "B", 0, 0, 0.0, "skipped"))
    capture(api.FitProgress(None, "C", 1, 1, 0.0, "unknown"))
    capture(api.FitProgress(None, "D", 1, 1, 0.0, "joint", dataset_objectives=(("left", 0.0), ("right", 0.0))))
    assert {name: list(stages) for name, stages in capture.stages.items()} == {"left": ["D"], "right": ["D"]}


def _project(root, *, source="default", shift=False):
    root.mkdir()
    value = _synthetic_project(root, False)
    (dataset,) = value.datasets
    settings = tuple(
        replace(s, initial_source=source) if s.name == SINGLE_THICKNESS else s for s in dataset.parameter_settings
    )
    if shift:
        # Different measurement identity with a known nearby optimum.
        path = root / "P1 Mo.xy"
        angles, intensity = np.loadtxt(path, unpack=True)
        intensity[-1] *= 1.001
        path.write_bytes(xy_bytes(angles, intensity))
        dataset = replace(dataset, source_sha256=api.import_data(path, dataset.beam).source_sha256)
    return replace(value, datasets=(replace(dataset, parameter_settings=settings),))


@pytest.fixture
def history(tmp_path, monkeypatch):
    directory = tmp_path / "history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(directory))
    return directory


def _starts(monkeypatch):
    starts = []
    original = direct_refinement.solve_local

    def solve(problem, start, **kwargs):
        starts.append(values_by_name(problem, start)[SINGLE_THICKNESS])
        return original(problem, start, **kwargs)

    monkeypatch.setattr(direct_refinement, "solve_local", solve)
    return starts


@pytest.mark.parametrize("automatic", [False, True])
def test_new_measurement_uses_qualified_start_without_rewriting_declarations(tmp_path, history, monkeypatch, automatic):
    first = _project(tmp_path / "first")
    outcome = api.fit_project(first, strategy="smart", history_read=False)
    assert outcome.datasets[0].fit_result.confidence is api.ConfidenceClass.TRUSTED
    (record,) = HistoryStore(history).read()
    assert "P1 Mo" not in json.dumps(record.to_dict())
    new = _project(tmp_path / "next", shift=True)
    starts = _starts(monkeypatch)
    fit = api.fit_automatically if automatic else api.fit_project
    applied = fit(new, strategy="local", history_write=False)
    assert starts == [pytest.approx(record.parameters[SINGLE_THICKNESS])]
    assert applied.updated_project.datasets[0].parameter_settings == new.datasets[0].parameter_settings
    assert any(record.record_id in warning for warning in applied.warnings)
    _assert_frozen_start(applied, tmp_path, record, automatic)
    starts.clear()
    fit(new, strategy="local", history_read=False, history_write=False)
    fit(first, strategy="local", history_write=False)
    fit(_project(tmp_path / "manual", shift=True, source="user"), strategy="local", history_write=False)
    assert starts == pytest.approx([70.0, 70.0, 70.0])


def _assert_frozen_start(applied, tmp_path, record, automatic):
    path = tmp_path / "fitted.xrrproj.json"
    api.save_project(applied.updated_project, path)
    result = api.load_project(path).datasets[0].last_valid_result
    frozen = result.execution
    assert frozen.automatic is automatic
    assert frozen.history_id == record.record_id
    assert dict(frozen.history_initials) == {SINGLE_THICKNESS: record.parameters[SINGLE_THICKNESS]}
    assert frozen.executed_stages == ("local",)


def test_preview_and_disabled_history_leave_no_files(tmp_path, history):
    project = _project(tmp_path / "first")
    api.fit_project(project, strategy="smart", history_read=False, history_write=False)
    api.fit_project(project, strategy="local")
    preview = replace(project, fit_config=replace(project.fit_config, skip_profiles=True))
    api.fit_project(preview, strategy="smart")
    assert not history.exists()


def test_history_read_and_write_failures_do_not_discard_fit(tmp_path, history):
    project = _project(tmp_path / "first")
    (history / "records").mkdir(parents=True)
    (history / "records" / "invalid.json").write_text("{", encoding="utf-8")
    failed = api.fit_project(project, strategy="local")
    assert failed.datasets[0].fit_result.best_candidate is not None
    assert any("历史读取失败" in message for message in failed.warnings)
    assert all(str(history) not in message for message in failed.warnings)
    assert not any(
        "历史" in message for message in api.fit_project(project, strategy="global", history_write=False).warnings
    )


def test_failed_write_has_a_visible_warning_and_keeps_result(tmp_path, history, monkeypatch):
    project = _project(tmp_path / "first")

    def unavailable(*args):
        raise OSError("disk full")

    monkeypatch.setattr(HistoryStore, "publish", unavailable)
    result = api.fit_project(project, strategy="smart")
    assert result.datasets[0].fit_result.best_candidate is not None
    assert any("历史保存失败" in message and "disk full" in message for message in result.warnings)


def test_history_flags_require_booleans(tmp_path, history):
    with pytest.raises(TypeError, match="history_read"):
        api.fit_project(_project(tmp_path / "first"), history_read="yes")
