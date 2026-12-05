"""Instrument zero limits and approximation notices do not reject sound layers."""

from types import SimpleNamespace

import pytest
from tests.unit.analysis.test_automatic_quality import _problem, _result

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.model.instrument import PhysicsDiagnostic


@pytest.mark.parametrize(
    "name", ("instrument.background", "instrument.relative_sigma", "instrument.footprint_spill_angle_deg")
)
def test_instrument_physical_zero_is_advisory(name):
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=1.0),)
    problem.config.confidence.boundary_fraction = 0.005
    result = _result(boundaries=(name,))
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=0.0),)
    decision = assess_automatic_quality(problem, result)
    assert decision.passed


def test_nevot_croce_applicability_is_advisory():
    notice = PhysicsDiagnostic("nevot_croce_applicability_exceeded", "thin layer", ())
    decision = assess_automatic_quality(_problem(("component.0.thickness_a",)), _result(diagnostics=(notice,)))
    assert decision.passed


def test_correlation_between_instrument_nuisances_is_advisory():
    names = ("instrument.scale", "instrument.footprint_spill_angle_deg")
    decision = assess_automatic_quality(_problem(names), _result(correlations=((*names, 0.99),)))
    assert decision.passed


@pytest.mark.parametrize("name", ("component.0.thickness_a", "component.0.density_scale", "component.0.roughness_a"))
def test_film_physical_boundary_still_blocks(name):
    decision = assess_automatic_quality(_problem((name,)), _result(boundaries=(name,)))
    assert not decision.passed


def test_unresolved_multiple_solutions_still_block_even_without_other_diagnostics():
    decision = assess_automatic_quality(
        _problem(("component.0.thickness_a",)), _result(evidence=("distinct_equivalent_clusters",))
    )
    assert not decision.passed


@pytest.mark.parametrize(
    "name", ("instrument.background", "instrument.relative_sigma", "instrument.footprint_spill_angle_deg")
)
def test_instrument_upper_limit_still_blocks(name):
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=1.0),)
    problem.config.confidence.boundary_fraction = 0.005
    result = _result(boundaries=(name,))
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=1.0),)
    assert not assess_automatic_quality(problem, result).passed


def test_identifiable_correlation_keeps_covariance_and_is_advisory():
    import numpy as np

    from xrr_fitter.model.inference import CovarianceEvidence

    names = ("component.0.density_scale", "instrument.angle_offset_deg")
    result = _result(correlations=((*names, 0.99),))
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        names, np.array([[1e-6, 0.99e-6], [0.99e-6, 1e-6]]), "robust_sandwich_iid", 2
    )
    assert assess_automatic_quality(_problem(names), result).passed


def test_measured_upper_limit_for_zero_roughness_is_retained_as_an_advisory():
    import numpy as np

    from xrr_fitter.model.analysis import ParameterProfile

    name = "backing.roughness_a"
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=20.0),)
    problem.config.confidence.boundary_fraction = 0.005
    result = _result(boundaries=(name,))
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=0.0),)
    result.uncertainty.profiles = (
        ParameterProfile(
            name,
            np.array([0.0, 3.0, 6.0]),
            np.array([0.1, 0.101, 0.2]),
            False,
            True,
            delta_total=1.2,
            objective_point_count=600,
            objective_threshold=0.102,
        ),
    )
    assert assess_automatic_quality(problem, result).passed


def test_roughness_uncertainty_crossing_physical_zero_requests_an_upper_limit_profile():
    import numpy as np

    from xrr_fitter.model.inference import CovarianceEvidence

    name = "backing.roughness_a"
    result = _result()
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=0.3),)
    result.uncertainty.covariance_evidence = CovarianceEvidence((name,), np.array([[4.0]]), "robust_sandwich_iid", 1)
    assert assess_automatic_quality(_problem((name,)), result).profile_names == (name,)
