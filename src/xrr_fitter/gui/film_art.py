"""Resolution-independent isometric film art, brand mark, and callout schematics."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)
from PySide6.QtWidgets import QSizePolicy, QWidget

from xrr_fitter.gui import theme

SUBSTRATE_PALETTE = ("#657F96", "#91A7B9", "#425D75", "#ACC0CE")
LAYER_PALETTES = (
    ("#168986", "#21ADAB", "#076C76", "#7DE2D2"),
    ("#679FC7", "#87BAD9", "#477AA6", "#C0DDF3"),
)
CALLOUT_ROLES = ("accent", "blue", "mute")


def _draw_slab(
    painter: QPainter,
    y: float,
    palette: tuple[str, str, str, str],
    depth: float,
    *,
    top_sheen: bool = False,
) -> None:
    """Draw one shaded isometric slab matching the XRR Studio vector gradients."""
    left_a, mid, dark, light = palette
    left_grad = QLinearGradient(-80.0, y, 0.0, y)
    left_grad.setColorAt(0.0, QColor(left_a))
    left_grad.setColorAt(1.0, QColor(mid))
    left_edge = QColor(dark)
    left_edge.setAlpha(140)
    painter.setPen(QPen(left_edge, 0.6))
    painter.setBrush(left_grad)
    painter.drawPolygon(
        QPolygonF([QPointF(-80, y), QPointF(0, y + 25), QPointF(0, y + 25 + depth), QPointF(-80, y + depth)])
    )

    right_grad = QLinearGradient(0.0, y, 80.0, y)
    right_grad.setColorAt(0.0, QColor(dark))
    right_grad.setColorAt(1.0, QColor(left_a))
    right_edge = QColor(dark)
    right_edge.setAlpha(128)
    painter.setPen(QPen(right_edge, 0.6))
    painter.setBrush(right_grad)
    painter.drawPolygon(
        QPolygonF([QPointF(80, y), QPointF(0, y + 25), QPointF(0, y + 25 + depth), QPointF(80, y + depth)])
    )

    top_grad = QLinearGradient(-60.0, y - 16.0, 40.0, y + 27.0)
    top_grad.setColorAt(0.0, QColor(light))
    top_grad.setColorAt(0.5, QColor(mid))
    top_grad.setColorAt(1.0, QColor(light))
    top_edge = QColor(light)
    top_edge.setAlpha(245)
    painter.setPen(QPen(top_edge, 0.8))
    painter.setBrush(top_grad)
    painter.drawPolygon(QPolygonF([QPointF(0, y - 25), QPointF(80, y), QPointF(0, y + 25), QPointF(-80, y)]))

    painter.setPen(QPen(QColor(240, 255, 253, 189), 0.85))
    painter.drawPolyline(QPolygonF([QPointF(-80, y), QPointF(0, y + 25), QPointF(80, y)]))
    painter.setPen(QPen(QColor(255, 255, 255, 97), 0.8))
    painter.drawLine(QPointF(0, y + 25), QPointF(0, y + 25 + depth))
    if top_sheen:
        painter.setPen(QPen(QColor(255, 255, 255, 56), 0.6))
        for step in range(1, 8):
            dx = -80.0 + step * 10.0
            dy = step * 3.125
            painter.drawLine(QPointF(dx, dy), QPointF(dx + 80.0, dy - 25.0))


def _draw_beam(painter: QPainter, origin: QPointF, scale: float, *, warm_light: bool = False) -> None:
    """Draw the incident and specular reflected X-ray beam with theta arcs."""
    cx, cy = origin.x(), origin.y()
    span_x = 109.0 * scale
    span_y = 49.0 * scale
    normal_h = 54.0 * scale
    horiz = 92.0 * scale
    dash_pen = QPen(QColor("#A6DAEB" if not warm_light else "#718695"), 1.0, Qt.PenStyle.DashLine)
    dash_pen.setDashPattern([5.0, 5.0])
    painter.setPen(dash_pen)
    painter.drawLine(QPointF(cx, cy - normal_h), QPointF(cx, cy))
    painter.drawLine(QPointF(cx - horiz, cy), QPointF(cx + horiz, cy))

    ray = QPolygonF([QPointF(cx - span_x, cy - span_y), QPointF(cx, cy), QPointF(cx + span_x, cy - span_y)])
    beam_hex = "#FFDE96" if not warm_light else "#E47836"
    passes = (
        ((24, 9), (13, 18), (7, 38), (3.8, 140), (2.3, 255)) if not warm_light else ((7, 26), (3.2, 110), (1.8, 255))
    )
    for width, alpha in passes:
        col = QColor(beam_hex)
        col.setAlpha(alpha)
        pen = QPen(col, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.drawPolyline(ray)

    halo = QRadialGradient(origin, 19.5 * scale)
    halo.setColorAt(0.0, QColor(255, 246, 188, 153 if not warm_light else 110))
    halo.setColorAt(1.0, QColor(255, 246, 188, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(halo)
    painter.drawEllipse(origin, 19.5 * scale, 19.5 * scale)
    painter.setBrush(QColor("#FFFEF3" if not warm_light else "#FFFFFF"))
    painter.drawEllipse(origin, max(2.2, 1.85 * scale), max(2.2, 1.85 * scale))

    arc_r = 27.5 * scale
    arc_color = QColor("#FFF1CA" if not warm_light else "#A15312")
    painter.setPen(QPen(arc_color, 1.4))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    arc_rect = QRectF(cx - arc_r, cy - arc_r, arc_r * 2.0, arc_r * 2.0)
    painter.drawArc(arc_rect, 0, 24 * 16)
    painter.drawArc(arc_rect, 156 * 16, 24 * 16)

    if scale >= 1.8:
        font = QFont(painter.font())
        font.setPixelSize(max(13, round(7.2 * scale)))
        font.setWeight(QFont.Weight.Medium)
        painter.setFont(font)
        painter.setPen(arc_color)
        painter.drawText(QPointF(cx - arc_r - 22.0, cy - 11.0), "θ")
        painter.drawText(QPointF(cx + arc_r + 11.0, cy - 11.0), "θ")


def draw_stack(
    painter: QPainter,
    center: QPointF,
    scale: float,
    count: int,
    *,
    expanded: bool,
    step_y: float | None = None,
) -> None:
    """Draw a schematic isometric layer stack; numeric tables hold physical thicknesses."""
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(center)
    painter.scale(scale, scale)
    layers = max(1, min(count, 4))
    gap = step_y if step_y is not None else (14.6 if expanded else 11.0)
    _draw_slab(painter, layers * gap, SUBSTRATE_PALETTE, 14.0)
    for index in reversed(range(layers)):
        _draw_slab(painter, index * gap, LAYER_PALETTES[index % 2], 8.0, top_sheen=(index == 0))
    painter.restore()
    if expanded:
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        _draw_beam(painter, center, scale)
        painter.restore()


def _left_rounded_path(rect: QRectF, radius: float) -> QPainterPath:
    """Build a card path rounded only on the left corners for flush welcome hero panes."""
    path = QPainterPath()
    x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
    d = radius * 2.0
    path.moveTo(x + w, y)
    path.lineTo(x + radius, y)
    path.arcTo(x, y, d, d, 90.0, 90.0)
    path.lineTo(x, y + h - radius)
    path.arcTo(x, y + h - d, d, d, 180.0, 90.0)
    path.lineTo(x + w, y + h)
    path.closeSubpath()
    return path


class StudioMark(QWidget):
    """Exact 3-slab isometric brand mark with specular amber X-ray beam."""

    def __init__(self, *, size: int = 36, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("studioBrandMark")
        self.setFixedSize(size, size)
        self.setAccessibleName("XRR Fitter")

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        dark = theme.is_dark_palette(self.palette())
        scale = min(self.width(), self.height()) / 36.0
        painter.translate(2.0 * scale, 3.0 * scale)
        painter.scale(scale, scale)
        slabs = (
            ("#086E73" if dark else "#145762", [(0, 22), (16, 14), (32, 22), (16, 30)]),
            ("#10968B", [(0, 16), (16, 8), (32, 16), (16, 24)]),
            ("#39C1AE", [(0, 10), (16, 2), (32, 10), (16, 18)]),
        )
        painter.setPen(Qt.PenStyle.NoPen)
        for color, pts in slabs:
            painter.setBrush(QColor(color))
            painter.drawPolygon(QPolygonF([QPointF(px, py) for px, py in pts]))
        beam = QPen(QColor("#F4AA57"), 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(beam)
        painter.drawPolyline(QPolygonF([QPointF(6, 4), QPointF(16, 11), QPointF(31, 0)]))
        _ = tokens
        painter.end()


class FilmIllustration(QWidget):
    """Isometric layered film diagram in hero, inspector, or structure visual modes."""

    def __init__(self, *, hero: bool = False, mode: str | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.mode = mode if mode is not None else ("hero" if hero else "inspector")
        self.hero = self.mode == "hero"
        self.count = 4
        self.callouts: tuple[str, ...] = ()
        self.summary_text = ""
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(105)
        self.setAccessibleName("反射光路和薄膜层序示意图" if self.hero else "薄膜层序示意图")

    def set_callouts(self, callouts: tuple[str, ...]) -> None:
        """Update right-side leader-line material callouts for inspector mode."""
        self.callouts = tuple(callouts[:3])
        self.update()

    def set_summary(self, text: str) -> None:
        """Update bottom summary caption for structure mode."""
        self.summary_text = text
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect())
        if self.mode == "hero":
            self._paint_hero(painter, rect)
        elif self.mode == "structure":
            self._paint_structure(painter, rect)
        else:
            self._paint_inspector(painter, rect)
        painter.end()

    def _paint_hero(self, painter: QPainter, rect: QRectF) -> None:
        clip = _left_rounded_path(rect, 20.0)
        painter.setClipPath(clip)
        bg = QLinearGradient(rect.left(), rect.top() + 30.0, rect.right(), rect.bottom())
        bg.setColorAt(0.0, QColor("#0B2133"))
        bg.setColorAt(0.5, QColor("#103649"))
        bg.setColorAt(1.0, QColor("#0B2335"))
        painter.fillRect(rect, bg)

        glow_center = QPointF(rect.width() * 0.42, rect.height() * 0.51)
        glow = QRadialGradient(glow_center, rect.width() * 0.56)
        glow.setColorAt(0.0, QColor(30, 170, 172, 49))
        glow.setColorAt(1.0, QColor(30, 170, 172, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(glow_center, rect.width() * 0.56, rect.width() * 0.56)

        self._draw_mesh(painter, rect, QColor(181, 250, 247, 20), step=25, width=0.9)
        self._draw_reticles(painter, rect)

        scale = min(rect.width() / 214.0, rect.height() / 245.0)
        center = QPointF(rect.width() * 0.50, rect.height() * 0.512)
        draw_stack(painter, center, scale, self.count, expanded=True, step_y=14.6)

        self._draw_hero_text(painter, rect)

    def _draw_reticles(self, painter: QPainter, rect: QRectF) -> None:
        painter.setPen(QPen(QColor("#69909B"), 1.1))
        for cx, cy in (
            (33.0, 35.0),
            (33.0, rect.height() - 37.0),
            (rect.width() - 34.0, 35.0),
            (rect.width() - 34.0, rect.height() - 37.0),
        ):
            painter.drawLine(QPointF(cx - 4.0, cy), QPointF(cx + 4.0, cy))
            painter.drawLine(QPointF(cx, cy - 4.0), QPointF(cx, cy + 4.0))

    def _draw_hero_text(self, painter: QPainter, rect: QRectF) -> None:
        left = rect.width() * 0.10
        title_font = QFont("Avenir Next")
        title_font.setPixelSize(max(28, round(rect.height() * 0.067)))
        title_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(title_font)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(QPointF(left, rect.height() * 0.173), "XRR Fitter")

        sub_font = QFont(self.font())
        sub_font.setPixelSize(max(15, round(rect.height() * 0.033)))
        sub_font.setWeight(QFont.Weight.Medium)
        painter.setFont(sub_font)
        painter.setPen(QColor("#B2D9DF"))
        painter.drawText(QPointF(left + 3.0, rect.height() * 0.238), "X 射线反射率分析")

        foot_font = QFont("Avenir Next")
        foot_font.setPixelSize(12)
        foot_font.setWeight(QFont.Weight.Medium)
        foot_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2.0)
        painter.setFont(foot_font)
        painter.setPen(QColor("#A2C8D4"))
        painter.drawText(QPointF(left, rect.height() - 33.0), "X-RAY REFLECTOMETRY")

    def _paint_inspector(self, painter: QPainter, rect: QRectF) -> None:
        tokens = theme.palette_tokens(self.palette())
        card = rect.adjusted(0.5, 0.5, -0.5, -0.5)
        clip = QPainterPath()
        clip.addRoundedRect(card, 10.0, 10.0)
        painter.setClipPath(clip)
        painter.fillRect(card, QColor(tokens.soft))

        dot_color = QColor(tokens.subtle)
        dot_color.setAlpha(56)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(dot_color)
        for x in range(12, int(rect.width()), 20):
            for y in range(14, int(rect.height()), 20):
                painter.drawEllipse(QPointF(float(x), float(y)), 1.0, 1.0)

        has_labels = bool(self.callouts)
        scale = min(rect.width() / (298.0 if has_labels else 200.0), rect.height() / 150.0)
        cx = rect.width() * (0.337 if has_labels else 0.50)
        cy = rect.height() * 0.33
        draw_stack(painter, QPointF(cx, cy), scale, self.count, expanded=False, step_y=11.0)
        if has_labels:
            self._draw_callouts(painter, rect, tokens)

        painter.setClipping(False)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(tokens.stroke), 1.0))
        painter.drawRoundedRect(card, 10.0, 10.0)

    def _draw_callouts(self, painter: QPainter, rect: QRectF, tokens: theme.ThemeTokens) -> None:
        font = QFont(self.font())
        font.setPixelSize(13)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        anchors = (
            (rect.width() * 0.565, rect.height() * 0.35, rect.height() * 0.273),
            (rect.width() * 0.533, rect.height() * 0.487, rect.height() * 0.481),
            (rect.width() * 0.50, rect.height() * 0.623, rect.height() * 0.688),
        )
        elbow_x = rect.width() * 0.647
        bend_x = rect.width() * 0.683
        end_x = rect.width() * 0.722
        text_x = rect.width() * 0.748
        for idx, text in enumerate(self.callouts[:3]):
            ax, ay, ty = anchors[idx]
            painter.setPen(QPen(QColor(tokens.subtle), 0.95))
            painter.drawPolyline(
                QPolygonF([QPointF(ax, ay), QPointF(elbow_x, ay), QPointF(bend_x, ty), QPointF(end_x, ty)])
            )
            ring = QColor(getattr(tokens, CALLOUT_ROLES[idx]))
            painter.setBrush(QColor(tokens.base))
            painter.setPen(QPen(ring, 1.4))
            painter.drawEllipse(QPointF(ax, ay), 2.5, 2.5)
            painter.setPen(QColor(tokens.body))
            painter.drawText(
                QRectF(text_x, ty - 10.0, rect.width() - text_x - 6.0, 20.0),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                text,
            )

    def _paint_structure(self, painter: QPainter, rect: QRectF) -> None:
        tokens = theme.palette_tokens(self.palette())
        dark = theme.is_dark_palette(self.palette())
        card = rect.adjusted(0.5, 0.5, -0.5, -0.5)
        clip = QPainterPath()
        clip.addRoundedRect(card, 10.0, 10.0)
        painter.setClipPath(clip)
        if dark:
            painter.fillRect(card, QColor("#1C2C3C"))
        else:
            grad = QLinearGradient(card.topLeft(), card.bottomRight())
            grad.setColorAt(0.0, QColor("#F4F9FD"))
            grad.setColorAt(1.0, QColor("#E3F0F1"))
            painter.fillRect(card, grad)

        mesh = QColor(tokens.mute)
        mesh.setAlpha(26)
        self._draw_mesh(painter, rect, mesh, step=23, width=0.7)

        scale = min(rect.width() / 205.0, rect.height() / 220.0)
        center = QPointF(rect.width() * 0.50, rect.height() * 0.31)
        draw_stack(painter, center, scale, self.count, expanded=False, step_y=17.5)
        _draw_beam(painter, center, scale * 0.92, warm_light=not dark)

        if self.summary_text:
            font = QFont(self.font())
            font.setPixelSize(12)
            font.setWeight(QFont.Weight.Medium)
            painter.setFont(font)
            painter.setPen(QColor(tokens.mute))
            painter.drawText(
                QRectF(14.0, rect.height() - 34.0, rect.width() - 28.0, 22.0),
                int(Qt.AlignmentFlag.AlignCenter),
                self.summary_text,
            )

        painter.setClipping(False)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(tokens.stroke), 1.0))
        painter.drawRoundedRect(card, 10.0, 10.0)

    def _draw_mesh(self, painter: QPainter, rect: QRectF, color: QColor, *, step: int, width: float) -> None:
        painter.setPen(QPen(color, width))
        w, h = int(rect.width()), int(rect.height())
        for dy in range(-w, h + w, step):
            painter.drawLine(QPointF(0.0, float(dy)), QPointF(float(w), float(dy) + 0.312 * w))
            painter.drawLine(QPointF(0.0, float(dy)), QPointF(float(w), float(dy) - 0.312 * w))
