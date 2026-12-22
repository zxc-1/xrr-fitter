"""Drive the wheel's registered GUI entry with real Qt controls and a real spawned worker."""

from collections import Counter
import importlib.metadata as metadata
import json
import multiprocessing
import os
from pathlib import Path
import sys
from time import monotonic
import traceback


def main(
    folder,
    matrix,
    origins,
    result,
    validate_watch,
    digest,
    write,
    verify_child,
    check_trace,
    restart,
):
    from PySide6.QtCore import QSettings, QTimer
    from PySide6.QtWidgets import QApplication

    assert matrix.parent == folder.parent and QApplication.instance() is None
    reference = json.loads((matrix / "full-4.json").read_text(encoding="utf-8"))[
        "signature"
    ]
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    for scope in (QSettings.Scope.UserScope, QSettings.Scope.SystemScope):
        QSettings.setPath(QSettings.Format.IniFormat, scope, str(folder / "settings"))
    (entry,) = [
        e
        for e in metadata.distribution("xrr-fitter").entry_points
        if e.group == "gui_scripts" and e.name == "xrr-fitter"
    ]
    assert entry.value == "xrr_fitter.__main__:main"
    obs = dict(entry=entry.value, main_pid=os.getpid(), errors=[], events=[])
    win = None
    published = []
    progress = []
    checkpoints = []
    started = monotonic()

    def elapsed():
        return monotonic() - started

    def record_error():
        trace = traceback.format_exc()
        obs["errors"].append(trace)
        print(trace, flush=True)
        if win and win.fit_panel.is_running:
            win.fit_panel.controller.force_stop()
        QApplication.instance().exit(2)

    def guarded(fn):
        def call(*args):
            try:
                fn(*args)
            except BaseException:
                record_error()

        return call

    @guarded
    def timeout():
        raise TimeoutError("no completed GUI job within 120 s")

    @guarded
    def received(event):
        obs["events"].append(event.kind)
        obs.setdefault(event.kind + "_s", elapsed())
        if event.kind == "progress":
            progress.append(event.progress)
        if event.kind == "checkpoint":
            checkpoints.append(event.checkpoint.datasets[0].checkpoint.stage)

    @guarded
    def published_result(value):
        published.append(value)
        obs["published_s"] = elapsed()

    @guarded
    def finished():
        assert not win.fit_panel.is_running
        obs["status"] = win.fit_panel.status_text()
        obs["counts"] = dict(Counter(obs["events"]))
        obs["checkpoints"] = checkpoints
        obs["received_progress_sha"] = digest(progress)
        print(obs["status"], obs["counts"], obs["errors"], flush=True)
        assert obs["events"][-2:] == ["fit_result", "stopped"] and not obs["errors"]
        (outcome,) = published
        assert not outcome.cancelled and outcome.mode == "independent"
        stats = result(outcome.datasets[0].fit_result)
        obs["result"] = stats
        assert result(win.document.project.datasets[0].last_valid_result) == stats
        assert win.grab().save(str(folder / "result.png"))
        saved = folder / "saved.xrrproj.json"
        win.document.save(saved)
        win.document.open(saved)
        obs["reopened_s"] = elapsed()
        obs["reopened"] = result(win.document.project.datasets[0].last_valid_result)
        assert obs["reopened"] == stats
        obs["origins"] = origins()
        child = folder.parent / f"child-{obs['worker_pid']}.json"
        obs["worker_file"] = str(child)
        worker = json.loads(child.read_text(encoding="utf-8"))
        verify_child(obs["origins"], worker["origins"], obs["worker_pid"])
        check_trace(
            "full", checkpoints, len(progress), sum(d["nfev"] for d in worker["de"])
        )
        validate_watch(worker, 4)
        obs["worker_threads"] = worker["threads"]
        obs["worker_de_calls"] = worker["de_calls"]
        obs["worker_de_peak"] = worker["de_peak"]
        obs["worker_de_sha"] = digest(worker["de"])
        obs["same_de"] = obs["worker_de_sha"] == reference["de_sha"]
        obs["same_result"] = stats == reference["result"]
        obs["same_progress"] = obs["received_progress_sha"] == reference["progress_sha"]
        obs["active_children"] = [p.pid for p in multiprocessing.active_children()]
        print(
            "worker",
            obs["worker_pid"],
            obs["worker_de_calls"],
            obs["worker_de_peak"],
            flush=True,
        )
        print(
            "same DE, result, received progress",
            obs["same_de"],
            obs["same_result"],
            obs["same_progress"],
            flush=True,
        )
        assert (
            obs["same_result"]
            and obs["same_de"]
            and obs["same_progress"]
            and not obs["active_children"]
        )
        assert win.close()
        QApplication.instance().quit()

    @guarded
    def click():
        from xrr_fitter import api

        assert not api.fit_history_configured()
        assert Path(QSettings().fileName()).resolve().is_relative_to(folder)
        win.resize(1480, 1000)
        if restart:
            saved = folder.parent / "gui" / "saved.xrrproj.json"
            win.document.open(saved)
            QApplication.instance().processEvents()
            project = win.document.project
            assert api.inspect_sources(project).valid and not win.fit_panel.is_running
            obs["reopened"] = result(project.datasets[0].last_valid_result)
            obs["reopened_s"] = elapsed()
            obs["origins"] = origins()
            obs["same_result"] = obs["reopened"] == reference["result"]
            assert obs["same_result"] and not multiprocessing.active_children()
            assert win.close()
            QApplication.instance().quit()
            return
        win.document.open(matrix / "bounded.xrrproj.json")
        QApplication.instance().processEvents()
        panel = win.fit_panel
        cfg = win.document.project.fit_config
        assert (
            cfg.manual_strategy == "global"
            and cfg.skip_profiles
            and cfg.local_workers == 4
        )
        controls = panel.intent_controls
        obs["history"] = [
            (c.isEnabled(), c.isChecked())
            for c in (controls.history_read, controls.history_write)
        ]
        assert not any(a or b for a, b in obs["history"])
        button = panel.start_button
        obs.update(
            button=button.text(),
            visible=button.isVisible(),
            enabled=button.isEnabled(),
            settings=QSettings().fileName(),
            platform=QApplication.platformName(),
            workers=cfg.local_workers,
        )
        print("main window", obs, flush=True)
        assert button.isVisible() and button.isEnabled() and win.isVisible()
        assert win.grab().save(str(folder / "ready.png"))
        panel.controller.event_received.connect(received)
        panel.result_published.connect(published_result)
        panel.operation_failed.connect(lambda error: obs["errors"].append(str(error)))
        panel.controller.stopped.connect(lambda: QTimer.singleShot(120, finished))
        obs["click_s"] = elapsed()
        button.click()
        assert panel.is_running, panel.status_text()
        obs["worker_pid"] = panel.controller._job.pid
        obs["worker_started_s"] = elapsed()

    @guarded
    def wait_window():
        nonlocal win
        for widget in QApplication.topLevelWidgets():
            if type(widget).__name__ == "MainWindow" and widget.isVisible():
                win = widget
                obs["window_s"] = elapsed()
                obs["window_title"] = win.windowTitle()
                QTimer.singleShot(100, click)
                return
        QTimer.singleShot(20, wait_window)

    def arm(frame, event, value):
        if (
            event == "return"
            and frame.f_code.co_name == "create_application"
            and frame.f_globals.get("__name__") == "xrr_fitter.gui.application"
        ):
            sys.setprofile(None)
            assert isinstance(value, QApplication)
            obs["application_s"] = elapsed()
            QTimer.singleShot(120000, timeout)
            QTimer.singleShot(0, wait_window)

    main_fn = entry.load()
    sys.setprofile(arm)
    try:
        obs["exit"] = main_fn([])
    finally:
        sys.setprofile(None)
        obs["total_s"] = elapsed()
        write(folder / "gui.json", obs)
    assert (
        obs["exit"] == 0
        and not obs["errors"]
        and obs["same_result"]
        and (restart or obs["same_de"])
    )
    print("GUI OK", {k: v for k, v in obs.items() if k.endswith("_s")}, flush=True)
