"""Atomic user input for one explicit cross-dataset sharing declaration."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui.accessibility import localize_standard_buttons
from xrr_fitter.gui.dialog_template import (
    dialog_layout,
    stacked_field,
    studio_dialog_footer,
    studio_info_banner,
    style_dialog_buttons,
)
from xrr_fitter.gui.studio_relation_helpers import definition_display_tuple

#: 服务层与模型层对共享规则的拒绝原文 → 屏上那句话。认不出的原样上屏：编一个原因比露出原文更糟。
SHARING_ERROR_TEXTS = {
    "sharing_key values must be unique": "共享组名称重复，每个共享组需要唯一的名称",
    "sharing coordinate has multiple ownership": "同一个参数不能同时属于两个共享组",
    "sharing rule references a missing dataset": "共享组引用了不存在的数据集",
}
CONSTRAINT_CONFLICT_PREFIX = "parameters are driven by both a sharing and a constraint rule: "

#: (参数名, 显示名) 按显示名列出；参数名留作数据，显示名给读者。
Choices = tuple[tuple[str, str], ...]


def sharing_error_text(error: BaseException, key: str | None = None) -> str:
    """把一次共享规则拒绝说成中文；``key`` 是对话框里正要添加的组名。"""
    message = str(error)
    if message == "sharing_key values must be unique" and key:
        return f"共享组名称「{key}」已存在，请换一个名称"
    if message.startswith(CONSTRAINT_CONFLICT_PREFIX):
        return f"这些参数已由约束驱动，不能再共享：{message[len(CONSTRAINT_CONFLICT_PREFIX) :]}"
    return SHARING_ERROR_TEXTS.get(message, message)


def _structure_summary(ds: api.DatasetProject) -> str:
    if ds.structure is None or not ds.structure.components:
        return "—"
    periodic = next((comp for comp in ds.structure.components if isinstance(comp, api.PeriodicBlock)), None)
    if periodic is not None:
        return f"{periodic.repeats} 周期"
    return f"{len(ds.structure.components)} 层"


def _resolve_parent_project(parent: QWidget | None) -> api.XrrProject | None:
    node = parent
    while node is not None:
        doc = getattr(node, "document", None)
        proj = getattr(doc, "project", None)
        if isinstance(proj, api.XrrProject):
            return proj
        node = node.parentWidget()
    return None


class SharingDialog(QDialog):
    """Validate and commit before closing, so rejected input remains editable."""

    def __init__(
        self,
        dataset_ids: tuple[str, ...],
        eligible_choices: Callable[[tuple[str, ...]], Choices],
        commit_rule: Callable[[api.SharingRule], None],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("sharingDialog")
        self.setWindowTitle("添加参数共享组")
        self.setAccessibleName("添加参数共享组")
        self.setModal(True)
        self.setMinimumWidth(440)
        self._project = _resolve_parent_project(parent)
        self._total_datasets = len(dataset_ids)
        self._eligible_choices = eligible_choices
        self._commit_rule = commit_rule
        self.key_input = QLineEdit()
        self.key_input.setObjectName("sharingKeyInput")
        self.key_input.setAccessibleName("共享组名称")
        self.key_input.setMinimumHeight(38)
        self.key_input.setPlaceholderText("例如 shared-thickness")
        self.parameter_input = QComboBox()
        self.parameter_input.setObjectName("sharingParameterInput")
        self.parameter_input.setAccessibleName("共享参数")
        self.parameter_input.setMinimumHeight(38)
        self._selected_badge = QLabel(f"0 / {self._total_datasets} 已选择", self)
        self._selected_badge.setObjectName("studioAccentPill")
        self._selected_badge.setFixedHeight(24)
        self._selected_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dataset_list = self._dataset_list(dataset_ids)
        self.error_label = QLabel()
        self.error_label.setObjectName("sharingDialogError")
        self.error_label.setAccessibleName("共享组校验错误")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self._arrange()
        self.dataset_list.itemChanged.connect(self._refresh_parameters)
        self.parameter_input.currentIndexChanged.connect(self._sync_dataset_values)
        self._refresh_parameters()

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt override
        return QSize(822, 682)

    def _dataset_list(self, dataset_ids: tuple[str, ...]) -> QTreeWidget:
        tree = QTreeWidget()
        tree.setObjectName("sharingDatasetList")
        tree.setAccessibleName("选择共享数据集，至少两个")
        tree.setColumnCount(4)
        tree.setHeaderLabels(("名称", "结构", "单位", "当前值"))
        tree.setRootIsDecorated(False)
        tree.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        hdr = tree.header()
        hdr.setFixedHeight(37)
        hdr.setStretchLastSection(False)
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        tree.setColumnWidth(1, 140)
        tree.setColumnWidth(2, 105)
        tree.setColumnWidth(3, 118)
        if hdr.model() is not None:
            hdr.model().setHeaderData(
                3,
                Qt.Orientation.Horizontal,
                int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
                Qt.ItemDataRole.TextAlignmentRole,
            )
        mono = QFont("Menlo")
        mono.setPixelSize(13)
        ds_map = {} if self._project is None else {ds.dataset_id: ds for ds in self._project.datasets}
        for dataset_id in dataset_ids:
            ds = ds_map.get(dataset_id)
            title = ds.display_name if ds is not None else dataset_id
            struct_txt = _structure_summary(ds) if ds is not None else "—"
            item = QTreeWidgetItem((title, struct_txt, "—", "—"))
            item.setData(0, Qt.ItemDataRole.UserRole, dataset_id)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(0, Qt.CheckState.Unchecked)
            item.setTextAlignment(3, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            item.setFont(3, mono)
            for col in range(4):
                item.setSizeHint(col, QSize(0, 48))
            tree.addTopLevelItem(item)
        vis_rows = max(2, min(4, len(dataset_ids)))
        tree.setFixedHeight(37 + vis_rows * 48 + 4)
        return tree

    def _arrange(self) -> None:
        top_row = QHBoxLayout()
        top_row.setSpacing(18)
        top_row.addWidget(stacked_field("共享组名称", self.key_input), 1)
        top_row.addWidget(stacked_field("共同自由参数", self.parameter_input), 1)

        ds_header = QHBoxLayout()
        ds_title = QLabel("数据集", self)
        ds_title.setProperty("sectionHeader", True)
        ds_header.addWidget(ds_title)
        ds_header.addStretch(1)
        ds_header.addWidget(self._selected_badge)

        table_wrap = QFrame(self)
        table_wrap.setObjectName("studioEvidenceTableWrap")
        table_wrap.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        wbox = QVBoxLayout(table_wrap)
        wbox.setContentsMargins(1, 1, 1, 1)
        wbox.setSpacing(0)
        wbox.addWidget(self.dataset_list)

        self._info_banner, _ = studio_info_banner(
            "固定、受约束或已加入共享组的参数会从列表中排除。",
            kind="info",
            parent=self,
        )
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.setObjectName("sharingDialogButtons")
        localize_standard_buttons(self.buttons, confirm="添加共享")
        style_dialog_buttons(self.buttons)
        self.buttons.accepted.connect(self._accept_fields)
        self.buttons.rejected.connect(self.reject)
        f_rule, f_row, self._footer_note = studio_dialog_footer(self.buttons, "已选 0 个数据集", parent=self)
        layout = dialog_layout(self, "联合拟合   /   选择至少两个数据集", 780, icon_name="link")
        layout.addLayout(top_row)
        layout.addLayout(ds_header)
        layout.addWidget(table_wrap)
        layout.addWidget(self._info_banner)
        layout.addWidget(self._error_banner)
        layout.addStretch(1)
        layout.addWidget(f_rule)
        layout.addWidget(f_row)

    def _selected_ids(self) -> tuple[str, ...]:
        items = (self.dataset_list.topLevelItem(row) for row in range(self.dataset_list.topLevelItemCount()))
        return tuple(
            item.data(0, Qt.ItemDataRole.UserRole) for item in items if item.checkState(0) == Qt.CheckState.Checked
        )

    def _sync_dataset_values(self, *_args) -> None:
        if self._project is None:
            return
        param_name = self.parameter_input.currentData()
        blocker = self.dataset_list.blockSignals(True)
        try:
            for row in range(self.dataset_list.topLevelItemCount()):
                item = self.dataset_list.topLevelItem(row)
                ds_id = item.data(0, Qt.ItemDataRole.UserRole)
                if not isinstance(param_name, str) or not isinstance(ds_id, str):
                    item.setText(2, "—")
                    item.setText(3, "—")
                    continue
                _, unit, current, _, _ = definition_display_tuple(self._project, ds_id, param_name)
                item.setText(2, unit or "—")
                item.setText(3, current)
        finally:
            self.dataset_list.blockSignals(blocker)

    def _refresh_parameters(self, *_args) -> None:
        selected = self._selected_ids()
        self._selected_badge.setText(f"{len(selected)} / {self._total_datasets} 已选择")
        self._footer_note.setText(f"已选 {len(selected)} 个数据集")
        previous = self.parameter_input.currentData()
        self.parameter_input.clear()
        try:
            choices = self._eligible_choices(selected)
        except (OSError, KeyError, TypeError, ValueError) as error:
            self._show_error(str(error))
            return
        for name, label in choices:
            self.parameter_input.addItem(label, name)
            # 两层同名时显示名会重复；原名放在悬停里，读者仍分得清是哪一个。
            self.parameter_input.setItemData(self.parameter_input.count() - 1, name, Qt.ItemDataRole.ToolTipRole)
        index = self.parameter_input.findData(previous)
        if index >= 0:
            self.parameter_input.setCurrentIndex(index)
        self._sync_dataset_values()
        self._error_banner.hide()
        self.error_label.hide()
        self._info_banner.show()

    def _rule(self) -> api.SharingRule:
        key = self.key_input.text().strip()
        if not key:
            raise ValueError("共享组名称不能为空")
        identifiers = self._selected_ids()
        if len(identifiers) < 2:
            raise ValueError("请至少选择两个数据集")
        name = self.parameter_input.currentData()
        if name is None:
            raise ValueError("选中的数据集没有共同的可共享自由参数")
        return api.SharingRule(key, tuple(api.ParameterReference(identifier, name) for identifier in identifiers))

    def _accept_fields(self) -> None:
        try:
            self._commit_rule(self._rule())
        except (TypeError, ValueError) as error:
            self._show_error(sharing_error_text(error, self.key_input.text().strip()))
            return
        self._error_banner.hide()
        self.error_label.hide()
        self.accept()

    def _show_error(self, text: str) -> None:
        self._info_banner.hide()
        self.error_label.setText(text)
        self.error_label.show()
        self._error_banner.show()
