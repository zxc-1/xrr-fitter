"""Physical spill support, unclosed scans and member-specific masks."""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.analysis.test_background_boundaries import _single_report, _weak_footprint

from xrr_fitter.evaluation import encode_physical_vector, evaluate_model
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.model.parameters import ParameterReference, SharingRule


def test_automatic_weak_spill_requests_remaining_profile_slot_without_blocking():
    from types import SimpleNamespace

    from xrr_fitter.analysis.automatic import assess_automatic_quality

    problem = _weak_footprint()
    unit = encode_physical_vector(problem, {})
    candidate = candidate_from_evaluation(problem, unit, evaluate_model(problem, unit), "E-0", 0, "converged", 1)
    result = SimpleNamespace(best_candidate=candidate, uncertainty=_single_report(problem), classification_evidence=())
    decision = assess_automatic_quality(problem, result)
    assert decision.passed
    assert decision.profile_names == ("instrument.footprint_spill_angle_deg",)
    assert not assess_automatic_quality(problem, result, profile_limit=0).profile_names


@pytest.mark.parametrize("joint", [False, True])
def test_spill_support_resolves_the_first_illuminated_angle_inside_the_full_domain(joint):
    from xrr_fitter.analysis.profile_paths import profile_support_interval
    from xrr_fitter.analysis.profiles import build_problem_profile
    from xrr_fitter.services.fitting import _joint_profiles

    member = _weak_footprint()
    unit = encode_physical_vector(member, {})
    name = "instrument.footprint_spill_angle_deg"
    if joint:
        rule = SharingRule("beam", tuple(ParameterReference(key, name) for key in ("a", "b")))
        problem = compile_joint_problem(("a", "b"), (member, member), (rule,))
        (profile,) = _joint_profiles(problem, unit, names=("beam",))
    else:
        profile = build_problem_profile(member, unit, name)
    low, high = profile_support_interval(profile)
    assert low == 0.0
    assert profile.upper_closed and not profile.lower_closed
    assert profile.interval_kind == "loss_support" and profile.confidence_level is None
    assert profile.values[-1] == 90.0
    # With no nuisance coordinates, a dense independent root brackets the actual threshold.
    inside, outside = 0.005001, 0.02
    for _ in range(32):
        mid = (inside + outside) / 2
        if evaluate_model(member, np.array([mid / 90])).objective <= profile.objective_threshold:
            inside = mid
        else:
            outside = mid
    assert high == pytest.approx(inside, rel=0.01)


@pytest.mark.parametrize("excluded", [0, 2, 6])
def test_zero_spill_limit_follows_the_first_retained_sample(excluded):
    from xrr_fitter.analysis.profile_paths import profile_support_interval
    from xrr_fitter.analysis.profiles import build_problem_profile

    base = _weak_footprint()
    mask = base.data.fit_mask.copy()
    mask[:excluded] = False
    data = replace(base.data, fit_mask=mask)
    problem = replace(base, data=data, objective_point_count=int(mask.sum()), weights=base.weights * mask)
    profile = build_problem_profile(problem, np.zeros(1), "instrument.footprint_spill_angle_deg")
    first = data.two_theta_deg[excluded] / 2
    low, high = profile_support_interval(profile)
    assert low == 0.0
    assert first <= high < data.two_theta_deg[excluded + 1] / 2
    assert np.any(np.isclose(profile.values, first, atol=1e-14, rtol=0.0))
    assert len(profile.values) <= problem.config.profile_steps + 3


@pytest.mark.parametrize("center", [0.0, 0.2])
def test_spill_limit_requires_a_converged_crossing_even_with_feasible_starts(monkeypatch, center):
    from types import SimpleNamespace

    from xrr_fitter.analysis import profiles
    from xrr_fitter.analysis.profile_paths import profile_support_interval

    def limited(_fun, start, **_kwargs):
        return SimpleNamespace(success=False, status=0, x=start)

    monkeypatch.setattr(profiles, "least_squares", limited)
    profile = profiles.profile_parameter(
        lambda x: (x[0] - center) ** 2 + x[1] ** 2,
        np.array([center, 0.0]),
        parameter_index=0,
        objective_delta=0.001,
        angular_sampling=(0.01, 0.005),
        steps=11,
        residual=lambda x: x - np.array([center, 0.0]),
        residual_jacobian=lambda x: np.eye(2),
    )
    assert profile.interval_kind == "unavailable"
    assert profile.unavailable_reason == "spill_support_not_bracketed"
    assert not profile.upper_closed
    assert np.any(np.isinf(profile.objectives))
    assert np.isfinite(profile.objectives[profile.values == center]).all()
    assert profile_support_interval(profile) is None


def test_resolved_spill_excludes_the_flat_range():
    from xrr_fitter.analysis import profile_paths

    p = _weak_footprint()
    unit = np.array([0.2 / 90])
    model = evaluate_model(p, unit).model_normalized
    p = replace(p, data=replace(p.data, intensity_normalized=model, intensity_raw=model * p.data.normalization))
    assert profile_paths.flat_spill_support(p, unit) is None


def test_spill_support_without_a_solver_slot_only_claims_the_verified_flat_region():
    from xrr_fitter.analysis import profile_paths

    p = _weak_footprint()
    unit = encode_physical_vector(p, {})
    support = profile_paths.flat_spill_support(p, unit)
    first = 0.5 * p.data.two_theta_deg[p.data.fit_mask][0]
    assert profile_paths.profile_support_interval(support) == (0.0, first)
    assert support.method == "flat_footprint_at_fixed_parameters"
    assert not support.upper_closed and not support.lower_closed
    assert support.confidence_level is None
    for angle, loss in zip(support.values, support.objectives, strict=True):
        assert loss == pytest.approx(evaluate_model(p, np.array([angle / 90])).objective)


def test_joint_spill_grid_uses_the_earliest_angle_of_direct_owners_only():
    from xrr_fitter.services.fitting import _joint_profiles

    member = _weak_footprint()
    mask = member.data.fit_mask.copy()
    mask[:3] = False
    later = replace(
        member,
        data=replace(member.data, fit_mask=mask),
        objective_point_count=int(mask.sum()),
        weights=member.weights * mask,
    )
    name = "instrument.footprint_spill_angle_deg"
    rule = SharingRule("beam", tuple(ParameterReference(key, name) for key in ("a", "b")))
    p = compile_joint_problem(("a", "b", "c"), (later, later, member), (rule,))
    (profile,) = _joint_profiles(p, np.zeros(len(p.global_variables)), names=("beam",))
    assert np.any(np.isclose(profile.values, later.data.two_theta_deg[3] / 2))
    assert not np.any(np.isclose(profile.values, member.data.two_theta_deg[0] / 2))


def test_spill_crossing_cannot_reuse_the_start_when_the_solver_returns_an_infeasible_model(monkeypatch):
    from types import SimpleNamespace

    from xrr_fitter.analysis import profiles
    from xrr_fitter.analysis.profile_paths import profile_support_interval

    def infeasible(_fun, start, **_kwargs):
        return SimpleNamespace(success=True, status=1, x=np.ones_like(start))

    monkeypatch.setattr(profiles, "least_squares", infeasible)
    profile = profiles.profile_parameter(
        lambda x: np.inf if x[1] == 1.0 else x[0] ** 2 + x[1] ** 2,
        np.zeros(2),
        parameter_index=0,
        objective_delta=0.001,
        angular_sampling=(0.01, 0.005),
        steps=11,
        residual=lambda x: x,
        residual_jacobian=lambda _x: np.eye(2),
    )
    assert not profile.upper_closed
    assert profile.unavailable_reason == "spill_support_not_bracketed"
    assert profile_support_interval(profile) is None
