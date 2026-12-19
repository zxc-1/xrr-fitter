"""Boundary evidence follows the resolved constant background in robust-log fits."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.analysis.boundaries import problem_boundary_hits
from xrr_fitter.analysis.report import build_uncertainty_report
from xrr_fitter.evaluation import encode_physical_vector, evaluate_model
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.joint_evaluation import evaluate_joint_vector
from xrr_fitter.fit.joint_pipeline import _project_candidate, _summary
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.joint_solvers import SolvedJoint
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.fitting import FitConfig, FitSearchResult
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    ParameterFreedom,
    ParameterReference,
    ParameterSetting,
    SharingRule,
)
from xrr_fitter.services.fitting import _analyze_joint_searches

BACKGROUND = "instrument.background"
RESOLVED = 2e-7
UPPER = 0.1


def _background_settings(problem, value, lower):
    return tuple(
        ParameterSetting(item.name, value, lower, UPPER)
        if item.name == BACKGROUND
        else ParameterSetting(item.name, item.initial, item.lower, item.upper, freedom=ParameterFreedom.FIXED)
        for item in problem.parameter_definitions
    )


def _background_problem(value, *, lower=0.0, floor=1e-8, mode="robust_log", seed=17):
    angles = np.linspace(0.1, 5.2, 120)
    data = replace(prepared_data(size=angles.size, two_theta_deg=angles), r_floor=floor)
    config = replace(FitConfig.fast(seed), scale_prior_enabled=False)
    structure, instrument = simple_structure(), InstrumentSpec(footprint_mode="none")
    initial = compile_fit_problem(data, structure, instrument, config)
    settings = _background_settings(initial, value, lower)
    problem = compile_fit_problem(data, structure, instrument, config, settings)
    unit = encode_physical_vector(problem, {})
    prediction = evaluate_model(problem, unit).model_normalized
    data = _observed_data(data, prediction, mode, seed)
    return compile_fit_problem(data, structure, instrument, replace(config, noise_model=mode), settings)


def _observed_data(data, prediction, mode, seed):
    rng = np.random.default_rng(seed)
    normalization = 1e8
    sigma = np.full(prediction.size, 1e-8)
    if mode == "poisson":
        raw = rng.poisson(prediction * normalization)
        observed = raw / normalization
    elif mode == "gaussian":
        observed = prediction + rng.normal(0.0, sigma)
        raw = observed * normalization
    else:
        observed = (prediction + data.r_floor) * 10 ** rng.normal(0.0, 0.04, prediction.size) - data.r_floor
        raw = observed * normalization
    return replace(
        data,
        intensity_normalized=observed,
        intensity_raw=raw,
        intensity_sigma_normalized=sigma,
        intensity_sigma_raw=sigma * normalization,
        normalization=normalization,
    )


def _single_report(problem):
    unit = encode_physical_vector(problem, {})
    candidate = candidate_from_evaluation(problem, unit, evaluate_model(problem, unit), "E-0", 0, "converged", 1)
    report = build_uncertainty_report(problem, (candidate,))
    np.testing.assert_array_equal(candidate.unit_vector, unit)
    return report


def test_resolved_robust_log_background_reports_covariance() -> None:
    problem = _background_problem(RESOLVED)
    assert encode_physical_vector(problem, {})[0] < problem.config.confidence.boundary_fraction
    report = _single_report(problem)
    assert report.systematic_residual is False
    assert report.residual_autocorrelation is False
    assert report.boundary_hits == ()
    assert report.covariance is not None


@pytest.mark.parametrize(
    ("value", "lower"),
    [(0.0, 0.0), (1e-12, 0.0), (UPPER, 0.0), (1.1e-7, 1e-7)],
    ids=("exact-zero", "below-floor", "exact-upper", "explicit-positive-lower"),
)
def test_robust_log_background_reports_true_boundary(value, lower) -> None:
    report = _single_report(_background_problem(value, lower=lower))
    assert report.boundary_hits == (BACKGROUND,)
    reason = "no_identifiable_parameters" if lower == 0.0 and value < UPPER else "boundary_solution"
    assert report.covariance_evidence.unavailable_reason == reason


@pytest.mark.parametrize("mode", ("gaussian", "poisson"))
def test_count_and_linear_noise_resolve_background_above_their_noise_floor(mode) -> None:
    report = _single_report(_background_problem(RESOLVED, mode=mode))
    assert report.boundary_hits == ()
    assert report.covariance is not None


def _joint_report(problem, unit):
    evaluation = evaluate_joint_vector(problem, unit)
    assert evaluation.valid
    projected = _project_candidate(problem, SolvedJoint(unit, evaluation, "converged", 1), "E-0", 0)
    summary = _summary("E", (projected,))
    searches = tuple(
        FitSearchResult(
            member.parameter_definitions, (candidate,), 0, (), (17,), (summary,), member.region_labels, member.weights
        )
        for member, candidate in zip(problem.problems, projected, strict=True)
    )
    report = _analyze_joint_searches(problem, searches, ((), ()))[0].uncertainty
    np.testing.assert_array_equal(projected[0].unit_vector, evaluation.local_unit_vectors[0])
    return report


@pytest.mark.parametrize(
    ("right_mode", "right_floor", "expected_hits"),
    [
        ("robust_log", 1e-9, ()),
        ("robust_log", 1e-4, ("common-offset",)),
        ("gaussian", 1e-9, ()),
    ],
    ids=("resolved-in-both", "unresolved-in-one", "mixed-noise"),
)
def test_shared_background_uses_all_owning_datasets(right_mode, right_floor, expected_hits) -> None:
    left, right = (ParameterReference(dataset, BACKGROUND) for dataset in ("left", "right"))
    members = (
        _background_problem(RESOLVED),
        _background_problem(RESOLVED, floor=right_floor, mode=right_mode, seed=18),
    )
    problem = compile_joint_problem(("left", "right"), members, (SharingRule("common-offset", (left, right)),))
    report = _joint_report(problem, np.array([RESOLVED / UPPER]))
    assert report.boundary_hits == expected_hits
    # The shared background is measured by the first member even if the second
    # member cannot resolve it against its own floor.
    assert report.covariance_evidence.unavailable_reason is None
    assert report.covariance is not None


def test_joint_local_background_uses_its_own_noise_model() -> None:
    members = (_background_problem(RESOLVED), _background_problem(0.01, mode="gaussian", seed=18))
    problem = compile_joint_problem(("left", "right"), members, ())
    report = _joint_report(problem, np.array([RESOLVED / UPPER, 0.01 / UPPER]))
    assert report.boundary_hits == ()
    assert report.covariance is not None


def test_cross_constraint_target_is_not_a_joint_boundary_axis() -> None:
    left, right = (ParameterReference(dataset, BACKGROUND) for dataset in ("left", "right"))
    members = (_background_problem(RESOLVED), _background_problem(RESOLVED, floor=1e-4, seed=18))
    constraint = ConstraintRule(right, ConstraintNode("ref", reference=left))
    problem = compile_joint_problem(("left", "right"), members, (), (constraint,))
    report = _joint_report(problem, np.array([RESOLVED / UPPER]))
    assert report.boundary_hits == ()
    assert report.covariance is not None


def _footprint_problem(value, seed=17):
    name = "instrument.footprint_spill_angle_deg"
    data = prepared_data(size=120, two_theta_deg=np.linspace(0.01, 6.0, 120))
    data = replace(
        data,
        intensity_sigma_normalized=np.full(120, 1e-8),
        intensity_sigma_raw=np.full(120, 1e-8 * data.normalization),
    )
    config = replace(FitConfig.fast(seed), noise_model="gaussian", scale_prior_enabled=False)
    initial = compile_fit_problem(data, simple_structure(), InstrumentSpec(), config)
    settings = tuple(
        ParameterSetting(item.name, value, 0.0, 90.0)
        if item.name == name
        else ParameterSetting(item.name, item.initial, item.lower, item.upper, freedom=ParameterFreedom.FIXED)
        for item in initial.parameter_definitions
    )
    problem = compile_fit_problem(data, initial.structure, initial.instrument, config, settings)
    prediction = evaluate_model(problem, encode_physical_vector(problem, {})).model_normalized
    observed = _observed_data(data, prediction, "gaussian", seed)
    return compile_fit_problem(observed, problem.structure, problem.instrument, config, settings)


def test_resolved_footprint_keeps_local_and_shared_covariance():
    name = "instrument.footprint_spill_angle_deg"
    members = (_footprint_problem(0.2), _footprint_problem(0.2, seed=18))
    report = _single_report(members[0])
    assert report.boundary_hits == ()
    assert report.covariance is not None
    shared = SharingRule("common-spill", tuple(ParameterReference(dataset, name) for dataset in ("left", "right")))
    problem = compile_joint_problem(("left", "right"), members, (shared,))
    joint = _joint_report(problem, encode_physical_vector(members[0], {}))
    assert joint.boundary_hits == ()
    assert joint.covariance is not None


def _weak_footprint():
    p = _footprint_problem(0.005001)
    model = evaluate_model(p, encode_physical_vector(p, {})).model_normalized
    observed = model * np.exp(np.random.default_rng(42).normal(0, 0.02, model.size))
    data = replace(
        p.data,
        intensity_normalized=observed,
        intensity_raw=observed * p.data.normalization,
        intensity_sigma_normalized=None,
        intensity_sigma_raw=None,
    )
    return replace(p, data=data, config=replace(p.config, noise_model="robust_log"))


def test_footprint_can_have_a_local_slope_without_distinguishing_zero():
    p = _weak_footprint()
    u = encode_physical_vector(p, {})
    fit = evaluate_model(p, u)
    zero = evaluate_model(p, np.zeros_like(u))
    assert np.count_nonzero(fit.model_normalized != zero.model_normalized) == 1
    assert abs(fit.objective - zero.objective) < 0.02 * fit.objective
    report = _single_report(p)
    assert report.boundary_hits == ()
    assert report.covariance_evidence.unidentifiable_names == ("instrument.footprint_spill_angle_deg",)
    assert report.covariance is None


@pytest.mark.parametrize("resolved", [False, True])
def test_shared_spill_uses_joint_zero_support_and_owner_mapping(resolved):
    name = "instrument.footprint_spill_angle_deg"
    members = (_weak_footprint(), _footprint_problem(0.005001) if resolved else _weak_footprint())
    shared = SharingRule("beam", tuple(ParameterReference(dataset, name) for dataset in ("left", "right")))
    problem = compile_joint_problem(("left", "right"), members, (shared,))
    report = _joint_report(problem, encode_physical_vector(members[0], {}))
    assert report.covariance_evidence.unidentifiable_names == (() if resolved else ("beam",))
    assert (report.covariance is not None) == resolved


@pytest.mark.parametrize("value", (0.0, 90.0))
def test_physical_footprint_endpoints_remain_boundary_evidence(value):
    problem = _footprint_problem(value)
    assert problem_boundary_hits(problem, encode_physical_vector(problem, {})) == (
        "instrument.footprint_spill_angle_deg",
    )
