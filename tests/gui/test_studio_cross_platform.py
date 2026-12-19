"""Cross-platform bundled Studio fonts, icon lifetime, and theme regression contracts."""

from __future__ import annotations

import ast
import gc
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QSize, Qt, qInstallMessageHandler
from PySide6.QtGui import QFont, QFontDatabase, QFontInfo, QIcon, QPixmap
from PySide6.QtWidgets import QLabel, QPushButton, QTableView, QTableWidget, QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.dialog_template import StyledDialog, stacked_field, studio_info_banner
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.main_window import MainWindow
from xrr_fitter.gui.results.studio_correlation import StudioCorrelationInspector
from xrr_fitter.gui.studio_icons import studio_icon

ROOT = Path(__file__).resolve().parents[2]
GUI = ROOT / "src" / "xrr_fitter" / "gui"


def _pixel_size(widget: QWidget) -> int:
    widget.ensurePolished()
    return QFontInfo(widget.font()).pixelSize()


def _is_single_family_qfont(node: ast.AST) -> bool:
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "QFont"):
        return False
    return bool(node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str))


def _single_family_qfont_calls() -> list[str]:
    offenders: list[str] = []
    for path in sorted(GUI.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        offenders.extend(
            f"{path.relative_to(ROOT)}:{node.lineno}:{node.args[0].value}"
            for node in ast.walk(tree)
            if _is_single_family_qfont(node)
        )
    return offenders


def _max_rgba_alpha(sheet: str) -> float:
    alphas = [
        float(match.group(1)) for match in re.finditer(r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*([0-9.]+)\s*\)", sheet)
    ]
    return max(alphas) if alphas else -1.0


def test_studio_icon_detach_and_gc_preserves_live_engine(qapp) -> None:
    theme.apply_theme(qapp)
    shared = studio_icon("reset", role="icongray", size=20)
    detached = QIcon(shared)
    extra = QPixmap(20, 20)
    extra.fill(Qt.GlobalColor.transparent)
    detached.addPixmap(extra, QIcon.Mode.Selected)
    gc.collect()

    rendered = detached.pixmap(QSize(20, 20), QIcon.Mode.Normal)
    assert not rendered.isNull()
    assert rendered.deviceIndependentSize().toSize() == QSize(20, 20)


def test_stylesheet_has_valid_rgba_channels(qapp) -> None:
    del qapp
    light_max = _max_rgba_alpha(theme.build_stylesheet(theme.light_palette()))
    dark_max = _max_rgba_alpha(theme.build_stylesheet(theme.dark_palette()))
    assert 0.0 < light_max <= 255.0
    assert 0.0 < dark_max <= 255.0


def test_theme_switches_emit_no_qt_rgb_or_missing_font_warnings(qapp) -> None:
    messages: list[str] = []

    def _capture(_mode, _context, message: str) -> None:
        messages.append(message)

    previous_handler = qInstallMessageHandler(_capture)
    try:
        theme.apply_theme(qapp)
        theme.set_dark_appearance(qapp, True)
        theme.set_dark_appearance(qapp, False)
    finally:
        qInstallMessageHandler(previous_handler)

    bad = [msg for msg in messages if "QColor::fromRgb" in msg or "missing font family" in msg]
    assert bad == []


def test_bundled_font_files_and_licenses_are_present_and_registered(qapp) -> None:
    del qapp
    for filename in (*theme.BUNDLED_FONT_FILES, "THIRD_PARTY_FONT_LICENSES.txt"):
        assert (theme.FONTS_DIR / filename).is_file(), filename

    registered = theme.ensure_bundled_fonts()
    assert registered == theme.BUNDLED_FONT_FAMILIES
    assert {"Regular", "Medium", "SemiBold", "Bold"}.issubset(QFontDatabase.styles("Noto Sans SC"))
    assert {"Regular", "Medium", "SemiBold", "Bold"}.issubset(QFontDatabase.styles("Inter"))
    assert {"Regular", "Bold"}.issubset(QFontDatabase.styles("Meslo LG S"))


def test_cross_platform_font_helpers_resolve_to_bundled_families(qapp) -> None:
    del qapp
    assert _single_family_qfont_calls() == []

    ui = theme.ui_font(14, QFont.Weight.Medium)
    brand = theme.brand_font(21, QFont.Weight.Bold)
    mono = theme.mono_font(14, QFont.Weight.Normal)

    assert (QFontInfo(ui).family(), ui.pixelSize(), QFontInfo(ui).weight()) == ("Inter", 14, 500)
    assert (QFontInfo(brand).family(), brand.pixelSize(), QFontInfo(brand).weight()) == ("Plus Jakarta Sans", 21, 700)
    assert (QFontInfo(mono).family(), mono.pixelSize(), mono.fixedPitch()) == ("Meslo LG S", 14, True)
    assert "Noto Sans SC" in ui.families()


def test_create_application_installs_14px_bundled_default_font() -> None:
    probe = (
        "import json\n"
        "from PySide6.QtGui import QFontInfo\n"
        "from xrr_fitter.gui.application import create_application\n"
        "app = create_application([])\n"
        "f = app.font()\n"
        "fi = QFontInfo(f)\n"
        "print(json.dumps({'pixel': f.pixelSize(), 'resolved': fi.family(), 'families': list(f.families())}))\n"
    )
    env = {
        **os.environ,
        "QT_QPA_PLATFORM": "offscreen",
        "PYTHONPATH": str(ROOT / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    proc = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, env=env, check=True)
    payload = json.loads(proc.stdout.strip().splitlines()[-1])
    assert payload["pixel"] == 14
    assert payload["resolved"] == "Inter"
    assert {"Inter", "Noto Sans SC"}.issubset(payload["families"])
    assert "missing font family" not in proc.stderr


def test_main_window_controls_match_design_pixel_sizes_and_bundled_font(qtbot, qapp) -> None:
    theme.apply_theme(qapp)
    window = MainWindow(ProjectDocument())
    qtbot.addWidget(window)
    window.ensurePolished()

    edit_btn = window.findChild(QPushButton, "editStudioStructure")
    edit_btn.ensurePolished()
    assert QFontInfo(edit_btn.font()).family() == "Inter"

    sizes = {
        "edit": _pixel_size(edit_btn),
        "evidence": _pixel_size(window.findChild(QPushButton, "studioEvidence")),
        "export": _pixel_size(window.findChild(QPushButton, "exportResultsButton")),
        "params": _pixel_size(window.findChild(QTableWidget, "parameterTable")),
        "points": _pixel_size(window.findChild(QTableView, "measurementPoints")),
        "menubar": _pixel_size(window.menuBar()),
    }
    assert sizes == dict.fromkeys(sizes, 14)


def test_correlation_and_dialog_controls_match_design_pixel_sizes(qtbot, qapp) -> None:
    theme.apply_theme(qapp)

    corr = StudioCorrelationInspector()
    qtbot.addWidget(corr)
    assert _pixel_size(corr.findChild(QLabel, "studioSampleSectionTitle")) == 18
    assert _pixel_size(corr.profile_button) == 14

    dialog = StyledDialog("对话框标题", "副标题说明文字")
    qtbot.addWidget(dialog)
    field_box = stacked_field("字段名称", QPushButton("动作"))
    banner_box, banner_lbl = studio_info_banner("横幅提示文字")
    dialog.body_layout.addWidget(field_box)
    dialog.body_layout.addWidget(banner_box)

    assert _pixel_size(dialog.findChild(QLabel, "dialogHeader")) == 21
    assert _pixel_size(dialog.findChild(QLabel, "dialogDescription")) == 14
    assert _pixel_size(field_box.findChild(QLabel)) == 14
    assert _pixel_size(banner_lbl) == 14
