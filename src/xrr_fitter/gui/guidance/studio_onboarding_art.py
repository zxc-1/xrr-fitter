"""Self-painted stepper and 4-stage visual illustrations for `StudioOnboardingDialog`."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QLinearGradient, QMouseEvent, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.studio_icons import paint_studio_icon

STAGE_TITLES = ("导入数据", "样品结构", "开始拟合", "复核结果")


def _fringe_curve(
    x_left: float,
    x_right: float,
    y_top: float,
    y_bot: float,
    *,
    freq: float,
    phase: float = 0.0,
) -> list[QPointF]:
    pts: list[QPointF] = []
    steps = 320
    periodic = freq >= 18.0
    for idx in range(steps + 1):
        u = idx / steps
        plateau = 0.0 if u < 0.045 else ((u - 0.045) / 0.955) ** 0.56 * 0.96
        bragg = 0.0
        if periodic and u >= 0.055:
            comb = max(0.0, math.cos(math.pi * (u - 0.105) / 0.105 + phase)) ** 18
            bragg = 0.36 * math.exp(-0.85 * u) * comb
            ripple = 0.042 * math.exp(-1.05 * u) * abs(math.sin(freq * 4.8 * u + phase))
        else:
            ripple = 0.095 * math.exp(-0.85 * u) * (0.5 - 0.5 * math.cos(freq * 3.4 * u + phase))
        yn = max(0.005, min(0.985, plateau - bragg - ripple))
        pts.append(QPointF(x_left + u * (x_right - x_left), y_top + yn * (y_bot - y_top)))
    return pts


def _paint_spark_area(painter: QPainter, pts: list[QPointF], color_hex: str, y_floor: float) -> None:
    if len(pts) < 2:
        return
    poly = QPolygonF([QPointF(pts[0].x(), y_floor), *pts, QPointF(pts[-1].x(), y_floor)])
    grad = QLinearGradient(0.0, min(p.y() for p in pts), 0.0, y_floor)
    c_top = QColor(color_hex)
    c_top.setAlphaF(0.18)
    c_bot = QColor(color_hex)
    c_bot.setAlphaF(0.015)
    grad.setColorAt(0.0, c_top)
    grad.setColorAt(1.0, c_bot)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(grad)
    painter.drawPolygon(poly)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(color_hex), 1.4))
    painter.drawPolyline(QPolygonF(pts))


def _paint_isometric_slab(
    painter: QPainter,
    cx: float,
    cy: float,
    half_w: float,
    half_h: float,
    thick: float,
    hues: tuple[str, str, str],
) -> None:
    top_hex, left_hex, right_hex = hues
    top_poly = QPolygonF(
        [
            QPointF(cx, cy - half_h),
            QPointF(cx + half_w, cy),
            QPointF(cx, cy + half_h),
            QPointF(cx - half_w, cy),
        ]
    )
    left_poly = QPolygonF(
        [
            QPointF(cx - half_w, cy),
            QPointF(cx, cy + half_h),
            QPointF(cx, cy + half_h + thick),
            QPointF(cx - half_w, cy + thick),
        ]
    )
    right_poly = QPolygonF(
        [
            QPointF(cx + half_w, cy),
            QPointF(cx, cy + half_h),
            QPointF(cx, cy + half_h + thick),
            QPointF(cx + half_w, cy + thick),
        ]
    )
    painter.setPen(QPen(QColor("#FFFFFF"), 0.5))
    painter.setBrush(QColor(left_hex))
    painter.drawPolygon(left_poly)
    painter.setBrush(QColor(right_hex))
    painter.drawPolygon(right_poly)
    painter.setBrush(QColor(top_hex))
    painter.drawPolygon(top_poly)


class OnboardingStepper(QWidget):
    """4-stage horizontal stepper matching `guide.js` (`1 导入数据 — 2 样品结构 — 3 开始拟合 — 4 复核结果`)."""

    stage_clicked = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._stage = 0

    def set_stage(self, stage: int) -> None:
        self._stage = max(0, min(len(STAGE_TITLES) - 1, stage))
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 - Qt override
        if event.button() == Qt.MouseButton.LeftButton:
            slot = int(event.position().x() // 236.5)
            if 0 <= slot < len(STAGE_TITLES):
                self.stage_clicked.emit(slot)
                return
        super().mousePressEvent(event)

    def paintEvent(self, _event) -> None:  # noqa: N802 - Qt override
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        cy = 18.0
        for idx, label in enumerate(STAGE_TITLES):
            cx = 12.0 + idx * 236.5
            self._paint_node(painter, tokens, idx, cx, cy, label)
            if idx < len(STAGE_TITLES) - 1:
                painter.setPen(QPen(QColor(tokens.edge), 1.0))
                painter.drawLine(QPointF(cx + 178.0, cy), QPointF(cx + 212.0, cy))
        painter.end()

    def _paint_node(
        self,
        painter: QPainter,
        tokens: theme.ThemeTokens,
        idx: int,
        cx: float,
        cy: float,
        label: str,
    ) -> None:
        circle = QRectF(cx - 12.0, cy - 12.0, 24.0, 24.0)
        done = idx < self._stage
        current = idx == self._stage
        painter.setPen(Qt.PenStyle.NoPen)
        fill = QColor(tokens.accent if (done or current) else tokens.subtle)
        if not current:
            fill.setAlphaF(0.11 if done else 0.10)
        painter.setBrush(fill)
        painter.drawEllipse(circle)

        if done:
            paint_studio_icon(
                painter, QRectF(cx - 7.0, cy - 7.0, 14.0, 14.0), "check", QColor(tokens.accent), stroke_width=2.0
            )
        else:
            num_font = QFont(self.font())
            num_font.setPixelSize(12)
            num_font.setWeight(QFont.Weight.DemiBold)
            painter.setFont(num_font)
            painter.setPen(QColor(tokens.primary if current else tokens.subtle))
            painter.drawText(circle, int(Qt.AlignmentFlag.AlignCenter), str(idx + 1))

        txt_font = QFont(self.font())
        txt_font.setPixelSize(14)
        txt_font.setWeight(QFont.Weight.DemiBold if current else QFont.Weight.Normal)
        painter.setFont(txt_font)
        painter.setPen(QColor(tokens.accent if (done or current) else tokens.subtle))
        painter.drawText(
            QRectF(cx + 23.0, cy - 12.0, 145.0, 24.0),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            label,
        )


class OnboardingIllustration(QWidget):
    """494x366 visual illustration card for each of the 4 Studio onboarding stages."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(494, 366)
        self._stage = 0

    def set_stage(self, stage: int) -> None:
        self._stage = stage
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802 - Qt override
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        box = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        painter.setPen(QPen(QColor(tokens.stroke), 1.0))
        painter.setBrush(QColor(tokens.soft))
        painter.drawRoundedRect(box, 12.0, 12.0)
        clip = QPainterPath()
        clip.addRoundedRect(box, 12.0, 12.0)
        painter.setClipPath(clip)

        painters = (
            self._paint_import_stage,
            self._paint_structure_stage,
            self._paint_progress_stage,
            self._paint_review_stage,
        )
        painters[self._stage % len(painters)](painter, tokens)
        painter.end()

    def _paint_import_stage(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        specs = (
            (69.0, "mo-si-periodic.xy", "1,800 点", tokens.blue, 21.0),
            (193.0, "single-layer.xy", "1,200 点", tokens.lav, 11.0),
        )
        for top_y, filename, pts_txt, hue, freq in specs:
            painter.setPen(QPen(QColor(tokens.stroke), 1.0))
            painter.setBrush(QColor(tokens.base))
            painter.drawRoundedRect(QRectF(47.0, top_y, 400.0, 105.0), 10.0, 10.0)
            paint_studio_icon(
                painter, QRectF(69.5, top_y + 27.5, 22.0, 22.0), "doc", QColor(tokens.accent), stroke_width=1.85
            )
            f_name = QFont(self.font())
            f_name.setPixelSize(16)
            f_name.setWeight(QFont.Weight.DemiBold)
            painter.setFont(f_name)
            painter.setPen(QColor(tokens.ink))
            painter.drawText(
                QRectF(108.0, top_y + 24.0, 185.0, 24.0),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                filename,
            )
            f_sub = QFont(self.font())
            f_sub.setPixelSize(13)
            painter.setFont(f_sub)
            painter.setPen(QColor(tokens.mute))
            painter.drawText(
                QRectF(108.0, top_y + 53.0, 140.0, 20.0),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                pts_txt,
            )
            pts = _fringe_curve(326.0, 419.0, top_y + 33.0, top_y + 72.0, freq=freq)
            _paint_spark_area(painter, pts, hue, top_y + 73.0)

    def _paint_structure_stage(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        grid_pen = QColor(tokens.subtle)
        grid_pen.setAlphaF(0.12)
        painter.setPen(QPen(grid_pen, 1.0))
        for offset in range(-180, 480, 27):
            painter.drawLine(QPointF(0.0, float(offset)), QPointF(494.0, float(offset + 150)))
            painter.drawLine(QPointF(0.0, float(offset + 150)), QPointF(494.0, float(offset)))
        slabs = (
            (242.0, 29.0, ("#9CB1C0", "#768FA4", "#546F86")),
            (204.0, 17.0, ("#9DC6E1", "#77AAD0", "#5386B0")),
            (166.0, 17.0, ("#4DC4B9", "#1B9B97", "#0B757D")),
            (128.0, 17.0, ("#9DC6E1", "#77AAD0", "#5386B0")),
            (90.0, 17.0, ("#4DC4B9", "#1B9B97", "#0B757D")),
        )
        for cy, thick, hues in slabs:
            _paint_isometric_slab(painter, 247.0, cy, 168.0, 52.0, thick, hues)
        painter.setPen(QPen(QColor(tokens.orange), 2.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolyline(QPolygonF([QPointF(18.0, 14.0), QPointF(247.0, 114.0), QPointF(473.0, 14.0)]))
        cap_font = QFont(self.font())
        cap_font.setPixelSize(16)
        cap_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(cap_font)
        painter.setPen(QColor(tokens.body))
        painter.drawText(QRectF(0.0, 322.0, 494.0, 26.0), int(Qt.AlignmentFlag.AlignCenter), "Mo / Si   × 20")

    def _paint_curve_grid(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        painter.setPen(QPen(QColor(tokens.edge), 1.0))
        for gy in (50.0, 93.0, 136.0, 179.0, 222.0, 265.0):
            painter.drawLine(QPointF(42.0, gy), QPointF(455.0, gy))
        pts = _fringe_curve(42.0, 455.0, 55.0, 248.0, freq=26.0)
        _paint_spark_area(painter, pts, tokens.blue, 252.0)

    def _paint_progress_stage(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        self._paint_curve_grid(painter, tokens)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(tokens.stroke))
        painter.drawRoundedRect(QRectF(42.0, 287.0, 413.0, 6.0), 3.0, 3.0)
        painter.setBrush(QColor(tokens.accent))
        painter.drawRoundedRect(QRectF(42.0, 287.0, 245.0, 6.0), 3.0, 3.0)
        lbl_font = QFont(self.font())
        lbl_font.setPixelSize(14)
        lbl_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(lbl_font)
        painter.setPen(QColor(tokens.body))
        painter.drawText(
            QRectF(42.0, 314.0, 240.0, 22.0),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            "正在精修仪器参数",
        )
        mono = QFont("Menlo")
        mono.setPixelSize(15)
        mono.setWeight(QFont.Weight.DemiBold)
        painter.setFont(mono)
        painter.setPen(QColor(tokens.accent))
        painter.drawText(
            QRectF(315.0, 314.0, 140.0, 22.0), int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter), "59.3%"
        )

    def _paint_review_stage(self, painter: QPainter, tokens: theme.ThemeTokens) -> None:
        self._paint_curve_grid(painter, tokens)
        res_pts: list[QPointF] = []
        steps = 160
        for idx in range(steps + 1):
            u = idx / steps
            amp = 15.0 * (0.45 + 0.55 * abs(math.sin(13.7 * u + 0.4)))
            dy = amp * math.sin(97.0 * u) * math.cos(23.0 * u)
            res_pts.append(QPointF(42.0 + u * 413.0, 298.0 + dy))
        painter.setPen(QPen(QColor(tokens.accent), 1.15))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolyline(QPolygonF(res_pts))
