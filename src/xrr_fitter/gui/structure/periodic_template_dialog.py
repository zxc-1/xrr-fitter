"""Select automatic import targets for an existing periodic structure."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QHeaderView, QLabel, QTreeWidget, QTreeWidgetItem, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui.dialog_template import dialog_layout, studio_dialog_footer, studio_info_banner
from xrr_fitter.gui.structure.fields import dialog_buttons


def template_targets(project: api.XrrProject, source: api.DatasetProject) -> tuple[api.DatasetProject, ...]:
    if project.batch_mode == "joint" or project.fit_config.batch_fit_mode == "custom-joint":
        return ()
    if project.measurement_preset is None or source.structure is None:
        return ()
    if not any(isinstance(item, api.PeriodicBlock) for item in source.structure.components):
        return ()
    return tuple(
        point
        for point in project.datasets
        if point.dataset_id != source.dataset_id and point.automation.role is not api.AutomaticRole.MANUAL
    )


def _stack_text(stack: api.StructureSpec | None) -> str:
    if stack is None:
        return "未建模"
    parts = []
    for item in stack.components:
        if isinstance(item, api.PeriodicBlock):
            cell = "/".join(layer.material.name for layer in item.layers)
            parts.append(f"({cell}) × {item.repeats}")
        else:
            parts.append(item.name)
    return " / ".join((*parts, f"{stack.backing.name} 基底"))


class PeriodicTemplateDialog(QDialog):
    def __init__(
        self,
        source: api.DatasetProject,
        targets: tuple[api.DatasetProject, ...],
        commit: Callable[[tuple[str, ...]], bool],
        parent: QWidget,
    ) -> None:
        super().__init__(parent)
        self._commit = commit
        self.setObjectName("periodicTemplateDialog")
        self.setWindowTitle("应用周期模板")
        self.setAccessibleName(self.windowTitle())
        layout = dialog_layout(self, "", 640, icon_name="link")
        summary = QLabel(f"模板来源：{source.dataset_id}   ·   {_stack_text(source.structure)}")
        summary.setObjectName("periodicTemplateSource")
        summary.setTextFormat(Qt.TextFormat.PlainText)
        summary.setWordWrap(True)
        layout.addWidget(summary)
        self._tree = QTreeWidget()
        self._tree.setObjectName("periodicTemplateTargets")
        self._tree.setAccessibleName("目标测点")
        self._tree.setHeaderLabels(("目标测点", "当前结构", "仪器"))
        self._tree.setRootIsDecorated(False)
        self._tree.header().setStretchLastSection(False)
        self._tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for point in targets:
            row = QTreeWidgetItem((point.dataset_id, _stack_text(point.structure), point.instrument.instrument_id))
            row.setCheckState(0, Qt.CheckState.Unchecked)
            for column in range(3):
                row.setToolTip(column, row.text(column))
            self._tree.addTopLevelItem(row)
        layout.addWidget(self._tree, 1)
        self._banner, self._error = studio_info_banner(kind="error", parent=self)
        self._error.setObjectName("periodicTemplateError")
        self._error.setTextFormat(Qt.TextFormat.PlainText)
        self._banner.hide()
        layout.addWidget(self._banner)
        buttons = dialog_buttons("periodicTemplateButtons")
        self._apply = buttons.button(QDialogButtonBox.StandardButton.Ok)
        self._apply.setText("应用模板")
        self._apply.setEnabled(False)
        buttons.accepted.connect(self._apply_selection)
        buttons.rejected.connect(self.reject)
        rule, bar, self._note = studio_dialog_footer(buttons, "已选 0 个测点", parent=self)
        layout.addWidget(rule)
        layout.addWidget(bar)
        self._tree.itemChanged.connect(self._selection_changed)

    def _selected(self) -> tuple[str, ...]:
        rows = (self._tree.topLevelItem(i) for i in range(self._tree.topLevelItemCount()))
        return tuple(row.text(0) for row in rows if row.checkState(0) == Qt.CheckState.Checked)

    def _selection_changed(self) -> None:
        count = len(self._selected())
        self._note.setText(f"已选 {count} 个测点")
        self._apply.setEnabled(count > 0)
        self._banner.hide()

    def _apply_selection(self) -> None:
        try:
            self._commit(self._selected())
        except (KeyError, OSError, TypeError, ValueError) as error:
            message = str(error).replace("incompatible automatic periodic members: ", "周期模型不兼容：")
            self._error.setText(f"未应用模板：{message}")
            self._banner.show()
            return
        self.accept()
