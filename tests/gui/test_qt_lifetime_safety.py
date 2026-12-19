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


def test_no_bare_qsignalblocker_assignments_in_gui_sources() -> None:
    """Every QSignalBlocker in src/xrr_fitter/gui must be managed by a with/ExitStack block."""
    assert _bare_qsignalblocker_sites() == []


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
    plot.deleteLater()
    qapp.sendPostedEvents()
