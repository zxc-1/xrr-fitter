"""XRR Studio results-step inspector chrome, verdict banner, and candidate cards.

Provides the detached Studio presentation for `ResultsPanel`:
- `StudioVerdictBanner`: semantic confidence card (`可信` / `可用但相关` / `多解` /
  `不可信`) + 4 key-value readings (`目标函数 J`, `对数残差 RMS` / `约化 χ²ᵥ`,
  `参与拟合的数据点`, `自由参数`).
- `StudioCandidateDelegate`: `62px` radio candidate cards (`候选解 01`, `ΔJ 0.0000`,
  `当前解` pill or `eye` preview icon).
- `install_studio_detached_chrome` / `sync_studio_detached_results`: helpers that
  keep `ResultsPanel` compact while wiring the Studio cards and layer table.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QEvent, QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui import theme
from xrr_fitter.gui.noise import objective_text
from xrr_fitter.gui.results.candidate_row import CANDIDATE_ROW_ROLE, MARK_ADOPTED, MARK_VIEWING
from xrr_fitter.gui.results.studio_layer_table import StudioLayerResultTable, build_studio_values_header
from xrr_fitter.gui.results.studio_uncertainty_dialog import (
    create_studio_uncertainty_dialog,
    refresh_studio_uncertainty_dialog,
)
from xrr_fitter.gui.results.uncertainty import classification_summary
from xrr_fitter.gui.results.verdict import free_parameter_count, reduced_chi_squared
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap

VERDICT_STYLES: dict[str, tuple[str, str]] = {
    "可信": ("ok", "green"),
    "可用但相关": ("info", "blue"),
    "多解": ("warn", "orange"),
    "不可信": ("warn", "danger"),
}


def _mono_font(px: int, weight: QFont.Weight = QFont.Weight.Medium) -> QFont:
    """Return a tabular monospace font for numeric readings and ΔJ values."""
    font = QFont("Menlo")
    font.setStyleHint(QFont.StyleHint.Monospace)
    font.setPixelSize(px)
    font.setWeight(weight)
    return font


def _residual_rms_and_count(weighted_residuals: object | None) -> tuple[float | None, int]:
    """Compute root-mean-square residual and finite point count without numpy."""
    if weighted_residuals is None:
        return None, 0
    finite = [val for val in (float(entry) for entry in weighted_residuals) if math.isfinite(val)]
    if not finite:
        return None, 0
    rms = math.sqrt(math.fsum(val * val for val in finite) / len(finite))
    return rms, len(finite)


def _verdict_reason_copy(confidence: str, fallback_summary: str) -> str:
    """Return concise two-line Chinese guidance matching XRR Studio's verdict card."""
    if confidence == "可信":
        return "当前解的参数均在设定范围内。\n建议继续检查残差分布与参数相关性。"
    if confidence == "可用但相关":
        return "拟合曲线收敛良好，但部分物理参数存在较强耦合。\n建议进入不确定度分析核查相关矩阵与轮廓似然。"
    if confidence == "多解":
        return "搜索发现多个目标函数接近的候选结构解。\n请对比下方候选解的物理合理性与 SLD 剖面。"
    if confidence == "不可信":
        first = (fallback_summary or "当前解存在边界命中或残差异常。").splitlines()[0]
        return f"{first}\n建议放宽参数范围或调整样品结构后重新拟合。"
    return fallback_summary or "运行拟合后将在此显示可信度判定与关键统计指标。"


class StudioVerdictBanner(QWidget):
    """Semantic confidence box and 4 key-value metrics for `resultConfidenceCard`."""

    def __init__(self, parent: QWidget | None = None) -> None:
        """Build the confidence callout box and 4 tabular metric rows."""
        super().__init__(parent)
        self.setObjectName("studioVerdictBanner")
        self._confidence = "不可用"

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 4, 0, 6)
        root.setSpacing(18)

        self.banner_box = QFrame(self)
        self.banner_box.setObjectName("studioVerdictCallout")
        self.banner_box.setProperty("verdictTone", "idle")
        box_layout = QVBoxLayout(self.banner_box)
        box_layout.setContentsMargins(18, 16, 18, 16)
        box_layout.setSpacing(10)

        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(10)
        self.icon_label = QLabel(self.banner_box)
        self.icon_label.setFixedSize(24, 24)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.verdict_title = QLabel("尚未拟合", self.banner_box)
        self.verdict_title.setObjectName("studioVerdictHeading")
        self.verdict_title.setProperty("verdictTone", "idle")
        top.addWidget(self.icon_label)
        top.addWidget(self.verdict_title, 1)
        box_layout.addLayout(top)

        self.reason_label = QLabel("运行拟合后将在此显示可信度判定与关键统计指标。", self.banner_box)
        self.reason_label.setObjectName("studioVerdictReason")
        self.reason_label.setWordWrap(True)
        box_layout.addWidget(self.reason_label)
        root.addWidget(self.banner_box)

        metrics = QVBoxLayout()
        metrics.setContentsMargins(0, 2, 0, 0)
        metrics.setSpacing(12)
        self._obj_key, self.obj_val = self._add_kv(metrics, "目标函数 J")
        self.rms_key, self.rms_val = self._add_kv(metrics, "对数残差 RMS")
        self._pts_key, self.pts_val = self._add_kv(metrics, "参与拟合的数据点")
        self._free_key, self.free_val = self._add_kv(metrics, "自由参数")
        root.addLayout(metrics)
        self._refresh_icon()

    def _add_kv(self, layout: QVBoxLayout, caption: str) -> tuple[QLabel, QLabel]:
        """Append one muted-key / monospace-value row."""
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        key = QLabel(caption, self)
        key.setObjectName("studioConditionKey")
        val = QLabel("—", self)
        val.setObjectName("studioVerdictMetricValue")
        val.setFont(_mono_font(15))
        val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        row.addWidget(key)
        row.addStretch(1)
        row.addWidget(val)
        layout.addLayout(row)
        return key, val

    def _refresh_icon(self) -> None:
        icon_name, role = VERDICT_STYLES.get(self._confidence, ("info", "mute"))
        self.icon_label.setPixmap(studio_pixmap(icon_name, role=role, size=22, scale=2.0, palette=self.palette()))

    def changeEvent(self, event: QEvent) -> None:  # noqa: N802 - Qt override
        """Re-tint the verdict vector icon on light/dark theme switches."""
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            self._refresh_icon()

    def clear_verdict(self) -> None:
        """Reset banner and metrics to the unfitted empty state."""
        self._confidence = "不可用"
        self.verdict_title.setText("尚未拟合")
        self.reason_label.setText("运行拟合后将在此显示可信度判定与关键统计指标。")
        for widget in (self.banner_box, self.verdict_title):
            widget.setProperty("verdictTone", "idle")
            theme.repolish(widget)
        for val in (self.obj_val, self.rms_val, self.pts_val, self.free_val):
            val.setText("—")
        self._refresh_icon()

    def project_verdict(
        self,
        result: object | None,
        candidate: object | None,
        *,
        confidence: str,
        summary_text: str,
        total_mask_points: int = 0,
    ) -> None:
        """Update semantic confidence box and all 4 key-value readings."""
        if result is None or candidate is None:
            self.clear_verdict()
            return
        self._confidence = confidence
        _icon_name, tone = VERDICT_STYLES.get(confidence, ("info", "idle"))
        self.verdict_title.setText(confidence)
        self.reason_label.setText(_verdict_reason_copy(confidence, summary_text))
        for widget in (self.banner_box, self.verdict_title):
            widget.setProperty("verdictTone", tone)
            theme.repolish(widget)
        self._refresh_icon()

        free_cnt = free_parameter_count(result)
        rms, finite_pts = _residual_rms_and_count(getattr(candidate, "weighted_residuals", None))
        pts = finite_pts or total_mask_points
        self.obj_val.setText(objective_text(float(candidate.objective)))
        if getattr(candidate, "noise_model", "") == "gaussian":
            self.rms_key.setText("约化 χ²ᵥ")
            chi2 = reduced_chi_squared(getattr(candidate, "weighted_residuals", None), free_cnt)
            self.rms_val.setText("—" if chi2 is None else f"{chi2:.3g}")
        else:
            self.rms_key.setText("对数残差 RMS")
            self.rms_val.setText("—" if rms is None else f"{rms:.5f}")
        self.pts_val.setText(f"{pts:,}" if pts else "—")
        self.free_val.setText(str(free_cnt))


class StudioCandidateDelegate(QStyledItemDelegate):
    """Paint `62px` rounded radio cards (`候选解 01`, `ΔJ 0.0000`, `当前解` / `eye`)."""

    CARD_H = 62
    CARD_GAP = 12

    def sizeHint(self, option: QStyleOptionViewItem, index) -> QSize:  # noqa: N802 - Qt override
        """Return fixed `62px` card height plus `12px` inter-card gap after row 0."""
        del option
        extra = self.CARD_GAP if index.row() > 0 else 0
        return QSize(240, self.CARD_H + extra)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        """Paint the rounded candidate card, radio indicator, ΔJ subtitle, and trailing mark."""
        row = index.data(CANDIDATE_ROW_ROLE)
        if row is None:
            super().paint(painter, option, index)
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        tokens = theme.palette_tokens(option.palette)
        box = QRectF(option.rect)
        if index.row() > 0:
            box.setTop(box.top() + self.CARD_GAP)
        box.adjust(0.5, 0.5, -0.5, -0.5)

        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        self._paint_card_frame(painter, tokens, box, selected=selected, hovered=hovered)
        self._paint_radio(painter, tokens, box, active=selected or row.mark == MARK_ADOPTED)
        self._paint_texts(painter, option, tokens, box, index.row(), index.data(Qt.ItemDataRole.UserRole + 20))
        self._paint_trailing(painter, option, tokens, box, row.mark)
        painter.restore()

    def _paint_card_frame(
        self,
        painter: QPainter,
        tokens: theme.ThemeTokens,
        box: QRectF,
        *,
        selected: bool,
        hovered: bool,
    ) -> None:
        if selected:
            border = QColor(tokens.accent)
            border.setAlpha(140)
            painter.setPen(QPen(border, 1.0))
            painter.setBrush(QColor(tokens.tint))
        elif hovered:
            border = QColor(tokens.accent)
            border.setAlpha(95)
            painter.setPen(QPen(border, 1.0))
            painter.setBrush(QColor(tokens.soft))
        else:
            painter.setPen(QPen(QColor(tokens.stroke), 1.0))
            painter.setBrush(QColor(tokens.base))
        painter.drawRoundedRect(box, 9.0, 9.0)

    def _paint_radio(self, painter: QPainter, tokens: theme.ThemeTokens, box: QRectF, *, active: bool) -> None:
        center = QPointF(box.left() + 23.0, box.center().y())
        painter.setBrush(QColor(tokens.base))
        painter.setPen(QPen(QColor(tokens.accent if active else tokens.edge), 1.5))
        painter.drawEllipse(center, 7.0, 7.0)
        if active:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.accent))
            painter.drawEllipse(center, 4.0, 4.0)

    def _paint_texts(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        tokens: theme.ThemeTokens,
        box: QRectF,
        ordinal: int,
        delta_text: str | None,
    ) -> None:
        title_font = QFont(option.font)
        title_font.setPixelSize(15)
        title_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(title_font)
        painter.setPen(QColor(tokens.ink))
        painter.drawText(
            QRectF(box.left() + 43.0, box.top() + 10.0, max(40.0, box.width() - 126.0), 22.0),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            f"候选解 {ordinal + 1:02d}",
        )

        painter.setFont(_mono_font(12, QFont.Weight.Normal))
        painter.setPen(QColor(tokens.mute))
        painter.drawText(
            QRectF(box.left() + 43.0, box.top() + 33.0, max(40.0, box.width() - 126.0), 18.0),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            delta_text or "ΔJ  0.0000",
        )

    def _paint_trailing(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        tokens: theme.ThemeTokens,
        box: QRectF,
        mark: str,
    ) -> None:
        if mark in (MARK_ADOPTED, MARK_VIEWING):
            pill = QRectF(box.right() - 80.0, box.center().y() - 11.5, 64.0, 23.0)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.base))
            painter.drawRoundedRect(pill, 11.5, 11.5)
            p_font = QFont(option.font)
            p_font.setPixelSize(12)
            p_font.setWeight(QFont.Weight.DemiBold)
            painter.setFont(p_font)
            painter.setPen(QColor(tokens.green if mark == MARK_ADOPTED else tokens.accent))
            painter.drawText(
                pill,
                int(Qt.AlignmentFlag.AlignCenter),
                "当前解" if mark == MARK_ADOPTED else "查看中",
            )
            return
        pix = studio_pixmap("eye", role="subtle", size=18, scale=2.0, palette=option.palette)
        painter.drawPixmap(int(box.right() - 36.0), int(box.center().y() - 9.0), pix)


def install_studio_detached_chrome(panel) -> QFrame:
    """Configure `panel.values_card` and inspector sections for the Studio results step."""
    panel._studio_detached = True
    card = panel.values_card
    panel.layout().removeWidget(card)
    panel._sections = tuple(section for section in panel._sections if section is not card)
    card.setProperty("inspectorSection", None)
    card.setProperty("sectionCard", True)
    card.setMaximumHeight(252)
    card.setMinimumHeight(175)
    v_layout = card.layout()
    v_layout.setContentsMargins(0, 0, 0, 0)
    v_layout.setSpacing(0)
    for name in ("resultValuesCardTitle", "resultValuesCardSubtitle"):
        lbl = card.findChild(QLabel, name)
        if lbl is not None:
            lbl.setMaximumHeight(0)
            lbl.hide()

    hdr, pill, toggle = build_studio_values_header(card, lambda: toggle_studio_param_view(panel))
    panel._studio_values_pill = pill
    panel._studio_toggle_btn = toggle
    panel._studio_layer_table = StudioLayerResultTable(card)
    v_layout.insertWidget(0, hdr)
    v_layout.insertWidget(1, panel._studio_layer_table, 1)

    panel.result_values.setMinimumHeight(0)
    panel.result_values.setMaximumHeight(0)
    panel.result_values.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    panel.result_values.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    panel.result_values.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    panel.result_values.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

    _install_inspector_sections(panel)
    panel._mark_sections()
    panel._refresh()
    return card


def _install_inspector_sections(panel) -> None:
    """Install Studio verdict banner, candidate cards, and uncertainty entry footer."""
    conf_card, cand_card = panel._sections[0], panel._sections[1]
    conf_card.layout().setContentsMargins(23, 18, 23, 20)
    conf_card.layout().setSpacing(12)
    if panel.verdict_caption is not None:
        panel.verdict_caption.setObjectName("studioSoftPill")
        panel.verdict_caption.setFixedHeight(23)
    panel.confidence_box.hide()
    panel.verdict_evidence.setMaximumHeight(0)
    panel._studio_verdict = StudioVerdictBanner(conf_card)
    conf_card.layout().addWidget(panel._studio_verdict)

    cand_card.layout().setContentsMargins(23, 18, 23, 20)
    cand_card.layout().setSpacing(12)
    if panel.candidates_caption is not None:
        panel.candidates_caption.setMaximumHeight(0)
        panel.candidates_caption.hide()
    cand_hdr = cand_card.layout().itemAt(0).layout()
    if cand_hdr is not None:
        sort_hint = QLabel("按目标函数排序", cand_card)
        sort_hint.setObjectName("studioTimelineNote")
        cand_hdr.addWidget(sort_hint)
    panel.candidates.set_studio_mode(True, StudioCandidateDelegate(panel.candidates))

    div = QFrame(cand_card)
    div.setObjectName("studioInspectorDivider")
    div.setFixedHeight(1)
    sec_title = QLabel("不确定度", cand_card)
    sec_title.setObjectName("studioInterfaceSectionTitle")
    panel._studio_mcmc_status = QLabel("尚未运行后验采样", cand_card)
    panel._studio_mcmc_status.setObjectName("studioConditionKey")
    sub_note = QLabel("可查看轮廓似然、相关性或 MCMC 诊断。", cand_card)
    sub_note.setObjectName("studioTimelineNote")
    sub_note.setWordWrap(True)

    def _enter_uncertainty() -> None:
        win = panel.window()
        plot_panel = getattr(win, "plot_panel", None)
        if plot_panel is not None and hasattr(plot_panel, "select_view"):
            plot_panel.select_view("uncertainty")
        else:
            panel.open_uncertainty_dialog(sampling=True).show()

    evidence = QPushButton("  进入不确定度分析", cand_card)
    evidence.setObjectName("studioEvidence")
    evidence.setIcon(studio_icon("bell", role="accent", size=16))
    evidence.setIconSize(QSize(16, 16))
    evidence.setFixedHeight(40)
    evidence.setCursor(Qt.CursorShape.PointingHandCursor)
    evidence.clicked.connect(_enter_uncertainty)
    for widget in (div, sec_title, panel._studio_mcmc_status, sub_note, evidence):
        cand_card.layout().addWidget(widget)


def toggle_studio_param_view(panel) -> None:
    """Toggle `resultValuesCard` between the 5-column layer table and all parameters."""
    panel._studio_show_all_params = not panel._studio_show_all_params
    show_all = panel._studio_show_all_params
    if panel._studio_layer_table is not None:
        panel._studio_layer_table.setVisible(not show_all)
    panel.result_values.setMaximumHeight(16777215 if show_all else 0)
    panel._project_sigma_note()
    if panel._studio_toggle_btn is not None:
        panel._studio_toggle_btn.setText("按膜层汇总  ←" if show_all else "查看全部参数  →")


def _sync_verdict_and_table(panel, dataset: object | None, result: object | None, candidate: object | None) -> None:
    """Refresh Studio verdict callout and 5-column layer table."""
    if panel._studio_verdict is not None:
        if result is None or candidate is None:
            panel._studio_verdict.clear_verdict()
        else:
            mask_pts = sum(getattr(dataset, "fit_mask", ())) if dataset is not None else 0
            panel._studio_verdict.project_verdict(
                result,
                candidate,
                confidence=result.confidence.value,
                summary_text=classification_summary(result),
                total_mask_points=mask_pts,
            )
    if panel._studio_layer_table is not None:
        structure = None if dataset is None else getattr(dataset, "structure", None)
        panel._studio_layer_table.project_layers(structure, result, candidate)


def sync_studio_detached_results(
    panel,
    dataset: object | None,
    result: object | None,
    candidate_id: str | None,
) -> None:
    """Project current candidate readings onto Studio verdict, layer table, and pills."""
    if not panel._studio_detached:
        return
    candidate = None if result is None else panel._candidate(candidate_id)
    _sync_verdict_and_table(panel, dataset, result, candidate)
    if panel._studio_values_pill is not None:
        ord_num = panel.candidates.candidate_ordinal(candidate_id)
        panel._studio_values_pill.setText(f"候选解 {ord_num:02d}")
    if panel._studio_mcmc_status is not None:
        unc = None if result is None else getattr(result, "uncertainty", None)
        has_mcmc = bool(unc is not None and getattr(unc, "mcmc", None) is not None)
        panel._studio_mcmc_status.setText("已完成后验采样" if has_mcmc else "尚未运行后验采样")


def build_studio_uncertainty_dialog(panel) -> QDialog:
    """Create the reusable XRR Studio `uncertaintyDialog` hosting evidence and MCMC controls."""
    return create_studio_uncertainty_dialog(panel)


def sync_studio_uncertainty_dialog(panel, dialog: QDialog, dataset: object | None, *, running: bool) -> None:
    """Synchronize `uncertaintyDialog` title, subtitle, and sampling control visibility."""
    refresh_studio_uncertainty_dialog(panel, dialog, dataset, running=running)
