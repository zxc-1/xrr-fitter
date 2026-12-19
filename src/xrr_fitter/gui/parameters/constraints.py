"""API-backed expression constraint editor and its builder dialog."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.accessibility import localize_standard_buttons
from xrr_fitter.gui.dialog_template import (
    dialog_layout,
    stacked_field,
    studio_dialog_footer,
    studio_info_banner,
    style_dialog_buttons,
)
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.parameters.constraint_text import (
    OPERATOR_TEXTS,
    OPERATOR_TOOLTIP,
    Labels,
    constraint_error_text,
    expression_item,
    expression_text,
    parameter_labels,
    reference_label,
)
from xrr_fitter.gui.sizing import CompactDoubleSpinBox
from xrr_fitter.gui.studio_icons import studio_icon
from xrr_fitter.gui.studio_relation_helpers import (
    StudioStatusPillTreeDelegate,
    eval_constraint_node,
    evaluate_project_constraints,
    format_internal_value,
)

# The binary operators the builder can reduce with; leaf operands ("ref",
# "const") are pushed directly and are never selected as an operator.
BINARY_OPERATORS = ("add", "sub", "mul", "div", "pow")


def _command_button(
    text: str,
    name: str,
    tooltip: str,
    slot: Callable[[], None],
    *,
    icon_name: str | None = None,
) -> QPushButton:
    button = QPushButton(text)
    button.setObjectName(name)
    button.setAccessibleName(text)
    button.setToolTip(tooltip)
    if icon_name is not None:
        button.setIcon(studio_icon(icon_name, role="body", size=15))
        button.setIconSize(QSize(15, 15))
    button.clicked.connect(slot)
    return button


def _reference_choices(combo: QComboBox, references: Sequence[api.ParameterReference], labels: Labels) -> None:
    for reference in references:
        combo.addItem(reference_label(reference, labels), reference)
        # 两个数据集里同名的层读起来一样，原始标识留在悬停提示里供分辨。
        combo.setItemData(combo.count() - 1, reference_label(reference), Qt.ItemDataRole.ToolTipRole)


class ConstraintEditor(QWidget):
    """Validate and commit complete constraint-rule sequences atomically."""

    constraints_changed = Signal(tuple)

    def __init__(self, document: ProjectDocument) -> None:
        super().__init__()
        self.document = document
        self._studio_hosted = False
        self.setObjectName("constraintEditor")
        self.tree = QTreeWidget()
        self.tree.setObjectName("constraintTree")
        self.tree.setAccessibleName("表达式约束列表")
        self.tree.setHeaderLabels(("目标参数", "表达式", "结果", "状态"))
        hdr = self.tree.header()
        hdr.setFixedHeight(37)
        hdr.setStretchLastSection(False)
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.tree.setColumnWidth(0, 215)
        self.tree.setColumnWidth(2, 132)
        self.tree.setColumnWidth(3, 142)
        hdr.model().setHeaderData(
            2,
            Qt.Orientation.Horizontal,
            int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            Qt.ItemDataRole.TextAlignmentRole,
        )
        self.tree.setItemDelegate(
            StudioStatusPillTreeDelegate(mono_col=2, pill_col=3, pill_role="accent", parent=self.tree)
        )

        self._table_wrap = QFrame(self)
        self._table_wrap.setObjectName("constraintTableWrap")
        wrap_box = QVBoxLayout(self._table_wrap)
        wrap_box.setContentsMargins(1, 1, 1, 1)
        wrap_box.setSpacing(0)
        wrap_box.addWidget(self.tree)

        self.error_label = QLabel()
        self.error_label.setObjectName("constraintValidationError")
        self.error_label.setAccessibleName("约束校验错误")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        self.add_button = QPushButton("添加约束")
        self.add_button.setObjectName("constraintAddRuleButton")
        self.add_button.setAccessibleName("添加参数约束")
        self.add_button.setToolTip("创建一条新的表达式约束")
        self.add_button.clicked.connect(self._add_rule)
        self.delete_button = QPushButton("删除约束")
        self.delete_button.setObjectName("constraintDeleteRuleButton")
        self.delete_button.setAccessibleName("删除参数约束")
        self.delete_button.setToolTip("删除当前选中的表达式约束")
        self.delete_button.clicked.connect(self._delete_selected_rule)
        commands = QHBoxLayout()
        commands.addWidget(self.add_button)
        commands.addWidget(self.delete_button)
        commands.addStretch(1)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(12)
        self._layout.addLayout(commands)
        self._layout.addWidget(self._table_wrap, 1)
        self._banner, _ = studio_info_banner(
            "约束关系使用内部单位。长度常数 70 Å 对应界面中的 7.00 nm。", kind="info", parent=self
        )
        self._layout.addWidget(self._banner)
        self._layout.addWidget(self.error_label)
        self._labels: tuple[object, dict[api.ParameterReference, str]] | None = None
        document.project_changed.connect(self._render)
        self._render()

    def set_studio_hosted(self, hosted: bool) -> None:
        self._studio_hosted = hosted
        self.tree.setRootIsDecorated(not hosted)
        self._layout.setContentsMargins(22, 12, 22, 16) if hosted else self._layout.setContentsMargins(0, 0, 0, 0)
        for btn in (self.add_button, self.delete_button):
            btn.setProperty("silentToolbarAlias", "true" if hosted else "false")
            if hosted:
                btn.setFixedSize(2, 2)
            else:
                btn.setMinimumSize(0, 0)
                btn.setMaximumSize(16777215, 16777215)
            theme.repolish(btn)
        self._render()

    @property
    def rules(self) -> tuple[api.ConstraintRule, ...]:
        return self.document.project.constraint_rules

    def apply_rules(self, rules) -> bool:
        """Commit ``rules``; a refusal is said on this page in Chinese and re-raised as is."""
        try:
            return self._publish(tuple(rules))
        except (TypeError, ValueError) as error:
            self.error_label.setText(constraint_error_text(error, self.labels()))
            self.error_label.show()
            raise

    def _publish(self, values: tuple[api.ConstraintRule, ...]) -> bool:
        current = self.document.project
        validated = api.validate_constraint_rules(current, values)
        updated = api.set_constraint_rules(current, validated)
        self.error_label.hide()
        if updated is current:
            return False
        self.document.replace_project(updated)
        self.constraints_changed.emit(updated.constraint_rules)
        return True

    def labels(self) -> dict[api.ParameterReference, str]:
        """每个参数引用的显示名，按决定显示名的那几项缓存。

        ``describe_parameters`` 要读源文件，而列表在每次 ``project_changed`` 都重画；显示名
        只随结构、仪器、拟合配置与数据集名变，改一个初值不该再把每个数据集读一遍。
        """
        project = self.document.project
        key = (
            project.fit_config,
            tuple(
                (dataset.dataset_id, dataset.display_name, dataset.source_sha256, dataset.structure, dataset.instrument)
                for dataset in project.datasets
            ),
        )
        if self._labels is None or self._labels[0] != key:
            self._labels = (key, parameter_labels(project))
        return self._labels[1]

    def remove_rule(self, target: api.ParameterReference) -> bool:
        retained = tuple(rule for rule in self.rules if rule.target != target)
        if len(retained) == len(self.rules):
            return False
        return self.apply_rules(retained)

    def eligible_targets(self, dataset_id: str) -> tuple[api.ParameterReference, ...]:
        """References a new rule may drive: continuous, free, and unclaimed.

        Mirrors ``SharingEditor.eligible_names`` (declared and not locked) and
        additionally drops integer parameters and parameters some rule already
        drives. Discrete topology cannot carry an analytic constraint tangent.
        """
        driven = {rule.target.parameter_name for rule in self.rules if rule.target.dataset_id == dataset_id}
        return tuple(
            api.ParameterReference(dataset_id, definition.name)
            for definition in api.describe_parameters(self.document.project, dataset_id)
            if not definition.locked
            and not definition.integer
            and not definition.constrained
            and definition.name not in driven
        )

    def eligible_sources(self, dataset_id: str) -> tuple[api.ParameterReference, ...]:
        """References usable as independent variables: any non-integer parameter.

        Integer parameters are excluded because the stage-split validator
        forbids them from acting as a constraint's independent variable.
        """
        return tuple(
            api.ParameterReference(dataset_id, definition.name)
            for definition in api.describe_parameters(self.document.project, dataset_id)
            if not definition.integer
        )

    def error_text(self) -> str:
        return self.error_label.text()

    def _add_rule(self) -> None:
        targets = tuple(
            reference
            for dataset in self.document.project.datasets
            for reference in self.eligible_targets(dataset.dataset_id)
        )
        sources = tuple(
            reference
            for dataset in self.document.project.datasets
            for reference in self.eligible_sources(dataset.dataset_id)
        )
        if not targets or not sources:
            self.error_label.setText("没有可用的目标参数或自变量参数")
            self.error_label.show()
            return
        committed = False

        def commit_rule(rule: api.ConstraintRule) -> None:
            nonlocal committed
            # 拒绝由对话框自己说：写进这一页的话，读者取消对话框之后页面上还挂着那句话。
            self._publish((*self.rules, rule))
            committed = True

        dialog = ConstraintDialog(
            targets,
            sources,
            self,
            commit_rule=commit_rule,
            labels=self.labels(),
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        if committed:
            return
        try:
            self.apply_rules((*self.rules, dialog.rule()))
        except (TypeError, ValueError):
            return

    def _delete_selected_rule(self) -> None:
        selected = self.tree.currentItem()
        if selected is None:
            self.error_label.setText("请先选择要删除的约束")
            self.error_label.show()
            return
        while selected.parent() is not None:
            selected = selected.parent()
        target = selected.data(0, Qt.ItemDataRole.UserRole)
        if isinstance(target, api.ParameterReference):
            try:
                self.remove_rule(target)
            except (TypeError, ValueError):
                return

    def _render(self, *_args) -> None:
        self.tree.clear()
        if not self.rules:
            return
        labels = self.labels()
        values = evaluate_project_constraints(self.document.project)
        for rule in self.rules:
            res_str = format_internal_value(rule.target.parameter_name, values.get(rule.target))
            parent = QTreeWidgetItem(
                (reference_label(rule.target, labels), expression_text(rule.expression, labels), res_str, "受约束")
            )
            parent.setData(0, Qt.ItemDataRole.UserRole, rule.target)
            # 原始标识留在悬停提示里：两个数据集里同名的层读起来一样。
            parent.setToolTip(0, reference_label(rule.target))
            parent.setToolTip(1, expression_text(rule.expression))
            for operand in rule.expression.operands:
                parent.addChild(expression_item(operand, labels))
            self.tree.addTopLevelItem(parent)
        if not self._studio_hosted:
            self.tree.expandAll()
        elif self.tree.topLevelItemCount() > 0:
            self.tree.setCurrentItem(self.tree.topLevelItem(0))


class ConstraintDialog(QDialog):
    """Build one constraint rule incrementally and commit it atomically."""

    def __init__(
        self,
        targets: Sequence[api.ParameterReference],
        sources: Sequence[api.ParameterReference],
        parent: QWidget | None = None,
        *,
        commit_rule: Callable[[api.ConstraintRule], None] | None = None,
        labels: Labels | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("constraintDialog")
        self.setWindowTitle("添加关系约束")
        self.setAccessibleName("添加关系约束")
        self.setModal(True)
        self._commit_rule = commit_rule
        self._labels: Labels = {} if labels is None else labels
        self._project = getattr(getattr(parent, "document", None), "project", None)
        self._rule: api.ConstraintRule | None = None
        self._stack: list[api.ConstraintNode] = []
        # 每一步之前的整栈快照：撤销一次运算要把它吃掉的两个操作数原样吐回来。
        self._history: list[tuple[api.ConstraintNode, ...]] = []
        self._build_inputs(targets, sources)
        self.add_constant_button = _command_button(
            "添加常数", "constraintAddConstantButton", "将当前常数压入表达式栈", self._push_constant
        )
        self.add_parameter_button = _command_button(
            "添加参数", "constraintAddParameterButton", "将选中的自变量参数压入表达式栈", self._push_parameter
        )
        self.add_operator_button = _command_button(
            "执行运算", "constraintAddOperatorButton", "弹出栈顶两个操作数并压入其运算结果", self._push_operator
        )
        self.undo_button = _command_button("撤销一步", "constraintUndoButton", "撤回上一次压栈或运算", self._undo)
        self.undo_button.setProperty("studioInlineLink", "true")
        self.clear_button = _command_button("清空", "constraintClearButton", "清空表达式栈（可撤销）", self._clear)
        self.clear_button.setProperty("studioInlineLink", "true")
        for btn in (self.add_constant_button, self.add_parameter_button, self.add_operator_button):
            btn.setMinimumSize(116, 38)
        self.expression_tree = QTreeWidget()
        self.expression_tree.setObjectName("constraintExpressionTree")
        self.expression_tree.setAccessibleName("表达式栈")
        self.expression_tree.setToolTip("当前构建中的表达式栈")
        self.expression_tree.setHeaderLabels(("类型", "内容"))
        self.expression_tree.setHeaderHidden(True)
        self.expression_tree.setColumnWidth(0, 72)
        self._stack_count_label = QLabel("栈顶   ·   0 项", self)
        self._stack_count_label.setProperty("mutedText", True)
        self._preview_value_label = QLabel("—", self)
        self._preview_value_label.setObjectName("constraintFormulaPreview")
        self.error_label = QLabel()
        self.error_label.setObjectName("constraintDialogError")
        self.error_label.setAccessibleName("约束构建错误")
        self.error_label.setToolTip("表达式构建或校验失败时显示的原因")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.setObjectName("constraintDialogButtons")
        localize_standard_buttons(self.buttons, confirm="添加约束")
        style_dialog_buttons(self.buttons)
        self.buttons.accepted.connect(self._accept_fields)
        self.buttons.rejected.connect(self.reject)
        self.target_input.currentIndexChanged.connect(self._update_preview_label)
        self._arrange()
        self._render_stack()

    def _build_inputs(
        self,
        targets: Sequence[api.ParameterReference],
        sources: Sequence[api.ParameterReference],
    ) -> None:
        self.target_input = QComboBox()
        self.target_input.setObjectName("constraintTargetInput")
        self.target_input.setAccessibleName("目标参数")
        self.target_input.setToolTip("约束驱动的目标参数")
        _reference_choices(self.target_input, targets, self._labels)
        self.source_input = QComboBox()
        self.source_input.setObjectName("constraintSourceInput")
        self.source_input.setAccessibleName("自变量参数")
        self.source_input.setToolTip("作为表达式操作数的自变量参数")
        _reference_choices(self.source_input, sources, self._labels)
        self.operator_input = QComboBox()
        self.operator_input.setObjectName("constraintOperatorInput")
        self.operator_input.setAccessibleName("运算符")
        self.operator_input.setToolTip(OPERATOR_TOOLTIP)
        for operator in BINARY_OPERATORS:
            self.operator_input.addItem(OPERATOR_TEXTS[operator], operator)
        self.constant_input = CompactDoubleSpinBox()
        self.constant_input.setObjectName("constraintConstantInput")
        self.constant_input.setAccessibleName("常数值")
        # 常数按内部单位参与运算：厚度与粗糙度是 Å，相对密度是比值。
        self.constant_input.setToolTip("要压入表达式栈的常数；厚度、粗糙度按 Å 计（1 nm = 10 Å），相对密度是比值")
        self.constant_input.setDecimals(8)
        self.constant_input.setSuffix(" Å")
        self.constant_input.setRange(-1e6, 1e6)

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt override
        return QSize(910, 732)

    def _build_left_builder_col(self) -> QVBoxLayout:
        left_col = QVBoxLayout()
        left_col.setSpacing(14)
        left_title = QLabel("构建表达式")
        left_title.setProperty("sectionHeader", True)
        left_col.addWidget(left_title)
        for caption, field, btn in (
            ("常数", self.constant_input, self.add_constant_button),
            ("自变量参数", self.source_input, self.add_parameter_button),
            ("运算符", self.operator_input, self.add_operator_button),
        ):
            row = QHBoxLayout()
            row.setSpacing(10)
            row.addWidget(field, 1)
            row.addWidget(btn)
            wrap = QWidget(self)
            wcol = QVBoxLayout(wrap)
            wcol.setContentsMargins(0, 0, 0, 0)
            wcol.setSpacing(6)
            lbl = QLabel(caption, wrap)
            lbl.setProperty("studioDialogFieldLabel", True)
            lbl.setBuddy(field)
            wcol.addWidget(lbl)
            wcol.addLayout(row)
            left_col.addWidget(wrap)
        left_col.addStretch(1)
        return left_col

    def _build_right_stack_col(self) -> QVBoxLayout:
        right_col = QVBoxLayout()
        right_col.setSpacing(10)
        right_title = QLabel("操作数栈")
        right_title.setProperty("sectionHeader", True)
        right_col.addWidget(right_title)
        stack_card = QFrame(self)
        stack_card.setProperty("substrateStackCard", "true")
        scol = QVBoxLayout(stack_card)
        scol.setContentsMargins(16, 12, 16, 14)
        scol.setSpacing(10)
        shead = QHBoxLayout()
        shead.addWidget(self._stack_count_label)
        shead.addStretch(1)
        shead.addWidget(self.undo_button)
        shead.addWidget(self.clear_button)
        scol.addLayout(shead)

        tree_wrap = QFrame(stack_card)
        tree_wrap.setObjectName("studioEvidenceTableWrap")
        twbox = QVBoxLayout(tree_wrap)
        twbox.setContentsMargins(1, 1, 1, 1)
        twbox.addWidget(self.expression_tree)
        scol.addWidget(tree_wrap, 1)

        p_div = QFrame(stack_card)
        p_div.setObjectName("studioDialogHeaderDivider")
        p_div.setFixedHeight(1)
        scol.addWidget(p_div)
        p_cap = QLabel("表达式预览", stack_card)
        p_cap.setProperty("mutedText", True)
        scol.addWidget(p_cap)
        scol.addWidget(self._preview_value_label)
        right_col.addWidget(stack_card, 1)
        return right_col

    def _arrange(self) -> None:
        for ctrl in (self.target_input, self.source_input, self.operator_input, self.constant_input):
            ctrl.setMinimumHeight(38)
        rule = QFrame(self)
        rule.setObjectName("studioDialogHeaderDivider")
        rule.setFixedHeight(1)
        v_rule = QFrame(self)
        v_rule.setObjectName("studioDialogHeaderDivider")
        v_rule.setFixedWidth(1)

        split = QHBoxLayout()
        split.setSpacing(22)
        split.addLayout(self._build_left_builder_col(), 1)
        split.addWidget(v_rule)
        split.addLayout(self._build_right_stack_col(), 1)

        self._info_banner, _ = studio_info_banner(
            "目标参数将由表达式计算。确认前请检查量纲和取值范围。",
            kind="info",
            parent=self,
        )
        f_rule, f_row, _ = studio_dialog_footer(self.buttons, "长度常数使用 Å", parent=self)
        layout = dialog_layout(self, "表达式栈构建   /   将栈顶归约为单个表达式后保存", 860, icon_name="link")
        layout.addWidget(stacked_field("目标参数", self.target_input))
        layout.addWidget(rule)
        layout.addLayout(split, 1)
        layout.addWidget(self._info_banner)
        layout.addWidget(self._error_banner)
        layout.addWidget(f_rule)
        layout.addWidget(f_row)

    def _push_constant(self) -> None:
        try:
            node = api.ConstraintNode("const", value=self.constant_input.value())
        except (TypeError, ValueError) as error:
            self._show_error(error)
            return
        self._replace_top(0, node)

    def _push_parameter(self) -> None:
        reference = self.source_input.currentData()
        if reference is None:
            self._show_error(ValueError("没有可用的自变量参数"))
            return
        self._replace_top(0, api.ConstraintNode("ref", reference=reference))

    def _push_operator(self) -> None:
        if len(self._stack) < 2:
            self._show_error(ValueError("运算符需要两个操作数"))
            return
        operator = self.operator_input.currentData()
        left, right = self._stack[-2], self._stack[-1]
        try:
            node = api.ConstraintNode(operator, operands=(left, right))
        except (TypeError, ValueError) as error:
            self._show_error(error)
            return
        self._replace_top(2, node)

    def _replace_top(self, count: int, node: api.ConstraintNode) -> None:
        """栈顶 ``count`` 个节点换成 ``node``，换之前记一份快照供撤销。"""
        self._history.append(tuple(self._stack))
        self._stack[len(self._stack) - count :] = [node]
        self._error_banner.hide()
        self.error_label.hide()
        self._info_banner.show()
        self._render_stack()

    def _undo(self) -> None:
        if not self._history:
            return
        self._stack = list(self._history.pop())
        self._error_banner.hide()
        self.error_label.hide()
        self._info_banner.show()
        self._render_stack()

    def _clear(self) -> None:
        if not self._stack:
            return
        self._history.append(tuple(self._stack))
        self._stack = []
        self._error_banner.hide()
        self.error_label.hide()
        self._info_banner.show()
        self._render_stack()

    def _build_rule(self) -> api.ConstraintRule:
        if not self._stack:
            raise ValueError("表达式不能为空")
        if len(self._stack) != 1:
            raise ValueError("表达式尚未归约为单个节点")
        target = self.target_input.currentData()
        if target is None:
            raise ValueError("必须选择目标参数")
        return api.ConstraintRule(target, self._stack[0])

    def _accept_fields(self) -> None:
        try:
            candidate = self._build_rule()
            if self._commit_rule is not None:
                self._commit_rule(candidate)
        except (TypeError, ValueError) as error:
            self._show_error(error)
            return
        self._rule = candidate
        self._error_banner.hide()
        self.error_label.hide()
        self.accept()

    def _show_error(self, error: Exception) -> None:
        self._info_banner.hide()
        self.error_label.setText(constraint_error_text(error, self._labels))
        self.error_label.show()
        self._error_banner.show()

    def _update_preview_label(self, *_args) -> None:
        target = self.target_input.currentData()
        lhs = self.target_input.currentText().split("·")[-1].strip() if self.target_input.count() else "目标参数"
        if not self._stack:
            self._preview_value_label.setText(f"{lhs}  =  —")
            return
        if len(self._stack) > 1:
            self._preview_value_label.setText(f"{lhs}  =  待归约（{len(self._stack)} 项）")
            return
        if isinstance(self._project, api.XrrProject) and isinstance(target, api.ParameterReference):
            computed = eval_constraint_node(self._stack[0], evaluate_project_constraints(self._project))
            if computed is not None:
                self._preview_value_label.setText(f"{lhs}  =  {format_internal_value(target.parameter_name, computed)}")
                return
        rhs = expression_text(self._stack[0], self._labels) if self._labels else f"{len(self._stack)} 项已归约"
        self._preview_value_label.setText(f"{lhs}  =  {rhs}")

    def _render_stack(self) -> None:
        self.expression_tree.clear()
        for node in self._stack:
            self.expression_tree.addTopLevelItem(expression_item(node, self._labels))
        self.expression_tree.expandAll()
        self._stack_count_label.setText(f"栈顶   ·   {len(self._stack)} 项")
        self.undo_button.setEnabled(bool(self._history))
        self.clear_button.setEnabled(bool(self._stack))
        self._update_preview_label()

    def rule(self) -> api.ConstraintRule:
        if self._rule is None:
            raise LookupError("constraint has not been confirmed")
        return self._rule
