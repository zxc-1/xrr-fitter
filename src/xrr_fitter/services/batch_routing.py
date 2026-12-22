"""Deterministic routing identity for automatic dataset fitting.

Automatic transaction orchestration consumes these values to decide which
datasets can share a fit.  The routing identity intentionally records only
topology and acquisition settings that change the physical fitting problem;
fitted parameter values remain outside the grouping contract.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace

from xrr_fitter.model.automation import AutomaticRole, MeasurementPreset
from xrr_fitter.model.data import BeamSpec
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.project import DatasetProject, XrrProject
from xrr_fitter.model.structure import GradientLayerSpec, LayerSpec, MaterialSpec, PeriodicBlock, StructureComponent
from xrr_fitter.services.batch_publication import _replace_dataset
from xrr_fitter.services.fitting_phases.sharing import automatic_split_reason


def _has_cross_dataset_sharing(project: XrrProject) -> bool:
    return any(len({member.dataset_id for member in rule.members}) > 1 for rule in project.sharing_rules)


def _execution_mode(project, choice, automatic):
    if choice is None:
        return project.batch_mode, automatic
    if choice == "custom-joint":
        if automatic:
            raise ValueError("--auto cannot be used with custom-joint; use auto-joint or independent")
        if len(project.datasets) < 2 or not _has_cross_dataset_sharing(project):
            raise ValueError("custom-joint requires at least two datasets and explicit cross-dataset sharing rules")
        return "joint", False
    if choice not in {"independent", "auto-joint"}:
        raise ValueError(f"unsupported batch_fit_mode: {choice}")
    from xrr_fitter.services.fitting_phases.base import _has_cross_dataset_constraints

    if _has_cross_dataset_constraints(project):
        raise ValueError("cross-dataset constraints require custom-joint")
    return "independent", automatic or choice == "auto-joint"


def resolve_fit(
    project: XrrProject, *, automatic: bool = False, batch_fit_mode: str | None = None, strategy: str | None = None
) -> tuple[XrrProject, bool]:
    """Resolve the entry point before applying its own saved search choice."""
    config = project.fit_config
    choice = config.batch_fit_mode if batch_fit_mode is None else batch_fit_mode
    mode, automatic = _execution_mode(project, choice, automatic)
    updates = {"batch_fit_mode": choice}
    if strategy is not None:
        updates["automatic_strategy" if automatic else "manual_strategy"] = strategy
    config = replace(config, **updates)
    if config == project.fit_config and mode == project.batch_mode:
        return project, automatic
    if any(d.checkpoint is not None for d in project.datasets):
        raise ValueError("checkpoint settings differ; resume the original fit or clear results before rerunning")
    return replace(project, batch_mode=mode, fit_config=config), automatic


def split_automatic_routes(working, rows):
    if working.fit_config.batch_fit_mode != "auto-joint":
        return working, rows, ()
    grouped = {}
    for row in rows:
        if row.prepared is not None:
            grouped.setdefault(row.fit_group_id, []).append(row)
    replacements = {}
    warnings = []
    for group_id, members in grouped.items():
        reason = automatic_split_reason(tuple(row.prepared for row in members), group_id)
        if not reason:
            continue
        warnings.append(f"{group_id}: {reason}")
        for row in members:
            key = automatic_group_id(group_id, row.original.dataset_id)
            dataset = row.prepared.updated_dataset
            state = replace(dataset.automation, fit_group_id=key, role=AutomaticRole.SINGLE)
            prepared = replace(row.prepared, updated_dataset=replace(dataset, automation=state))
            original = replace(row.original, automation=state)
            working = _replace_dataset(working, row.index, original)
            replacements[row.index] = replace(row, original=original, fit_group_id=key, group_size=1, prepared=prepared)
    return working, tuple(replacements.get(row.index, row) for row in rows), tuple(warnings)


def _material_signature(material: MaterialSpec) -> tuple[str, str | None, bool]:
    """Return the material identity relevant to automatic sharing."""

    return (
        material.name,
        material.formula,
        material.sld_override_a2 is not None,
    )


def _component_signature(component: StructureComponent) -> tuple[object, ...]:
    """Describe one structure component for physical-route hashing."""

    if isinstance(component, LayerSpec):
        return (component.name, *_material_signature(component.material))
    if isinstance(component, PeriodicBlock):
        return (
            component.name,
            tuple((layer.name, *_material_signature(layer.material)) for layer in component.layers),
            component.repeats,
            component.top_roughness_a is not None,
        )
    if isinstance(component, GradientLayerSpec):
        return (
            component.name,
            (component.upper_sld_a2.real, component.upper_sld_a2.imag),
            (component.lower_sld_a2.real, component.lower_sld_a2.imag),
            component.microslab_max_a,
        )
    raise TypeError(f"unsupported automatic structure component: {type(component).__name__}")


def _dataclass_values(value: BeamSpec | InstrumentSpec) -> tuple[object, ...]:
    """Read declared dataclass fields in stable definition order."""

    return tuple(getattr(value, field) for field in value.__dataclass_fields__)


def _canonical_json(value: object) -> str:
    """Serialize a signature payload with deterministic key ordering."""

    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)


def automatic_physical_signature(dataset: DatasetProject, preset: MeasurementPreset) -> str:
    """Hash the behavior-changing automatic grouping contract."""

    if dataset.structure is None:
        raise ValueError(f"dataset {dataset.dataset_id} has no structure")
    if not isinstance(preset, MeasurementPreset):
        raise TypeError("preset must be MeasurementPreset")
    structure = dataset.structure
    payload = {
        "layers": tuple(_component_signature(component) for component in structure.components),
        "backing": _material_signature(structure.backing),
        "beam": _dataclass_values(dataset.beam),
        "import_angle_offset_deg": dataset.import_angle_offset_deg,
        "instrument": _dataclass_values(dataset.instrument),
        "preset": (
            _dataclass_values(preset.beam),
            _dataclass_values(preset.instrument),
            preset.import_angle_offset_deg,
        ),
        "structure_modes": tuple(type(component).__name__ for component in structure.components),
    }
    return hashlib.sha256(_canonical_json(payload).encode("ascii")).hexdigest()


def automatic_group_id(import_batch_id: str, signature: str) -> str:
    """Derive a stable group identifier from batch and physical identity."""

    payload = {"import_batch_id": import_batch_id, "physical_signature": signature}
    digest = hashlib.sha256(_canonical_json(payload).encode("ascii")).hexdigest()
    return f"automatic-{digest[:24]}"
