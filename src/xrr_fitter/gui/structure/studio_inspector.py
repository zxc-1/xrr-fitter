"""XRR Studio right-hand 膜层属性 inspector chrome for `SelectedLayerCard`.

Provides the material hero tile, two-tone numeric + unit input boxes, live
`ValueSlider` range tracks, interface transition / periodic drift `ToggleSwitch`
controls, context advisory banner, and the `查看参数与约束` navigation button.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui.structure.tree_formatting import ELEMENT_CN_NAMES
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap
from xrr_fitter.gui.studio_sliders import ValueSlider
from xrr_fitter.gui.studio_widgets import ToggleSwitch


def element_badge_texts(
    layer: api.LayerSpec | None,
    context_subtitle: str,
) -> tuple[str, str, str]:
    """Return `(tile_symbol, hero_title, hero_subtitle)` for the selected layer header."""
    if layer is None:
        return ("—", "未选择膜层", context_subtitle or "在样品结构列表中点击选择膜层")
    raw_name = (layer.name or layer.material.name or "Layer").strip()
    formula = (layer.material.formula or raw_name).strip()
    symbol = formula[:4]
    cn = ELEMENT_CN_NAMES.get(formula) or ELEMENT_CN_NAMES.get(raw_name)
    title = f"{cn}  ·  {formula}" if cn else raw_name
    return (symbol, title, context_subtitle or "普通单层薄膜")


class StudioLayerInspectorChrome:
    """Assemble and update XRR Studio's `膜层属性` widgets around `SelectedLayerCard`."""

    def __init__(
        self,
        card: QWidget,
        *,
        on_view_parameters: Callable[[], None] | None = None,
        on_edit_transition: Callable[[], None] | None = None,
        on_edit_periodic: Callable[[], None] | None = None,
    ) -> None:
        """Create the Studio inspector controls parented to `card`."""
        self.card = card
        self._syncing_sliders = False
        self.more_button = self._build_more_button()
        self.tile_badge = QLabel("Mo", card)
        self.tile_badge.setObjectName("studioLayerBadge")
        self.tile_badge.setFixedSize(54, 54)
        self.tile_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hero_title = QLabel("未选择膜层", card)
        self.hero_title.setObjectName("studioLayerHeroTitle")
        self.hero_title.setWordWrap(True)
        self.hero_subtitle = QLabel("在左侧样品结构中选择一层", card)
        self.hero_subtitle.setObjectName("studioLayerHeroSubtitle")
        self.hero_subtitle.setWordWrap(True)

        self.thickness_slider = ValueSlider(parent=card)
        self.thickness_slider.setObjectName("selectedLayerThicknessSlider")
        self.thickness_slider.set_bounds(0.2, 25.0)
        self.thickness_slider.set_value(2.8)
        self.roughness_slider = ValueSlider(parent=card)
        self.roughness_slider.setObjectName("selectedLayerRoughnessSlider")
        self.roughness_slider.set_bounds(0.0, 2.5)
        self.roughness_slider.set_value(0.3)
        self.density_slider = ValueSlider(parent=card)
        self.density_slider.setObjectName("selectedLayerDensitySlider")
        self.density_slider.set_bounds(0.5, 14.0)
        self.density_slider.set_value(2.3)

        self.transition_switch = self._build_switch("studioTransitionSwitch", "过渡层", on_edit_transition)
        self.drift_switch = self._build_switch("studioDriftSwitch", "周期漂移", on_edit_periodic)
        self.callout_box, self.callout_text = self._build_callout()
        self.params_button = self._build_params_button(on_view_parameters)

    def _build_more_button(self) -> QToolButton:
        """Create the top-right context menu button (`...`)."""
        btn = QToolButton(self.card)
        btn.setObjectName("studioLayerMoreButton")
        btn.setAccessibleName("更多膜层操作")
        btn.setToolTip("上移、下移、复制、删除或编辑基底")
        btn.setIcon(studio_icon("more", role="mute", size=18))
        btn.setIconSize(QSize(18, 18))
        btn.setFixedSize(28, 28)
        btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        return btn

    def _build_switch(self, name: str, accessible: str, callback: Callable[[], None] | None) -> ToggleSwitch:
        """Create one pill `ToggleSwitch` for the `界面设置` section."""
        sw = ToggleSwitch("", self.card)
        sw.setObjectName(name)
        sw.setAccessibleName(accessible)
        if callback is not None:
            sw.clicked.connect(lambda _on: callback())
        return sw

    def _build_callout(self) -> tuple[QFrame, QLabel]:
        """Create the soft rounded advisory callout box below `界面设置`."""
        box = QFrame(self.card)
        box.setObjectName("studioLayerCallout")
        row = QHBoxLayout(box)
        row.setContentsMargins(12, 12, 12, 12)
        row.setSpacing(10)
        info_icon = QLabel(box)
        info_icon.setFixedSize(18, 18)
        info_icon.setPixmap(studio_pixmap("info", role="mute", size=16, scale=2.0))
        text = QLabel("薄层厚度 d 与密度 ρ 可能存在耦合，拟合后可在不确定度页核查。", box)
        text.setObjectName("studioLayerCalloutText")
        text.setWordWrap(True)
        row.addWidget(info_icon, 0, Qt.AlignmentFlag.AlignTop)
        row.addWidget(text, 1)
        return box, text

    def _build_params_button(self, callback: Callable[[], None] | None) -> QPushButton:
        """Create the bottom `查看参数与约束` action button."""
        btn = QPushButton("查看参数与约束", self.card)
        btn.setObjectName("studioViewParametersButton")
        btn.setIcon(studio_icon("setting", role="accent", size=17))
        btn.setIconSize(QSize(17, 17))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        if callback is not None:
            btn.clicked.connect(callback)
        return btn

    def build_layout(
        self,
        *,
        material_field: QWidget,
        formula_help: QLabel,
        thickness_editor: QDoubleSpinBox,
        roughness_editor: QDoubleSpinBox,
        density_editor: QDoubleSpinBox,
        density_lock: QLabel,
        hint_label: QLabel,
        error_label: QLabel,
        rails: tuple[QWidget, QWidget, QWidget],
        commit_cb: Callable[[], None],
    ) -> None:
        """Install the XRR Studio `膜层属性` vertical layout onto `self.card`."""
        for widget in (*rails, formula_help, hint_label):
            widget.setParent(self.card)
            widget.hide()

        root = QVBoxLayout(self.card)
        root.setContentsMargins(20, 14, 20, 16)
        root.setSpacing(12)
        self._append_hero_header(root, material_field)
        self._add_metric_row(
            root, "selectedLayerThicknessLabel", "厚度  d", thickness_editor, "nm", self.thickness_slider, commit_cb
        )
        self._add_metric_row(
            root, "selectedLayerRoughnessLabel", "粗糙度  σ", roughness_editor, "nm", self.roughness_slider, commit_cb
        )
        self._add_metric_row(
            root,
            "selectedLayerDensityLabel",
            "密度  ρ",
            density_editor,
            "g/cm³",
            self.density_slider,
            commit_cb,
            chip=density_lock,
        )
        self._append_interface_footer(root, error_label)

    def _append_hero_header(self, root: QVBoxLayout, material_field: QWidget) -> None:
        """Append the `膜层属性` title row, material tile hero, and `材料` selector."""
        top = QHBoxLayout()
        heading = QLabel("膜层属性", self.card)
        heading.setObjectName("studioLayerInspectorHeading")
        top.addWidget(heading)
        top.addStretch(1)
        top.addWidget(self.more_button)
        root.addLayout(top)

        hero = QHBoxLayout()
        hero.setSpacing(14)
        hero.addWidget(self.tile_badge)
        hero_col = QVBoxLayout()
        hero_col.setSpacing(3)
        hero_col.addWidget(self.hero_title)
        hero_col.addWidget(self.hero_subtitle)
        hero.addLayout(hero_col, 1)
        root.addLayout(hero)
        root.addWidget(self._divider())

        mat_lbl = QLabel("材料", self.card)
        mat_lbl.setObjectName("selectedLayerFormulaLabel")
        mat_lbl.setProperty("studioLayerFieldLabel", True)
        material_field.setFixedHeight(36)
        root.addWidget(mat_lbl)
        root.addWidget(material_field)

    def _append_interface_footer(self, root: QVBoxLayout, error_label: QLabel) -> None:
        """Append the `界面设置` switches, advisory callout, and bottom navigation button."""
        root.addWidget(self._divider())
        sec_title = QLabel("界面设置", self.card)
        sec_title.setObjectName("studioInterfaceSectionTitle")
        root.addWidget(sec_title)
        root.addLayout(self._switch_row("过渡层", self.transition_switch))
        root.addLayout(self._switch_row("周期漂移", self.drift_switch))
        root.addSpacing(4)
        root.addWidget(self.callout_box)
        root.addWidget(error_label)
        root.addStretch(1)
        root.addWidget(self.params_button)

    def _divider(self) -> QFrame:
        """Build a 1px horizontal section separator."""
        line = QFrame(self.card)
        line.setObjectName("studioInspectorDivider")
        line.setFixedHeight(1)
        return line

    def _switch_row(self, title: str, switch: ToggleSwitch) -> QHBoxLayout:
        """Pair a left-aligned field caption with a right-aligned `ToggleSwitch`."""
        row = QHBoxLayout()
        lbl = QLabel(title, self.card)
        lbl.setProperty("studioLayerSwitchLabel", True)
        row.addWidget(lbl)
        row.addStretch(1)
        row.addWidget(switch)
        return row

    def _add_metric_row(
        self,
        root: QVBoxLayout,
        label_name: str,
        label_text: str,
        editor: QDoubleSpinBox,
        unit_text: str,
        slider: ValueSlider,
        commit_cb: Callable[[], None],
        *,
        chip: QLabel | None = None,
    ) -> None:
        """Add one physical quantity label, two-tone unit input box, and linked `ValueSlider`."""
        editor.setDecimals(3)
        editor.setFrame(False)
        box = QFrame(self.card)
        box.setProperty("studioMetricInputBox", True)
        box.setMinimumWidth(132)
        box.setMaximumWidth(162)
        box.setFixedHeight(36)
        box_row = QHBoxLayout(box)
        box_row.setContentsMargins(10, 0, 10, 0)
        box_row.setSpacing(4)
        editor.setMinimumWidth(68)
        editor.setMaximumWidth(116)
        unit_lbl = QLabel(unit_text, box)
        unit_lbl.setProperty("studioMetricUnit", True)
        unit_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        box_row.addWidget(editor, 1)
        box_row.addWidget(unit_lbl)

        row = QHBoxLayout()
        lbl = QLabel(label_text, self.card)
        lbl.setObjectName(label_name)
        lbl.setProperty("studioLayerFieldLabel", True)
        row.addWidget(lbl)
        if chip is not None:
            row.addWidget(chip)
        row.addStretch(1)
        row.addWidget(box)
        root.addLayout(row)
        root.addWidget(slider)

        def _on_drag(val: float) -> None:
            if self._syncing_sliders or not editor.isEnabled():
                return
            self._syncing_sliders = True
            editor.setValue(val)
            self._syncing_sliders = False

        slider.value_changed.connect(_on_drag)
        slider.value_committed.connect(lambda _v: commit_cb())
        editor.valueChanged.connect(lambda val: self._sync_one_slider(slider, val))

    def _sync_one_slider(self, slider: ValueSlider, val: float) -> None:
        """Mirror programmatic or typed spinbox edits onto `slider` without feedback loops."""
        if self._syncing_sliders:
            return
        self._syncing_sliders = True
        lo = min(slider._low, val)
        hi = max(slider._high, val * 1.25 if val > 0 else 1.0)
        slider.set_bounds(lo, hi)
        slider.set_value(val)
        self._syncing_sliders = False

    def sync_state(
        self,
        layer: api.LayerSpec | None,
        *,
        subtitle: str,
        bounds: dict[str, tuple[float, float]],
        repeats: int | None = None,
        has_drift: bool = False,
        badge_role: str = "accent",
    ) -> None:
        """Refresh hero badge, slider ranges, toggle switches, and callout note."""
        symbol, title, sub = element_badge_texts(layer, subtitle)
        self.tile_badge.setText(symbol)
        self.tile_badge.setProperty("badgeRole", badge_role)
        self.tile_badge.style().unpolish(self.tile_badge)
        self.tile_badge.style().polish(self.tile_badge)
        self.hero_title.setText(title)
        self.hero_subtitle.setText(sub)

        enabled = layer is not None
        for slider in (self.thickness_slider, self.roughness_slider, self.density_slider):
            slider.setEnabled(enabled)
        self._set_switches(bool(layer is not None and layer.transition is not None), has_drift, repeats is not None)
        self._set_callout_copy(layer, subtitle, repeats)
        if layer is not None:
            self._apply_slider_bounds(layer, bounds)

    def _set_switches(self, has_transition: bool, has_drift: bool, in_periodic: bool) -> None:
        """Synchronize `过渡层` and `周期漂移` switch states without emitting click signals."""
        self.transition_switch.blockSignals(True)
        self.transition_switch.setChecked(has_transition)
        self.transition_switch.blockSignals(False)
        self.drift_switch.blockSignals(True)
        self.drift_switch.setChecked(has_drift)
        self.drift_switch.setEnabled(in_periodic)
        self.drift_switch.blockSignals(False)

    def _set_callout_copy(self, layer: api.LayerSpec | None, subtitle: str, repeats: int | None) -> None:
        """Update the advisory note for periodic sublayers, plain layers, or empty state."""
        if repeats is not None:
            self.callout_text.setText(f"修改周期块内的膜层会同步影响全部 {repeats} 个周期。")
        elif layer is not None:
            self.callout_text.setText("薄层厚度 d 与密度 ρ 可能相关；拟合后可在不确定度页用相关矩阵核查。")
        else:
            self.callout_text.setText(subtitle or "在样品结构列表中选择膜层以编辑其材料、厚度与粗糙度。")

    def _apply_slider_bounds(self, layer: api.LayerSpec, bounds: dict[str, tuple[float, float]]) -> None:
        """Rescale the three `ValueSlider` tracks around `layer` and declared `bounds`."""
        self._syncing_sliders = True
        d_nm = float(layer.thickness_a) * 0.1
        s_nm = float(layer.roughness_a) * 0.1
        rho = float(layer.material.bulk_density_g_cm3 or 1.0) * float(layer.density_scale)
        t_lo, t_hi = bounds.get("thickness", (0.2, max(12.0, d_nm * 3.0)))
        r_lo, r_hi = bounds.get("roughness", (0.0, max(2.0, s_nm * 4.0 + 0.5)))
        d_lo, d_hi = bounds.get("density", (max(0.2, rho * 0.5), max(rho * 1.3, rho + 1.5)))
        self.thickness_slider.set_bounds(t_lo, min(t_hi, max(12.0, d_nm * 3.2)))
        self.thickness_slider.set_value(d_nm)
        self.roughness_slider.set_bounds(r_lo, min(r_hi, max(1.8, s_nm * 4.5 + 0.4)))
        self.roughness_slider.set_value(s_nm)
        self.density_slider.set_bounds(d_lo, d_hi)
        self.density_slider.set_value(rho)
        self._syncing_sliders = False
