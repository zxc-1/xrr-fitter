"""XRR Studio right-column context inspector for the Constraints step."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui.dialog_template import studio_info_banner
from xrr_fitter.gui.parameters.constraint_text import OPERATOR_SYMBOLS, parameter_labels, reference_label
from xrr_fitter.gui.studio_context_inspectors import inspector_header_row
from xrr_fitter.gui.studio_icons import studio_icon
from xrr_fitter.gui.studio_relation_helpers import (
    eval_constraint_node,
    evaluate_project_constraints,
    format_internal_value,
)


class StudioConstraintInspectorView(QWidget):
    """Right inspector for step 2 tab 2 (`约束`): operand breakdown and result card."""

    def __init__(self, window, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._window = window
        self.setObjectName("studioConstraintInspectorView")
        box = QVBoxLayout(self)
        box.setContentsMargins(22, 20, 22, 22)
        box.setSpacing(12)
        box.addLayout(inspector_header_row(self, "关系约束"))

        self._target_title = QLabel("尚无表达式约束", self)
        self._target_title.setObjectName("studioInspectorSectionTitle")
        self._target_title.setWordWrap(True)
        self._target_sub = QLabel("在左侧添加参数表达式约束后，此处显示运算关系", self)
        self._target_sub.setObjectName("studioExpertHint")
        self._target_sub.setWordWrap(True)
        box.addWidget(self._target_title)
        box.addWidget(self._target_sub)
        box.addSpacing(8)

        self._op1_card, self._op1_lbl = self._formula_box(active=False)
        self._op_sym = QLabel("−", self)
        self._op_sym.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._op_sym.setObjectName("studioSampleTitle")
        self._op2_card, self._op2_lbl = self._formula_box(active=False)
        self._eq_sym = QLabel("=", self)
        self._eq_sym.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._eq_sym.setObjectName("studioSampleTitle")
        self._res_card, self._res_lbl = self._formula_box(active=True)
        for widget in (self._op1_card, self._op_sym, self._op2_card, self._eq_sym, self._res_card):
            box.addWidget(widget)
        box.addSpacing(10)

        banner, _ = studio_info_banner("由约束驱动的参数不能再加入跨数据集共享组。", kind="info", parent=self)
        box.addWidget(banner)
        box.addStretch(1)

        self._delete_btn = QPushButton("删除约束", self)
        self._delete_btn.setObjectName("editStudioStructure")
        self._delete_btn.setIcon(studio_icon("close", role="body", size=15))
        self._delete_btn.setIconSize(QSize(15, 15))
        self._delete_btn.setFixedHeight(38)
        self._delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._delete_btn.clicked.connect(window.parameters_panel.constraint_editor.delete_button.click)
        box.addWidget(self._delete_btn)
        window.parameters_panel.constraint_editor.tree.currentItemChanged.connect(lambda *_: self.refresh())

    def _formula_box(self, *, active: bool) -> tuple[QFrame, QLabel]:
        card = QFrame(self)
        card.setProperty("substrateStackCard", "active" if active else "true")
        card.setFixedHeight(56)
        row = QHBoxLayout(card)
        row.setContentsMargins(14, 0, 14, 0)
        lbl = QLabel("—", card)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setMinimumWidth(0)
        lbl.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        lbl.setObjectName("studioConstraintActiveFormula" if active else "structureLayerName")
        row.addWidget(lbl)
        return card, lbl

    def _operand_caption(
        self,
        node: api.ConstraintNode,
        labels: dict[api.ParameterReference, str],
        values: dict[api.ParameterReference, float],
        target_name: str,
    ) -> str:
        if node.op == "const":
            return f"常数     {format_internal_value(target_name, node.value)}"
        if node.op == "ref" and node.reference is not None:
            short = reference_label(node.reference, labels).split("·")[-1].strip()
            return f"{short}     {format_internal_value(node.reference.parameter_name, values.get(node.reference))}"
        return f"子表达式     {format_internal_value(target_name, eval_constraint_node(node, values))}"

    def _selected_rule(self, rules: tuple[api.ConstraintRule, ...]) -> api.ConstraintRule | None:
        current = self._window.parameters_panel.constraint_editor.tree.currentItem()
        while current is not None and current.parent() is not None:
            current = current.parent()
        target_ref = None if current is None else current.data(0, Qt.ItemDataRole.UserRole)
        return next((r for r in rules if r.target == target_ref), rules[0] if rules else None)

    def refresh(self) -> None:
        project = self._window.document.project
        rule = self._selected_rule(project.constraint_rules)
        has_rule = rule is not None
        for widget in (self._op1_card, self._op_sym, self._op2_card, self._eq_sym, self._res_card):
            widget.setVisible(has_rule)
        self._delete_btn.setEnabled(has_rule)
        if rule is None:
            self._target_title.setText("尚无表达式约束")
            self._target_sub.setText("使用「添加约束」构建参数间代数关系")
            return
        labels = parameter_labels(project)
        values = evaluate_project_constraints(project)
        target_text = reference_label(rule.target, labels)
        self._target_title.setText(target_text)
        self._populate_formula_cards(rule, labels, values, target_text)

    def _populate_formula_cards(self, rule: api.ConstraintRule, labels, values, target_text: str) -> None:
        expr = rule.expression
        t_name = rule.target.parameter_name
        if len(expr.operands) == 2:
            self._target_sub.setText("由下列两个操作数计算")
            self._op2_card.show()
            self._op_sym.show()
            self._op1_lbl.setText(self._operand_caption(expr.operands[0], labels, values, t_name))
            self._op_sym.setText(OPERATOR_SYMBOLS.get(expr.op, expr.op))
            self._op2_lbl.setText(self._operand_caption(expr.operands[1], labels, values, t_name))
        else:
            self._target_sub.setText("直接绑定表达式")
            self._op1_lbl.setText(self._operand_caption(expr, labels, values, t_name))
            self._op_sym.hide()
            self._op2_card.hide()
        short_target = target_text.split("·")[-1].strip()
        self._res_lbl.setText(f"{short_target}     {format_internal_value(t_name, values.get(rule.target))}")
