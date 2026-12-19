"""A sensitivity direction must have a feasible endpoint in the compiled box."""

from types import SimpleNamespace

import numpy as np
import pytest

from xrr_fitter.analysis import count_sensitivity as sensitivity


def test_correlated_count_step_refits_free_coordinate_at_the_physical_limit(monkeypatch):
    # Unconstrained delta is (-2, 2). Fixing the second coordinate at its
    # ceiling changes the optimum of the first coordinate to -0.25.
    matrix = np.array([[1.0, 1.0], [0.0, 1.0]])
    target = np.array([0.0, 2.0])
    problem = SimpleNamespace(variables=(SimpleNamespace(name="x"), SimpleNamespace(name="y")))
    best = SimpleNamespace(unit_vector=np.array([0.5, 0.75]))
    monkeypatch.setattr(sensitivity, "_linear_system", lambda *args: (matrix, target))
    monkeypatch.setattr(sensitivity, "physical_parameter_jacobian", lambda *args: np.eye(2))
    shifts = sensitivity._physical_shifts(problem, best)
    assert shifts == pytest.approx({"x": -0.25, "y": 0.25})
    np.testing.assert_array_equal(best.unit_vector, [0.5, 0.75])


def test_interior_and_unobservable_columns_preserve_the_minimum_norm_solution(monkeypatch):
    matrix = np.array([[2.0, 0.0], [0.0, 0.0]])
    problem = SimpleNamespace(variables=(SimpleNamespace(name="x"), SimpleNamespace(name="y")))
    best = SimpleNamespace(unit_vector=np.array([0.5, 1.0]))
    monkeypatch.setattr(sensitivity, "_linear_system", lambda *args: (matrix, np.array([0.25, 1.0])))
    monkeypatch.setattr(sensitivity, "physical_parameter_jacobian", lambda *args: np.eye(2))
    assert sensitivity._physical_shifts(problem, best) == pytest.approx({"x": 0.125, "y": 0.0})


def test_an_active_moving_roughness_cap_can_trigger_a_count_refit(monkeypatch):
    from tests.unit.fit.test_count_refinement import _problem

    problem = _problem()
    name = "backing.roughness_a"
    best = SimpleNamespace(parameters=(SimpleNamespace(name=name, value=4.0),), unit_vector=np.array([0.5]))
    report = SimpleNamespace(boundary_hits=(name,), covariance_evidence=None, parameter_members=None)
    reasons = ("parameter boundary hit",)
    monkeypatch.setattr(sensitivity, "roughness_dynamic_uppers", lambda *args: {name: 4.0})
    assert sensitivity.requires_count_recovery(problem, best, report, reasons)
    assert not sensitivity.requires_count_recovery(problem, best, report, (*reasons, "systematic residual"))
    best.parameters[0].value = 0.0
    assert not sensitivity.requires_count_recovery(problem, best, report, reasons)


def test_active_bound_does_not_revive_a_discarded_singular_direction():
    # The weak difference between y and z is below the information rank cutoff.
    matrix = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 1.0], [0.0, 3e-7, -3e-7]])
    unit = np.full(3, 0.5)
    target = np.array([2.0, 0.2, 0.02])
    step = sensitivity._normalized_step(matrix, target, unit)
    np.testing.assert_allclose(step, [0.5, 0.1, 0.1], atol=1e-10)


def test_failed_bounded_step_does_not_supply_a_sensitivity_estimate(monkeypatch):
    monkeypatch.setattr(sensitivity, "lsq_linear", lambda *args, **kwargs: SimpleNamespace(success=False))
    with pytest.raises(FloatingPointError, match="did not converge"):
        sensitivity._normalized_step(np.eye(1), np.ones(1), np.array([0.5]))


def test_near_zero_roughness_with_a_tiny_derivative_keeps_the_other_axis_free():
    matrix = np.array([[1.0, 3e-9], [0.0, 3e-8]])
    unit = np.array([0.33, 1e-9])
    step = sensitivity._normalized_step(matrix, np.array([5.0, -20.0]), unit)
    np.testing.assert_allclose(step, [0.67, -1e-9], atol=1e-14)
