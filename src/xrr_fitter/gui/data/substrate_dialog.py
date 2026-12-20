"""Group-scoped substrate selection for ambiguous automatic structures."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QWidget,
)

from xrr_fitter.gui.accessibility import localize_standard_buttons
from xrr_fitter.gui.dialog_template import (
    dialog_layout,
    stacked_field,
    studio_dialog_footer,
    studio_info_banner,
    style_dialog_buttons,
)
from xrr_fitter.gui.studio_icons import studio_pixmap


def _flow_pill(role: str, text_label: QLabel, parent: QWidget | None = None) -> QFrame:
    pill = QFrame(parent)
    pill.setProperty("substrateFlowRole", role)
    pill.setFixedHeight(64)
    pill.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    row = QHBoxLayout(pill)
    row.setContentsMargins(14, 12, 14, 12)
    row.setSpacing(12)
    bar = QFrame(pill)
    bar.setProperty("substrateFlowBar", role)
    bar.setFixedSize(6, 36)
    text_label.setProperty("substrateFlowText", role)
    text_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    row.addWidget(bar)
    row.addWidget(text_label, 1)
    return pill


class SubstrateDialog(QDialog):
    """Collect one explicit substrate token shared by a structure group."""

    def __init__(
        self,
        layers_backing_to_surface: tuple[str, ...],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("substrateDialog")
        self.setWindowTitle("确认实际基底")
        self.setAccessibleName("确认实际基底")
        self.setModal(True)
        self.substrate_editor = QLineEdit()
        self.substrate_editor.setObjectName("substrateMaterialEditor")
        self.substrate_editor.setMinimumHeight(38)
        self.substrate_editor.setPlaceholderText("输入材料化学式，例如 Al2O3")

        self.stack_label = QLabel(" + ".join(layers_backing_to_surface) or "—")
        self.stack_label.setObjectName("substrateLayerStack")
        self.stack_label.hide()

        self._live_substrate_preview = QLabel("实际基底  ?", self)
        self.substrate_editor.textChanged.connect(
            lambda txt: self._live_substrate_preview.setText(txt.strip() or "实际基底  ?")
        )
        self.error_label = QLabel()
        self.error_label.setObjectName("substrateValidationError")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        localize_standard_buttons(self.buttons, confirm="确认基底")
        style_dialog_buttons(self.buttons)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        sec_head = QHBoxLayout()
        sec_title = QLabel("共享层序", self)
        sec_title.setProperty("sectionHeader", True)
        sec_note = QLabel("从基底侧到表面侧", self)
        sec_note.setProperty("mutedText", True)
        sec_head.addWidget(sec_title)
        sec_head.addStretch(1)
        sec_head.addWidget(sec_note)

        cards = QHBoxLayout()
        cards.setSpacing(12)
        cards.addWidget(_flow_pill("mute", self._live_substrate_preview, self), 1)
        tokens = layers_backing_to_surface or ("有限层",)
        if len(tokens) == 1:
            flow_items = ((tokens[0], "表面层", "accent"),)
        else:
            mid = " / ".join(tokens[:-1])
            flow_items = ((mid, "有限层", "blue"), (tokens[-1], "表面层", "accent"))
        for mat, suffix, role in flow_items:
            arr = QLabel(self)
            arr.setFixedSize(20, 20)
            arr.setAlignment(Qt.AlignmentFlag.AlignCenter)
            arr.setPixmap(studio_pixmap("arrow", role="icongray", size=18, scale=2.0))
            cards.addWidget(arr)
            cards.addWidget(_flow_pill(role, QLabel(f"{mat}  ·  {suffix}", self), self), 1)

        first_tok = layers_backing_to_surface[0] if layers_backing_to_surface else "首层"
        info_banner, _ = studio_info_banner(
            f"最靠近基底的 {first_tok} 是有限膜层。请根据样品记录填写真实基底。",
            kind="info",
            parent=self,
        )
        f_rule, f_bar, _ = studio_dialog_footer(self.buttons, "自动解析文件名层序", parent=self)
        layout = dialog_layout(self, "同一层序只需确认一次   ·   半无限末端基底", 704, icon_name="stack")
        layout.addLayout(sec_head)
        layout.addLayout(cards)
        layout.addWidget(self.stack_label)
        layout.addWidget(stacked_field("实际基底材料", self.substrate_editor))
        layout.addWidget(info_banner)
        layout.addWidget(self._error_banner)
        layout.addStretch(1)
        layout.addWidget(f_rule)
        layout.addWidget(f_bar)

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt override
        return QSize(704, 516)

    def substrate_token(self) -> str:
        token = self.substrate_editor.text().strip()
        if not token:
            raise ValueError("substrate material must not be empty")
        return token

    def accept(self) -> None:
        try:
            self.substrate_token()
        except ValueError as error:
            self.error_label.setText(str(error))
            self.error_label.show()
            self._error_banner.show()
            return
        self._error_banner.hide()
        self.error_label.hide()
        super().accept()
