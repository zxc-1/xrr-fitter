"""Formal intervals require explicit calibration, independent of work limits."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.analysis.covariance_cases import scale_candidate, scale_problem

from xrr_fitter.analysis.bootstrap import bootstrap_local
from xrr_fitter.analysis.covariance import problem_covariance
from xrr_fitter.analysis.profile_calibration import problem_profile_options
from xrr_fitter.analysis.profiles import build_problem_profile, profile_covers_value
from xrr_fitter.model.analysis import BootstrapResult, ResidualEvidence
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import PhysicsDiagnostic


@pytest.mark.parametrize(
    ("count", "kind", "confidence", "reason"),
    [
        (8, "exploratory_bootstrap", None, "insufficient_successful_samples"),
        (199, "exploratory_bootstrap", None, "insufficient_successful_samples"),
        (200, "percentile_bootstrap", 0.95, None),
    ],
)
def test_percentile_confidence_requires_two_hundred_successful_fits(count, kind, confidence, reason) -> None:
    result = bootstrap_local(lambda rng, _index: rng.normal(size=1), ("scale",), sample_count=count, child_seed=17)
    assert bool(result.intervals) is (count >= 200)
    assert result.confidence_level == confidence
    assert result.successful_samples == count
    assert result.attempted_count == count
    assert result.method == "custom_resampling"
    assert result.interval_kind == kind
    assert result.unavailable_reason == reason


def test_bootstrap_gate_counts_successes_and_preserves_failed_replicate_indices() -> None:
    result = bootstrap_local(
        lambda _rng, index: None if index == 73 else np.array([float(index)]),
        ("scale",),
        sample_count=200,
        child_seed=17,
    )
    assert result.intervals == ()
    assert result.successful_samples == 199
    assert result.attempted_count == 200
    assert result.failure_reasons == ((73, "fit_failed"),)
    assert result.failure_rate == 1 / 200


def test_bootstrap_evidence_rejects_an_empty_parameter_axis() -> None:
    with pytest.raises(ValueError, match="parameter names"):
        BootstrapResult((), np.empty((8, 0)), (), 0.0, 8, unavailable_reason="insufficient_successful_samples")


def test_profile_grid_uses_its_own_configuration() -> None:
    config = FitConfig.fast(17)
    assert hasattr(config, "profile_steps"), "profile resolution must not borrow bootstrap_samples"
    problem = scale_problem()
    profile_config = replace(problem.config, profile_steps=17)
    profiles = []
    for count in (8, 200):
        local = replace(
            problem, config=replace(profile_config, budget=replace(profile_config.budget, bootstrap_samples=count))
        )
        profiles.append(build_problem_profile(local, scale_candidate(local).unit_vector, "instrument.scale"))
    np.testing.assert_array_equal(profiles[0].values, profiles[1].values)
    np.testing.assert_array_equal(profiles[0].objectives, profiles[1].objectives)


@pytest.mark.parametrize("steps", [True, 4, 5.5])
def test_profile_steps_reject_invalid_resolution(steps) -> None:
    with pytest.raises(ValueError, match="profile_steps"):
        replace(FitConfig.fast(17), profile_steps=steps)


def test_robust_profile_is_support_without_a_confidence_level() -> None:
    problem = scale_problem()
    profile = build_problem_profile(problem, scale_candidate(problem).unit_vector, "instrument.scale")
    assert profile.interval_kind == "loss_support"
    assert profile.confidence_level is None
    assert profile.method == "objective_tolerance"
    assert profile.delta_total > 0


@pytest.mark.parametrize("mode", ["gaussian", "poisson"])
def test_regular_likelihood_profile_uses_total_chi_square_threshold(mode) -> None:
    problem = scale_problem(mode)
    candidate = scale_candidate(problem)
    if mode == "poisson":
        normalization = 1e7
        counts = np.random.default_rng(17).poisson(normalization * candidate.model_normalized)
        problem = replace(
            problem,
            data=replace(
                problem.data,
                normalization=normalization,
                intensity_raw=counts,
                intensity_normalized=counts / normalization,
            ),
        )
    profile = build_problem_profile(problem, candidate.unit_vector, "instrument.scale")
    assert hasattr(profile, "delta_total"), "profile must preserve its total-objective threshold"
    assert profile.delta_total == pytest.approx(3.841458820694124)
    assert profile.interval_kind == "likelihood_ratio"
    assert profile.confidence_level == 0.95
    assert profile.objective_point_count == problem.objective_point_count
    assert profile.objective_delta == pytest.approx(profile.delta_total / problem.objective_point_count)


def test_partial_covariance_does_not_certify_the_excluded_profile_axis() -> None:
    from xrr_fitter.analysis.profiles import build_problem_profiles
    from xrr_fitter.fit.problem import with_parameter_freedom
    from xrr_fitter.model.inference import CovarianceEvidence

    scale = "instrument.scale"
    background = "instrument.background"
    problem = with_parameter_freedom(scale_problem("gaussian"), (background,), {background: 0.0}, locked=False)
    unit = scale_candidate(problem).unit_vector
    names = tuple(axis.name for axis in problem.variables)
    matrix = np.full((2, 2), np.nan)
    matrix[names.index(scale), names.index(scale)] = 1e-4
    evidence = CovarianceEvidence(names, matrix, "gaussian_known_sigma", 1, (background,))
    residual = ResidualEvidence(None, True, False, False, problem.objective_point_count)
    options = problem_profile_options(problem, unit, residual_evidence=residual, covariance_evidence=evidence)
    first, second = build_problem_profiles(problem, unit, (scale, background), interval_options=options)

    assert (first.interval_kind, first.confidence_level) == ("likelihood_ratio", 0.95)
    assert (second.interval_kind, second.confidence_level) == ("loss_support", None)
    assert second.unavailable_reason == "profile_axis_unidentifiable"
    assert second.method == "objective_tolerance"
    assert second.support_interval is not None


@pytest.mark.parametrize("center", (0.0, 1.0))
def test_open_likelihood_trace_does_not_publish_a_two_sided_level(center):
    from xrr_fitter.analysis.profiles import profile_parameter

    profile = profile_parameter(
        lambda unit: float((unit[0] - center) ** 2),
        np.array([center]),
        parameter_index=0,
        objective_delta=0.04,
        interval_options={
            "interval_kind": "likelihood_ratio",
            "confidence_level": 0.95,
            "method": "chi_square_1df_asymptotic",
        },
    )
    assert profile.confidence_level is None
    assert profile.interval_kind == "loss_support"
    assert profile.unavailable_reason == "open_profile_support"
    assert profile.objective_threshold == pytest.approx(0.04)
    assert profile.support_interval is not None


def test_two_supported_basins_are_not_one_formal_interval():
    from xrr_fitter.analysis.profiles import profile_parameter

    profile = profile_parameter(
        lambda unit: float(min((unit[0] - 0.25) ** 2, (unit[0] - 0.75) ** 2)),
        np.array([0.25]),
        parameter_index=0,
        objective_delta=0.01,
        interval_options={
            "interval_kind": "likelihood_ratio",
            "confidence_level": 0.95,
            "method": "chi_square_1df_asymptotic",
        },
    )
    assert profile.lower_closed and profile.upper_closed
    assert profile.confidence_level is None
    assert profile.unavailable_reason == "disjoint_profile_support"
    assert profile.support_interval == pytest.approx((0.15, 0.35))


def test_profile_support_uses_the_recorded_threshold_for_coverage() -> None:
    from xrr_fitter.model.analysis import ParameterProfile

    probe = ParameterProfile("probe", np.array([0.0, 0.5, 1.0]), np.array([0.0, 0.5, 1.0]), True, True, delta_total=0.6)
    assert profile_covers_value(probe, 0.5)


def test_profile_publishes_actual_closure_threshold_not_a_sampled_minimum_estimate() -> None:
    from xrr_fitter.analysis.profiles import profile_parameter

    profile = profile_parameter(
        lambda unit: float((unit[0] - 0.3) ** 2),
        np.array([0.5]),
        parameter_index=0,
        objective_delta=0.01,
        steps=11,
    )

    assert profile.objective_threshold == pytest.approx(0.05)
    assert profile.objective_threshold > float(np.min(profile.objectives)) + profile.objective_delta


@pytest.mark.parametrize("reason", ["prior", "boundary", "diagnostics"])
def test_nonregular_likelihood_profile_withholds_formal_confidence(reason) -> None:
    problem = scale_problem("gaussian")
    candidate = scale_candidate(problem)
    if reason == "prior":
        problem = replace(problem, scale_prior_center=0.5, scale_prior_reason=None)
    elif reason == "boundary":
        candidate = scale_candidate(
            problem, scale=problem.parameter_definitions[problem.variables[0].parameter_index].lower
        )
    else:
        observed = candidate.model_normalized + 0.02 * 4 * np.sin(np.linspace(0, 5 * np.pi, 80))
        problem = replace(problem, data=replace(problem.data, intensity_raw=observed, intensity_normalized=observed))
    profile = build_problem_profile(problem, candidate.unit_vector, "instrument.scale")
    assert profile.confidence_level is None
    assert profile.interval_kind == "loss_support"
    assert profile.unavailable_reason


def test_low_count_poisson_requires_calibration_before_claiming_likelihood_coverage() -> None:
    problem = scale_problem("poisson")
    profile = build_problem_profile(problem, scale_candidate(problem).unit_vector, "instrument.scale")
    assert profile.interval_kind == "loss_support"
    assert profile.confidence_level is None
    assert profile.unavailable_reason == "poisson_diagnostic_calibration_required"


@pytest.mark.parametrize("mode", ["gaussian", "poisson"])
def test_nevot_advisory_preserves_otherwise_calibrated_likelihood_profile(mode) -> None:
    problem = scale_problem(mode)
    candidate = scale_candidate(problem)
    advisory = PhysicsDiagnostic("nevot_croce_applicability_exceeded", "rough interface")
    residual = ResidualEvidence(None, True, False, False, problem.objective_point_count, (advisory,))
    covariance = problem_covariance(problem, candidate.unit_vector, (residual,))

    options = problem_profile_options(
        problem, candidate.unit_vector, residual_evidence=residual, covariance_evidence=covariance
    )

    assert options["interval_options"]["interval_kind"] == "likelihood_ratio"
    assert options["interval_options"]["confidence_level"] == 0.95
    assert options["interval_options"]["unavailable_reason"] is None
    assert options["objective_delta"] * problem.objective_point_count == pytest.approx(3.841458820694124)
    assert residual.diagnostics == (advisory,)


@pytest.mark.parametrize("failure", ["systematic", "autocorrelation", "physical", "unknown"])
def test_nevot_advisory_does_not_hide_blocking_profile_evidence(failure) -> None:
    problem = scale_problem("gaussian")
    candidate = scale_candidate(problem)
    diagnostics = (PhysicsDiagnostic("nevot_croce_applicability_exceeded", "rough interface"),)
    if failure in {"physical", "unknown"}:
        code = "resolution_quadrature_not_converged" if failure == "physical" else "new_physics_failure"
        diagnostics += (PhysicsDiagnostic(code, "cannot certify model evaluation"),)
    residual = ResidualEvidence(
        None, True, failure == "systematic", failure == "autocorrelation", problem.objective_point_count, diagnostics
    )
    covariance = problem_covariance(problem, candidate.unit_vector, (residual,))

    options = problem_profile_options(
        problem, candidate.unit_vector, residual_evidence=residual, covariance_evidence=covariance
    )

    assert options["interval_options"]["interval_kind"] == "loss_support"
    assert options["interval_options"]["confidence_level"] is None
    assert options["interval_options"]["unavailable_reason"] == "residual_diagnostics_failed"
    assert options["objective_delta"] is None
