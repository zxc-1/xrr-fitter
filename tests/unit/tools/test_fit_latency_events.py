"""Separate live event receipt from a matching paint, publication and persistence."""

from time import monotonic
from types import SimpleNamespace

import numpy as np
import pytest

import xrr_fitter.api as api


def _progress(stage="local", done=1, total=1, owner="D1", **kwargs):
    return api.FitProgress(owner, stage, done, total, 0.5, "event", [0.1, 0.2], [1.0, 0.001], **kwargs)


def _plot():
    data = SimpleNamespace(qz_a_inv=[0.1, 0.2], two_theta_deg=[1.0, 2.0], r_floor=0.01)
    item = SimpleNamespace(xData=np.array([1.0, 2.0]), yData=np.array([1.0, 0.01]), isVisible=lambda: True)
    return data, item


@pytest.mark.parametrize(
    "event",
    [
        _progress("initial"),
        _progress(done=0, total=0),
        _progress(done=1, total=2),
        _progress(iteration=1),
        _progress(owner="D2"),
        api.FitProgress("D1", "local", 1, 1, 1.0, "no curve"),
    ],
)
def test_unrelated_progress_cannot_arm_a_paint(load_tool_module, event):
    tool = load_tool_module("fit_latency_events")
    data, item = _plot()
    curve = tool.RefinedCurve("D1", data)
    curve.observe(event, 0.2)
    curve.forwarded(event.preview_qz_a_inv, event.preview_model_normalized)
    assert not curve.matches(item)
    assert curve.local_event_seconds is None


def test_exact_visible_forwarded_pair_is_required_even_when_the_values_coincide(load_tool_module):
    tool = load_tool_module("fit_latency_events")
    data, item = _plot()
    curve = tool.RefinedCurve("D1", data)
    old = _progress("initial")
    curve.forwarded(old.preview_qz_a_inv, old.preview_model_normalized)
    completed = _progress()
    curve.observe(completed, 0.25)
    assert not curve.matches(item)
    curve.forwarded(completed.preview_qz_a_inv, completed.preview_model_normalized)
    assert curve.matches(item)
    assert curve.paint_seconds is None
    item.xData[0] = 0.9
    assert not curve.matches(item)
    item.xData[0] = 1.0
    item.yData[1] = 0.001
    assert not curve.matches(item)
    item.yData[1] = 0.01
    item.isVisible = lambda: False
    assert not curve.matches(item)


def test_preview_forwarded_before_progress_can_match_only_once(load_tool_module):
    tool = load_tool_module("fit_latency_events")
    data, item = _plot()
    curve = tool.RefinedCurve("D1", data)
    completed = _progress()
    curve.forwarded(completed.preview_qz_a_inv, completed.preview_model_normalized)
    curve.observe(completed, 0.25)
    assert not curve.matches(None)
    assert curve.matches(item)
    curve.painted(0.3)
    curve.painted(0.4)
    assert (curve.local_event_seconds, curve.paint_seconds) == (0.25, 0.3)
    assert not curve.matches(item)


@pytest.mark.parametrize(
    ("preview", "report", "expected"),
    [(True, True, None), (None, True, None), (False, False, None), (False, True, 0.5)],
)
def test_formal_marker_requires_a_confirmed_nonpreview_report(load_tool_module, preview, report, expected):
    tool = load_tool_module("fit_latency_events")
    fitted = SimpleNamespace(
        execution=SimpleNamespace(preview=preview), uncertainty=object() if report else None, best_candidate=object()
    )
    assert tool.formal_report_seconds(None, fitted) is None
    assert tool.formal_report_seconds(0.5, None) is None
    assert tool.formal_report_seconds(0.5, fitted) == expected


def _summary(**changes):
    return {
        "type": "fit_summary",
        "dataset_id": "D1",
        "status": "review",
        "thickness_a": {"component.0.thickness_a": 73.5},
        **changes,
    }


def test_cli_result_requires_a_published_candidate_not_a_progress_line(load_tool_module):
    tool = load_tool_module("fit_latency_events")
    events = tool.CliEvents("D1")
    events.observe(dict(dataset_id="D1", stage="local", completed=1, total=1, best_objective=0.2), 0.2)
    events.observe(dict(dataset_id="D1", stage="finalizing", completed=0, total=1), 0.4)
    events.observe(_summary(dataset_id="D2"), 0.45)
    assert events.first_progress_seconds == 0.2
    assert events.finalizing_event_seconds is None
    assert events.first_result_event_seconds is events.terminal_seconds is None
    events.observe(dict(dataset_id="D1", stage="finalizing", completed=1, total=1), 0.5)
    events.observe(_summary(), 0.6)
    events.observe(_summary(), 0.7)
    assert events.finalizing_event_seconds == 0.5
    assert events.first_result_event_seconds == events.terminal_seconds == 0.6


@pytest.mark.parametrize(
    "row",
    [
        {"type": "fit_job_summary", "status": "failed"},
        _summary(status="cancelled"),
        _summary(status="failed"),
        _summary(thickness_a={}),
    ],
)
def test_terminal_without_a_result_does_not_create_a_result_time(load_tool_module, row):
    tool = load_tool_module("fit_latency_events")
    events = tool.CliEvents("D1")
    events.observe(row, 1.0)
    assert events.terminal_seconds == 1.0
    assert events.first_result_event_seconds is None
    assert events.finalizing_event_seconds is None


def test_real_log_viewport_paint_is_distinct_from_progress(load_tool_module, tmp_path, monkeypatch, request):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.delenv("XRR_HISTORY_DIR", raising=False)
    qtbot = request.getfixturevalue("qtbot")
    tool = load_tool_module("benchmark_fit_latency")
    gui = load_tool_module("fit_latency_gui")
    project = tool.build_project(tool.parse_args([]), tmp_path)
    window = gui.MainWindow(gui.ProjectDocument(project))
    qtbot.addWidget(window)
    gui._show_window(gui.QApplication.instance(), window)
    observation = gui.GuiObservation(window.document.active_dataset_id, window.plot_panel._active_data())
    tap = gui.PaintObserver(window, observation.curve)
    tap.started = monotonic()
    tap.canvas.viewport().installEventFilter(tap)
    window.fit_panel.preview_available.connect(observation.curve.forwarded)
    _send_local_event(window, tap, observation)
    assert observation.record()["first_paint_seconds"] is None
    qtbot.waitUntil(lambda: observation.record()["first_paint_seconds"] is not None)
    row = observation.record()
    assert row["first_paint_seconds"] >= row["local_event_seconds"]
    assert row["paint_samples"] == 160
    assert row["paint_source"] == "local_preview"


def _send_local_event(window, tap, observation):
    data = observation.curve.data
    event = api.FitProgress(
        observation.curve.dataset_id, "local", 1, 1, 0.1, "complete", data.qz_a_inv, data.intensity_normalized * 0.9
    )
    observation.observe(SimpleNamespace(kind="progress", progress=event), tap.elapsed())
    window.fit_panel.controller.progress_changed.emit(event)
