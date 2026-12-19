"""XRR Studio single-row pipeline navigation step widgets with vector icons and active bar."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QEvent, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QKeyEvent, QMouseEvent, QPainter
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui import theme
from xrr_fitter.gui.sizing import ElidingLabel
from xrr_fitter.gui.studio_icons import studio_pixmap

STEP_TITLE_FONT_PX = 15
STEP_DESC_FONT_PX = 12
MARKER_CELL_PX = 22
RAIL_W = 2
RAIL_MIN_H = 10
STEP_PAD_V_PX = 6
CAPTION_LINE_SAMPLE = "—字"

STEP_ICONS = {
    "数据": "database",
    "结构": "stack",
    "参数": "setting",
    "拟合": "activity",
    "结果": "chart",
    "不确定度": "bell",
    "导出": "bell",
}

STEP_DISPLAY_NAMES = {
    "数据": "测量数据",
    "结构": "样品结构",
    "参数": "参数与约束",
    "拟合": "拟合进度",
    "结果": "拟合结果",
    "不确定度": "不确定度",
    "导出": "不确定度",
}


class StepRow(QWidget):
    """One XRR Studio pipeline navigation row with painted active pill, accent bar, and vector icons."""

    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._reachable = False
        self._pressed = False
        self._hovered = False
        self._state = "pending"
        self._compact = False
        self._icon_name = "database"
        self._icon_label: QLabel | None = None
        self._trail_label: QLabel | None = None
        self._title_label: QLabel | None = None
        self.setFixedHeight(44)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

    def set_compact_mode(self, compact: bool) -> None:
        """Adjust step row height, font size, and trailing badge for 200px compact rails."""
        if compact == self._compact:
            return
        self._compact = compact
        self.setFixedHeight(42 if compact else 44)
        if self._trail_label is not None:
            self._trail_label.setVisible(not compact)
        self.apply_visual_state(self._state)

    def bind_visuals(self, icon_name: str, icon_label: QLabel, title_label: QLabel, trail_label: QLabel) -> None:
        self._icon_name = icon_name
        self._icon_label = icon_label
        self._title_label = title_label
        self._trail_label = trail_label
        self.apply_visual_state(self._state)

    def apply_visual_state(self, state: str) -> None:
        """Update row state ('current', 'done', 'pending') and re-tint its vector icons."""
        self._state = state
        self.setProperty("studioStep", state)
        weight = QFont.Weight.DemiBold if state == "current" else QFont.Weight.Medium
        if self._title_label is not None:
            target_px = 14 if self._compact else STEP_TITLE_FONT_PX
            font = self._title_label.font()
            if font.pixelSize() != target_px or font.weight() != weight:
                font.setPixelSize(target_px)
                font.setWeight(weight)
                self._title_label.setFont(font)
        self._refresh_icons()
        self.update()

    def _refresh_icons(self) -> None:
        pal = self.palette()
        if self._state == "current":
            icon_role, trail = "accent", ("right", "accent", 16)
        elif self._state == "done":
            icon_role, trail = "body", ("check", "accent", 15)
        else:
            icon_role, trail = "subtle", None
        if self._icon_label is not None:
            icon_px = 18 if self._compact else 20
            self._icon_label.setPixmap(
                studio_pixmap(self._icon_name, role=icon_role, size=icon_px, scale=2.0, palette=pal)
            )
        if self._trail_label is not None:
            self._trail_label.setVisible(not self._compact)
            if trail is None or self._compact:
                self._trail_label.clear()
            else:
                t_name, t_role, t_size = trail
                self._trail_label.setPixmap(studio_pixmap(t_name, role=t_role, size=t_size, scale=2.0, palette=pal))

    def set_reachable(self, reachable: bool) -> None:
        if reachable == self._reachable:
            return
        self._reachable = reachable
        self.setCursor(Qt.CursorShape.PointingHandCursor if reachable else Qt.CursorShape.ArrowCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus if reachable else Qt.FocusPolicy.NoFocus)

    def enterEvent(self, event) -> None:  # noqa: N802 - Qt override
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802 - Qt override
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def changeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            self._refresh_icons()
            self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        inset = 10.0 if self._compact else 12.0
        pill = QRectF(inset, 2.0, max(0.0, self.width() - 2.0 * inset), max(0.0, self.height() - 4.0))
        radius = 7.0 if self._compact else 8.0
        painter.setPen(Qt.PenStyle.NoPen)
        if self._state == "current":
            painter.setBrush(QColor(tokens.tint))
            painter.drawRoundedRect(pill, radius, radius)
            if not self._compact:
                bar = QRectF(pill.left(), pill.center().y() - 12.0, 3.0, 24.0)
                painter.setBrush(QColor(tokens.accent))
                painter.drawRoundedRect(bar, 1.5, 1.5)
        elif self._hovered and self._reachable:
            painter.setBrush(QColor(tokens.soft))
            painter.drawRoundedRect(pill, radius, radius)
        painter.end()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 - Qt override
        if self._reachable and event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802 - Qt override
        pressed, self._pressed = self._pressed, False
        if pressed and event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            if self.rect().contains(event.position().toPoint()):
                self.clicked.emit()
            return
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 - Qt override
        if self._reachable and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            event.accept()
            self.clicked.emit()
            return
        super().keyPressEvent(event)


@dataclass(frozen=True, slots=True)
class StepParts:
    """Named widgets forming one step row."""

    row: StepRow
    marker: QLabel
    label: QLabel
    description: QLabel


def _build_rail(parent: QWidget, title: str) -> QFrame:
    rail = QFrame(parent)
    rail.setObjectName(f"pipelineRail_{title}")
    rail.setFrameShape(QFrame.Shape.VLine)
    rail.setFixedWidth(RAIL_W)
    rail.setProperty("pipelineRail", True)
    rail.hide()
    return rail


def build_step(parent: QWidget, title: str, description: str, *, connected: bool) -> StepParts:
    """Build one XRR Studio pipeline row keeping all historical object names for accessibility and tests."""
    row = StepRow(parent)
    row.setObjectName(f"pipelineStep_{title}")
    row_layout = QHBoxLayout(row)
    row_layout.setContentsMargins(26, 0, 22, 0)
    row_layout.setSpacing(12)

    icon_label = QLabel("", row)
    icon_label.setObjectName(f"pipelineIcon_{title}")
    icon_label.setFixedSize(MARKER_CELL_PX, MARKER_CELL_PX)
    icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

    marker = QLabel("", row)
    marker.setObjectName(f"pipelineDot_{title}")
    marker.setProperty("stepDot", True)
    marker.hide()

    display_text = STEP_DISPLAY_NAMES.get(title, title)
    label = QLabel(display_text, row)
    label.setObjectName(f"pipelineLabel_{title}")
    label.setProperty("studioStepLabel", True)
    label.setToolTip(description)

    caption = ElidingLabel(description, row)
    caption.setObjectName(f"pipelineDescription_{title}")
    caption.setProperty("faintText", True)
    caption.setToolTip(description)
    caption.hide()

    trail = QLabel("", row)
    trail.setObjectName(f"pipelineTrail_{title}")
    trail.setFixedSize(18, 18)
    trail.setAlignment(Qt.AlignmentFlag.AlignCenter)

    if connected:
        _build_rail(row, title)

    body = QVBoxLayout()
    body.setContentsMargins(0, 0, 0, 0)
    body.setSpacing(0)
    body.addWidget(label)

    row_layout.addWidget(icon_label)
    row_layout.addLayout(body, 1)
    row_layout.addWidget(trail)
    row.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    row.bind_visuals(STEP_ICONS.get(title, "database"), icon_label, label, trail)
    return StepParts(row=row, marker=marker, label=label, description=caption)
