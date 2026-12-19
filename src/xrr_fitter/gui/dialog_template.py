"""XRR Studio modal dialog chrome: rounded icon badges, header/footer dividers, and info banners."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QRect, QSize, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui.accessibility import localize_standard_buttons
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap


class _StudioDialogBadge(QLabel):
    """44×44 rounded tint badge rendering a palette-reactive vector icon."""

    def __init__(self, icon_name: str, *, box_px: int = 44, glyph_px: int = 22, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._icon_name = icon_name
        self._glyph_px = glyph_px
        self.setObjectName("studioDialogBadge")
        self.setFixedSize(box_px, box_px)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._refresh_pixmap()

    def _refresh_pixmap(self) -> None:
        self.setPixmap(
            studio_pixmap(self._icon_name, role="accent", size=self._glyph_px, scale=2.0, palette=self.palette())
        )

    def changeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            self._refresh_pixmap()


class _BannerIconLabel(QLabel):
    """Palette-reactive vector info icon for advisory and validation banners."""

    def __init__(self, role: str = "accent", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._role = role
        self.setFixedSize(18, 18)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._refresh()

    def set_role(self, role: str) -> None:
        self._role = role
        self._refresh()

    def _refresh(self) -> None:
        self.setPixmap(studio_pixmap("info", role=self._role, size=17, scale=2.0, palette=self.palette()))

    def changeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            self._refresh()


def style_dialog_buttons(button_box: QDialogButtonBox) -> None:
    """Right-align `[取消] [确认]` and mark the primary accept button solid teal."""
    button_box.setCenterButtons(False)
    for standard in (
        QDialogButtonBox.StandardButton.Ok,
        QDialogButtonBox.StandardButton.Save,
        QDialogButtonBox.StandardButton.Apply,
        QDialogButtonBox.StandardButton.Yes,
    ):
        btn = button_box.button(standard)
        if isinstance(btn, QPushButton):
            btn.setProperty("primary", True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
    for btn in button_box.buttons():
        btn.setCursor(Qt.CursorShape.PointingHandCursor)


def build_studio_modal_header(
    dialog: QDialog,
    *,
    title_text: str,
    subtitle: str = "",
    icon_name: str = "setting",
    title_object_name: str = "dialogHeader",
    compact: bool = False,
) -> tuple[QWidget, QLabel, QFrame]:
    """Build an XRR Studio header row (`44×44` icon badge + title/subtitle + `close` button + `1px` rule)."""
    wrap = QWidget(dialog)
    wrap.setObjectName("studioDialogHeaderWrap")
    wrap.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    row = QHBoxLayout(wrap)
    row.setContentsMargins(0, 0, 0, 2 if compact else 6)
    row.setSpacing(12 if compact else 15)

    badge = _StudioDialogBadge(icon_name, box_px=36 if compact else 44, glyph_px=18 if compact else 22, parent=wrap)
    row.addWidget(badge, 0, Qt.AlignmentFlag.AlignVCenter)

    titles = QVBoxLayout()
    titles.setContentsMargins(0, 0, 0, 0)
    titles.setSpacing(1 if compact else 3)
    title_lbl = QLabel(title_text, wrap)
    title_lbl.setObjectName(title_object_name)
    title_lbl.setProperty("sectionHeader", True)
    title_lbl.setTextFormat(Qt.TextFormat.PlainText)
    titles.addWidget(title_lbl)
    if subtitle:
        hint = QLabel(subtitle, wrap)
        hint.setObjectName("dialogDescription")
        hint.setWordWrap(True)
        titles.addWidget(hint)
    row.addLayout(titles, 1)

    close_btn = QToolButton(wrap)
    close_btn.setObjectName("studioDialogCloseButton")
    close_btn.setAccessibleName("关闭窗口")
    close_btn.setToolTip("关闭 (Esc)")
    close_btn.setIcon(studio_icon("close", role="icongray", size=18))
    close_btn.setIconSize(QSize(18, 18))
    close_btn.setFixedSize(28, 28)
    close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
    close_btn.setProperty("studioIconButton", True)
    close_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    close_btn.clicked.connect(dialog.reject)
    row.addWidget(close_btn, 0, Qt.AlignmentFlag.AlignTop)

    rule = QFrame(dialog)
    rule.setObjectName("studioDialogHeaderDivider")
    rule.setFixedHeight(1)
    return wrap, title_lbl, rule


def studio_info_banner(
    text: str = "",
    *,
    kind: str = "info",
    label: QLabel | None = None,
    parent: QWidget | None = None,
) -> tuple[QFrame, QLabel]:
    """Wrap an advisory or error QLabel inside an XRR Studio rounded semantic banner."""
    role_map = {"info": "accent", "ok": "green", "warning": "warn", "error": "danger"}
    banner = QFrame(parent)
    banner.setProperty("studioBanner", kind)
    banner.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    row = QHBoxLayout(banner)
    row.setContentsMargins(13, 11, 14, 11)
    row.setSpacing(10)
    icon_lbl = _BannerIconLabel(role_map.get(kind, "accent"), banner)
    body = label if label is not None else QLabel(text, banner)
    if label is not None and text:
        body.setText(text)
    body.setWordWrap(True)
    body.setProperty("studioBannerText", kind)
    row.addWidget(icon_lbl, 0, Qt.AlignmentFlag.AlignVCenter)
    row.addWidget(body, 1)
    return banner, body


def studio_dialog_footer(
    buttons: QDialogButtonBox,
    note: str = "",
    *,
    parent: QWidget | None = None,
) -> tuple[QFrame, QWidget, QLabel]:
    """Build a full-bleed 1px footer rule and a left-caption + right-buttons footer bar."""
    rule = QFrame(parent)
    rule.setObjectName("studioDialogHeaderDivider")
    rule.setFixedHeight(1)
    buttons.setProperty("studioFooterHosted", "true")
    bar = QWidget(parent)
    bar.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    row = QHBoxLayout(bar)
    row.setContentsMargins(0, 4, 0, 0)
    row.setSpacing(12)
    note_lbl = QLabel(note, bar)
    note_lbl.setObjectName("studioDialogFooterNote")
    row.addWidget(note_lbl)
    row.addStretch(1)
    row.addWidget(buttons)
    return rule, bar, note_lbl


def stacked_field(
    caption: str, editor: QWidget, *, label: QLabel | None = None, parent: QWidget | None = None
) -> QWidget:
    """Arrange a field caption cleanly above its input while preserving buddy navigation."""
    box = QWidget(parent)
    col = QVBoxLayout(box)
    col.setContentsMargins(0, 0, 0, 0)
    col.setSpacing(6)
    cap = label if label is not None else QLabel(caption, box)
    if label is not None and caption:
        cap.setText(caption)
    cap.setProperty("studioDialogFieldLabel", True)
    cap.setBuddy(editor)
    col.addWidget(cap)
    col.addWidget(editor)
    return box


class StyledDialog(QDialog):
    """Base dialog with XRR Studio header badge, structured body card, and styled footer."""

    def __init__(
        self,
        title: str,
        description: str = "",
        parent: QWidget | None = None,
        *,
        icon_name: str = "info",
        buttons: QDialogButtonBox.StandardButton = (
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        ),
        flat_body: bool = False,
        footer_note: str = "",
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setProperty("studioDialog", True)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 20, 28, 20)
        root.setSpacing(14)

        hdr, _title_lbl, rule = build_studio_modal_header(
            self,
            title_text=title,
            subtitle=description,
            icon_name=icon_name,
        )
        root.addWidget(hdr)
        root.addWidget(rule)

        self._card = QFrame()
        if not flat_body:
            self._card.setProperty("sectionCard", True)
        self.body_layout = QVBoxLayout(self._card)
        pad = 0 if flat_body else 16
        self.body_layout.setContentsMargins(pad, 6 if flat_body else pad, pad, 6 if flat_body else pad)
        self.body_layout.setSpacing(14 if flat_body else 10)
        root.addWidget(self._card, 1)

        self.button_box = QDialogButtonBox(buttons)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        localize_standard_buttons(self.button_box, confirm="确定")
        style_dialog_buttons(self.button_box)
        if flat_body:
            f_rule, f_row, _ = studio_dialog_footer(self.button_box, footer_note, parent=self)
            root.addWidget(f_rule)
            root.addWidget(f_row)
        else:
            root.addWidget(self.button_box)


def widget_available_geometry(widget: QWidget) -> QRect:
    """Resolve screen bounds without calling QWidget.screen().

    PySide6 6.11 binds the QScreen wrapper returned by QWidget.screen() as a
    Shiboken child of the widget; re-parenting that wrapper across two cyclic
    dialogs and running garbage collection frees QApplication's live QScreen*.
    """
    parent = widget.parentWidget()
    anchor = parent if not widget.isVisible() and parent is not None else widget
    screen = QGuiApplication.screenAt(anchor.mapToGlobal(anchor.rect().center()))
    if screen is None:
        screen = QGuiApplication.primaryScreen()
    return screen.availableGeometry() if screen is not None else QRect(0, 0, 1920, 1080)


def dialog_layout(
    dialog: QDialog,
    subtitle: str,
    width: int,
    *,
    heading: bool = True,
    icon_name: str = "setting",
    compact_header: bool = False,
) -> QVBoxLayout:
    """Build standard XRR Studio modal hierarchy (icon badge + title + subtitle + rule)."""
    body = QVBoxLayout(dialog)
    pad_h = 22 if compact_header else 28
    pad_v = 14 if compact_header else 20
    body.setContentsMargins(pad_h, pad_v, pad_h, pad_v)
    body.setSpacing(10 if compact_header else 14)
    dialog.setProperty("studioDialog", True)
    available = widget_available_geometry(dialog)
    dialog.setMinimumWidth(min(width, int(available.width() * 0.9)))
    if heading:
        hdr, title_lbl, rule = build_studio_modal_header(
            dialog,
            title_text=dialog.windowTitle(),
            subtitle=subtitle,
            icon_name=icon_name,
            compact=compact_header,
        )
        dialog.windowTitleChanged.connect(title_lbl.setText)
        body.addWidget(hdr)
        body.addWidget(rule)
    elif subtitle:
        hint = QLabel(subtitle)
        hint.setObjectName("dialogDescription")
        hint.setWordWrap(True)
        body.addWidget(hint)
    return body
