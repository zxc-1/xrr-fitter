from __future__ import annotations

import pytest
from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QCheckBox, QDialog, QLabel, QMessageBox, QPlainTextEdit, QPushButton, QTableWidget
from tests.gui.fit_feedback_cases import manual_case
from tests.gui.test_fit_progress import _FakeJob, _panel, _project
from tests.gui.test_fit_terminal_feedback import _publish, _running
from tests.integration.test_joint_fit_workflow import _automatic_joint_project
from tests.unit.services.test_history_storage import history_record

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.fitting.panel import FitPanel
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.services.recipe_execution import PendingFit


@pytest.fixture
def library(tmp_path, monkeypatch):
    directory = tmp_path / "history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(directory))
    return HistoryStore.from_environment()


def _controls(panel):
    read = panel.findChild(QCheckBox, "fitHistoryRead")
    write = panel.findChild(QCheckBox, "fitHistoryWrite")
    manage = panel.findChild(QPushButton, "manageFitHistoryButton")
    assert None not in (read, write, manage)
    return read, write, manage


@pytest.mark.parametrize("automatic", [False, True])
@pytest.mark.parametrize("read,write", [(False, False), (False, True), (True, False)])
def test_project_flags_are_frozen_at_worker_start_only(qtbot, tmp_path, monkeypatch, library, automatic, read, write):
    project = _automatic_joint_project(tmp_path) if automatic else _project(tmp_path)
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    lookup, archive, manage = _controls(panel)
    lookup.setChecked(read)
    archive.setChecked(write)
    calls = []
    name = "start_automatic_fit_job" if automatic else "start_fit_job"
    monkeypatch.setattr(api, name, lambda *_args, **kwargs: calls.append(kwargs) or _FakeJob())
    start = panel.start_automatic_fit if automatic else panel.start_fit
    try:
        assert start()
        assert calls == [{"history_read": read, "history_write": write}]
        assert not any(widget.isEnabled() for widget in (lookup, archive, manage))
    finally:
        panel.controller._finish()
    assert (lookup.isEnabled(), archive.isEnabled(), manage.isEnabled()) == (True, True, read or write)
    assert (panel.document.is_dirty, panel.document.can_undo, library.root.exists()) == (False, False, False)


def test_history_choices_survive_edits_and_save_but_not_a_different_project(qtbot, tmp_path, library):
    panel = _panel(qtbot, tmp_path)
    lookup, archive, manage = _controls(panel)
    assert (lookup.isChecked(), archive.isChecked(), manage.isEnabled()) == (True, True, True)
    lookup.click()
    archive.click()
    panel.document.replace_project(api.set_expert_mode(panel.document.project, True))
    panel.document.save(tmp_path / "project.xrrproj.json")
    assert (lookup.isChecked(), archive.isChecked(), manage.isEnabled()) == (False, False, False)
    panel.document.new()
    assert (lookup.isChecked(), archive.isChecked(), manage.isEnabled()) == (True, True, True)
    assert not library.root.exists()


def test_unconfigured_controls_never_claim_history_is_active(qtbot, tmp_path, monkeypatch):
    monkeypatch.delenv("XRR_HISTORY_DIR", raising=False)
    lookup, archive, manage = _controls(_panel(qtbot, tmp_path))
    assert not any(widget.isEnabled() for widget in (lookup, archive, manage))
    assert (lookup.isChecked(), archive.isChecked()) == (False, False)
    assert "XRR_HISTORY_DIR" in manage.toolTip()


def test_late_configuration_does_not_enable_disabled_project_switches(qtbot, tmp_path, monkeypatch):
    monkeypatch.delenv("XRR_HISTORY_DIR", raising=False)
    panel = _panel(qtbot, tmp_path)
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "new"))
    calls = []
    monkeypatch.setattr(api, "start_fit_job", lambda *_args, **kwargs: calls.append(kwargs) or _FakeJob())
    try:
        assert panel.start_fit()
        assert calls == [{"history_read": False, "history_write": False}]
    finally:
        panel.controller._finish()


def _open(panel):
    _controls(panel)[2].click()
    dialog = panel.findChild(QDialog, "fitHistoryDialog")
    assert dialog is not None and dialog.isVisible()
    return dialog


def test_history_dialog_inspects_and_excludes_the_complete_joint_record(qtbot, tmp_path, library):
    record = history_record("joint-run", members=("anon-a", "anon-b"))
    library.publish(record)
    panel = _panel(qtbot, tmp_path)
    dialog = _open(panel)
    text = dialog.findChild(QPlainTextEdit, "historyMatchEvidence").toPlainText()
    assert all(part in text for part in ("film", "anon-a", "anon-b", "0.42", "mo.thickness", "robust_log"))
    button = dialog.findChild(QPushButton, "excludeFitHistoryButton")
    button.click()
    assert not button.isEnabled()
    assert library.read()[0].excluded
    assert not panel.document.is_dirty


def test_history_delete_defaults_to_cancel_and_names_scope(qtbot, tmp_path, library, monkeypatch):
    library.publish(history_record("first"))
    library.publish(history_record("second", members=("alpha", "beta")))
    dialog = _open(_panel(qtbot, tmp_path))
    table = dialog.findChild(QTableWidget, "fitHistoryTable")
    table.selectRow(1)
    button = dialog.findChild(QPushButton, "deleteFitHistoryButton")
    prompts = []
    answers = iter((QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes))

    def confirm(_parent, _title, text, _buttons, default):
        prompts.append((text, default))
        return next(answers)

    monkeypatch.setattr(QMessageBox, "question", confirm)
    button.click()
    assert (len(library.read()), table.rowCount()) == (2, 2)
    text, default = prompts[0]
    assert default == QMessageBox.StandardButton.No
    assert all(word in text for word in ("second", "联合", "2", "本机"))
    button.click()
    assert (library.read(), table.rowCount()) == ((history_record("first"),), 1)


def test_management_reports_broken_records_without_changing_project(qtbot, tmp_path, library):
    (library.root / "records").mkdir(parents=True)
    (library.root / "records" / "invalid.json").write_text("{", encoding="utf-8")
    panel = _panel(qtbot, tmp_path)
    dialog = _open(panel)
    evidence = dialog.findChild(QPlainTextEdit, "historyMatchEvidence")
    assert "历史读取失败" in evidence.toPlainText()
    assert not dialog.findChild(QPushButton, "deleteFitHistoryButton").isEnabled()
    assert not panel.document.is_dirty


@pytest.mark.parametrize("width", [260, 322])
def test_history_row_does_not_collapse_the_fit_summary_in_a_narrow_panel(qtbot, tmp_path, library, width):
    panel = _panel(qtbot, tmp_path)
    panel.resize(width, 600)
    panel.show()
    summary = panel.intent_controls.intent_label
    assert summary.width() >= summary.sizeHint().width()
    for widget in _controls(panel):
        corner = widget.mapTo(panel, QPoint(0, 0))
        assert widget.width() >= widget.minimumSizeHint().width()
        assert corner.x() + widget.width() <= width
        assert corner.y() > summary.geometry().bottom()


def test_rebuild_restores_index_and_reports_failure_without_discarding_selection(qtbot, tmp_path, library, monkeypatch):
    library.publish(history_record())
    (ref,) = library.root.glob("index/*/*.ref")
    ref.unlink()
    dialog = _open(_panel(qtbot, tmp_path))
    rebuild = dialog.findChild(QPushButton, "rebuildFitHistoryButton")
    table = dialog.findChild(QTableWidget, "fitHistoryTable")
    assert not ref.exists()
    rebuild.click()
    assert ref.exists() and table.currentRow() == 0
    assert any("已重建索引" in label.text() for label in dialog.findChildren(QLabel))

    def denied():
        raise PermissionError("read-only")

    monkeypatch.setattr(api, "rebuild_fit_history_index", denied)
    rebuild.click()
    assert table.currentRow() == 0 and table.rowCount() == 1
    assert any("重建索引失败：read-only" in label.text() for label in dialog.findChildren(QLabel))


def test_archive_error_after_job_acceptance_keeps_the_fit_and_explains_why(qtbot, tmp_path, library, monkeypatch):
    initial, result = manual_case(tmp_path, api.ConfidenceClass.TRUSTED)
    pending = PendingFit(result, ((initial.datasets[0].dataset_id, history_record()),))
    library.root.write_text("not a directory", encoding="utf-8")
    with _running(qtbot, monkeypatch, initial, automatic=False) as (panel, job):
        job.accept_fit_result = lambda _result: pending.publish(library)
        _publish(panel, job, result)
        assert panel.status_label.property("statusKind") == "warn"
        assert "拟合完成，历史保存失败" in panel.status_text()
        assert str(library.root) not in panel.status_text()
        assert panel.document.project.datasets[0].last_valid_result is result.datasets[0].fit_result
