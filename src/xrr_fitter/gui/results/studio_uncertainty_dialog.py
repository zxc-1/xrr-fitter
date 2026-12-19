"""XRR Studio `uncertaintyDialog` surface (`854×650`) for read-only evidence and MCMC setup."""

from __future__ import annotations

from PySide6.QtCore import QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHeaderView,
    QLabel,
    QSizePolicy,
    QStackedLayout,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui import theme
from xrr_fitter.gui.dialog_template import dialog_layout, studio_dialog_footer, studio_info_banner
from xrr_fitter.gui.results.inference_text import correlation_unavailable_reason

PILL_TONE_ROLE = Qt.ItemDataRole.UserRole + 15


class _EvidenceRowDelegate(QStyledItemDelegate):
    """Paint the 3-column Studio evidence summary rows and semantic status pills."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(option.palette)
        rect = option.rect
        painter.fillRect(rect, QColor(tokens.base))
        painter.setPen(QPen(QColor(tokens.grid), 1.0))
        painter.drawLine(rect.left(), rect.bottom(), rect.right(), rect.bottom())
        col = index.column()
        text = str(index.data() or "")
        if col == 2:
            tone = str(index.data(PILL_TONE_ROLE) or "neutral")
            color_map = {"ok": tokens.green, "warn": tokens.warn, "neutral": tokens.body}
            fg = QColor(color_map.get(tone, tokens.body))
            bg = QColor(fg)
            bg.setAlpha(33 if theme.is_dark_palette(option.palette) else 20)
            pw = min(172.0, max(92.0, rect.width() - 20.0))
            pill = QRectF(rect.center().x() - pw / 2.0, rect.center().y() - 12.0, pw, 24.0)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(bg)
            painter.drawRoundedRect(pill, 12.0, 12.0)
            font = QFont(option.font)
            font.setPixelSize(12)
            font.setWeight(QFont.Weight.DemiBold)
            painter.setFont(font)
            painter.setPen(fg)
            painter.drawText(pill, int(Qt.AlignmentFlag.AlignCenter), text)
        else:
            font = QFont(option.font)
            font.setPixelSize(14)
            if col == 0:
                font.setWeight(QFont.Weight.DemiBold)
            painter.setFont(font)
            painter.setPen(QColor(tokens.body))
            box = QRect(rect.left() + 14, rect.top(), max(20, rect.width() - 24), rect.height())
            elided = painter.fontMetrics().elidedText(text, Qt.TextElideMode.ElideRight, box.width())
            painter.drawText(box, int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter), elided)
        painter.restore()


class StudioEvidenceSummaryCard(QWidget):
    """4-row Studio `推断证据` table + semantic callout matching `evidence` / `no-evidence` plates."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("studioEvidenceSummaryCard")
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 8, 0, 0)
        box.setSpacing(18)

        wrap = QFrame(self)
        wrap.setObjectName("studioEvidenceTableWrap")
        wrap.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        wbox = QVBoxLayout(wrap)
        wbox.setContentsMargins(1, 1, 1, 1)
        wbox.setSpacing(0)

        self.table = QTableWidget(4, 3, wrap)
        self.table.setObjectName("studioEvidenceSummaryTable")
        self.table.setHorizontalHeaderLabels(["证据来源", "读数或说明", "状态"])
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(64)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        hdr = self.table.horizontalHeader()
        hdr.setFixedHeight(37)
        hdr.setStretchLastSection(False)
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 200)
        self.table.setColumnWidth(2, 196)
        self.table.setFixedHeight(37 + 4 * 64 + 2)
        self.table.setItemDelegate(_EvidenceRowDelegate(self.table))
        wbox.addWidget(self.table)
        box.addWidget(wrap)

        self.banner_label = QLabel("这里可查看当前候选的已有证据。开启高级选项后可配置 MCMC。", self)
        self.banner, _ = studio_info_banner(kind="info", label=self.banner_label, parent=self)
        box.addWidget(self.banner)
        box.addStretch(1)

    def _set_row(self, row: int, source: str, desc: str, status: str, tone: str) -> None:
        items = (QTableWidgetItem(source), QTableWidgetItem(desc), QTableWidgetItem(status))
        items[2].setData(PILL_TONE_ROLE, tone)
        for col, item in enumerate(items):
            self.table.setItem(row, col, item)

    def project(self, result: object | None, candidate_id: str | None, candidate_ordinal: int) -> None:
        report = None if result is None else getattr(result, "uncertainty", None)
        owned = (
            report is not None and candidate_id is not None and getattr(report, "candidate_id", None) == candidate_id
        )
        if not owned:
            self._set_row(0, "参数相关矩阵", "当前候选无协方差", "不可用", "warn")
            self._set_row(1, "参数剖面", "缺少该候选的剖面", "不可用", "warn")
            self._set_row(2, "Bootstrap", "未生成重采样报告", "未运行", "neutral")
            self._set_row(3, "MCMC", "尚无后验分位数", "未运行", "neutral")
            self._set_banner(
                "warning",
                f"候选 {candidate_ordinal:02d} 缺少自己的不确定度证据，无法从此候选开始采样。\n请返回结果选择有证据的候选。",
            )
            return
        self._project_owned_report(report, candidate_id)
        self._set_banner("info", "这里可查看当前候选的已有证据。开启高级选项后可配置 MCMC。")

    def _project_owned_report(self, report, candidate_id: str) -> None:
        corr_reason = correlation_unavailable_reason(report)
        if corr_reason is not None:
            self._set_row(0, "参数相关矩阵", corr_reason, "不可用", "warn")
        elif report.strong_correlations:
            self._set_row(0, "参数相关矩阵", f"检出 {len(report.strong_correlations)} 对强相关参数", "可查看", "ok")
        else:
            self._set_row(0, "参数相关矩阵", "全部自由参数相关系数正常", "可查看", "ok")

        profiles = getattr(report, "profiles", ())
        if not profiles:
            self._set_row(1, "参数剖面", "缺少该候选的剖面", "不可用", "warn")
        else:
            closed = all(p.lower_closed and p.upper_closed for p in profiles)
            self._set_row(1, "参数剖面", "主要参数两侧闭合" if closed else "部分参数存在开放区间", "已完成", "ok")

        if getattr(report, "bootstrap_performed", False):
            cnt = getattr(report, "bootstrap_sample_count", 0)
            self._set_row(2, "Bootstrap", f"已完成 {cnt} 次重采样", "已完成", "ok")
        else:
            self._set_row(2, "Bootstrap", "未生成重采样报告", "未运行", "neutral")

        mcmc = getattr(report, "mcmc", None)
        if mcmc is not None and getattr(mcmc, "candidate_id", None) == candidate_id:
            self._set_row(3, "MCMC", "已生成边缘后验分位数", "已完成", "ok")
        else:
            self._set_row(3, "MCMC", "尚无后验分位数", "未运行", "neutral")

    def _set_banner(self, kind: str, text: str) -> None:
        self.banner_label.setText(text)
        if self.banner.property("studioBanner") != kind:
            self.banner.setProperty("studioBanner", kind)
            self.banner_label.setProperty("studioBannerText", kind)
            theme.repolish(self.banner)
            theme.repolish(self.banner_label)


class _StudioUncertaintyDialog(QDialog):
    """Fixed-proportion `854×650` Studio modal dialog."""

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt override
        return QSize(854, 650)


def create_studio_uncertainty_dialog(panel) -> QDialog:
    """Build `uncertaintyDialog` with `StackAll` keeping `panel.uncertainty` live and accessible."""
    dialog = _StudioUncertaintyDialog(panel)
    dialog.setObjectName("uncertaintyDialog")
    dialog.setWindowTitle("不确定度分析")
    layout = dialog_layout(dialog, "候选解不确定度证据与专家 MCMC 采样配置", 820, icon_name="bell")

    stack_host = QWidget(dialog)
    stack = QStackedLayout(stack_host)
    stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
    stack.setContentsMargins(0, 0, 0, 0)

    front = QFrame(stack_host)
    front.setObjectName("studioModalSurface")
    fbox = QVBoxLayout(front)
    fbox.setContentsMargins(0, 0, 0, 0)
    fbox.setSpacing(12)
    evidence_card = StudioEvidenceSummaryCard(front)
    dialog._studio_evidence_card = evidence_card
    fbox.addWidget(evidence_card, 1)
    fbox.addWidget(panel.mcmc_group)
    fbox.addWidget(panel.mcmc_progress)
    fbox.addWidget(panel.status_label)
    fbox.addStretch(1)

    back = QWidget(stack_host)
    bbox = QVBoxLayout(back)
    bbox.setContentsMargins(0, 0, 0, 0)
    bbox.addWidget(panel.uncertainty)

    stack.addWidget(front)
    stack.addWidget(back)
    stack.setCurrentWidget(front)
    layout.addWidget(stack_host, 1)

    close_bar = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
    close_bar.setObjectName("uncertaintyDialogCloseBar")
    close_btn = close_bar.button(QDialogButtonBox.StandardButton.Close)
    if close_btn is not None:
        close_btn.setText("关闭")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
    close_bar.rejected.connect(dialog.reject)
    dialog._studio_close_btn = close_btn
    f_rule, f_row, f_note = studio_dialog_footer(close_bar, "候选证据   ·   只读", parent=dialog)
    dialog._studio_footer_note = f_note
    layout.addWidget(f_rule)
    layout.addWidget(f_row)
    panel.status_label.show()
    return dialog


def _dataset_display_label(dataset: object | None) -> str:
    if dataset is None:
        return "当前数据集"
    return str(getattr(dataset, "display_name", "") or getattr(dataset, "dataset_id", "当前数据集"))


def _sync_uncertainty_dialog_chrome(
    dialog: QDialog,
    *,
    ds_label: str,
    ord_num: int,
    sampling: bool,
    running: bool,
    show_mcmc: bool,
    owned: bool,
) -> None:
    title = "推断证据" if not sampling else ("正在运行 MCMC" if running else "不确定度分析")
    dialog.setWindowTitle(title)
    dialog.setAccessibleName(title)
    desc = dialog.findChild(QLabel, "dialogDescription")
    if desc is not None:
        desc.setText(f"{ds_label}   /   候选解 {ord_num:02d}   /   {'高级选项' if sampling else '只读'}")
    note = getattr(dialog, "_studio_footer_note", None)
    if note is not None:
        footer_txt = (
            "候选证据   ·   高级选项" if show_mcmc else ("候选证据   ·   只读" if owned else "候选证据   ·   缺失")
        )
        note.setText(footer_txt)
    close_btn = getattr(dialog, "_studio_close_btn", None)
    if close_btn is not None:
        primary_close = not show_mcmc
        if bool(close_btn.property("primary")) != primary_close:
            close_btn.setProperty("primary", primary_close)
            theme.repolish(close_btn)


def refresh_studio_uncertainty_dialog(panel, dialog: QDialog, dataset: object | None, *, running: bool) -> None:
    """Sync `uncertaintyDialog` mode (`mcmc` vs `evidence`), header subtitle, and footer button tone."""
    sampling = panel._uncertainty_sampling_requested and panel.document.project.ui_state.expert_mode
    show_mcmc = sampling or running
    cand_id = panel.candidates.selected_candidate_id()
    ord_num = panel.candidates.candidate_ordinal(cand_id)
    result = None if dataset is None else getattr(dataset, "last_valid_result", None)
    report = None if result is None else getattr(result, "uncertainty", None)
    owned = report is not None and cand_id is not None and getattr(report, "candidate_id", None) == cand_id

    _sync_uncertainty_dialog_chrome(
        dialog,
        ds_label=_dataset_display_label(dataset),
        ord_num=ord_num,
        sampling=sampling,
        running=running,
        show_mcmc=show_mcmc,
        owned=owned,
    )
    evidence_card = getattr(dialog, "_studio_evidence_card", None)
    if evidence_card is not None:
        evidence_card.project(result, cand_id, ord_num)
        evidence_card.setVisible(not show_mcmc)
    panel.mcmc_group.set_sampling_visible(sampling)
    panel.mcmc_group.setVisible(show_mcmc)
    panel.status_label.show()
