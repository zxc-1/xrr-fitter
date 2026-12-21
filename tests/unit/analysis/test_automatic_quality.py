from types import SimpleNamespace

import numpy as np
import pytest

from xrr_fitter.analysis.automatic import assess_automatic_quality


def _optimizer_evidence(candidate_id, seed, stop_reason):
    from xrr_fitter.model.search import SearchAllocation, SearchEvidence

    allocation = SearchAllocation(candidate_id, candidate_id, 0, 4, 2)
    return SearchEvidence(candidate_id, seed, (), (allocation,), stop_reason)


def _problem(
    names: tuple[str, ...],
    definition_names: tuple[str, ...] | None = None,
):
    variables = tuple(SimpleNamespace(name=name) for name in names)
    definitions = tuple(
        SimpleNamespace(name=name) for name in (names if definition_names is None else definition_names)
    )
    thresholds = SimpleNamespace(
        equivalent_cost_fraction=0.02,
        equivalent_cost_floor=1e-5,
    )
    return SimpleNamespace(
        variables=variables,
        parameter_definitions=definitions,
        config=SimpleNamespace(confidence=thresholds),
    )


def _result(
    *,
    boundaries=(),
    correlations=(),
    systematic=False,
    autocorrelation=False,
    diagnostics=(),
    evidence=(),
    prior_conflicts=(),
    stop_reason="converged",
):
    uncertainty = SimpleNamespace(
        boundary_hits=boundaries,
        strong_correlations=correlations,
        systematic_residual=systematic,
        residual_autocorrelation=autocorrelation,
        diagnostics=diagnostics,
        prior_conflicts=prior_conflicts,
        covariance_evidence=None,
        profiles=(),
        parameter_members=None,
        member_residuals=(),
        bootstrap_failure_rate=0.0,
    )
    candidate = SimpleNamespace(
        valid=True,
        objective=0.01,
        ranking_objective=None,
        stop_reason=stop_reason,
        diagnostics=(),
        parameters=(),
        unit_vector=np.array([0.5]),
        candidate_id="E-0",
    )
    return SimpleNamespace(
        best_candidate=candidate,
        candidates=(candidate,),
        stage_summaries=(SimpleNamespace(stage="E", candidate_ids=("E-0", "E-1")),),
        uncertainty=uncertainty,
        classification_evidence=evidence,
    )


def _layer_names(problem):
    return tuple(
        item.name
        for item in problem.variables
        if not item.name.startswith("instrument.") and not item.name.endswith("roughness_a")
    )


def _closed_profile(name, value):
    from xrr_fitter.model.analysis import ParameterProfile

    return ParameterProfile(
        name,
        value * np.array([0.8, 0.9, 1.0, 1.1, 1.2]),
        np.array([0.2, 0.101, 0.1, 0.101, 0.2]),
        True,
        True,
        delta_total=1.2,
        objective_point_count=600,
        objective_threshold=0.102,
    )


def _bounded(definitions, layer, values):
    declared = {item.name for item in definitions if hasattr(item, "lower")}
    kept = tuple(item for item in definitions if item.name not in layer or item.name in declared)
    added = tuple(
        SimpleNamespace(name=name, lower=0.5 * values[name], upper=2.0 * values[name])
        for name in layer
        if name not in declared
    )
    return kept + added


def _reported(problem, result, value=100.0):
    """Publish each free layer parameter with a support closed by measured crossings.

    The gate requires a reported uncertainty for every published layer parameter
    (thickness, density, SLD). Tests of other evidence supply one that no other rule reads.
    """
    layer = _layer_names(problem)
    published = {item.name for item in result.best_candidate.parameters}
    missing = tuple(SimpleNamespace(name=name, value=value) for name in layer if name not in published)
    result.best_candidate.parameters = (*result.best_candidate.parameters, *missing)
    values = {item.name: item.value for item in result.best_candidate.parameters}
    problem.parameter_definitions = _bounded(problem.parameter_definitions, layer, values)
    profiles = tuple(_closed_profile(name, values[name]) for name in layer)
    result.uncertainty.profiles = (*result.uncertainty.profiles, *profiles)
    return problem, result


def test_clean_fast_evidence_passes_without_profiles() -> None:
    from xrr_fitter.model.inference import CovarianceEvidence

    name = "component.0.thickness_a"
    problem = _problem((name,))
    problem.parameter_definitions = (SimpleNamespace(name=name, lower=5.0, upper=500.0),)
    result = _result()
    result.best_candidate.parameters = (SimpleNamespace(name=name, value=100.0),)
    result.uncertainty.covariance_evidence = CovarianceEvidence((name,), np.array([[0.04]]), "robust_sandwich_iid", 1)
    decision = assess_automatic_quality(problem, result)

    assert decision.passed is True
    assert decision.profile_names == ()
    assert decision.search_upgrade is False


@pytest.mark.parametrize(
    "evidence", ("invalid_candidate_evidence", "missing_candidate_clusters", "no_active_candidates")
)
def test_missing_valid_classification_evidence_cannot_pass(evidence):
    decision = assess_automatic_quality(
        *_reported(_problem(("component.0.thickness_a",)), _result(evidence=(evidence,)))
    )

    assert not decision.passed
    assert decision.search_upgrade
    assert evidence in decision.reasons


def test_rejected_attempt_advisory_does_not_block_an_otherwise_valid_result():
    decision = assess_automatic_quality(
        *_reported(_problem(("component.0.thickness_a",)), _result(evidence=("invalid_candidate_attempts:2",)))
    )

    assert decision.passed
    assert not decision.search_upgrade


@pytest.mark.parametrize("failure_rate, passed", ((0.20, True), (0.5, False)))
def test_failed_bootstrap_cannot_publish_passed_quality(failure_rate, passed):
    result = _result()
    result.uncertainty.bootstrap_failure_rate = failure_rate
    result.uncertainty.bootstrap_sample_count = 200

    decision = assess_automatic_quality(*_reported(_problem(("component.0.thickness_a",)), result))

    assert decision.passed is passed
    assert decision.reasons == (() if passed else ("bootstrap failure rate exceeds 20%",))


@pytest.mark.parametrize("present_report", (False, True))
def test_explicit_analysis_failure_always_blocks_even_when_partial_report_survives(present_report):
    reason = "analysis_failed:FloatingPointError:invalid information matrix"
    problem, result = _reported(_problem(("component.0.thickness_a",)), _result(evidence=(reason,)))
    if not present_report:
        result.uncertainty = None

    decision = assess_automatic_quality(problem, result)

    assert not decision.passed and not decision.search_upgrade
    assert reason in decision.reasons


def test_covariance_numerical_failure_blocks_with_its_original_reason():
    from xrr_fitter.model.inference import CovarianceEvidence

    name = "component.0.thickness_a"
    reason = "FloatingPointError:nonfinite joint constraint Jacobian"
    result = _result()
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (name,), None, "poisson_expected_information", 0, (), reason
    )

    decision = assess_automatic_quality(*_reported(_problem((name,)), result))

    assert not decision.passed
    assert decision.reasons == ("analysis_failed:covariance:" + reason,)


def test_partial_nuisance_covariance_unavailability_is_not_an_analysis_failure():
    from xrr_fitter.model.inference import CovarianceEvidence

    name = "instrument.footprint_spill_angle_deg"
    result = _result()
    result.uncertainty.covariance_evidence = CovarianceEvidence(
        (name,), None, "poisson_expected_information", 0, (name,), "rank_deficient"
    )

    assert assess_automatic_quality(_problem((name,)), result).passed


def test_unidentified_nuisance_coupled_into_structure_blocks_and_requests_structural_profiles():
    from xrr_fitter.analysis.covariance import covariance_from_matrices

    names = ("instrument.scale", "component.0.roughness_a", "component.0.density_scale")
    data = np.diag([0.0, 1.0, 1.0])
    physical = np.eye(3)
    physical[1, 0] = 1.0
    result = _result()
    result.uncertainty.covariance_evidence = covariance_from_matrices(
        names, data, np.zeros((3, 3)), data, physical, method="poisson_expected_information"
    )
    covariance = result.uncertainty.covariance_evidence
    assert covariance.unavailable_reason == "unidentifiable_nuisance_constraint_coupling"
    assert covariance.unidentifiable_names == ("instrument.scale",)

    decision = assess_automatic_quality(*_reported(_problem(names), result))

    assert not decision.passed
    assert not decision.search_upgrade
    assert decision.reasons == ("unidentifiable nuisance constraint coupling",)
    # The persisted evidence identifies the nuisance, not its affected targets.
    assert decision.profile_names == names[1:]


def test_independent_unidentified_nuisance_keeps_identifiable_structure_qualified(monkeypatch):
    from xrr_fitter.analysis.covariance import covariance_from_matrices

    names = ("instrument.scale", "component.0.roughness_a")
    data = np.diag([0.0, 1.0])
    result = _result()
    result.best_candidate.parameters = (SimpleNamespace(name=names[1], value=10.0),)
    result.uncertainty.covariance_evidence = covariance_from_matrices(
        names, data, np.zeros((2, 2)), data, np.eye(2), method="poisson_expected_information"
    )

    problem = _problem(names)
    problem.parameter_definitions = tuple(SimpleNamespace(name=name, lower=0.0, upper=20.0) for name in names)
    monkeypatch.setattr("xrr_fitter.analysis.roughness_quality.roughness_dynamic_uppers", lambda *_: {names[1]: 20.0})
    decision = assess_automatic_quality(problem, result)

    assert decision.passed
    assert decision.profile_names == ()


@pytest.mark.parametrize(
    "stop_reason",
    (
        "max_nfev",
        "local_objective_increased:max_nfev",
        "profile_basin_rescue:component.0.thickness_a:seed-0:max_nfev",
        "The maximum number of function evaluations is exceeded.",
    ),
)
def test_budget_exhaustion_requests_search_recovery_and_quality_review(stop_reason: str) -> None:
    decision = assess_automatic_quality(
        *_reported(_problem(("component.0.thickness_a",)), _result(stop_reason=stop_reason)),
    )

    assert decision.passed is False
    assert decision.search_upgrade is True
    assert decision.reasons == ("optimizer evaluation budget exhausted",)
    assert decision.profile_names == ()


@pytest.mark.parametrize(
    "distance, objective, passed", ((1e-10, 0.01 + 1e-12, True), (1e-3, 0.01, False), (0.0, 0.02, False))
)
def test_budget_limit_is_advisory_only_with_a_converged_numerical_witness(distance, objective, passed):
    result = _result(stop_reason="max_nfev")
    result.best_candidate.search_evidence = (_optimizer_evidence("E-0", 10, "max_nfev"),)
    other = SimpleNamespace(**vars(result.best_candidate))
    other.candidate_id = "E-1"
    other.stop_reason = "`gtol` termination condition is satisfied."
    other.unit_vector = np.array([0.5 + distance])
    other.objective = objective
    other.search_evidence = (_optimizer_evidence("E-1", 11, other.stop_reason),)
    result.candidates = (*result.candidates, other)

    decision = assess_automatic_quality(*_reported(_problem(("component.0.thickness_a",)), result))

    assert decision.passed is passed
    assert decision.search_upgrade is not passed


def test_budget_limit_rejects_a_copied_candidate_as_a_converged_witness():
    result = _result(stop_reason="max_nfev")
    copied = SimpleNamespace(**vars(result.best_candidate))
    copied.candidate_id = "E-1"
    copied.stop_reason = "`gtol` termination condition is satisfied."
    copied.unit_vector = np.array([0.5 + 1e-10])
    copied.objective = 0.01 + 1e-12
    result.candidates = (*result.candidates, copied)

    decision = assess_automatic_quality(*_reported(_problem(("component.0.thickness_a",)), result))

    assert decision.passed is False
    assert decision.search_upgrade is True


def test_prior_conflicts_are_informational_for_automatic_quality() -> None:
    name = "component.0.thickness_a"

    decision = assess_automatic_quality(
        *_reported(_problem((name,)), _result(prior_conflicts=(name,))),
    )

    assert decision.passed is True
    assert decision.profile_names == ()
    assert decision.search_upgrade is False


def test_evidence_selects_at_most_four_relevant_profiles_in_parameter_order() -> None:
    names = (
        "component.0.thickness_a",
        "component.0.sld_real_a2",
        "component.0.roughness_a",
        "instrument.angle_offset_deg",
        "instrument.scale",
    )
    result = _result(
        boundaries=(names[0], names[1], names[2]),
        correlations=((names[0], names[3], 0.98),),
        systematic=True,
    )

    decision = assess_automatic_quality(*_reported(_problem(names), result))

    assert decision.passed is False
    assert decision.profile_names == names[:4]


def test_systematic_residual_with_direct_sld_remains_an_explicit_quality_failure() -> None:
    decision = assess_automatic_quality(
        *_reported(_problem(("component.0.sld_imag_a2", "component.1.thickness_a")), _result(systematic=True)),
    )
    assert not decision.passed
    assert decision.reasons == ("systematic residual",)
    assert decision.profile_names == ("component.0.sld_imag_a2", "component.1.thickness_a")


def test_small_bootstrap_failure_rate_is_an_interval_advisory():
    result = _result()
    result.uncertainty.bootstrap_failure_rate = 0.5
    result.uncertainty.bootstrap_sample_count = 8

    decision = assess_automatic_quality(*_reported(_problem(("component.0.thickness_a",)), result))

    assert decision.passed
    assert decision.reasons == ()
