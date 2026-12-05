from types import SimpleNamespace

import numpy as np
import pytest

from xrr_fitter.analysis.automatic import assess_automatic_quality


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


def test_clean_fast_evidence_passes_without_profiles() -> None:
    decision = assess_automatic_quality(_problem(("component.0.thickness_a",)), _result())

    assert decision.passed is True
    assert decision.profile_names == ()
    assert decision.search_upgrade is False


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
        _problem(("component.0.thickness_a",)),
        _result(stop_reason=stop_reason),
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
    other = SimpleNamespace(**vars(result.best_candidate))
    other.candidate_id = "E-1"
    other.stop_reason = "`gtol` termination condition is satisfied."
    other.unit_vector = np.array([0.5 + distance])
    other.objective = objective
    result.candidates = (*result.candidates, other)

    decision = assess_automatic_quality(_problem(("component.0.thickness_a",)), result)

    assert decision.passed is passed
    assert decision.search_upgrade is not passed


def test_prior_conflicts_are_informational_for_automatic_quality() -> None:
    name = "component.0.thickness_a"

    decision = assess_automatic_quality(
        _problem((name,)),
        _result(prior_conflicts=(name,)),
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

    decision = assess_automatic_quality(_problem(names), result)

    assert decision.passed is False
    assert decision.profile_names == names[:4]


def test_systematic_residual_with_direct_sld_remains_an_explicit_quality_failure() -> None:
    decision = assess_automatic_quality(
        _problem(("component.0.sld_imag_a2", "component.1.thickness_a")),
        _result(systematic=True),
    )
    assert not decision.passed
    assert decision.reasons == ("systematic residual",)
    assert decision.profile_names == ("component.0.sld_imag_a2", "component.1.thickness_a")
