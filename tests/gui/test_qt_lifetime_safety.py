"""Regression tests for Shiboken/Qt C++ wrapper lifetime crashes on macOS."""

from __future__ import annotations

import ast
import gc
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.command_icons import GLYPH_COMMANDS, command_icon
from xrr_fitter.gui.plots.plot_icons import PAINTERS, plot_icon
from xrr_fitter.gui.workspace import WorkspaceSnapshot, WorkspaceView

GUI_ROOT = Path(__file__).resolve().parents[2] / "src" / "xrr_fitter" / "gui"


def _is_qsignalblocker_call(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "QSignalBlocker"


def _bare_qsignalblocker_sites() -> list[str]:
    offenders: list[str] = []
    for path in sorted(GUI_ROOT.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
                continue
            value = getattr(node, "value", None)
            if value is None:
                continue
            rel = path.relative_to(GUI_ROOT).as_posix()
            offenders.extend(f"{rel}:{sub.lineno}" for sub in ast.walk(value) if _is_qsignalblocker_call(sub))
    return offenders


def test_plot_and_command_icon_detach_survives_garbage_collection(qapp) -> None:
    """QIcon::addPixmap triggers QIconEngine::clone(); cloned engines must survive GC."""
    theme.apply_theme(qapp)
    extra = QPixmap(20, 20)
    extra.fill(Qt.GlobalColor.transparent)
    for name in PAINTERS:
        detached = QIcon(plot_icon(name, size=20))
        detached.addPixmap(extra, QIcon.Mode.Selected)
        gc.collect()
        rendered = detached.pixmap(QSize(20, 20), QIcon.Mode.Normal)
        assert not rendered.isNull()
        assert rendered.deviceIndependentSize().toSize() == QSize(20, 20)
    for cmd in GLYPH_COMMANDS:
        detached = QIcon(command_icon(cmd))
        detached.addPixmap(extra, QIcon.Mode.Selected)
        gc.collect()
        rendered = detached.pixmap(QSize(20, 20), QIcon.Mode.Normal)
        assert not rendered.isNull()


def test_workspace_apply_unblocks_signals_before_widget_destruction_on_error(qapp) -> None:
    """An exception inside WorkspaceView._apply must unblock signals before stack retention."""
    root = QWidget()
    broken_toggle = QWidget(root)
    view = WorkspaceView(root, None, None, None, None, broken_toggle)  # type: ignore[arg-type]
    captured_exc: BaseException | None = None
    try:
        view._apply(WorkspaceSnapshot(None, None, None, None, True))
    except AttributeError as exc:
        captured_exc = exc
    assert captured_exc is not None
    assert not broken_toggle.signalsBlocked()
    root.deleteLater()
    qapp.sendPostedEvents()
    del captured_exc
    gc.collect()


def _widget_screen_sites() -> list[str]:
    offenders: list[str] = []
    for path in sorted(GUI_ROOT.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        rel = path.relative_to(GUI_ROOT).as_posix()
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "screen"
                and not (
                    isinstance(node.func.value, ast.Name) and node.func.value.id in {"QApplication", "QGuiApplication"}
                )
            ):
                offenders.append(f"{rel}:{node.lineno}")
    return offenders


def test_no_bare_qsignalblocker_assignments_in_gui_sources() -> None:
    """Every QSignalBlocker in src/xrr_fitter/gui must be managed by a with/ExitStack block."""
    assert _bare_qsignalblocker_sites() == []


def test_no_instance_screen_calls_in_gui_sources() -> None:
    """QWidget/QWindow .screen() re-parents QScreen in Shiboken and segfaults on cyclic GC."""
    assert _widget_screen_sites() == []


def test_repeated_cyclic_dialogs_keep_primary_screen_alive_after_gc(qapp) -> None:
    """Opening two studio dialogs and running cyclic GC must not free QApplication.primaryScreen()."""
    from xrr_fitter.gui.structure.dialogs import LayerDialog

    first = LayerDialog()
    second = LayerDialog()
    del first, second
    gc.collect()
    screen = qapp.primaryScreen()
    assert screen is not None
    assert screen.availableGeometry().width() > 0
    probe = QPixmap(44, 44)
    assert not probe.isNull()


def test_live_reflectivity_plot_release_stops_viewbox_reposition_callbacks(qapp) -> None:
    """Released LiveReflectivityPlot must not touch C++ ViewBox matrices during DeferredDelete."""
    from xrr_fitter.gui.plots.live import LiveReflectivityPlot

    plot = LiveReflectivityPlot()
    plot.resize(320, 240)
    plot.release()
    calls = 0
    original = plot.plot_item.vb.viewPixelSize

    def _spy():
        nonlocal calls
        calls += 1
        return original()

    plot.plot_item.vb.viewPixelSize = _spy  # type: ignore[method-assign]
    plot.plot_item.vb.sigResized.emit(plot.plot_item.vb)
    plot.plot_item.vb.sigRangeChanged.emit(plot.plot_item.vb, plot.plot_item.vb.viewRange(), (True, True))
    plot._reposition_annotations()
    assert calls == 0
    plot.close()
    plot.deleteLater()
    qapp.sendPostedEvents()


def test_unreferenced_cyclic_plot_panel_survives_gc_inside_paint_event(qapp, monkeypatch) -> None:
    """Cyclic GC triggered mid-paint must not destroy an unreferenced owning PlotPanel."""
    import pyqtgraph as pg
    from tests.support.model_cases import prepared_data

    from xrr_fitter.gui.plots.panel import PlotPanel

    orig_paint = pg.GraphicsView.paintEvent
    gc_runs = 0

    def _gc_paint(self, event):
        nonlocal gc_runs
        gc_runs += 1
        gc.collect()
        return orig_paint(self, event)

    monkeypatch.setattr(pg.GraphicsView, "paintEvent", _gc_paint)
    panel = PlotPanel()
    panel.set_dataset("curve", prepared_data())
    panel.resize(640, 420)
    panel.show()
    del panel
    qapp.processEvents()
    assert gc_runs > 0
    for widget in list(qapp.topLevelWidgets()):
        if isinstance(widget, PlotPanel):
            widget.close()
            widget.deleteLater()
    qapp.sendPostedEvents()
    gc.collect()
