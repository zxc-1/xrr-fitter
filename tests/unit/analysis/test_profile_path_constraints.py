"""A domain barrier is evidence against merging, never an analysis crash."""

import numpy as np
import pytest

from xrr_fitter.analysis import profile_paths
from xrr_fitter.analysis.profiles import profile_parameter
from xrr_fitter.evaluation import EvaluationConstraintError
from xrr_fitter.model.analysis import ParameterProfile


def test_profile_path_treats_infeasible_probes_as_recorded_barriers():
    def objective(unit):
        if 0.4 < unit[0] < 0.6:
            raise EvaluationConstraintError("test_disconnected_domain")
        return 0.0

    reasons = []
    merged = profile_paths.default_profile_path_merge(
        objective, np.array([0.2]), np.array([0.8]), 1.0, infeasible_reasons=reasons
    )
    assert merged is False
    assert "test_disconnected_domain" in reasons


def test_profile_path_does_not_convert_programming_errors_into_barriers():
    def objective(_unit):
        raise RuntimeError("implementation defect")

    with pytest.raises(RuntimeError, match="implementation defect"):
        profile_paths.default_profile_path_merge(objective, np.array([0.2]), np.array([0.8]), 1.0)


def test_already_feasible_straight_path_needs_no_nuisance_optimization(monkeypatch):
    calls = []
    original = profile_paths.minimize

    def counted(*args, **kwargs):
        calls.append(args[1])
        return original(*args, **kwargs)

    monkeypatch.setattr(profile_paths, "minimize", counted)

    def objective(unit):
        return float(np.sum((unit - 0.5) ** 2))

    assert profile_paths.default_profile_path_merge(objective, np.array([0.2, 0.3]), np.array([0.8, 0.7]), 0.2)
    assert calls == []


def test_reported_support_interval_does_not_join_disconnected_islands():
    profile = ParameterProfile(
        "roughness",
        np.arange(5.0),
        np.array([0.0, 0.1, 3.0, 0.05, 0.3]),
        False,
        True,
        delta_total=0.2,
        objective_threshold=0.2,
    )
    bounds = profile_paths.profile_support_interval(profile)
    assert bounds[0] == 0.0
    assert 1.0 < bounds[1] < 2.0
    assert not profile_paths.profile_covers_value(profile, 3.0)


def test_coverage_does_not_interpolate_through_an_unmeasured_slice():
    profile = ParameterProfile("width", np.arange(3.0), np.array([0.0, np.inf, 0.1]), False, False, delta_total=0.2)
    assert not profile_paths.profile_covers_value(profile, 1.0)
    assert not profile_paths.profile_covers_value(profile, 2.0, objective_delta=0.5)


def test_coverage_follows_saved_closure_when_profile_improves_on_center():
    profile = ParameterProfile(
        "width", np.arange(3.0), np.array([0.0, 0.3, 1.0]), False, True, delta_total=0.2, objective_threshold=0.4
    )
    assert profile_paths.profile_covers_value(profile, 1.0)
    assert not profile_paths.profile_covers_value(profile, 1.0, objective_delta=0.2)


@pytest.mark.parametrize("delta", [np.nan, np.inf, -1.0])
def test_invalid_delta_does_not_turn_the_entire_trace_into_support(delta):
    profile = ParameterProfile("width", np.arange(3.0), np.array([0.0, 0.3, 1.0]), False, True, delta_total=0.2)
    assert not profile_paths.profile_covers_value(profile, 2.0, objective_delta=delta)


def test_fixed_slice_refines_the_recorded_level_even_if_the_nuisance_improves():
    def solve(point, index, fixed):
        point[1] = 0.0
        return point, True

    profile = profile_parameter(
        lambda point: (point[0] - 0.5) ** 2 + point[1] ** 2,
        np.array([0.5, 0.2]),
        parameter_index=0,
        steps=11,
        objective_delta=0.01,
        coordinate_solver=solve,
    )
    assert profile.objective_threshold == pytest.approx(0.05)
    for crossing in (0.5 - np.sqrt(0.05), 0.5 + np.sqrt(0.05)):
        inside = profile.values[profile.objectives <= profile.objective_threshold]
        outside = profile.values[profile.objectives > profile.objective_threshold]
        assert min(abs(inside - crossing)) <= 0.1 / 128
        assert min(abs(outside - crossing)) <= 0.1 / 128


@pytest.mark.parametrize("center", [0.18, 0.82])
def test_fixed_slice_resolves_steep_loss_on_both_sides_of_a_shallow_minimum(center):
    # A profiled nuisance can absorb a change until it hits its own bound.
    # Outside that plateau the exact square-root loss grows linearly.
    def objective(point):
        return 1.0 + ((point[0] - point[1]) / 0.004) ** 2

    def solve(point, index, fixed):
        point[1] = np.clip(fixed, center - 0.037, center + 0.037)
        return point, True

    profile = profile_parameter(
        objective,
        np.array([center, center]),
        parameter_index=0,
        steps=11,
        objective_delta=1.0,
        coordinate_solver=solve,
    )

    assert profile.lower_closed and profile.upper_closed
    assert profile_paths.profile_support_interval(profile) == pytest.approx((center - 0.041, center + 0.041), abs=0.001)
    assert profile.objective_threshold == 2.0
    assert profile.confidence_level is None


def test_fixed_slice_refinement_cannot_close_across_a_failed_probe():
    def solve(point, index, fixed):
        if 0.412 < fixed < 0.413:
            return None
        return point, True

    profile = profile_parameter(
        lambda point: (point[0] - 0.4) ** 2,
        np.array([0.4, 0.5]),
        parameter_index=0,
        steps=11,
        objective_delta=0.017**2,
        coordinate_solver=solve,
    )
    assert profile.lower_closed
    assert not profile.upper_closed
    assert profile_paths.profile_support_interval(profile)[1] < 0.412
