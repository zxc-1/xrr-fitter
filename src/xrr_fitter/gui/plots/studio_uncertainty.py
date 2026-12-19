"""XRR Studio uncertainty analysis workspace chrome and 4-subpage coordinator.

Provides the high-craft Studio presentation when `PlotPanel` activates the `"uncertainty"`
analysis view (`correlation-light.png` / `correlation-dark.png`), while keeping
`PlotPanel.view("uncertainty")` live for all existing Matplotlib diagnostic contracts.
"""

from __future__ import annotations

import weakref

import numpy as np
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QStackedLayout,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui.plots.parameter_labels import result_definitions
from xrr_fitter.gui.plots.posterior import UncertaintyPages
from xrr_fitter.gui.plots.sld import _owned_report
from xrr_fitter.gui.plots.studio_matrix import (
    StudioCorrelationMatrixWidget,
    friendly_correlation_labels,
    ranked_correlation_pairs,
)
from xrr_fitter.gui.results.inference_text import correlation_unavailable_reason
from xrr_fitter.gui.segmented import SegmentedControl

UNCERTAINTY_SUBPAGE_SPECS = (
    ("correlation", "studioUncSegCorrelation", "相关矩阵", "查看自由参数相关系数矩阵"),
    ("profile", "studioUncSegProfile", "参数剖面", "查看单参数剖面目标函数增量"),
    ("band", "studioUncSegBand", "SLD 可信带", "查看 SLD 深度剖面可信区间"),
    ("posterior", "studioUncSegPosterior", "MCMC 后验", "查看 MCMC 边缘后验直方图"),
)
UNCERTAINTY_SUBPAGE_KEYS = tuple(spec[0] for spec in UNCERTAINTY_SUBPAGE_SPECS)

DIAGNOSTIC_SWITCH_SPECS = (
    ("candidates", "studioDiagSegCandidates", "候选对比", "比较全部保留候选解"),
    ("residual_map", "studioDiagSegResidualMap", "残差热图", "按候选比较加权残差热图"),
    ("parameter_map", "studioDiagSegParamMap", "参数热图", "按候选比较归一化参数热图"),
    ("uncertainty", "studioDiagSegUncertainty", "不确定度", "返回不确定度分析工作区"),
    ("trend", "studioDiagSegTrend", "批量趋势", "查看多数据集批量参数趋势"),
)


class StudioUncertaintyWorkspace(QWidget):
    """4-page Studio uncertainty workspace (`相关矩阵 | 参数剖面 | SLD 可信带 | MCMC 后验`)."""

    pair_selected = Signal(str, str, float)
    pairs_projected = Signal(object)
    subpage_changed = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("studioUncertaintyWorkspace")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.matrix_widget = StudioCorrelationMatrixWidget(self)
        self.evidence_pages = UncertaintyPages(self)
        self.evidence_pages.hide()

        self.stack = QStackedWidget(self)
        self.stack.addWidget(self.matrix_widget)
        self.stack.addWidget(self.evidence_pages.profile.canvas)
        self.stack.addWidget(self.evidence_pages.bands.canvas)
        self.stack.addWidget(self.evidence_pages.posterior)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.stack, 1)
        self.matrix_widget.pair_selected.connect(self.pair_selected.emit)
        self._ranked_pairs: list[tuple[str, str, float]] = []

    def set_subpage(self, key: str) -> None:
        if key in UNCERTAINTY_SUBPAGE_KEYS:
            self.stack.setCurrentIndex(UNCERTAINTY_SUBPAGE_KEYS.index(key))
            self.subpage_changed.emit(key)

    def current_subpage(self) -> str:
        return UNCERTAINTY_SUBPAGE_KEYS[self.stack.currentIndex()]

    def ranked_pairs(self) -> list[tuple[str, str, float]]:
        return list(self._ranked_pairs)

    def _clear_matrix(self, tag: str, reason: str) -> None:
        self._ranked_pairs = []
        self.matrix_widget.set_matrix((), None, candidate_tag=tag, unavailable_reason=reason)
        self.pairs_projected.emit([])

    def project_result(self, result: object | None, candidate_id: str | None, *, candidate_ordinal: int = 1) -> None:
        tag = f"候选解 {max(1, candidate_ordinal):02d}"
        if result is None:
            self.evidence_pages.clear_pages("尚无拟合结果")
            self._clear_matrix(tag, "尚无拟合结果")
            return
        self.evidence_pages.set_result(result, candidate_id)
        report, own_reason = _owned_report(result, candidate_id)
        if report is None:
            self._clear_matrix(tag, own_reason or "当前候选无不确定度报告")
            return
        reason = correlation_unavailable_reason(report)
        if reason is not None:
            self._clear_matrix(tag, reason)
            return
        defs = result_definitions(result)
        names = tuple(report.correlation_names)
        labels = friendly_correlation_labels(names, defs)
        matrix = np.asarray(report.correlation_matrix, dtype=float)
        self._ranked_pairs = [(a, b, r) for a, b, r, _i, _j in ranked_correlation_pairs(labels, matrix)]
        self.matrix_widget.set_matrix(labels, matrix, candidate_tag=tag)
        self.pairs_projected.emit(list(self._ranked_pairs))


def install_studio_analysis_chrome(panel) -> StudioUncertaintyWorkspace:
    """Dress `panel.analysis_group` with Studio card header, candidate pill, and 4-mode segment."""
    group = panel.analysis_group
    group.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    group.setProperty("studioPlotCard", True)

    panel.analysis_canvas_tabs.setProperty("silentCanvasTab", True)
    panel.analysis_canvas_tabs.setFixedHeight(2)
    top_row = group.findChild(QWidget, "analysisCanvasTop")
    if top_row is not None and top_row.layout() is not None:
        top_row.layout().setContentsMargins(0, 0, 0, 0)
        top_row.layout().setSpacing(0)
        top_row.setFixedHeight(2)

    header = QWidget(group)
    header.setObjectName("studioAnalysisHeader")
    hrow = QHBoxLayout(header)
    hrow.setContentsMargins(24, 14, 22, 13)
    hrow.setSpacing(14)

    title = QLabel("不确定度分析", header)
    title.setObjectName("studioReflectivityTitle")
    pill = QLabel("候选解 01", header)
    pill.setObjectName("studioAccentPill")
    pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
    pill.setFixedHeight(24)

    unc_seg = SegmentedControl(
        UNCERTAINTY_SUBPAGE_SPECS,
        name="studioUncertaintyModeSegment",
        parent=header,
        studio=True,
    )
    unc_seg.setMinimumWidth(240)
    unc_seg.setMaximumWidth(448)
    unc_seg.setFixedHeight(32)
    unc_seg.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    unc_seg.set_value("correlation")

    diag_seg = SegmentedControl(
        DIAGNOSTIC_SWITCH_SPECS,
        name="studioDiagnosticModeSegment",
        parent=header,
        studio=True,
    )
    diag_seg.setMinimumWidth(250)
    diag_seg.setMaximumWidth(468)
    diag_seg.setFixedHeight(32)
    diag_seg.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    diag_seg.hide()

    hrow.addWidget(title)
    hrow.addWidget(pill)
    hrow.addStretch(1)
    hrow.addWidget(unc_seg)
    hrow.addWidget(diag_seg)

    divider = QFrame(group)
    divider.setObjectName("studioReflectivityDivider")
    divider.setFixedHeight(1)

    workspace = StudioUncertaintyWorkspace(group)
    workspace.hide()
    panel_ref = weakref.ref(panel)
    unc_seg.chosen.connect(workspace.set_subpage)
    workspace.subpage_changed.connect(lambda key: unc_seg.set_value(key) if unc_seg.value() != key else None)
    diag_seg.chosen.connect(lambda key: p.select_view(key) if (p := panel_ref()) is not None else None)

    group_layout = group.layout()
    body_host = QWidget(group)
    body_host.setObjectName("studioAnalysisBodyHost")
    body_host.setMinimumHeight(300)
    body_stack = QStackedLayout(body_host)
    body_stack.setContentsMargins(0, 0, 0, 0)
    body_stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
    group_layout.removeWidget(panel.analysis_tabs)
    body_stack.addWidget(panel.analysis_tabs)
    body_stack.addWidget(workspace)

    group_layout.insertWidget(1, header)
    group_layout.insertWidget(2, divider)
    group_layout.insertWidget(3, body_host, 1)

    panel._studio_analysis_title = title
    panel._studio_analysis_pill = pill
    panel._studio_unc_seg = unc_seg
    panel._studio_diag_seg = diag_seg
    panel._studio_body_stack = body_stack
    panel._studio_uncertainty_workspace = workspace
    return workspace


def _candidate_ordinal(result: object | None, candidate_id: str | None) -> int:
    if result is None or candidate_id is None:
        return 1
    for idx, cand in enumerate(getattr(result, "candidates", ())):
        if getattr(cand, "candidate_id", None) == candidate_id:
            return idx + 1
    return 1


def project_studio_uncertainty(panel, result: object | None, candidate_id: str | None) -> None:
    """Project `result` and `candidate_id` onto `StudioUncertaintyWorkspace` and header pill."""
    workspace = getattr(panel, "_studio_uncertainty_workspace", None)
    if workspace is None:
        return
    ordinal = _candidate_ordinal(result, candidate_id)
    pill = getattr(panel, "_studio_analysis_pill", None)
    if pill is not None:
        pill.setText(f"候选解 {ordinal:02d}")
    workspace.project_result(result, candidate_id, candidate_ordinal=ordinal)


def sync_studio_analysis_chrome(panel) -> None:
    """Synchronize the Studio analysis header and workspace visibility with `panel.current_view_key()`."""
    workspace = getattr(panel, "_studio_uncertainty_workspace", None)
    if workspace is None or getattr(panel, "_interactions", None) is None:
        return
    key = panel.current_view_key()
    is_unc = key == "uncertainty"
    panel._studio_analysis_title.setText("不确定度分析" if is_unc else "拟合诊断")
    panel._studio_unc_seg.setVisible(is_unc)
    panel._studio_diag_seg.setVisible(not is_unc)
    if not is_unc and key in (s[0] for s in DIAGNOSTIC_SWITCH_SPECS):
        panel._studio_diag_seg.set_value(key)
    workspace.setVisible(is_unc)
    body_stack = getattr(panel, "_studio_body_stack", None)
    if body_stack is not None:
        body_stack.setCurrentWidget(workspace if is_unc else panel.analysis_tabs)
    if is_unc:
        workspace.raise_()
