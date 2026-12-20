"""Custom self-painted XRR Studio pill toggle switches and reflectivity curve sparklines.

`ToggleSwitch` subclasses `QCheckBox` directly so existing keyboard shortcuts,
screen-reader roles, `.toggled` signals, and `findChild(QCheckBox, ...)` contracts
remain completely intact while rendering the XRR Studio pill track and knob.

Sparkline helpers use pure standard-library `math.log10` downsampling so sidebar
cards and welcome cards can draw real logarithmic reflectivity thumbnails without
importing `numpy` outside `xrr_fitter.gui.plots`.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from PySide6.QtCore import QPoint, QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QCheckBox, QWidget

from xrr_fitter.gui import theme

SWITCH_W = 34
SWITCH_H = 19
SPARKLINE_SAMPLES = 36


class ToggleSwitch(QCheckBox):
    """Pill toggle switch preserving full QCheckBox signals, keyboard focus, and test API."""

    def __init__(self, text: str = "", parent: QWidget | None = None, *, trailing: bool = True) -> None:
        super().__init__(text, parent)
        self._trailing = trailing
        self._visual_hidden = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_visual_hidden(self, hidden: bool) -> None:
        """Keep the checkbox live for click/focus automation while rendering zero visible pixels."""
        self._visual_hidden = hidden
        self.updateGeometry()
        self.update()

    def sizeHint(self) -> QSize:
        """Reserve room for both the caption and the 34x19 pill track."""
        if self._visual_hidden:
            return QSize(18, 2)
        text = self.text()
        if not text:
            return QSize(SWITCH_W + 4, max(SWITCH_H + 4, 24))
        metrics = self.fontMetrics()
        return QSize(metrics.horizontalAdvance(text) + SWITCH_W + 16, max(metrics.height() + 6, 26))

    def minimumSizeHint(self) -> QSize:
        """Match `sizeHint` so narrow inspector columns never clip the switch knob."""
        return self.sizeHint()

    def hitButton(self, pos: QPoint) -> bool:
        """Allow clicking anywhere across the row or pill to toggle the switch."""
        return self.rect().contains(pos)

    def paintEvent(self, _event) -> None:
        if self._visual_hidden:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        tokens = theme.palette_tokens(self.palette())
        enabled = self.isEnabled()
        pill = self._pill_rect()
        self._paint_pill(painter, pill, tokens, enabled)
        if self.text():
            self._paint_caption(painter, pill, tokens, enabled)
        painter.end()

    def _pill_rect(self) -> QRectF:
        top = (self.height() - SWITCH_H) / 2.0
        if not self.text():
            return QRectF((self.width() - SWITCH_W) / 2.0, top, float(SWITCH_W), float(SWITCH_H))
        left = float(self.width() - SWITCH_W - 2) if self._trailing else 2.0
        return QRectF(left, top, float(SWITCH_W), float(SWITCH_H))

    def _paint_pill(self, painter: QPainter, pill: QRectF, tokens: theme.ThemeTokens, enabled: bool) -> None:
        checked = self.isChecked()
        fill = QColor(tokens.accent if checked else tokens.edge)
        if not enabled:
            fill.setAlpha(110)
        border = QColor(tokens.accent if self.hasFocus() else Qt.GlobalColor.transparent)
        painter.setPen(QPen(border, 1.5))
        painter.setBrush(fill)
        painter.drawRoundedRect(pill, SWITCH_H / 2.0, SWITCH_H / 2.0)
        knob_d = SWITCH_H - 4.0
        knob_x = pill.right() - knob_d - 2.0 if checked else pill.left() + 2.0
        knob_color = QColor(tokens.primary if checked else "#FFFFFF")
        if not enabled:
            knob_color.setAlpha(185)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(knob_color)
        painter.drawEllipse(QRectF(knob_x, pill.top() + 2.0, knob_d, knob_d))

    def _paint_caption(self, painter: QPainter, pill: QRectF, tokens: theme.ThemeTokens, enabled: bool) -> None:
        painter.setFont(self.font())
        painter.setPen(QColor(tokens.ink if enabled else tokens.subtle))
        if self._trailing:
            text_rect = QRectF(0.0, 0.0, max(pill.left() - 8.0, 0.0), float(self.height()))
        else:
            text_rect = QRectF(
                pill.right() + 8.0, 0.0, max(self.width() - pill.right() - 8.0, 0.0), float(self.height())
            )
        alignment = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        painter.drawText(text_rect, int(alignment), self.text())


def _log_samples(values: Sequence[float], limit: int = SPARKLINE_SAMPLES) -> list[float]:
    """Extract evenly spaced base-10 logarithms of positive finite intensities."""
    positive = [float(v) for v in values if math.isfinite(v) and v > 0.0]
    if len(positive) < 2:
        return []
    count = min(limit, len(positive))
    step = (len(positive) - 1) / max(count - 1, 1)
    return [math.log10(max(positive[round(idx * step)], 1e-12)) for idx in range(count)]


def sparkline_points(rect: QRectF, values: Sequence[float]) -> tuple[QPointF, ...]:
    """Map real reflectivity intensities into log10 screen coordinates within `rect`."""
    logs = _log_samples(values)
    if len(logs) < 2 or rect.width() <= 2.0 or rect.height() <= 2.0:
        return ()
    low = min(logs)
    span = max(max(logs) - low, 1e-6)
    dx = rect.width() / (len(logs) - 1)
    return tuple(
        QPointF(rect.left() + idx * dx, rect.bottom() - ((val - low) / span) * rect.height())
        for idx, val in enumerate(logs)
    )


def paint_sparkline(painter: QPainter, rect: QRectF, values: Sequence[float], color: QColor | str) -> None:
    """Paint an antialiased log-reflectivity curve with vertical area wash."""
    pts = sparkline_points(rect, values)
    if len(pts) < 2:
        return
    stroke = theme.token_colour(color) if isinstance(color, str) else QColor(color)
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    gradient = QLinearGradient(0.0, rect.top(), 0.0, rect.bottom())
    top_fill = QColor(stroke)
    top_fill.setAlpha(46)
    bot_fill = QColor(stroke)
    bot_fill.setAlpha(4)
    gradient.setColorAt(0.0, top_fill)
    gradient.setColorAt(1.0, bot_fill)
    area = QPolygonF([QPointF(pts[0].x(), rect.bottom()), *pts, QPointF(pts[-1].x(), rect.bottom())])
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(gradient)
    painter.drawPolygon(area)
    pen = QPen(stroke, 1.35)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPolyline(QPolygonF(list(pts)))
    painter.restore()


class SparklineWidget(QWidget):
    """Lightweight widget displaying a real curve sparkline on StartPage example cards."""

    def __init__(
        self, values: Sequence[float] = (), *, color_role: str = "accent", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._values = tuple(float(v) for v in values)
        self._color_role = color_role
        self.setFixedSize(62, 24)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

    def set_curve(self, values: Sequence[float], *, color_role: str | None = None) -> None:
        """Replace the displayed reflectivity curve values and trigger repaint."""
        self._values = tuple(float(v) for v in values)
        if color_role is not None:
            self._color_role = color_role
        self.update()

    def paintEvent(self, _event) -> None:
        if not self._values:
            return
        painter = QPainter(self)
        tokens = theme.palette_tokens(self.palette())
        color = getattr(tokens, self._color_role, tokens.accent)
        paint_sparkline(painter, QRectF(self.rect()).adjusted(1.5, 2.0, -1.5, -2.0), self._values, str(color))
        painter.end()
