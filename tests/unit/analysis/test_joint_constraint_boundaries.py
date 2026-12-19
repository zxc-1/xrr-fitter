"""Constraint support can be active on a different member's free axis."""

import numpy as np
import pytest
from tests.unit.analysis.covariance_cases import scale_problem

from xrr_fitter.evaluation import encode_physical_vector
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

SCALE = "instrument.scale"
AXIS = "left:instrument.scale"


def _scale_setting(definition, *, upper):
    if definition.name != SCALE:
        return ParameterSetting(
            definition.name, definition.initial, definition.lower, definition.upper, freedom=ParameterFreedom.FIXED
        )
    lower_bound, upper_bound = (definition.lower, 0.5) if upper else (0.5, definition.upper)
    return ParameterSetting(SCALE, 0.5, lower_bound, upper_bound, freedom=ParameterFreedom.FREE)


def _constraint_case(*, upper=False, constant=False):
    left, right = scale_problem("gaussian", seed=17), scale_problem("gaussian", seed=18)
    settings = tuple(_scale_setting(item, upper=upper) for item in right.parameter_definitions)
    right = compile_fit_problem(right.data, right.structure, right.instrument, right.config, settings)
    source = ConstraintNode("ref", reference=ParameterReference("left", SCALE))
    expression = source
    if constant:
        zero = ConstraintNode("sub", operands=(source, source))
        expression = ConstraintNode("add", operands=(ConstraintNode("const", value=0.5), zero))
    rule = ConstraintRule(ParameterReference("right", SCALE), expression)
    return compile_joint_problem(("left", "right"), (left, right), (), (rule,))


def _feasible_boundary(problem, direction):
    unit = encode_physical_vector(problem.problems[0], {SCALE: 0.5})
    for _step in range(8):
        if evaluate_joint_vector(problem, unit).valid:
            return unit
        unit = np.nextafter(unit, 0.0 if direction < 0.0 else 1.0)
    raise AssertionError("could not represent a feasible boundary point")


@pytest.mark.parametrize("upper", [False, True], ids=["lower", "upper"])
def test_active_derived_bound_suppresses_bilateral_covariance(upper):
    problem = _constraint_case(upper=upper)
    feasible_direction = -1.0 if upper else 1.0
    unit = _feasible_boundary(problem, feasible_direction)
    assert 0.4 < unit[0] < 0.6
    assert problem.scatter_maps == ((0,), (-1,))
    assert not evaluate_joint_vector(problem, unit - feasible_direction * 1e-7).valid
    assert evaluate_joint_vector(problem, unit + feasible_direction * 1e-7).valid

    point = _joint_point_evidence(problem, unit)

    assert point.boundary_hits == (AXIS,)
    assert point.covariance.matrix is None
    assert point.covariance.unavailable_reason == "boundary_solution"


@pytest.mark.parametrize("constant", [False, True], ids=["interior-target", "constant-at-bound"])
def test_derived_value_with_bilateral_global_support_keeps_covariance(constant):
    problem = _constraint_case(constant=constant)
    unit = encode_physical_vector(problem.problems[0], {SCALE: 0.55})
    assert all(evaluate_joint_vector(problem, unit + delta).valid for delta in (-1e-7, 1e-7))

    point = _joint_point_evidence(problem, unit)

    assert point.boundary_hits == ()
    assert point.covariance.matrix is not None
