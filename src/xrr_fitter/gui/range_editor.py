"""Edit a measured angular interval with dual spinboxes and a continuous DualRangeSlider."""

from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import QDoubleSpinBox, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from xrr_fitter.gui.studio_sliders import DualRangeSlider


class _CleanAngleSpinBox(QDoubleSpinBox):
    """Keep 6-decimal numeric precision while displaying clean 2-decimal trailing zeros."""

    def textFromValue(self, value: float) -> str:  # noqa: N802 - Qt override
        if abs(value - round(value, 2)) < 1e-6:
            return f"{value:.2f}"
        trimmed = f"{value:.6f}".rstrip("0").rstrip(".")
        return trimmed or "0.00"


class RangeEditor(QWidget):
    """Edit the fit mask via the plot's existing commands. Values snap to measured points."""

    def __init__(self, window) -> None:
        super().__init__()
        self.owner = window
        self._dataset = None
        self.original: tuple[float, float] = (0.0, 0.0)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 12, 0, 4)
        root.setSpacing(10)

        caption = QLabel("拟合区间  2θ", self)
        caption.setObjectName("studioFieldLabel")
        self._caption = caption
        root.addWidget(caption)

        inputs = QHBoxLayout()
        inputs.setContentsMargins(0, 0, 0, 0)
        inputs.setSpacing(10)
        self._inputs_layout = inputs
        self.bounds: list[QDoubleSpinBox] = []
        self._bound_labels: list[QLabel] = []
        columns: list[QVBoxLayout] = []
        for column, (key, col_caption) in enumerate((("Low", "下限"), ("High", "上限"))):
            col_box = QVBoxLayout()
            col_box.setContentsMargins(0, 0, 0, 0)
            col_box.setSpacing(6)
            col_label = QLabel(col_caption, self)
            col_label.setObjectName("studioFieldLabel")
            col_label.hide()
            self._bound_labels.append(col_label)
            box = _CleanAngleSpinBox(self)
            box.setObjectName(f"studioRange{key}")
            box.setAccessibleName(("拟合起始角", "拟合终止角")[column])
            box.setRange(-360.0, 360.0)
            box.setDecimals(6)
            box.setSingleStep(0.01)
            box.setSuffix(" °")
            box.setFixedHeight(36)
            box.setKeyboardTracking(False)
            box.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
            box.editingFinished.connect(self._commit)
            self.bounds.append(box)
            col_box.addWidget(col_label)
            col_box.addWidget(box)
            columns.append(col_box)
        dash = QFrame(self)
        dash.setObjectName("studioRangeDash")
        dash.setFixedSize(13, 1)
        self._dash = dash
        inputs.addLayout(columns[0], 1)
        inputs.addWidget(dash, 0, Qt.AlignmentFlag.AlignVCenter)
        inputs.addLayout(columns[1], 1)
        root.addLayout(inputs)

        self.slider = DualRangeSlider(self)
        self.slider.setObjectName("studioRangeSlider")
        self.slider.range_changed.connect(self._preview_slider)
        self.slider.range_committed.connect(self._commit_slider)
        root.addWidget(self.slider)

        window.fit_panel.running_changed.connect(self.setDisabled)

    def set_compact(self, compact: bool) -> None:
        """Switch between full slider-backed interval and compact 2-column 下限/上限 boxes."""
        self._caption.setVisible(not compact)
        self._dash.setVisible(not compact)
        self.slider.setVisible(not compact)
        self._inputs_layout.setSpacing(16 if compact else 10)
        for label in self._bound_labels:
            label.setVisible(compact)

    def load_dataset(self, dataset) -> None:
        self._dataset = dataset
        limits = dataset.fit_range_two_theta_deg
        self.setVisible(limits is not None)
        if limits is not None:
            for widget, value in zip(self.bounds, limits, strict=True):
                with QSignalBlocker(widget):
                    widget.setValue(value)
            low_dom, high_dom = self._domain_bounds(limits)
            self.slider.set_domain(low_dom, high_dom)
            self.slider.set_range(limits[0], limits[1])
        self.original = self._values()

    def _domain_bounds(self, limits: tuple[float, float]) -> tuple[float, float]:
        prepared, _mask = self.owner.plot_panel.measurement_snapshot()
        if prepared is not None and len(prepared.two_theta_deg) >= 2:
            lo = float(prepared.two_theta_deg[0])
            hi = float(prepared.two_theta_deg[-1])
            if hi > lo:
                return min(lo, limits[0]), max(hi, limits[1])
        return limits[0], max(limits[1], limits[0] + 0.1)

    def _values(self) -> tuple[float, float]:
        return (self.bounds[0].value(), self.bounds[1].value())

    def _preview_slider(self, low: float, high: float) -> None:
        for widget, value in zip(self.bounds, (low, high), strict=True):
            with QSignalBlocker(widget):
                widget.setValue(value)

    def _commit_slider(self, low: float, high: float) -> None:
        self._preview_slider(low, high)
        self._commit()

    def _commit(self) -> None:
        values = self._values()
        ds = self._dataset
        if values == self.original or ds is None or self.owner.fit_panel.is_running:
            return
        if ds.dataset_id != self.owner.document.active_dataset_id:
            return
        try:
            self.owner.data_panel.set_fit_range(ds.dataset_id, *values)
        except (ValueError, OSError) as error:
            self.load_dataset(ds)
            self.owner.statusBar().showMessage(f"拟合区间未更改 · {error}", 6000)
