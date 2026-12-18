from __future__ import annotations

from dataclasses import replace
from importlib import import_module
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.analysis.profiles import (
    build_problem_profiles,
    profile_covers_value,
    profile_parameter,
    profile_parameter_with_decision,
)
from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    encode_physical_vector,
    evaluate_model,
    values_and_jacobians,
    values_by_name,
)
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


@pytest.mark.parametrize("bound, center", [(0.0, 4e-18), (1.0, np.nextafter(1.0, 0.0))])
def test_profile_keeps_both_the_exact_endpoint_and_the_nearby_optimum(bound, center):
    profile = profile_parameter(
        lambda unit: float((unit[0] - center) ** 2),
        np.array([center]),
        parameter_index=0,
        steps=5,
        objective_delta=0.01,
    )
    assert np.any(profile.values == center)
    assert np.any(profile.values == bound)


def _roughness_slice_problem(name: str, *, narrow_background: bool = False):
    targets = (
        ("component.0.thickness_a", name, "instrument.background")
        if narrow_background
        else ("component.0.thickness_a", name)
    )
    base = compile_fit_problem(
        prepared_data(size=48),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        replace(FitConfig.fast(901), scale_prior_enabled=False),
    )
    settings = []
    for definition in base.parameter_definitions:
        value, lower, upper = definition.initial, definition.lower, definition.upper
        if definition.name == "component.0.thickness_a":
            value, lower, upper = 12.0, 2.0, 50.0
        elif definition.name.endswith("roughness_a"):
            value, lower, upper = 0.0, 0.0, 50.0
        elif definition.name == "instrument.background" and narrow_background:
            value, lower, upper = 1e-7, 0.0, 0.1
        settings.append(
            ParameterSetting(
                definition.name,
                value,
                lower,
                upper,
                freedom=ParameterFreedom.from_locked(definition.name not in targets),
            )
        )
    return compile_fit_problem(base.data, base.structure, base.instrument, base.config, tuple(settings))


def _physical_roughness_loss(monkeypatch, problem, name, *, narrow_background=False):
    module = import_module("xrr_fitter.analysis.profiles")
    observed = []

    def system(context, unit):
        values, tangents = values_and_jacobians(context, unit)
        thickness, sigma = values["component.0.thickness_a"], values[name]
        residual = np.array([1.0, sigma / np.sqrt(1000.0), (thickness + 0.5 * sigma - 12.0) / np.sqrt(1000.0)])
        jacobian = np.vstack(
            (np.zeros(len(unit)), tangents[name], tangents["component.0.thickness_a"] + 0.5 * tangents[name])
        )
        jacobian[1:] /= np.sqrt(1000.0)
        if narrow_background:
            residual = np.append(residual, (values["instrument.background"] - 1e-7 - sigma * 1e-9) / 1e-8)
            jacobian = np.vstack((jacobian, (tangents["instrument.background"] - 1e-9 * tangents[name]) / 1e-8))
        observed.append((sigma, thickness))
        scale = np.sqrt(problem.objective_point_count)
        return scale * residual, scale * jacobian

    def evaluate(context, unit, *, fit_only=False):
        residual, _jacobian = system(context, unit)
        return SimpleNamespace(objective=float(residual @ residual / problem.objective_point_count), valid=True)

    monkeypatch.setattr(module, "evaluate_model", evaluate)
    monkeypatch.setattr(module, "least_squares_system", system)
    monkeypatch.setattr(
        module,
        "least_squares_loss",
        lambda _problem: lambda squared: np.vstack((2 * squared, np.full(squared.size, 2.0), np.zeros(squared.size))),
    )
    return observed


@pytest.mark.parametrize("name", ["component.0.roughness_a", "backing.roughness_a"])
def test_roughness_profile_fixes_physical_value_and_follows_moving_geometry_cap(monkeypatch, name):
    problem = _roughness_slice_problem(name)
    observed = _physical_roughness_loss(monkeypatch, problem, name)
    center = encode_physical_vector(problem, {})

    (profile,) = build_problem_profiles(problem, center, (name,), interval_options={"objective_delta": 0.02})

    assert profile.upper_closed
    finite = np.isfinite(profile.objectives)
    sigma = profile.values[finite]
    optimum_thickness = np.maximum(12.0 - 0.5 * sigma, sigma / 0.49)
    expected = 1.0 + 0.001 * (sigma**2 + (optimum_thickness + 0.5 * sigma - 12.0) ** 2)
    np.testing.assert_allclose(profile.objectives[finite], expected, atol=2e-6, rtol=0)
    assert np.max(sigma) >= 5.0
    assert np.isinf(profile.objectives[profile.values > 24.5]).all()
    assert all(sigma <= 0.49 * thickness + 1e-12 for sigma, thickness in observed)


@pytest.mark.parametrize("success", [False, True], ids=["not-converged", "wrong-equality"])
def test_roughness_profile_cannot_close_from_unsolved_physical_constraint(monkeypatch, success):
    name = "backing.roughness_a"
    problem = _roughness_slice_problem(name)
    _physical_roughness_loss(monkeypatch, problem, name)
    index = next(index for index, item in enumerate(problem.variables) if item.name == name)

    def unsolved(_objective, start, **options):
        result = np.array(start, copy=True)
        result[index] = options["bounds"][index][0]
        # An iteration-limited stop is no better evidence than a converged one when the equality fails.
        return SimpleNamespace(success=success, status=0 if success else 9, x=result)

    monkeypatch.setattr(import_module("xrr_fitter.analysis.roughness_profiles"), "minimize", unsolved)
    center = encode_physical_vector(problem, {})
    (profile,) = build_problem_profiles(problem, center, (name,), interval_options={"objective_delta": 0.02})

    assert not profile.upper_closed
    assert np.isinf(profile.objectives[profile.values > 0.0]).all()


@pytest.mark.parametrize("status", [9, 8], ids=["iteration-limit", "line-search-failure"])
def test_iteration_limited_physical_roughness_probe_supports_the_interval_only_below_its_threshold(monkeypatch, status):
    module = import_module("xrr_fitter.analysis.roughness_profiles")
    name = "backing.roughness_a"
    problem = _roughness_slice_problem(name)
    _physical_roughness_loss(monkeypatch, problem, name)
    solve = module.minimize

    def stopped(objective, start, **options):
        solved = solve(objective, start, **options)
        if not options.get("constraints") or np.any(start != 0.0):
            # Feasible-start projections begin at the trial point; only the fixed-Å solve starts at zero offset.
            return solved
        return SimpleNamespace(success=False, status=status, x=solved.x, fun=solved.fun, message="stopped")

    monkeypatch.setattr(module, "minimize", stopped)
    center = encode_physical_vector(problem, {})

    (profile,) = build_problem_profiles(problem, center, (name,), interval_options={"objective_delta": 0.02})

    assert not profile.upper_closed
    finite = np.isfinite(profile.objectives)
    if status == 8:
        assert np.isinf(profile.objectives[profile.values > 0.0]).all()
        return
    sigma = profile.values[finite]
    np.testing.assert_allclose(profile.objectives[finite], 1.0 + 0.001 * sigma**2, atol=2e-6, rtol=0)
    assert np.all(profile.objectives[finite] <= profile.objective_threshold)
    assert np.max(sigma) >= 3.5
    assert np.isinf(profile.objectives[profile.values > np.sqrt(20.0)]).all()


def test_physical_roughness_profile_scales_narrow_background_direction(monkeypatch):
    name = "backing.roughness_a"
    problem = _roughness_slice_problem(name, narrow_background=True)
    _physical_roughness_loss(monkeypatch, problem, name, narrow_background=True)
    center = encode_physical_vector(problem, {})

    (profile,) = build_problem_profiles(problem, center, (name,), interval_options={"objective_delta": 0.02})

    assert profile.upper_closed
    assert np.max(profile.values[np.isfinite(profile.objectives)]) >= 10.0
    finite = np.isfinite(profile.objectives)
    sigma = profile.values[finite]
    thickness = np.maximum(12.0 - 0.5 * sigma, sigma / 0.49)
    expected = 1.0 + 0.001 * (sigma**2 + (thickness + 0.5 * sigma - 12.0) ** 2)
    np.testing.assert_allclose(profile.objectives[finite], expected, atol=2e-6, rtol=0)


def test_roughness_gradient_reuses_only_the_exact_initial_system(monkeypatch):
    module = import_module("xrr_fitter.analysis.roughness_profiles")
    name = "backing.roughness_a"
    problem = _roughness_slice_problem(name)
    index = next(i for i, variable in enumerate(problem.variables) if variable.name == name)
    coordinate = module._RoughnessCoordinate(problem, name, index, 0.0, 50.0)
    center = coordinate.encode(encode_physical_vector(problem, {}))
    evaluations = []

    def system(context, unit):
        evaluations.append(unit.copy())
        return unit.copy(), np.eye(unit.size)

    def inspect_gradient(objective, start, *, jac, **kwargs):
        first = jac(start)
        moved = start.copy()
        moved[index] = 1e-10
        second = jac(moved)
        assert second[index] != first[index]
        return SimpleNamespace(success=True, x=start)

    monkeypatch.setattr(module, "minimize", inspect_gradient)
    solve = module._coordinate_solver(
        coordinate, lambda unit: 0.0, system, lambda squared: (squared, np.ones_like(squared)), 20, lambda: None
    )
    assert solve(center, None, None) is not None
    assert len(evaluations) == 2
    assert evaluations[0][index] != evaluations[1][index]


@pytest.mark.parametrize("gap", [0.0, 1e-10])
def test_physical_slice_restores_geometry_roundoff_without_clipping_reported_sigma(monkeypatch, gap):
    module = import_module("xrr_fitter.analysis.roughness_profiles")
    name = "backing.roughness_a"
    problem = _roughness_slice_problem(name)
    _physical_roughness_loss(monkeypatch, problem, name)
    profiles = import_module("xrr_fitter.analysis.profiles")
    index = next(index for index, variable in enumerate(problem.variables) if variable.name == name)
    coordinate = module._RoughnessCoordinate(problem, name, index, 0.0, 50.0)
    original = np.array(encode_physical_vector(problem, {THICKNESS: 15.306122448979592}), copy=True)
    original[index] = 1.0
    cap = values_by_name(problem, original)[name]
    transformed = coordinate.encode(original)
    transformed[index] = np.nextafter(transformed[index] + gap, np.inf)
    target = coordinate.reported(transformed)
    assert target > cap
    monkeypatch.setattr(module, "minimize", lambda _fun, start, **_kwargs: SimpleNamespace(success=True, x=start))
    solve = module._coordinate_solver(
        coordinate,
        lambda unit: profiles.evaluate_model(problem, unit).objective,
        profiles.least_squares_system,
        profiles.least_squares_loss(problem),
        200,
        lambda: None,
    )

    solved, converged = solve(transformed, index, transformed[index])
    decoded = coordinate.decode(solved)

    assert converged

    assert values_by_name(problem, decoded)[name] == target
    assert values_by_name(problem, decoded)[THICKNESS] > values_by_name(problem, original)[THICKNESS]


def test_large_slice_errors_cannot_be_repaired_as_equality_roundoff():
    module = import_module("xrr_fitter.analysis.roughness_profiles")
    name = "backing.roughness_a"
    problem = _roughness_slice_problem(name)
    index = next(i for i, axis in enumerate(problem.variables) if axis.name == name)
    coordinate = module._RoughnessCoordinate(problem, name, index, 0.0, 50.0)
    unit = encode_physical_vector(problem, {THICKNESS: 12.0}).copy()
    unit[index] = 1.0
    target = coordinate.physical(unit) + 1e-6
    assert module._verified_slice(coordinate, unit, target, index, target / 50) is None


@pytest.mark.parametrize("error_type", [EvaluationConstraintError, RuntimeError])
def test_physical_roughness_profile_retains_domain_failures_and_propagates_programming_errors(monkeypatch, error_type):
    module = import_module("xrr_fitter.analysis.roughness_profiles")
    name = "backing.roughness_a"
    problem = _roughness_slice_problem(name)
    _physical_roughness_loss(monkeypatch, problem, name)

    def restricted(context, unit):
        values, tangents = values_and_jacobians(context, unit)
        if values[THICKNESS] > 13.0:
            raise error_type("declared_profile_domain")
        return values, tangents

    monkeypatch.setattr(module, "values_and_jacobians", restricted)
    center = encode_physical_vector(problem, {})
    if error_type is RuntimeError:
        with pytest.raises(RuntimeError, match="declared_profile_domain"):
            build_problem_profiles(problem, center, (name,), interval_options={"objective_delta": 0.02})
        return

    (profile,) = build_problem_profiles(problem, center, (name,), interval_options={"objective_delta": 0.02})

    assert np.isinf(profile.objectives[profile.values >= 10.0]).all()
