"""Filename chemistry determines complex SLD without an independent absorption axis."""

import pytest
from tests.support.model_cases import prepared_data

import xrr_fitter.api as api
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.physics.materials import material_sld
from xrr_fitter.services.materials import automatic_structure, material_from_token


@pytest.mark.parametrize("formula", ("Cu", "Ni", "Ta", "Au", "Cr", "Al2O3", "HfO2", "B4C", "CrSiC", "AlScN"))
def test_every_parseable_filename_formula_keeps_its_chemical_composition(formula):
    material = material_from_token(formula)
    assert material.formula == formula
    assert material.sld_override_a2 is None
    assert material.bulk_density_g_cm3 > 0.0


@pytest.mark.parametrize("formula", ("Cu", "HfO2", "AlScN"))
def test_formula_absorption_scales_with_density(formula):
    material = material_from_token(formula)
    first = material_sld(material, 1.0, 1.5406)
    diluted = material_sld(material, 0.8, 1.5406)
    assert min(first.real, first.imag) > 0.0
    assert diluted == pytest.approx(0.8 * first, rel=1e-12)


def test_unparseable_token_remains_explicit_direct_sld():
    material = material_from_token("custom-4element")
    assert material.formula is None
    assert material.bulk_density_g_cm3 is None
    assert material.sld_override_a2 is not None


def test_unknown_compound_density_domain_does_not_pretend_a_measured_bulk_density():
    structure, settings = automatic_structure(("AlScN",), "Si")
    problem = compile_fit_problem(prepared_data(), structure, api.InstrumentSpec(), api.FitConfig.fast(1234), settings)
    definition = next(item for item in problem.parameter_definitions if item.name == "component.0.density_scale")
    density = structure.components[0].material.bulk_density_g_cm3
    assert not definition.locked
    assert definition.lower * density <= 0.1
    assert definition.upper * density >= 25.0


def test_direct_xray_sld_has_passive_absorption_from_the_first_fit():
    structure, settings = automatic_structure(("custom-4element",), "Si")
    problem = compile_fit_problem(prepared_data(), structure, api.InstrumentSpec(), api.FitConfig.fast(1234), settings)
    definitions = {item.name: item for item in problem.parameter_definitions}
    assert definitions["component.0.sld_real_a2"].lower == 0.0
    absorption = definitions["component.0.sld_imag_a2"]
    assert absorption.lower == 0.0
    assert (absorption.locked, absorption.expert_only) == (False, False)
