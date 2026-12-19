"""Absorption is fitted together with geometry; its evidence remains resumable."""

from dataclasses import replace

import numpy as np
import pytest
from tests.support.drift_cases import drift_case
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.evaluation import encode_physical_vector, values_by_name
from xrr_fitter.fit.automatic import refit_from_physical_values
from xrr_fitter.fit.local_search import solve_local
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.problem import compile_fit_problem, with_parameter_freedom
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    ParameterFreedom,
    ParameterReference,
    ParameterSetting,
)
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.model.search import evaluation_budget_exhausted
from xrr_fitter.model.structure import MaterialSpec
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure

ABSORPTION = "component.0.sld_imag_a2"


def _coupled_problem(absorption=4e-6):
    base = simple_structure()
    truth = replace(
        base,
        components=(
            replace(
                base.components[0],
                thickness_a=180.0,
                material=MaterialSpec("alloy", None, None, complex(40e-6, absorption)),
            ),
        ),
    )
    theta = np.linspace(0.04, 3.2, 240)
    data = prepared_data(two_theta_deg=2 * theta, size=theta.size)
    intensity = instrument_reflectivity(
        theta,
        expand_structure(truth, data.beam.effective_wavelength_a),
        data.beam,
        background=2e-7,
    )
    data = prepared_data(size=theta.size, two_theta_deg=2 * theta, intensity_raw=intensity)
    start = replace(
        truth,
        components=(replace(truth.components[0], material=MaterialSpec("alloy", None, None, 40e-6 + 0j)),),
    )
    config = replace(FitConfig.fast(1701), scale_prior_enabled=False)
    instrument = InstrumentSpec(footprint_mode="none")
    initial = compile_fit_problem(data, start, instrument, config)
    free = {
        "component.0.thickness_a",
        "component.0.sld_real_a2",
        "component.0.sld_imag_a2",
        "component.0.roughness_a",
        "instrument.scale",
        "instrument.background",
    }
    settings = tuple(
        ParameterSetting(d.name, d.initial, d.lower, d.upper, freedom=ParameterFreedom.from_locked(d.name not in free))
        for d in initial.parameter_definitions
    )
    return compile_fit_problem(data, start, instrument, config, settings)


def _limited_local_budget(problem, nfev):
    budget = replace(
        problem.config.budget, local_min_nfev=nfev, local_nfev_per_parameter=1, full_de_maxiter=0, short_de_maxiter=0
    )
    return replace(problem, config=replace(problem.config, budget=budget))


def test_absorption_refines_with_coupled_geometry_without_becoming_fixed():
    problem = _coupled_problem()
    recovered = refit_from_physical_values(problem, ({},), max_nfev=200)
    winner = recovered.best_candidate
    values = {value.name: value.value for value in winner.parameters}
    assert winner.objective < 1e-8
    assert values[ABSORPTION] == pytest.approx(4e-6, rel=0.001)
    assert values["component.0.thickness_a"] == pytest.approx(180.0, rel=0.001)
    assert values["component.0.sld_real_a2"] == pytest.approx(40e-6, rel=0.001)
    assert not next(d for d in recovered.parameter_definitions if d.name == ABSORPTION).locked
    assert recovered.provenance_sha256 == fit_search_provenance_sha256(problem, recovered)


def test_absorption_refit_keeps_budget_exhaustion_and_all_solve_allocations():
    problem = _limited_local_budget(_coupled_problem(), 1)
    result = refit_from_physical_values(problem, ({}, {ABSORPTION: 2e-6}), max_nfev=1)
    allocations = [a for c in result.candidates for e in c.search_evidence for a in e.budget_allocations]
    assert len(allocations) == 2
    assert all(a.max_nfev == a.nfev == 1 for a in allocations)
    assert len({a.candidate_id for a in allocations}) == 2
    assert all(evaluation_budget_exhausted(c.stop_reason) for c in result.candidates)
    assert result.stage_summaries[-1].total_nfev == sum(c.nfev for c in result.candidates)


@pytest.mark.parametrize("freedom", [ParameterFreedom.FIXED, ParameterFreedom.FREE])
def test_absorption_search_preserves_explicit_user_freedom(freedom):
    original = _coupled_problem()
    setting = ParameterSetting(ABSORPTION, 1e-6, 0.0, 20e-6, freedom)
    settings = tuple(
        ParameterSetting(d.name, d.initial, d.lower, d.upper, ParameterFreedom.from_locked(d.locked))
        for d in original.parameter_definitions
        if d.name != ABSORPTION
    )
    problem = compile_fit_problem(
        original.data, original.structure, original.instrument, original.config, (*settings, setting)
    )
    result = refit_from_physical_values(problem, ({},), max_nfev=200)
    definition = next(d for d in result.parameter_definitions if d.name == ABSORPTION)
    assert definition.locked == setting.locked
    if setting.locked:
        assert dict((v.name, v.value) for v in result.best_candidate.parameters)[ABSORPTION] == 1e-6


@pytest.mark.parametrize("slope", [-3e6, -12e6])
def test_absorption_dependent_geometry_stays_feasible_during_joint_local_solve(slope):
    original = _coupled_problem()
    layer = replace(original.structure.components[0], thickness_a=20.0, roughness_a=8.0)
    rule = ConstraintRule(
        ParameterReference("curve", "component.0.thickness_a"),
        ConstraintNode(
            "add",
            operands=(
                ConstraintNode("const", value=20.0),
                ConstraintNode(
                    "mul",
                    operands=(
                        ConstraintNode("const", value=slope),
                        ConstraintNode("ref", reference=ParameterReference("curve", ABSORPTION)),
                    ),
                ),
            ),
        ),
    )
    problem = compile_fit_problem(
        original.data,
        replace(original.structure, components=(layer,)),
        original.instrument,
        original.config,
        constraint_rules=(rule,),
    )
    solved = solve_local(problem, encode_physical_vector(problem, {}), max_nfev=2)
    assert solved.evaluation.valid
    assert evaluate_vector(problem, solved.unit_vector).valid


def test_absorption_recompilation_preserves_drift_bounds():
    data, structure, instrument, config = drift_case()
    block = structure.components[0]
    layer = replace(block.layers[0], material=MaterialSpec("alloy", None, None, 40e-6 + 0j))
    structure = replace(structure, components=(replace(block, layers=(layer, block.layers[1])),))
    problem = compile_fit_problem(data, structure, instrument, config)
    baseline = values_by_name(problem, encode_physical_vector(problem, {}))
    updated = with_parameter_freedom(problem, ("component.0.layer.0.sld_imag_a2",), baseline, locked=False)
    assert [(d.name, d.lower, d.upper, d.constrained) for d in updated.parameter_definitions] == [
        (d.name, d.lower, d.upper, d.constrained) for d in problem.parameter_definitions
    ]
