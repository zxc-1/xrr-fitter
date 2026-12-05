"""A local expression can constrain an otherwise interior independent axis."""

import numpy as np
import pytest
from tests.unit.analysis.covariance_cases import scale_problem

from xrr_fitter.analysis.boundaries import problem_boundary_hits
from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    encode_physical_vector,
    evaluate_model,
    roughness_dynamic_uppers,
)
from xrr_fitter.fit.joint_evaluation import evaluate_joint_vector
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    ParameterFreedom,
    ParameterReference,
    ParameterSetting,
)
from xrr_fitter.services.fitting import _joint_point_evidence


def _local_settings(problem, lower):
    offset = "instrument.angle_offset_deg"
    low, high = (0.0, 0.5) if lower else (-0.5, 0.0)
    return tuple(
        ParameterSetting(offset, 0.0, low, high, ParameterFreedom.FIXED)
        if d.name == offset
        else ParameterSetting(d.name, d.initial, d.lower, d.upper, ParameterFreedom.from_locked(d.locked))
        for d in problem.parameter_definitions
    )


def _local_constraint(*, lower=False, constant=False):
    problem = scale_problem("gaussian")
    offset = "instrument.angle_offset_deg"
    settings = _local_settings(problem, lower)
    expression = (
        ConstraintNode("const", value=0.0)
        if constant
        else ConstraintNode(
            "sub",
            operands=(
                ConstraintNode("ref", reference=ParameterReference("left", "instrument.scale")),
                ConstraintNode("const", value=0.5),
            ),
        )
    )
    rule = ConstraintRule(ParameterReference("left", offset), expression)
    local = compile_fit_problem(problem.data, problem.structure, problem.instrument, problem.config, settings, (rule,))
    unit = encode_physical_vector(local, {"instrument.scale": 0.5})
    # The decimal boundary need not round-trip exactly through the log axis.
    unit = np.nextafter(unit, 1.0 if lower else 0.0)
    return local, problem, unit


@pytest.mark.parametrize("lower", [False, True])
def test_local_expression_boundary_marks_the_independent_axis(lower):
    local, _, unit = _local_constraint(lower=lower)
    assert 0.4 < unit[0] < 0.6
    assert problem_boundary_hits(local, unit) == ("instrument.scale",)


@pytest.mark.parametrize("lower", [False, True])
def test_local_expression_boundary_withholds_joint_covariance(lower):
    local, other, unit = _local_constraint(lower=lower)
    joint = compile_joint_problem(("left", "right"), (local, other), ())
    point = np.r_[unit, unit]
    outside = np.asarray([-1e-7 if lower else 1e-7, 0.0])
    assert evaluate_joint_vector(joint, point).valid
    assert not evaluate_joint_vector(joint, point + outside).valid

    evidence = _joint_point_evidence(joint, point)

    assert evidence.boundary_hits == ("left:instrument.scale",)
    assert evidence.covariance.matrix is None
    assert evidence.covariance.unavailable_reason == "boundary_solution"


@pytest.mark.parametrize("constant", [False, True])
def test_local_constraint_with_bilateral_support_keeps_joint_covariance(constant):
    local, other, unit = _local_constraint(constant=constant)
    if not constant:
        unit = encode_physical_vector(local, {"instrument.scale": 0.45})
    joint = compile_joint_problem(("left", "right"), (local, other), ())
    evidence = _joint_point_evidence(joint, np.r_[unit, unit])

    assert problem_boundary_hits(local, unit) == ()
    assert evidence.boundary_hits == ()
    assert evidence.covariance.matrix is not None


def test_constant_roughness_at_moving_cap_constrains_thickness():
    baseline = scale_problem("gaussian")
    thickness, roughness = "component.0.thickness_a", "component.0.roughness_a"
    settings = tuple(
        ParameterSetting(d.name, d.initial, d.lower, d.upper, ParameterFreedom.from_locked(d.name != thickness))
        for d in baseline.parameter_definitions
    )
    problem = compile_fit_problem(baseline.data, baseline.structure, baseline.instrument, baseline.config, settings)
    unit = encode_physical_vector(problem, {})
    cap = roughness_dynamic_uppers(problem, unit)[roughness]
    rule = ConstraintRule(ParameterReference("left", roughness), ConstraintNode("const", value=cap))
    problem = compile_fit_problem(
        problem.data, problem.structure, problem.instrument, problem.config, settings, (rule,)
    )

    assert evaluate_model(problem, unit).valid
    with pytest.raises(EvaluationConstraintError, match="constraint_out_of_bounds"):
        evaluate_model(problem, unit - 1e-7)
    assert evaluate_model(problem, unit + 1e-7).valid
    assert problem_boundary_hits(problem, unit) == (thickness,)
