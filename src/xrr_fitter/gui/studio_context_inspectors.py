"""XRR Studio right-column context inspectors for Data and Sharing steps."""

from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, QSize, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui.dialog_template import studio_info_banner
from xrr_fitter.gui.range_editor import _CleanAngleSpinBox
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap
from xrr_fitter.gui.studio_relation_helpers import definition_display_tuple


def inspector_header_row(parent: QWidget, title: str, menu_actions: tuple[tuple[str, object], ...] = ()) -> QHBoxLayout:
    """Build a right-inspector section header with title and `···` overflow button."""
    row = QHBoxLayout()
    row.setContentsMargins(0, 0, 0, 0)
    lbl = QLabel(title, parent)
    lbl.setObjectName("studioSampleTitle")
    row.addWidget(lbl)
    row.addStretch(1)
    more = QToolButton(parent)
    more.setObjectName("studioModelMoreButton")
    more.setIcon(studio_icon("more", role="mute", size=18))
    more.setIconSize(QSize(18, 18))
    more.setFixedSize(26, 26)
    more.setCursor(Qt.CursorShape.PointingHandCursor)
    if menu_actions:
        more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(more)
        for caption, cb in menu_actions:
            menu.addAction(caption, cb)
        more.setMenu(menu)
    row.addWidget(more)
    return row


class StudioDataConditionsView(QWidget):
    """Right inspector for step 0 (`测量数据`): preset, beam summary, fit interval, and step CTA."""

    def __init__(self, window, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._window = window
        self.setObjectName("studioDataInspectorView")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_top_section(window))
        div = QFrame(self)
        div.setObjectName("studioInspectorDivider")
        div.setFixedHeight(1)
        root.addWidget(div)
        root.addWidget(self._build_range_section(window), 1)

    def _build_top_section(self, window) -> QWidget:
        top = QWidget(self)
        top_box = QVBoxLayout(top)
        top_box.setContentsMargins(22, 20, 22, 20)
        top_box.setSpacing(12)
        top_box.addLayout(
            inspector_header_row(top, "测量条件", (("更换测量预设…", window.data_panel.change_preset_button.click),))
        )
        preset_lbl = QLabel("测量预设", top)
        preset_lbl.setObjectName("studioFieldLabel")
        self.preset_combo = QComboBox(top)
        self.preset_combo.setObjectName("studioDataPresetCombo")
        self.preset_combo.setFixedHeight(38)
        self.preset_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.preset_combo.setMinimumContentsLength(6)
        top_box.addWidget(preset_lbl)
        top_box.addWidget(self.preset_combo)

        change_btn = QPushButton("更换测量预设", top)
        change_btn.setObjectName("studioChangePresetButton")
        change_btn.setIcon(studio_icon("setting", role="body", size=16))
        change_btn.setIconSize(QSize(16, 16))
        change_btn.setFixedHeight(38)
        change_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        change_btn.clicked.connect(window.data_panel.change_preset_button.click)
        top_box.addWidget(change_btn)
        top_box.addSpacing(4)

        grid = QGridLayout()
        grid.setVerticalSpacing(14)
        self._wave = QLabel("—", top)
        self._conv = QLabel("—", top)
        self._pts = QLabel("—", top)
        for idx, (cap, val_lbl) in enumerate(
            (("波长 λ", self._wave), ("角度约定", self._conv), ("有效点数", self._pts))
        ):
            key_lbl = QLabel(cap, top)
            key_lbl.setObjectName("studioConditionKey")
            val_lbl.setProperty("conditionValue", True)
            grid.addWidget(key_lbl, idx, 0)
            grid.addWidget(val_lbl, idx, 1, Qt.AlignmentFlag.AlignRight)
        top_box.addLayout(grid)
        return top

    def _build_range_section(self, window) -> QWidget:
        bot = QWidget(self)
        bot_box = QVBoxLayout(bot)
        bot_box.setContentsMargins(22, 20, 22, 22)
        bot_box.setSpacing(14)
        sec_title = QLabel("拟合区间", bot)
        sec_title.setObjectName("studioInspectorSectionTitle")
        bot_box.addWidget(sec_title)

        bounds_row = QHBoxLayout()
        bounds_row.setSpacing(14)
        self._low_spin = self._make_angle_spin("studioDataRangeLow", bot)
        self._high_spin = self._make_angle_spin("studioDataRangeHigh", bot)
        for cap, spin in (("下限", self._low_spin), ("上限", self._high_spin)):
            col = QVBoxLayout()
            col.setSpacing(6)
            lbl = QLabel(cap, bot)
            lbl.setObjectName("studioFieldLabel")
            col.addWidget(lbl)
            col.addWidget(spin)
            bounds_row.addLayout(col, 1)
        bot_box.addLayout(bounds_row)
        bot_box.addSpacing(8)

        banner, _ = studio_info_banner("文件已校验。确认拟合范围后，继续检查样品结构。", kind="ok", parent=bot)
        bot_box.addWidget(banner)
        bot_box.addStretch(1)

        next_btn = QPushButton("检查样品结构", bot)
        next_btn.setObjectName("studioInspectStructureButton")
        next_btn.setProperty("primary", True)
        next_btn.setIcon(studio_icon("check", role="primary", size=16))
        next_btn.setIconSize(QSize(16, 16))
        next_btn.setFixedHeight(38)
        next_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        next_btn.clicked.connect(lambda: window.pipeline_nav.select_step(1))
        bot_box.addWidget(next_btn)
        return bot

    def _make_angle_spin(self, name: str, parent: QWidget) -> QDoubleSpinBox:
        spin = _CleanAngleSpinBox(parent)
        spin.setObjectName(name)
        spin.setRange(-360.0, 360.0)
        spin.setDecimals(6)
        spin.setSingleStep(0.01)
        spin.setSuffix(" °")
        spin.setFixedHeight(38)
        spin.setMinimumWidth(56)
        spin.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        spin.setKeyboardTracking(False)
        spin.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
        spin.editingFinished.connect(self._commit_range)
        return spin

    def _commit_range(self) -> None:
        ds = self._active_dataset()
        if ds is None or self._window.fit_panel.is_running:
            return
        try:
            self._window.data_panel.set_fit_range(ds.dataset_id, self._low_spin.value(), self._high_spin.value())
        except (ValueError, OSError):
            self.refresh()

    def _active_dataset(self) -> api.DatasetProject | None:
        doc = self._window.document
        return next((d for d in doc.project.datasets if d.dataset_id == doc.active_dataset_id), None)

    def refresh(self) -> None:
        ds = self._active_dataset()
        if ds is None:
            return
        beam_text = "Cu  /  单色光  ·  已复用" if ds.beam.kind == "monochromatic" else "Cu  /  混合 Kα  ·  已复用"
        with QSignalBlocker(self.preset_combo):
            self.preset_combo.clear()
            self.preset_combo.addItem(beam_text)
        self._wave.setText(f"{ds.beam.effective_wavelength_a:.4f} Å")
        self._conv.setText("θ" if ds.angle_convention == "theta" else "2θ")
        self._pts.setText(f"{sum(ds.fit_mask):,} / {len(ds.fit_mask):,}")
        limits = ds.fit_range_two_theta_deg
        if limits is not None:
            for spin, val in zip((self._low_spin, self._high_spin), limits, strict=True):
                with QSignalBlocker(spin):
                    spin.setValue(val)


class StudioSharingInspectorView(QWidget):
    """Right inspector for step 2 tab 1 (`共享`): selected sharing group members & bounds."""

    def __init__(self, window, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._window = window
        self.setObjectName("studioSharingInspectorView")
        box = QVBoxLayout(self)
        box.setContentsMargins(22, 20, 22, 22)
        box.setSpacing(12)
        box.addLayout(inspector_header_row(self, "共享组成员"))

        self._group_title = QLabel("尚无共享组", self)
        self._group_title.setObjectName("studioInspectorSectionTitle")
        self._group_title.setWordWrap(True)
        self._group_sub = QLabel("在左侧添加跨数据集共享参数后，此处显示成员明细", self)
        self._group_sub.setObjectName("studioExpertHint")
        self._group_sub.setWordWrap(True)
        box.addWidget(self._group_title)
        box.addWidget(self._group_sub)
        box.addSpacing(4)

        self._cards_host = QWidget(self)
        self._cards_layout = QVBoxLayout(self._cards_host)
        self._cards_layout.setContentsMargins(0, 0, 0, 0)
        self._cards_layout.setSpacing(10)
        box.addWidget(self._cards_host)
        box.addSpacing(8)

        grid = QGridLayout()
        grid.setVerticalSpacing(14)
        self._low_val = QLabel("—", self)
        self._high_val = QLabel("—", self)
        self._count_val = QLabel("0", self)
        for idx, (cap, lbl) in enumerate(
            (("共同下限", self._low_val), ("共同上限", self._high_val), ("成员数", self._count_val))
        ):
            key = QLabel(cap, self)
            key.setObjectName("studioConditionKey")
            lbl.setProperty("conditionValue", True)
            grid.addWidget(key, idx, 0)
            grid.addWidget(lbl, idx, 1, Qt.AlignmentFlag.AlignRight)
        box.addLayout(grid)
        box.addStretch(1)

        self._remove_btn = QPushButton("移除共享组", self)
        self._remove_btn.setObjectName("editStudioStructure")
        self._remove_btn.setIcon(studio_icon("close", role="body", size=15))
        self._remove_btn.setIconSize(QSize(15, 15))
        self._remove_btn.setFixedHeight(38)
        self._remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._remove_btn.clicked.connect(window.parameters_panel.sharing_editor.delete_button.click)
        box.addWidget(self._remove_btn)
        window.parameters_panel.sharing_editor.tree.currentItemChanged.connect(lambda *_: self.refresh())

    def _clear_cards(self) -> None:
        while self._cards_layout.count():
            child = self._cards_layout.takeAt(0).widget()
            if child is not None:
                child.setParent(None)
                child.deleteLater()

    def _selected_rule(self, rules: tuple[api.SharingRule, ...]) -> api.SharingRule | None:
        current = self._window.parameters_panel.sharing_editor.tree.currentItem()
        key = None if current is None else current.data(0, Qt.ItemDataRole.UserRole)
        return next((r for r in rules if r.sharing_key == key), rules[0] if rules else None)

    def _reset_empty(self) -> None:
        self._group_title.setText("尚无共享组")
        self._group_sub.setText("选择至少两个数据集中的同名自由参数建立共享组")
        self._low_val.setText("—")
        self._high_val.setText("—")
        self._count_val.setText("0")
        self._remove_btn.setEnabled(False)

    def _append_member_card(self, dataset_label: str, subtitle: str, value_str: str) -> None:
        card = QFrame(self._cards_host)
        card.setProperty("substrateStackCard", "true")
        card.setFixedHeight(64)
        row = QHBoxLayout(card)
        row.setContentsMargins(14, 10, 16, 10)
        row.setSpacing(12)
        ic = QLabel(card)
        ic.setFixedSize(18, 18)
        ic.setPixmap(studio_pixmap("link", role="accent", size=17, scale=2.0))
        tcol = QVBoxLayout()
        tcol.setSpacing(2)
        title = QLabel(dataset_label, card)
        title.setObjectName("structureLayerName")
        title.setMinimumWidth(0)
        title.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        sub = QLabel(subtitle, card)
        sub.setObjectName("studioExpertHint")
        sub.setMinimumWidth(0)
        sub.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        tcol.addWidget(title)
        tcol.addWidget(sub)
        val = QLabel(value_str, card)
        val.setObjectName("studioFreeCount")
        row.addWidget(ic)
        row.addLayout(tcol, 1)
        row.addWidget(val)
        self._cards_layout.addWidget(card)

    def refresh(self) -> None:
        self._clear_cards()
        project = self._window.document.project
        rule = self._selected_rule(project.sharing_rules)
        if rule is None:
            self._reset_empty()
            return
        first = rule.members[0]
        qty, unit, _cur, lo, hi = definition_display_tuple(project, first.dataset_id, first.parameter_name)
        self._group_title.setText(rule.sharing_key)
        self._group_sub.setText(f"{qty}   /   {unit}" if unit else qty)
        suffix = f" {unit}" if unit else ""
        self._low_val.setText(f"{lo}{suffix}")
        self._high_val.setText(f"{hi}{suffix}")
        self._count_val.setText(str(len(rule.members)))
        self._remove_btn.setEnabled(True)
        ds_names = {d.dataset_id: (d.display_name or d.dataset_id) for d in project.datasets}
        for member in rule.members[:4]:
            _q, _u, val_str, _l, _h = definition_display_tuple(project, member.dataset_id, member.parameter_name)
            self._append_member_card(ds_names.get(member.dataset_id, member.dataset_id), qty, val_str)
