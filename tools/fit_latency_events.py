"""Evidence for a single independent local fit, using observer-side times.

The GUI can coalesce or drop the local frame. The CLI emits no candidate
arrays at all. Neither progress nor the presence of a terminal event is
itself proof that a curve was painted or a formal report was produced.
"""

from dataclasses import dataclass

import numpy as np


def completed(stage, completed, total, expected):
    return stage == expected and total > 0 and completed == total


def formal_report_seconds(finalizing_event_seconds, fitted):
    """Confirm the analysis marker against this run's frozen non-preview result."""
    if fitted is None or fitted.best_candidate is None or fitted.uncertainty is None:
        return None
    if fitted.execution is not None and fitted.execution.preview is False:
        return finalizing_event_seconds
    return None


def verify_saved_result(row, project, dataset_id):
    """The input is unfitted. Only the reloaded output can confirm persistence."""
    (dataset,) = project.datasets
    if dataset.dataset_id != dataset_id:
        raise ValueError("saved result belongs to a different dataset")
    fitted = dataset.last_valid_result
    row["saved_candidate"] = fitted is not None and fitted.best_candidate is not None
    row["formal_report_seconds"] = formal_report_seconds(row["finalizing_event_seconds"], fitted)


class RefinedCurve:
    """Tie a specific local completion to the exact frame forwarded to the log view."""

    def __init__(self, dataset_id, data):
        self.dataset_id = dataset_id
        self.data = data
        self.local_event_seconds = None
        self.paint_seconds = None
        self.samples = None
        self._event = None
        self._axes = None
        self._forwarded = (None, None)

    def observe(self, event, seconds):
        if self._event is not None or event.dataset_id != self.dataset_id:
            return
        if not completed(event.stage, event.completed, event.total, "local"):
            return
        if event.iteration is not None or event.preview_model_normalized is None:
            return
        from xrr_fitter.gui.plots.reflectivity import preview_display_values

        self._event = event
        self._axes = preview_display_values(self.data, event.preview_qz_a_inv, event.preview_model_normalized)
        self.local_event_seconds = seconds

    def forwarded(self, qz, model):
        # An immediate preview can precede our progress slot; throttled ones
        # arrive later. Retain identity in both orders, even for equal arrays.
        self._forwarded = qz, model

    def matches(self, item):
        if self.paint_seconds is not None or self._event is None or item is None or not item.isVisible():
            return False
        qz, model = self._forwarded
        if qz is not self._event.preview_qz_a_inv or model is not self._event.preview_model_normalized:
            return False
        x, y = self._axes
        return np.array_equal(item.xData, x) and np.array_equal(item.yData, y)

    def painted(self, seconds):
        if self.paint_seconds is None:
            self.paint_seconds = seconds
            self.samples = len(self._axes[0])


class GuiObservation:
    """The controller's raw events precede any throttling or terminal UI work."""

    def __init__(self, dataset_id, data):
        self.curve = RefinedCurve(dataset_id, data)
        self.times = {
            "preflight_seconds": None,
            "history_query_seconds": None,
            "finalizing_event_seconds": None,
            "formal_report_seconds": None,
            "terminal_seconds": None,
            "published_seconds": None,
            "project_write_seconds": None,
            "document_save_seconds": None,
        }
        self.status = None

    def observe(self, event, seconds):
        if event.kind in {"fit_result", "error", "cancelled"}:
            self.status = event.kind
            self.times["terminal_seconds"] = seconds
        elif event.kind == "progress" and event.progress.dataset_id == self.curve.dataset_id:
            frame = event.progress
            self.curve.observe(frame, seconds)
            if completed(frame.stage, frame.completed, frame.total, "finalizing"):
                self.times["finalizing_event_seconds"] = seconds

    def record(self):
        return {
            **self.times,
            "status": self.status,
            "local_event_seconds": self.curve.local_event_seconds,
            "first_paint_seconds": self.curve.paint_seconds,
            "paint_samples": self.curve.samples,
            "paint_source": "local_preview" if self.curve.paint_seconds is not None else None,
            "saved_candidate": None,
        }


@dataclass
class CliEvents:
    dataset_id: str
    first_progress_seconds: float | None = None
    finalizing_event_seconds: float | None = None
    first_result_event_seconds: float | None = None
    terminal_seconds: float | None = None
    status: str | None = None

    def observe(self, row, seconds):
        if self.terminal_seconds is not None:
            return
        if row.get("type") == "fit_job_summary":
            self._terminal(row, seconds)
        elif row.get("dataset_id") == self.dataset_id:
            if row.get("type") == "fit_summary":
                self._terminal(row, seconds)
            elif "stage" in row:
                self._progress(row, seconds)

    def _progress(self, row, seconds):
        if self.first_progress_seconds is None:
            self.first_progress_seconds = seconds
        if completed(row["stage"], row["completed"], row["total"], "finalizing"):
            self.finalizing_event_seconds = seconds

    def _terminal(self, row, seconds):
        self.terminal_seconds = seconds
        self.status = row["status"]
        # Both supported fixtures have thickness parameters. A review or a
        # preview can carry a candidate even when the CLI exits with code 1.
        if row["type"] == "fit_summary" and self.status in {"manual", "review", "preview"} and row.get("thickness_a"):
            self.first_result_event_seconds = seconds
