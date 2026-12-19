"""Instrument zero limits and approximation notices do not reject sound layers."""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.analysis.test_automatic_quality import _problem, _reported, _result

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.model.instrument import PhysicsDiagnostic
from xrr_fitter.model.parameters import ParameterReference


def _owned_result(names, members, **kwargs):
    result = _result(**kwargs)
    result.uncertainty.correlation_names = names
    result.uncertainty.parameter_members = members
    result.uncertainty.member_residuals = (SimpleNamespace(dataset_id="left"),)
    return result


def test_joint_roughness_profile_uses_member_names_without_relabeling_covariance(monkeypatch):
    from xrr_fitter.model.inference import CovarianceEvidence

    local = ("component.0.roughness_a", "component.1.roughness_a")
    axes = ("right:backing.roughness_a", "shared-interface")
    members = (
        (ParameterReference("right", "backing.roughness_a"),),
        (*tuple(ParameterReference("left", name) for name in local), ParameterReference("right", local[0])),
    )
    result = _owned_result(axes, members)
    result.best_candidate.parameters = tuple(SimpleNamespace(name=name, value=0.3) for name in local)
    covariance = CovarianceEvidence(axes, np.diag([9.0, 4.0]), "poisson_expected_information", 2)
    result.uncertainty.covariance_evidence = covariance

    problem = _problem(local)
    problem.parameter_definitions = tuple(SimpleNamespace(name=name, lower=0.0, upper=20.0) for name in local)
    monkeypatch.setattr(
        "xrr_fitter.analysis.roughness_quality.roughness_dynamic_uppers", lambda *_: dict.fromkeys(local, 10.0)
    )
    decision = assess_automatic_quality(problem, result)

    assert not decision.passed and decision.profile_names == local
    assert result.uncertainty.covariance_evidence is covariance
    assert covariance.names == axes


@pytest.mark.parametrize("local_name, passed", (("instrument.background", True), ("component.0.roughness_a", False)))
def test_joint_physical_boundary_uses_owner_role_not_global_label(local_name, passed):
    result = _owned_result(("shared-axis",), ((ParameterReference("left", local_name),),), boundaries=("shared-axis",))
    result.best_candidate.parameters = (SimpleNamespace(name=local_name, value=0.0),)
    problem = _problem((local_name,))
    problem.parameter_definitions = (SimpleNamespace(name=local_name, lower=0.0, upper=1.0),)
    problem.config.confidence.boundary_fraction = 0.005

    decision = assess_automatic_quality(problem, result)

    assert decision.passed is passed
    assert decision.profile_names == (() if passed else (local_name,))


@pytest.mark.parametrize("first, passed", (("instrument.scale", True), ("component.0.density_scale", False)))
def test_joint_correlation_uses_owner_role_and_requests_local_parameters(first, passed):
    local = (first, "instrument.footprint_spill_angle_deg")
    axes = ("first-shared", "second-shared")
    members = tuple((ParameterReference("left", name),) for name in local)
    result = _owned_result(axes, members, correlations=((*axes, 0.99),))
    result.best_candidate.parameters = tuple(SimpleNamespace(name=name, value=1.0) for name in local)
    problem = _problem(local)
    problem.parameter_definitions = tuple(SimpleNamespace(name=name, lower=0.5, upper=1.1) for name in local)

    decision = assess_automatic_quality(problem, result)

    assert decision.passed is passed
    assert decision.profile_names == (() if passed else local)


def test_joint_budget_stability_cannot_be_inferred_from_one_member_projection():
    name = "component.0.thickness_a"
    result = _owned_result(
        ("left:" + name,),
        ((ParameterReference("left", name),),),
        stop_reason="max_nfev",
        evidence=("optimizer_budget_exhausted",),
    )
    other = SimpleNamespace(**vars(result.best_candidate))
    other.candidate_id = "E-1"
    other.stop_reason = "`gtol` termination condition is satisfied."
    result.candidates = (*result.candidates, other)
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=80.0),)
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=5.0, upper=500.0),)

    decision = assess_automatic_quality(problem, result)

    assert not decision.passed and decision.search_upgrade


@pytest.mark.parametrize("joint", (False, True))
def test_structural_rank_deficiency_blocks_and_requests_owned_profile(joint):
    from xrr_fitter.model.inference import CovarianceEvidence

    local = "component.0.thickness_a"
    axis = "shared-unmeasured-thickness" if joint else local
    result = _owned_result((axis,), ((ParameterReference("left", local),),)) if joint else _result()
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (axis,), None, "robust_sandwich_iid", 0, (axis,), "rank_deficient"
    )
    result.best_candidate.parameters = (SimpleNamespace(name=local, value=80.0),)
    problem = _problem((local,))
    problem.parameter_definitions = (SimpleNamespace(name=local, lower=5.0, upper=500.0),)

    decision = assess_automatic_quality(problem, result)

    assert not decision.passed
    assert decision.profile_names == (local,)
    assert decision.reasons == (
        "unidentifiable structural parameters: " + local,
        "unresolved parameter uncertainty: " + local,
    )
    assert result.uncertainty.covariance_evidence.unidentifiable_names == (axis,)


def test_independent_unidentified_nuisance_does_not_block_quality():
    from xrr_fitter.model.inference import CovarianceEvidence

    name = "instrument.footprint_spill_angle_deg"
    result = _result()
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (name,), None, "robust_sandwich_iid", 0, (name,), "rank_deficient"
    )

    assert assess_automatic_quality(_problem((name,)), result).passed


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
    decision = assess_automatic_quality(
        *_reported(_problem(("component.0.thickness_a",)), _result(diagnostics=(notice,)))
    )
    assert decision.passed


def test_correlation_between_instrument_nuisances_is_advisory():
    names = ("instrument.scale", "instrument.footprint_spill_angle_deg")
    decision = assess_automatic_quality(_problem(names), _result(correlations=((*names, 0.99),)))
    assert decision.passed


@pytest.mark.parametrize("name", ("component.0.thickness_a", "component.0.density_scale", "component.0.roughness_a"))
def test_film_physical_boundary_still_blocks(name):
    decision = assess_automatic_quality(*_reported(_problem((name,)), _result(boundaries=(name,))))
    assert not decision.passed


def test_unresolved_multiple_solutions_still_block_even_without_other_diagnostics():
    decision = assess_automatic_quality(
        *_reported(_problem(("component.0.thickness_a",)), _result(evidence=("distinct_equivalent_clusters",)))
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
    result.best_candidate.parameters = (SimpleNamespace(name=names[0], value=0.95),)
    problem = _problem(names)
    problem.parameter_definitions = (SimpleNamespace(name=names[0], lower=0.5, upper=1.1),)
    assert assess_automatic_quality(problem, result).passed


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


def test_roughness_uncertainty_crossing_physical_zero_requests_an_upper_limit_profile(monkeypatch):
    import numpy as np

    from xrr_fitter.model.inference import CovarianceEvidence

    name = "backing.roughness_a"
    result = _result()
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=0.3),)
    result.uncertainty.covariance_evidence = CovarianceEvidence((name,), np.array([[4.0]]), "robust_sandwich_iid", 1)
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=20.0),)
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_dynamic_uppers", lambda *_: {name: 10.0})
    assert assess_automatic_quality(problem, result).profile_names == (name,)


def test_roughness_uncertainty_crossing_geometry_cap_requests_physical_profile():
    from tests.support.model_cases import prepared_data, simple_structure

    from xrr_fitter.evaluation import encode_physical_vector, evaluate_model, roughness_dynamic_uppers
    from xrr_fitter.fit.candidates import candidate_from_evaluation
    from xrr_fitter.fit.problem import compile_fit_problem
    from xrr_fitter.model.fitting import FitConfig
    from xrr_fitter.model.inference import CovarianceEvidence
    from xrr_fitter.model.instrument import InstrumentSpec

    name = "backing.roughness_a"
    problem = compile_fit_problem(prepared_data(), simple_structure(), InstrumentSpec(), FitConfig.fast(1234))
    unit = encode_physical_vector(problem, {})
    upper = roughness_dynamic_uppers(problem, unit)[name]
    value, sigma = 0.9 * upper, 0.1 * upper
    unit = encode_physical_vector(problem, {name: value})
    result = _result()
    result.best_candidate = candidate_from_evaluation(
        problem, unit, evaluate_model(problem, unit), candidate_id="E-0", seed_index=0, stop_reason="converged", nfev=1
    )
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (name,), np.array([[sigma**2]]), "robust_sandwich_iid", 1
    )

    assert value - 1.96 * sigma > 0.0
    assert value + 1.96 * sigma > upper
    decision = assess_automatic_quality(problem, result)
    assert not decision.passed
    assert not decision.search_upgrade
    assert name in decision.profile_names


def _roughness_quality_case(monkeypatch, *, value=0.3, boundary=False):
    from xrr_fitter.model.inference import CovarianceEvidence

    name = "backing.roughness_a"
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=20.0),)
    problem.config.confidence.boundary_fraction = 0.005
    result = _result(boundaries=(name,) if boundary else ())
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=value),)
    result.uncertainty.covariance_evidence = CovarianceEvidence((name,), np.array([[4.0]]), "robust_sandwich_iid", 1)
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_dynamic_uppers", lambda *_: {name: 20.0})
    # Every declared value stays representable, so a failed probe is never outside the domain.
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_domain_uppers", lambda *_: {name: 20.0})
    return problem, result


def _roughness_profile(values, costs, lower_closed=False, upper_closed=True):
    from xrr_fitter.model.analysis import ParameterProfile

    return ParameterProfile(
        "backing.roughness_a",
        np.array(values),
        np.array(costs),
        lower_closed,
        upper_closed,
        delta_total=1.2,
        objective_point_count=600,
        objective_threshold=0.102,
    )


@pytest.mark.parametrize(
    "profile, passed",
    (
        pytest.param(None, False, id="missing-profile"),
        pytest.param(_roughness_profile([0, 3, 6], [0.1, 0.101, 0.1015], upper_closed=False), False, id="both-open"),
        pytest.param(_roughness_profile([0, 3, 6], [0.1, 0.101, np.inf], upper_closed=False), False, id="failed-upper"),
        pytest.param(_roughness_profile([0, 3, 6], [0.1, 0.101, 0.1015]), False, id="no-measured-closure"),
        pytest.param(_roughness_profile([0, 0.01, 0.02], [0.1, 0.101, 0.2]), False, id="published-value-outside"),
        pytest.param(_roughness_profile([0.1, 3, 6], [0.1, 0.101, 0.2]), False, id="open-lower-not-zero"),
        pytest.param(_roughness_profile([0, 0.2, 0.4, 0.6], [0.1, 0.101, np.inf, 0.2]), False, id="gap-before-closure"),
        pytest.param(_roughness_profile([0, 3, 6], [0.1, 0.101, 0.2]), True, id="measured-upper-zero-lower"),
        pytest.param(_roughness_profile([0, 0.3, 6], [0.2, 0.1, 0.2], True), True, id="both-measured"),
    ),
)
def test_required_roughness_profile_must_resolve_the_reported_value(monkeypatch, profile, passed):
    problem, result = _roughness_quality_case(monkeypatch)
    result.uncertainty.profiles = () if profile is None else (profile,)

    decision = assess_automatic_quality(problem, result)

    assert decision.passed is passed
    assert not decision.search_upgrade
    assert decision.profile_names == (() if passed else ("backing.roughness_a",))
    assert decision.reasons == (() if passed else ("unresolved roughness profile: backing.roughness_a",))


def test_missing_required_profile_stays_blocking_when_request_limit_is_zero(monkeypatch):
    problem, result = _roughness_quality_case(monkeypatch)

    decision = assess_automatic_quality(problem, result, profile_limit=0)

    assert not decision.passed
    assert decision.profile_names == ()
    assert not decision.search_upgrade


def test_zero_boundary_roughness_profile_must_cover_published_value(monkeypatch):
    problem, result = _roughness_quality_case(monkeypatch, value=0.1, boundary=True)
    result.uncertainty.covariance_evidence = None
    result.uncertainty.profiles = (_roughness_profile([0, 0.01, 0.02], [0.1, 0.101, 0.2]),)

    decision = assess_automatic_quality(problem, result)

    assert not decision.passed
    assert "parameter boundary hit" in decision.reasons
    assert decision.profile_names == ("backing.roughness_a",)


def test_unresolved_reported_roughness_profile_blocks_without_covariance(monkeypatch):
    problem, result = _roughness_quality_case(monkeypatch)
    result.uncertainty.covariance_evidence = None
    result.uncertainty.profiles = (_roughness_profile([0, 3, 6], [0.1, 0.101, np.inf], upper_closed=False),)

    decision = assess_automatic_quality(problem, result)

    assert not decision.passed
    assert decision.profile_names == ("backing.roughness_a",)


def test_profile_marked_unavailable_cannot_resolve_required_roughness(monkeypatch):
    from dataclasses import replace

    problem, result = _roughness_quality_case(monkeypatch)
    result.uncertainty.profiles = (
        replace(_roughness_profile([0, 3, 6], [0.1, 0.101, 0.2]), interval_kind="unavailable"),
    )

    decision = assess_automatic_quality(problem, result)

    assert not decision.passed


def test_joint_profile_keeps_global_axis_and_resolves_only_its_local_owner(monkeypatch):
    from dataclasses import replace

    from xrr_fitter.model.inference import CovarianceEvidence

    local = "backing.roughness_a"
    axis = "shared-interface"
    problem, _unused = _roughness_quality_case(monkeypatch)
    result = _owned_result((axis,), ((ParameterReference("left", local), ParameterReference("right", local)),))
    result.best_candidate.parameters = (SimpleNamespace(name=local, value=0.3),)
    result.uncertainty.covariance_evidence = CovarianceEvidence((axis,), np.array([[4.0]]), "robust_sandwich_iid", 1)
    profile = replace(_roughness_profile([0, 3, 6], [0.1, 0.101, 0.2]), name=axis)
    result.uncertainty.profiles = (profile,)

    decision = assess_automatic_quality(problem, result)

    assert decision.passed
    assert decision.profile_names == ()
    assert result.uncertainty.profiles[0].name == axis


def _moving_cap_case(monkeypatch, profile, *, value, cap):
    name = "backing.roughness_a"
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=20.0),)
    problem.config.confidence.boundary_fraction = 0.005
    result = _result(boundaries=(name,))
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=value),)
    result.uncertainty.profiles = (profile,)
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_dynamic_uppers", lambda *_: {name: cap})
    # A thicker neighbour may raise the cap up to the declaration, so failed probes stay inside the domain.
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_domain_uppers", lambda *_: {name: 20.0})
    return problem, result


@pytest.mark.parametrize(
    "value, cap, profile, passed",
    (
        pytest.param(
            9.99,
            10.0,
            _roughness_profile([0, 5, 9.99, 15], [0.1015, 0.1005, 0.1, 0.2]),
            True,
            id="resolved-at-moving-cap",
        ),
        pytest.param(
            9.99,
            10.0,
            replace(_roughness_profile([0, 5, 9.99, 15], [0.1015, 0.1005, 0.1, 0.2]), delta_total=None),
            False,
            id="saved-level-without-delta-cannot-clear-cap",
        ),
        pytest.param(
            9.99,
            10.0,
            _roughness_profile([0, 5, 9.99, 15], [0.1015, 0.1005, 0.1, np.inf], upper_closed=False),
            False,
            id="failed-probe-beyond-cap",
        ),
        pytest.param(
            9.99,
            10.0,
            _roughness_profile([0, 5, 9.99, 12, 15], [0.1015, 0.1005, 0.1, 0.0975, 0.2]),
            False,
            id="better-fit-beyond-cap",
        ),
        pytest.param(
            19.95, 30.0, _roughness_profile([0, 10, 19.95, 20], [0.1015, 0.1005, 0.1, 0.2]), False, id="declared-upper"
        ),
        pytest.param(
            5.0,
            10.0,
            _roughness_profile([0, 5, 9.99, 15], [0.1015, 0.1, 0.1005, 0.2]),
            False,
            id="interior-active-limit",
        ),
    ),
)
def test_roughness_at_its_moving_geometry_cap_is_advisory_only_when_the_physical_profile_resolves_it(
    monkeypatch, value, cap, profile, passed
):
    problem, result = _moving_cap_case(monkeypatch, profile, value=value, cap=cap)

    decision = assess_automatic_quality(problem, result)

    assert decision.passed is passed
    assert ("parameter boundary hit" in decision.reasons) is not passed
    assert result.uncertainty.boundary_hits == ("backing.roughness_a",)


@pytest.mark.parametrize(
    "profile, passed",
    (
        pytest.param(_roughness_profile([0, 5, 9.99, 15], [0.1015, 0.1005, 0.1, 0.2]), True, id="resolved"),
        pytest.param(
            _roughness_profile([0, 5, 9.99, 15], [0.1015, 0.1005, 0.1, np.inf], upper_closed=False),
            False,
            id="unresolved",
        ),
    ),
)
def test_cap_roughness_listed_beside_an_available_covariance_needs_only_its_resolving_profile(
    monkeypatch, profile, passed
):
    """The covariance lists a roughness at its moving cap separately, keeping the other axes.

    The listing is not rank evidence: the fixed-Å profile that clears the boundary hit
    decides the roughness, so a resolved cap adds no unidentified-structure reason.
    """
    from xrr_fitter.model.inference import CovarianceEvidence

    problem, result = _moving_cap_case(monkeypatch, profile, value=9.99, cap=10.0)
    thickness = SimpleNamespace(name="component.0.thickness_a", lower=5.0, upper=500.0)
    problem.variables = (*problem.variables, SimpleNamespace(name=thickness.name))
    problem.parameter_definitions = (*problem.parameter_definitions, thickness)
    result.best_candidate.parameters = (
        *result.best_candidate.parameters,
        SimpleNamespace(name=thickness.name, value=80.0),
    )
    names = ("backing.roughness_a", thickness.name)
    matrix = np.array([[np.nan, np.nan], [np.nan, 0.25]])
    result.uncertainty.covariance_evidence = CovarianceEvidence(names, matrix, "robust_sandwich_iid", 1, names[:1])

    decision = assess_automatic_quality(problem, result)

    assert decision.passed is passed
    assert not any(reason.startswith("unidentifiable structural parameters") for reason in decision.reasons)


def _domain_case(monkeypatch, costs, *, value, boundary=False, values=(0, 3, 10, 20, 22.5, 23.75, 25, 50)):
    """Backing roughness whose current cap is 6 Å and whose thickest admissible geometry allows 24.5 Å."""
    name = "backing.roughness_a"
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=0.0, upper=50.0),)
    problem.config.confidence.boundary_fraction = 0.005
    result = _result(boundaries=(name,) if boundary else ())
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=value),)
    result.uncertainty.profiles = (_roughness_profile(values, costs, upper_closed=False),)
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_dynamic_uppers", lambda *_: {name: 6.0})
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_domain_uppers", lambda *_: {name: 24.5})
    return problem, result


INSIDE = (0.1005, 0.1, 0.1008, 0.1012, 0.1013, 0.1014)


@pytest.mark.parametrize(
    "costs, values, passed",
    (
        pytest.param((*INSIDE, np.inf, np.inf), None, True, id="support-reaches-the-domain"),
        pytest.param((*INSIDE[:4], np.inf, 0.1014, np.inf, np.inf), None, False, id="failed-probe-inside-domain"),
        pytest.param((*INSIDE[:3], np.inf, 0.2, 0.2, np.inf, np.inf), None, False, id="crossing-behind-failed-probe"),
        pytest.param(INSIDE[:4], (0, 3, 10, 20), False, id="domain-not-reached"),
        pytest.param((*INSIDE, 0.1015, np.inf), None, False, id="finite-probe-beyond-domain"),
    ),
)
def test_roughness_support_bounded_only_by_the_representable_domain_is_advisory(monkeypatch, costs, values, passed):
    """§3.3: a weak roughness whose support fills every representable value is reported, not blocked.

    Probes above the thickest admissible geometry's cap cannot be represented by any
    model, so they end the support without hiding an optimizer failure. Any failed
    probe inside that domain, or a domain the scan never left, stays unresolved.
    """
    problem, result = _domain_case(monkeypatch, costs, value=3.0, **({} if values is None else {"values": values}))

    decision = assess_automatic_quality(problem, result)

    assert decision.passed is passed
    assert decision.reasons == (() if passed else ("unresolved roughness profile: backing.roughness_a",))


def test_zero_roughness_with_support_bounded_by_the_representable_domain_is_advisory(monkeypatch):
    problem, result = _domain_case(monkeypatch, (0.1, *INSIDE[1:], np.inf, np.inf), value=0.0, boundary=True)

    assert assess_automatic_quality(problem, result).passed


def test_moving_cap_hit_still_needs_a_measured_crossing_when_support_reaches_the_domain(monkeypatch):
    """At its moving cap the published roughness is set by the cap, which the domain limit shares.

    The thickest-geometry tail then says nothing about the published neighbour
    thickness, so only a finite crossing can show that the cap hid no better fit.
    """
    problem, result = _domain_case(
        monkeypatch,
        (0.1005, 0.1003, 0.1, *INSIDE[3:], np.inf, np.inf),
        value=5.99,
        boundary=True,
        values=(0, 3, 5.99, 20, 22.5, 23.75, 25, 50),
    )

    decision = assess_automatic_quality(problem, result)

    assert not decision.passed
    assert decision.reasons == ("parameter boundary hit",)


def _zero_rank_case(monkeypatch, profile, unidentified=("backing.roughness_a",)):
    """A backing roughness published at physical zero whose first-order information vanishes there."""
    from xrr_fitter.model.inference import CovarianceEvidence

    problem, result = _roughness_quality_case(monkeypatch, value=0.0, boundary=True)
    thickness = SimpleNamespace(name="component.0.thickness_a", lower=5.0, upper=500.0)
    problem.variables = (*problem.variables, SimpleNamespace(name=thickness.name))
    problem.parameter_definitions = (*problem.parameter_definitions, thickness)
    result.best_candidate.parameters = (
        *result.best_candidate.parameters,
        SimpleNamespace(name=thickness.name, value=80.0),
    )
    names = ("backing.roughness_a", thickness.name)
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        names, None, "robust_sandwich_iid", 1, unidentified, "rank_deficient"
    )
    result.uncertainty.profiles = (profile,)
    return problem, result


UNREPORTED_THICKNESS = "unresolved parameter uncertainty: component.0.thickness_a"


@pytest.mark.parametrize(
    "profile, unidentified, reasons",
    (
        pytest.param(
            _roughness_profile([0, 3, 6], [0.1, 0.101, 0.2]),
            ("backing.roughness_a",),
            (UNREPORTED_THICKNESS,),
            id="profile-resolved-zero",
        ),
        pytest.param(
            _roughness_profile([0, 3, 6], [0.1, 0.101, np.inf], upper_closed=False),
            ("backing.roughness_a",),
            (
                "parameter boundary hit",
                "unidentifiable structural parameters: backing.roughness_a",
                "unresolved roughness profile: backing.roughness_a",
                UNREPORTED_THICKNESS,
            ),
            id="unresolved-zero",
        ),
        pytest.param(
            _roughness_profile([0, 3, 6], [0.1, 0.101, 0.2]),
            ("backing.roughness_a", "component.0.thickness_a"),
            ("unidentifiable structural parameters: component.0.thickness_a", UNREPORTED_THICKNESS),
            id="degenerate-with-thickness",
        ),
    ),
)
def test_withheld_covariance_at_a_physical_zero_leaves_the_thickness_unreported(
    monkeypatch, profile, unidentified, reasons
):
    """A resolved zero roughness no longer excuses a thickness published without uncertainty.

    The fixed-Å profile is the evidence for the roughness coordinate itself, but a
    withheld matrix leaves every other layer parameter without an interval. The third
    holdout's dense short-range H1 passed exactly so, with a 13.4 Å native oxide whose
    truth-point sigma is 23 Å.
    """
    problem, result = _zero_rank_case(monkeypatch, profile, unidentified)

    decision = assess_automatic_quality(problem, result)

    assert decision.reasons == reasons
    assert not decision.passed


@pytest.mark.parametrize(
    "profile, reasons",
    (
        pytest.param(_roughness_profile([0, 3, 6], [0.1, 0.101, 0.2]), (), id="profile-resolved-zero"),
        pytest.param(
            _roughness_profile([0, 3, 6], [0.1, 0.101, np.inf], upper_closed=False),
            ("parameter boundary hit", "unresolved roughness profile: backing.roughness_a"),
            id="unresolved-zero",
        ),
    ),
)
def test_zero_roughness_listed_beside_the_covariance_is_a_notice_once_its_profile_resolves_it(
    monkeypatch, profile, reasons
):
    """A roughness enters the reflectivity through σ², so its first-order information vanishes at σ = 0.

    The covariance lists it separately and keeps the other axes in the variance
    coordinate; its fixed-Å profile is the evidence for the roughness itself.
    """
    from xrr_fitter.model.inference import CovarianceEvidence

    problem, result = _zero_rank_case(monkeypatch, profile)
    names = ("backing.roughness_a", "component.0.thickness_a")
    matrix = np.array([[np.nan, np.nan], [np.nan, 1.0]])
    result.uncertainty.covariance_evidence = CovarianceEvidence(names, matrix, "robust_sandwich_iid", 1, names[:1])

    decision = assess_automatic_quality(problem, result)

    assert decision.reasons == reasons
    assert decision.passed is (not reasons)
