from __future__ import annotations

import numpy as np
import periodictable
import pytest

from xrr_fitter.model.structure import MaterialSpec
from xrr_fitter.physics.materials import CLASSICAL_ELECTRON_RADIUS_A, material_sld


def test_classical_electron_radius_uses_angstrom_units() -> None:
    assert CLASSICAL_ELECTRON_RADIUS_A == 2.8179403262e-5


def test_material_sld_preserves_angstrom_inverse_squared_units() -> None:
    material = MaterialSpec("Si", "Si", 2.329)
    real, absorption = periodictable.xray_sld(periodictable.formula("Si"), density=2.329, wavelength=1.5406)[:2]
    assert material_sld(material, 1.0, 1.5406) == complex(real, abs(absorption)) * 1e-6


def test_material_sld_scales_mass_density() -> None:
    material = MaterialSpec("Si", "Si", 2.329)
    base = material_sld(material, 1.0, 1.5406)
    np.testing.assert_allclose(material_sld(material, 0.73, 1.5406), 0.73 * base)


def test_formula_material_reuses_parsed_formula_across_sld_calls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import xrr_fitter.physics.materials as materials_module

    material = MaterialSpec("Si", "Si", 2.329)
    original = materials_module.periodictable.formula
    calls: list[str] = []

    def counted(formula: str):
        calls.append(formula)
        return original(formula)

    monkeypatch.setattr(materials_module.periodictable, "formula", counted)
    # The outer SLD cache may be warm from an earlier material or stack test.
    materials_module._nominal_formula_sld.cache_clear()
    materials_module._parsed_formula.cache_clear()
    material_sld(material, 1.0, 1.5406)
    assert calls == ["Si"]
    material_sld(material, 0.73, 1.54439)

    assert calls == ["Si"]


@pytest.mark.parametrize(
    ("formula", "detail"),
    (("sio2", "Expected"), ("SiO2;", "Expected"), ("Xx2", "unknown element Xx")),
)
def test_unparseable_formula_raises_value_error_naming_the_formula(formula: str, detail: str) -> None:
    """periodictable 的语法错误是 pyparsing 的 ParseException，不是 ValueError。

    调用方（服务层、GUI）一律按 ValueError 收拒绝；漏过去的那一种会直接落进 excepthook。
    """
    material = MaterialSpec(formula, formula, 2.2)

    with pytest.raises(ValueError, match="invalid material formula") as caught:
        material_sld(material, 1.0, 1.5406)

    assert repr(formula) in str(caught.value) and detail in str(caught.value)


def test_direct_sld_material_uses_passive_absorption_sign() -> None:
    material = MaterialSpec("custom", None, None, 12e-6 + 0.4e-6j)
    assert material_sld(material, 0.5, 1.5406) == 6e-6 + 0.2e-6j


def test_direct_sld_rejects_active_gain_sign() -> None:
    with pytest.raises(ValueError, match="nonnegative absorption"):
        MaterialSpec("gain", None, None, 12e-6 - 0.4e-6j)


@pytest.mark.parametrize("wavelength", [-1.0, 0.0, float("inf"), float("nan")])
def test_material_sld_rejects_invalid_wavelength(wavelength: float) -> None:
    with pytest.raises(ValueError, match="wavelength_a"):
        material_sld(MaterialSpec("Si", "Si", 2.329), 1.0, wavelength)


def test_material_sld_rejects_nonfinite_density_scale() -> None:
    material = MaterialSpec("Si", "Si", 2.329)
    for value in (0.0, -1.0, float("inf"), float("nan")):
        with pytest.raises(ValueError, match="density scale"):
            material_sld(material, value, 1.5406)


def test_material_sld_rejects_finite_inputs_that_overflow_the_sld() -> None:
    direct = MaterialSpec("large", None, None, 1e308 + 1e308j)
    formula = MaterialSpec("dense", "Si", 1e308)
    for material in (direct, formula):
        with pytest.raises(ValueError, match="SLD.*finite"):
            material_sld(material, 1e308, 1.5406)


def test_scattering_calculation_is_reused_across_density_changes(monkeypatch):
    import xrr_fitter.physics.materials as materials

    material = MaterialSpec("CuO", "CuO", 6.31)
    original = materials.periodictable.xray_sld
    calls = []

    def counted(*args, **kwargs):
        calls.append(kwargs)
        return original(*args, **kwargs)

    monkeypatch.setattr(materials.periodictable, "xray_sld", counted)
    results = [material_sld(material, scale, 1.5406) for scale in (0.8, 0.9, 1.0)]
    np.testing.assert_allclose(results, np.array([0.8, 0.9, 1.0]) * results[-1], rtol=1e-14)
    assert len(calls) == 1
