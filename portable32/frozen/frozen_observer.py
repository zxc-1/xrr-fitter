"""Observers only. Never create an application or launch a solver from the hook."""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(os.environ["PROBE_ROOT"])
PHASE = os.environ["PROBE_PHASE"]
KERNEL = "xrr_fitter.physics._kernel"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(name, obj):
    with (ROOT / (name + ".json")).open("x", encoding="utf-8") as f:
        json.dump(obj, f, allow_nan=False, indent=2)


def origin():
    from importlib.machinery import ExtensionFileLoader

    mod = sys.modules[KERNEL]
    binary = Path(mod.__file__).resolve(strict=True)
    require(isinstance(mod.__loader__, ExtensionFileLoader), "not an extension")
    frozen = bool(getattr(sys, "frozen", False))
    if frozen:
        expected = Path(sys._MEIPASS).resolve() / "xrr_fitter/physics/_kernel.cp312-win_amd64.pyd"
        require(sys.platform == "win32" and binary == expected, "unexpected frozen kernel")
    return dict(pid=os.getpid(), ppid=os.getppid(), frozen=frozen, phase=PHASE,
                kernel=binary.name, kernel_sha256=sha(binary.read_bytes()))


def signature(fit):
    import numpy as np

    w, ex = fit.best_candidate, fit.execution
    require(w and w.valid and not fit.skipped_stages and ex.preview and not ex.automatic
            and ex.strategy == "global" and ex.history_id is None
            and list(ex.executed_stages) == list("ABCDE"), "unexpected fit")
    require(len(w.model_normalized) == 128 and np.isfinite(w.model_normalized).all()
            and np.isfinite(w.residuals).all(), "invalid model")
    return dict(winner=w.candidate_id, objective=w.objective, model_sha256=sha(w.model_normalized.tobytes()),
                residual_sha256=sha(w.residuals.tobytes()), parameters={v.name: v.value for v in w.parameters},
                confidence=fit.confidence.value, stages=list(ex.executed_stages), preview=ex.preview)


def outcome_signature(outcome):
    item, = outcome.datasets
    require(not outcome.cancelled and outcome.mode == "independent" and item.dataset_id == "single-layer",
            "unexpected outcome")
    return signature(item.fit_result)


def observe_worker():
    import multiprocessing as mp
    import threading
    from collections import Counter

    calls = Counter()

    def native(frame, event, fn):
        if event == "c_call" and getattr(fn, "__self__", None) is sys.modules[KERNEL]:
            calls[threading.get_native_id()] += 1

    def watch(frame, event, arg):
        if event == "c_call":
            native(frame, event, arg)
        elif (event == "call" and frame.f_code.co_name == "_put"
              and frame.f_globals.get("__name__") == "xrr_fitter.services.workers"
              and frame.f_locals["kind"] == "fit_result"):
            sys.setprofile(None)
            threading.setprofile(None)
            result = outcome_signature(frame.f_locals["payload"].result)
            write(f"child-{os.getpid()}", dict(**origin(), start_method=mp.get_start_method(),
                  native_calls=sum(calls.values()), thread_calls=dict(calls), result=result))

    require(PHASE == "fit", "unexpected restart worker")
    threading.setprofile(native)
    sys.setprofile(watch)


def drive(app):
    import multiprocessing as mp
    import traceback
    from PySide6.QtCore import QSettings, QTimer, Qt
    from PySide6.QtTest import QTest
    from xrr_fitter import api

    saved = ROOT / "saved.xrrproj.json"
    obs = dict(qt=app.platformName(), phase=PHASE)
    events, results, errors = [], [], []
    win = None

    def guarded(fn):
        def call(*args):
            try:
                fn(*args)
            except BaseException as exc:
                trace = [f"{Path(t.filename).name}:{t.lineno}:{t.name}" for t in traceback.extract_tb(exc.__traceback__)]
                write(f"error-{os.getpid()}", dict(**obs, error=type(exc).__name__, trace=trace, errors=errors))
                app.exit(2)
        return call

    def current():
        project = win.document.project
        data, = project.datasets
        require(api.inspect_sources(project).valid and data.dataset_id == "single-layer", "invalid source")
        return data.last_valid_result

    def finish(result):
        require(not win.fit_panel.is_running and not mp.active_children(), "worker still running")
        require(win.document.path == saved and signature(current()) == result, "reopen mismatch")
        require(win.grab().save(str(ROOT / (PHASE + ".png"))), "capture failed")
        obs.update(origin(), result=result, saved_sha256=sha(saved.read_bytes()))
        require(win.close() and not win.isVisible(), "window did not close")
        write(PHASE, dict(obs, closed=True))
        app.quit()

    @guarded
    def stopped():
        require(not errors and events[-2:] == ["fit_result", "stopped"] and events.count("progress") > 0,
                "operation failure")
        published, = results
        result = outcome_signature(published)
        require(signature(current()) == result, "publication mismatch")
        obs["progress"] = events.count("progress")
        require(not saved.exists(), "unexpected existing output")
        win.save_project(saved)
        finish(result)

    @guarded
    def start():
        nonlocal win
        win = next((w for w in app.topLevelWidgets() if w.isVisible() and type(w).__name__ == "MainWindow"), None)
        if win is None:
            QTimer.singleShot(50, start)
            return
        require(obs["qt"] == os.environ["QT_QPA_PLATFORM"] and not api.fit_history_configured(), "environment")
        require(Path(QSettings().fileName()).resolve().is_relative_to(ROOT), "settings not isolated")
        win.resize(1480, 1000)
        if obs["qt"] == "windows":
            require(QTest.qWaitForWindowExposed(win, 5000), "no native exposure")
        win.open_project(saved if PHASE == "restart" else ROOT / "bounded.xrrproj.json")
        app.processEvents()
        if PHASE == "restart":
            finish(signature(current()))
            return
        panel = win.fit_panel
        button = panel.start_button
        cfg = win.document.project.fit_config
        require(current() is None and cfg.local_workers == 4 and cfg.master_seed == 1201 and cfg.skip_profiles
                and button.isEnabled() and button.isVisible(), "invalid initial state")
        panel.controller.event_received.connect(lambda event: events.append(event.kind))
        panel.result_published.connect(results.append)
        panel.operation_failed.connect(lambda error: errors.append(error.exception_type))
        panel.controller.stopped.connect(lambda: QTimer.singleShot(100, stopped))
        QTest.mouseClick(button, Qt.MouseButton.LeftButton)
        require(panel.is_running, "fit did not start")
        obs.update(worker_pid=panel.controller._job.pid, workers=cfg.local_workers)

    @guarded
    def timeout():
        raise TimeoutError("GUI timeout")

    QTimer.singleShot(180000, timeout)
    QTimer.singleShot(0, start)


def arm(role):
    def profile(frame, event, value):
        if event != "call" and event != "return":
            return
        name = (frame.f_globals.get("__name__"), frame.f_code.co_name)
        if role == "worker":
            if event == "call" and name == ("xrr_fitter.services.workers", "_run_fit_worker"):
                sys.setprofile(None)
                observe_worker()
        elif name == ("xrr_fitter.gui.application", "create_application"):
            if event == "call":
                from PySide6.QtCore import QSettings
                fmt = QSettings.Format.IniFormat
                QSettings.setDefaultFormat(fmt)
                for scope in (QSettings.Scope.UserScope, QSettings.Scope.SystemScope):
                    QSettings.setPath(fmt, scope, str(ROOT / "settings"))
            elif value is not None:
                sys.setprofile(None)
                drive(value)
    sys.setprofile(profile)
