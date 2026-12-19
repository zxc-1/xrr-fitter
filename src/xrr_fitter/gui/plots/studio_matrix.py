"""Self-painted XRR Studio rounded correlation matrix widget (`correlation-light.png`)."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
from PySide6.QtCore import QRect, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QMouseEvent, QPainter, QPen
from PySide6.QtWidgets import QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.plots.parameter_labels import short_labels


def _friendly_label(raw_display: str, fallback: str) -> str:
    cleaned = raw_display.replace("入射侧粗糙度", "粗糙度").replace("相对密度", "密度").strip()
    cleaned = cleaned.replace("  ", " ")
    if cleaned == "尺度":
        return "强度标度"
    if "分辨率" in cleaned:
        return "仪器分辨率"
    return cleaned if len(cleaned) <= 7 else fallback


def friendly_correlation_labels(names: tuple[str, ...], definitions: Iterable[object]) -> tuple[str, ...]:
    """Return concise human-readable Chinese labels (`Mo 厚度`, `Mo 密度`) for matrix axes."""
    shorts = short_labels(names, definitions)
    if len(names) > 10:
        return shorts
    by_name = {getattr(defn, "name", ""): str(getattr(defn, "display_name", "")) for defn in definitions}
    out: list[str] = []
    for name, short in zip(names, shorts, strict=True):
        disp = by_name.get(name, "")
        out.append(_friendly_label(disp, short) if disp else short)
    return tuple(out)


def ranked_correlation_pairs(
    labels: tuple[str, ...],
    matrix: np.ndarray,
) -> list[tuple[str, str, float, int, int]]:
    """Rank upper-triangle parameter pairs descending by `|r|`."""
    pairs: list[tuple[str, str, float, int, int]] = []
    size = min(len(labels), matrix.shape[0], matrix.shape[1])
    for row in range(size):
        for col in range(row + 1, size):
            val = float(matrix[row, col])
            if np.isfinite(val):
                pairs.append((labels[row], labels[col], val, row, col))
    pairs.sort(key=lambda item: abs(item[2]), reverse=True)
    return pairs


def _lerp_color(c0: QColor, c1: QColor, weight: float) -> QColor:
    t = max(0.0, min(1.0, weight))
    return QColor(
        round(c0.red() + (c1.red() - c0.red()) * t),
        round(c0.green() + (c1.green() - c0.green()) * t),
        round(c0.blue() + (c1.blue() - c0.blue()) * t),
    )


def _cell_fill_color(val: float, *, dark: bool) -> QColor:
    neutral = QColor("#1A2A39" if dark else "#EEF3F6")
    pos_end = QColor("#1F9D92" if dark else "#0C7B73")
    neg_end = QColor("#CA7354" if dark else "#BC6648")
    mag = min(abs(val), 1.0) ** 0.86
    return _lerp_color(neutral, pos_end if val >= 0.0 else neg_end, mag)


def _paint_single_cell(
    painter: QPainter,
    tokens: theme.ThemeTokens,
    rect: QRectF,
    val: float,
    *,
    diagonal: bool,
    selected: bool,
    dark: bool,
) -> None:
    radius = 4.5 if rect.width() >= 24.0 else 2.0
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(_cell_fill_color(val, dark=dark))
    painter.drawRoundedRect(rect, radius, radius)
    if selected:
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(tokens.ink), 1.6))
        painter.drawRoundedRect(rect.adjusted(-1.0, -1.0, 1.0, 1.0), radius + 1.0, radius + 1.0)
    if rect.width() >= 34.0 and np.isfinite(val):
        txt = "1" if diagonal else f"{val:.2f}".replace("-", "−")
        painter.setPen(QColor("#FFFFFF" if abs(val) >= 0.45 else tokens.ink))
        painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), txt)


class StudioCorrelationMatrixWidget(QWidget):
    """Crisp self-painted rounded correlation matrix matching `correlation-light.png`."""

    pair_selected = Signal(str, str, float)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("studioCorrelationMatrix")
        self.setMinimumHeight(340)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._labels: tuple[str, ...] = ()
        self._matrix: np.ndarray | None = None
        self._unavailable_reason: str = "尚无拟合结果"
        self._candidate_tag: str = "候选解 01"
        self._selected_cell: tuple[int, int] | None = None
        self._last_grid_rect = QRectF()
        self._last_step = 0.0

    def set_matrix(
        self,
        labels: tuple[str, ...],
        matrix: np.ndarray | None,
        *,
        candidate_tag: str = "候选解 01",
        unavailable_reason: str = "",
    ) -> None:
        self._labels = labels
        self._matrix = None if matrix is None else np.asarray(matrix, dtype=float)
        self._candidate_tag = candidate_tag
        self._unavailable_reason = unavailable_reason
        self._selected_cell = None
        if self._matrix is not None and len(labels) >= 2:
            ranked = ranked_correlation_pairs(labels, self._matrix)
            if ranked:
                self._selected_cell = (ranked[0][3], ranked[0][4])
        self.update()

    def _cell_at_pos(self, x_pos: float, y_pos: float) -> tuple[int, int] | None:
        if self._matrix is None or self._last_step <= 1.0:
            return None
        col = int((x_pos - self._last_grid_rect.left()) / self._last_step)
        row = int((y_pos - self._last_grid_rect.top()) / self._last_step)
        count = len(self._labels)
        if 0 <= row < count and 0 <= col < count and row != col:
            return row, col
        return None

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 - Qt override
        if event.button() == Qt.MouseButton.LeftButton and self._last_grid_rect.contains(event.position()):
            hit = self._cell_at_pos(event.position().x(), event.position().y())
            if hit is not None and self._matrix is not None:
                row, col = hit
                r0, c0 = (row, col) if row < col else (col, row)
                self._selected_cell = (row, col)
                self.pair_selected.emit(self._labels[r0], self._labels[c0], float(self._matrix[r0, c0]))
                self.update()
                return
        super().mousePressEvent(event)

    def paintEvent(self, _event) -> None:  # noqa: N802 - Qt override
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        dark = QColor(tokens.base).lightness() < 128
        self._paint_heading(painter, tokens)
        if self._matrix is None or not self._labels:
            self._paint_placeholder(painter, tokens)
            painter.end()
            return
        self._paint_matrix_and_bar(painter, tokens, dark=dark)
        self._paint_footer(painter, tokens)
        painter.end()

    def _paint_heading(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        title_font = QFont(self.font())
        title_font.setPixelSize(17)
        title_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(title_font)
        painter.setPen(QColor(tokens.ink))
        painter.drawText(
            QRect(26, 18, 280, 26),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            "参数相关矩阵",
        )

        meta_font = QFont(self.font())
        meta_font.setPixelSize(13)
        painter.setFont(meta_font)
        painter.setPen(QColor(tokens.mute))
        painter.drawText(
            QRect(self.width() - 320, 18, 294, 26),
            int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            f"协方差估计   /   {self._candidate_tag}",
        )

    def _paint_placeholder(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        font = QFont(self.font())
        font.setPixelSize(14)
        painter.setFont(font)
        painter.setPen(QColor(tokens.mute))
        msg = f"参数相关矩阵不可用\n{self._unavailable_reason}" if self._unavailable_reason else "尚无相关性证据"
        painter.drawText(self.rect().adjusted(32, 48, -32, -32), int(Qt.AlignmentFlag.AlignCenter), msg)

    def _paint_footer(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        font = QFont(self.font())
        font.setPixelSize(13)
        painter.setFont(font)
        painter.setPen(QColor(tokens.mute))
        painter.drawText(
            QRect(26, self.height() - 38, self.width() - 52, 22),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            "矩阵数值为相关系数 r，颜色表示方向和强度。",
        )

    def _paint_matrix_and_bar(self, painter: QPainter, tokens: theme.ThemeTokens, *, dark: bool) -> None:
        count = len(self._labels)
        avail_w = max(180.0, float(self.width() - 250))
        avail_h = max(180.0, float(self.height() - 155))
        side = min(avail_w, avail_h, float(count * 76))
        step = side / max(count, 1)
        gap = 4.0 if step >= 34.0 else 1.5
        grid_left = max(128.0, (self.width() - side + 44.0) / 2.0)
        grid_top = 92.0 + max(0.0, (avail_h - side) * 0.35)
        self._last_grid_rect = QRectF(grid_left, grid_top, side, side)
        self._last_step = step

        self._paint_axis_labels(painter, tokens, grid_left, grid_top, step)
        self._paint_cells(painter, tokens, grid_left, grid_top, step, gap, dark=dark)
        self._paint_colorbar(painter, tokens, grid_left + side + 26.0, grid_top, side - gap, dark=dark)

    def _paint_axis_labels(
        self,
        painter: QPainter,
        tokens: theme.ThemeTokens,
        grid_left: float,
        grid_top: float,
        step: float,
    ) -> None:
        lbl_font = QFont(self.font())
        lbl_font.setPixelSize(12 if len(self._labels) <= 10 else 10)
        lbl_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(lbl_font)
        painter.setPen(QColor(tokens.body))
        fm = QFontMetrics(lbl_font)
        stride = 1 if step >= 36.0 else max(1, round(38.0 / max(step, 1.0)))
        for idx, text in enumerate(self._labels):
            cy = grid_top + idx * step + (step - 4.0) / 2.0
            painter.drawText(
                QRectF(16.0, cy - 11.0, grid_left - 28.0, 22.0),
                int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
                fm.elidedText(text, Qt.TextElideMode.ElideRight, int(grid_left - 30.0)),
            )
            if idx % stride == 0:
                cx = grid_left + idx * step + (step - 4.0) / 2.0
                painter.drawText(
                    QRectF(cx - step * stride * 0.5, grid_top - 30.0, step * stride, 22.0),
                    int(Qt.AlignmentFlag.AlignCenter),
                    fm.elidedText(text, Qt.TextElideMode.ElideRight, int(step * stride - 2.0)),
                )

    def _paint_cells(
        self,
        painter: QPainter,
        tokens: theme.ThemeTokens,
        grid_left: float,
        grid_top: float,
        step: float,
        gap: float,
        *,
        dark: bool,
    ) -> None:
        assert self._matrix is not None
        mono = QFont("Menlo")
        mono.setPixelSize(13 if step >= 46.0 else 11)
        mono.setWeight(QFont.Weight.DemiBold)
        painter.setFont(mono)
        cell_sz = max(4.0, step - gap)
        count = len(self._labels)
        for row in range(count):
            for col in range(count):
                rect = QRectF(grid_left + col * step, grid_top + row * step, cell_sz, cell_sz)
                _paint_single_cell(
                    painter,
                    tokens,
                    rect,
                    float(self._matrix[row, col]),
                    diagonal=row == col,
                    selected=self._selected_cell == (row, col),
                    dark=dark,
                )

    def _paint_colorbar(
        self,
        painter: QPainter,
        tokens: theme.ThemeTokens,
        left: float,
        top: float,
        height: float,
        *,
        dark: bool,
    ) -> None:
        bar_rect = QRectF(left, top, 9.0, max(60.0, height))
        grad = QLinearGradient(bar_rect.topLeft(), bar_rect.bottomLeft())
        grad.setColorAt(0.0, _cell_fill_color(1.0, dark=dark))
        grad.setColorAt(0.5, _cell_fill_color(0.0, dark=dark))
        grad.setColorAt(1.0, _cell_fill_color(-1.0, dark=dark))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(grad)
        painter.drawRoundedRect(bar_rect, 4.5, 4.5)

        mono = QFont("Menlo")
        mono.setPixelSize(12)
        painter.setFont(mono)
        painter.setPen(QColor(tokens.mute))
        for frac, label in ((0.0, "+1.0"), (0.25, "+0.5"), (0.5, "0"), (0.75, "−0.5"), (1.0, "−1.0")):
            ty = bar_rect.top() + frac * bar_rect.height()
            painter.drawText(
                QRectF(bar_rect.right() + 10.0, ty - 10.0, 52.0, 20.0),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                label,
            )
