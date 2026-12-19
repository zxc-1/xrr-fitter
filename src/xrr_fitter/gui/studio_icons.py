"""Theme-reactive 24x24 vector icon engine extracted from XRR Studio design sources."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QCoreApplication, QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtGui import (
    QColor,
    QIcon,
    QIconEngine,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QPixmap,
    QPolygonF,
)
from PySide6.QtWidgets import QApplication, QStyleOption

from xrr_fitter.gui import theme

IconPainter = Callable[[QPainter, QColor], None]
CANONICAL_GRID = 24.0


def _pen(color: QColor, width: float = 1.9) -> QPen:
    pen = QPen(color, width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen


def _resolve_role_color(role: str, palette: QPalette | None = None) -> QColor:
    active_palette = palette
    if active_palette is None:
        app = QApplication.instance()
        active_palette = app.palette() if app is not None else theme.light_palette()
    tokens = theme.palette_tokens(active_palette)
    raw = getattr(tokens, role, role)
    return theme.token_colour(str(raw))


def _icon_folder(p: QPainter, _c: QColor) -> None:
    path = QPainterPath()
    path.moveTo(2.5, 7.0)
    path.quadTo(2.5, 4.5, 5.0, 4.5)
    path.lineTo(9.5, 4.5)
    path.lineTo(11.5, 7.2)
    path.lineTo(19.0, 7.2)
    path.quadTo(21.5, 7.2, 21.5, 9.5)
    path.lineTo(21.5, 18.0)
    path.quadTo(21.5, 20.0, 19.2, 20.0)
    path.lineTo(4.8, 20.0)
    path.quadTo(2.5, 20.0, 2.5, 18.0)
    path.closeSubpath()
    p.drawPath(path)
    p.drawLine(QPointF(3.0, 11.0), QPointF(21.0, 11.0))


def _icon_chev(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(6.0, 9.0), QPointF(12.0, 15.0), QPointF(18.0, 9.0)]))


def _icon_up(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(6.0, 15.0), QPointF(12.0, 9.0), QPointF(18.0, 15.0)]))


def _icon_right(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(9.0, 6.0), QPointF(15.0, 12.0), QPointF(9.0, 18.0)]))


def _icon_left(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(15.0, 6.0), QPointF(9.0, 12.0), QPointF(15.0, 18.0)]))


def _icon_arrow(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(4.0, 12.0), QPointF(20.0, 12.0))
    p.drawPolyline(QPolygonF([QPointF(14.0, 6.0), QPointF(20.0, 12.0), QPointF(14.0, 18.0)]))


def _icon_ok(p: QPainter, _c: QColor) -> None:
    p.drawEllipse(QPointF(12.0, 12.0), 9.0, 9.0)
    p.drawPolyline(QPolygonF([QPointF(8.0, 12.2), QPointF(11.0, 15.2), QPointF(16.2, 9.2)]))


def _icon_check(p: QPainter, c: QColor) -> None:
    p.setPen(_pen(c, 2.25))
    p.drawPolyline(QPolygonF([QPointF(4.8, 12.2), QPointF(9.8, 17.2), QPointF(19.5, 6.5)]))


def _icon_back(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(9.0, 3.5), QPointF(4.0, 8.5), QPointF(9.0, 13.5)]))
    path = QPainterPath()
    path.moveTo(4.5, 8.5)
    path.lineTo(14.5, 8.5)
    path.arcTo(QRectF(8.5, 8.5, 11.5, 11.5), 90.0, -180.0)
    path.lineTo(11.5, 20.0)
    p.drawPath(path)


def _icon_redo(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(15.0, 3.5), QPointF(20.0, 8.5), QPointF(15.0, 13.5)]))
    path = QPainterPath()
    path.moveTo(19.5, 8.5)
    path.lineTo(9.5, 8.5)
    path.arcTo(QRectF(4.0, 8.5, 11.5, 11.5), 90.0, 180.0)
    path.lineTo(12.5, 20.0)
    p.drawPath(path)


def _icon_save(p: QPainter, _c: QColor) -> None:
    outline = QPolygonF(
        [QPointF(4.0, 3.5), QPointF(16.8, 3.5), QPointF(20.5, 7.2), QPointF(20.5, 20.5), QPointF(3.5, 20.5)]
    )
    p.drawPolygon(outline)
    p.drawRect(QRectF(8.0, 3.5, 7.5, 5.5))
    p.drawRect(QRectF(7.0, 13.0, 10.0, 7.5))


def _icon_help(p: QPainter, c: QColor) -> None:
    p.drawEllipse(QPointF(12.0, 12.0), 9.2, 9.2)
    path = QPainterPath()
    path.moveTo(9.3, 9.2)
    path.cubicTo(9.3, 6.8, 14.8, 6.8, 14.8, 9.5)
    path.cubicTo(14.8, 11.5, 12.0, 11.8, 12.0, 13.8)
    p.drawPath(path)
    p.setBrush(c)
    p.drawEllipse(QPointF(12.0, 17.2), 0.7, 0.7)
    p.setBrush(Qt.BrushStyle.NoBrush)


def _icon_moon(p: QPainter, _c: QColor) -> None:
    outer = QPainterPath()
    outer.addEllipse(QRectF(3.5, 3.5, 17.0, 17.0))
    cut = QPainterPath()
    cut.addEllipse(QRectF(9.2, 1.5, 14.5, 14.5))
    p.drawPath(outer.subtracted(cut))


def _icon_sun(p: QPainter, _c: QColor) -> None:
    p.drawEllipse(QPointF(12.0, 12.0), 4.6, 4.6)
    rays = (
        (12.0, 2.2, 12.0, 4.6),
        (12.0, 19.4, 12.0, 21.8),
        (2.2, 12.0, 4.6, 12.0),
        (19.4, 12.0, 21.8, 12.0),
        (5.1, 5.1, 6.8, 6.8),
        (17.2, 17.2, 18.9, 18.9),
        (5.1, 18.9, 6.8, 17.2),
        (17.2, 6.8, 18.9, 5.1),
    )
    for x1, y1, x2, y2 in rays:
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))


def _icon_down(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(12.0, 3.5), QPointF(12.0, 15.0))
    p.drawPolyline(QPolygonF([QPointF(7.2, 10.2), QPointF(12.0, 15.2), QPointF(16.8, 10.2)]))
    tray = QPainterPath()
    tray.moveTo(3.5, 15.2)
    tray.lineTo(3.5, 18.5)
    tray.quadTo(3.5, 20.5, 5.5, 20.5)
    tray.lineTo(18.5, 20.5)
    tray.quadTo(20.5, 20.5, 20.5, 18.5)
    tray.lineTo(20.5, 15.2)
    p.drawPath(tray)


def _icon_upload(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(12.0, 15.0), QPointF(12.0, 4.0))
    p.drawPolyline(QPolygonF([QPointF(7.2, 8.8), QPointF(12.0, 3.8), QPointF(16.8, 8.8)]))
    tray = QPainterPath()
    tray.moveTo(3.5, 15.2)
    tray.lineTo(3.5, 18.5)
    tray.quadTo(3.5, 20.5, 5.5, 20.5)
    tray.lineTo(18.5, 20.5)
    tray.quadTo(20.5, 20.5, 20.5, 18.5)
    tray.lineTo(20.5, 15.2)
    p.drawPath(tray)


def _icon_play(p: QPainter, c: QColor) -> None:
    p.setBrush(c)
    p.drawPolygon(QPolygonF([QPointF(6.5, 4.5), QPointF(19.0, 12.0), QPointF(6.5, 19.5)]))
    p.setBrush(Qt.BrushStyle.NoBrush)


def _icon_pause(p: QPainter, c: QColor) -> None:
    p.setPen(_pen(c, 2.3))
    p.drawLine(QPointF(8.2, 5.0), QPointF(8.2, 19.0))
    p.drawLine(QPointF(15.8, 5.0), QPointF(15.8, 19.0))


def _icon_stop(p: QPainter, _c: QColor) -> None:
    p.drawRoundedRect(QRectF(5.5, 5.5, 13.0, 13.0), 2.0, 2.0)


def _icon_plus(p: QPainter, c: QColor) -> None:
    p.setPen(_pen(c, 2.2))
    p.drawLine(QPointF(5.0, 12.0), QPointF(19.0, 12.0))
    p.drawLine(QPointF(12.0, 5.0), QPointF(12.0, 19.0))


def _icon_close(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(6.0, 6.0), QPointF(18.0, 18.0))
    p.drawLine(QPointF(18.0, 6.0), QPointF(6.0, 18.0))


def _icon_database(p: QPainter, _c: QColor) -> None:
    p.drawEllipse(QRectF(4.0, 3.2, 16.0, 5.6))
    p.drawLine(QPointF(4.0, 6.0), QPointF(4.0, 18.0))
    p.drawLine(QPointF(20.0, 6.0), QPointF(20.0, 18.0))
    mid = QPainterPath()
    mid.arcMoveTo(QRectF(4.0, 9.2, 16.0, 5.6), 180.0)
    mid.arcTo(QRectF(4.0, 9.2, 16.0, 5.6), 180.0, 180.0)
    p.drawPath(mid)
    bot = QPainterPath()
    bot.arcMoveTo(QRectF(4.0, 15.2, 16.0, 5.6), 180.0)
    bot.arcTo(QRectF(4.0, 15.2, 16.0, 5.6), 180.0, 180.0)
    p.drawPath(bot)


def _icon_stack(p: QPainter, _c: QColor) -> None:
    p.drawPolygon(QPolygonF([QPointF(2.5, 7.2), QPointF(12.0, 2.5), QPointF(21.5, 7.2), QPointF(12.0, 11.9)]))
    p.drawPolyline(QPolygonF([QPointF(2.5, 12.2), QPointF(12.0, 16.9), QPointF(21.5, 12.2)]))
    p.drawPolyline(QPolygonF([QPointF(2.5, 17.0), QPointF(12.0, 21.5), QPointF(21.5, 17.0)]))


def _icon_setting(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(3.0, 7.0), QPointF(8.0, 7.0))
    p.drawLine(QPointF(12.4, 7.0), QPointF(21.0, 7.0))
    p.drawEllipse(QPointF(10.2, 7.0), 2.2, 2.2)
    p.drawLine(QPointF(3.0, 17.0), QPointF(12.6, 17.0))
    p.drawLine(QPointF(17.0, 17.0), QPointF(21.0, 17.0))
    p.drawEllipse(QPointF(14.8, 17.0), 2.2, 2.2)


def _icon_activity(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(
        QPolygonF(
            [
                QPointF(2.2, 12.0),
                QPointF(7.0, 12.0),
                QPointF(10.0, 4.2),
                QPointF(14.0, 19.8),
                QPointF(17.0, 12.0),
                QPointF(21.8, 12.0),
            ]
        )
    )


def _icon_chart(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(3.5, 4.0), QPointF(3.5, 20.0), QPointF(20.8, 20.0)]))
    p.drawPolyline(QPolygonF([QPointF(6.5, 15.2), QPointF(11.2, 9.2), QPointF(15.0, 12.2), QPointF(20.5, 5.2)]))


def _icon_bell(p: QPainter, _c: QColor) -> None:
    curve = QPainterPath()
    curve.moveTo(2.2, 19.0)
    curve.cubicTo(8.5, 19.0, 7.2, 4.2, 12.0, 4.2)
    curve.cubicTo(16.8, 4.2, 15.5, 19.0, 21.8, 19.0)
    p.drawPath(curve)
    for y1, y2 in ((8.2, 10.2), (12.6, 14.6), (17.0, 19.0)):
        p.drawLine(QPointF(12.0, y1), QPointF(12.0, y2))


def _icon_shield(p: QPainter, _c: QColor) -> None:
    shield = QPainterPath()
    shield.moveTo(12.0, 2.5)
    shield.lineTo(4.2, 5.4)
    shield.lineTo(4.2, 11.2)
    shield.quadTo(4.2, 17.8, 12.0, 21.5)
    shield.quadTo(19.8, 17.8, 19.8, 11.2)
    shield.lineTo(19.8, 5.4)
    shield.closeSubpath()
    p.drawPath(shield)
    p.drawPolyline(QPolygonF([QPointF(8.2, 12.0), QPointF(11.0, 14.8), QPointF(15.8, 9.2)]))


def _icon_shield_warn(p: QPainter, c: QColor) -> None:
    shield = QPainterPath()
    shield.moveTo(12.0, 2.5)
    shield.lineTo(4.2, 5.4)
    shield.lineTo(4.2, 11.2)
    shield.quadTo(4.2, 17.8, 12.0, 21.5)
    shield.quadTo(19.8, 17.8, 19.8, 11.2)
    shield.lineTo(19.8, 5.4)
    shield.closeSubpath()
    p.drawPath(shield)
    p.drawLine(QPointF(12.0, 8.2), QPointF(12.0, 13.4))
    p.setBrush(c)
    p.drawEllipse(QPointF(12.0, 16.6), 0.8, 0.8)
    p.setBrush(Qt.BrushStyle.NoBrush)


def _icon_aim(p: QPainter, _c: QColor) -> None:
    p.drawEllipse(QPointF(12.0, 12.0), 6.2, 6.2)
    for x1, y1, x2, y2 in (
        (12.0, 2.4, 12.0, 6.2),
        (12.0, 17.8, 12.0, 21.6),
        (2.4, 12.0, 6.2, 12.0),
        (17.8, 12.0, 21.6, 12.0),
    ):
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))


def _icon_move(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(12.0, 3.0), QPointF(12.0, 21.0))
    p.drawLine(QPointF(3.0, 12.0), QPointF(21.0, 12.0))
    p.drawPolyline(QPolygonF([QPointF(9.0, 6.0), QPointF(12.0, 3.0), QPointF(15.0, 6.0)]))
    p.drawPolyline(QPolygonF([QPointF(9.0, 18.0), QPointF(12.0, 21.0), QPointF(15.0, 18.0)]))
    p.drawPolyline(QPolygonF([QPointF(6.0, 9.0), QPointF(3.0, 12.0), QPointF(6.0, 15.0)]))
    p.drawPolyline(QPolygonF([QPointF(18.0, 9.0), QPointF(21.0, 12.0), QPointF(18.0, 15.0)]))


def _icon_zoom(p: QPainter, _c: QColor) -> None:
    p.drawEllipse(QPointF(10.5, 10.5), 6.5, 6.5)
    p.drawLine(QPointF(15.4, 15.4), QPointF(20.6, 20.6))
    p.drawLine(QPointF(8.0, 10.5), QPointF(13.0, 10.5))
    p.drawLine(QPointF(10.5, 8.0), QPointF(10.5, 13.0))


def _icon_range(p: QPainter, _c: QColor) -> None:
    p.drawPolyline(QPolygonF([QPointF(7.0, 4.5), QPointF(4.0, 4.5), QPointF(4.0, 19.5), QPointF(7.0, 19.5)]))
    p.drawPolyline(QPolygonF([QPointF(17.0, 4.5), QPointF(20.0, 4.5), QPointF(20.0, 19.5), QPointF(17.0, 19.5)]))
    p.drawLine(QPointF(8.2, 12.0), QPointF(15.8, 12.0))


def _icon_reset(p: QPainter, _c: QColor) -> None:
    arc = QPainterPath()
    arc.arcMoveTo(QRectF(4.2, 4.2, 15.6, 15.6), 42.0)
    arc.arcTo(QRectF(4.2, 4.2, 15.6, 15.6), 42.0, -305.0)
    p.drawPath(arc)
    p.drawPolyline(QPolygonF([QPointF(14.5, 4.2), QPointF(19.2, 4.6), QPointF(18.8, 9.4)]))


def _icon_box(p: QPainter, _c: QColor) -> None:
    corners = (
        ((9.0, 4.0), (4.0, 4.0), (4.0, 9.0)),
        ((15.0, 4.0), (20.0, 4.0), (20.0, 9.0)),
        ((9.0, 20.0), (4.0, 20.0), (4.0, 15.0)),
        ((15.0, 20.0), (20.0, 20.0), (20.0, 15.0)),
    )
    for (ax, ay), (bx, by), (cx, cy) in corners:
        p.drawPolyline(QPolygonF([QPointF(ax, ay), QPointF(bx, by), QPointF(cx, cy)]))


def _icon_restore(p: QPainter, _c: QColor) -> None:
    corners = (
        ((4.0, 9.0), (9.0, 9.0), (9.0, 4.0)),
        ((20.0, 9.0), (15.0, 9.0), (15.0, 4.0)),
        ((4.0, 15.0), (9.0, 15.0), (9.0, 20.0)),
        ((20.0, 15.0), (15.0, 15.0), (15.0, 20.0)),
    )
    for (ax, ay), (bx, by), (cx, cy) in corners:
        p.drawPolyline(QPolygonF([QPointF(ax, ay), QPointF(bx, by), QPointF(cx, cy)]))


def _icon_eye(p: QPainter, _c: QColor) -> None:
    eye = QPainterPath()
    eye.moveTo(2.2, 12.0)
    eye.cubicTo(6.0, 5.5, 18.0, 5.5, 21.8, 12.0)
    eye.cubicTo(18.0, 18.5, 6.0, 18.5, 2.2, 12.0)
    p.drawPath(eye)
    p.drawEllipse(QPointF(12.0, 12.0), 2.8, 2.8)


def _icon_eye_off(p: QPainter, _c: QColor) -> None:
    _icon_eye(p, _c)
    p.drawLine(QPointF(4.0, 20.0), QPointF(20.0, 4.0))


def _icon_filter(p: QPainter, _c: QColor) -> None:
    p.drawPolygon(
        QPolygonF(
            [
                QPointF(3.5, 4.5),
                QPointF(20.5, 4.5),
                QPointF(14.0, 12.4),
                QPointF(14.0, 19.5),
                QPointF(10.0, 17.5),
                QPointF(10.0, 12.4),
            ]
        )
    )


def _icon_search(p: QPainter, _c: QColor) -> None:
    p.drawEllipse(QPointF(10.8, 10.8), 6.4, 6.4)
    p.drawLine(QPointF(15.6, 15.6), QPointF(20.5, 20.5))


def _icon_more(p: QPainter, c: QColor) -> None:
    p.setBrush(c)
    for x in (6.0, 12.0, 18.0):
        p.drawEllipse(QPointF(x, 12.0), 1.35, 1.35)
    p.setBrush(Qt.BrushStyle.NoBrush)


def _icon_info(p: QPainter, c: QColor) -> None:
    p.drawEllipse(QPointF(12.0, 12.0), 9.0, 9.0)
    p.drawLine(QPointF(12.0, 11.2), QPointF(12.0, 16.5))
    p.setBrush(c)
    p.drawEllipse(QPointF(12.0, 7.6), 0.85, 0.85)
    p.setBrush(Qt.BrushStyle.NoBrush)


def _icon_warn(p: QPainter, c: QColor) -> None:
    p.drawPolygon(QPolygonF([QPointF(12.0, 3.4), QPointF(21.2, 19.6), QPointF(2.8, 19.6)]))
    p.drawLine(QPointF(12.0, 9.4), QPointF(12.0, 14.2))
    p.setBrush(c)
    p.drawEllipse(QPointF(12.0, 17.0), 0.85, 0.85)
    p.setBrush(Qt.BrushStyle.NoBrush)


def _icon_lock(p: QPainter, _c: QColor) -> None:
    p.drawRoundedRect(QRectF(5.0, 10.5, 14.0, 10.0), 2.2, 2.2)
    shackle = QPainterPath()
    shackle.moveTo(8.0, 10.5)
    shackle.lineTo(8.0, 7.5)
    shackle.arcTo(QRectF(8.0, 3.5, 8.0, 8.0), 180.0, -180.0)
    shackle.lineTo(16.0, 10.5)
    p.drawPath(shackle)


def _icon_doc(p: QPainter, _c: QColor) -> None:
    p.drawPolygon(
        QPolygonF([QPointF(5.5, 3.2), QPointF(14.5, 3.2), QPointF(18.8, 7.5), QPointF(18.8, 20.8), QPointF(5.5, 20.8)])
    )
    p.drawPolyline(QPolygonF([QPointF(14.2, 3.4), QPointF(14.2, 7.8), QPointF(18.6, 7.8)]))
    p.drawLine(QPointF(8.8, 12.5), QPointF(15.5, 12.5))
    p.drawLine(QPointF(8.8, 16.2), QPointF(13.8, 16.2))


def _icon_link(p: QPainter, _c: QColor) -> None:
    p.drawRoundedRect(QRectF(3.0, 8.2, 8.6, 7.6), 3.8, 3.8)
    p.drawRoundedRect(QRectF(12.4, 8.2, 8.6, 7.6), 3.8, 3.8)
    p.drawLine(QPointF(8.8, 12.0), QPointF(15.2, 12.0))


def _icon_skip(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(4.0, 12.0), QPointF(16.5, 12.0))
    p.drawPolyline(QPolygonF([QPointF(11.5, 7.0), QPointF(16.8, 12.0), QPointF(11.5, 17.0)]))
    p.drawLine(QPointF(20.0, 6.0), QPointF(20.0, 18.0))


def _icon_trash(p: QPainter, _c: QColor) -> None:
    p.drawLine(QPointF(4.0, 6.5), QPointF(20.0, 6.5))
    p.drawRect(QRectF(9.0, 3.5, 6.0, 3.0))
    p.drawRoundedRect(QRectF(6.2, 6.5, 11.6, 14.0), 1.8, 1.8)
    p.drawLine(QPointF(10.0, 10.5), QPointF(10.0, 16.8))
    p.drawLine(QPointF(14.0, 10.5), QPointF(14.0, 16.8))


def _icon_curve(p: QPainter, _c: QColor) -> None:
    axes = QPainterPath(QPointF(3.0, 3.0))
    axes.lineTo(3.0, 20.0)
    axes.lineTo(21.0, 20.0)
    p.drawPath(axes)
    wave = QPainterPath(QPointF(6.0, 7.0))
    wave.cubicTo(8.0, 4.0, 9.0, 16.0, 12.0, 11.0)
    wave.cubicTo(15.0, 6.0, 15.0, 16.0, 18.0, 15.0)
    wave.lineTo(21.0, 12.0)
    p.drawPath(wave)


def _icon_code(p: QPainter, _c: QColor) -> None:
    left = QPainterPath(QPointF(8.5, 6.5))
    left.lineTo(3.0, 12.0)
    left.lineTo(8.5, 17.5)
    p.drawPath(left)
    right = QPainterPath(QPointF(15.5, 6.5))
    right.lineTo(21.0, 12.0)
    right.lineTo(15.5, 17.5)
    p.drawPath(right)


STUDIO_ICON_PAINTERS: dict[str, IconPainter] = {
    "folder": _icon_folder,
    "chev": _icon_chev,
    "up": _icon_up,
    "right": _icon_right,
    "left": _icon_left,
    "ok": _icon_ok,
    "check": _icon_check,
    "back": _icon_back,
    "redo": _icon_redo,
    "save": _icon_save,
    "help": _icon_help,
    "moon": _icon_moon,
    "sun": _icon_sun,
    "down": _icon_down,
    "upload": _icon_upload,
    "play": _icon_play,
    "pause": _icon_pause,
    "stop": _icon_stop,
    "plus": _icon_plus,
    "close": _icon_close,
    "database": _icon_database,
    "curve": _icon_curve,
    "code": _icon_code,
    "stack": _icon_stack,
    "setting": _icon_setting,
    "activity": _icon_activity,
    "chart": _icon_chart,
    "bell": _icon_bell,
    "shield": _icon_shield,
    "shield_warn": _icon_shield_warn,
    "aim": _icon_aim,
    "move": _icon_move,
    "zoom": _icon_zoom,
    "range": _icon_range,
    "reset": _icon_reset,
    "box": _icon_box,
    "restore": _icon_restore,
    "eye": _icon_eye,
    "eye_off": _icon_eye_off,
    "filter": _icon_filter,
    "search": _icon_search,
    "more": _icon_more,
    "info": _icon_info,
    "warn": _icon_warn,
    "lock": _icon_lock,
    "doc": _icon_doc,
    "link": _icon_link,
    "skip": _icon_skip,
    "trash": _icon_trash,
    "arrow": _icon_arrow,
}

STUDIO_ICON_NAMES = tuple(STUDIO_ICON_PAINTERS)


def paint_studio_icon(
    painter: QPainter,
    rect: QRectF | QRect,
    name: str,
    color: QColor | str,
    *,
    stroke_width: float = 1.9,
) -> None:
    """Paint a named 24x24 studio icon scaled cleanly into `rect`."""
    fn = STUDIO_ICON_PAINTERS[name]
    target = QRectF(rect)
    if target.width() <= 0 or target.height() <= 0:
        return
    resolved = theme.token_colour(color) if isinstance(color, str) else QColor(color)
    side = min(target.width(), target.height())
    dx = target.left() + (target.width() - side) / 2.0
    dy = target.top() + (target.height() - side) / 2.0
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(dx, dy)
    painter.scale(side / CANONICAL_GRID, side / CANONICAL_GRID)
    painter.setPen(_pen(resolved, stroke_width))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    fn(painter, resolved)
    painter.restore()


def studio_pixmap(
    name: str,
    *,
    role: str = "icongray",
    size: int = 20,
    scale: float = 1.0,
    palette: QPalette | None = None,
) -> QPixmap:
    """Render a crisp HiDPI pixmap for a named studio icon."""
    device = max(round(size * scale), 1)
    pixmap = QPixmap(device, device)
    pixmap.fill(Qt.GlobalColor.transparent)
    color = _resolve_role_color(role, palette)
    painter = QPainter(pixmap)
    try:
        paint_studio_icon(painter, QRectF(0.0, 0.0, float(device), float(device)), name, color)
    finally:
        painter.end()
    pixmap.setDevicePixelRatio(scale)
    return pixmap


class StudioIconEngine(QIconEngine):
    """Dynamic icon engine that resolves its token role against the live QApplication palette."""

    def __init__(self, name: str, role: str, size: int) -> None:
        super().__init__()
        self._name = name
        self._role = role
        self._size = size
        self._palette_key: int | None = None
        self._cache: dict[tuple[int, int, float], QPixmap] = {}

    def actualSize(self, size: QSize, _mode: QIcon.Mode, _state: QIcon.State) -> QSize:
        side = min(self._size, size.width(), size.height())
        return QSize(side, side)

    def pixmap(self, size: QSize, mode: QIcon.Mode, state: QIcon.State) -> QPixmap:
        return self.scaledPixmap(size, mode, state, 1.0)

    def scaledPixmap(self, size: QSize, mode: QIcon.Mode, state: QIcon.State, scale: float) -> QPixmap:
        side = self.actualSize(size, mode, state).width()
        if side <= 0:
            return QPixmap()
        palette = QApplication.palette()
        if palette.cacheKey() != self._palette_key:
            self._palette_key = palette.cacheKey()
            self._cache.clear()
        key = (int(mode.value), side, float(scale))
        cached = self._cache.get(key)
        if cached is None:
            cached = self._cache[key] = self._render(side, mode, scale, palette)
        return cached

    def _render(self, side: int, mode: QIcon.Mode, scale: float, palette: QPalette) -> QPixmap:
        base = studio_pixmap(self._name, role=self._role, size=side, scale=scale, palette=palette)
        if mode == QIcon.Mode.Disabled:
            return studio_pixmap(self._name, role="subtle", size=side, scale=scale, palette=palette)
        if mode == QIcon.Mode.Normal:
            return base
        option = QStyleOption()
        option.palette = palette
        return QApplication.style().generatedIconPixmap(mode, base, option)

    def paint(self, painter: QPainter, rect: QRect, mode: QIcon.Mode, state: QIcon.State) -> None:
        pixmap = self.scaledPixmap(rect.size(), mode, state, painter.device().devicePixelRatioF())
        painter.drawPixmap(rect.topLeft(), pixmap)

    def clone(self) -> StudioIconEngine:
        cloned = StudioIconEngine(self._name, self._role, self._size)
        CLONED_ICON_ENGINES.append(cloned)
        return cloned


STUDIO_ICON_CACHE: dict[tuple[str, str, int], QIcon] = {}
CLONED_ICON_ENGINES: list[StudioIconEngine] = []
ICON_CLEANUP_APPS: set[int] = set()


def _clear_icon_caches() -> None:
    STUDIO_ICON_CACHE.clear()
    CLONED_ICON_ENGINES.clear()


def _register_icon_cleanup() -> None:
    app = QCoreApplication.instance()
    if app is None:
        return
    app_id = id(app)
    if app_id in ICON_CLEANUP_APPS:
        return
    ICON_CLEANUP_APPS.add(app_id)
    app.aboutToQuit.connect(_clear_icon_caches)


def studio_icon(name: str, *, role: str = "icongray", size: int = 20) -> QIcon:
    """Return a theme-reactive vector QIcon for `name` using a semantic token `role`."""
    if name not in STUDIO_ICON_PAINTERS:
        raise KeyError(f"unknown studio icon: {name!r}")
    _register_icon_cleanup()
    key = (name, role, size)
    cached = STUDIO_ICON_CACHE.get(key)
    if cached is None:
        cached = STUDIO_ICON_CACHE[key] = QIcon(StudioIconEngine(name, role, size))
    return QIcon(cached)
