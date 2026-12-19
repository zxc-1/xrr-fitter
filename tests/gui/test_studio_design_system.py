"""Contracts for unified XRR Studio design tokens, vector icons, and custom widgets."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication, QCheckBox

from xrr_fitter.gui import theme

EXPECTED_LIGHT_STUDIO = {
    "base": "#FFFFFF",
    "bg": "#F0F4F7",
    "soft": "#F5F8FA",
    "stroke": "#DCE4EB",
    "edge": "#CCD7E1",
    "ink": "#132C3C",
    "body": "#334C5C",
    "mute": "#597080",
    "subtle": "#718695",
    "icongray": "#4C6576",
    "accent": "#007B73",
    "tint": "#E3F5F1",
    "primary": "#FFFFFF",
    "blue": "#316ACE",
    "orange": "#E47836",
    "green": "#168160",
    "green_bg": "#E6F7F0",
    "grid": "#E5EBF0",
    "lav": "#7468CC",
    "danger": "#B93E43",
    "warn": "#A15312",
}

EXPECTED_DARK_STUDIO = {
    "base": "#162330",
    "bg": "#0A131D",
    "soft": "#1C2C3C",
    "stroke": "#2D4050",
    "edge": "#395067",
    "ink": "#EDF5FF",
    "body": "#D1DFEC",
    "mute": "#A9BDCD",
    "subtle": "#93A9BD",
    "icongray": "#ACC2D2",
    "accent": "#56DFCA",
    "tint": "#163F40",
    "primary": "#0B282B",
    "blue": "#72AEFF",
    "orange": "#FFAC6B",
    "green": "#4EDBA7",
    "green_bg": "#123F36",
    "grid": "#293A4C",
    "lav": "#ADA5F7",
    "danger": "#FF9D98",
    "warn": "#FFBD71",
}


def _opaque_rgb(image: QImage) -> set[tuple[int, int, int]]:
    converted = image.convertToFormat(QImage.Format.Format_ARGB32)
    coords = ((x, y) for x in range(converted.width()) for y in range(converted.height()))
    colors = (QColor.fromRgba(converted.pixel(x, y)) for x, y in coords)
    return {(c.red(), c.green(), c.blue()) for c in colors if c.alpha() >= 140}


def test_light_studio_palette_tokens_match_design_catalog() -> None:
    actual = {key: getattr(theme.LIGHT_TOKENS, key).upper() for key in EXPECTED_LIGHT_STUDIO}
    assert actual == EXPECTED_LIGHT_STUDIO


def test_dark_studio_palette_tokens_match_design_catalog() -> None:
    actual = {key: getattr(theme.DARK_TOKENS, key).upper() for key in EXPECTED_DARK_STUDIO}
    assert actual == EXPECTED_DARK_STUDIO


def test_studio_vector_icons_render_nonempty_strokes(qapp: QApplication) -> None:
    from xrr_fitter.gui.studio_icons import STUDIO_ICON_NAMES, studio_icon

    assert len(STUDIO_ICON_NAMES) >= 36
    previous = qapp.palette()
    try:
        qapp.setPalette(theme.light_palette())
        rendered = [studio_icon(name, role="icongray", size=20).pixmap(QSize(20, 20)) for name in STUDIO_ICON_NAMES]
        assert all(not pix.isNull() and bool(_opaque_rgb(pix.toImage())) for pix in rendered)
    finally:
        qapp.setPalette(previous)


def test_studio_vector_icons_retint_across_themes(qapp: QApplication) -> None:
    from xrr_fitter.gui.studio_icons import studio_icon

    previous = qapp.palette()
    try:
        icon = studio_icon("database", role="accent", size=20)
        qapp.setPalette(theme.light_palette())
        light_pixels = _opaque_rgb(icon.pixmap(QSize(20, 20)).toImage())
        qapp.setPalette(theme.dark_palette())
        dark_pixels = _opaque_rgb(icon.pixmap(QSize(20, 20)).toImage())
        assert light_pixels and dark_pixels and light_pixels != dark_pixels
    finally:
        qapp.setPalette(previous)


def test_toggle_switch_behaves_as_checkbox_and_paints_pill_states(qtbot) -> None:
    from xrr_fitter.gui.studio_widgets import ToggleSwitch

    switch = ToggleSwitch("高级模式")
    qtbot.addWidget(switch)
    switch.setPalette(theme.light_palette())
    switch.resize(180, 28)
    switch.show()
    qtbot.waitExposed(switch)
    assert isinstance(switch, QCheckBox) and not switch.isChecked()

    off_bytes = switch.grab().toImage().bits().tobytes()
    qtbot.mouseClick(switch, Qt.MouseButton.LeftButton, pos=switch.rect().center())
    assert switch.isChecked()
    assert off_bytes != switch.grab().toImage().bits().tobytes()

    switch.setFocus()
    qtbot.keyClick(switch, Qt.Key.Key_Space)
    assert not switch.isChecked()


def test_value_slider_tracks_bounds_and_commits(qtbot) -> None:
    from xrr_fitter.gui.studio_sliders import ValueSlider

    single = ValueSlider()
    qtbot.addWidget(single)
    single.resize(200, 22)
    single.set_bounds(0.0, 10.0)
    single.set_value(2.5)
    assert single.ratio() == 0.25
    committed: list[float] = []
    single.value_committed.connect(committed.append)
    single.show()
    qtbot.waitExposed(single)
    qtbot.mouseClick(single, Qt.MouseButton.LeftButton, pos=QPoint(150, 11))
    assert committed and 6.0 <= committed[-1] <= 9.0


def test_dual_range_slider_tracks_interval_and_commits(qtbot) -> None:
    from xrr_fitter.gui.studio_sliders import DualRangeSlider

    dual = DualRangeSlider()
    qtbot.addWidget(dual)
    dual.resize(240, 24)
    dual.set_domain(0.0, 12.0)
    dual.set_range(1.0, 9.0)
    assert dual.values() == (1.0, 9.0)
    ranges: list[tuple[float, float]] = []
    dual.range_committed.connect(lambda low, high: ranges.append((low, high)))
    dual.show()
    qtbot.waitExposed(dual)
    qtbot.mouseClick(dual, Qt.MouseButton.LeftButton, pos=QPoint(200, 12))
    assert ranges and ranges[-1][0] == 1.0 and ranges[-1][1] > 9.0


def test_sparkline_paints_log_curve_without_numpy() -> None:
    from xrr_fitter.gui.studio_widgets import paint_sparkline, sparkline_points

    curve = tuple(10.0 ** (-0.08 * idx) for idx in range(100))
    pts = sparkline_points(QRectF(10.0, 10.0, 80.0, 24.0), curve)
    assert len(pts) >= 16 and pts[0].y() < pts[-1].y()

    canvas = QImage(100, 44, QImage.Format.Format_ARGB32)
    canvas.fill(Qt.GlobalColor.transparent)
    painter = QPainter(canvas)
    paint_sparkline(painter, QRectF(10.0, 10.0, 80.0, 24.0), curve, "#316ACE")
    painter.end()
    assert _opaque_rgb(canvas)


def test_start_page_uses_vector_icons_real_sparklines_and_inspector_film_modes(qtbot) -> None:
    from PySide6.QtWidgets import QLabel, QPushButton

    from xrr_fitter.gui.film_art import FilmIllustration
    from xrr_fitter.gui.main_window import MainWindow
    from xrr_fitter.gui.studio_widgets import SparklineWidget

    window = MainWindow()
    qtbot.addWidget(window)
    window.resize(1600, 1000)
    window.show()
    qtbot.waitExposed(window)
    start = window.start_page
    assert start.isVisible()
    upload = start.findChild(QLabel, "studioUpload")
    assert upload is not None and upload.text() == "" and upload.pixmap() is not None and not upload.pixmap().isNull()
    sparks = start.findChildren(SparklineWidget)
    assert len(sparks) == 2
    assert start.geometry().bottom() >= window.height() - 2
    choose = start.findChild(QPushButton, "chooseMeasurement")
    assert choose is not None and not choose.icon().isNull()

    card_art = FilmIllustration(mode="inspector")
    qtbot.addWidget(card_art)
    card_art.set_callouts(("Mo", "Si", "Si 基底"))
    card_art.resize(306, 154)
    card_art.show()
    qtbot.waitExposed(card_art)
    assert card_art.callouts == ("Mo", "Si", "Si 基底")
    assert bool(_opaque_rgb(card_art.grab().toImage()))


def test_workspace_command_bar_matches_studio_controls(qtbot) -> None:
    from PySide6.QtWidgets import QPushButton, QToolButton

    from xrr_fitter.gui.main_window import MainWindow

    window = MainWindow()
    qtbot.addWidget(window)
    window.start_page.dismiss()
    assert window.findChild(QToolButton, "studioProjectButton") is not None
    assert window.findChild(QToolButton, "toolbarUndoButton") is not None
    assert window.findChild(QToolButton, "toolbarHelpButton") is not None
    ind = window.findChild(QToolButton, "batchModeIndependent")
    joint = window.findChild(QToolButton, "batchModeJoint")
    assert [ind.text(), joint.text()] == ["独立拟合", "联合拟合"]
    assert window.batch_mode_segment.property("studioSegment") is True
    export_btn = window.findChild(QPushButton, "exportResultsButton")
    assert export_btn.text() == "导出" and not export_btn.icon().isNull()
    fit_btn = window.findChild(QToolButton, "startFitToolButton")
    assert fit_btn.text() == "开始拟合" and not fit_btn.icon().isNull()
