"""Inspect and manage anonymous records in the explicitly configured local library."""

from __future__ import annotations

import json
from html import escape

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialogButtonBox,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui.dialog_template import StyledDialog, widget_available_geometry
from xrr_fitter.gui.studio_icons import studio_icon


def _scope(record: api.FitHistoryRecord) -> str:
    return f"联合组（{len(record.members)} 个成员）" if record.kind == "joint" else "单曲线"


def _evidence(record: api.FitHistoryRecord) -> str:
    features = record.matching_features
    lines = [
        f"记录：{record.record_id}    运行：{record.run_id}",
        f"物理签名：{record.model_signature.get('key', '未记录')}",
        f"噪声模型：{features.get('noise_model', '未记录')}",
        f"算法：{record.algorithm_version}    质量判据：{record.quality_version}",
    ]
    if "q_min" in features and "q_max" in features:
        lines.append(f"q 范围：{features['q_min']} 至 {features['q_max']} Å⁻¹")
    if record.kind == "joint":
        lines.append("联合成员：" + "、".join(record.members))
        lines.append("共享参数：" + "、".join(record.shared_parameters))
    lines.append("\n拟合值")
    for name, value in record.parameters.items():
        unit = record.parameter_metadata.get(name, {}).get("unit", "")
        lines.append(f"{name} = {value:.9g} {unit}".rstrip())
    for title, details in (
        ("匹配特征", features),
        ("质量摘要", record.quality_summary),
        ("匿名来源", record.source_summary),
        ("模型与仪器", record.model_signature),
        ("约束", record.constraints),
        ("参数定义", record.parameter_metadata),
    ):
        if details:
            lines.extend((f"\n{title}", json.dumps(details, ensure_ascii=False, indent=2)))
    return "\n".join(lines)


class FitHistoryDialog(StyledDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(
            "本机拟合历史",
            parent=parent,
            icon_name="database",
            buttons=QDialogButtonBox.StandardButton.Close,
            flat_body=True,
        )
        self.setObjectName("fitHistoryDialog")
        self._records: tuple[api.FitHistoryRecord, ...] = ()
        self.table = QTableWidget(0, 4, self)
        self.table.setObjectName("fitHistoryTable")
        self.table.setAccessibleName("本机拟合历史记录")
        self.table.setHorizontalHeaderLabels(("匿名记录", "范围", "物理签名", "状态"))
        self.table.verticalHeader().hide()
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.body_layout.addWidget(self.table, 2)
        self.body_layout.addWidget(QLabel("匹配依据", self))
        self.evidence = QPlainTextEdit(self)
        self.evidence.setObjectName("historyMatchEvidence")
        self.evidence.setAccessibleName("匹配依据")
        self.evidence.setReadOnly(True)
        self.body_layout.addWidget(self.evidence, 3)
        self.status = QLabel(self)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.body_layout.addWidget(self.status)
        self.exclude_button = self._action("excludeFitHistoryButton", "排除复用", "eye_off")
        self.exclude_button.setToolTip("从所有项目的自动查找中永久排除此条记录，保留内容")
        self.exclude_button.clicked.connect(self._exclude)
        self.delete_button = self._action("deleteFitHistoryButton", "删除记录", "trash")
        self.delete_button.clicked.connect(self._delete)
        self._action("rebuildFitHistoryButton", "重建索引", "reset").clicked.connect(self._rebuild)
        self.table.itemSelectionChanged.connect(self._show_selection)
        self._reload()
        available = widget_available_geometry(self)
        self.resize(min(780, int(available.width() * 0.9)), min(620, int(available.height() * 0.9)))

    def _action(self, name: str, text: str, icon: str) -> QPushButton:
        button = QPushButton(studio_icon(icon), text, self)
        button.setObjectName(name)
        button.setAutoDefault(False)
        self.button_box.addButton(button, QDialogButtonBox.ButtonRole.ActionRole)
        return button

    def _reload(self, message: str = "") -> None:
        previous = self.table.currentRow()
        try:
            self._records = api.list_fit_history()
        except (OSError, TypeError, ValueError) as error:
            self._records = ()
            message = f"历史读取失败：{error}"
        with QSignalBlocker(self.table):
            self.table.setRowCount(0)
            self.table.setRowCount(len(self._records))
            for row, record in enumerate(self._records):
                self._populate_row(row, record)
            if self._records:
                self.table.selectRow(min(max(0, previous), len(self._records) - 1))
        self._show_selection()
        if not self._records and message:
            self.evidence.setPlainText(message)
        self.status.setText(message if self._records else "")

    def _populate_row(self, row: int, record: api.FitHistoryRecord) -> None:
        state = "已排除" if record.excluded else "已留档"
        signature = record.model_signature.get("key", "未记录")
        for column, text in enumerate((record.record_id, _scope(record), str(signature), state)):
            item = QTableWidgetItem(text)
            item.setToolTip(escape(text))
            self.table.setItem(row, column, item)

    def _selected(self) -> api.FitHistoryRecord | None:
        rows = self.table.selectionModel().selectedRows()
        return self._records[rows[0].row()] if rows else None

    def _show_selection(self) -> None:
        record = self._selected()
        self.exclude_button.setEnabled(record is not None and not record.excluded)
        self.delete_button.setEnabled(record is not None)
        empty = "未选中记录" if self._records else "暂无历史记录"
        self.evidence.setPlainText(_evidence(record) if record is not None else empty)

    def _exclude(self) -> None:
        record = self._selected()
        if record is None:
            return
        try:
            changed = api.exclude_fit_history(record.record_id)
        except (OSError, TypeError, ValueError) as error:
            self.status.setText(f"排除失败：{error}")
            return
        self._reload("已从本机历史复用中排除" if changed else "该记录已变更")

    def _delete(self) -> None:
        record = self._selected()
        if record is None:
            return
        answer = QMessageBox.question(
            self,
            "确认删除本机历史",
            f"从本机历史永久删除记录 {escape(record.record_id)}（{_scope(record)}）？\n"
            "这会影响所有项目的历史查找，不会修改项目文件。此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            changed = api.delete_fit_history(record.record_id, confirmed=True)
        except (OSError, TypeError, ValueError) as error:
            self.status.setText(f"删除失败：{error}")
            return
        self._reload("已删除本机历史记录" if changed else "该记录已变更")

    def _rebuild(self) -> None:
        try:
            count = api.rebuild_fit_history_index()
        except (OSError, TypeError, ValueError) as error:
            self.status.setText(f"重建索引失败：{error}")
            return
        self._reload(f"已重建索引，共 {count} 条记录")
