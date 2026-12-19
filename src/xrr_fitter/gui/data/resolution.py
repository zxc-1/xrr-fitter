"""Measurement resolution calibration controls shared by import presets."""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui.sizing import CompactDoubleSpinBox


def _value_editor(name: str, initial: float) -> CompactDoubleSpinBox:
    editor = CompactDoubleSpinBox()
    editor.setObjectName(name)
    editor.setDecimals(8)
    editor.setRange(0.0, 1_000_000.0)
    editor.setValue(initial)
    return editor


class ResolutionCalibrationEditor(QWidget):
    """Unknown calibration leaves the existing fitting defaults intact."""

    def __init__(self) -> None:
        super().__init__()
        self.mode = QComboBox()
        self.mode.setObjectName("relativeResolutionModeEditor")
        for label, value in (("未标定", "none"), ("固定标定值", "fixed"), ("标定范围内拟合", "bounded")):
            self.mode.addItem(label, value)
        self.mode.setToolTip("使用仪器独立标定的 σq/q；未标定时保留原拟合设置。")
        self.value = _value_editor("relativeResolutionValueEditor", 0.0)
        self.lower = _value_editor("relativeResolutionLowerEditor", 0.0)
        self.upper = _value_editor("relativeResolutionUpperEditor", 0.1)
        self.details = QWidget()
        fields = QHBoxLayout(self.details)
        fields.setContentsMargins(0, 0, 0, 0)
        for text, editor in (("σq/q", self.value), ("下界", self.lower), ("上界", self.upper)):
            label = QLabel(text)
            label.setBuddy(editor)
            fields.addWidget(label)
            fields.addWidget(editor)
        caption = QLabel("相对 σ 标定")
        caption.setBuddy(self.mode)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(caption)
        layout.addWidget(self.mode)
        layout.addWidget(self.details)
        layout.addStretch()
        self.mode.currentIndexChanged.connect(self._refresh)
        self._refresh()

    def _refresh(self, _index: int = -1) -> None:
        mode = self.mode.currentData()
        self.details.setVisible(mode != "none")
        self.value.setEnabled(mode != "none")
        self.lower.setEnabled(mode == "bounded")
        self.upper.setEnabled(mode == "bounded")

    def set_domain(self, domain: str) -> None:
        if domain != "q":
            self.mode.setCurrentIndex(0)
        self.setEnabled(domain == "q")

    def load_instrument(self, instrument: api.InstrumentSpec) -> None:
        value, bounds = instrument.relative_sigma, instrument.relative_sigma_bounds
        mode = "none" if value is None else "fixed"
        if bounds is not None:
            mode = "bounded"
            self.lower.setValue(bounds[0])
            self.upper.setValue(bounds[1])
            value = bounds[0] + (bounds[1] - bounds[0]) / 2.0 if value is None else value
        if value is not None:
            self.value.setValue(value)
        self.mode.setCurrentIndex(self.mode.findData(mode))

    def declaration(self) -> dict:
        mode = self.mode.currentData()
        if mode == "none":
            return {}
        values = {"relative_sigma": self.value.value()}
        if mode == "bounded":
            values["relative_sigma_bounds"] = (self.lower.value(), self.upper.value())
        return values
