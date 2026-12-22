"""Stable physical signatures shared by recipe history matching."""

from __future__ import annotations

from dataclasses import asdict, replace
from typing import Any

from xrr_fitter.model.provenance import _identity_sha256
from xrr_fitter.model.structure import GradientLayerSpec, PeriodicBlock
from xrr_fitter.services.fitting_phases.common import PreparedDatasetFit


def _material_signature(material: Any) -> dict[str, Any]:
    override = material.sld_override_a2
    return {
        "formula": material.formula,
        "density": material.bulk_density_g_cm3,
        "sld": None if override is None else [float(override.real), float(override.imag)],
    }


def _structure_signature(structure: Any) -> dict[str, Any]:
    components = []
    for component in structure.components:
        if isinstance(component, PeriodicBlock):
            components.append(
                {
                    "kind": type(component).__name__,
                    "top_roughness": component.top_roughness_a is not None,
                    "repeats": component.repeats,
                    "drift": _identity_sha256(component.drift),
                    "layers": [_layer_signature(layer) for layer in component.layers],
                }
            )
        else:
            components.append(_layer_signature(component))
    return {
        "fronting": _material_signature(structure.fronting),
        "components": components,
        "backing": _material_signature(structure.backing),
    }


def _layer_signature(layer: Any) -> dict[str, Any]:
    if isinstance(layer, GradientLayerSpec):
        profile = (layer.upper_sld_a2, layer.lower_sld_a2, layer.microslab_max_a)
        return {"kind": type(layer).__name__, "profile": _identity_sha256(profile)}
    return {
        "kind": type(layer).__name__,
        "material": _material_signature(layer.material),
        "transition": _identity_sha256(layer.transition),
    }


def _signature_payload(prepared: PreparedDatasetFit) -> dict[str, Any]:
    problem = prepared.problem
    settings = prepared.updated_dataset.parameter_settings
    free = {variable.name for variable in problem.variables}
    fixed = sorted(setting.name for setting in settings if setting.locked)
    parameters = {
        definition.name: float(definition.initial)
        for definition in problem.parameter_definitions
        if definition.name not in free and not definition.name.startswith("instrument.")
    }
    definitions = tuple(
        (item.name, item.unit, item.lower, item.upper, item.transform)
        for item in problem.parameter_definitions
        if not item.name.startswith("instrument.")
    )
    return {
        "version": 1,
        "structure": _structure_signature(problem.structure),
        "beam": asdict(prepared.updated_dataset.beam),
        "angle_offset": prepared.updated_dataset.import_angle_offset_deg,
        "angle_convention": problem.data.angle_convention,
        "resolution_column": problem.data.sigma_q_a_inv is not None,
        "instrument": asdict(replace(problem.instrument, instrument_id=None)),
        "noise_model": problem.config.noise_model,
        "definitions": definitions,
        "fixed": fixed,
        "parameters": parameters,
        "free_parameters": sorted(free),
        "constraints": _identity_sha256(problem.constraint_rules),
    }
