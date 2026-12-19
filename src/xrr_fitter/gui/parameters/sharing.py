"""API-backed joint-parameter sharing rule editor."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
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
from xrr_fitter.gui.dialog_template import studio_info_banner
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.parameters.sharing_dialog import Choices, SharingDialog, sharing_error_text
from xrr_fitter.gui.studio_relation_helpers import StudioStatusPillTreeDelegate, definition_display_tuple

#: 只有一个数据集时没有可以共享的对象，按钮置灰并说清缺什么。
SINGLE_DATASET_TOOLTIP = "共享需要至少两个数据集；导入第二个数据集后可用"
ADD_TOOLTIP = "选择数据集及共同自由参数，创建共享组"


class SharingEditor(QWidget):
    """Validate and commit complete sharing-rule sequences atomically."""

    rules_changed = Signal(tuple)

    def __init__(self, document: ProjectDocument) -> None:
        super().__init__()
        self.document = document
        self._studio_hosted = False
        self.setObjectName("sharingEditor")
        self.tree = QTreeWidget()
        self.tree.setObjectName("sharingTree")
        self.tree.setAccessibleName("参数共享组列表")
        self.tree.setRootIsDecorated(False)
        self.tree.setUniformRowHeights(True)
        self.tree.setHeaderLabels(("共享组", "共同自由参数", "数据集", "当前值", "状态"))
        hdr = self.tree.header()
        hdr.setFixedHeight(37)
        hdr.setStretchLastSection(False)
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.tree.setColumnWidth(3, 128)
        self.tree.setColumnWidth(4, 138)
        hdr.model().setHeaderData(
            3,
            Qt.Orientation.Horizontal,
            int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            Qt.ItemDataRole.TextAlignmentRole,
        )
        self.tree.setItemDelegate(
            StudioStatusPillTreeDelegate(mono_col=3, pill_col=4, pill_role="green", parent=self.tree)
        )

        self._table_wrap = QFrame(self)
        self._table_wrap.setObjectName("sharingTableWrap")
        wrap_box = QVBoxLayout(self._table_wrap)
        wrap_box.setContentsMargins(1, 1, 1, 1)
        wrap_box.setSpacing(0)
        wrap_box.addWidget(self.tree)

        self.error_label = QLabel()
        self.error_label.setObjectName("sharingValidationError")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(12)
        self._layout.addLayout(self._commands())
        self._hint = QLabel("选择至少两个数据集中的同名自由参数建立共享组；共享规则在联合拟合中生效。")
        self._hint.setWordWrap(True)
        self._layout.addWidget(self._hint)
        self._layout.addWidget(self._table_wrap, 1)
        self._banner, _ = studio_info_banner(
            "编辑共享参数会影响组内全部成员。标度与本底可独立拟合。", kind="info", parent=self
        )
        self._layout.addWidget(self._banner)
        self._layout.addWidget(self.error_label)
        document.project_changed.connect(self._render)
        self._render()

    def set_studio_hosted(self, hosted: bool) -> None:
        self._studio_hosted = hosted
        self._hint.setVisible(not hosted)
        self._layout.setContentsMargins(22, 12, 22, 16) if hosted else self._layout.setContentsMargins(0, 0, 0, 0)
        for btn in (self.add_button, self.delete_button):
            btn.setProperty("silentToolbarAlias", "true" if hosted else "false")
            if hosted:
                btn.setFixedSize(2, 2)
            else:
                btn.setMinimumSize(0, 0)
                btn.setMaximumSize(16777215, 16777215)
            theme.repolish(btn)
        if hosted and self.tree.topLevelItemCount() > 0 and self.tree.currentItem() is None:
            self.tree.setCurrentItem(self.tree.topLevelItem(0))

    def _commands(self) -> QHBoxLayout:
        self.add_button = QPushButton("添加共享")
        self.add_button.setObjectName("sharingAddRuleButton")
        self.add_button.setAccessibleName("添加参数共享组")
        self.add_button.setToolTip(ADD_TOOLTIP)
        self.add_button.clicked.connect(self._add_rule)
        self.delete_button = QPushButton("删除共享")
        self.delete_button.setObjectName("sharingDeleteRuleButton")
        self.delete_button.setAccessibleName("删除参数共享组")
        self.delete_button.setToolTip("删除当前选中的共享组，不删除数据集")
        self.delete_button.clicked.connect(self._delete_selected_rule)
        commands = QHBoxLayout()
        commands.addWidget(self.add_button)
        commands.addWidget(self.delete_button)
        commands.addStretch(1)
        return commands

    @property
    def rules(self) -> tuple[api.SharingRule, ...]:
        return self.document.project.sharing_rules

    def apply_rules(self, rules) -> bool:
        """Commit ``rules``; a refusal is said on this page in Chinese and re-raised as is."""
        try:
            return self._publish(tuple(rules))
        except (TypeError, ValueError) as error:
            self.error_label.setText(sharing_error_text(error))
            self.error_label.show()
            raise

    def _publish(self, values: tuple[api.SharingRule, ...]) -> bool:
        current = self.document.project
        validated = api.validate_sharing_rules(current, values)
        updated = api.set_sharing_rules(current, validated)
        self.error_label.hide()
        if updated is current:
            return False
        self.document.replace_project(updated)
        self.rules_changed.emit(updated.sharing_rules)
        return True

    def remove_rule(self, sharing_key: str) -> bool:
        retained = tuple(rule for rule in self.rules if rule.sharing_key != sharing_key)
        if len(retained) == len(self.rules):
            return False
        return self.apply_rules(retained)

    def eligible_names(self, dataset_ids) -> tuple[str, ...]:
        return tuple(name for name, _label in self.eligible_choices(dataset_ids))

    def eligible_choices(self, dataset_ids) -> Choices:
        """各数据集都还能共享的参数，(参数名, 显示名)。显示名取第一个数据集的声明。"""
        identifiers = tuple(dataset_ids)
        if len(identifiers) < 2:
            return ()
        available = tuple(self._available(dataset_id) for dataset_id in identifiers)
        common = set.intersection(*(set(labels) for labels in available))
        return tuple((name, available[0][name]) for name in sorted(common))

    def _available(self, dataset_id: str) -> dict[str, str]:
        owned = {
            member.parameter_name for rule in self.rules for member in rule.members if member.dataset_id == dataset_id
        }
        return {
            definition.name: definition.display_name
            for definition in api.describe_parameters(self.document.project, dataset_id)
            if not definition.locked and not definition.constrained and definition.name not in owned
        }

    def _add_rule(self) -> None:
        dialog = SharingDialog(
            tuple(dataset.dataset_id for dataset in self.document.project.datasets),
            self.eligible_choices,
            self._commit_rule,
            self,
        )
        dialog.exec()
        dialog.deleteLater()

    def _commit_rule(self, rule: api.SharingRule) -> None:
        # 拒绝由对话框自己说：写进这一页的话，读者取消对话框之后页面上还挂着那句英文。
        self._publish((*self.rules, rule))

    def _delete_selected_rule(self) -> None:
        selected = self.tree.currentItem()
        if selected is None:
            self.error_label.setText("请先选择要删除的共享组")
            self.error_label.show()
            return
        try:
            self.remove_rule(selected.data(0, Qt.ItemDataRole.UserRole))
        except (TypeError, ValueError):
            return

    def error_text(self) -> str:
        return self.error_label.text()

    def _render(self, *_args) -> None:
        project = self.document.project
        shareable = len(project.datasets) >= 2
        self.add_button.setEnabled(shareable)
        self.add_button.setToolTip(ADD_TOOLTIP if shareable else SINGLE_DATASET_TOOLTIP)
        ds_names = {d.dataset_id: (d.display_name or d.dataset_id) for d in project.datasets}
        self.tree.clear()
        for rule in self.rules:
            first = rule.members[0]
            qty, _unit, cur_str, _lo, _hi = definition_display_tuple(project, first.dataset_id, first.parameter_name)
            datasets_text = ", ".join(ds_names.get(m.dataset_id, m.dataset_id) for m in rule.members)
            item = QTreeWidgetItem((rule.sharing_key, qty, datasets_text, cur_str, "已共享"))
            item.setData(0, Qt.ItemDataRole.UserRole, rule.sharing_key)
            self.tree.addTopLevelItem(item)
        if self._studio_hosted and self.tree.topLevelItemCount() > 0:
            self.tree.setCurrentItem(self.tree.topLevelItem(0))
