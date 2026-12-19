"""Custom-painted scientific curve previews for XRR Studio structure and parameter dialogs."""

from __future__ import annotations

import math
import random

from PySide6.QtCore import QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.studio_icons import paint_studio_icon


def _draw_shaded_polyline(painter: QPainter, points: list[QPointF], baseline_y: float, color_hex: str) -> None:
    if len(points) < 2:
        return
    fill_poly = QPolygonF([QPointF(points[0].x(), baseline_y), *points, QPointF(points[-1].x(), baseline_y)])
    top_y = min(p.y() for p in points)
    grad = QLinearGradient(0.0, top_y, 0.0, baseline_y)
    top_c = QColor(color_hex)
    top_c.setAlpha(48)
    bot_c = QColor(color_hex)
    bot_c.setAlpha(4)
    grad.setColorAt(0.0, top_c)
    grad.setColorAt(1.0, bot_c)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(grad)
    painter.drawPolygon(fill_poly)
    path = QPainterPath(points[0])
    for pt in points[1:]:
        path.lineTo(pt)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(
        QPen(QColor(color_hex), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    )
    painter.drawPath(path)


class TransitionPreviewWidget(QWidget):
    """Normalized S-curve interface transition preview card for `LayerDialog`."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("layerTransitionPreview")
        self.setFixedSize(196, 98)
        self._branches: tuple[tuple[str, float, float], ...] = (("erf", 0.7, 0.3), ("linear", 0.3, 0.12))

    def set_branches(self, branches: tuple[tuple[str, float, float], ...]) -> None:
        self._branches = branches or (("erf", 1.0, 0.2),)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(tokens.soft))
        painter.drawRoundedRect(QRectF(self.rect()), 8.0, 8.0)

        plot = QRectF(14.0, 14.0, self.width() - 28.0, self.height() - 28.0)
        weight_sum = sum(max(0.0, w) for _k, w, _s in self._branches) or 1.0
        pts: list[QPointF] = []
        for idx in range(41):
            u = (idx / 40.0) * 6.0 - 3.0
            val = 0.0
            for kind, weight, width_nm in self._branches:
                w = max(0.0, weight) / weight_sum
                scale = max(width_nm, 0.05) / 0.25
                z = u / max(scale, 0.25)
                cdf = 0.5 * (1.0 + math.erf(z)) if kind != "linear" else max(0.0, min(1.0, 0.5 + 0.28 * z))
                val += w * cdf
            px = plot.left() + (idx / 40.0) * plot.width()
            py = plot.bottom() - max(0.0, min(1.0, val)) * plot.height()
            pts.append(QPointF(px, py))
        _draw_shaded_polyline(painter, pts, plot.bottom(), tokens.accent)
        painter.end()


class GradientSldPreviewWidget(QWidget):
    """Live 2-series linear SLD interpolation preview card (`实部` + `吸收`) for `GradientDialog`."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("gradientSldPreview")
        self.setMinimumSize(300, 168)
        self._values = (73.26, 1.25, 19.63, 0.42)

    def set_sld_endpoints(self, upper_real: float, upper_abs: float, lower_real: float, lower_abs: float) -> None:
        self._values = (upper_real, upper_abs, lower_real, lower_abs)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(tokens.soft))
        painter.drawRoundedRect(QRectF(self.rect()), 10.0, 10.0)

        font = QFont(self.font())
        font.setPixelSize(13)
        painter.setFont(font)
        painter.setPen(QPen(QColor(tokens.accent), 2.4))
        painter.drawLine(QPointF(18.0, 22.0), QPointF(36.0, 22.0))
        painter.setPen(QColor(tokens.body))
        painter.drawText(QRect(42, 12, 48, 20), int(Qt.AlignmentFlag.AlignVCenter), "实部")
        painter.setPen(QPen(QColor(tokens.orange), 2.4))
        painter.drawLine(QPointF(100.0, 22.0), QPointF(118.0, 22.0))
        painter.setPen(QColor(tokens.body))
        painter.drawText(QRect(124, 12, 48, 20), int(Qt.AlignmentFlag.AlignVCenter), "吸收")
        painter.setPen(QColor(tokens.mute))
        painter.drawText(
            QRect(self.width() - 58, 12, 40, 20),
            int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            "示意",
        )

        plot = QRectF(22.0, 44.0, self.width() - 44.0, self.height() - 78.0)
        grid_pen = QPen(QColor(tokens.edge), 1.0, Qt.PenStyle.DashLine)
        painter.setPen(grid_pen)
        for step in range(4):
            gy = plot.top() + (step / 3.0) * plot.height()
            painter.drawLine(QPointF(plot.left(), gy), QPointF(plot.right(), gy))

        ur, ua, lr, la = self._values
        lo = min(ur, ua, lr, la, 0.0)
        hi = max(ur, ua, lr, la, lo + 1.0)
        span = max(hi - lo, 1e-6)
        for v0, v1, col in ((ur, lr, tokens.accent), (ua, la, tokens.orange)):
            p0 = QPointF(plot.left(), plot.bottom() - ((v0 - lo) / span) * plot.height())
            p1 = QPointF(plot.right(), plot.bottom() - ((v1 - lo) / span) * plot.height())
            painter.setPen(QPen(QColor(col), 2.2))
            painter.drawLine(p0, p1)
            painter.setBrush(QColor(tokens.base))
            painter.setPen(QPen(QColor(col), 2.0))
            painter.drawEllipse(p0, 4.0, 4.0)
            painter.drawEllipse(p1, 4.0, 4.0)

        painter.setPen(QColor(tokens.mute))
        painter.drawText(QRect(20, self.height() - 26, 60, 18), int(Qt.AlignmentFlag.AlignLeft), "上侧")
        painter.drawText(QRect(self.width() - 80, self.height() - 26, 60, 18), int(Qt.AlignmentFlag.AlignRight), "下侧")
        painter.end()


class PeriodicDriftPreviewWidget(QWidget):
    """Compact `238×46` drift factor polyline card for `PeriodicDialog`."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("periodicDriftPreview")
        self.setFixedSize(238, 46)
        self._factors: tuple[float, ...] = (1.0, 1.0)

    def update_drift(
        self,
        kind: str | None,
        *,
        repeats: int,
        amount: float,
        period: float = 4.0,
        phase: float = 0.0,
        seed: int = 0,
    ) -> None:
        count = max(2, min(60, repeats))
        if kind == "linear":
            vals = tuple(1.0 + amount * k for k in range(count))
        elif kind == "sine":
            per = max(period, 1e-4)
            vals = tuple(1.0 + amount * math.sin(2.0 * math.pi * k / per + phase) for k in range(count))
        elif kind == "random":
            rng = random.Random(seed)
            vals = tuple(1.0 + amount * rng.uniform(-1.0, 1.0) for _ in range(count))
        else:
            vals = (1.0, 1.0)
        self._factors = vals
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(tokens.soft))
        painter.drawRoundedRect(QRectF(self.rect()), 6.0, 6.0)
        plot = QRectF(12.0, 9.0, self.width() - 24.0, self.height() - 18.0)
        lo = min(self._factors)
        hi = max(self._factors)
        span = hi - lo
        pts: list[QPointF] = []
        denom = max(len(self._factors) - 1, 1)
        for idx, val in enumerate(self._factors):
            px = plot.left() + (idx / denom) * plot.width()
            norm = 0.5 if span < 1e-9 else (val - lo) / span
            py = plot.bottom() - norm * plot.height()
            pts.append(QPointF(px, py))
        path = QPainterPath(pts[0])
        for pt in pts[1:]:
            path.lineTo(pt)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(tokens.accent), 2.0))
        painter.drawPath(path)
        painter.end()


def _sample_grid(x0: float, x1: float) -> list[float]:
    return [x0 + (idx / 60.0) * (x1 - x0) for idx in range(61)]


def _uniform_curve(bounds: tuple[float, float]) -> tuple[float, float, list[float]] | None:
    lo, hi = bounds
    if hi <= lo:
        return None
    pad = 0.15 * (hi - lo)
    x0, x1 = lo - pad, hi + pad
    return x0, x1, [1.0 if lo <= x <= hi else 0.02 for x in _sample_grid(x0, x1)]


def _gaussian_curve(params: tuple[float, ...]) -> tuple[float, float, list[float]] | None:
    if len(params) < 2:
        return None
    mu, sigma = params[0], params[1]
    if sigma <= 0.0 or not math.isfinite(sigma):
        return None
    x0, x1 = mu - 3.5 * sigma, mu + 3.5 * sigma
    return x0, x1, [math.exp(-0.5 * ((x - mu) / sigma) ** 2) for x in _sample_grid(x0, x1)]


def _lognormal_curve(params: tuple[float, ...]) -> tuple[float, float, list[float]] | None:
    if len(params) < 2:
        return None
    mu, sigma = params[0], params[1]
    if sigma <= 0.0 or sigma > 8.0 or abs(mu) > 20.0:
        return None
    x0 = max(1e-6, math.exp(mu - 2.6 * sigma))
    x1 = math.exp(mu + 2.6 * sigma)
    if x1 <= x0:
        return None
    ys = [(1.0 / x) * math.exp(-0.5 * ((math.log(x) - mu) / sigma) ** 2) for x in _sample_grid(x0, x1)]
    return x0, x1, ys


def _soft_range_point(x: float, lo: float, hi: float, sigma: float) -> float:
    if lo <= x <= hi:
        return 1.0
    delta = (lo - x) if x < lo else (x - hi)
    return math.exp(-0.5 * (delta / sigma) ** 2)


def _soft_range_curve(params: tuple[float, ...]) -> tuple[float, float, list[float]] | None:
    if len(params) < 3:
        return None
    lo, hi, sigma = params[0], params[1], params[2]
    if sigma <= 0.0 or hi < lo:
        return None
    span = max(hi - lo, sigma)
    x0 = lo - 2.5 * sigma - 0.1 * span
    x1 = hi + 2.5 * sigma + 0.1 * span
    return x0, x1, [_soft_range_point(x, lo, hi, sigma) for x in _sample_grid(x0, x1)]


def _prior_domain_and_curve(
    kind: str,
    params: tuple[float, ...],
    bounds: tuple[float, float],
) -> tuple[float, float, list[float]] | None:
    if kind == "uniform":
        return _uniform_curve(bounds)
    if kind == "normal":
        return _gaussian_curve(params)
    if kind == "lognormal":
        return _lognormal_curve(params)
    if kind == "soft_range":
        return _soft_range_curve(params)
    return None


class PriorPdfPreviewWidget(QWidget):
    """Live `133px` probability density preview card for `PriorDialog`."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("priorPdfPreview")
        self.setFixedHeight(130)
        self._kind = "uniform"
        self._params: tuple[float, ...] = ()
        self._bounds = (0.2, 10.0)

    def set_distribution(self, kind: str, params: tuple[float, ...], bounds: tuple[float, float]) -> None:
        self._kind = kind
        self._params = params
        self._bounds = bounds
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(tokens.soft))
        painter.drawRoundedRect(QRectF(self.rect()), 8.0, 8.0)

        sampled = _prior_domain_and_curve(self._kind, self._params, self._bounds)
        if sampled is None:
            paint_studio_icon(
                painter,
                QRectF(self.width() / 2.0 - 15.0, 26.0, 30.0, 30.0),
                "bell",
                tokens.mute,
                stroke_width=1.85,
            )
            font = QFont(self.font())
            font.setPixelSize(14)
            font.setWeight(QFont.Weight.Medium)
            painter.setFont(font)
            painter.setPen(QColor(tokens.mute))
            painter.drawText(
                QRect(16, 70, self.width() - 32, 24), int(Qt.AlignmentFlag.AlignCenter), "修正参数后可查看先验分布"
            )
            painter.end()
            return

        x0, x1, ys = sampled
        plot = QRectF(28.0, 16.0, max(40.0, self.width() - 56.0), self.height() - 46.0)
        ymax = max(max(ys), 1e-6)
        pts = [
            QPointF(plot.left() + (i / 60.0) * plot.width(), plot.bottom() - (y / ymax) * plot.height())
            for i, y in enumerate(ys)
        ]
        _draw_shaded_polyline(painter, pts, plot.bottom(), tokens.accent)

        painter.setPen(QPen(QColor(tokens.accent), 1.0, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(plot.center().x(), plot.top()), QPointF(plot.center().x(), plot.bottom()))

        mono = QFont("Menlo")
        mono.setPixelSize(12)
        painter.setFont(mono)
        painter.setPen(QColor(tokens.mute))
        for step in range(5):
            frac = step / 4.0
            tx = round(plot.left() + frac * plot.width())
            val = x0 + frac * (x1 - x0)
            painter.drawText(
                QRect(tx - 34, round(plot.bottom() + 8), 68, 18), int(Qt.AlignmentFlag.AlignCenter), f"{val:.2f}"
            )
        painter.end()
