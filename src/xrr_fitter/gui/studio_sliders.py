"""Continuous single-thumb and dual-thumb sliders for XRR Studio range and layer controls.

Both sliders paint on the 4px XRR Studio track geometry with rounded pill tracks,
accent-filled active intervals, and crisp 6.5px radius circular handles so parameter
bounds and 2-theta fitting intervals stay visually consistent across light and dark
themes without native platform slider chrome.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QMouseEvent, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from xrr_fitter.gui import theme

SLIDER_THUMB_R = 6.5
SLIDER_TRACK_H = 4.0
SLIDER_PAD_X = 9.0


def _clamp(value: float, low: float, high: float) -> float:
    """Clamp `value` into the closed interval `[low, high]`."""
    return max(low, min(high, value))


def _paint_track_span(
    painter: QPainter,
    tokens: theme.ThemeTokens,
    *,
    cy: float,
    left: float,
    right: float,
    span_left: float,
    span_right: float,
    enabled: bool,
) -> QColor:
    """Paint the background track and active accent span, returning the resolved accent color."""
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(tokens.stroke))
    painter.drawRoundedRect(QRectF(left, cy - SLIDER_TRACK_H / 2.0, right - left, SLIDER_TRACK_H), 2.0, 2.0)
    accent = QColor(tokens.accent if enabled else tokens.subtle)
    painter.setBrush(accent)
    width = max(span_right - span_left, 2.0)
    painter.drawRoundedRect(QRectF(span_left, cy - SLIDER_TRACK_H / 2.0, width, SLIDER_TRACK_H), 2.0, 2.0)
    return accent


def _paint_thumb(painter: QPainter, base_hex: str, accent: QColor, x: float, cy: float) -> None:
    """Paint one circular hollow-ring slider handle centered at `(x, cy)`."""
    painter.setBrush(QColor(base_hex))
    painter.setPen(QPen(accent, 2.0))
    painter.drawEllipse(QPointF(x, cy), SLIDER_THUMB_R, SLIDER_THUMB_R)


class ValueSlider(QWidget):
    """Continuous floating-point value slider matching XRR Studio layer & parameter tracks."""

    value_changed = Signal(float)
    value_committed = Signal(float)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._low = 0.0
        self._high = 1.0
        self._value = 0.5
        self._dragging = False
        self.setFixedHeight(20)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_bounds(self, low: float, high: float) -> None:
        """Update slider domain `[low, high]` and clamp the current value."""
        self._low = float(low)
        self._high = max(float(high), self._low + 1e-12)
        self._value = _clamp(self._value, self._low, self._high)
        self.update()

    def set_value(self, value: float) -> None:
        """Set current value without emitting user interaction signals."""
        self._value = _clamp(float(value), self._low, self._high)
        self.update()

    def value(self) -> float:
        """Return the current slider value."""
        return self._value

    def ratio(self) -> float:
        """Return normalized position in `[0.0, 1.0]` across the active bounds."""
        span = self._high - self._low
        if span <= 1e-12 or not math.isfinite(span):
            return 0.5
        return _clamp((self._value - self._low) / span, 0.0, 1.0)

    def _usable_width(self) -> float:
        return max(self.width() - 2.0 * SLIDER_PAD_X, 1.0)

    def _x_for_ratio(self, ratio: float) -> float:
        return SLIDER_PAD_X + _clamp(ratio, 0.0, 1.0) * self._usable_width()

    def _value_at_x(self, x: float) -> float:
        ratio = _clamp((x - SLIDER_PAD_X) / self._usable_width(), 0.0, 1.0)
        return self._low + ratio * (self._high - self._low)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if self.isEnabled() and event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._set_from_mouse(event.position().x(), commit=False)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._dragging and self.isEnabled():
            self._set_from_mouse(event.position().x(), commit=False)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self._dragging and event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False
            self._set_from_mouse(event.position().x(), commit=True)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _set_from_mouse(self, x: float, *, commit: bool) -> None:
        self._value = self._value_at_x(x)
        self.update()
        self.value_changed.emit(self._value)
        if commit:
            self.value_committed.emit(self._value)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        tokens = theme.palette_tokens(self.palette())
        cy = self.height() / 2.0
        right = max(self.width() - SLIDER_PAD_X, SLIDER_PAD_X + 1.0)
        thumb_x = self._x_for_ratio(self.ratio())
        accent = _paint_track_span(
            painter,
            tokens,
            cy=cy,
            left=SLIDER_PAD_X,
            right=right,
            span_left=SLIDER_PAD_X,
            span_right=thumb_x,
            enabled=self.isEnabled(),
        )
        _paint_thumb(painter, tokens.base, accent, thumb_x, cy)
        painter.end()


class DualRangeSlider(QWidget):
    """Dual-handle angular interval slider matching XRR Studio's 2-theta fit range control."""

    range_changed = Signal(float, float)
    range_committed = Signal(float, float)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._min = 0.0
        self._max = 12.0
        self._low = 0.0
        self._high = 12.0
        self._active_handle: str | None = None
        self.setFixedHeight(22)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_domain(self, minimum: float, maximum: float) -> None:
        """Update the full data domain `[minimum, maximum]`."""
        self._min = float(minimum)
        self._max = max(float(maximum), self._min + 1e-6)
        self.set_range(self._low, self._high)

    def set_range(self, low: float, high: float) -> None:
        """Set `[low, high]` handles without emitting user edit signals."""
        clamped_low = _clamp(float(low), self._min, self._max)
        clamped_high = _clamp(float(high), clamped_low, self._max)
        self._low, self._high = clamped_low, clamped_high
        self.update()

    def values(self) -> tuple[float, float]:
        """Return the current `(low, high)` interval."""
        return self._low, self._high

    def _usable_width(self) -> float:
        return max(self.width() - 2.0 * SLIDER_PAD_X, 1.0)

    def _x_for(self, value: float) -> float:
        ratio = _clamp((value - self._min) / (self._max - self._min), 0.0, 1.0)
        return SLIDER_PAD_X + ratio * self._usable_width()

    def _value_at(self, x: float) -> float:
        ratio = _clamp((x - SLIDER_PAD_X) / self._usable_width(), 0.0, 1.0)
        return self._min + ratio * (self._max - self._min)

    def _nearest_handle(self, x: float) -> str:
        return "low" if abs(x - self._x_for(self._low)) <= abs(x - self._x_for(self._high)) else "high"

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if self.isEnabled() and event.button() == Qt.MouseButton.LeftButton:
            x = event.position().x()
            self._active_handle = self._nearest_handle(x)
            self._apply_drag(x, commit=False)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._active_handle is not None and self.isEnabled():
            self._apply_drag(event.position().x(), commit=False)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self._active_handle is not None and event.button() == Qt.MouseButton.LeftButton:
            self._apply_drag(event.position().x(), commit=True)
            self._active_handle = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _apply_drag(self, x: float, *, commit: bool) -> None:
        candidate = self._value_at(x)
        gap = (self._max - self._min) * 0.005
        if self._active_handle == "low":
            self._low = min(candidate, max(self._high - gap, self._min))
        else:
            self._high = max(candidate, min(self._low + gap, self._max))
        self.update()
        self.range_changed.emit(self._low, self._high)
        if commit:
            self.range_committed.emit(self._low, self._high)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        tokens = theme.palette_tokens(self.palette())
        cy = self.height() / 2.0
        right = max(self.width() - SLIDER_PAD_X, SLIDER_PAD_X + 1.0)
        x_low = self._x_for(self._low)
        x_high = self._x_for(self._high)
        accent = _paint_track_span(
            painter,
            tokens,
            cy=cy,
            left=SLIDER_PAD_X,
            right=right,
            span_left=x_low,
            span_right=x_high,
            enabled=self.isEnabled(),
        )
        _paint_thumb(painter, tokens.base, accent, x_low, cy)
        _paint_thumb(painter, tokens.base, accent, x_high, cy)
        painter.end()
