"""Joint Stage-E termination is evidence for confidence and recovery."""

from dataclasses import replace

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
from xrr_fitter.model.analysis import ConfidenceClass, FitResult
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus, DatasetAutomation
from xrr_fitter.model.parameters import ParameterFreedom, ParameterReference, ParameterSetting, SharingRule
from xrr_fitter.model.search import evaluation_budget_exhausted
from xrr_fitter.services import fitting
from xrr_fitter.services.fitting_phases import joint_execution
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


def test_joint_analysis_rejects_misaligned_member_stop_evidence():
    problem = _budget_case()
    left, right = run_joint_fit(JointFitRequest(problem))
    index = right.best_index
    wrong_stop = replace(right.candidates[index], stop_reason="converged")
    broken = replace(right, candidates=(*right.candidates[:index], wrong_stop, *right.candidates[index + 1 :]))

    with pytest.raises(ValueError, match="Stage-E stop reasons are not aligned"):
        fitting._analyze_joint_searches(problem, (left, broken), ((), ()))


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
        analysis_request=AnalysisRequest,
        continue_joint_search=continue_joint_search,
        run_analysis=run_analysis,
        assess_automatic_quality=assess_automatic_quality,
        analyze_joint_searches=fitting._analyze_joint_searches,
    )

    assert len(initial_batches) == 1
    _assert_continuation_accounted(initial_batches[0][0], results[0])
    assert _stage_e(results[0]) == _stage_e(results[1])
    assert all(not decision.passed and decision.search_upgrade for decision in decisions)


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
