"""Virtualized readout of the same prepared points, nominal model, and inclusion mask as the plot."""

from __future__ import annotations

from math import isfinite

from PySide6.QtCore import QAbstractTableModel, QModelIndex, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHeaderView,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTableView,
    QVBoxLayout,
)

from xrr_fitter.gui import theme
from xrr_fitter.gui.segmented import SegmentedControl

ROOT = QModelIndex()
INCLUDED_ROLE = Qt.ItemDataRole.UserRole + 10


def _mono_font() -> QFont:
    mono = QFont("Menlo")
    mono.setPixelSize(13)
    return mono


def _status_text(included: bool, angle: float, fit_range: tuple[float, float] | None) -> str:
    if included:
        return "有效"
    if fit_range is not None and (angle < fit_range[0] - 1e-9 or angle > fit_range[1] + 1e-9):
        return "区间外"
    return "单点排除"


def _format_cell(
    angles,
    raw,
    nominal,
    included: bool,
    real_row: int,
    column: int,
    fit_range: tuple[float, float] | None,
) -> str:
    if column == 0:
        return str(real_row + 1)
    if column == 1:
        return f"{float(angles[real_row]):.5f}"
    if column == 2:
        return f"{float(raw[real_row]):.5e}"
    if column == 3:
        if nominal is None or real_row >= len(nominal):
            return "—"
        val = float(nominal[real_row])
        return f"{val:.5e}" if isfinite(val) else "—"
    return _status_text(included, float(angles[real_row]), fit_range)


class MeasurementModel(QAbstractTableModel):
    """5-column XRR Studio measurement table (`行号 | 2θ (°) | 原始强度 | 参考模型 | 参与状态`)."""

    headers = ("行号", "2θ  (°)", "原始强度", "参考模型", "参与状态")

    def __init__(self, parent):
        super().__init__(parent)
        self._angles = ()
        self._raw = ()
        self._nominal = None
        self._mask = None
        self._fit_range: tuple[float, float] | None = None
        self._indices = ()
        self._filter_mode = "all"

    def set_filter_mode(self, mode: str) -> None:
        if mode != self._filter_mode:
            self._filter_mode = mode
            self._rebuild_indices()

    def project_points(
        self,
        points,
        mask,
        *,
        nominal=None,
        fit_range: tuple[float, float] | None = None,
    ) -> None:
        self.beginResetModel()
        if points is None:
            self._angles = ()
            self._raw = ()
            self._nominal = None
        else:
            self._angles = points.two_theta_deg
            self._raw = points.intensity_raw
            self._nominal = nominal
        self._mask = mask
        self._fit_range = fit_range
        self._indices = self._filtered_indices(mask)
        self.endResetModel()

    def _filtered_indices(self, mask) -> tuple[int, ...]:
        if mask is None:
            return ()
        if self._filter_mode == "masked":
            return tuple(i for i, keep in enumerate(mask) if not keep)
        return tuple(range(len(mask)))

    def _rebuild_indices(self) -> None:
        self.beginResetModel()
        self._indices = self._filtered_indices(self._mask)
        self.endResetModel()

    def columnCount(self, parent=ROOT):
        return 0 if parent.isValid() else len(self.headers)

    def rowCount(self, parent=ROOT):
        return 0 if parent.isValid() else len(self._indices)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal:
            if role == Qt.ItemDataRole.DisplayRole:
                return self.headers[section]
            if role == Qt.ItemDataRole.TextAlignmentRole:
                if section in (1, 2, 3):
                    return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                if section == 4:
                    return int(Qt.AlignmentFlag.AlignCenter)
                return int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        return super().headerData(section, orientation, role)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self._indices):
            return None
        real_row = self._indices[index.row()]
        column = index.column()
        included = bool(self._mask[real_row])
        if role == INCLUDED_ROLE:
            return included
        if role == Qt.ItemDataRole.DisplayRole:
            return _format_cell(self._angles, self._raw, self._nominal, included, real_row, column, self._fit_range)
        if role == Qt.ItemDataRole.TextAlignmentRole:
            if column in (1, 2, 3):
                return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            if column == 4:
                return int(Qt.AlignmentFlag.AlignCenter)
            return int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        if role == Qt.ItemDataRole.FontRole:
            return _mono_font() if column in (1, 2, 3) else None
        return None


class _MeasurementCellDelegate(QStyledItemDelegate):
    """Paint crisp Studio row rules, right-aligned numeric cells, and status pill badges."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(option.palette)
        rect = option.rect
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        painter.fillRect(rect, QColor(tokens.tint if selected else tokens.base))
        if selected and index.column() == 0:
            painter.fillRect(QRect(rect.left(), rect.top() + 5, 3, max(12, rect.height() - 10)), QColor(tokens.accent))
        painter.setPen(QPen(QColor(tokens.grid), 1.0))
        painter.drawLine(rect.left(), rect.bottom(), rect.right(), rect.bottom())
        col = index.column()
        text = str(index.data() or "")
        if col == 4:
            self._paint_status_pill(painter, option, rect, text, bool(index.data(INCLUDED_ROLE)), tokens)
        else:
            self._paint_value_cell(painter, option, rect, col, text, tokens)
        painter.restore()

    def _paint_status_pill(self, painter: QPainter, option, rect: QRect, text: str, included: bool, tokens) -> None:
        fg = QColor(tokens.green if included else tokens.danger)
        bg = QColor(fg)
        bg.setAlpha(33 if theme.is_dark_palette(option.palette) else 20)
        pill_w = min(179.0, max(84.0, rect.width() - 22.0))
        pill = QRectF(rect.center().x() - pill_w / 2.0, rect.center().y() - 12.0, pill_w, 24.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(bg)
        painter.drawRoundedRect(pill, 12.0, 12.0)
        font = QFont(option.font)
        font.setPixelSize(12)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(fg)
        painter.drawText(pill, int(Qt.AlignmentFlag.AlignCenter), text)

    def _paint_value_cell(self, painter: QPainter, option, rect: QRect, col: int, text: str, tokens) -> None:
        font = _mono_font() if col in (1, 2, 3) else QFont(option.font)
        if col == 0:
            font.setPixelSize(14)
            font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(QColor(tokens.body))
        align = Qt.AlignmentFlag.AlignRight if col in (1, 2, 3) else Qt.AlignmentFlag.AlignLeft
        painter.drawText(rect.adjusted(14, 0, -16, 0), int(align | Qt.AlignmentFlag.AlignVCenter), text)


def measurement_card(window):
    card, layout = theme.titled_card(None, "measurementCard", "测量数据", "")
    layout.setContentsMargins(24, 16, 24, 20)
    layout.setSpacing(14)
    header = layout.itemAt(0).layout()
    filter_seg = None
    if header is not None:
        seg_specs = (
            ("all", "measurementFilterAll", "原始记录", "显示全部测量数据点"),
            ("masked", "measurementFilterMasked", "掩膜明细", "仅显示被掩膜排除的数据点"),
        )
        filter_seg = SegmentedControl(seg_specs, name="measurementFilterSegment", parent=card, studio=True)
        filter_seg.setFixedSize(268, 32)
        filter_seg.set_value("all")
        header.addWidget(filter_seg)

    wrap = QFrame(card)
    wrap.setObjectName("measurementTableWrap")
    wrap_box = QVBoxLayout(wrap)
    wrap_box.setContentsMargins(1, 1, 1, 1)
    wrap_box.setSpacing(0)

    table = QTableView(wrap)
    table.setObjectName("measurementPoints")
    table.setAccessibleName("测量点与拟合掩膜")
    table.verticalHeader().hide()
    table.verticalHeader().setDefaultSectionSize(46)
    table.horizontalHeader().setFixedHeight(37)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setShowGrid(False)
    table.setItemDelegate(_MeasurementCellDelegate(table))
    window.point_model = MeasurementModel(table)
    if filter_seg is not None:
        filter_seg.chosen.connect(window.point_model.set_filter_mode)
    table.setModel(window.point_model)
    table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
    table.setColumnWidth(0, 96)
    table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
    table.setColumnWidth(4, 200)
    wrap_box.addWidget(table)
    layout.addWidget(wrap, 1)
    return card
