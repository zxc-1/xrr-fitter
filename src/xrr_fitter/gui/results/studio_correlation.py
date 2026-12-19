"""XRR Studio right-hand correlation diagnostics inspector (`correlation-light.png`).

Pure PySide6 widget (zero NumPy / Matplotlib imports) displaying the selected or
strongest correlated parameter pair, top ranked parameter pairs with directional
strength bars, parameter coupling guidance, and direct actions for Profile Likelihood
and MCMC posterior sampling.
"""

from __future__ import annotations

from collections.abc import Sequence

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QToolButton, QVBoxLayout, QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.studio_icons import studio_icon

MAX_RANKED_PAIRS = 4


class _CorrelationStrengthBar(QWidget):
    """4px rounded directional correlation strength bar (terracotta for r < 0, teal for r >= 0)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(5)
        self._value = 0.0

    def set_coefficient(self, value: float) -> None:
        self._value = max(-1.0, min(1.0, float(value)))
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802 - Qt override
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tokens = theme.palette_tokens(self.palette())
        track = QRectF(0.0, 0.5, float(self.width()), 4.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(tokens.edge))
        painter.drawRoundedRect(track, 2.0, 2.0)
        mag = abs(self._value)
        if mag > 0.01:
            fill_color = QColor("#BC6648" if self._value < 0.0 else tokens.accent)
            painter.setBrush(fill_color)
            painter.drawRoundedRect(QRectF(0.0, 0.5, max(6.0, track.width() * mag), 4.0), 2.0, 2.0)
        painter.end()


class _RankedPairRow(QWidget):
    """One ranked correlation pair row (`Mo 厚度 / Mo 密度   −0.89` + 4px strength bar)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        col = QVBoxLayout(self)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(6)
        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        self.name_label = QLabel("—", self)
        name_font = QFont(self.font())
        name_font.setPixelSize(13)
        name_font.setWeight(QFont.Weight.Medium)
        self.name_label.setFont(name_font)
        self.value_label = QLabel("0.00", self)
        mono = QFont("Menlo")
        mono.setPixelSize(13)
        mono.setWeight(QFont.Weight.DemiBold)
        self.value_label.setFont(mono)
        top.addWidget(self.name_label, 1)
        top.addWidget(self.value_label)
        self.bar = _CorrelationStrengthBar(self)
        col.addLayout(top)
        col.addWidget(self.bar)

    def set_pair(self, left: str, right: str, value: float) -> None:
        self.name_label.setText(f"{left}  /  {right}")
        self.value_label.setText(f"{value:.2f}".replace("-", "−"))
        self.bar.set_coefficient(value)


def _interpretation_text(value: float) -> str:
    mag = abs(value)
    if mag >= 0.6:
        return "两项参数存在较强负相关。" if value < 0.0 else "两项参数存在较强正相关。"
    if mag >= 0.35:
        return "两项参数存在中等相关性。"
    return "各自由参数之间耦合较弱。"


class StudioCorrelationInspector(QWidget):
    """Right-column correlation diagnostics panel matching `correlation-light.png`."""

    profile_requested = Signal()
    mcmc_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("studioCorrelationInspector")
        root = QVBoxLayout(self)
        root.setContentsMargins(23, 18, 23, 20)
        root.setSpacing(14)

        head = QHBoxLayout()
        title = QLabel("相关性诊断", self)
        title.setObjectName("studioSampleSectionTitle")
        more = QToolButton(self)
        more.setIcon(studio_icon("more", role="mute", size=18))
        more.setIconSize(QSize(18, 18))
        more.setFixedSize(28, 28)
        more.setProperty("studioIconButton", True)
        head.addWidget(title)
        head.addStretch(1)
        head.addWidget(more)
        root.addLayout(head)

        self.callout = QFrame(self)
        self.callout.setObjectName("studioCorrelationCallout")
        self.callout.setProperty("studioBanner", "warning")
        cbox = QVBoxLayout(self.callout)
        cbox.setContentsMargins(16, 14, 16, 14)
        cbox.setSpacing(6)
        self.pair_heading = QLabel("尚无相关性数据", self.callout)
        self.pair_heading.setObjectName("studioCorrelationPairHeading")
        self.pair_value = QLabel("r = —", self.callout)
        mono = QFont("Menlo")
        mono.setPixelSize(21)
        mono.setWeight(QFont.Weight.Bold)
        self.pair_value.setFont(mono)
        self.pair_value.setObjectName("studioCorrelationPairValue")
        self.pair_note = QLabel("运行拟合并生成协方差估计后显示参数耦合。", self.callout)
        self.pair_note.setWordWrap(True)
        self.pair_note.setProperty("mutedText", True)
        cbox.addWidget(self.pair_heading)
        cbox.addWidget(self.pair_value)
        cbox.addWidget(self.pair_note)
        root.addWidget(self.callout)

        list_title = QLabel("相关性较强的参数对", self)
        list_title.setObjectName("studioInterfaceSectionTitle")
        root.addWidget(list_title)

        self._rows = tuple(_RankedPairRow(self) for _ in range(MAX_RANKED_PAIRS))
        for row in self._rows:
            row.hide()
            root.addWidget(row)

        div = QFrame(self)
        div.setObjectName("studioInspectorDivider")
        div.setFixedHeight(1)
        root.addWidget(div)

        guide_title = QLabel("检查参数耦合", self)
        guide_title.setObjectName("studioInterfaceSectionTitle")
        guide_body = QLabel("结合轮廓似然或后验分布，判断厚度和密度能否分别确定。", self)
        guide_body.setProperty("mutedText", True)
        guide_body.setWordWrap(True)
        root.addWidget(guide_title)
        root.addWidget(guide_body)
        root.addStretch(1)

        self.profile_button = QPushButton("  查看轮廓似然", self)
        self.profile_button.setObjectName("studioViewProfileButton")
        self.profile_button.setIcon(studio_icon("chart", role="body", size=16))
        self.profile_button.setIconSize(QSize(16, 16))
        self.profile_button.setFixedHeight(38)
        self.profile_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.profile_button.clicked.connect(self.profile_requested.emit)

        self.mcmc_button = QPushButton("  运行 MCMC", self)
        self.mcmc_button.setObjectName("studioRunMcmcButton")
        self.mcmc_button.setProperty("primary", True)
        self.mcmc_button.setIcon(studio_icon("play", role="primary", size=15))
        self.mcmc_button.setIconSize(QSize(15, 15))
        self.mcmc_button.setFixedHeight(40)
        self.mcmc_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mcmc_button.clicked.connect(self.mcmc_requested.emit)

        root.addWidget(self.profile_button)
        root.addWidget(self.mcmc_button)

    def set_ranked_pairs(self, pairs: Sequence[tuple[str, str, float]]) -> None:
        if not pairs:
            self.pair_heading.setText("尚无强相关参数对")
            self.pair_value.setText("r = —")
            self.pair_note.setText("当前候选缺少协方差相关系数矩阵。")
            for row in self._rows:
                row.hide()
            return
        top_a, top_b, top_r = pairs[0]
        self.select_pair(top_a, top_b, top_r)
        for idx, row in enumerate(self._rows):
            if idx < len(pairs):
                a, b, r_val = pairs[idx]
                row.set_pair(a, b, r_val)
                row.show()
            else:
                row.hide()

    def select_pair(self, left: str, right: str, value: float) -> None:
        kind = "warning" if value < 0.0 else "info"
        if self.callout.property("studioBanner") != kind:
            self.callout.setProperty("studioBanner", kind)
            theme.repolish(self.callout)
        self.pair_heading.setText(f"{left}  ×  {right}")
        self.pair_value.setText(f"r = {value:.2f}".replace("-", "−"))
        self.pair_note.setText(_interpretation_text(value))
