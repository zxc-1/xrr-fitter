"""Shared display helpers and pill-badge tree delegate for XRR Studio relation editors."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QStyle, QStyledItemDelegate, QStyleOptionViewItem, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.parameters.grouping import bulk_densities, display_scale, display_unit

BINARY_EVAL_OPS: dict[str, Callable[[float, float], float | None]] = {
    "add": lambda left, right: left + right,
    "sub": lambda left, right: left - right,
    "mul": lambda left, right: left * right,
    "div": lambda left, right: None if right == 0 else left / right,
    "pow": lambda left, right: float(left**right),
}


def _find_parameter_definition(
    project: api.XrrProject,
    dataset_id: str,
    param_name: str,
) -> tuple[api.DatasetProject, api.ParameterDefinition] | None:
    ds = next((item for item in project.datasets if item.dataset_id == dataset_id), None)
    if ds is None or ds.structure is None:
        return None
    try:
        defs = api.describe_parameters(project, dataset_id)
    except (OSError, ValueError):
        return None
    defn = next((item for item in defs if item.name == param_name), None)
    return None if defn is None else (ds, defn)


def definition_display_tuple(
    project: api.XrrProject,
    dataset_id: str,
    param_name: str,
) -> tuple[str, str, str, str, str]:
    """Return `(short_qty, unit, current_str, lower_str, upper_str)` for a parameter reference."""
    found = _find_parameter_definition(project, dataset_id, param_name)
    if found is None:
        return param_name, "", "—", "—", "—"
    ds, defn = found
    dens = bulk_densities(ds.structure)
    bulk = next((val for key, val in dens.items() if param_name.startswith(f"{key}.")), None)
    scale = display_scale(defn, bulk)
    unit = display_unit(defn, bulk)
    return (
        defn.display_name,
        unit,
        f"{defn.initial * scale:.3f}",
        f"{defn.lower * scale:.3f}",
        f"{defn.upper * scale:.3f}",
    )


def eval_constraint_node(node: api.ConstraintNode, values: dict[api.ParameterReference, float]) -> float | None:
    """Evaluate a constraint AST node against current internal parameter values."""
    if node.op == "const":
        return None if node.value is None else float(node.value)
    if node.op == "ref":
        return None if node.reference is None else values.get(node.reference)
    fn = BINARY_EVAL_OPS.get(node.op)
    if fn is None or len(node.operands) != 2:
        return None
    left = eval_constraint_node(node.operands[0], values)
    right = eval_constraint_node(node.operands[1], values)
    if left is None or right is None:
        return None
    try:
        return fn(left, right)
    except (ArithmeticError, ValueError):
        return None


def _seed_initial_values(project: api.XrrProject) -> dict[api.ParameterReference, float]:
    values: dict[api.ParameterReference, float] = {}
    for ds in project.datasets:
        if ds.structure is None:
            continue
        try:
            defs = api.describe_parameters(project, ds.dataset_id)
        except (OSError, ValueError):
            continue
        for defn in defs:
            values[api.ParameterReference(ds.dataset_id, defn.name)] = float(defn.initial)
    return values


def evaluate_project_constraints(project: api.XrrProject) -> dict[api.ParameterReference, float]:
    """Evaluate all initial parameter values and constraint rule outputs in internal units."""
    values = _seed_initial_values(project)
    for _ in range(max(1, len(project.constraint_rules))):
        for rule in project.constraint_rules:
            computed = eval_constraint_node(rule.expression, values)
            if computed is not None:
                values[rule.target] = computed
    return values


def format_internal_value(param_name: str, value: float | None) -> str:
    """Format an internal parameter/constraint value with `Å` suffix for length quantities."""
    if value is None:
        return "—"
    unit = " Å" if param_name.endswith((".thickness_a", ".roughness_a", ".top_roughness_a")) else ""
    return f"{value:.2f}{unit}"


class StudioStatusPillTreeDelegate(QStyledItemDelegate):
    """Paint Studio relation rows with tint selection bar, monospace readout, and status pill."""

    def __init__(
        self, *, mono_col: int, pill_col: int, pill_role: str = "green", parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._mono_col = mono_col
        self._pill_col = pill_col
        self._pill_role = pill_role

    def sizeHint(self, option: QStyleOptionViewItem, index) -> QSize:  # noqa: N802 - Qt override
        base = super().sizeHint(option, index)
        return QSize(base.width(), 30 if index.parent().isValid() else 56)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        if index.parent().isValid():
            super().paint(painter, option, index)
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(option.palette)
        rect = option.rect
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        painter.fillRect(rect, QColor(tokens.tint if selected else tokens.base))
        if selected and index.column() == 0:
            painter.fillRect(QRect(rect.left(), rect.top() + 6, 3, max(12, rect.height() - 12)), QColor(tokens.accent))
        painter.setPen(QPen(QColor(tokens.grid), 1.0))
        painter.drawLine(rect.left(), rect.bottom(), rect.right(), rect.bottom())
        col = index.column()
        text = str(index.data() or "")
        if col == self._pill_col and text:
            self._paint_pill(painter, option, rect, text, tokens)
        else:
            self._paint_text(painter, option, rect, col, text, tokens)
        painter.restore()

    def _paint_pill(self, painter: QPainter, option: QStyleOptionViewItem, rect: QRect, text: str, tokens) -> None:
        fg = QColor(tokens.green if self._pill_role == "green" else tokens.accent)
        bg = QColor(fg)
        bg.setAlpha(33 if theme.is_dark_palette(option.palette) else 20)
        pill_w = min(122.0, max(72.0, rect.width() - 18.0))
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

    def _paint_text(
        self, painter: QPainter, option: QStyleOptionViewItem, rect: QRect, col: int, text: str, tokens
    ) -> None:
        if col == self._mono_col:
            font = QFont("Menlo")
            font.setPixelSize(14)
            align = Qt.AlignmentFlag.AlignRight
            box = rect.adjusted(10, 0, -16, 0)
        else:
            font = QFont(option.font)
            font.setPixelSize(14)
            if col == 0:
                font.setWeight(QFont.Weight.DemiBold)
            align = Qt.AlignmentFlag.AlignLeft
            box = rect.adjusted(14, 0, -10, 0)
        painter.setFont(font)
        painter.setPen(QColor(tokens.body))
        elided = painter.fontMetrics().elidedText(text, Qt.TextElideMode.ElideRight, max(16, box.width()))
        painter.drawText(box, int(align | Qt.AlignmentFlag.AlignVCenter), elided)
