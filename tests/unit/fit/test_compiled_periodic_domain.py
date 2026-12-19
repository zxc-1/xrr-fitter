"""Internal stage and profile contexts preserve the compiled physical domain."""

from dataclasses import replace

import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.evaluation import EvaluationConstraintError, encode_physical_vector, values_by_name
from xrr_fitter.fit.problem import compile_fit_problem, compile_fixed_parameter_problem, compile_stage_problem
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.structure import DriftSpec, PeriodicBlock


def _problem():
    base = simple_structure()
    block = PeriodicBlock("cell", (base.components[0],), 3, drift=DriftSpec("linear", "thickness", 0.1))
    return compile_fit_problem(
        prepared_data(size=72),
        replace(base, components=(block,)),
        InstrumentSpec(footprint_mode="none"),
        FitConfig.fast(29),
    )


@pytest.mark.parametrize("stage", ("B", "C", "D", "E"))
def test_stage_keeps_original_generated_constraint_domains(stage):
    problem = _problem()
    current = values_by_name(problem, encode_physical_vector(problem, {}))
    staged = compile_stage_problem(problem, stage, current)

    assert tuple(d for d in staged.parameter_definitions if d.constrained) == tuple(
        d for d in problem.parameter_definitions if d.constrained
    )
    assert staged.constraint_rules == problem.constraint_rules


def test_fixed_profile_context_keeps_other_compiled_definitions():
    problem = _problem()
    name = "component.0.drift_scale"
    fixed = compile_fixed_parameter_problem(problem, name, 0.2)

    assert tuple(d for d in fixed.parameter_definitions if d.name != name) == tuple(
        d for d in problem.parameter_definitions if d.name != name
    )


def test_stage_e_rejects_the_same_out_of_domain_periodic_point():
    problem = _problem()
    staged = compile_stage_problem(problem, "E", values_by_name(problem, encode_physical_vector(problem, {})))
    base = next(d for d in problem.parameter_definitions if d.name == "component.0.layer.0.thickness_a")
    values = {base.name: base.upper * 0.9, "component.0.drift_scale": 0.4}

    with pytest.raises(EvaluationConstraintError, match="constraint_out_of_bounds"):
        encode_physical_vector(problem, values)
    with pytest.raises(EvaluationConstraintError, match="constraint_out_of_bounds"):
        encode_physical_vector(staged, values)
