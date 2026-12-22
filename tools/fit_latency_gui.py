"""Observe a real MainWindow, worker and log viewport in a disposable Qt process.

Use a fresh application: QSettings paths are process-global. The viewport
filter never requests an update or pumps the loop between worker events.
An unpainted/coalesced preview remains missing, even on a successful fit.
"""

from contextlib import contextmanager
from time import monotonic
from unittest.mock import patch

from PySide6.QtCore import QEvent, QEventLoop, QObject, QSettings, QTimer
from PySide6.QtWidgets import QApplication
from tools.fit_latency_events import GuiObservation, verify_saved_result

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.main_window import MainWindow


@contextmanager
def observe_return(name, times, key, elapsed):
    """Time the real synchronous API return inside one click or save only."""
    original = getattr(api, name)

    def observed(*args, **kwargs):
        result = original(*args, **kwargs)
        times[key] = elapsed()
        return result

    with patch.object(api, name, observed):
        yield


class PaintObserver(QObject):
    def __init__(self, window, curve):
        super().__init__(window)
        self.document = window.document
        self.canvas = window.plot_panel.view("log")
        self.curve = curve
        self.started = None

    def elapsed(self):
        return monotonic() - self.started

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Paint and watched.isVisible() and self._matches_active_curve():
            # Event filters run before QWidget paints. Record on the next
            # event-loop turn, after the matching paint has been dispatched.
            QTimer.singleShot(0, self, self._painted)
        return False

    def _matches_active_curve(self):
        return self.document.active_dataset_id == self.curve.dataset_id and self.curve.matches(self.canvas.preview_item)

    def _painted(self):
        self.curve.painted(self.elapsed())


def _show_window(app, window):
    window.resize(1280, 760)
    window.show()
    app.processEvents()
    plots = window.plot_panel
    plots.select_view("log")
    app.processEvents()
    if not plots.active_data_available() or not plots.view("log").viewport().isVisible():
        raise RuntimeError("no visible log viewport with active data")
    if not window.fit_panel.start_button.isEnabled():
        raise RuntimeError(window.fit_panel.status_text())


def _click_and_wait(panel, probe, tap, timeout):
    loop = QEventLoop()
    controller = panel.controller
    controller.stopped.connect(loop.quit)
    controller.event_received.connect(lambda event: probe.observe(event, tap.elapsed()))
    panel.preview_available.connect(probe.curve.forwarded)
    panel.result_published.connect(lambda _: probe.times.update(published_seconds=tap.elapsed()))
    deadline = QTimer()
    deadline.setSingleShot(True)
    deadline.timeout.connect(controller.force_stop)
    deadline.start(timeout * 1000)
    try:
        with observe_return("preflight_fit", probe.times, "preflight_seconds", tap.elapsed):
            tap.started = monotonic()
            panel.start_button.click()
        if not panel.is_running:
            raise RuntimeError(f"fit did not start: {panel.status_text()}")
        loop.exec()
        if not deadline.isActive():
            raise TimeoutError("GUI fit exceeded the deadline")
    finally:
        deadline.stop()


def _measure(app, window, root, timeout):
    panel = window.fit_panel
    document = window.document
    probe = GuiObservation(document.active_dataset_id, window.plot_panel._active_data())
    tap = PaintObserver(window, probe.curve)
    viewport = tap.canvas.viewport()
    viewport.installEventFilter(tap)
    start_visible = panel.start_button.isVisible()
    try:
        _click_and_wait(panel, probe, tap, timeout)
        app.processEvents()
    finally:
        viewport.removeEventFilter(tap)
    row = probe.record()
    row.update(
        origin="manual start click; preflight and write at API return, document save includes reload",
        paint="next turn after visible log viewport Paint with exact forwarded local preview x/y",
        qt_platform=app.platformName(),
        start_visible=start_visible,
    )
    if row["status"] == "fit_result" and row["published_seconds"] is not None:
        with observe_return("save_project", row, "project_write_seconds", tap.elapsed):
            document.save(root / "gui.xrrproj.json")
        row["document_save_seconds"] = tap.elapsed()
        verify_saved_result(row, document.project, probe.curve.dataset_id)
    return row


def measure_gui(project, root, timeout):
    if QApplication.instance() is not None:
        raise RuntimeError("run the latency tool in a fresh process")
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    for scope in (QSettings.Scope.UserScope, QSettings.Scope.SystemScope):
        QSettings.setPath(QSettings.Format.IniFormat, scope, str(root))
    app = QApplication([])
    app.setQuitOnLastWindowClosed(False)
    window = MainWindow(ProjectDocument(project))
    try:
        _show_window(app, window)
        return _measure(app, window, root, timeout)
    finally:
        window.close()
        app.processEvents()
