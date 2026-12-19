"""Aggregate eligibility of recovery metrics, from controlled results; these tests perform no fits."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.synthetic_recovery import build_corpus
from tests.support.synthetic_recovery_metrics import _MetricAccumulator
from tests.support.synthetic_recovery_model import _simple_metric

from xrr_fitter.model.analysis import ConfidenceClass, FitResult, UncertaintyReport
from xrr_fitter.model.fitting import FitCandidate
from xrr_fitter.model.parameters import ParameterDefinition, ParameterValue
from xrr_fitter.model.profile import ParameterProfile

SPILL = "instrument.footprint_spill_angle_deg"


def _released_footprint_case(truth: float | None = None):
    case = next(case for case in build_corpus() if case.expectation == "footprint_released")
    metric = next(metric for metric in case.metrics if metric.family == "footprint_angle")
    if truth is not None:
        metric = _simple_metric(metric.label, SPILL, truth, metric.family)
    return replace(case, metrics=(metric,)), metric.truth


def _closed_spill_result(value: float) -> FitResult:
    candidate = FitCandidate(
        candidate_id="E-0",
        seed_index=0,
        unit_vector=np.array([value / 90.0]),
        parameters=(ParameterValue(SPILL, value, 0.0, 90.0),),
        objective=1.5,
        valid=True,
        stop_reason="converged",
        nfev=12,
        qz_a_inv=np.array([0.1, 0.2, 0.3]),
        model_normalized=np.array([1.0, 0.1, 0.01]),
        log_residuals_decades=np.array([0.01, -0.01, 0.0]),
        residuals=np.array([0.01, -0.01, 0.0]),
        weighted_residuals=np.array([0.01, -0.01, 0.0]),
        expanded_stack=None,
        sld_depth_a=np.array([]),
        sld_profile_a2=np.array([], dtype=complex),
        diagnostics=(),
        ranking_objective=1.5,
    )
    profile = ParameterProfile(
        SPILL,
        np.array([0.5 * value, value, 1.5 * value]),
        np.array([2.0, 1.5, 2.0]),
        lower_closed=True,
        upper_closed=True,
    )
    uncertainty = UncertaintyReport(
        correlation_names=(SPILL,),
        correlation_matrix=np.ones((1, 1)),
        profiles=(profile,),
        bootstrap_intervals=(),
        bootstrap_failure_rate=0.0,
        boundary_hits=(),
        strong_correlations=(),
        systematic_residual=False,
        diagnostics=(),
    )
    return FitResult(
        parameter_definitions=(
            ParameterDefinition(SPILL, "Spill angle", "deg", "instrument", value, 0.0, 90.0, "linear", False),
        ),
        candidates=(candidate,),
        best_index=0,
        confidence=ConfidenceClass.CORRELATED,
        warnings=(),
        child_seeds=(101,),
        stage_summaries=(),
        region_labels=np.array([0, 0, 0]),
        region_weights=np.array([1.0, 1.0, 1.0]),
        uncertainty=uncertainty,
        classification_evidence=(),
    )


def _prepared(case) -> SimpleNamespace:
    return SimpleNamespace(r_floor=1e-7, two_theta_deg=2.0 * case.theta_deg, import_angle_offset_deg=0.0)


def test_a_resolved_spill_angle_in_the_geometric_domain_is_scored() -> None:
    case, truth = _released_footprint_case()
    accumulator = _MetricAccumulator()

    accumulator.add_case(case, _closed_spill_result(truth + 0.002), _prepared(case))

    assert accumulator.errors_by_family["footprint_angle"] == pytest.approx([0.002])
    assert accumulator.closed_included == 1


def test_a_spill_angle_below_the_angular_sampling_scale_stays_unscored() -> None:
    case, truth = _released_footprint_case(truth=1e-4)
    accumulator = _MetricAccumulator()

    accumulator.add_case(case, _closed_spill_result(truth), _prepared(case))

    assert accumulator.errors_by_family["footprint_angle"] == []
    assert accumulator.closed_included == 0
