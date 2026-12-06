"""A PASSED result reports an uncertainty for every published layer parameter.

Third holdout, dense short-range acquisition: the native oxide (truth 10 Å, truth-point
sigma 23 Å) passed at 13.4 Å with no reported uncertainty at all. A result is only
usable when each free layer parameter carries an interval the evidence supports.
"""

from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.analysis.test_automatic_quality import _problem, _result

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.model.analysis import ParameterProfile
from xrr_fitter.model.inference import CovarianceEvidence
from xrr_fitter.model.parameters import ParameterReference

OXIDE = "component.1.thickness_a"
REASON = "unresolved parameter uncertainty: " + OXIDE


def _oxide_case(value=13.4, sigma=None, profile=None, *, lower=2.0, upper=50.0):
    problem = _problem((OXIDE,))
    problem.parameter_definitions = (SimpleNamespace(name=OXIDE, lower=lower, upper=upper),)
    result = _result()
    result.best_candidate.parameters = (SimpleNamespace(name=OXIDE, value=value),)
    if sigma is not None:
        result.uncertainty.covariance_evidence = CovarianceEvidence(
            (OXIDE,), np.array([[sigma**2]]), "robust_sandwich_iid", 1
        )
    result.uncertainty.profiles = () if profile is None else (profile,)
    return problem, result


def _profile(values, costs, lower_closed=True, upper_closed=True, name=OXIDE):
    return ParameterProfile(
        name,
        np.array(values, dtype=float),
        np.array(costs, dtype=float),
        lower_closed,
        upper_closed,
        delta_total=1.2,
        objective_point_count=600,
        objective_threshold=0.102,
    )


def test_interior_covariance_interval_reports_the_layer_uncertainty():
    decision = assess_automatic_quality(*_oxide_case(sigma=1.0))

    assert decision.passed
    assert decision.profile_names == ()


@pytest.mark.parametrize("sigma", (None, 10.2), ids=("no-covariance", "interval-reaches-lower-bound"))
def test_layer_parameter_without_an_interior_interval_requests_its_profile(sigma):
    decision = assess_automatic_quality(*_oxide_case(sigma=sigma))

    assert not decision.passed
    assert not decision.search_upgrade
    assert decision.reasons == (REASON,)
    assert decision.profile_names == (OXIDE,)


@pytest.mark.parametrize(
    "profile, passed",
    (
        pytest.param(
            _profile([5.25, 7.25, 10.0, 13.4, 13.8, 19.0], [0.2, 0.101, 0.1001, 0.1, 0.1002, 0.2]),
            True,
            id="both-sides-measured",
        ),
        pytest.param(
            _profile([2.0, 7.25, 10.0, 13.4, 19.0], [0.1005, 0.101, 0.1001, 0.1, 0.2], lower_closed=False),
            False,
            id="support-reaches-declared-lower-bound",
        ),
        pytest.param(_profile([5.25, 7.25, 13.4, 19.0], [0.2, np.inf, 0.1, 0.2]), False, id="failed-probe-first"),
        pytest.param(
            _profile([5.25, 7.25, 13.4, 19.0], [0.2, 0.101, 0.1, 0.1015], upper_closed=False), False, id="open-upper"
        ),
        pytest.param(_profile([5.25, 7.25, 10.0, 11.0], [0.2, 0.101, 0.1, 0.2]), False, id="value-outside-support"),
    ),
)
def test_profile_must_close_the_support_by_measured_crossings(profile, passed):
    decision = assess_automatic_quality(*_oxide_case(sigma=10.2, profile=profile))

    assert decision.passed is passed
    assert decision.reasons == (() if passed else (REASON,))


def test_a_computed_profile_outranks_an_interior_normal_interval():
    """An open profile shows the likelihood is not the quadratic the covariance assumes."""
    open_profile = _profile([5.25, 7.25, 13.4, 19.0], [0.2, 0.101, 0.1, 0.1015], upper_closed=False)

    decision = assess_automatic_quality(*_oxide_case(sigma=1.0, profile=open_profile))

    assert not decision.passed
    assert decision.reasons == (REASON,)


def test_support_may_end_at_a_physical_zero_like_a_roughness():
    """Absorption cannot be negative, so a support reaching zero is reported, not open."""
    name = "component.0.sld_imag_a2"
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=1e-5),)
    result = _result()
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=1e-8),)
    result.uncertainty.profiles = (
        _profile([0.0, 1e-8, 1e-6, 2e-6], [0.1005, 0.1, 0.1012, 0.2], lower_closed=False, name=name),
    )

    assert assess_automatic_quality(problem, result).passed


def test_roughness_and_instrument_axes_keep_their_own_rules():
    names = ("component.0.roughness_a", "instrument.scale")
    problem = _problem(names)
    problem.parameter_definitions = tuple(SimpleNamespace(name=name, lower=0.0, upper=20.0) for name in names)
    result = _result()
    result.best_candidate.parameters = tuple(SimpleNamespace(name=name, value=5.0) for name in names)

    assert assess_automatic_quality(problem, result).passed


def test_joint_member_reads_its_owned_axis_from_the_joint_covariance():
    problem, result = _oxide_case()
    result.uncertainty.correlation_names = ("shared-oxide",)
    result.uncertainty.parameter_members = ((ParameterReference("left", OXIDE), ParameterReference("right", OXIDE)),)
    result.uncertainty.member_residuals = (SimpleNamespace(dataset_id="left"),)
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        ("shared-oxide",), np.array([[1.0]]), "robust_sandwich_iid", 1
    )

    assert assess_automatic_quality(problem, result).passed


def test_layer_profiles_only_fill_slots_the_other_evidence_leaves_free():
    """The profiles other reasons request stay first; an unreported layer takes a spare slot."""
    roughness = "component.0.roughness_a"
    problem, result = _oxide_case(sigma=10.2)
    problem.variables = (*problem.variables, SimpleNamespace(name=roughness))
    problem.parameter_definitions = (
        *problem.parameter_definitions,
        SimpleNamespace(name=roughness, lower=0.0, upper=20.0),
    )
    result.best_candidate.parameters = (*result.best_candidate.parameters, SimpleNamespace(name=roughness, value=20.0))
    result.uncertainty.boundary_hits = (roughness,)

    assert assess_automatic_quality(problem, result).profile_names == (roughness, OXIDE)
    assert assess_automatic_quality(problem, result, profile_limit=1).profile_names == (roughness,)


def test_matrix_withheld_beside_its_own_blocking_reason_requests_no_layer_profile():
    """The row stays in review whatever a layer profile shows, so the slots keep other evidence."""
    roughness = "component.0.roughness_a"
    problem, result = _oxide_case()
    problem.variables = (SimpleNamespace(name=roughness), *problem.variables)
    problem.parameter_definitions = (
        SimpleNamespace(name=roughness, lower=0.0, upper=20.0),
        *problem.parameter_definitions,
    )
    result.best_candidate.parameters = (SimpleNamespace(name=roughness, value=20.0), *result.best_candidate.parameters)
    result.uncertainty.boundary_hits = (roughness,)
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (roughness, OXIDE), None, "robust_sandwich_iid", 2, (), "boundary_solution"
    )

    decision = assess_automatic_quality(problem, result)

    assert decision.reasons == ("parameter boundary hit", REASON)
    assert decision.profile_names == (roughness,)
