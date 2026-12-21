"""Read-only preview for the fit route currently selected in the panel."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox, QPlainTextEdit, QPushButton, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui import messages
from xrr_fitter.gui.dialog_template import StyledDialog, widget_available_geometry
from xrr_fitter.gui.studio_icons import studio_icon


def _current_readiness(panel) -> api.FitReadiness:
    automatic = panel._route == "automatic"
    readiness = panel._automatic_readiness if automatic else panel._readiness
    if not readiness.ready or readiness.message != "ready":
        return readiness

    # An old project has no explicit intent. Request its effective strategy only
    # for this preview; changing batch mode would change the grouping rules.
    project = panel.document.project
    if any(dataset.checkpoint is not None for dataset in project.datasets):
        return api.FitReadiness(True, "继续原检查点，沿用保存的搜索配置和分组。")
    preflight = api.preflight_automatic_fit if automatic else api.preflight_fit
    return preflight(project, strategy=project.fit_config.effective_strategy(automatic))


def _summary_text(readiness: api.FitReadiness) -> str:
    if readiness.ready:
        return readiness.message
    detail = messages.readiness_text(readiness.message)
    if detail == messages.UNKNOWN_READINESS_TEXT:
        detail += "\n" + readiness.message
    return "未就绪：" + detail


def _show_preflight_summary(panel, parent: QWidget) -> None:
    dialog = StyledDialog(
        "拟合预检",
        parent=parent,
        buttons=QDialogButtonBox.StandardButton.Close,
        flat_body=True,
    )
    dialog.setObjectName("fitPreflightSummaryDialog")
    body = QPlainTextEdit(dialog)
    body.setObjectName("fitPreflightSummaryBody")
    body.setAccessibleName("本次拟合范围、分组与求值预算")
    body.setReadOnly(True)
    body.setPlainText(_summary_text(_current_readiness(panel)))
    dialog.body_layout.addWidget(body)
    available = widget_available_geometry(dialog)
    dialog.resize(min(800, int(available.width() * 0.9)), min(620, int(available.height() * 0.9)))
    dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    dialog.open()


def install_preflight_summary(panel, parent: QWidget) -> QPushButton:
    """Return a button for the caller's layout without running preflight on install."""
    button = QPushButton(studio_icon("info"), "预检", parent)
    button.setObjectName("fitPreflightSummaryButton")
    button.setAutoDefault(False)
    button.setAccessibleName("查看拟合预检")
    button.setToolTip("查看本次拟合范围、分组、起点与求值预算")
    button.clicked.connect(lambda: _show_preflight_summary(panel, parent))
    return button
