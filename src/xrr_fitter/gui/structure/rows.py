"""XRR Studio tabular layer rows and column header for the structure stack tree."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QWidget,
)

from xrr_fitter.gui import theme
from xrr_fitter.gui.studio_icons import studio_pixmap

ROW_MARGIN_H = 12
ROW_MARGIN_V = 9
ROW_GAP = 10
COL_NUM_WIDTH = 104

SWATCH_OBJECT = "structureLayerSwatch"
NAME_OBJECT = "structureLayerName"
DETAIL_OBJECT = "structureLayerDetail"
READING_OBJECT = "structureLayerReading"
DRAG_OBJECT = "structureLayerDrag"
ROW_OBJECT = "structureLayerRow"


def _transparent(widget: QWidget) -> None:
    """Keep row widgets transparent to mouse events so `ReorderableTree` owns clicks/drags."""
    widget.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
    for child in widget.findChildren(QWidget):
        child.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)


class _ElidedLabel(QLabel):
    """Horizontally flexible label eliding overflowing text on the right."""

    def minimumSizeHint(self) -> QSize:
        return QSize(0, super().minimumSizeHint().height())

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        metrics = self.fontMetrics()
        text = metrics.elidedText(self.text(), Qt.TextElideMode.ElideRight, self.width())
        painter = QPainter(self)
        self.style().drawItemText(
            painter,
            self.rect(),
            int(self.alignment()),
            self.palette(),
            self.isEnabled(),
            text,
            self.foregroundRole(),
        )
        painter.end()


class _BranchGlyph(QWidget):
    """Tree connector drawing either a chevron (`▾`) or child L-branch (`├` / `└`)."""

    def __init__(self, kind: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._kind = kind
        width = 18 if kind == "chevron" else (30 if kind in ("child", "last_child") else 0)
        self.setFixedSize(width, 46)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        if not self._kind:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        if self._kind == "chevron":
            pix = studio_pixmap("chev", role="icongray", size=14, scale=2.0, palette=self.palette())
            painter.drawPixmap(2, (self.height() - 14) // 2, pix)
        else:
            painter.setPen(QPen(QColor(tokens.edge), 1.1))
            mid_y = self.height() / 2.0
            end_y = mid_y if self._kind == "last_child" else float(self.height())
            painter.drawLine(QPointF(10.0, 0.0), QPointF(10.0, end_y))
            painter.drawLine(QPointF(10.0, mid_y), QPointF(25.0, mid_y))
        painter.end()


class StructureColumnsHeader(QWidget):
    """Tabular header (`材料 | 厚度 (nm) | 密度 (g/cm³) | 粗糙度 (nm)`) aligned with `LayerRow`."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("structureColumnsHeader")
        self.setFixedHeight(32)
        row = QHBoxLayout(self)
        row.setContentsMargins(ROW_MARGIN_H, 0, ROW_MARGIN_H, 4)
        row.setSpacing(8)
        mat = QLabel("材料", self)
        mat.setProperty("structureColHeader", True)
        row.addWidget(mat, 1)
        for caption in ("厚度 (nm)", "密度 (g/cm³)", "粗糙度 (nm)"):
            lbl = QLabel(caption, self)
            lbl.setProperty("structureColHeader", True)
            lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            lbl.setFixedWidth(COL_NUM_WIDTH)
            row.addWidget(lbl)


class LayerRowDelegate(QStyledItemDelegate):
    """Suppress native text/selection fill so `LayerRow` paints the exact Studio pill."""

    def paint(self, painter, option, index) -> None:
        style_option = QStyleOptionViewItem(option)
        self.initStyleOption(style_option, index)
        style_option.text = ""
        style_option.state &= ~QStyle.StateFlag.State_Selected
        widget = style_option.widget
        style = widget.style() if widget is not None else QApplication.style()
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, style_option, painter, widget)


class LayerRow(QWidget):
    """Tabular XRR Studio layer row preserving `name_text`, `detail_text`, `reading_text`."""

    def __init__(
        self,
        colour: str | None,
        name: str,
        detail: str,
        reading: str,
        parent: QWidget | None = None,
        *,
        subtitle: str = "",
        columns: tuple[str, str, str] = ("—", "—", "—"),
        branch: str = "",
    ) -> None:
        super().__init__(parent)
        self.setObjectName(ROW_OBJECT)
        self._detail_raw = detail
        self._reading_raw = reading
        self._selected = False
        self.setProperty("rowSelected", False)
        self._is_last = False
        self._is_child = branch in ("child", "last_child")
        self.setMinimumHeight(48 if self._is_child else 52)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(ROW_MARGIN_H, 0, ROW_MARGIN_H, 0)
        layout.setSpacing(8)
        if branch:
            layout.addWidget(_BranchGlyph(branch, self))

        layout.addWidget(self._build_swatch(colour), 0, Qt.AlignmentFlag.AlignVCenter)

        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(8)
        self._name_label = _ElidedLabel(name, self)
        self._name_label.setObjectName(NAME_OBJECT)
        title_row.addWidget(self._name_label)
        self._sub_label = _ElidedLabel(subtitle, self)
        self._sub_label.setObjectName(DETAIL_OBJECT)
        title_row.addWidget(self._sub_label, 1)
        layout.addLayout(title_row, 1)

        mono = QFont("Menlo")
        mono.setStyleHint(QFont.StyleHint.Monospace)
        mono.setPixelSize(13)
        self._col_labels: list[QLabel] = []
        for idx, text in enumerate(columns):
            lbl = QLabel(text, self)
            if idx == 0:
                lbl.setObjectName(READING_OBJECT)
            lbl.setProperty("structureColValue", True)
            lbl.setFont(mono)
            lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            lbl.setFixedWidth(COL_NUM_WIDTH)
            self._col_labels.append(lbl)
            layout.addWidget(lbl)
        _transparent(self)

    def _build_swatch(self, colour: str | None) -> QLabel:
        label = QLabel(self)
        label.setObjectName(SWATCH_OBJECT)
        label.setAccessibleName("")
        if colour is not None:
            label.setPixmap(theme.stack_swatch(colour))
        label.setFixedSize(theme.STACK_SWATCH_PX, theme.STACK_SWATCH_PX)
        return label

    def name_text(self) -> str:
        return self._name_label.text()

    def detail_text(self) -> str:
        return self._detail_raw

    def reading_text(self) -> str:
        return self._reading_raw

    def set_semi_infinite(self, semi: bool) -> None:
        self.setProperty("semiInfinite", bool(semi))

    def set_last(self, last: bool) -> None:
        self._is_last = bool(last)
        self.setProperty("lastRow", self._is_last)
        self.update()

    def set_selected(self, selected: bool) -> None:
        if self._selected == bool(selected):
            return
        self._selected = bool(selected)
        self.setProperty("rowSelected", self._selected)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        rect = QRectF(self.rect())
        if self._selected:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.tint))
            painter.drawRoundedRect(rect.adjusted(1.0, 2.0, -1.0, -2.0), 7.0, 7.0)
            painter.setBrush(QColor(tokens.accent))
            painter.drawRoundedRect(QRectF(1.0, 8.0, 3.0, max(12.0, rect.height() - 16.0)), 1.5, 1.5)
        elif not self._is_last and not self._is_child:
            painter.setPen(QPen(QColor(tokens.grid), 1.0))
            painter.drawLine(QPointF(2.0, rect.bottom() - 0.5), QPointF(rect.right() - 2.0, rect.bottom() - 0.5))
        painter.end()
