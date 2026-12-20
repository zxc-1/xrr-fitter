"""Active sample model inspector and left-rail measurement conditions."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QSignalBlocker, QSize, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.film_art import FilmIllustration
from xrr_fitter.gui.noise import NOISE_MODE_LABELS, NOISE_MODE_REQUIREMENTS
from xrr_fitter.gui.range_editor import RangeEditor
from xrr_fitter.gui.sample_helpers import (
    callout_labels,
    compact_stack_summary,
    metric_html,
    nominal_nm,
    sample_title_and_repeat,
)
from xrr_fitter.gui.studio import _label, _launch_button
from xrr_fitter.gui.studio_constraint_inspector import StudioConstraintInspectorView
from xrr_fitter.gui.studio_context_inspectors import (
    StudioDataConditionsView,
    StudioSharingInspectorView,
)
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap
from xrr_fitter.gui.studio_widgets import ToggleSwitch


def _divider(parent: QWidget) -> QFrame:
    """Build a 1px horizontal divider spanning an inspector section."""
    line = QFrame(parent)
    line.setObjectName("studioInspectorDivider")
    line.setFixedHeight(1)
    return line


class SampleCard(QFrame):
    """Right-column XRR Studio inspector for work/data steps and left-rail conditions."""

    def __init__(self, window) -> None:
        super().__init__()
        self.window_owner = window
        self.setObjectName("studioSample")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self._pages = QStackedWidget(self)
        self._work_page = QWidget(self._pages)
        root = QVBoxLayout(self._work_page)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._build_model_section(root, window)
        self._divider_top = _divider(self._work_page)
        root.addWidget(self._divider_top)
        self._build_fit_settings_section(root, window)
        self._divider_bottom = _divider(self._work_page)
        root.addWidget(self._divider_bottom)
        self._build_parameter_status_section(root, window)

        self._data_page = StudioDataConditionsView(window, self._pages)
        self._sharing_page = StudioSharingInspectorView(window, self._pages)
        self._constraint_page = StudioConstraintInspectorView(window, self._pages)
        for page in (self._work_page, self._data_page, self._sharing_page, self._constraint_page):
            self._pages.addWidget(page)
        outer.addWidget(self._pages)
        self._build_rail_conditions(window)

        window.document.project_changed.connect(self.refresh)
        window.parameters_panel.definitions_changed.connect(lambda *_: self._refresh_param_status())
        window.parameters_panel.expert_toggle.toggled.connect(self._sync_expert_from_panel)
        window.fit_panel.running_changed.connect(self._sync_running)
        self.refresh()

    def _build_model_section(self, root: QVBoxLayout, window) -> None:
        self._model_box = QWidget(self)
        box = QVBoxLayout(self._model_box)
        box.setContentsMargins(22, 20, 22, 20)
        box.setSpacing(0)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        self.heading = _label("样品模型", "studioSampleTitle")
        more = QToolButton(self._model_box)
        more.setObjectName("studioModelMoreButton")
        more.setIcon(studio_icon("more", role="mute", size=18))
        more.setIconSize(QSize(18, 18))
        more.setFixedSize(26, 26)
        more.setCursor(Qt.CursorShape.PointingHandCursor)
        more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(more)
        menu.addAction("编辑样品结构", lambda: window.pipeline_nav.select_step(1))
        menu.addAction("查看测量数据", lambda: window.pipeline_nav.select_step(0))
        more.setMenu(menu)
        head.addWidget(self.heading)
        head.addStretch(1)
        head.addWidget(more)
        box.addLayout(head)
        box.addSpacing(12)

        sub = QHBoxLayout()
        sub.setContentsMargins(0, 0, 0, 0)
        sub.setSpacing(8)
        self.name = _label("", "studioSampleName")
        self.name.setWordWrap(False)
        self.repeat_pill = _label("", "studioRepeatPill", centered=True)
        self.repeat_pill.setFixedHeight(23)
        self.repeat_pill.hide()
        sub.addWidget(self.name, 1)
        sub.addWidget(self.repeat_pill)
        box.addLayout(sub)
        box.addSpacing(12)

        self.film = FilmIllustration(mode="inspector")
        self.film.setFixedHeight(154)
        box.addWidget(self.film)
        box.addSpacing(14)

        summary = QHBoxLayout()
        summary.setContentsMargins(0, 0, 0, 0)
        summary.setSpacing(14)
        self.period = _label("", "nominalPeriod")
        self.thickness = _label("", "nominalThickness")
        self._metric_sep = QFrame(self._model_box)
        self._metric_sep.setObjectName("studioMetricSep")
        self._metric_sep.setFixedSize(1, 38)
        self.period.setProperty("metric", True)
        self.thickness.setProperty("metric", True)
        summary.addWidget(self.period, 1)
        summary.addWidget(self._metric_sep, 0, Qt.AlignmentFlag.AlignVCenter)
        summary.addWidget(self.thickness, 1)
        box.addLayout(summary)
        root.addWidget(self._model_box)

    def _build_fit_settings_section(self, root: QVBoxLayout, window) -> None:
        settings = QWidget(self)
        box = QVBoxLayout(settings)
        box.setContentsMargins(22, 20, 22, 20)
        box.setSpacing(0)
        box.addWidget(_label("拟合设置", "studioInspectorSectionTitle"))
        box.addSpacing(14)

        noise_head = QHBoxLayout()
        noise_head.setContentsMargins(0, 0, 0, 0)
        noise_head.setSpacing(6)
        noise_head.addWidget(_label("噪声模型", "studioFieldLabel"))
        self.noise_info_icon = QLabel(settings)
        self.noise_info_icon.setFixedSize(16, 16)
        self.noise_info_icon.setPixmap(studio_pixmap("info", role="subtle", size=15, scale=2.0))
        noise_head.addWidget(self.noise_info_icon)
        noise_head.addStretch(1)
        box.addLayout(noise_head)
        box.addSpacing(8)

        self.noise_combo = QComboBox(settings)
        self.noise_combo.setObjectName("studioNoiseSelector")
        self.noise_combo.setAccessibleName("噪声模型")
        self.noise_combo.setFixedHeight(36)
        for mode, text in NOISE_MODE_LABELS.items():
            self.noise_combo.addItem(text, mode)
        self.noise_combo.currentIndexChanged.connect(self._on_noise_picked)
        box.addWidget(self.noise_combo)
        box.addSpacing(8)

        self.interval = RangeEditor(window)
        box.addWidget(self.interval)
        box.addSpacing(14)

        expert_row = QHBoxLayout()
        expert_row.setContentsMargins(0, 0, 0, 0)
        self._expert_label = _label("高级模式", "studioExpertLabel")
        expert_row.addWidget(self._expert_label)
        expert_row.addStretch(1)
        self.expert_switch = ToggleSwitch("", settings)
        self.expert_switch.setObjectName("studioExpertSwitch")
        self.expert_switch.setAccessibleName("切换高级模式")
        self.expert_switch.setChecked(window.parameters_panel.expert_toggle.isChecked())
        self.expert_switch.toggled.connect(window.parameters_panel.expert_toggle.setChecked)
        expert_row.addWidget(self.expert_switch)
        box.addLayout(expert_row)
        box.addSpacing(4)
        self._expert_hint = _label("可调整仪器参数、约束及采样选项", "studioExpertHint")
        box.addWidget(self._expert_hint)
        root.addWidget(settings)

    def _build_parameter_status_section(self, root: QVBoxLayout, window) -> None:
        status = QWidget(self)
        box = QVBoxLayout(status)
        box.setContentsMargins(22, 18, 22, 20)
        box.setSpacing(10)
        self._status_title = _label("参数状态", "studioStatusSectionTitle")
        box.addWidget(self._status_title)

        grid = QGridLayout()
        grid.setContentsMargins(0, 2, 0, 6)
        grid.setVerticalSpacing(10)
        self._free_label = _label("自由参数", "studioStatusKey")
        self.free_value = _label("0", "studioFreeCount")
        self._shared_label = _label("跨数据集共享", "studioStatusKey")
        self.shared_value = _label("未启用", "studioSharedStatus")
        grid.addWidget(self._free_label, 0, 0)
        grid.addWidget(self.free_value, 0, 1, Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self._shared_label, 1, 0)
        grid.addWidget(self.shared_value, 1, 1, Qt.AlignmentFlag.AlignRight)
        box.addLayout(grid)

        self._compact_summary = _label("", "studioCompactSummary")
        self._compact_summary.setWordWrap(True)
        self._compact_summary.hide()
        box.addWidget(self._compact_summary)
        self._compact_spacer = QWidget(status)
        self._compact_spacer.setFixedHeight(74)
        self._compact_spacer.hide()
        box.addWidget(self._compact_spacer)
        box.addStretch(1)

        self.edit = _launch_button(
            "编辑样品结构",
            "editStudioStructure",
            lambda: window.pipeline_nav.select_step(1),
            icon_name="stack",
        )
        self.edit.setFixedHeight(40)
        box.addWidget(self.edit)
        root.addWidget(status, 1)

    def _build_rail_conditions(self, window) -> None:
        self.conditions = QFrame()
        self.conditions.setObjectName("studioConditions")
        outer = QVBoxLayout(self.conditions)
        outer.setContentsMargins(20, 12, 20, 10)
        outer.setSpacing(10)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        head.addWidget(_label("测量条件", "studioConditionTitle"))
        head.addStretch(1)
        gear = QToolButton(self.conditions)
        gear.setObjectName("measurementPresetGear")
        gear.setAccessibleName("更改测量条件")
        gear.setToolTip("更改测量预设与光路条件")
        gear.setIcon(studio_icon("setting", role="icongray", size=17))
        gear.setIconSize(QSize(17, 17))
        gear.setFixedSize(24, 24)
        gear.setCursor(Qt.CursorShape.PointingHandCursor)
        gear.setProperty("studioIconButton", True)
        gear.clicked.connect(window.data_panel.change_preset_button.click)
        head.addWidget(gear)
        outer.addLayout(head)

        grid = QGridLayout()
        grid.setContentsMargins(0, 2, 0, 0)
        grid.setVerticalSpacing(11)
        self.values: list[QLabel] = []
        specs = (
            ("光源", "measurementBeam"),
            ("波长 λ", "measurementWavelength"),
            ("扫描轴", "measurementAxis"),
            ("数据点", "measurementPointsCount"),
        )
        for idx, (label, key) in enumerate(specs):
            grid.addWidget(_label(label, "studioConditionKey"), idx, 0)
            value = _label("—", key)
            value.setProperty("conditionValue", True)
            self.values.append(value)
            grid.addWidget(value, idx, 1, Qt.AlignmentFlag.AlignRight)
        outer.addLayout(grid)

        window.nav_column.layout().insertWidget(2, self.conditions)
        window.nav_column.installEventFilter(self)
        self.conditions.hide()

    def _on_noise_picked(self, index: int) -> None:
        source = self.window_owner.fit_panel.noise_selector
        if index >= 0 and source.currentIndex() != index:
            source.setCurrentIndex(index)

    def _sync_expert_from_panel(self, checked: bool) -> None:
        with QSignalBlocker(self.expert_switch):
            self.expert_switch.setChecked(checked)

    def _sync_running(self, running: bool) -> None:
        self.noise_combo.setDisabled(running)
        self.expert_switch.setDisabled(running)
        self.edit.setDisabled(running)

    def changeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            ds = self._active_dataset()
            if ds is not None and ds.structure is not None:
                self._show_thickness(ds.structure.components)
            self._refresh_param_status()

    def eventFilter(self, watched, event) -> bool:  # noqa: N802 - Qt override
        if event.type() == QEvent.Type.Resize:
            self._place_conditions(watched)
        return False

    def _place_conditions(self, rail: QWidget) -> None:
        compact = theme.is_compact_shell(self.window_owner) or (
            self.window_owner.objectName() != "mainWindow" and rail.height() < 680
        )
        has_data = bool(self.window_owner.document.project.datasets)
        self.conditions.setVisible(has_data and not compact)
        for full_only in (
            self._model_box,
            self._divider_top,
            self.noise_info_icon,
            self._expert_hint,
            self._status_title,
            self._free_label,
            self.free_value,
            self._shared_label,
            self.shared_value,
        ):
            full_only.setVisible(not compact)
        self._expert_label.setText("高级选项" if compact else "高级模式")
        self.edit.setText("编辑结构" if compact else "编辑样品结构")
        self._compact_summary.setVisible(compact)
        self._compact_spacer.setVisible(compact)
        self.interval.set_compact(compact)
        if bool(self.property("compactSample")) != compact:
            self.setProperty("compactSample", compact)
            theme.repolish(self)

    def _active_dataset(self) -> api.DatasetProject | None:
        doc = self.window_owner.document
        return next((d for d in doc.project.datasets if d.dataset_id == doc.active_dataset_id), None)

    def set_context_mode(self, step: int, param_tab: int, *, compact: bool, viewport_height: int = 0) -> None:
        if compact:
            page_idx = 0
            self.setMinimumHeight(0)
        elif step == 0:
            page_idx = 1
            self.setMinimumHeight(max(780, viewport_height))
        elif step == 2 and param_tab == 1:
            page_idx = 2
            self.setMinimumHeight(max(780, viewport_height))
        elif step == 2 and param_tab == 2:
            page_idx = 3
            self.setMinimumHeight(max(780, viewport_height))
        else:
            page_idx = 0
            self.setMinimumHeight(max(780, viewport_height))
        self._pages.setCurrentIndex(page_idx)
        self._refresh_context_pages()

    def _refresh_context_pages(self) -> None:
        self._data_page.refresh()
        self._sharing_page.refresh()
        self._constraint_page.refresh()

    def refresh(self, *_) -> None:
        ds = self._active_dataset()
        if ds is None:
            self.hide()
            self.conditions.hide()
            return
        components = ds.structure.components if ds.structure else ()
        count = sum(len(c.layers) * c.repeats if hasattr(c, "layers") else 1 for c in components)
        self._show_sample(ds, components, count)
        self._refresh_context_pages()

    def _show_sample(self, ds: api.DatasetProject, components, count: int) -> None:
        self._place_conditions(self.window_owner.nav_column)
        self._show_thickness(components)
        self.film.count = count
        self.film.set_callouts(callout_labels(ds.structure))
        self.film.setVisible(bool(count))

        title, repeat_text = sample_title_and_repeat(ds, components)
        self.repeat_pill.setText(repeat_text)
        self.repeat_pill.setVisible(bool(repeat_text))
        self.name.setTextFormat(Qt.TextFormat.PlainText)
        self.name.setText(title)

        self._sync_noise_combo()
        self._sync_conditions_values(ds)
        self.interval.load_dataset(ds)
        self._refresh_param_status()
        self._sync_running(self.window_owner.fit_panel.is_running)

    def _sync_noise_combo(self) -> None:
        mode = self.window_owner.document.project.fit_config.noise_model
        with QSignalBlocker(self.noise_combo):
            idx = self.noise_combo.findData(mode)
            if idx >= 0:
                self.noise_combo.setCurrentIndex(idx)
        self.noise_info_icon.setToolTip(NOISE_MODE_REQUIREMENTS.get(mode, ""))

    def _sync_conditions_values(self, ds: api.DatasetProject) -> None:
        self.values[0].setText("单色 X 射线" if ds.beam.kind == "monochromatic" else "混合 Kα")
        self.values[1].setText(f"{ds.beam.effective_wavelength_a:.6g} Å")
        self.values[2].setText("θ" if ds.angle_convention == "theta" else "2θ")
        self.values[3].setText(f"{sum(ds.fit_mask):,} / {len(ds.fit_mask):,}")

    def _refresh_param_status(self) -> None:
        defs = self.window_owner.parameters_panel.definitions
        free = sum(1 for item in defs if not item.locked and not item.constrained)
        self.free_value.setText(str(free))
        rules = self.window_owner.document.project.sharing_rules
        self.shared_value.setText(f"已启用 · {len(rules)} 项" if rules else "未启用")
        tokens = theme.palette_tokens(self.palette())
        self._compact_summary.setText(
            compact_stack_summary(self._active_dataset(), free, ink_color=tokens.ink, mute_color=tokens.mute)
        )

    def _show_thickness(self, components) -> None:
        mute = theme.palette_tokens(self.palette()).mute
        blocks = [c for c in components if isinstance(c, api.PeriodicBlock)]
        has_period = len(blocks) == 1
        self.period.setVisible(has_period)
        self._metric_sep.setVisible(has_period)
        if has_period:
            self.period.setText(metric_html("单周期厚度", nominal_nm(blocks[0]), mute))
        self.thickness.setVisible(bool(components))
        total = sum(nominal_nm(c) * getattr(c, "repeats", 1) for c in components)
        self.thickness.setText(metric_html("薄膜总厚度", total, mute))
