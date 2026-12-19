"""Compile independent resolution calibration into the shared search domain."""

from __future__ import annotations

from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterDefinition


def relative_resolution_definition(instrument: InstrumentSpec) -> ParameterDefinition:
    value, bounds = instrument.relative_sigma, instrument.relative_sigma_bounds
    initial = 0.0 if value is None else value
    if bounds is None:
        bounds = (0.0, 0.1) if value is None else (value, value)
    elif value is None:
        initial = bounds[0] + (bounds[1] - bounds[0]) / 2.0
    lower, upper = bounds
    return ParameterDefinition(
        name="instrument.relative_sigma",
        display_name="相对分辨率 σq/q",
        unit="",
        category="instrument",
        initial=initial,
        lower=lower,
        upper=upper,
        transform="linear",
        locked=instrument.resolution_domain != "q" or lower == upper,
    )


def validate_resolution_calibration(definitions: dict[str, ParameterDefinition], instrument: InstrumentSpec) -> None:
    if instrument.relative_sigma is None and instrument.relative_sigma_bounds is None:
        return
    calibrated = relative_resolution_definition(instrument)
    current = definitions[calibrated.name]
    if not calibrated.lower <= current.lower <= current.upper <= calibrated.upper:
        raise ValueError("parameter settings cannot expand calibrated relative_sigma bounds")
