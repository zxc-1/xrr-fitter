"""XRR Studio 4-KPI progress card chrome and 9-stage right-inspector timeline.

Renders the central `拟合进度` KPI summary card (`总体进度`, `最优目标函数 J`,
`已用时间`, `预计剩余`, `8px` pill bar, active stage description, and `跳过本阶段`
button) alongside the right-column `计算阶段` connected vertical timeline and
`运行设置` stop controls.
"""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui import theme
from xrr_fitter.gui.noise import NOISE_MODE_SHORT_LABELS, objective_text
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap

STUDIO_STAGE_TITLES: dict[str, tuple[str, str]] = {
    "local": ("局部精修", "本次起点的全分辨率精修"),
    "multistart": ("多起点复核", "比较独立起点的收敛结果"),
    "A": ("初筛候选", "阶段 A    /    正在扫描初始结构参数网格"),
    "B": ("全局搜索", "阶段 B    /    差分进化搜索全局最优候选盆地"),
    "C": ("密度精修", "阶段 C    /    正在局部优化各膜层有效密度"),
    "D": ("粗糙度与仪器精修", "阶段 D    /    正在优化界面粗糙度与仪器参数"),
    "E": ("最终种子搜索", "阶段 E    /    多起点联合精修自由物理参数"),
    "basin-recovery": ("基态复核", "阶段 F    /    复核局部极小值与备选结构解"),
    "bootstrap": ("自助抽样", "阶段 G    /    重采样评估参数稳健性与分布"),
    "profile": ("轮廓分析", "阶段 H    /    扫描关键自由参数的轮廓似然区间"),
    "finalizing": ("汇总与判定", "阶段 I    /    计算置信度判定并整理候选解"),
}

TIMELINE_STAGE_ORDER: tuple[str, ...] = (
    "A",
    "B",
    "C",
    "D",
    "E",
    "basin-recovery",
    "bootstrap",
    "profile",
    "finalizing",
)

DIRECT_STAGES = ("local", "multistart")
ALL_STAGES = DIRECT_STAGES + TIMELINE_STAGE_ORDER


def visible_stages(live, observed):
    """A direct solve is not a shortcut through five completed global stages."""
    seen = {*observed, live}
    if not seen.intersection(DIRECT_STAGES):
        return TIMELINE_STAGE_ORDER
    if seen.intersection("ABCDE"):
        seen.update(TIMELINE_STAGE_ORDER)
    seen.add("finalizing")
    return tuple(key for key in ALL_STAGES if key in seen)


def _mono_font(px: int, weight: QFont.Weight = QFont.Weight.Medium) -> QFont:
    """Construct a tabular monospace font for numeric KPIs and stage timers."""
    return theme.mono_font(px, weight)


class StudioProgressHero(QWidget):
    """Header, 4-column KPI strip, `8px` progress bar, and stage/skip footer."""

    def __init__(self, bar: QProgressBar, parent: QWidget | None = None) -> None:
        """Assemble the Studio `拟合进度` header, KPI columns, bar, and stage row."""
        super().__init__(parent)
        self.setObjectName("studioProgressHero")
        self.bar = bar
        self.bar.setProperty("studioBar", True)
        self.bar.setFixedHeight(8)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._build_header(root)

        div = QFrame(self)
        div.setObjectName("studioInspectorDivider")
        div.setFixedHeight(1)
        root.addWidget(div)

        body = QVBoxLayout()
        body.setContentsMargins(28, 22, 28, 20)
        body.setSpacing(18)

        kpi_row = QHBoxLayout()
        kpi_row.setContentsMargins(0, 0, 0, 2)
        kpi_row.setSpacing(22)
        self.pct_val = self._add_kpi(kpi_row, "总体进度", "0.0 %", accent=True, first=True)
        self.obj_val = self._add_kpi(kpi_row, "最优目标函数 J", "—")
        self.elapsed_val = self._add_kpi(kpi_row, "已用时间", "00:00")
        self.eta_val = self._add_kpi(kpi_row, "预计剩余", "--:--")
        body.addLayout(kpi_row)
        body.addWidget(self.bar)
        self._build_footer(body)
        root.addLayout(body)

    def _build_header(self, root: QVBoxLayout) -> None:
        """Build the `66px` card header with title, status pill, and dataset count."""
        header = QWidget(self)
        header.setFixedHeight(66)
        row = QHBoxLayout(header)
        row.setContentsMargins(24, 0, 26, 0)
        row.setSpacing(12)

        title = QLabel("拟合进度", header)
        title.setObjectName("studioProgressCardTitle")
        self.status_pill = QLabel("准备就绪", header)
        self.status_pill.setObjectName("studioProgressStatusPill")
        self.status_pill.setProperty("pillState", "idle")
        self.status_pill.setFixedHeight(23)
        self.status_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.dataset_meta = QLabel("", header)
        self.dataset_meta.setObjectName("studioProgressDatasetMeta")
        self.dataset_meta.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        row.addWidget(title)
        row.addWidget(self.status_pill)
        row.addStretch(1)
        row.addWidget(self.dataset_meta)
        root.addWidget(header)

    def _build_footer(self, body: QVBoxLayout) -> None:
        """Build the active stage title/subtitle and `跳过本阶段` button row."""
        bottom = QHBoxLayout()
        bottom.setContentsMargins(0, 2, 0, 0)
        bottom.setSpacing(16)
        stage_col = QVBoxLayout()
        stage_col.setSpacing(5)
        self.stage_title = QLabel("准备开始拟合", self)
        self.stage_title.setObjectName("studioProgressStageTitle")
        self.stage_sub = QLabel("点击顶栏「开始拟合」启动九阶段全局与局部优化", self)
        self.stage_sub.setObjectName("studioProgressStageSubtitle")
        stage_col.addWidget(self.stage_title)
        stage_col.addWidget(self.stage_sub)
        bottom.addLayout(stage_col, 1)

        self.skip_button = QPushButton("  跳过本阶段", self)
        self.skip_button.setObjectName("studioSkipStageButton")
        self.skip_button.setIcon(studio_icon("skip", role="body", size=16))
        self.skip_button.setIconSize(QSize(16, 16))
        self.skip_button.setFixedSize(164, 37)
        self.skip_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.skip_button.setEnabled(False)
        bottom.addWidget(self.skip_button, 0, Qt.AlignmentFlag.AlignVCenter)
        body.addLayout(bottom)

    def _add_kpi(
        self,
        row: QHBoxLayout,
        caption: str,
        initial: str,
        *,
        accent: bool = False,
        first: bool = False,
    ) -> QLabel:
        """Append one KPI column with an optional leading `1px` vertical separator."""
        if not first:
            sep = QFrame(self)
            sep.setObjectName("studioMetricSep")
            sep.setFixedSize(1, 60)
            row.addWidget(sep)
        col = QVBoxLayout()
        col.setSpacing(8)
        cap = QLabel(caption, self)
        cap.setProperty("studioKpiCaption", True)
        val = QLabel(initial, self)
        val.setProperty("studioKpiValue", "accent" if accent else "ink")
        val.setFont(_mono_font(27))
        col.addWidget(cap)
        col.addWidget(val)
        row.addLayout(col, 1)
        return val

    def _set_pill(self, text: str, state: str) -> None:
        """Update the status pill text and semantic state (`running`, `warn`, `done`, `idle`)."""
        if self.status_pill.text() == text and self.status_pill.property("pillState") == state:
            return
        self.status_pill.setText(text)
        self.status_pill.setProperty("pillState", state)
        theme.repolish(self.status_pill)

    def set_dataset_meta(self, text: str) -> None:
        """Update the right-hand `<dataset_id> · <N> 点` summary in the header."""
        self.dataset_meta.setText(text)

    def update_readings(
        self,
        *,
        floor_per_mille: int,
        objective: float | None,
        elapsed_str: str,
        eta_str: str,
        stage_key: str | None,
        cancelling: bool = False,
        paused: bool = False,
        completed: bool = False,
    ) -> None:
        """Refresh the status pill, 4 KPI values, and active stage title/subtitle."""
        self.pct_val.setText(f"{floor_per_mille / 10.0:.1f} %")
        if objective is not None:
            self.obj_val.setText(objective_text(objective))
        self.elapsed_val.setText(elapsed_str)
        self.eta_val.setText("已暂停" if paused else eta_str)

        if completed:
            self._set_pill("已完成", "done")
            self.stage_title.setText("拟合已完成并发布结果")
            self.stage_sub.setText("候选解与置信度判定已发布")
            return
        if cancelling:
            self._set_pill("正在停止", "warn")
            self.stage_title.setText("正在安全停止并保存检查点")
            self.stage_sub.setText("等待当前种子计算收敛后保留已完成阶段进度")
            return
        self._set_pill("已暂停" if paused else "运行中", "warn" if paused else "running")
        if stage_key is not None:
            title, sub = STUDIO_STAGE_TITLES.get(stage_key, (stage_key, "正在执行优化计算"))
            self.stage_title.setText(title)
            self.stage_sub.setText(sub)

    def reset_readings(self) -> None:
        """Reset KPI labels and status pill back to idle state."""
        self._set_pill("准备就绪", "idle")
        self.pct_val.setText("0.0 %")
        self.obj_val.setText("—")
        self.elapsed_val.setText("00:00")
        self.eta_val.setText("--:--")
        self.stage_title.setText("准备开始拟合")
        self.stage_sub.setText("等待拟合任务")


class _TimelineNodeRow(QWidget):
    """Single custom-painted row in the 9-stage vertical timeline."""

    def __init__(self, title: str, *, is_first: bool, is_last: bool, parent: QWidget | None = None) -> None:
        """Initialize one stage node with its title and vertical connector flags."""
        super().__init__(parent)
        self._title = title
        self._is_first = is_first
        self._is_last = is_last
        self._state = "pending"
        self._metric = "等待"
        self.setFixedHeight(60)

    def set_state(self, state: str, metric: str) -> None:
        """Update stage node state (`done`, `current`, `pending`) and right-hand text."""
        if (self._state, self._metric) == (state, metric):
            return
        self._state = state
        self._metric = metric
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        """Paint the connected vertical stem, circular indicator, title, and timer/status."""
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        w, h = float(self.width()), float(self.height())
        cx, cy = 41.0, h / 2.0

        if self._state == "current":
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.tint))
            painter.drawRoundedRect(QRectF(15.0, 3.0, max(0.0, w - 30.0), h - 6.0), 8.0, 8.0)

        if not self._is_first:
            top_col = tokens.accent if self._state in ("done", "current") else tokens.edge
            painter.setPen(QPen(QColor(top_col), 1.5))
            painter.drawLine(QPointF(cx, 0.0), QPointF(cx, cy - 12.0))
        if not self._is_last:
            bot_col = tokens.accent if self._state == "done" else tokens.edge
            painter.setPen(QPen(QColor(bot_col), 1.5))
            painter.drawLine(QPointF(cx, cy + 12.0), QPointF(cx, h))

        self._paint_node_circle(painter, tokens, cx, cy)
        self._paint_labels(painter, tokens, w, h)
        painter.end()

    def _paint_node_circle(self, painter: QPainter, tokens: theme.ThemeTokens, cx: float, cy: float) -> None:
        """Draw the checkmark badge (`done`), bullseye (`current`), or hollow circle (`pending`)."""
        if self._state == "done":
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.tint))
            painter.drawEllipse(QPointF(cx, cy), 11.0, 11.0)
            pix = studio_pixmap("check", role="accent", size=14, scale=2.0, palette=self.palette())
            painter.drawPixmap(int(cx - 7.0), int(cy - 7.0), pix)
        elif self._state == "current":
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(tokens.accent), 1.6))
            painter.drawEllipse(QPointF(cx, cy), 10.0, 10.0)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.accent))
            painter.drawEllipse(QPointF(cx, cy), 5.0, 5.0)
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(tokens.edge), 1.6))
            painter.drawEllipse(QPointF(cx, cy), 10.0, 10.0)

    def _paint_labels(self, painter: QPainter, tokens: theme.ThemeTokens, w: float, h: float) -> None:
        """Draw the stage title on the left and elapsed time / status word on the right."""
        title_font = QFont(self.font())
        title_font.setPixelSize(14)
        title_font.setWeight(QFont.Weight.DemiBold if self._state in ("done", "current") else QFont.Weight.Normal)
        painter.setFont(title_font)
        title_col = (
            tokens.accent if self._state == "current" else (tokens.body if self._state == "done" else tokens.mute)
        )
        painter.setPen(QColor(title_col))
        painter.drawText(
            QRectF(68.0, 0.0, max(40.0, w - 156.0), h),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            self._title,
        )

        is_timer = ":" in self._metric
        metric_font = _mono_font(13, QFont.Weight.Medium) if is_timer else QFont(self.font())
        if not is_timer:
            metric_font.setPixelSize(13)
            metric_font.setWeight(QFont.Weight.Medium)
        painter.setFont(metric_font)
        painter.setPen(QColor(tokens.accent if self._state == "current" else tokens.mute))
        painter.drawText(
            QRectF(w - 92.0, 0.0, 66.0, h),
            int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
            self._metric,
        )


class StudioStageTimeline(QWidget):
    """Right-inspector `计算阶段` timeline + `运行设置` + danger stop button."""

    def __init__(
        self,
        *,
        on_stop_clicked: Callable[[], None] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Construct the 9-stage vertical timeline and run settings summary."""
        super().__init__(parent)
        self.setObjectName("studioStageTimeline")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 22, 0, 56)
        root.setSpacing(0)

        head = QHBoxLayout()
        head.setContentsMargins(23, 0, 24, 18)
        title = QLabel("计算阶段", self)
        title.setObjectName("studioTimelineHeading")
        self.step_pill = QLabel("0 / 9", self)
        self.step_pill.setObjectName("studioRepeatPill")
        self.step_pill.setFixedSize(62, 23)
        self.step_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        head.addWidget(title)
        head.addStretch(1)
        head.addWidget(self.step_pill)
        root.addLayout(head)

        self._rows: dict[str, _TimelineNodeRow] = {}
        for key in ALL_STAGES:
            stage_title = STUDIO_STAGE_TITLES[key][0]
            node = _TimelineNodeRow(
                stage_title, is_first=key in ("local", "A"), is_last=key == "finalizing", parent=self
            )
            node.setVisible(key not in DIRECT_STAGES)
            root.addWidget(node)
            self._rows[key] = node

        root.addSpacing(24)
        div = QFrame(self)
        div.setObjectName("studioInspectorDivider")
        div.setFixedHeight(1)
        root.addWidget(div)
        root.addSpacing(26)

        self._append_run_settings(root, on_stop_clicked)

    def _append_run_settings(self, root: QVBoxLayout, on_stop_clicked: Callable[[], None] | None) -> None:
        """Append the `运行设置` key-value rows, checkpoint note, and stop button."""
        lower = QVBoxLayout()
        lower.setContentsMargins(23, 0, 23, 0)
        lower.setSpacing(0)

        sec = QLabel("运行设置", self)
        sec.setObjectName("studioInterfaceSectionTitle")
        lower.addWidget(sec)
        lower.addSpacing(14)

        self.mode_value = self._kv_row(lower, "拟合方式", "独立拟合")
        lower.addSpacing(10)
        self.noise_value = self._kv_row(lower, "噪声模型", "稳健对数")
        lower.addSpacing(16)

        note = QLabel("停止后可从检查点继续计算。", self)
        note.setObjectName("studioTimelineNote")
        lower.addWidget(note)
        lower.addSpacing(16)

        self.stop_button = QPushButton("  停止并保留进度", self)
        self.stop_button.setObjectName("studioStopKeepButton")
        self.stop_button.setIcon(studio_icon("stop", role="danger", size=16))
        self.stop_button.setIconSize(QSize(16, 16))
        self.stop_button.setFixedHeight(41)
        self.stop_button.setCursor(Qt.CursorShape.PointingHandCursor)
        if on_stop_clicked is not None:
            self.stop_button.clicked.connect(on_stop_clicked)
        lower.addWidget(self.stop_button)
        root.addLayout(lower)

    def _kv_row(self, parent_layout: QVBoxLayout, key_text: str, val_text: str) -> QLabel:
        """Append one muted-key / medium-value settings row."""
        row = QHBoxLayout()
        row.setContentsMargins(0, 2, 0, 2)
        k = QLabel(key_text, self)
        k.setObjectName("studioConditionKey")
        v = QLabel(val_text, self)
        v.setProperty("conditionValue", True)
        v.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        row.addWidget(k)
        row.addStretch(1)
        row.addWidget(v)
        parent_layout.addLayout(row)
        return v

    def sync_project_context(self, batch_mode: str, noise_model: str) -> None:
        """Update `拟合方式` and `噪声模型` labels from the live project configuration."""
        self.mode_value.setText("联合拟合" if batch_mode == "joint" else "独立拟合")
        self.noise_value.setText(NOISE_MODE_SHORT_LABELS.get(noise_model, noise_model))

    def _reset_all_nodes(self, state: str, done_durations: dict[str, str], fallback: str) -> None:
        """Apply one uniform state across all 9 timeline nodes."""
        for key, node in self._rows.items():
            node.set_state(state, done_durations.get(key, fallback))

    def _show_path(self, live_stage, done_durations):
        order = visible_stages(live_stage, done_durations)
        for key, node in self._rows.items():
            node.setVisible(key in order)
        return order

    def sync_stages(self, live_stage: str | None, done_durations: dict[str, str], *, paused: bool = False) -> None:
        """Update the count and rows for the observed search path."""
        order = self._show_path(live_stage, done_durations)
        count = len(order)
        if live_stage == "__completed__":
            self.step_pill.setText(f"{count} / {count}")
            self._reset_all_nodes("done", done_durations, "完成")
            return
        if live_stage is None:
            self.step_pill.setText(f"0 / {count}")
            self._reset_all_nodes("pending", {}, "等待")
            return
        if live_stage not in order:
            return
        live_idx = order.index(live_stage)
        self.step_pill.setText(f"{live_idx + 1} / {count}")
        active_word = "已暂停" if paused else "进行中"
        for idx, key in enumerate(order):
            state = "done" if idx < live_idx else ("current" if idx == live_idx else "pending")
            metric = done_durations.get(key, "完成") if idx < live_idx else (active_word if idx == live_idx else "等待")
            self._rows[key].set_state(state, metric)
