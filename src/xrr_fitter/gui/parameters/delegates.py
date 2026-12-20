"""Custom XRR Studio delegates and split header for the parameter table."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QHeaderView, QLineEdit, QStyle, QStyledItemDelegate, QStyleOptionViewItem

from xrr_fitter.gui import theme
from xrr_fitter.gui.studio_icons import paint_studio_icon

OWNER_LABEL_ROLE = Qt.ItemDataRole.UserRole + 4
OWNER_COLOR_ROLE = Qt.ItemDataRole.UserRole + 5
QUANTITY_LABEL_ROLE = Qt.ItemDataRole.UserRole + 6
FREEDOM_STATE_ROLE = Qt.ItemDataRole.UserRole + 7
CONSTRAINED_ROLE = Qt.ItemDataRole.UserRole + 8
INITIAL_REENTERED_ROLE = Qt.ItemDataRole.UserRole + 9

OWNER_COL_SPLIT_PX = 132
MATERIAL_COLOR_ROLES = ("accent", "blue", "lav", "orange", "subtle")


class SplitParameterHeader(QHeaderView):
    """Draw column 0's split '膜层' + '物理量' labels aligned with the table delegates."""

    def __init__(self, parent=None) -> None:
        super().__init__(Qt.Orientation.Horizontal, parent)
        self.setFixedHeight(36)
        self.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

    def paintSection(self, painter: QPainter, rect: QRect, logical_index: int) -> None:  # noqa: N802 - Qt override
        painter.save()
        tokens = theme.palette_tokens(self.palette())
        painter.fillRect(rect, QColor(tokens.soft))
        painter.setPen(QPen(QColor(tokens.stroke), 1.0))
        painter.drawLine(rect.left(), rect.bottom(), rect.right(), rect.bottom())
        font = QFont(self.font())
        font.setPixelSize(13)
        font.setWeight(QFont.Weight.Medium)
        painter.setFont(font)
        painter.setPen(QColor(tokens.mute))
        if logical_index == 0:
            compact = theme.is_compact_shell(self)
            left_pad = 14 if compact else 22
            split_x = 130 if compact else OWNER_COL_SPLIT_PX
            painter.drawText(
                QRect(rect.left() + left_pad, rect.top(), split_x - left_pad - 4, rect.height()),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                "膜层",
            )
            painter.drawText(
                QRect(rect.left() + split_x, rect.top(), max(0, rect.width() - split_x), rect.height()),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                "物理量",
            )
        else:
            text = str(self.model().headerData(logical_index, Qt.Orientation.Horizontal) or "")
            if logical_index in (1, 2, 3):
                align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                box = rect.adjusted(4, 0, -14, 0)
            elif logical_index == 5:
                if self.sectionSize(4) == 0:
                    text = "拟合"
                align = Qt.AlignmentFlag.AlignCenter
                box = rect
            else:
                align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                box = rect.adjusted(10, 0, -8, 0)
            painter.drawText(box, int(align), text)
        painter.restore()


def _paint_row_backdrop(
    painter: QPainter, option: QStyleOptionViewItem, tokens: theme.ThemeTokens, *, first_col: bool
) -> None:
    selected = bool(option.state & QStyle.StateFlag.State_Selected)
    hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
    rect = option.rect
    if selected:
        tint = QColor(tokens.tint)
        tint.setAlpha(196)
        painter.fillRect(rect, tint)
        if first_col:
            painter.fillRect(QRect(rect.left(), rect.top(), 3, rect.height()), QColor(tokens.accent))
    elif hovered:
        painter.fillRect(rect, QColor(tokens.soft))
    else:
        painter.fillRect(rect, QColor(tokens.base))
    painter.setPen(QPen(QColor(tokens.grid), 1.0))
    painter.drawLine(rect.left(), rect.bottom(), rect.right(), rect.bottom())


class ParameterNameDelegate(QStyledItemDelegate):
    """Paint material color swatch, layer label, and physical quantity cleanly without a leading checkbox."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        owner = index.data(OWNER_LABEL_ROLE)
        tokens = theme.palette_tokens(option.palette)
        if owner is None:
            painter.save()
            painter.fillRect(option.rect, QColor(tokens.soft))
            painter.setPen(QPen(QColor(tokens.stroke), 1.0))
            painter.drawLine(option.rect.left(), option.rect.bottom(), option.rect.right(), option.rect.bottom())
            font = QFont(option.font)
            font.setPixelSize(12)
            font.setWeight(QFont.Weight.DemiBold)
            painter.setFont(font)
            painter.setPen(QColor(tokens.mute))
            painter.drawText(
                option.rect.adjusted(22, 0, -12, 0),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                str(index.data() or ""),
            )
            painter.restore()
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        _paint_row_backdrop(painter, option, tokens, first_col=True)
        rect = option.rect
        compact = theme.is_compact_shell(option.widget)
        split_x = 130 if compact else OWNER_COL_SPLIT_PX
        if not compact:
            role = str(index.data(OWNER_COLOR_ROLE) or "accent")
            swatch_color = QColor(getattr(tokens, role, tokens.accent))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(swatch_color)
            painter.drawRoundedRect(QRectF(rect.left() + 24.0, rect.center().y() - 5.0, 10.0, 10.0), 3.0, 3.0)

        owner_font = QFont(option.font)
        owner_font.setPixelSize(14)
        owner_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(owner_font)
        painter.setPen(QColor(tokens.body))
        owner_left = 14 if compact else 44
        owner_rect = QRect(rect.left() + owner_left, rect.top(), split_x - owner_left - 6, rect.height())
        elided_owner = QFontMetrics(owner_font).elidedText(str(owner), Qt.TextElideMode.ElideRight, owner_rect.width())
        painter.drawText(owner_rect, int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), elided_owner)

        qty = str(index.data(QUANTITY_LABEL_ROLE) or index.data() or "")
        qty_font = QFont(option.font)
        qty_font.setPixelSize(14)
        qty_font.setWeight(QFont.Weight.Medium)
        painter.setFont(qty_font)
        painter.setPen(QColor(tokens.body))
        qty_rect = QRect(rect.left() + split_x, rect.top(), max(0, rect.width() - split_x - 8), rect.height())
        elided_qty = QFontMetrics(qty_font).elidedText(qty, Qt.TextElideMode.ElideRight, qty_rect.width())
        painter.drawText(qty_rect, int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), elided_qty)
        painter.restore()


class MonoNumberDelegate(QStyledItemDelegate):
    """Paint right-aligned monospaced numeric cells matching XRR Studio typography."""

    def __init__(self, *, primary: bool = False, parent=None) -> None:
        super().__init__(parent)
        self._primary = primary

    def setModelData(self, editor, model, index) -> None:  # noqa: N802 - Qt override
        # Qt skips itemChanged for identical text. Only a committed edit, not
        # visiting the editor or pressing Escape, confirms the displayed start.
        if self._primary and isinstance(editor, QLineEdit) and editor.isModified() and editor.text() == index.data():
            model.setData(index, True, INITIAL_REENTERED_ROLE)
            return
        super().setModelData(editor, model, index)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        painter.save()
        tokens = theme.palette_tokens(option.palette)
        if index.siblingAtColumn(0).data(OWNER_LABEL_ROLE) is None:
            painter.fillRect(option.rect, QColor(tokens.soft))
            painter.setPen(QPen(QColor(tokens.stroke), 1.0))
            painter.drawLine(option.rect.left(), option.rect.bottom(), option.rect.right(), option.rect.bottom())
            painter.restore()
            return
        _paint_row_backdrop(painter, option, tokens, first_col=False)
        text = str(index.data() or "")
        font = theme.mono_font(14, QFont.Weight.Medium)
        painter.setFont(font)
        painter.setPen(QColor(tokens.ink if self._primary else tokens.mute))
        painter.drawText(
            option.rect.adjusted(4, 0, -14, 0),
            int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            text,
        )
        painter.restore()


def _freedom_key(value: object) -> str:
    """Normalize a Qt-unboxed ParameterFreedom enum or string to its canonical value."""
    if value is None:
        return ""
    raw = getattr(value, "value", value)
    text = str(raw).lower()
    if "range_only" in text:
        return "range_only"
    if "fixed" in text:
        return "fixed"
    return "free"


class RelativePositionDelegate(QStyledItemDelegate):
    """Paint and interactively scrub the continuous 4px track + hollow teal ring in bounds."""

    def __init__(self, value_role: int, on_ratio_picked, parent=None) -> None:
        super().__init__(parent)
        self._value_role = value_role
        self._on_ratio_picked = on_ratio_picked

    def _track_rect(self, cell: QRect) -> QRectF:
        pad = 14.0
        w = max(24.0, cell.width() - 2.0 * pad)
        return QRectF(cell.left() + pad, cell.center().y() - 2.0, w, 4.0)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(option.palette)
        if index.data(OWNER_LABEL_ROLE) is None and index.siblingAtColumn(0).data(OWNER_LABEL_ROLE) is None:
            painter.fillRect(option.rect, QColor(tokens.soft))
            painter.setPen(QPen(QColor(tokens.stroke), 1.0))
            painter.drawLine(option.rect.left(), option.rect.bottom(), option.rect.right(), option.rect.bottom())
            painter.restore()
            return
        _paint_row_backdrop(painter, option, tokens, first_col=False)
        fraction = index.data(self._value_role)
        if fraction is not None:
            ratio = max(0.0, min(1.0, float(fraction)))
            freedom = _freedom_key(index.data(FREEDOM_STATE_ROLE))
            constrained = bool(index.data(CONSTRAINED_ROLE))
            active_col = QColor(tokens.subtle if (constrained or freedom == "fixed") else tokens.accent)
            track = self._track_rect(option.rect)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.stroke))
            painter.drawRoundedRect(track, 2.0, 2.0)
            fill_w = track.width() * ratio
            if fill_w > 0.5:
                painter.setBrush(active_col)
                painter.drawRoundedRect(QRectF(track.left(), track.top(), fill_w, track.height()), 2.0, 2.0)
            cx = track.left() + fill_w
            cy = track.center().y()
            painter.setBrush(QColor(tokens.base))
            painter.setPen(QPen(active_col, 2.1))
            painter.drawEllipse(QPointF(cx, cy), 6.0, 6.0)
        painter.restore()

    def editorEvent(self, event, model, option, index) -> bool:  # noqa: N802 - Qt override
        del model
        if index.data(CONSTRAINED_ROLE) or index.data(self._value_role) is None:
            return False
        if event.type() in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseMove):
            if not (event.buttons() & Qt.MouseButton.LeftButton):
                return False
            track = self._track_rect(option.rect)
            pos_x = event.position().x() if hasattr(event, "position") else float(event.pos().x())
            ratio = max(0.0, min(1.0, (pos_x - track.left()) / max(track.width(), 1.0)))
            self._on_ratio_picked(index.row(), ratio)
            return True
        return False


class FitParticipationDelegate(QStyledItemDelegate):
    """Paint centered rounded teal checkbox / lock indicator and toggle freedom on click."""

    def __init__(self, on_toggle, parent=None) -> None:
        super().__init__(parent)
        self._on_toggle = on_toggle

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(option.palette)
        if index.siblingAtColumn(0).data(OWNER_LABEL_ROLE) is None:
            painter.fillRect(option.rect, QColor(tokens.soft))
            painter.setPen(QPen(QColor(tokens.stroke), 1.0))
            painter.drawLine(option.rect.left(), option.rect.bottom(), option.rect.right(), option.rect.bottom())
            painter.restore()
            return
        _paint_row_backdrop(painter, option, tokens, first_col=False)
        raw_freedom = index.data(FREEDOM_STATE_ROLE)
        if raw_freedom is None:
            painter.restore()
            return
        freedom = _freedom_key(raw_freedom)
        constrained = bool(index.data(CONSTRAINED_ROLE))
        cx, cy = option.rect.center().x(), option.rect.center().y()
        box = QRectF(cx - 7.5, cy - 7.5, 15.0, 15.0)
        if constrained:
            paint_studio_icon(painter, QRectF(cx - 8.0, cy - 8.0, 16.0, 16.0), "lock", QColor(tokens.subtle))
        elif freedom == "free":
            painter.setBrush(QColor(tokens.accent))
            painter.setPen(QPen(QColor(tokens.accent), 1.0))
            painter.drawRoundedRect(box, 3.5, 3.5)
            paint_studio_icon(painter, QRectF(cx - 6.0, cy - 6.0, 12.0, 12.0), "check", QColor(tokens.primary))
        elif freedom == "range_only":
            painter.setBrush(QColor(tokens.tint))
            painter.setPen(QPen(QColor(tokens.accent), 1.4))
            painter.drawRoundedRect(box, 3.5, 3.5)
            painter.setPen(QPen(QColor(tokens.accent), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(QPointF(cx - 3.5, cy), QPointF(cx + 3.5, cy))
        else:
            painter.setBrush(QColor(tokens.base))
            painter.setPen(QPen(QColor(tokens.edge), 1.2))
            painter.drawRoundedRect(box, 3.5, 3.5)
        painter.restore()

    def editorEvent(self, event, model, option, index) -> bool:  # noqa: N802 - Qt override
        del model, option
        if index.data(CONSTRAINED_ROLE) or index.data(FREEDOM_STATE_ROLE) is None:
            return False
        if event.type() == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton:
            self._on_toggle(index.row())
            return True
        return False


class PriorSummaryDelegate(QStyledItemDelegate):
    """Paint column 6 (`先验`) with Studio row backdrop and elided monospaced summary."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        painter.save()
        tokens = theme.palette_tokens(option.palette)
        if index.siblingAtColumn(0).data(OWNER_LABEL_ROLE) is None:
            painter.fillRect(option.rect, QColor(tokens.soft))
            painter.setPen(QPen(QColor(tokens.stroke), 1.0))
            painter.drawLine(option.rect.left(), option.rect.bottom(), option.rect.right(), option.rect.bottom())
            painter.restore()
            return
        _paint_row_backdrop(painter, option, tokens, first_col=False)
        text = str(index.data() or "")
        if text:
            font = theme.mono_font(13)
            painter.setFont(font)
            painter.setPen(QColor(tokens.mute))
            box = option.rect.adjusted(10, 0, -10, 0)
            elided = QFontMetrics(font).elidedText(text, Qt.TextElideMode.ElideRight, max(0, box.width()))
            painter.drawText(box, int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), elided)
        painter.restore()
