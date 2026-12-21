"""Explicit choices before replacing a checkpoint or a temporary search window."""

from dataclasses import replace

import pytest
from tests.gui.fit_feedback_cases import with_checkpoint
from tests.gui.test_fit_progress import _project

from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.fitting.panel import FitPanel


def _panel(qtbot, project):
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    return panel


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
