"""Automatic material and roughness sharing rules."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace

from xrr_fitter.model.parameters import ParameterReference, SharingRule
from xrr_fitter.model.structure import LayerSpec, MaterialSpec, PeriodicBlock, StructureComponent

from .common import PreparedDatasetFit

type MaterialOwner = str | tuple[str, MaterialSpec]
type MaterialKey = tuple[MaterialOwner, str]


def _has_periodic_block(prepared: PreparedDatasetFit) -> bool:
    return any(isinstance(component, PeriodicBlock) for component in prepared.problem.structure.components)


def _component_identity(component: StructureComponent) -> tuple[object, ...]:
    if isinstance(component, LayerSpec):
        return component.name, component.material, component.transition
    if not isinstance(component, PeriodicBlock):
        raise ValueError(f"unsupported automatic sharing component: {type(component).__name__}")
    # Only drift amplitude varies per point. The drift law defines the repeated cell.
    drift = None if component.drift is None else replace(component.drift, amount=0.0)
    return (
        component.name,
        tuple(_component_identity(layer) for layer in component.layers),
        component.repeats,
        component.top_roughness_a is not None,
        drift,
    )


def _periodic_identity(prepared: PreparedDatasetFit) -> tuple[object, ...]:
    problem = prepared.problem
    stack = problem.structure
    return (
        stack.fronting,
        tuple(_component_identity(component) for component in stack.components),
        stack.backing,
        problem.instrument,
        problem.data.beam,
        problem.data.import_angle_offset_deg,
    )


def _validate_periodic_group(prepared: tuple[PreparedDatasetFit, ...]) -> None:
    if not any(_has_periodic_block(item) for item in prepared):
        return
    reference = prepared[0]
    identity = _periodic_identity(reference)
    for item in prepared[1:]:
        if _periodic_identity(item) != identity:
            raise ValueError(f"incompatible automatic periodic members: {reference.dataset_id}, {item.dataset_id}")


def _automatic_material_occurrences(prepared: PreparedDatasetFit) -> Iterator[tuple[str, MaterialSpec]]:
    for index, component in enumerate(prepared.problem.structure.components):
        if isinstance(component, LayerSpec):
            yield f"component.{index}", component.material
        elif isinstance(component, PeriodicBlock):
            for subindex, layer in enumerate(component.layers):
                yield f"component.{index}.layer.{subindex}", layer.material
        else:
            raise ValueError(f"unsupported automatic sharing component: {type(component).__name__}")
    yield "backing", prepared.problem.structure.backing


def _material_keys(prepared: PreparedDatasetFit) -> dict[str, MaterialKey]:
    # Flat automatic imports historically tie all occurrences of a material by name.
    periodic = _has_periodic_block(prepared)
    keys = {}
    for path, material in _automatic_material_occurrences(prepared):
        owner = (path, material) if periodic else material.name
        families = ("density_scale",) if material.sld_override_a2 is None else ("sld_real_a2", "sld_imag_a2")
        for family in families:
            keys[f"{path}.{family}"] = (owner, family)
    return keys


def _sharing_rule(
    fit_group_id: str,
    family: str,
    owner: MaterialOwner,
    members: list[ParameterReference],
) -> SharingRule | None:
    if len(members) < 2:
        return None
    label = owner if isinstance(owner, str) else f"{owner[0]}:{owner[1].name}"
    return SharingRule(
        f"automatic:{fit_group_id}:{family}:{label}",
        tuple(members),
    )


def _collect_material_sharing(
    prepared: PreparedDatasetFit,
    density: dict[MaterialOwner, list[ParameterReference]],
    real_sld: dict[MaterialOwner, list[ParameterReference]],
    imag_sld: dict[MaterialOwner, list[ParameterReference | None]],
) -> None:
    free_names = {coordinate.name for coordinate in prepared.problem.variables}
    groups = {"density_scale": density, "sld_real_a2": real_sld}
    for name, (owner, family) in _material_keys(prepared).items():
        member = ParameterReference(prepared.dataset_id, name) if name in free_names else None
        if family == "sld_imag_a2":
            imag_sld.setdefault(owner, []).append(member)
        elif member is not None:
            groups[family].setdefault(owner, []).append(member)


def _collect_roughness_sharing(
    prepared: PreparedDatasetFit,
    roughness: dict[str, list[ParameterReference]],
) -> None:
    for coordinate in prepared.problem.variables:
        name = coordinate.name
        if name.endswith("roughness_a"):
            path = name.rsplit(".", 1)[0]
            roughness.setdefault(path, []).append(ParameterReference(prepared.dataset_id, name))


def _group_sharing_rules[Owner: MaterialOwner](
    fit_group_id: str,
    family: str,
    grouped: dict[Owner, list[ParameterReference]],
) -> tuple[SharingRule, ...]:
    return tuple(
        rule
        for owner, members in grouped.items()
        if (rule := _sharing_rule(fit_group_id, family, owner, members)) is not None
    )


def _absorption_sharing_rules(
    fit_group_id: str,
    grouped: dict[MaterialOwner, list[ParameterReference | None]],
) -> tuple[SharingRule, ...]:
    rules = []
    for owner, evidence in grouped.items():
        if None in evidence:
            continue
        rule = _sharing_rule(
            fit_group_id,
            "sld_imag_a2",
            owner,
            [member for member in evidence if member is not None],
        )
        if rule is not None:
            rules.append(rule)
    return tuple(rules)


def _compatible_automatic_rules(
    prepared: tuple[PreparedDatasetFit, ...], rules: tuple[SharingRule, ...]
) -> tuple[SharingRule, ...]:
    bounds = {
        ParameterReference(item.dataset_id, definition.name): (definition.lower, definition.upper)
        for item in prepared
        for definition in item.problem.parameter_definitions
    }
    # Keep independent coordinates when the automatic tie would alter either hard interval.
    return tuple(rule for rule in rules if len({bounds[member] for member in rule.members}) == 1)


def automatic_split_reason(prepared, group_id):
    if len(prepared) == 1:
        return "同批相容测点只有一个，独立拟合"
    rules = automatic_sharing_rules(prepared, group_id, share_roughness=True)
    rules = tuple(rule for rule in rules if len({m.dataset_id for m in rule.members}) > 1)
    if not rules:
        return "无可共享的相容自由参数，独立拟合"
    return _explicit_conflict(prepared, rules)


def _explicit_conflict(prepared, rules):
    explicit = {
        ParameterReference(item.dataset_id, setting.name): setting.initial
        for item in prepared
        for setting in item.updated_dataset.parameter_settings
        if setting.initial_source == "user"
    }
    for rule in rules:
        members = [m for m in rule.members if m in explicit]
        if len({explicit[m] for m in members}) > 1:
            details = ", ".join(f"{m.dataset_id}/{m.parameter_name}={explicit[m]:g}" for m in members)
            return f"共享量手填值冲突，保留独立拟合：{details}"
    return None


def automatic_sharing_rules(
    prepared: tuple[PreparedDatasetFit, ...],
    fit_group_id: str,
    *,
    share_roughness: bool,
) -> tuple[SharingRule, ...]:
    """Declare automatic material sharing and optional path-local roughness."""
    values = tuple(prepared)
    if not fit_group_id.strip():
        raise ValueError("fit_group_id must not be empty")
    if not isinstance(share_roughness, bool):
        raise TypeError("share_roughness must be bool")

    _validate_periodic_group(values)
    density: dict[MaterialOwner, list[ParameterReference]] = {}
    real_sld: dict[MaterialOwner, list[ParameterReference]] = {}
    imag_sld: dict[MaterialOwner, list[ParameterReference | None]] = {}
    roughness: dict[str, list[ParameterReference]] = {}
    for item in values:
        _collect_material_sharing(item, density, real_sld, imag_sld)
        if share_roughness:
            _collect_roughness_sharing(item, roughness)

    rules = (
        *_group_sharing_rules(fit_group_id, "density_scale", density),
        *_group_sharing_rules(fit_group_id, "sld_real_a2", real_sld),
        *_absorption_sharing_rules(fit_group_id, imag_sld),
        *_group_sharing_rules(fit_group_id, "roughness_a", roughness),
    )
    return _compatible_automatic_rules(values, rules)
