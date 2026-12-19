"""XRR Studio 1010x710 read-only onboarding modal (`guide1`..`guide4`) and restore toast (`restore`)."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QSize, Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui.guidance.studio_onboarding_art import OnboardingIllustration, OnboardingStepper
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap

STAGE_CONTENT: tuple[tuple[str, tuple[str, str, str]], ...] = (
    (
        "先核对测量条件",
        (
            "选择测量文件或文件夹。",
            "第一次导入时，按实际光路选择单色或混合 Kα。",
            "若文件含额外列，请先核对列映射。",
        ),
    ),
    (
        "从表面读到基底",
        (
            "按顺序检查材料、厚度和粗糙度。",
            "先确认实际基底，再处理氧化层建议。",
            "周期块中的修改会同步到每个周期。",
        ),
    ),
    (
        "先检查，再启动",
        (
            "独立模式可按导入批次自动分组。",
            "显式联合拟合需要有效的共享规则。",
            "中止前可先暂停，检查最近的计算阶段。",
        ),
    ),
    (
        "检查候选与残差",
        (
            "先检查判定、残差和参数边界。",
            "预览多个候选后，明确采用用于保存的解。",
            "导出时核对清单与区间证据。",
        ),
    ),
)


class StudioOnboardingDialog(QDialog):
    """1010x710 XRR Studio read-only onboarding modal (`guide1`..`guide4`)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("studioOnboardingDialog")
        self.setWindowTitle("操作引导")
        self.setFixedSize(1010, 710)
        self._stage = 0

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        top_div = QFrame(self)
        top_div.setObjectName("studioDialogHeaderDivider")
        top_div.setFixedHeight(1)
        root.addWidget(top_div)

        body = QVBoxLayout()
        body.setContentsMargins(32, 26, 32, 20)
        body.setSpacing(24)

        self.stepper = OnboardingStepper(self)
        self.stepper.stage_clicked.connect(self.set_stage)
        body.addWidget(self.stepper)
        body.addLayout(self._build_split_row(), 1)
        root.addLayout(body, 1)

        bot_div = QFrame(self)
        bot_div.setObjectName("studioDialogHeaderDivider")
        bot_div.setFixedHeight(1)
        root.addWidget(bot_div)
        root.addWidget(self._build_footer())
        self.set_stage(0)

    def _build_header(self) -> QWidget:
        hdr = QWidget(self)
        hdr.setFixedHeight(92)
        row = QHBoxLayout(hdr)
        row.setContentsMargins(32, 20, 28, 18)
        row.setSpacing(16)

        badge = QLabel(hdr)
        badge.setObjectName("studioDialogBadge")
        badge.setFixedSize(44, 44)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setPixmap(studio_pixmap("help", role="accent", size=23, scale=2.0))

        titles = QVBoxLayout()
        titles.setSpacing(3)
        heading = QLabel("操作引导", hdr)
        heading.setObjectName("dialogHeader")
        desc = QLabel("仅供预览   /   不会导入数据或启动计算", hdr)
        desc.setObjectName("dialogDescription")
        titles.addWidget(heading)
        titles.addWidget(desc)

        close_btn = QToolButton(hdr)
        close_btn.setObjectName("studioDialogCloseButton")
        close_btn.setIcon(studio_icon("close", role="icongray", size=16))
        close_btn.setIconSize(QSize(16, 16))
        close_btn.setFixedSize(30, 30)
        close_btn.setProperty("studioIconButton", True)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.reject)

        row.addWidget(badge)
        row.addLayout(titles, 1)
        row.addWidget(close_btn, 0, Qt.AlignmentFlag.AlignTop)
        return hdr

    def _build_split_row(self) -> QHBoxLayout:
        split = QHBoxLayout()
        split.setSpacing(50)
        self.illustration = OnboardingIllustration(self)
        split.addWidget(self.illustration, 0, Qt.AlignmentFlag.AlignTop)

        prose = QVBoxLayout()
        prose.setContentsMargins(0, 28, 0, 18)
        prose.setSpacing(24)

        self.heading_label = QLabel("", self)
        h_font = QFont(self.font())
        h_font.setPixelSize(25)
        h_font.setWeight(QFont.Weight.DemiBold)
        self.heading_label.setFont(h_font)

        prose.addWidget(self.heading_label)
        prose.addSpacing(8)

        self._bullet_labels: list[QLabel] = []
        for _ in range(3):
            b_row = QHBoxLayout()
            b_row.setSpacing(13)
            dot = QLabel(self)
            dot.setObjectName("studioOnboardingDot")
            dot.setFixedSize(8, 8)
            lbl = QLabel("", self)
            b_font = QFont(self.font())
            b_font.setPixelSize(15)
            lbl.setFont(b_font)
            lbl.setWordWrap(True)
            b_row.addWidget(dot, 0, Qt.AlignmentFlag.AlignVCenter)
            b_row.addWidget(lbl, 1)
            self._bullet_labels.append(lbl)
            prose.addLayout(b_row)

        prose.addStretch(1)
        self.inline_skip_btn = QPushButton("跳过引导", self)
        self.inline_skip_btn.setObjectName("studioLinkButton")
        self.inline_skip_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.inline_skip_btn.clicked.connect(self.reject)
        prose.addWidget(self.inline_skip_btn, 0, Qt.AlignmentFlag.AlignLeft)
        split.addLayout(prose, 1)
        return split

    def _build_footer(self) -> QWidget:
        foot = QWidget(self)
        foot.setFixedHeight(75)
        row = QHBoxLayout(foot)
        row.setContentsMargins(32, 0, 32, 0)
        row.setSpacing(12)

        self.progress_label = QLabel("第 1 步，共 4 步", foot)
        self.progress_label.setProperty("mutedText", True)

        self.secondary_button = QPushButton("跳过引导", foot)
        self.secondary_button.setObjectName("studioOnboardingSecondaryButton")
        self.secondary_button.setFixedSize(91, 38)
        self.secondary_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.secondary_button.clicked.connect(self._on_secondary)

        self.primary_button = QPushButton("下一步", foot)
        self.primary_button.setObjectName("studioOnboardingPrimaryButton")
        self.primary_button.setProperty("primary", True)
        self.primary_button.setFixedSize(108, 38)
        self.primary_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.primary_button.clicked.connect(self._on_primary)

        row.addWidget(self.progress_label)
        row.addStretch(1)
        row.addWidget(self.secondary_button)
        row.addWidget(self.primary_button)
        return foot

    def current_stage(self) -> int:
        return self._stage

    def current_heading_text(self) -> str:
        return self.heading_label.text()

    def set_stage(self, stage: int) -> None:
        self._stage = max(0, min(len(STAGE_CONTENT) - 1, stage))
        heading, bullets = STAGE_CONTENT[self._stage]
        self.stepper.set_stage(self._stage)
        self.illustration.set_stage(self._stage)
        self.heading_label.setText(heading)
        for lbl, txt in zip(self._bullet_labels, bullets, strict=True):
            lbl.setText(txt)
        self.inline_skip_btn.setVisible(self._stage > 0)
        self.progress_label.setText(f"第 {self._stage + 1} 步，共 {len(STAGE_CONTENT)} 步")
        self.secondary_button.setText("跳过引导" if self._stage == 0 else "上一步")
        self.primary_button.setText("完成引导" if self._stage == len(STAGE_CONTENT) - 1 else "下一步")

    def _on_secondary(self) -> None:
        if self._stage == 0:
            self.reject()
        else:
            self.set_stage(self._stage - 1)

    def _on_primary(self) -> None:
        if self._stage < len(STAGE_CONTENT) - 1:
            self.set_stage(self._stage + 1)
        else:
            self.accept()


class StudioRestoreToast(QFrame):
    """590x54 bottom-center floating toast (`restore-light.png` / `restore-dark.png`)."""

    def __init__(self, host_window: QWidget) -> None:
        super().__init__(host_window)
        self.setObjectName("studioRestoreToast")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFixedSize(590, 54)
        host_window.installEventFilter(self)

        row = QHBoxLayout(self)
        row.setContentsMargins(18, 0, 14, 0)
        row.setSpacing(12)

        icon_lbl = QLabel(self)
        icon_lbl.setFixedSize(20, 20)
        icon_lbl.setPixmap(studio_pixmap("ok", role="green", size=20, scale=2.0))

        text_lbl = QLabel("已退出引导，返回原工作区。项目设置已保留。", self)
        t_font = QFont(self.font())
        t_font.setPixelSize(14)
        t_font.setWeight(QFont.Weight.Medium)
        text_lbl.setFont(t_font)

        close_btn = QToolButton(self)
        close_btn.setIcon(studio_icon("close", role="icongray", size=15))
        close_btn.setIconSize(QSize(15, 15))
        close_btn.setFixedSize(26, 26)
        close_btn.setProperty("studioIconButton", True)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.hide)

        row.addWidget(icon_lbl)
        row.addWidget(text_lbl, 1)
        row.addWidget(close_btn)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(6500)
        self._timer.timeout.connect(self.hide)
        self.hide()

    def popup(self) -> None:
        self._reposition()
        self.show()
        self.raise_()
        self._timer.start()

    def _reposition(self) -> None:
        parent = self.parentWidget()
        if parent is None:
            return
        self.move(max(12, (parent.width() - self.width()) // 2), max(12, parent.height() - 112))

    def eventFilter(self, watched: object, event: QEvent) -> bool:  # noqa: N802 - Qt override
        if watched is self.parentWidget() and event.type() == QEvent.Type.Resize and self.isVisible():
            self._reposition()
        return super().eventFilter(watched, event)


def open_studio_onboarding(window: QWidget, *, stage: int = 0) -> StudioOnboardingDialog:
    """Open (or raise) the read-only Studio onboarding modal and show restore toast on exit."""
    dialog = getattr(window, "_studio_onboarding_dialog", None)
    if dialog is None:
        dialog = StudioOnboardingDialog(window)
        toast = StudioRestoreToast(window)
        dialog.finished.connect(lambda _res: toast.popup())
        window._studio_onboarding_dialog = dialog
        window._studio_restore_toast = toast
    dialog.set_stage(stage)
    dialog.show()
    dialog.raise_()
    return dialog
