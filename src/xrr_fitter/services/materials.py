"""Versioned nominal materials used by filename-driven structure import."""

from __future__ import annotations

from collections.abc import Mapping
from math import sqrt
from types import MappingProxyType

from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.model.structure import LayerSpec, MaterialSpec, StructureSpec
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


def initial_structure(formulas: tuple[str, ...]) -> StructureSpec:
    """Create an editable Air/film/Si declaration in surface-to-backing order."""
    if not formulas:
        raise ValueError("filename material stack must not be empty")
    components = tuple(
        LayerSpec(
            token,
            material_from_token(token),
            DEFAULT_LAYER_THICKNESS_A,
            roughness_a=DEFAULT_LAYER_ROUGHNESS_A,
        )
        for token in formulas
    )
    return StructureSpec(
        MaterialSpec("Air", None, None, 0.0j),
        components,
        MaterialSpec("Si", "Si", 2.329),
    )


def automatic_structure(
    formulas_surface_to_backing: tuple[str, ...],
    backing_token: str,
) -> tuple[StructureSpec, tuple[ParameterSetting, ...]]:
    if not formulas_surface_to_backing:
        raise ValueError("filename material stack must not be empty")
    components = [
        LayerSpec(
            token,
            material_from_token(token),
            DEFAULT_LAYER_THICKNESS_A,
            roughness_a=DEFAULT_LAYER_ROUGHNESS_A,
        )
        for token in formulas_surface_to_backing
    ]
    backing = material_from_token(backing_token)
    if backing.formula == "Si":
        # Crystalline Si substrate reference (NIST, 2.329 g/cm3). Its density
        # is fixed independently of the editable film material menu.
        backing = MaterialSpec("Si", "Si", 2.329)
    backing_adjacent = components[-1].material.formula if components else None
    if backing.formula == "Si" and backing_adjacent != "SiO2":
        components.append(
            LayerSpec(
                "SiO2 native oxide",
                MaterialSpec("SiO2", "SiO2", 2.20),
                10.0,
                roughness_a=3.0,
            )
        )
    settings = tuple(setting for index, layer in enumerate(components) for setting in _layer_settings(index, layer))
    structure = StructureSpec(
        MaterialSpec("Air", None, None, 0.0j),
        tuple(components),
        backing,
    )
    return structure, settings


def _layer_settings(index: int, layer: LayerSpec) -> tuple[ParameterSetting, ...]:
    prefix = f"component.{index}"
    material = layer.material
    if layer.name == "SiO2 native oxide":
        return (
            ParameterSetting(f"{prefix}.thickness_a", 10.0, 2.0, 50.0),
            ParameterSetting(f"{prefix}.density_scale", 1.0, 1.0, 1.0, freedom=ParameterFreedom.FIXED),
        )
    if material.sld_override_a2 is not None:
        return (ParameterSetting(f"{prefix}.density_scale", 1.0, 1.0, 1.0, freedom=ParameterFreedom.FIXED),)
    if material.formula not in INITIAL_DENSITIES_G_CM3:
        lower, upper = UNKNOWN_DENSITY_BOUNDS_G_CM3
        nominal = material.bulk_density_g_cm3
        return (ParameterSetting(f"{prefix}.density_scale", 1.0, lower / nominal, upper / nominal),)
    return ()
