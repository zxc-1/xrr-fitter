from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.analysis.profiles import (
    build_problem_profiles,
    profile_covers_value,
    profile_parameter,
    profile_parameter_with_decision,
)
from xrr_fitter.evaluation import EvaluationConstraintError, encode_physical_vector, evaluate_model, values_by_name
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    ParameterFreedom,
    ParameterReference,
    ParameterSetting,
)

THICKNESS = "component.0.thickness_a"
SCALE = "instrument.scale"
BACKGROUND = "instrument.background"


def _scale_constraint(peak_thickness: float) -> ConstraintRule:
    distance = ConstraintNode(
        "sub",
        operands=(
            ConstraintNode("ref", reference=ParameterReference("curve", THICKNESS)),
            ConstraintNode("const", value=peak_thickness),
        ),
    )
    squared_distance = ConstraintNode("pow", operands=(distance, ConstraintNode("const", value=2.0)))
    denominator = ConstraintNode("add", operands=(squared_distance, ConstraintNode("const", value=1.0)))
    # Scale exceeds its upper bound within 1 Å of the peak thickness.
    expression = ConstraintNode(
        "add",
        operands=(
            ConstraintNode("const", value=1.0),
            ConstraintNode("div", operands=(ConstraintNode("const", value=0.1), denominator)),
        ),
    )
    return ConstraintRule(ParameterReference("curve", SCALE), expression)


def _settings(base, nuisance: bool) -> tuple[ParameterSetting, ...]:
    overrides = {
        THICKNESS: (20.0, 10.0, 40.0, ParameterFreedom.FREE),
        SCALE: (1.0, 0.01, 1.05, ParameterFreedom.FIXED),
        BACKGROUND: (2e-7, 1e-7, 3e-7, ParameterFreedom.from_locked(not nuisance)),
    }
    return tuple(
        ParameterSetting(
            definition.name,
            *overrides.get(
                definition.name,
                (definition.initial, definition.lower, definition.upper, ParameterFreedom.FIXED),
            ),
        )
        for definition in base.parameter_definitions
    )


def _constrained_problem(nuisance: bool, peak_thickness: float):
    base = compile_fit_problem(
        prepared_data(size=48, two_theta_deg=np.linspace(0.1, 6.4, 48)),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        replace(FitConfig.fast(901), scale_prior_enabled=False, profile_steps=5),
    )
    problem = compile_fit_problem(
        base.data,
        base.structure,
        base.instrument,
        base.config,
        _settings(base, nuisance),
        (_scale_constraint(peak_thickness),),
    )
    center = encode_physical_vector(problem, {})
    prediction = evaluate_model(problem, center).model_normalized
    data = replace(problem.data, intensity_raw=prediction * problem.data.normalization, intensity_normalized=prediction)
    return replace(problem, data=data), center


@pytest.mark.parametrize("nuisance", [False, True], ids=["1d", "2d"])
@pytest.mark.parametrize(
    ("fixed", "near", "far"), [(0.625, 0.5625, 0.75), (0.75, 0.6875, 1.0)], ids=["refined-gap", "coarse-gap"]
)
def test_constrained_profile_uses_only_threshold_crossings_before_gap(
    nuisance: bool,
    fixed: float,
    near: float,
    far: float,
) -> None:
    peak_thickness = 10.0 * 4.0**fixed
    problem, center = _constrained_problem(nuisance, peak_thickness)
    assert center.size == (2 if nuisance else 1)
    assert problem.variables[0].name == THICKNESS
    invalid = center.copy()
    invalid[0] = fixed
    with pytest.raises(EvaluationConstraintError, match="constraint_out_of_bounds:instrument.scale"):
        values_by_name(problem, invalid)

    crossing = center.copy()
    crossing[0] = far
    above = evaluate_model(problem, crossing).objective
    before_gap = center.copy()
    before_gap[0] = near
    below = evaluate_model(problem, before_gap).objective
    assert above > below
    delta = (below + above) / 2.0

    try:
        (profile,) = build_problem_profiles(problem, center, (THICKNESS,), interval_options={"objective_delta": delta})
    except EvaluationConstraintError as error:
        pytest.fail(f"a feasible center could not be reported: {error}")

    assert not profile.upper_closed
    assert np.all(np.isfinite(profile.objectives))
    assert 20.0 <= float(np.max(profile.values)) < peak_thickness - 1.0
    assert not profile_covers_value(profile, peak_thickness)


@pytest.mark.parametrize("nuisance", [False, True], ids=["1d", "2d"])
def test_constrained_profile_closes_inside_the_feasible_region(nuisance: bool) -> None:
    problem, center = _constrained_problem(nuisance, 40.0)
    try:
        (profile,) = build_problem_profiles(problem, center, (THICKNESS,), interval_options={"objective_delta": 1e-5})
    except EvaluationConstraintError as error:
        pytest.fail(f"an infeasible endpoint prevented a closed profile: {error}")

    assert profile.lower_closed and profile.upper_closed
    assert np.all(np.isfinite(profile.objectives))
    assert float(np.max(profile.values)) < 38.0


def test_profile_preserves_basin_evidence_beyond_an_infeasible_gap() -> None:
    def objective(unit: np.ndarray) -> float:
        fixed = float(unit[0])
        if 0.45 <= fixed <= 0.55:
            return np.inf
        return min((fixed - 0.25) ** 2 + 0.05, (fixed - 0.75) ** 2)

    profile, decision = profile_parameter_with_decision(
        objective,
        np.asarray([0.25]),
        parameter_index=0,
        steps=9,
        objective_delta=0.01,
        value_mapper=lambda unit: 100.0 * float(unit[0]),
    )

    assert decision is not None
    assert decision.unit_vector[0] == pytest.approx(0.75)
    assert decision.objective == pytest.approx(0.0)
    assert float(np.max(profile.values)) < 45.0


@pytest.mark.parametrize("error_type", [RuntimeError, EvaluationConstraintError])
def test_profile_propagates_mapper_errors_for_a_feasible_probe(error_type) -> None:
    def broken_mapper(_unit: np.ndarray) -> float:
        raise error_type("broken profile mapper")

    with pytest.raises(error_type, match="broken profile mapper"):
        profile_parameter(lambda _unit: 0.0, np.asarray([0.5]), parameter_index=0, value_mapper=broken_mapper)


def test_profile_keeps_the_feasible_center_next_to_an_invalid_grid_coordinate() -> None:
    center = np.asarray([np.nextafter(0.5, 1.0)])

    def objective(unit: np.ndarray) -> float:
        return float((unit[0] - center[0]) ** 2) if unit[0] >= center[0] else np.inf

    profile = profile_parameter(objective, center, parameter_index=0, steps=5, objective_delta=0.01)

    assert np.any((profile.values == center[0]) & (profile.objectives == 0.0))
    assert not profile.lower_closed
    assert profile.upper_closed
