"""Left-rail dataset cards with series dots, point counts, and real curve sparklines."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QStyle, QStyledItemDelegate, QStyleOptionViewItem

from xrr_fitter.gui import theme
from xrr_fitter.gui.studio_widgets import paint_sparkline

DATASET_CARD_ROLE = Qt.ItemDataRole.UserRole + 9

CARD_PAD_V_PX = 8
CARD_PAD_H_PX = theme.SPACE_MD
ACCENT_BAR_W_PX = 3
LINE_GAP_PX = 2

STATUS_FITTABLE = "可拟合"

VERDICT_ACTIONS = {
    "可信": "已拟合",
    "可用但相关": "已拟合",
    "多解": "需复核",
    "不可信": "需复核",
}

TITLE_FONT_PX = 14
SUBLINE_FONT_PX = 12
ANGLE_KIND_LABELS = {"two_theta_deg": "θ/2θ"}
RUNNING_GLYPH = "◐"
RUNNING_KIND = "accent"
SERIES_ROLES = ("blue", "lav", "orange", "accent")


@dataclass(frozen=True)
class DatasetCard:
    """One dataset row card carrying metadata, status glyph, and optional curve sparkline."""

    glyph: str
    kind: str
    title: str
    subline: str
    sparkline: tuple[float, ...] = ()
    series_role: str = "blue"
    compact_subline: str = ""


def _verdict_shape(verdict: str) -> tuple[str, str]:
    glyph = theme.CONFIDENCE_GLYPHS.get(verdict)
    if glyph is None:
        return theme.CONFIDENCE_FALLBACK_GLYPH, theme.CONFIDENCE_FALLBACK_KIND
    return glyph, theme.CONFIDENCE_COMPARISON_KINDS[verdict]


def _subline(panel, dataset_id: str) -> str:
    kind = ANGLE_KIND_LABELS.get(panel.document.project.input_angle_kind)
    points = panel.point_count_text(dataset_id)
    if kind is not None:
        points = f"{kind} · {points}"
    status = panel.status_text(dataset_id)
    if status != STATUS_FITTABLE:
        marker = panel.status_marker(dataset_id)
        head = f"{marker} {points}" if marker else points
        return f"{head} · {status}"
    if panel.structure_step_is_current():
        return points
    action = VERDICT_ACTIONS.get(panel.fit_status_text(dataset_id))
    return f"{points} · {action}" if action else points


def _compact_subline(panel, dataset_id: str) -> str:
    """Concise point-count subline matching the XRR Studio sidebar card."""
    running = panel.run_subline(dataset_id)
    if running:
        return running
    status = panel.status_text(dataset_id)
    dataset = panel._dataset(dataset_id)
    formatted = f"{len(dataset.fit_mask):,} 点"
    if status != STATUS_FITTABLE:
        return f"{formatted} · {status}"
    return formatted


def dataset_card(panel, dataset_id: str, *, row_index: int = 0) -> DatasetCard:
    """Build a DatasetCard from the owning DataPanel's live state and real curve points."""
    running = panel.run_subline(dataset_id)
    series_role = SERIES_ROLES[row_index % len(SERIES_ROLES)]
    status = panel.status_text(dataset_id)
    if status != STATUS_FITTABLE:
        series_role = "danger"
    sparkline = panel.sparkline_values(dataset_id) if hasattr(panel, "sparkline_values") else ()
    compact = _compact_subline(panel, dataset_id)
    if running:
        return DatasetCard(
            glyph=RUNNING_GLYPH,
            kind=RUNNING_KIND,
            title=panel.display_name_text(dataset_id),
            subline=running,
            sparkline=sparkline,
            series_role=series_role,
            compact_subline=running,
        )
    glyph, kind = _verdict_shape(panel.fit_status_text(dataset_id))
    return DatasetCard(
        glyph=glyph,
        kind=kind,
        title=panel.display_name_text(dataset_id),
        subline=_subline(panel, dataset_id),
        sparkline=sparkline,
        series_role=series_role,
        compact_subline=compact,
    )


def _title_font(base: QFont) -> QFont:
    font = QFont(base)
    font.setPixelSize(TITLE_FONT_PX)
    font.setWeight(QFont.Weight.DemiBold)
    return font


def _small_font(base: QFont) -> QFont:
    font = QFont(base)
    font.setPixelSize(SUBLINE_FONT_PX)
    return font


def _card_row_height(widget) -> int:
    if theme.is_compact_shell(widget):
        return 42
    if widget is None:
        return 68
    count = widget.topLevelItemCount() if hasattr(widget, "topLevelItemCount") else 1
    if count >= 3:
        return 46
    win = widget.window()
    if win is not None and win.objectName() == "mainWindow" and min(win.width() - 570, win.height()) < 750:
        return 46
    return 68


class DatasetCardDelegate(QStyledItemDelegate):
    """Paint XRR Studio rounded dataset cards with series dots and real log-R sparklines."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        card = index.data(DATASET_CARD_ROLE)
        style_option = QStyleOptionViewItem(option)
        self.initStyleOption(style_option, index)
        if card is None:
            super().paint(painter, option, index)
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(style_option.palette)
        shell_compact = theme.is_compact_shell(style_option.widget)
        card_rect = QRectF(style_option.rect).adjusted(10.0, 3.0, -9.0 if shell_compact else -10.0, -3.0)
        selected = bool(style_option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(style_option.state & QStyle.StateFlag.State_MouseOver)
        self._paint_card_surface(
            painter, card_rect, tokens, selected=selected, hovered=hovered, shell_compact=shell_compact
        )
        dot_color = QColor(getattr(tokens, card.series_role, tokens.blue))
        compact = shell_compact or style_option.rect.height() < 52
        self._paint_dot(painter, card_rect, dot_color, compact=compact)
        spark_w = (
            0.0 if shell_compact else self._paint_spark(painter, card_rect, card.sparkline, dot_color, compact=compact)
        )
        text_rect = QRect(
            round(card_rect.left() + 30.0),
            round(card_rect.top() + (0.0 if compact else 9.0)),
            max(20, round(card_rect.width() - 36.0 - spark_w)),
            round(card_rect.height() if compact else card_rect.height() - 16.0),
        )
        self._paint_text(painter, text_rect, card, style_option, tokens, compact=compact)
        painter.restore()

    def sizeHint(self, option: QStyleOptionViewItem, index):  # noqa: N802 - Qt override
        size = super().sizeHint(option, index)
        if index.data(DATASET_CARD_ROLE) is not None:
            size.setHeight(_card_row_height(option.widget))
        return size

    def _paint_card_surface(
        self,
        painter: QPainter,
        rect: QRectF,
        tokens: theme.ThemeTokens,
        *,
        selected: bool,
        hovered: bool,
        shell_compact: bool = False,
    ) -> None:
        radius = 7.0 if shell_compact else 9.0
        if selected:
            painter.setBrush(QColor(tokens.tint))
            if shell_compact:
                painter.setPen(Qt.PenStyle.NoPen)
            else:
                border = QColor(tokens.accent)
                border.setAlpha(68)
                painter.setPen(QPen(border, 1.0))
            painter.drawRoundedRect(rect, radius, radius)
        elif hovered:
            painter.setBrush(QColor(tokens.soft))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(rect, radius, radius)

    def _paint_dot(self, painter: QPainter, rect: QRectF, color: QColor, *, compact: bool) -> None:
        cy = rect.center().y() if compact else rect.top() + 21.0
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawEllipse(QPointF(rect.left() + 16.0, cy), 4.0, 4.0)

    def _paint_spark(
        self,
        painter: QPainter,
        rect: QRectF,
        values: tuple[float, ...],
        color: QColor,
        *,
        compact: bool,
    ) -> float:
        if not values or rect.width() < 165.0:
            return 0.0
        spark_w = 50.0 if compact else 56.0
        spark_h = 20.0 if compact else 24.0
        spark_rect = QRectF(
            rect.right() - spark_w - 10.0,
            rect.center().y() - spark_h / 2.0,
            spark_w,
            spark_h,
        )
        paint_sparkline(painter, spark_rect, values, color.name())
        return spark_w + 14.0

    def _paint_text(
        self,
        painter: QPainter,
        rect: QRect,
        card: DatasetCard,
        style_option: QStyleOptionViewItem,
        tokens: theme.ThemeTokens,
        *,
        compact: bool,
    ) -> None:
        title_font = _title_font(style_option.font)
        if compact:
            self._paint_line(painter, rect, card.title, title_font, QColor(tokens.ink), vcenter=True)
            return
        title_h = QFontMetrics(title_font).height()
        title_rect = QRect(rect.left(), rect.top(), rect.width(), title_h)
        self._paint_line(painter, title_rect, card.title, title_font, QColor(tokens.ink))
        small_font = _small_font(style_option.font)
        sub_rect = QRect(
            rect.left(), title_rect.bottom() + LINE_GAP_PX, rect.width(), QFontMetrics(small_font).height()
        )
        sub_text = card.compact_subline or card.subline
        self._paint_line(painter, sub_rect, sub_text, small_font, QColor(tokens.mute))

    def _paint_line(
        self,
        painter: QPainter,
        rect: QRect,
        text: str,
        font: QFont,
        colour: QColor,
        *,
        vcenter: bool = False,
    ) -> None:
        painter.setFont(font)
        painter.setPen(colour)
        elided = QFontMetrics(font).elidedText(text, Qt.TextElideMode.ElideMiddle, max(rect.width(), 0))
        flags = Qt.AlignmentFlag.AlignLeft | (Qt.AlignmentFlag.AlignVCenter if vcenter else Qt.AlignmentFlag.AlignTop)
        painter.drawText(rect, int(flags), elided)
