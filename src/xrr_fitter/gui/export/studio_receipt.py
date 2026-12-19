"""XRR Studio grouped file-manifest receipt view for `ExportSummaryDialog`."""

from __future__ import annotations

import re
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from xrr_fitter.gui.studio_icons import studio_pixmap

DATASET_DIR_PREFIX_RE = re.compile(r"^\d+-(.+)$")


def _clean_group_name(folder: str) -> str:
    match = DATASET_DIR_PREFIX_RE.match(folder)
    return match.group(1) if match else folder


def parse_summary_files(summary: str, run_directory: Path) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Extract `(group_title, (filename, ...))` pairs from `export_summary` output."""
    prefix = str(run_directory).rstrip("/\\")
    if not prefix:
        return ()
    groups: dict[str, list[str]] = {}
    for raw_line in summary.splitlines():
        line = raw_line.strip()
        if not line.startswith(prefix):
            continue
        path_part = line.split(" (", 1)[0].strip()
        try:
            rel = Path(path_part).relative_to(run_directory)
        except ValueError:
            continue
        if not rel.parts:
            continue
        group = "运行目录" if len(rel.parts) == 1 else _clean_group_name(rel.parts[0])
        groups.setdefault(group, []).append(rel.name)
    return tuple((title, tuple(names)) for title, names in groups.items())


def build_receipt_folder_banner(run_directory: Path, parent: QWidget | None = None) -> QFrame:
    """Build the 61px `#E3F5F1` folder banner (`Exports   /   run_003`)."""
    banner = QFrame(parent)
    banner.setProperty("studioBanner", "info")
    banner.setFixedHeight(58)
    row = QHBoxLayout(banner)
    row.setContentsMargins(16, 0, 16, 0)
    row.setSpacing(12)
    icon_lbl = QLabel(banner)
    icon_lbl.setFixedSize(22, 22)
    icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    icon_lbl.setPixmap(studio_pixmap("folder", role="accent", size=19, scale=2.0, palette=banner.palette()))
    parent_name = run_directory.parent.name
    folder_text = f"{parent_name}   /   {run_directory.name}" if parent_name else run_directory.name
    txt = QLabel(folder_text, banner)
    txt.setObjectName("studioReceiptFolderText")
    row.addWidget(icon_lbl)
    row.addWidget(txt, 1)
    return banner


def _build_file_cell(filename: str, parent: QWidget) -> QWidget:
    cell = QWidget(parent)
    row = QHBoxLayout(cell)
    row.setContentsMargins(2, 4, 8, 4)
    row.setSpacing(10)
    icon_lbl = QLabel(cell)
    icon_lbl.setFixedSize(18, 18)
    icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    icon_lbl.setPixmap(studio_pixmap("doc", role="accent", size=17, scale=2.0, palette=cell.palette()))
    name_lbl = QLabel(filename, cell)
    name_lbl.setObjectName("studioReceiptFileName")
    row.addWidget(icon_lbl)
    row.addWidget(name_lbl, 1)
    return cell


def build_receipt_files_view(
    groups: tuple[tuple[str, tuple[str, ...]], ...],
    parent: QWidget | None = None,
) -> QFrame:
    """Build an opaque scrollable Studio 2-column grouped file manifest view."""
    host = QFrame(parent)
    host.setObjectName("studioModalSurface")
    host.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    host_box = QVBoxLayout(host)
    host_box.setContentsMargins(0, 0, 0, 0)
    host_box.setSpacing(0)

    scroll = QScrollArea(host)
    scroll.setObjectName("studioReceiptScroll")
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    host_box.addWidget(scroll)

    surface = QFrame(scroll)
    surface.setObjectName("studioModalSurface")
    col = QVBoxLayout(surface)
    col.setContentsMargins(0, 6, 0, 6)
    col.setSpacing(16)

    for group_title, filenames in groups:
        block = QWidget(surface)
        block.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        bcol = QVBoxLayout(block)
        bcol.setContentsMargins(0, 0, 0, 0)
        bcol.setSpacing(10)

        hrow = QHBoxLayout()
        hrow.setSpacing(16)
        heading = QLabel(group_title, block)
        heading.setProperty("sectionHeader", True)
        pill = QLabel(f"{len(filenames)} 个文件", block)
        pill.setObjectName("studioMutedCountPill")
        pill.setFixedHeight(24)
        pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hrow.addWidget(heading)
        hrow.addWidget(pill)
        hrow.addStretch(1)
        bcol.addLayout(hrow)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(28)
        grid.setVerticalSpacing(6)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        for idx, filename in enumerate(filenames):
            grid.addWidget(_build_file_cell(filename, block), idx // 2, idx % 2)
        bcol.addLayout(grid)
        col.addWidget(block)

    col.addStretch(1)
    scroll.setWidget(surface)
    return host
