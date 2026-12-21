"""Explicit choices before replacing a checkpoint or a temporary search window."""

from dataclasses import replace

import pytest
from PySide6.QtWidgets import QDialog, QPlainTextEdit, QPushButton
from tests.gui.fit_feedback_cases import with_checkpoint
from tests.gui.test_fit_progress import _project

from xrr_fitter import api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.fitting.panel import FitPanel
from xrr_fitter.model.fit_intent import FitExecution


def _panel(qtbot, project):
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    return panel


def test_panel_preflight_shows_budget_without_opening_history(qtbot, tmp_path, monkeypatch):
    monkeypatch.setattr(api, "list_fit_history", lambda **_kw: pytest.fail("history read during preview"))
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "unused"))
    project = _project(tmp_path)
    panel = _panel(qtbot, project)
    button = panel.findChild(QPushButton, "fitPreflightSummaryButton")
    assert button is not None
    button.click()
    dialog = panel.findChild(QDialog, "fitPreflightSummaryDialog")
    text = dialog.findChild(QPlainTextEdit, "fitPreflightSummaryBody").toPlainText()
    dialog.close()
    assert "求值预算" in text and "curve-0" in text
    assert panel.document.project is project
    assert not (tmp_path / "unused").exists()


@pytest.mark.parametrize("choice", ["resume", "rerun", "cancel"])
def test_checkpoint_requires_an_explicit_transition(qtbot, tmp_path, monkeypatch, choice):
    project = with_checkpoint(_project(tmp_path))
    panel = _panel(qtbot, project)
    calls = []
    monkeypatch.setattr(panel.intent_controls, "ask_checkpoint", lambda details: choice)
    monkeypatch.setattr(panel, "start_fit", lambda: calls.append(panel.document.project) or True)
    assert panel.set_fit_intent(strategy="local") == (choice == "rerun")
    if choice == "rerun":
        assert panel.document.project.fit_config.manual_strategy == "local"
        assert panel.document.project.datasets[0].checkpoint is None
        assert calls == [panel.document.project]
    else:
        assert panel.document.project is project
        assert calls == ([project] if choice == "resume" else [])


@pytest.mark.parametrize("automatic", [True, False])
def test_resume_uses_frozen_entry_after_switching_the_visible_route(qtbot, tmp_path, monkeypatch, automatic):
    project = with_checkpoint(_project(tmp_path))
    row = project.datasets[0]
    execution = FitExecution("global", "independent", automatic, ("A", "B"), ())
    row = replace(row, checkpoint=replace(row.checkpoint, execution=execution))
    panel = _panel(qtbot, replace(project, datasets=(row,)))
    calls = []
    panel._route = "manual" if automatic else "automatic"
    monkeypatch.setattr(panel.intent_controls, "ask_checkpoint", lambda details: "resume")
    monkeypatch.setattr(panel, "start_fit", lambda: calls.append(False))
    monkeypatch.setattr(panel, "start_automatic_fit", lambda: calls.append(True))
    panel.set_fit_intent(strategy="local")
    assert calls == [automatic]


@pytest.mark.parametrize("choice", ["restore", "keep", "cancel"])
def test_global_review_preserves_or_removes_only_explicit_windows(qtbot, tmp_path, monkeypatch, choice):
    project = _project(tmp_path)
    project = replace(project, fit_config=replace(project.fit_config, manual_strategy="local"))
    panel = _panel(qtbot, project)
    calls = []
    controls = panel.intent_controls
    monkeypatch.setattr(controls, "ask_bounds", lambda: choice)
    monkeypatch.setattr(controls, "has_bounds", lambda: True)
    monkeypatch.setattr(controls, "restore_bounds", lambda: calls.append("restore") or True)
    controls.choose_review_strategy("global")
    assert calls == (["restore"] if choice == "restore" else [])
    assert panel.document.project.fit_config.manual_strategy == ("local" if choice == "cancel" else "global")
