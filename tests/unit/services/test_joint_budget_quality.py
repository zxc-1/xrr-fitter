"""Joint Stage-E termination is evidence for confidence and recovery."""

from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import dataset_project
from tests.unit.analysis.covariance_cases import scale_candidate, scale_problem

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.analysis.report import AnalysisRequest, run_analysis
from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit.joint_candidates import consensus_joint_vector
from xrr_fitter.fit.joint_continuation import continue_joint_search
from xrr_fitter.fit.joint_pipeline import JointFitRequest, run_joint_fit
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.analysis import ConfidenceClass, CovarianceEvidence, FitResult
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus, DatasetAutomation
from xrr_fitter.model.fitting import FitSearchResult, FitStageSummary
from xrr_fitter.model.parameters import ParameterFreedom, ParameterReference, ParameterSetting, SharingRule
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.model.search import SearchAllocation, SearchEvidence, evaluation_budget_exhausted
from xrr_fitter.services import fitting
from xrr_fitter.services.fitting_phases import joint_execution, joint_selection
from xrr_fitter.services.fitting_phases.common import AutomaticPreparedResult, PreparedDatasetFit

DATASET_IDS = ("left", "right")
SHARING = SharingRule(
    "shared-scale", (ParameterReference("left", "instrument.scale"), ParameterReference("right", "instrument.scale"))
)


def _budget_case():
    problems = tuple(scale_problem("gaussian", seed=seed) for seed in (17, 18))
    budget = replace(
        problems[0].config.budget, local_min_nfev=1, local_nfev_per_parameter=1, short_de_maxiter=0, full_de_maxiter=0
    )
    config = replace(problems[0].config, budget=budget, local_workers=1)
    local_problems = tuple(replace(problem, config=config) for problem in problems)
    return compile_joint_problem(DATASET_IDS, local_problems, (SHARING,))


def _stage_e(result):
    return next(summary for summary in result.stage_summaries if summary.stage == "E")


def test_budget_exhausted_joint_winner_is_untrusted_with_clean_residuals():
    problem = _budget_case()
    searches = run_joint_fit(JointFitRequest(problem))
    assert _stage_e(searches[0]).stop_reasons == ("max_nfev",) * 4

    left, right = fitting._analyze_joint_searches(problem, searches, ((), ()))

    assert left.uncertainty.systematic_residual is False
    assert left.uncertainty.residual_autocorrelation is False
    assert left.confidence is right.confidence is ConfidenceClass.UNTRUSTED
    assert left.classification_evidence == right.classification_evidence == ("optimizer_budget_exhausted",)


def test_converged_joint_winner_can_be_trusted_with_same_small_budget():
    problem = _budget_case()
    initial = encode_physical_vector(problem.problems[0], {"instrument.scale": 0.5})
    searches = run_joint_fit(JointFitRequest(problem, initial_unit_vector=initial))

    left, right = fitting._analyze_joint_searches(problem, searches, ((), ()))

    assert not evaluation_budget_exhausted(left.best_candidate.stop_reason)
    assert left.confidence is right.confidence is ConfidenceClass.TRUSTED


def test_joint_budget_limit_with_converged_numerical_witness_is_an_advisory():
    problem = _budget_case()
    initial = encode_physical_vector(problem.problems[0], {"instrument.scale": 0.5})
    searches = tuple(
        _winner_stop(search, "max_nfev")
        for search in run_joint_fit(JointFitRequest(problem, initial_unit_vector=initial))
    )

    results = fitting._analyze_joint_searches(problem, searches, ((), ()))

    assert all(result.confidence is ConfidenceClass.TRUSTED for result in results)
    assert all("optimizer_budget_exhausted_stable" in result.classification_evidence for result in results)


def _winner_stop(search, reason):
    winner = search.best_candidate
    final = _stage_e(search)
    candidates = tuple(
        replace(item, stop_reason=reason) if item.candidate_id == winner.candidate_id else item
        for item in search.candidates
    )
    stops = tuple(
        reason if name == winner.candidate_id else stop
        for name, stop in zip(final.candidate_ids, final.stop_reasons, strict=True)
    )
    summaries = tuple(
        replace(item, stop_reasons=stops) if item.stage == "E" else item for item in search.stage_summaries
    )
    return replace(search, candidates=candidates, stage_summaries=summaries)


def test_joint_analysis_rejects_misaligned_member_stop_evidence():
    problem = _budget_case()
    left, right = run_joint_fit(JointFitRequest(problem))
    index = right.best_index
    wrong_stop = replace(right.candidates[index], stop_reason="converged")
    broken = replace(right, candidates=(*right.candidates[:index], wrong_stop, *right.candidates[index + 1 :]))

    with pytest.raises(ValueError, match="Stage-E stop reasons are not aligned"):
        fitting._analyze_joint_searches(problem, (left, broken), ((), ()))


def _rejected_final_candidate(search):
    name = _stage_e(search).candidate_ids[-1]
    candidates = tuple(
        replace(item, valid=False, ranking_objective=None, stop_reason="local_objective_increased")
        if item.candidate_id == name
        else item
        for item in search.candidates
    )
    final = _stage_e(search)
    stops = (*final.stop_reasons[:-1], "local_objective_increased")
    summaries = tuple(
        replace(item, stop_reasons=stops) if item.stage == "E" else item for item in search.stage_summaries
    )
    best = next(i for i, item in enumerate(candidates) if item.candidate_id == final.candidate_ids[0])
    return replace(search, candidates=candidates, stage_summaries=summaries, best_index=best)


def test_joint_analysis_retains_expected_invalid_attempt_without_losing_valid_winner():
    problem = _budget_case()
    searches = tuple(_rejected_final_candidate(search) for search in run_joint_fit(JointFitRequest(problem)))
    results = fitting._analyze_joint_searches(problem, searches, ((), ()))
    for result in results:
        assert result.best_candidate.valid
        rejected = next(item for item in result.candidates if item.candidate_id == "E-3")
        assert not rejected.valid
        assert rejected.ranking_objective is None
        assert rejected.stop_reason == "local_objective_increased"


def test_joint_quality_preserves_analysis_evidence_when_all_final_attempts_are_invalid():
    problem = _budget_case()
    searches = tuple(
        _reject_all_final_attempts(local, search)
        for local, search in zip(problem.problems, run_joint_fit(JointFitRequest(problem)), strict=True)
    )
    results = fitting._analyze_joint_searches(problem, searches, ((), ()))
    prepared = tuple(
        _prepared_prefit(local, dataset_id, index).prepared
        for index, (local, dataset_id) in enumerate(zip(problem.problems, DATASET_IDS, strict=True))
    )

    quality_results = joint_selection._local_quality_results(prepared, results)

    assert quality_results == results
    for item, result in zip(prepared, results, strict=True):
        assert result.uncertainty.candidate_id is None
        assert result.confidence is ConfidenceClass.UNTRUSTED
        assert not assess_automatic_quality(item.problem, result).passed


def _reject_all_final_attempts(problem, search):
    final = _stage_e(search)
    candidates = tuple(
        replace(item, valid=False, ranking_objective=None, stop_reason="local_objective_increased")
        if item.candidate_id in final.candidate_ids
        else item
        for item in search.candidates
    )
    summaries = tuple(
        replace(item, stop_reasons=("local_objective_increased",) * len(final.candidate_ids))
        if item.stage == "E"
        else item
        for item in search.stage_summaries
    )
    rejected = replace(search, candidates=candidates, stage_summaries=summaries, best_index=None)
    return replace(rejected, provenance_sha256=fit_search_provenance_sha256(problem, rejected))


def _prepared_prefit(problem, dataset_id, index):
    settings = tuple(
        ParameterSetting(
            item.name,
            item.initial,
            item.lower,
            item.upper,
            freedom=ParameterFreedom.from_locked(item.name != "instrument.scale"),
        )
        for item in problem.parameter_definitions
    )
    automation = DatasetAutomation(
        import_batch_id="test", fit_group_id="test", role=AutomaticRole.JOINT, status=AutomaticStatus.REFINING
    )
    dataset = replace(dataset_project(dataset_id), parameter_settings=settings, automation=automation)
    item = PreparedDatasetFit(dataset_id, index, dataset, problem)
    candidate = scale_candidate(problem, scale=1.0)
    result = FitResult(
        problem.parameter_definitions,
        (candidate,),
        0,
        ConfidenceClass.TRUSTED,
        (),
        (),
        (),
        problem.region_labels,
        problem.weights,
        None,
    )
    return AutomaticPreparedResult(item, result, True, None)


def test_automatic_joint_spends_one_continuation_and_accounts_for_it(monkeypatch):
    problem = _budget_case()
    prefits = tuple(
        _prepared_prefit(local, dataset_id, index)
        for index, (local, dataset_id) in enumerate(zip(problem.problems, DATASET_IDS, strict=True))
    )
    initial_batches = []

    def search(request, **kwargs):
        result = run_joint_fit(request, **kwargs)
        initial_batches.append(result)
        return result

    monkeypatch.setattr(joint_execution, "automatic_sharing_rules", lambda *_args, **_kwargs: (SHARING,))
    _, results, decisions, _ = joint_execution._qualified_joint_refinement(
        tuple(prefit.prepared for prefit in prefits),
        prefits,
        "test",
        progress=None,
        cancelled=None,
        checkpoint=None,
        compile_fit_problem=compile_fit_problem,
        compile_joint_problem=compile_joint_problem,
        consensus_joint_vector=consensus_joint_vector,
        joint_fit_request=JointFitRequest,
        run_joint_fit=search,
        continue_joint_search=continue_joint_search,
        assess_automatic_quality=assess_automatic_quality,
        analyze_joint_searches=fitting._analyze_joint_searches,
    )

    assert len(initial_batches) == 1
    _assert_continuation_accounted(initial_batches[0][0], results[0])
    assert _stage_e(results[0]) == _stage_e(results[1])
    assert all(not decision.passed and decision.search_upgrade for decision in decisions)


def test_automatic_joint_with_no_final_winner_returns_explicit_failed_quality(monkeypatch):
    problem = _budget_case()
    prefits = tuple(
        _prepared_prefit(local, dataset_id, index)
        for index, (local, dataset_id) in enumerate(zip(problem.problems, DATASET_IDS, strict=True))
    )

    def search(request, **kwargs):
        return tuple(
            _reject_all_final_attempts(local, result)
            for local, result in zip(request.problem.problems, run_joint_fit(request, **kwargs), strict=True)
        )

    monkeypatch.setattr(joint_execution, "automatic_sharing_rules", lambda *_args, **_kwargs: (SHARING,))
    _, results, decisions, _ = joint_execution._qualified_joint_refinement(
        tuple(prefit.prepared for prefit in prefits),
        prefits,
        "test",
        progress=None,
        cancelled=None,
        checkpoint=None,
        compile_fit_problem=compile_fit_problem,
        compile_joint_problem=compile_joint_problem,
        consensus_joint_vector=consensus_joint_vector,
        joint_fit_request=JointFitRequest,
        run_joint_fit=search,
        continue_joint_search=continue_joint_search,
        assess_automatic_quality=assess_automatic_quality,
        analyze_joint_searches=fitting._analyze_joint_searches,
    )

    assert all(result.best_candidate is None for result in results)
    assert all(decision.reasons == ("no valid candidate",) for decision in decisions)


def _assert_continuation_accounted(initial, result):
    before = initial.best_candidate
    assert evaluation_budget_exhausted(before.stop_reason)
    after = result.best_candidate
    assert after.candidate_id == before.candidate_id
    assert len(after.search_evidence) == len(before.search_evidence) + 1
    retry = after.search_evidence[-1]
    assert retry.budget_allocations[0].max_nfev == 2
    assert after.nfev == before.nfev + retry.optimizer_nfev
    assert _stage_e(result).total_nfev == _stage_e(initial).total_nfev + retry.optimizer_nfev
    assert evaluation_budget_exhausted(after.stop_reason)


def _local_projection(candidate, index, exhausted):
    # Identical local vectors alone do not establish independent optimizer
    # support. Give each projected joint origin its own seed and work ledger.
    name = f"E-{index}"
    reason = "max_nfev" if exhausted else "`ftol` termination condition is satisfied."
    allocation = SearchAllocation(name, name, 0, 1 if exhausted else 2, 1)
    evidence = SearchEvidence(name, index, (), (allocation,), reason)
    return replace(
        candidate,
        candidate_id=name,
        seed_index=index,
        stop_reason=reason,
        ranking_objective=1.0,
        search_evidence=(evidence,),
    )


def _indistinguishable_local_search(problem, exhausted):
    """Different joint solutions may project onto exactly the same local point."""
    candidate = scale_candidate(problem)
    candidates = tuple(_local_projection(candidate, index, exhausted and index == 0) for index in range(4))
    summary = FitStageSummary(
        "E", tuple(item.candidate_id for item in candidates), 1.0, 4, tuple(item.stop_reason for item in candidates)
    )
    search = FitSearchResult(
        problem.parameter_definitions, candidates, 0, (), (), (summary,), problem.region_labels, problem.weights
    )
    return replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))


def _global_quality_report(local):
    # Only the local residual view shrinks when publishing a member. The
    # covariance and parameter owners still describe the joint fit.
    report = local.uncertainty
    names = ("left::instrument.scale", "right::instrument.scale")
    variance = float(report.covariance_evidence.matrix[0, 0])
    covariance = CovarianceEvidence(names, np.eye(2) * variance, report.covariance_evidence.method, 2, (), None)
    member = report.member_residuals[0]
    return replace(
        report,
        correlation_names=names,
        correlation_matrix=np.eye(2),
        parameter_sigma=np.sqrt(np.diag(covariance.matrix)),
        covariance_evidence=covariance,
        member_residuals=(member, replace(member, dataset_id="right")),
        parameter_members=(
            (ParameterReference("left", "instrument.scale"),),
            (ParameterReference("right", "instrument.scale"),),
        ),
    )


@pytest.mark.parametrize("noise_model", ("gaussian", "robust_log"))
@pytest.mark.parametrize("exhausted", (False, True), ids=("global-multiple", "global-unstable-budget"))
def test_joint_quality_cannot_publish_global_failure_as_locally_passed(noise_model, exhausted):
    problem = scale_problem(noise_model)
    search = _indistinguishable_local_search(problem, exhausted)
    local = run_analysis(AnalysisRequest("left", problem, search, profile_names=(), bootstrap_enabled=False))
    assert assess_automatic_quality(problem, local).passed
    reason = "optimizer_budget_exhausted" if exhausted else "distinct_equivalent_clusters"
    joint = replace(
        local,
        uncertainty=_global_quality_report(local),
        confidence=ConfidenceClass.UNTRUSTED if exhausted else ConfidenceClass.MULTIPLE,
        classification_evidence=(reason,),
    )
    prepared = PreparedDatasetFit("left", 0, dataset_project("left"), problem)

    (quality,) = joint_selection._local_quality_results((prepared,), (joint,))
    decision = assess_automatic_quality(problem, quality)
    published = joint_selection._automatic_joint_result(prepared, joint, decision)

    assert not published.passed
    assert quality.classification_evidence == joint.classification_evidence
    assert quality.uncertainty.covariance_evidence is joint.uncertainty.covariance_evidence
    assert quality.uncertainty.parameter_members == joint.uncertainty.parameter_members
    assert tuple(item.dataset_id for item in quality.uncertainty.member_residuals) == ("left",)
