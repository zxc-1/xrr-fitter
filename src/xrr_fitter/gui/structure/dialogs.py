"""Modal forms that build one complete immutable layer, gradient layer or backing.

The periodic block has its own form (``periodic_dialog``); the input parts all of
them share live in ``fields``.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QDialog,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui.accessibility import localize_standard_buttons
from xrr_fitter.gui.dialog_template import dialog_layout, stacked_field, studio_dialog_footer, studio_info_banner
from xrr_fitter.gui.structure.fields import (
    NominalDensity,
    density_editor,
    dialog_buttons,
    number_editor,
    show_rejection,
    table_cell,
)
from xrr_fitter.gui.studio_dialog_previews import GradientSldPreviewWidget, TransitionPreviewWidget
from xrr_fitter.gui.studio_widgets import ToggleSwitch

# 梯度层的 SLD 按 10⁻⁶ Å⁻² 输入，和 SLD 剖面图的纵轴同一个单位。
SLD_DISPLAY_SCALE = 1e6


class LayerDialog(QDialog):
    """Collect one formula-backed layer using nm for visible lengths."""

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        commit_layer: Callable[[api.LayerSpec], object] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("layerDialog")
        self.setWindowTitle("添加普通层")
        self.setAccessibleName("添加普通层")
        self.setModal(True)
        self._commit_layer = commit_layer
        self._layer: api.LayerSpec | None = None
        self.name_editor = QLineEdit()
        self.name_editor.setObjectName("layerNameInput")
        self.name_editor.setMinimumHeight(38)
        self.formula_editor = QLineEdit()
        self.formula_editor.setObjectName("layerFormulaInput")
        self.formula_editor.setMinimumHeight(38)
        self.density_editor = density_editor("layerDensityInput")
        self.density_editor.setSuffix(" g/cm³")
        self._density = NominalDensity(self.formula_editor, self.density_editor)
        self.thickness_editor = number_editor("layerThicknessInput", 0.2, 1.0)
        self.thickness_editor.setSuffix(" nm")
        self.roughness_editor = number_editor("layerRoughnessInput", 0.0)
        self.roughness_editor.setSuffix(" nm")
        self.transition_toggle = ToggleSwitch()
        self.transition_toggle.setObjectName("layerTransitionToggle")
        self.transition_toggle.setAccessibleName("启用界面过渡")
        self.transition_toggle.setToolTip("用可归一化的过渡函数族替代 Névot-Croce 粗糙度")
        self.microslab_editor = number_editor("layerMicroslabInput", 0.001, 0.1)
        self.microslab_editor.setSuffix(" nm")
        for spin in (self.density_editor, self.thickness_editor, self.roughness_editor, self.microslab_editor):
            spin.setMinimumHeight(38)
        self.branch_table = QTableWidget(2, 3)
        self.branch_table.setObjectName("layerTransitionTable")
        self.branch_table.setHorizontalHeaderLabels(("过渡类型", "权重", "宽度 (nm)"))
        self.branch_table.horizontalHeader().setFixedHeight(37)
        self.branch_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.branch_table.verticalHeader().setVisible(False)
        self.branch_table.verticalHeader().setDefaultSectionSize(46)
        self.branch_table.setShowGrid(False)
        self.branch_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.branch_table.setFixedHeight(37 + 2 * 46 + 2)
        for row_idx, defaults in enumerate((("erf", "0.700", "0.300"), ("linear", "0.300", "0.120"))):
            for col_idx, val in enumerate(defaults):
                item = QTableWidgetItem(val)
                if col_idx > 0:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.branch_table.setItem(row_idx, col_idx, item)
        self.transition_preview = TransitionPreviewWidget(self)
        self._weight_sum_lbl = QLabel("1.000", self)
        self._weight_sum_lbl.setObjectName("studioFreeCount")
        self.error_label = QLabel()
        self.error_label.setObjectName("layerDialogError")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self.buttons = dialog_buttons("layerDialogButtons")
        localize_standard_buttons(self.buttons, confirm="添加膜层")
        self.buttons.accepted.connect(self._accept_fields)
        self.buttons.rejected.connect(self.reject)
        self.transition_toggle.toggled.connect(self._sync_transition_inputs)
        self.branch_table.itemChanged.connect(self._refresh_transition_preview)
        self._arrange()
        self._sync_transition_inputs(False)

    def _arrange(self) -> None:
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        top_grid = QGridLayout()
        top_grid.setHorizontalSpacing(14)
        top_grid.setVerticalSpacing(12)
        top_grid.addWidget(stacked_field("膜层名称", self.name_editor), 0, 0)
        top_grid.addWidget(stacked_field("材料化学式", self.formula_editor), 0, 1)

        geom_row = QHBoxLayout()
        geom_row.setSpacing(18)
        geom_row.addWidget(stacked_field("厚度  d", self.thickness_editor), 1)
        geom_row.addWidget(stacked_field("密度  ρ", self.density_editor), 1)
        geom_row.addWidget(stacked_field("粗糙度  σ", self.roughness_editor), 1)

        rule = QFrame(self)
        rule.setObjectName("studioDialogHeaderDivider")
        rule.setFixedHeight(1)

        toggle_row = QHBoxLayout()
        toggle_lbl = QLabel("界面过渡")
        toggle_lbl.setProperty("sectionHeader", True)
        toggle_lbl.setBuddy(self.transition_toggle)
        toggle_row.addWidget(toggle_lbl)
        toggle_row.addStretch(1)
        toggle_row.addWidget(self.transition_toggle)

        self._transition_hint = QLabel("默认用粗糙度描述界面。开启过渡后可设置分支、权重与切片上限。")
        self._transition_hint.setProperty("mutedText", True)

        self._transition_box = QWidget(self)
        trans_box_layout = QVBoxLayout(self._transition_box)
        trans_box_layout.setContentsMargins(0, 0, 0, 0)
        trans_box_layout.setSpacing(14)
        trans_cols = QHBoxLayout()
        trans_cols.setSpacing(20)
        left_trans = QVBoxLayout()
        left_trans.setSpacing(12)
        left_trans.addWidget(stacked_field("切片上限", self.microslab_editor))
        left_trans.addWidget(self.transition_preview)
        trans_cols.addLayout(left_trans)

        right_trans = QVBoxLayout()
        right_trans.setSpacing(10)
        branch_wrap = QFrame(self._transition_box)
        branch_wrap.setObjectName("studioEvidenceTableWrap")
        branch_wrap.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        bw_box = QVBoxLayout(branch_wrap)
        bw_box.setContentsMargins(1, 1, 1, 1)
        bw_box.setSpacing(0)
        bw_box.addWidget(self.branch_table)
        right_trans.addWidget(branch_wrap)
        w_row = QHBoxLayout()
        w_cap = QLabel("总权重", self._transition_box)
        w_cap.setProperty("mutedText", True)
        w_row.addWidget(w_cap)
        w_row.addStretch(1)
        w_row.addWidget(self._weight_sum_lbl)
        right_trans.addLayout(w_row)
        trans_cols.addLayout(right_trans, 1)

        info_banner, _ = studio_info_banner(
            "过渡函数已定义界面宽度。启用后，粗糙度输入框会锁定。",
            kind="info",
            parent=self._transition_box,
        )
        trans_box_layout.addLayout(trans_cols)
        trans_box_layout.addWidget(info_banner)

        f_rule, f_bar, _ = studio_dialog_footer(self.buttons, "显示长度单位为 nm", parent=self)
        layout = dialog_layout(self, "样品结构   /   在选中层下方插入", 782, icon_name="stack")
        layout.addLayout(top_grid)
        layout.addLayout(geom_row)
        layout.addWidget(rule)
        layout.addLayout(toggle_row)
        layout.addWidget(self._transition_hint)
        layout.addWidget(self._transition_box)
        layout.addWidget(self._error_banner)
        layout.addStretch(1)
        layout.addWidget(f_rule)
        layout.addWidget(f_bar)
        self._sync_transition_inputs(self.transition_toggle.isChecked())

    def _refresh_transition_preview(self, *_args: object) -> None:
        parsed: list[tuple[str, float, float]] = []
        for row in range(self.branch_table.rowCount()):
            cells = [self.branch_table.item(row, col) for col in range(3)]
            if any(c is None or not c.text().strip() for c in cells):
                continue
            try:
                parsed.append((cells[0].text().strip(), float(cells[1].text()), float(cells[2].text())))
            except ValueError:
                continue
        if parsed:
            self.transition_preview.set_branches(tuple(parsed))
            self._weight_sum_lbl.setText(f"{sum(item[1] for item in parsed):.3f}")

    def _sync_transition_inputs(self, enabled: bool) -> None:
        """Make the roughness/transition exclusion visible before commit time.

        A transition already sets the interface width, so leaving the roughness
        editable would let the user fill a field the model then rejects with an
        English message pointing at ``roughness_a``.
        """
        self.roughness_editor.setEnabled(not enabled)
        if enabled:
            self.roughness_editor.setValue(0.0)
        self.microslab_editor.setEnabled(enabled)
        self.branch_table.setEnabled(enabled)
        self.transition_preview.setEnabled(enabled)
        if hasattr(self, "_transition_box"):
            self._transition_box.setVisible(enabled)
            self._transition_hint.setVisible(not enabled)
            self.adjustSize()

    def _branch_at(self, row: int) -> api.TransitionBranch:
        kind, weight, width = (table_cell(self.branch_table, row, column, "transition branch") for column in range(3))
        return api.TransitionBranch(kind, float(weight), float(width) * 10.0)

    def _transition(self) -> api.InterfaceTransition | None:
        if not self.transition_toggle.isChecked():
            return None
        branches = tuple(self._branch_at(row) for row in range(self.branch_table.rowCount()))
        return api.InterfaceTransition(branches, self.microslab_editor.value() * 10.0)

    def _accept_fields(self) -> None:
        try:
            formula = self.formula_editor.text().strip()
            material = api.MaterialSpec(formula, formula, self._density.value())
            candidate = api.LayerSpec(
                self.name_editor.text().strip(),
                material,
                self.thickness_editor.value() * 10.0,
                roughness_a=self.roughness_editor.value() * 10.0,
                transition=self._transition(),
            )
            if self._commit_layer is not None:
                self._commit_layer(candidate)
        except (TypeError, ValueError) as error:
            show_rejection(self, self.error_label, error, self.formula_editor)
            return
        self._layer = candidate
        self._error_banner.hide()
        self.error_label.hide()
        self.accept()

    def layer(self) -> api.LayerSpec:
        if self._layer is None:
            raise LookupError("layer has not been confirmed")
        return self._layer


class BackingDialog(QDialog):
    """Edit one formula-backed substrate and its connecting roughness."""

    def __init__(
        self,
        backing: api.MaterialSpec,
        roughness_a: float,
        parent: QWidget | None = None,
        *,
        commit_backing: Callable[[api.MaterialSpec, float], object] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("backingDialog")
        self.setWindowTitle("编辑半无限基底")
        self.setAccessibleName("编辑半无限基底")
        self.setModal(True)
        self._commit_backing = commit_backing
        self._backing: api.MaterialSpec | None = None
        self._roughness_a: float | None = None
        self.formula_editor = QLineEdit()
        self.formula_editor.setObjectName("backingFormulaInput")
        self.formula_editor.setMinimumHeight(38)
        self.formula_editor.setText("" if backing.formula is None else backing.formula)
        self.density_editor = density_editor("backingDensityInput")
        self.density_editor.setMinimumHeight(38)
        self.density_editor.setSuffix(" g/cm³")
        self._density = NominalDensity(self.formula_editor, self.density_editor, backing.bulk_density_g_cm3)
        self.roughness_editor = number_editor(
            "backingRoughnessInput",
            0.0,
            roughness_a / 10.0,
        )
        self.roughness_editor.setMinimumHeight(38)
        self.roughness_editor.setSuffix(" nm")
        self.error_label = QLabel()
        self.error_label.setObjectName("backingDialogError")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self.buttons = dialog_buttons("backingDialogButtons")
        localize_standard_buttons(self.buttons, confirm="保存基底")
        self.buttons.accepted.connect(self._accept_fields)
        self.buttons.rejected.connect(self.reject)
        self._arrange()

    def _arrange(self) -> None:
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(16)
        grid.addWidget(stacked_field("材料化学式", self.formula_editor), 0, 0)
        grid.addWidget(stacked_field("密度  ρ", self.density_editor), 0, 1)
        grid.addWidget(stacked_field("连接界面粗糙度  σ", self.roughness_editor), 1, 0, 1, 2)
        info_banner, _ = studio_info_banner("此处的粗糙度描述最下方有限层与基底的界面。", kind="info", parent=self)
        f_rule, f_bar, _ = studio_dialog_footer(self.buttons, "半无限介质无需输入厚度", parent=self)
        layout = dialog_layout(self, "当前结构   /   末端介质", 664, icon_name="stack")
        layout.addLayout(grid)
        layout.addWidget(info_banner)
        layout.addWidget(self._error_banner)
        layout.addStretch(1)
        layout.addWidget(f_rule)
        layout.addWidget(f_bar)

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt override
        return QSize(664, 484)

    def _accept_fields(self) -> None:
        try:
            formula = self.formula_editor.text().strip()
            backing = api.MaterialSpec(formula, formula, self._density.value())
            roughness_a = self.roughness_editor.value() * 10.0
            if self._commit_backing is not None:
                self._commit_backing(backing, roughness_a)
        except (TypeError, ValueError) as error:
            show_rejection(self, self.error_label, error, self.formula_editor)
            return
        self._backing = backing
        self._roughness_a = roughness_a
        self._error_banner.hide()
        self.error_label.hide()
        self.accept()

    def backing(self) -> tuple[api.MaterialSpec, float]:
        if self._backing is None or self._roughness_a is None:
            raise LookupError("backing has not been confirmed")
        return self._backing, self._roughness_a


class GradientDialog(QDialog):
    """Collect one gradient layer: SLD goes linearly from the upper to the lower value.

    编辑已有梯度层时预填它的值；没碰过的框逐位照抄原值——10⁻⁶ 与 nm 的显示换算来回一趟会
    改掉末几位，确定一次就成了一次「结构变了」。
    """

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        commit_gradient: Callable[[api.GradientLayerSpec], object] | None = None,
        gradient: api.GradientLayerSpec | None = None,
    ) -> None:
        super().__init__(parent)
        title = "添加梯度层" if gradient is None else "编辑梯度层"
        self.setObjectName("gradientLayerDialog")
        self.setWindowTitle(title)
        self.setAccessibleName(title)
        self.setModal(True)
        self._commit_gradient = commit_gradient
        self._gradient: api.GradientLayerSpec | None = None
        self.name_editor = QLineEdit()
        self.name_editor.setObjectName("gradientNameInput")
        self.name_editor.setMinimumHeight(38)
        self.upper_editor = _sld_number("gradientUpperSldInput", -1_000_000.0)
        self.upper_absorption_editor = _sld_number("gradientUpperAbsorptionInput", 0.0)
        self.lower_editor = _sld_number("gradientLowerSldInput", -1_000_000.0)
        self.lower_absorption_editor = _sld_number("gradientLowerAbsorptionInput", 0.0)
        self.thickness_editor = number_editor("gradientThicknessInput", 0.2, 1.0)
        self.thickness_editor.setSuffix(" nm")
        self.roughness_editor = number_editor("gradientRoughnessInput", 0.0)
        self.roughness_editor.setSuffix(" nm")
        self.microslab_editor = number_editor("gradientMicroslabInput", 0.001, 0.1)
        self.microslab_editor.setSuffix(" nm")
        for spin in (
            self.upper_editor,
            self.upper_absorption_editor,
            self.lower_editor,
            self.lower_absorption_editor,
            self.thickness_editor,
            self.roughness_editor,
            self.microslab_editor,
        ):
            spin.setMinimumHeight(38)
        self.sld_preview = GradientSldPreviewWidget(self)
        self.error_label = QLabel()
        self.error_label.setObjectName("gradientDialogError")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self.buttons = dialog_buttons("gradientDialogButtons")
        localize_standard_buttons(self.buttons, confirm="添加梯度层" if gradient is None else "保存梯度层")
        self.buttons.accepted.connect(self._accept_fields)
        self.buttons.rejected.connect(self.reject)
        self._exact: dict[QDoubleSpinBox, tuple[float, float]] = {}
        if gradient is not None:
            self._prefill(gradient)
        for spin in (self.upper_editor, self.upper_absorption_editor, self.lower_editor, self.lower_absorption_editor):
            spin.valueChanged.connect(self._refresh_sld_preview)
        self._refresh_sld_preview()
        self._arrange()

    def _refresh_sld_preview(self, *_args: object) -> None:
        self.sld_preview.set_sld_endpoints(
            self.upper_editor.value(),
            self.upper_absorption_editor.value(),
            self.lower_editor.value(),
            self.lower_absorption_editor.value(),
        )

    def _arrange(self) -> None:
        top_grid = QGridLayout()
        top_grid.setHorizontalSpacing(18)
        top_grid.setVerticalSpacing(14)
        top_grid.addWidget(stacked_field("膜层名称", self.name_editor), 0, 0)
        top_grid.addWidget(stacked_field("厚度  d", self.thickness_editor), 0, 1)
        top_grid.addWidget(stacked_field("上界面粗糙度  σ", self.roughness_editor), 1, 0)
        top_grid.addWidget(stacked_field("切片上限", self.microslab_editor), 1, 1)

        mid_rule = QFrame(self)
        mid_rule.setObjectName("studioDialogHeaderDivider")
        mid_rule.setFixedHeight(1)

        sld_heading = QLabel("散射长度密度  /  SLD")
        sld_heading.setProperty("sectionHeader", True)
        sld_grid = QGridLayout()
        sld_grid.setHorizontalSpacing(16)
        sld_grid.setVerticalSpacing(14)
        sld_grid.addWidget(stacked_field("上侧实部", self.upper_editor), 0, 0)
        sld_grid.addWidget(stacked_field("上侧吸收", self.upper_absorption_editor), 0, 1)
        sld_grid.addWidget(stacked_field("下侧实部", self.lower_editor), 1, 0)
        sld_grid.addWidget(stacked_field("下侧吸收", self.lower_absorption_editor), 1, 1)

        sld_split = QHBoxLayout()
        sld_split.setSpacing(20)
        sld_left = QVBoxLayout()
        sld_left.addLayout(sld_grid)
        sld_split.addLayout(sld_left, 1)
        sld_split.addWidget(self.sld_preview, 1)

        info_banner, _ = studio_info_banner(
            "按深度对 SLD 实部和吸收分别插值，切片上限控制离散精度。",
            kind="info",
            parent=self,
        )
        f_rule, f_bar, _ = studio_dialog_footer(self.buttons, "SLD 单位为 10⁻⁶ Å⁻²", parent=self)
        layout = dialog_layout(self, "线性 SLD 梯度   /   从上界面到下界面", 866, icon_name="curve")
        layout.addLayout(top_grid)
        layout.addWidget(mid_rule)
        layout.addWidget(sld_heading)
        layout.addLayout(sld_split)
        layout.addWidget(info_banner)
        layout.addWidget(self._error_banner)
        layout.addStretch(1)
        layout.addWidget(f_rule)
        layout.addWidget(f_bar)

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt override
        return QSize(866, 730)

    def _prefill(self, gradient: api.GradientLayerSpec) -> None:
        self.name_editor.setText(gradient.name)
        for editor, exact, scale in (
            (self.upper_editor, gradient.upper_sld_a2.real, SLD_DISPLAY_SCALE),
            (self.upper_absorption_editor, gradient.upper_sld_a2.imag, SLD_DISPLAY_SCALE),
            (self.lower_editor, gradient.lower_sld_a2.real, SLD_DISPLAY_SCALE),
            (self.lower_absorption_editor, gradient.lower_sld_a2.imag, SLD_DISPLAY_SCALE),
            (self.thickness_editor, gradient.thickness_a, 0.1),
            (self.roughness_editor, gradient.roughness_a, 0.1),
            (self.microslab_editor, gradient.microslab_max_a, 0.1),
        ):
            editor.setValue(exact * scale)
            self._exact[editor] = (editor.value(), exact)

    def _value(self, editor: QDoubleSpinBox, scale: float) -> float:
        shown, exact = self._exact.get(editor, (None, 0.0))
        return exact if editor.value() == shown else editor.value() / scale

    def _sld(self, real: QDoubleSpinBox, imaginary: QDoubleSpinBox) -> complex:
        return complex(self._value(real, SLD_DISPLAY_SCALE), self._value(imaginary, SLD_DISPLAY_SCALE))

    def _accept_fields(self) -> None:
        try:
            candidate = api.GradientLayerSpec(
                self.name_editor.text().strip(),
                self._sld(self.upper_editor, self.upper_absorption_editor),
                self._sld(self.lower_editor, self.lower_absorption_editor),
                self._value(self.thickness_editor, 0.1),
                roughness_a=self._value(self.roughness_editor, 0.1),
                microslab_max_a=self._value(self.microslab_editor, 0.1),
            )
            if self._commit_gradient is not None:
                self._commit_gradient(candidate)
        except (TypeError, ValueError) as error:
            show_rejection(self, self.error_label, error)
            return
        self._gradient = candidate
        self._error_banner.hide()
        self.error_label.hide()
        self.accept()

    def gradient(self) -> api.GradientLayerSpec:
        if self._gradient is None:
            raise LookupError("gradient layer has not been confirmed")
        return self._gradient


def _sld_number(name: str, minimum: float) -> QDoubleSpinBox:
    editor = number_editor(name, minimum)
    editor.setDecimals(6)
    return editor
