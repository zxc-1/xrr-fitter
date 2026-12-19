"""Wavelength-dependent scattering-length densities."""

from __future__ import annotations

from functools import lru_cache
from math import isfinite

import periodictable
from periodictable.formulas import formula_grammar

from xrr_fitter.model.structure import MaterialSpec

CLASSICAL_ELECTRON_RADIUS_A = 2.8179403262e-5


def _require_positive(value: float, name: str) -> None:
    if not isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be finite and positive")


def _finite_sld(value: complex) -> complex:
    if not isfinite(value.real) or not isfinite(value.imag):
        raise ValueError("material SLD must be finite")
    if value.imag < 0.0:
        raise ValueError("material SLD must have nonnegative absorption")
    return value


@lru_cache(maxsize=256)
def _parsed_formula(formula: str):
    """Validate syntax without catching programming errors from the chemistry library.

    The library grammar recognizes invalid text before formula construction, so
    callers receive ValueError for invalid chemistry without a broad catch.
    """
    try:
        if not _formula_parser().matches(formula, parse_all=True):
            raise ValueError("Expected a complete chemical formula")
        parsed = periodictable.formula(formula)
        if not parsed.atoms:
            raise ValueError("Expected at least one element")
        return parsed
    except ValueError as error:
        raise ValueError(f"invalid material formula {formula!r}: {error}") from error


@lru_cache(maxsize=1)
def _formula_parser():
    return formula_grammar(periodictable.elements)


def formula_density_g_cm3(formula: str) -> float | None:
    """Validate chemistry and return the library's elemental density, if known."""
    density = _parsed_formula(formula).density
    return None if density is None else float(density)


def elemental_densities_g_cm3() -> dict[str, float]:
    """periodictable 2.1.0 elemental densities, in g/cm3 at its reference state."""
    return {
        element.symbol: float(element.density)
        for element in periodictable.elements
        if element.number and element.density is not None and element.density > 0.0
    }


@lru_cache(maxsize=1024)
def _nominal_formula_sld(formula: str, bulk_density: float, wavelength_a: float) -> complex:
    """Atomic scattering factors depend on chemistry and wavelength, not fit density."""
    real, absorption = periodictable.xray_sld(
        _parsed_formula(formula),
        density=bulk_density,
        wavelength=wavelength_a,
    )[:2]
    return _finite_sld(complex(real, abs(absorption)) * 1e-6)


def material_sld(material: MaterialSpec, density_scale: float, wavelength_a: float) -> complex:
    """Return a passive complex SLD in inverse square angstroms."""
    _require_positive(density_scale, "density scale")
    _require_positive(wavelength_a, "wavelength_a")
    if material.sld_override_a2 is not None:
        return _finite_sld(material.sld_override_a2 * density_scale)
    return _finite_sld(
        _nominal_formula_sld(material.formula, material.bulk_density_g_cm3, wavelength_a) * density_scale
    )
