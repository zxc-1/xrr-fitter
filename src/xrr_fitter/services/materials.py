"""Nominal materials and initial values for imported and edited layers."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from math import sqrt
from types import MappingProxyType

from xrr_fitter.model.parameters import ParameterDefinition, ParameterFreedom, ParameterSetting
from xrr_fitter.model.project import DatasetProject
from xrr_fitter.model.structure import LayerSpec, MaterialSpec, PeriodicBlock, StructureSpec
from xrr_fitter.physics.materials import elemental_densities_g_cm3, formula_density_g_cm3

INITIAL_DENSITY_TABLE_VERSION = "initial-density-v4"
# Compound reference densities (g/cm3): CRC Handbook of Chemistry and Physics,
# 97th edition, Properties of Inorganic Compounds. SiO2 uses fused silica
# (Heraeus Conamic, quartz-glass property data); crystal polymorphs vary.
COMPOUND_DENSITIES_G_CM3 = {
    "SiO2": 2.20,
    "Si3N4": 3.17,
    "TaN": 14.30,
    "Al2O3": 3.95,
    "HfO2": 9.68,
    "B4C": 2.52,
    "TiO2": 4.23,
    "ZrO2": 5.68,
    "MgO": 3.58,
    "SiC": 3.21,
}
UNKNOWN_DENSITY_BOUNDS_G_CM3 = (0.1, 30.0)
UNKNOWN_INITIAL_DENSITY_G_CM3 = sqrt(0.1 * 30.0)
INITIAL_DENSITIES_G_CM3: Mapping[str, float] = MappingProxyType(
    {**elemental_densities_g_cm3(), **COMPOUND_DENSITIES_G_CM3}
)
DEFAULT_DIRECT_SLD_A2 = 20e-6 + 0.0j
DEFAULT_LAYER_THICKNESS_A = 100.0
DEFAULT_LAYER_ROUGHNESS_A = 3.0
# Only the generated 100 A films and 10 A oxide have these data-independent
# intervals. Ordinary thickness bounds require the measured q grid.
INITIAL_ROUGHNESS_BOUNDS_A = (0.0, 50.0)
INITIAL_DENSITY_SCALE_BOUNDS = (0.5, 1.1)


def material_from_initial_density(formula: str) -> MaterialSpec:
    """Build one formula material from the auditable nominal-density table."""
    try:
        density = INITIAL_DENSITIES_G_CM3[formula]
    except KeyError as error:
        raise ValueError(
            f"no initial density for filename material {formula!r} in {INITIAL_DENSITY_TABLE_VERSION}"
        ) from error
    return MaterialSpec(formula, formula, density)


def material_from_token(token: str) -> MaterialSpec:
    name = token.strip()
    if not name:
        raise ValueError("material token must not be empty")
    density = INITIAL_DENSITIES_G_CM3.get(name)
    if density is None:
        try:
            density = formula_density_g_cm3(name)
        except ValueError:
            return MaterialSpec(name, None, None, DEFAULT_DIRECT_SLD_A2)
        if density is None:
            density = UNKNOWN_INITIAL_DENSITY_G_CM3
    return MaterialSpec(name, name, density)


def _initial_layers(formulas: tuple[str, ...]) -> tuple[LayerSpec, ...]:
    if not formulas:
        raise ValueError("filename material stack must not be empty")
    return tuple(
        LayerSpec(
            token,
            material_from_token(token),
            DEFAULT_LAYER_THICKNESS_A,
            roughness_a=DEFAULT_LAYER_ROUGHNESS_A,
        )
        for token in formulas
    )


def initial_structure(formulas: tuple[str, ...]) -> StructureSpec:
    """Create an editable Air/film/Si declaration in surface-to-backing order."""
    return StructureSpec(
        MaterialSpec("Air", None, None, 0.0j),
        _initial_layers(formulas),
        MaterialSpec("Si", "Si", 2.329),
    )


def automatic_structure(
    formulas_surface_to_backing: tuple[str, ...],
    backing_token: str,
) -> tuple[StructureSpec, tuple[ParameterSetting, ...]]:
    components = list(_initial_layers(formulas_surface_to_backing))
    backing = material_from_token(backing_token)
    if backing.formula == "Si":
        # Crystalline Si substrate reference (NIST, 2.329 g/cm3). Its density
        # is fixed independently of the editable film material menu.
        backing = MaterialSpec("Si", "Si", 2.329)
    if backing.formula == "Si" and components[-1].material.formula != "SiO2":
        components.append(
            LayerSpec(
                "SiO2 native oxide",
                MaterialSpec("SiO2", "SiO2", 2.20),
                10.0,
                roughness_a=3.0,
            )
        )
    structure = StructureSpec(
        MaterialSpec("Air", None, None, 0.0j),
        tuple(components),
        backing,
    )
    settings = tuple(setting for index, layer in enumerate(components) for setting in _layer_settings(index, layer))
    return structure, (*settings, _initial_roughness("backing", structure.backing_roughness_a))


def _initial_roughness(prefix: str, value: float) -> ParameterSetting:
    return ParameterSetting(f"{prefix}.roughness_a", value, *INITIAL_ROUGHNESS_BOUNDS_A, initial_source="default")


def _layer_settings(index: int, layer: LayerSpec) -> tuple[ParameterSetting, ...]:
    prefix = f"component.{index}"
    material = layer.material
    roughness = _initial_roughness(prefix, layer.roughness_a)
    density = f"{prefix}.density_scale"
    if layer.name == "SiO2 native oxide":
        return (
            ParameterSetting(f"{prefix}.thickness_a", layer.thickness_a, 2.0, 50.0, initial_source="default"),
            ParameterSetting(density, 1.0, 1.0, 1.0, freedom=ParameterFreedom.FIXED),
            roughness,
        )
    if material.sld_override_a2 is not None:
        return ParameterSetting(density, 1.0, 1.0, 1.0, freedom=ParameterFreedom.FIXED), roughness
    bounds = INITIAL_DENSITY_SCALE_BOUNDS
    if material.formula not in INITIAL_DENSITIES_G_CM3:
        lower, upper = UNKNOWN_DENSITY_BOUNDS_G_CM3
        nominal = material.bulk_density_g_cm3
        bounds = (lower / nominal, upper / nominal)
    return ParameterSetting(density, layer.density_scale, *bounds, initial_source="default"), roughness


def _bulk_densities(structure: StructureSpec | None) -> dict[str, float | None]:
    # The layer card edits the material, not the multiplier displayed as a density.
    densities = {}
    for index, component in enumerate(structure.components if structure else ()):
        prefix = f"component.{index}"
        if isinstance(component, LayerSpec):
            densities[f"{prefix}.density_scale"] = component.material.bulk_density_g_cm3
        elif isinstance(component, PeriodicBlock):
            for sub_index, layer in enumerate(component.layers):
                densities[f"{prefix}.layer.{sub_index}.density_scale"] = layer.material.bulk_density_g_cm3
    return densities


def _followed_setting(
    setting: ParameterSetting,
    before: ParameterDefinition,
    after: ParameterDefinition,
) -> ParameterSetting | None:
    """Keep the layer edit, carrying a compatible interval or fixed gear with it."""
    # Recording generated roughness must not freeze its thickness-dependent box.
    if (
        setting.initial_source == "default"
        and setting.freedom is ParameterFreedom.FREE
        and before.transform == "roughness_fraction"
        and (setting.lower, setting.upper) == (before.lower, before.upper)
    ):
        setting = replace(setting, lower=after.lower, upper=after.upper, initial=after.initial)
    if before.initial == after.initial:
        return setting
    initial = after.initial
    if setting.initial_source is not None:
        setting = replace(setting, initial_source="user")
    if setting.locked:
        return replace(setting, initial=initial, lower=min(setting.lower, initial), upper=max(setting.upper, initial))
    if setting.lower <= initial <= setting.upper:
        return replace(setting, initial=initial)
    return None


def followed_structure_settings(
    dataset: DatasetProject,
    structure: StructureSpec,
    settings: Sequence[ParameterSetting],
    old_definitions: Sequence[ParameterDefinition],
    new_definitions: Sequence[ParameterDefinition],
    editable: frozenset[str],
) -> tuple[ParameterSetting, ...]:
    """Follow existing layer values, recording a first thickness edit only on compatible imported layers."""
    before = {item.name: item for item in old_definitions}
    after = {item.name: item for item in new_definitions}
    old_density = _bulk_densities(dataset.structure)
    new_density = _bulk_densities(structure)
    followed = []
    for setting in settings:
        name = setting.name
        updated = _followed_setting(setting, before[name], after[name])
        if updated is None:
            continue
        if old_density.get(name) != new_density.get(name):
            updated = replace(updated, initial_source="user")
        followed.append(updated)
    if dataset.automation.import_batch_id is not None:
        missing = editable.difference(item.name for item in settings)
        followed.extend(_edited_thicknesses(before, after, missing))
    return tuple(followed)


def _edited_thicknesses(
    before: Mapping[str, ParameterDefinition],
    after: Mapping[str, ParameterDefinition],
    missing: frozenset[str],
) -> tuple[ParameterSetting, ...]:
    # The import had no measured q grid yet. Only now can we store the real bounds.
    return tuple(
        ParameterSetting(name, item.initial, item.lower, item.upper, initial_source="user")
        for name, item in after.items()
        if name in missing
        and name.endswith(".thickness_a")
        and before[name].initial != item.initial
        and not item.locked
    )
