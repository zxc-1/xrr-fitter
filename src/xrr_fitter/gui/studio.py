"""Native launch surface and example preview cards for the analysis workspace."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEvent, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui import theme
from xrr_fitter.gui.film_art import FilmIllustration
from xrr_fitter.gui.studio_icons import studio_icon, studio_pixmap
from xrr_fitter.gui.studio_widgets import SparklineWidget

EXAMPLES = Path(__file__).resolve().parents[3] / "examples"
DATA_SUFFIXES = (".xy", ".dat", ".txt")


def _read_example_intensities(path: Path) -> tuple[float, ...]:
    """Read real reflectivity values from a shipped example data file without numpy."""
    values: list[float] = []
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            for raw in handle:
                line = raw.strip()
                if not line or line.startswith(("#", ";", "//")):
                    continue
                parts = line.split()
                if len(parts) < 2:
                    continue
                try:
                    values.append(float(parts[1]))
                except ValueError:
                    continue
    except OSError:
        return ()
    return tuple(values)


class DropTarget(QFrame):
    """Drag-and-drop landing zone for measurement curves and folders."""

    dropped = Signal(tuple, bool)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("studioDropTarget")
        self.setAcceptDrops(True)

    @staticmethod
    def paths(mime) -> tuple[Path, ...]:
        if not mime.hasUrls() or any(not url.isLocalFile() for url in mime.urls()):
            return ()
        paths = tuple(Path(url.toLocalFile()) for url in mime.urls())
        if len(paths) == 1 and paths[0].is_dir():
            return paths
        if all(path.is_file() and path.suffix.lower() in DATA_SUFFIXES for path in paths):
            return paths
        return ()

    def dragEnterEvent(self, event) -> None:  # noqa: N802 - Qt override
        if self.paths(event.mimeData()):
            event.acceptProposedAction()
            self.setProperty("dragging", True)
            theme.repolish(self)

    def dragLeaveEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        self.setProperty("dragging", False)
        theme.repolish(self)

    def dropEvent(self, event) -> None:  # noqa: N802 - Qt override
        self.dragLeaveEvent(event)
        paths = self.paths(event.mimeData())
        if paths:
            event.acceptProposedAction()
            self.dropped.emit(paths, paths[0].is_dir())


class _IconBadge(QLabel):
    """Rounded icon badge whose vector icon automatically re-tints on theme changes."""

    def __init__(self, icon_name: str, *, role: str = "accent", box_px: int = 48, glyph_px: int = 24) -> None:
        super().__init__()
        self._icon_name = icon_name
        self._role = role
        self._glyph_px = glyph_px
        self.setFixedSize(box_px, box_px)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._refresh_icon()

    def _refresh_icon(self) -> None:
        self.setPixmap(
            studio_pixmap(self._icon_name, role=self._role, size=self._glyph_px, scale=2.0, palette=self.palette())
        )

    def changeEvent(self, event) -> None:  # noqa: N802 - Qt override
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            self._refresh_icon()


class _ExampleCardButton(QPushButton):
    """Example project card showing a real reflectivity sparkline, label, and chevron."""

    def __init__(self, title: str, name: str, values: tuple[float, ...], color_role: str, callback) -> None:
        super().__init__()
        self.setObjectName(name)
        self.setAccessibleName(title)
        self.setProperty("exampleCard", True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(55)
        self.clicked.connect(callback)

        row = QHBoxLayout(self)
        row.setContentsMargins(14, 10, 14, 10)
        row.setSpacing(12)
        self.sparkline = SparklineWidget(values, color_role=color_role, parent=self)
        self.sparkline.setFixedSize(56, 24)
        self.sparkline.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        title_label = QLabel(title, self)
        title_label.setObjectName(f"{name}Title")
        title_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        chevron = _IconBadge("right", role="icongray", box_px=18, glyph_px=15)
        chevron.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        row.addWidget(self.sparkline)
        row.addWidget(title_label, 1)
        row.addWidget(chevron)


class _OpenProjectRowButton(QPushButton):
    """Full-width row button with left folder icon, label, and trailing chevron."""

    def __init__(self, title: str, name: str, callback) -> None:
        super().__init__()
        self.setObjectName(name)
        self.setAccessibleName(title)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(54)
        self.clicked.connect(callback)

        row = QHBoxLayout(self)
        row.setContentsMargins(8, 0, 6, 0)
        row.setSpacing(14)
        leading = _IconBadge("folder", role="icongray", box_px=22, glyph_px=20)
        leading.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        text = QLabel(title, self)
        text.setObjectName(f"{name}Title")
        text.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        trailing = _IconBadge("right", role="icongray", box_px=18, glyph_px=16)
        trailing.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        row.addWidget(leading)
        row.addWidget(text, 1)
        row.addWidget(trailing)


def _label(text: str, name: str, *, centered: bool = False) -> QLabel:
    widget = QLabel(text)
    widget.setObjectName(name)
    if centered:
        widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return widget


def _launch_button(
    label: str,
    name: str,
    callback,
    *,
    primary: bool = False,
    icon_name: str | None = None,
    min_width: int = 0,
) -> QPushButton:
    button = QPushButton(label)
    button.setObjectName(name)
    button.setAccessibleName(label)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setMinimumHeight(42)
    if min_width:
        button.setMinimumWidth(min_width)
    if primary:
        button.setProperty("primary", True)
    if icon_name is not None:
        button.setIcon(studio_icon(icon_name, role="primary" if primary else "body", size=17))
        button.setIconSize(QSize(17, 17))
    button.clicked.connect(callback)
    return button


class StartPage(QWidget):
    """Welcome sheet over an empty document. Never obscures an imported dataset."""

    visibility_changed = Signal(bool)

    def __init__(self, window) -> None:
        super().__init__(window)
        self.owner = window
        self.setObjectName("studioStart")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setAccessibleName("开始分析")
        self._dismissed = False

        root = QGridLayout(self)
        root.setContentsMargins(54, 24, 54, 24)
        self._panel = self._build_welcome_card(window)
        root.addWidget(self._panel, 0, 0, Qt.AlignmentFlag.AlignCenter)

        window.workspace_splitter.installEventFilter(self)
        window.installEventFilter(self)
        window.document.project_changed.connect(self.refresh)
        window.document.document_replaced.connect(self._replaced)
        self.refresh()

    def _build_welcome_card(self, window) -> QFrame:
        panel = QFrame()
        panel.setObjectName("studioWelcomeCard")
        panel.setFixedSize(1210, 640)
        panel.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)

        row = QHBoxLayout(panel)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        hero = FilmIllustration(hero=True)
        hero.setFixedWidth(557)
        row.addWidget(hero)

        right = QWidget()
        content = QVBoxLayout(right)
        content.setContentsMargins(58, 56, 56, 30)
        content.setSpacing(0)
        content.addWidget(_label("开始分析", "studioWelcomeTitle"))
        content.addSpacing(8)
        content.addWidget(_label("导入测量曲线，或打开项目继续分析。", "studioIntro"))
        content.addSpacing(26)
        content.addWidget(self._build_drop_target(window))
        content.addSpacing(18)
        content.addWidget(_OpenProjectRowButton("打开已有项目", "studioOpenProject", window.open_project_dialog))
        content.addSpacing(18)
        self._examples(content)
        content.addStretch(1)
        links = QHBoxLayout()
        links.setContentsMargins(0, 4, 0, 0)
        links.addStretch(1)
        blank = _launch_button("进入空白工作台  ›", "enterWorkspace", self.dismiss)
        blank.setFixedHeight(26)
        links.addWidget(blank)
        content.addLayout(links)
        row.addWidget(right, 1)
        return panel

    def _build_drop_target(self, window) -> DropTarget:
        self.drop_target = DropTarget()
        self.drop_target.setFixedHeight(240)
        self.drop_target.dropped.connect(self._dropped)
        target = QVBoxLayout(self.drop_target)
        target.setContentsMargins(24, 24, 24, 24)
        target.setSpacing(0)
        upload = _IconBadge("upload", role="accent", box_px=48, glyph_px=24)
        upload.setObjectName("studioUpload")
        target.addWidget(upload, 0, Qt.AlignmentFlag.AlignHCenter)
        target.addSpacing(14)
        target.addWidget(_label("拖入测量文件或文件夹", "studioDropTitle", centered=True))
        target.addSpacing(6)
        target.addWidget(_label("支持 .xy、.dat 和 .txt 格式", "studioFormats", centered=True))
        target.addSpacing(20)
        files = QHBoxLayout()
        files.setSpacing(14)
        panel_data = window.data_panel
        self.choose = _launch_button(
            "选择文件",
            "chooseMeasurement",
            panel_data.import_files_button.click,
            primary=True,
            icon_name="doc",
            min_width=165,
        )
        folder = _launch_button(
            "导入文件夹",
            "chooseFolder",
            panel_data.import_folder_button.click,
            icon_name="folder",
            min_width=171,
        )
        files.addStretch(1)
        files.addWidget(self.choose)
        files.addWidget(folder)
        files.addStretch(1)
        target.addLayout(files)
        return self.drop_target

    def _examples(self, content: QVBoxLayout) -> None:
        examples = QHBoxLayout()
        examples.setSpacing(13)
        for stem, text, name, color_role in (
            ("single-layer", "SiO₂ 单层膜", "openSingleExample", "lav"),
            ("mo-si-periodic", "Mo / Si 周期膜", "openPeriodicExample", "blue"),
        ):
            path = EXAMPLES / f"{stem}.xrrproj.json"
            xy_path = path.with_name(f"{stem}.xy")
            if path.is_file() and xy_path.is_file():
                values = _read_example_intensities(xy_path)
                card = _ExampleCardButton(
                    text,
                    name,
                    values,
                    color_role,
                    lambda _checked=False, target=path: self._open_example(target),
                )
                examples.addWidget(card, 1)
        if examples.count():
            content.addWidget(_label("示例项目", "studioExamples"))
            content.addSpacing(10)
            content.addLayout(examples)

    def _open_example(self, path: Path) -> None:
        try:
            self.owner.document.load_example(path)
        except (OSError, ValueError, TypeError) as error:
            QMessageBox.critical(self, "无法打开示例", f"{type(error).__name__}: {error}")

    def _dropped(self, paths: tuple[Path, ...], folder: bool) -> None:
        if self.owner.data_panel.import_files_button.isEnabled():
            self.owner.data_panel._confirm_import(paths, folder=folder)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt override
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if theme.is_dark_palette(self.palette()):
            painter.fillRect(self.rect(), QColor("#0A131D"))
        else:
            grad = QLinearGradient(0.0, 0.0, float(self.width()), float(self.height()))
            grad.setColorAt(0.0, QColor("#EFF6F7"))
            grad.setColorAt(0.5, QColor("#F5F8FB"))
            grad.setColorAt(1.0, QColor("#E9F2F4"))
            painter.fillRect(self.rect(), grad)
            card = QRectF(self._panel.geometry())
            painter.setPen(Qt.PenStyle.NoPen)
            for step in range(12, 0, -1):
                spread = step * 1.8
                shadow_rect = card.adjusted(-spread, spread * 0.45, spread, spread * 1.15)
                painter.setBrush(QColor(29, 78, 90, 3))
                painter.drawRoundedRect(shadow_rect, 20.0 + spread * 0.8, 20.0 + spread * 0.8)
        painter.end()

    def _sync_geometry(self) -> None:
        top = self.owner.workspace_splitter.geometry().top()
        height = max(0, self.owner.height() - top)
        self.setGeometry(0, top, self.owner.width(), height)
        compact_w = min(1210, max(960, self.width() - 60))
        compact_h = min(640, max(540, self.height() - 48))
        self._panel.setFixedSize(compact_w, compact_h)

    def eventFilter(self, watched, event) -> bool:  # noqa: N802 - Qt override
        if event.type() in (QEvent.Type.Resize, QEvent.Type.Move, QEvent.Type.Show):
            self._sync_geometry()
            if self.isVisible():
                self.raise_()
        return False

    def _replaced(self, *_) -> None:
        self._dismissed = False
        self.refresh()

    def dismiss(self) -> None:
        self._dismissed = True
        self.refresh()
        self.owner.data_panel.import_files_button.setFocus()

    def refresh(self, *_) -> None:
        doc = self.owner.document
        visible = not (self._dismissed or doc.project.datasets or doc.is_dirty or self.owner.guidance_is_visible())
        changed = self.isHidden() == visible
        self.setVisible(visible)
        if changed:
            self.visibility_changed.emit(visible)
            if visible:
                self.choose.setFocus()
        if visible:
            self._sync_geometry()
            self.raise_()
