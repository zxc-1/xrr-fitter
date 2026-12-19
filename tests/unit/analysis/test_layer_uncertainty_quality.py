"""A PASSED result reports an uncertainty for every published layer parameter.

Third holdout, dense short-range acquisition: the native oxide (truth 10 Å, truth-point
sigma 23 Å) passed at 13.4 Å with no reported uncertainty at all. A result is only
usable when each free layer parameter carries an interval the evidence supports.
"""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.analysis.covariance_cases import scale_problem
from tests.unit.analysis.test_automatic_quality import _problem, _result

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.evaluation import encode_physical_vector, evaluate_model
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.analysis import ParameterProfile
from xrr_fitter.model.inference import CovarianceEvidence
from xrr_fitter.model.parameters import ParameterFreedom, ParameterReference, ParameterSetting
from xrr_fitter.model.result_messages import automatic_reason_text

OXIDE = "component.1.thickness_a"
REASON = "unresolved parameter uncertainty: " + OXIDE


def _count_case(axis, center, delta, sigma):
    base = scale_problem()
    settings = tuple(
        ParameterSetting(
            item.name, item.initial, item.lower, item.upper, freedom=ParameterFreedom.from_locked(item.name != axis)
        )
        for item in base.parameter_definitions
    )
    problem = compile_fit_problem(base.data, base.structure, base.instrument, base.config, settings)
    unit = encode_physical_vector(problem, {axis: center})
    shifted = encode_physical_vector(problem, {axis: center + delta})
    fitted = evaluate_model(problem, unit).model_normalized
    counts = np.rint(1e8 * evaluate_model(problem, shifted).model_normalized)
    data = replace(
        problem.data,
        normalization=1e8,
        intensity_raw=counts,
        intensity_normalized=counts / 1e8,
        intensity_sigma_normalized=None,
        intensity_sigma_raw=None,
    )
    result = _result()
    result.best_candidate.parameters = (SimpleNamespace(name=axis, value=center),)
    result.best_candidate.unit_vector = unit
    result.best_candidate.model_normalized = fitted
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (axis,), np.array([[sigma**2]]), "robust_sandwich_iid", 1
    )
    return replace(problem, data=data), result


@pytest.mark.parametrize(
    "axis, center, delta, sigma",
    [("component.0.thickness_a", 30.0, 1.5, 0.2), ("instrument.angle_offset_deg", 0.0, 0.004, 0.0005)],
)
def test_count_sensitive_solution_requires_review_without_moving_fit(axis, center, delta, sigma):
    problem, result = _count_case(axis, center, delta, sigma)
    before = result.best_candidate.unit_vector.copy()
    decision = assess_automatic_quality(problem, result)
    assert not decision.passed
    assert decision.reasons == ("count weighting sensitive: " + axis,)
    assert axis in automatic_reason_text(decision.reasons[0])
    assert "计数" in automatic_reason_text(decision.reasons[0])
    assert not decision.search_upgrade and not decision.profile_names
    np.testing.assert_array_equal(result.best_candidate.unit_vector, before)


@pytest.mark.parametrize("delta, sigma", [(0.0, 0.2), (0.4, 0.01), (1.5, 1.0)])
def test_count_check_requires_both_resolution_and_covariance_disagreement(delta, sigma):
    assert assess_automatic_quality(*_count_case("component.0.thickness_a", 30.0, delta, sigma)).passed


@pytest.mark.parametrize("variant", ["fractional", "merged", "poisson", "masked", "normalization"])
def test_count_check_does_not_infer_noise_mode_or_use_excluded_observations(variant):
    problem, result = _count_case("component.0.thickness_a", 30.0, 1.5, 0.2)
    data = problem.data
    if variant == "poisson":
        problem = replace(problem, config=replace(problem.config, noise_model="poisson"))
    elif variant == "merged":
        groups = data.source_row_groups
        data = replace(data, source_row_groups=((0, 1), *groups[1:]))
    elif variant == "normalization":
        data = replace(data, normalization=1e7)
    elif variant == "masked":
        mask = data.fit_mask.copy()
        mask[0] = False
        counts = np.rint(result.best_candidate.model_normalized * data.normalization)
        counts[0] = 1e10
        data = replace(data, fit_mask=mask, intensity_raw=counts, intensity_normalized=counts / data.normalization)
    else:
        data = replace(data, intensity_raw=data.intensity_raw + 0.5)
    assert assess_automatic_quality(replace(problem, data=data), result).passed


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


@pytest.mark.parametrize("sigma, delta, review", [(2.0, 1.5, True), (2.0, 0.4, False), (1.0, 1.5, False)])
def test_imprecise_native_oxide_with_resolved_count_shift_gets_one_refit(sigma, delta, review):
    from xrr_fitter.fit.count_refinement import count_precision_problem

    name = "component.0.thickness_a"
    problem, result = _count_case(name, 30.0, delta, sigma)
    layer = replace(problem.structure.components[0], name="SiO2 native oxide")
    problem = replace(problem, structure=replace(problem.structure, components=(layer,)))
    decision = assess_automatic_quality(problem, result)
    assert decision.passed is not review
    assert decision.reasons == (("count weighting sensitive: " + name,) if review else ())
    assert assess_automatic_quality(count_precision_problem(problem), result).passed
    declared = replace(problem.data, intensity_sigma_raw=np.ones_like(problem.data.intensity_raw))
    assert assess_automatic_quality(replace(problem, data=declared), result).passed


@pytest.mark.parametrize("sigma, sensitive", [(2.0, False), (0.2, True)])
def test_unidentified_roughness_preserves_the_original_count_discrepancy_test(sigma, sensitive):
    from xrr_fitter.analysis.count_sensitivity import count_weighting_concerns

    name = "component.0.thickness_a"
    problem, result = _count_case(name, 30.0, 1.5, sigma)
    layer = replace(problem.structure.components[0], name="SiO2 native oxide")
    problem = replace(problem, structure=replace(problem.structure, components=(layer,)))
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (name, "backing.roughness_a"),
        np.array([[sigma**2, np.nan], [np.nan, np.nan]]),
        "robust_sandwich_iid",
        1,
        ("backing.roughness_a",),
    )
    reasons = count_weighting_concerns(problem, result.best_candidate, result.uncertainty)
    assert reasons == (("count weighting sensitive: " + name,) if sensitive else ())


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
