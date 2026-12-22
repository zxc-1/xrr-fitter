"""Modal form that builds one parameter prior through the public API only."""

from __future__ import annotations

from collections.abc import Callable
from math import log

from PySide6.QtCore import QSize
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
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
from xrr_fitter.gui.parameters.grouping import uses_nm
from xrr_fitter.gui.segmented import SegmentedControl
from xrr_fitter.gui.sizing import CompactDoubleSpinBox
from xrr_fitter.gui.studio_dialog_previews import PriorPdfPreviewWidget

# Per kind, the scalar labels in stored order. Unit annotations are added from
# the current declaration, while arity and admissibility remain API concerns.
PRIOR_FIELDS: dict[str, tuple[str, ...]] = {
    "uniform": (),
    "normal": ("均值  μ", "标准差  σ"),
    "lognormal": ("均值  μ (log)", "标准差  σ (log)"),
    "soft_range": ("下限", "上限", "软边界  σ"),
}

# The widest kind fixes how many reusable spin boxes the form owns; narrower
# kinds hide the surplus rather than rebuilding the layout on every switch.
MAX_PRIOR_FIELDS = max(map(len, PRIOR_FIELDS.values()))
ANGSTROM_PER_NM = 10.0


def _param_spin(name: str) -> QDoubleSpinBox:
    editor = CompactDoubleSpinBox()
    editor.setObjectName(name)
    editor.setDecimals(8)
    editor.setMinimumHeight(36)
    editor.setRange(-1_000_000.0, 1_000_000.0)
    return editor


def _prior_uses_nm(definition: api.ParameterDefinition) -> bool:
    """Use nm only when the prior itself lives in a physical length space."""
    return uses_nm(definition) and definition.transform != "roughness_fraction"


def _quantity_unit(definition: api.ParameterDefinition) -> str:
    if definition.transform == "roughness_fraction":
        return "分数"
    if _prior_uses_nm(definition):
        return "nm"
    return definition.unit


def _field_labels(
    definition: api.ParameterDefinition,
    kind: str,
) -> tuple[str, ...]:
    labels = PRIOR_FIELDS[kind]
    unit = _quantity_unit(definition)
    if not unit:
        return labels
    if kind == "lognormal":
        return (f"均值  μ (log {unit})", "标准差  σ (log)")
    if unit == "nm":
        return labels
    return tuple(f"{label} ({unit})" for label in labels)


def _to_persisted_parameters(
    definition: api.ParameterDefinition,
    kind: str,
    values: tuple[float, ...],
) -> tuple[float, ...]:
    if not _prior_uses_nm(definition):
        return values
    if kind == "lognormal":
        return (values[0] + log(ANGSTROM_PER_NM), values[1])
    return tuple(value * ANGSTROM_PER_NM for value in values)


def _to_display_parameters(
    definition: api.ParameterDefinition,
    prior: api.PriorSpec,
) -> tuple[float, ...]:
    values = prior.parameters
    if not _prior_uses_nm(definition):
        return values
    if prior.kind == "lognormal":
        return (values[0] - log(ANGSTROM_PER_NM), values[1])
    return tuple(value / ANGSTROM_PER_NM for value in values)


class PriorDialog(QDialog):
    """Collect a prior kind and its scalars, returning a validated PriorSpec."""

    def __init__(
        self,
        definition: api.ParameterDefinition,
        parent: QWidget | None = None,
        *,
        existing_prior: api.PriorSpec | None = None,
        commit_spec: Callable[[api.PriorSpec], object] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("priorDialog")
        self.setWindowTitle("编辑参数先验")
        self.setAccessibleName("编辑参数先验")
        self.setModal(True)
        self._definition = definition
        self._commit_spec = commit_spec
        self._spec: api.PriorSpec | None = None
        self.kind_select = QComboBox()
        self.kind_select.setObjectName("priorKindSelect")
        self.kind_select.addItems(tuple(PRIOR_FIELDS))
        self.kind_select.setFixedSize(2, 2)
        self.kind_select.setProperty("silentComboAlias", True)
        seg_specs = (
            ("uniform", "priorSegUniform", "均匀", "均匀先验"),
            ("normal", "priorSegNormal", "正态", "正态先验"),
            ("lognormal", "priorSegLognormal", "对数正态", "对数正态先验"),
            ("soft_range", "priorSegSoftRange", "软范围", "软范围先验"),
        )
        self.kind_segment = SegmentedControl(seg_specs, name="priorKindSegment", parent=self, studio=True)
        self.kind_segment.setFixedHeight(34)
        self.kind_segment.set_value("uniform")
        self.kind_segment.chosen.connect(self.kind_select.setCurrentText)
        self._labels = tuple(QLabel() for _ in range(MAX_PRIOR_FIELDS))
        for index, label in enumerate(self._labels):
            label.setObjectName(f"priorParamLabel{index}")
        self._params = tuple(_param_spin(f"priorParam{index}") for index in range(MAX_PRIOR_FIELDS))
        self._param_boxes = tuple(
            stacked_field("", editor, label=label, parent=self)
            for label, editor in zip(self._labels, self._params, strict=True)
        )
        self.pdf_preview = PriorPdfPreviewWidget(self)
        self.error_label = QLabel()
        self.error_label.setObjectName("priorDialogError")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.setObjectName("priorDialogButtons")
        localize_standard_buttons(self.buttons, confirm="应用先验")
        style_dialog_buttons(self.buttons)
        self.buttons.accepted.connect(self._accept_fields)
        self.buttons.rejected.connect(self.reject)
        self.kind_select.currentTextChanged.connect(self._sync_fields)
        for spin in self._params:
            spin.valueChanged.connect(self._refresh_preview)
        self._arrange()
        self._sync_fields(self.kind_select.currentText())
        if existing_prior is not None:
            self._load_existing(existing_prior)

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt override
        return QSize(738, 613)

    def _arrange(self) -> None:
        kind_row = QHBoxLayout()
        kind_row.setSpacing(0)
        kind_row.addWidget(self.kind_segment, 1)
        kind_row.addWidget(self.kind_select)
        fields_row = QHBoxLayout()
        fields_row.setSpacing(18)
        for box in self._param_boxes:
            fields_row.addWidget(box, 1)
        self._info_banner, _ = studio_info_banner(
            "先验分布与物理界限分别设置。预览显示当前分布形态与参数区间。",
            kind="info",
            parent=self,
        )
        unit = _quantity_unit(self._definition)
        subtitle = f"{self._definition.display_name}   /   显示单位 {unit or '无量纲'}"
        note = f"长度单位  {unit}" if unit == "nm" else (f"显示单位  {unit}" if unit else "无量纲先验")
        f_rule, f_row, _ = studio_dialog_footer(self.buttons, note, parent=self)
        layout = dialog_layout(self, subtitle, 700, icon_name="bell")
        layout.addLayout(kind_row)
        layout.addLayout(fields_row)
        layout.addWidget(self.pdf_preview)
        layout.addWidget(self._info_banner)
        layout.addWidget(self._error_banner)
        layout.addStretch(1)
        layout.addWidget(f_rule)
        layout.addWidget(f_row)

    def _display_bounds(self) -> tuple[float, float]:
        scale = 0.1 if _prior_uses_nm(self._definition) else 1.0
        return (self._definition.lower * scale, self._definition.upper * scale)

    def _refresh_preview(self, *_args: object) -> None:
        kind = self.kind_select.currentText()
        vals = tuple(editor.value() for editor in self._params[: len(PRIOR_FIELDS[kind])])
        self.pdf_preview.set_distribution(kind, vals, self._display_bounds())

    def _sync_fields(self, kind: str) -> None:
        if self.kind_segment.value() != kind:
            self.kind_segment.set_value(kind)
        labels = _field_labels(self._definition, kind)
        unit = _quantity_unit(self._definition)
        suffix = f" {unit}" if unit == "nm" and kind != "lognormal" else ""
        for index, (box, label, editor) in enumerate(zip(self._param_boxes, self._labels, self._params, strict=True)):
            active = index < len(labels)
            label.setText(labels[index] if active else "")
            editor.setSuffix(suffix if active else "")
            box.setVisible(active)
            label.setVisible(active)
            editor.setVisible(active)
        self._refresh_preview()

    def _load_existing(self, prior: api.PriorSpec) -> None:
        self.kind_select.setCurrentText(prior.kind)
        values = _to_display_parameters(self._definition, prior)
        for editor, value in zip(self._params, values, strict=False):
            editor.setValue(value)

    def _accept_fields(self) -> None:
        kind = self.kind_select.currentText()
        displayed = tuple(editor.value() for editor in self._params[: len(PRIOR_FIELDS[kind])])
        try:
            parameters = _to_persisted_parameters(self._definition, kind, displayed)
            spec = api.PriorSpec(kind, parameters)
            api.validate_parameter_priors(
                (self._definition,),
                (api.ParameterPrior(self._definition.name, spec),),
            )
            if self._commit_spec is not None:
                self._commit_spec(spec)
        except (OverflowError, TypeError, ValueError) as error:
            self.error_label.setText(str(error))
            self.error_label.show()
            self._error_banner.show()
            if not self.isVisible():
                self.show()
            return
        self._spec = spec
        self._error_banner.hide()
        self.error_label.hide()
        self.accept()

    def spec(self) -> api.PriorSpec | None:
        return self._spec


class TemporaryBoundsDialog(QDialog):
    """Preview a narrow window clipped to each current parameter boundary."""

    def __init__(self, preview, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("temporaryBoundsDialog")
        self.setWindowTitle("临时窄窗")
        self.setAccessibleName("临时窄窗")
        self.setModal(True)
        self._preview = preview
        self.percent_spin = QDoubleSpinBox()
        self.percent_spin.setObjectName("temporaryBoundsPercent")
        self.percent_spin.setRange(0.1, 100.0)
        self.percent_spin.setDecimals(1)
        self.percent_spin.setValue(5.0)
        self.percent_spin.setSuffix(" %")
        self.preview_table = QTableWidget(0, 4)
        self.preview_table.setObjectName("temporaryBoundsPreview")
        self.preview_table.setHorizontalHeaderLabels(("参数", "初值", "有效下限", "有效上限"))
        self.preview_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.preview_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        self.message = QLabel("按初值附近的比例生成窄窗，并与当前硬边界取交集。RANGE_ONLY 的 MCMC 先验保持不变。")
        self.message.setObjectName("temporaryBoundsMessage")
        self.message.setWordWrap(True)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.setObjectName("temporaryBoundsButtons")
        localize_standard_buttons(self.buttons, confirm="应用临时窄窗")
        style_dialog_buttons(self.buttons)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.percent_spin.valueChanged.connect(self._refresh)
        layout = QVBoxLayout(self)
        field_row = QHBoxLayout()
        field_row.addWidget(QLabel("窗口比例"))
        field_row.addWidget(self.percent_spin)
        field_row.addStretch(1)
        layout.addLayout(field_row)
        layout.addWidget(self.message)
        layout.addWidget(self.preview_table)
        layout.addWidget(self.buttons)
        self._refresh()

    def _refresh(self, *_args: object) -> None:
        rows = self._preview(self.percent_spin.value())
        self.preview_table.setRowCount(len(rows))
        valid_count = 0
        for row_index, (_name, label, initial, lower, upper, valid) in enumerate(rows):
            values = (
                label,
                f"{initial:.8g}",
                f"{lower:.8g}" if valid else "无解",
                f"{upper:.8g}" if valid else "无解",
            )
            for column, value in enumerate(values):
                self.preview_table.setItem(row_index, column, QTableWidgetItem(value))
            valid_count += int(valid)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(bool(rows) and valid_count == len(rows))
        if not rows:
            self.message.setText("当前没有可应用临时窄窗的自由结构参数。")
        elif valid_count != len(rows):
            self.message.setText("至少一个参数与当前边界没有可用交集；请调整比例或边界。")
