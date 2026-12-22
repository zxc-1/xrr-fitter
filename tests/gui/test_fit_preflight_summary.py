"""The panel owns route selection; the button reads it at click time."""

from types import SimpleNamespace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QPlainTextEdit, QPushButton, QWidget
from tests.gui.test_fit_progress import _project

import xrr_fitter.api as api


def _install(qtbot, project):
    from xrr_fitter.gui.fitting.preflight_summary import install_preflight_summary

    panel = SimpleNamespace(
        _route="manual",
        _readiness=api.preflight_fit(project),
        _automatic_readiness=api.preflight_automatic_fit(project),
        document=SimpleNamespace(project=project),
    )
    parent = QWidget()
    qtbot.addWidget(parent)
    button = install_preflight_summary(panel, parent)
    assert isinstance(button, QPushButton) and button.objectName() == "fitPreflightSummaryButton"
    parent.show()
    return panel, parent, button


def _read_dialog(qtbot, parent, button):
    qtbot.mouseClick(button, Qt.MouseButton.LeftButton)
    dialog = parent.findChild(QDialog, "fitPreflightSummaryDialog")
    assert dialog is not None and dialog.isVisible()
    body = dialog.findChild(QPlainTextEdit, "fitPreflightSummaryBody")
    assert body.isReadOnly() and body.isVisible()
    text = body.toPlainText()
    dialog.close()
    qtbot.waitUntil(lambda: parent.findChild(QDialog, "fitPreflightSummaryDialog") is None)
    return text


def test_button_displays_existing_route_summary_without_replacing_batch_scope(qtbot, tmp_path, monkeypatch):
    panel, parent, button = _install(qtbot, _project(tmp_path))
    panel._route = "automatic"
    text = "本次范围：本批 <one>\n可运行（1）：<curve>\n预计分组：1 组"
    panel._automatic_readiness = api.FitReadiness(True, text)
    monkeypatch.setattr(api, "preflight_automatic_fit", lambda *_a, **_kw: pytest.fail("lost batch scope"))
    assert text in _read_dialog(qtbot, parent, button)

    panel._route = "joint"
    panel._readiness = api.FitReadiness(False, "sharing member dataset is missing: outside")
    blocked = _read_dialog(qtbot, parent, button)
    assert "outside" in blocked and "未就绪" in blocked and "<curve>" not in blocked


def test_legacy_ready_opens_detailed_preview_without_persisting_intent(qtbot, tmp_path):
    project = _project(tmp_path)
    panel, parent, button = _install(qtbot, project)
    assert panel._readiness == api.FitReadiness(True, "ready")

    text = _read_dialog(qtbot, parent, button)

    for label in ("本次范围", "curve-0", "排除", "预计分组", "共享参数", "独立参数", "起点", "深度全局", "求值预算"):
        assert label in text
    assert panel.document.project is project and project.fit_config.manual_strategy is None
    assert panel._readiness == api.FitReadiness(True, "ready")


def test_blocked_route_explains_why_no_fit_is_planned(qtbot):
    _panel, parent, button = _install(qtbot, api.new_project())
    text = _read_dialog(qtbot, parent, button)
    assert "未就绪" in text and "项目中还没有数据集" in text
