"""XRR Studio top command-bar controls, save badge, and compact responsive helpers."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QHBoxLayout, QLabel, QToolBar, QToolButton, QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap


def _lookup_action(window: QWidget, object_name: str) -> QAction:
    for action in window.actions():
        if action.objectName() == object_name:
            return action
    raise KeyError(f"missing window action: {object_name}")


def build_project_selector(window: QWidget, toolbar: QToolBar) -> QToolButton:
    """Build the project switcher dropdown hosting New / Open / Save / Save As."""
    button = QToolButton(toolbar)
    button.setObjectName("studioProjectButton")
    button.setAccessibleName("项目菜单")
    button.setToolTip("新建、打开或保存项目")
    button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    button.setIcon(studio_icon("folder", role="icongray", size=19))
    button.setIconSize(QSize(19, 19))
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    menu = window.project_actions.project_menu
    menu.clear()
    menu.addAction(_lookup_action(window, "newProjectAction"))
    menu.addAction(_lookup_action(window, "openProjectAction"))
    menu.addSeparator()
    menu.addAction(_lookup_action(window, "saveProjectAction"))
    menu.addAction(_lookup_action(window, "saveAsProjectAction"))
    button.setMenu(menu)
    window.project_selector_button = button
    return button


def build_save_badge(window: QWidget, toolbar: QToolBar) -> QWidget:
    """Build the compact icon + text save status readout beside the project selector."""
    badge = QWidget(toolbar)
    badge.setObjectName("studioSaveBadge")
    row = QHBoxLayout(badge)
    row.setContentsMargins(6, 0, 6, 0)
    row.setSpacing(5)
    icon_label = QLabel(badge)
    icon_label.setObjectName("studioSaveIcon")
    icon_label.setFixedSize(16, 16)
    caption = QLabel(badge)
    caption.setObjectName("studioProjectCaption")
    row.addWidget(icon_label)
    row.addWidget(caption)
    window.save_status_icon = icon_label
    window.project_caption = caption
    return badge


def build_undo_button(window: QWidget, toolbar: QToolBar) -> QToolButton:
    """Build the quick icon-only Undo button synced to the document undo stack."""
    button = QToolButton(toolbar)
    button.setObjectName("toolbarUndoButton")
    button.setAccessibleName("撤销")
    button.setToolTip("撤销上一步更改 (Ctrl+Z)")
    button.setIcon(studio_icon("back", role="icongray", size=18))
    button.setIconSize(QSize(18, 18))
    button.setFixedSize(32, 32)
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setProperty("studioIconButton", True)
    button.setEnabled(window.document.can_undo)
    button.clicked.connect(window.document.undo)
    window.document.undo_state_changed.connect(lambda can_undo, _redo: button.setEnabled(can_undo))
    window.toolbar_undo_button = button
    return button


def build_help_icon_button(window: QWidget, toolbar: QToolBar) -> QToolButton:
    """Build the workspace help icon toggling guided onboarding."""
    button = QToolButton(toolbar)
    button.setObjectName("toolbarHelpButton")
    button.setAccessibleName("操作引导")
    button.setToolTip("切换操作引导")
    button.setIcon(studio_icon("help", role="icongray", size=20))
    button.setIconSize(QSize(20, 20))
    button.setFixedSize(32, 32)
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setProperty("studioIconButton", True)
    button.clicked.connect(window.open_onboarding_dialog)
    window.toolbar_help_button = button
    return button


def build_welcome_guide_button(window: QWidget) -> QToolButton:
    """Build the StartPage top-right '操作引导' pill button."""
    button = QToolButton()
    button.setText("操作引导")
    button.setIcon(studio_icon("help", role="icongray", size=19))
    button.setIconSize(QSize(19, 19))
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setObjectName("studioGuideButton")
    button.clicked.connect(window.open_onboarding_dialog)
    return button


def _save_state_label(doc) -> tuple[str, str, str]:
    if doc.is_dirty:
        return "已修改", "warn", "info"
    if doc.path:
        return "已保存", "green", "ok"
    return "未保存", "subtle", "ok"


def update_project_caption(window: QWidget) -> None:
    """Update project switcher label and save-state badge text/icon."""
    doc = window.document
    name = doc.path.name.removesuffix(".xrrproj.json") if doc.path else "未命名项目"
    state, role, icon_name = _save_state_label(doc)
    tooltip = f"{name} · {state}"
    selector = getattr(window, "project_selector_button", None)
    if selector is not None:
        compact = theme.is_compact_shell(window)
        elided = selector.fontMetrics().elidedText(name, Qt.TextElideMode.ElideMiddle, 140)
        style = Qt.ToolButtonStyle.ToolButtonTextOnly if compact else Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        selector.setToolButtonStyle(style)
        selector.setText(elided if compact else f"{elided}  ▾")
        selector.setToolTip(tooltip)
    caption = window.project_caption
    caption.setTextFormat(Qt.TextFormat.PlainText)
    caption.setToolTip(tooltip)
    caption.setText(state)
    icon_label = getattr(window, "save_status_icon", None)
    if icon_label is not None:
        icon_label.setPixmap(studio_pixmap(icon_name, role=role, size=15, scale=2.0, palette=icon_label.palette()))


def sync_primary_fit_label(window: QWidget) -> None:
    """Show '开始拟合' before a fit exists and '重新拟合' once the active dataset has a result."""
    action = _lookup_action(window, "startFitAction")
    dataset_id = window.document.active_dataset_id
    dataset = next((item for item in window.document.project.datasets if item.dataset_id == dataset_id), None)
    has_result = dataset is not None and dataset.last_valid_result is not None
    action.setIconText("重新拟合" if has_result else "开始拟合")


def _sync_toolbar_property(window: QWidget, *, compact: bool) -> None:
    toolbar = window.findChild(QToolBar, "mainToolbar")
    if toolbar is not None and bool(toolbar.property("compactBar")) != compact:
        toolbar.setProperty("compactBar", compact)
        theme.repolish(toolbar)
    batch_seg = getattr(window, "batch_mode_segment", None)
    if batch_seg is not None:
        batch_seg.setFixedSize(212 if compact else 230, 32)


def sync_compact_toolbar(window: QWidget, *, compact: bool, welcome: bool, guided: bool) -> None:
    """Collapse secondary toolbar icons and badges when entering 1272×693 compact mode."""
    _sync_toolbar_property(window, compact=compact)
    keep = {1, len(window.studio_tools) - 1} if compact else set(range(len(window.studio_tools)))
    for idx, action in enumerate(window.studio_tools):
        action.setVisible(not welcome and idx in keep)
    window.workspace_help_action.setVisible(not welcome and not compact)
    appearance_action = getattr(window, "appearance_action", None)
    if appearance_action is not None:
        appearance_action.setVisible(not compact)
    window.workspace_right_sep.setVisible(not welcome and not guided and not compact)
    update_project_caption(window)
