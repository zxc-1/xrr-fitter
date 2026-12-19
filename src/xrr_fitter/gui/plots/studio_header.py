"""XRR Studio reflectivity curve card header, inline legend, and compact mode helpers."""

from __future__ import annotations

import weakref

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy, QToolButton, QWidget

from xrr_fitter.gui.segmented import SegmentedControl
from xrr_fitter.gui.studio_icons import studio_icon


def _build_compact_inline_legend(parent: QWidget) -> QWidget:
    """Build the inline '── 观测   ── 模型' strip used in the 1272×693 single-row plot header."""
    wrap = QWidget(parent)
    wrap.setObjectName("studioCompactInlineLegend")
    row = QHBoxLayout(wrap)
    row.setContentsMargins(16, 0, 0, 0)
    row.setSpacing(18)
    for swatch_id, text in (("studioLegendObsBar", "观测"), ("studioLegendModBar", "模型")):
        pair = QHBoxLayout()
        pair.setSpacing(7)
        swatch = QFrame(wrap)
        swatch.setObjectName(swatch_id)
        swatch.setFixedSize(18, 3)
        lbl = QLabel(text, wrap)
        lbl.setProperty("studioLegendLabel", True)
        pair.addWidget(swatch)
        pair.addWidget(lbl)
        row.addLayout(pair)
    wrap.hide()
    return wrap


def _detach_silent_tabs(panel, group: QWidget, actions_row: QHBoxLayout) -> QWidget | None:
    top_row = group.findChild(QWidget, "reflectivityCanvasTop")
    if top_row is None or top_row.layout() is None:
        return top_row
    top_layout = top_row.layout()
    top_layout.setContentsMargins(0, 0, 0, 0)
    top_layout.setSpacing(0)
    if isinstance(top_layout, QHBoxLayout):
        top_layout.removeWidget(panel.reflectivity_canvas_tabs)
        if top_layout.count() > 1:
            top_layout.takeAt(top_layout.count() - 1)
        top_layout.setStretchFactor(actions_row, 1)
        group.layout().insertWidget(0, panel.reflectivity_canvas_tabs)
    return top_row


def _build_model_visibility_toggle(subbar: QWidget, panel_ref) -> QToolButton:
    eye = QToolButton(subbar)
    eye.setObjectName("studioModelVisibilityButton")
    eye.setCheckable(True)
    eye.setChecked(True)
    eye.setAccessibleName("显示或隐藏模型曲线")
    eye.setToolTip("显示或隐藏参考/拟合模型曲线")
    eye.setIcon(studio_icon("eye", role="subtle", size=17))
    eye.setIconSize(QSize(17, 17))
    eye.setFixedSize(26, 26)
    eye.setCursor(Qt.CursorShape.PointingHandCursor)
    eye.setProperty("studioIconButton", True)
    eye.toggled.connect(
        lambda on: (
            eye.setIcon(studio_icon("eye" if on else "eye_off", role="subtle", size=17)),
            p._on_model_visibility_toggled(on) if (p := panel_ref()) is not None else None,
        )
    )
    return eye


def _build_reflectivity_mode_segment(panel, subbar: QWidget, panel_ref) -> SegmentedControl:
    mode_specs = (
        ("log", "studioPlotModeLog", "对数 R", "对数反射率曲线"),
        ("raw", "studioPlotModeRaw", "原始强度", "原始强度与排除点"),
        ("qz4", "studioPlotModeQz4", "qz⁴ · R", "qz 四次方诊断变换"),
    )
    mode_keys = ("log", "raw", "qz4")
    mode_seg = SegmentedControl(mode_specs, name="studioReflectivityModeSegment", parent=subbar, studio=True)
    mode_seg.setMinimumWidth(164)
    mode_seg.setMaximumWidth(236)
    mode_seg.setFixedHeight(32)
    mode_seg.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    mode_seg.set_value("log")
    mode_seg.chosen.connect(
        lambda key: (
            p.reflectivity_tabs.setCurrentIndex(mode_keys.index(key)) if (p := panel_ref()) is not None else None
        )
    )
    panel.reflectivity_tabs.currentChanged.connect(
        lambda idx: mode_seg.set_value(mode_keys[idx]) if 0 <= idx < len(mode_keys) else None
    )
    return mode_seg


def _build_data_edit_segment(subbar: QWidget, panel_ref) -> SegmentedControl:
    edit_specs = (
        ("range", "studioDataEditRange", "拟合区间", "拖动边界调整拟合角度区间"),
        ("point", "studioDataEditPoint", "单点掩膜", "点击单个测量点排除或恢复"),
        ("box", "studioDataEditBox", "范围掩膜", "框选角度范围管理参与点"),
    )
    edit_seg = SegmentedControl(edit_specs, name="studioDataEditSegment", parent=subbar, studio=True)
    edit_seg.setFixedSize(316, 32)
    edit_seg.set_value("range")
    edit_seg.hide()
    edit_seg.chosen.connect(lambda key: _apply_data_edit_mode(panel_ref(), key))
    return edit_seg


def _relocate_series_key(panel, subrow: QHBoxLayout) -> None:
    log_series_key = panel.reflectivity_tabs.findChild(QWidget, "plotCard:logSeriesKey")
    if log_series_key is None:
        return
    parent_widget = log_series_key.parentWidget()
    if parent_widget is not None and parent_widget.layout() is not None:
        parent_widget.layout().removeWidget(log_series_key)
    subrow.addWidget(log_series_key)


def install_studio_reflectivity_chrome(panel, actions_row: QHBoxLayout) -> None:
    """Restyle the reflectivity canvas as XRR Studio's unified curve card header + legend row."""
    group = panel.reflectivity_group
    group.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    group.setProperty("studioPlotCard", True)
    panel.reflectivity_canvas_tabs.setProperty("silentCanvasTab", True)
    panel.reflectivity_canvas_tabs.setFixedHeight(2)
    top_row = _detach_silent_tabs(panel, group, actions_row)

    title = QLabel("反射率曲线", group)
    title.setObjectName("studioReflectivityTitle")
    sep = QFrame(group)
    sep.setObjectName("studioReflectivitySep")
    sep.setFixedSize(1, 20)
    panel._studio_dataset_label = QLabel("", group)
    panel._studio_dataset_label.setObjectName("studioReflectivityDataset")
    panel._studio_sep = sep
    panel._studio_actions_row = actions_row
    panel._studio_compact_legend = _build_compact_inline_legend(group)

    actions_row.setContentsMargins(22, 12, 18, 12)
    actions_row.setSpacing(12)
    actions_row.insertWidget(0, title)
    actions_row.insertWidget(1, sep)
    actions_row.insertWidget(2, panel._studio_dataset_label)
    actions_row.insertWidget(3, panel._studio_compact_legend)
    actions_row.insertStretch(4, 1)
    actions_row.addWidget(panel.toolbar)

    divider = QFrame(group)
    divider.setObjectName("studioReflectivityDivider")
    divider.setFixedHeight(1)
    panel._studio_divider = divider

    subbar = QWidget(group)
    subbar.setObjectName("studioReflectivitySubbar")
    panel._studio_subbar = subbar
    subrow = QHBoxLayout(subbar)
    subrow.setContentsMargins(22, 10, 22, 6)
    subrow.setSpacing(16)
    panel._studio_subrow = subrow

    obs_dot = QLabel(subbar)
    obs_dot.setObjectName("studioLegendObsDot")
    obs_dot.setFixedSize(8, 8)
    obs_text = QLabel("观测数据", subbar)
    obs_text.setProperty("studioLegendLabel", True)
    mod_bar = QFrame(subbar)
    mod_bar.setObjectName("studioLegendModBar")
    mod_bar.setFixedSize(21, 3)
    panel._studio_model_label = QLabel("参考模型", subbar)
    panel._studio_model_label.setProperty("studioLegendLabel", True)

    panel_ref = weakref.ref(panel)
    eye = _build_model_visibility_toggle(subbar, panel_ref)
    mode_seg = _build_reflectivity_mode_segment(panel, subbar, panel_ref)
    edit_seg = _build_data_edit_segment(subbar, panel_ref)
    panel._studio_mode_segment = mode_seg
    panel._studio_data_edit_segment = edit_seg

    obs_group = QHBoxLayout()
    obs_group.setSpacing(6)
    obs_group.addWidget(obs_dot)
    obs_group.addWidget(obs_text)
    mod_group = QHBoxLayout()
    mod_group.setSpacing(8)
    mod_group.addWidget(mod_bar)
    mod_group.addWidget(panel._studio_model_label)
    mod_group.addWidget(eye)
    subrow.addLayout(obs_group)
    subrow.addLayout(mod_group)
    _relocate_series_key(panel, subrow)
    subrow.addSpacing(8)
    subrow.addWidget(edit_seg)
    subrow.addStretch(1)
    subrow.addWidget(mode_seg)

    group_layout = group.layout()
    top_idx = group_layout.indexOf(top_row) if top_row is not None else 1
    group_layout.insertWidget(top_idx + 1, divider)
    group_layout.insertWidget(top_idx + 2, subbar)


def _apply_data_edit_mode(panel, key: str) -> None:
    if panel is None:
        return
    panel.toolbar.set_mode("mask" if key == "point" else "range")


def sync_studio_reflectivity_step(panel) -> None:
    """Show the inline data-editing mode segment on pipeline step 0 (`测量数据`)."""
    seg = getattr(panel, "_studio_data_edit_segment", None)
    if seg is None:
        return
    compact = bool(getattr(panel, "_studio_compact_legend", None) and not panel._studio_compact_legend.isHidden())
    seg.setVisible(getattr(panel, "_step", None) == 0 and not compact)


def set_studio_reflectivity_compact(panel, compact: bool) -> None:
    """Fuse the 2-row reflectivity header into one compact header row at minimum shell size."""
    if not hasattr(panel, "_studio_subbar"):
        return
    panel._studio_sep.setVisible(not compact)
    panel._studio_dataset_label.setVisible(not compact)
    panel.toolbar.setVisible(not compact)
    panel._studio_divider.setVisible(not compact)
    panel._studio_subbar.setVisible(not compact)
    panel._studio_compact_legend.setVisible(compact)
    if hasattr(panel, "_studio_data_edit_segment"):
        panel._studio_data_edit_segment.setVisible(getattr(panel, "_step", None) == 0 and not compact)
    seg = panel._studio_mode_segment
    if compact:
        panel._studio_subrow.removeWidget(seg)
        panel._studio_actions_row.addWidget(seg)
        seg.setMinimumWidth(180)
        seg.setMaximumWidth(221)
        panel._studio_actions_row.setContentsMargins(18, 10, 14, 6)
    else:
        panel._studio_actions_row.removeWidget(seg)
        panel._studio_subrow.addWidget(seg)
        seg.setMinimumWidth(164)
        seg.setMaximumWidth(236)
        panel._studio_actions_row.setContentsMargins(22, 12, 18, 12)
