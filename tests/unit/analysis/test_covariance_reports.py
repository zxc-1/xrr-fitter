"""Uncertainty-report contracts needed by ORSO covariance export."""

from __future__ import annotations

import warnings
from dataclasses import replace
from importlib import import_module

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.evaluation import encode_physical_vector, evaluate_model
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.analysis import ConfidenceClass
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting


def _joint_report(*, fixed: bool = False):
    joint = import_module("xrr_fitter.analysis.joint")
    if fixed:
        return joint.analyze_joint_ensemble(
            variable_names=("shared", "fixed"),
            candidate_ids=("E-0", "E-1", "E-2"),
            unit_vectors=np.asarray(((0.2, 0.5), (0.5, 0.5), (0.8, 0.5))),
            physical_values=np.asarray(((1.0, 7.0), (2.0, 7.0), (3.0, 7.0))),
            objectives=(1.0, 1.1, 1.2),
            valid=(True, True, True),
            diagnostics=((), (), ()),
            thresholds=FitConfig.fast(1701).confidence,
        )[0]
    return joint.analyze_joint_ensemble(
        variable_names=("shared",),
        candidate_ids=("E-0",),
        unit_vectors=np.asarray(((0.5,),)),
        physical_values=np.asarray(((1.0,),)),
        objectives=(1.0,),
        valid=(True,),
        diagnostics=((),),
        thresholds=FitConfig.fast(1701).confidence,
    )[0]


def _local_report():
    initial = compile_fit_problem(
        prepared_data(size=48),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        replace(FitConfig.fast(937), scale_prior_enabled=False),
    )
    targets = {"component.0.thickness_a", "component.0.density_scale"}
    settings = tuple(
        ParameterSetting(
            definition.name,
            definition.initial,
            definition.lower,
            definition.upper,
            freedom=ParameterFreedom.from_locked(definition.name not in targets),
        )
        for definition in initial.parameter_definitions
    )
    problem = compile_fit_problem(
        initial.data,
        initial.structure,
        initial.instrument,
        initial.config,
        settings,
    )
    unit = encode_physical_vector(problem, {})
    candidate = candidate_from_evaluation(
        problem,
        unit,
        evaluate_model(problem, unit),
        candidate_id="E-0",
        seed_index=0,
        stop_reason="test candidate",
        nfev=1,
    )
    report = import_module("xrr_fitter.analysis.report")
    return report.build_uncertainty_report(problem, (candidate,), profile_names=())


def test_joint_ensemble_marks_bootstrap_as_not_performed() -> None:
    assert _joint_report().bootstrap_performed is False


@pytest.mark.parametrize("invalid_value", (0.5, np.nan))
def test_joint_rejected_attempt_preserves_equivalent_basin_detection(invalid_value):
    joint = import_module("xrr_fitter.analysis.joint")
    vectors = np.array([[0.1], [0.100001], [0.9], [0.900001], [invalid_value]])

    report, confidence, evidence = joint.analyze_joint_ensemble(
        variable_names=("shared",),
        candidate_ids=tuple(f"E-{i}" for i in range(5)),
        unit_vectors=vectors,
        physical_values=vectors,
        objectives=(1.0, 1.0, 1.0, 1.0, np.inf),
        valid=(True, True, True, True, False),
        diagnostics=((),) * 5,
        thresholds=FitConfig.fast(1701).confidence,
    )

    assert report.candidate_id == "E-0"
    assert confidence is ConfidenceClass.MULTIPLE
    assert evidence == ("distinct_equivalent_clusters", "invalid_candidate_attempts:1")


def test_joint_rejected_attempt_uses_configured_cluster_distance():
    joint = import_module("xrr_fitter.analysis.joint")
    vectors = np.array([[0.1], [0.16], [0.22], [np.nan]])

    _report, confidence, evidence = joint.analyze_joint_ensemble(
        variable_names=("shared",),
        candidate_ids=tuple(f"E-{i}" for i in range(4)),
        unit_vectors=vectors,
        physical_values=vectors,
        objectives=(1.0, 1.0, 1.0, np.inf),
        valid=(True, True, True, False),
        diagnostics=((),) * 4,
        thresholds=replace(FitConfig.fast(1701).confidence, cluster_join_distance=0.07),
    )

    assert confidence is ConfidenceClass.CORRELATED
    assert "distinct_equivalent_clusters" not in evidence
    assert "invalid_candidate_attempts:1" in evidence


def test_joint_nonfinite_candidate_marked_valid_is_reported_without_hiding_valid_points():
    joint = import_module("xrr_fitter.analysis.joint")
    vectors = np.array([[0.1], [0.100001], [0.100002], [np.nan]])

    report, confidence, evidence = joint.analyze_joint_ensemble(
        variable_names=("shared",),
        candidate_ids=tuple(f"E-{i}" for i in range(4)),
        unit_vectors=vectors,
        physical_values=vectors,
        objectives=(1.0, 1.0, 1.0, 0.0),
        valid=(True,) * 4,
        diagnostics=((),) * 4,
        thresholds=FitConfig.fast(1701).confidence,
    )

    assert report.candidate_id == "E-0"
    assert confidence is ConfidenceClass.UNTRUSTED
    assert "invalid_candidate_evidence" in evidence
    assert "invalid_candidate_attempts:1" in evidence


def test_joint_report_leaves_prior_conflicts_empty() -> None:
    assert _joint_report().prior_conflicts == ()


def test_joint_singleton_does_not_claim_zero_parameter_uncertainty() -> None:
    report = _joint_report()

    assert report.parameter_sigma is None
    assert np.all(np.isnan(report.correlation_matrix))


def test_joint_ensemble_keeps_physical_spread_separate_from_statistical_sigma() -> None:
    report = _joint_report(fixed=True)

    assert report.parameter_sigma is None
    np.testing.assert_allclose(report.search_parameter_spread, (1.0, 0.0))
    assert np.all(np.isnan(report.correlation_matrix))


def test_joint_ensemble_handles_repeated_finite_extreme_physical_values() -> None:
    joint = import_module("xrr_fitter.analysis.joint")
    maximum = np.finfo(float).max

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        report, _confidence, _evidence = joint.analyze_joint_ensemble(
            variable_names=("shared",),
            candidate_ids=("E-0", "E-1", "E-2"),
            unit_vectors=np.asarray(((0.5,), (0.5,), (0.5,))),
            physical_values=np.full((3, 1), maximum),
            objectives=(1.0, 1.1, 1.2),
            valid=(True, True, True),
            diagnostics=((), (), ()),
            thresholds=FitConfig.fast(1701).confidence,
        )

    assert report.parameter_sigma is None
    np.testing.assert_array_equal(report.search_parameter_spread, (0.0,))
    assert np.all(np.isnan(report.correlation_matrix))
    assert not any(item.category is RuntimeWarning for item in caught)


def test_local_mismatched_curve_withholds_iid_covariance() -> None:
    report = _local_report()
    assert report.residual_autocorrelation
    assert report.parameter_sigma is None
    assert report.covariance_evidence.unavailable_reason == "residual_autocorrelation_requires_block_bootstrap"
    assert np.all(np.isnan(report.correlation_matrix))
