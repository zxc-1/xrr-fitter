"""Qualification checks for archived joint recipe records."""

from math import isfinite

from xrr_fitter.model.analysis import ConfidenceClass
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus
from xrr_fitter.model.fitting import final_summary
from xrr_fitter.services.fitting_phases.joint_selection import _joint_member_quality_result


def eligible_member(dataset, result, automatic):
    if dataset.last_valid_result is not result or result is None:
        return False
    state = dataset.automation
    if automatic and (state.role is not AutomaticRole.JOINT or state.status is not AutomaticStatus.PASSED):
        return False
    return finished(result)


def finished(result):
    if result.execution is not None and result.execution.preview:
        return False
    best = result.best_candidate
    stage = final_summary(result.stage_summaries)
    return (
        result.confidence is ConfidenceClass.TRUSTED
        and not result.skipped_stages
        and _valid_final_candidate(best, stage)
    )


def _valid_final_candidate(best, stage):
    return (
        best is not None
        and best.valid
        and isfinite(best.objective)
        and stage is not None
        and len(stage.candidate_ids) > 1
        and best.candidate_id in stage.candidate_ids
    )


def _clean_residual(residual, owner):
    return (
        residual.executed
        and residual.owner_sha256 == owner
        and residual.systematic is False
        and residual.autocorrelation is False
    )


def _owned_report(report, problem, winner, owner):
    return (
        report is not None
        and report.candidate_id == winner
        and _report_matches_problem(report, problem)
        and _report_residuals_are_owned(report, owner)
    )


def _report_matches_problem(report, problem):
    members = tuple(variable.members for variable in problem.global_variables)
    residual_ids = tuple(item.dataset_id for item in report.member_residuals)
    return report.parameter_members == members and residual_ids == problem.dataset_ids


def _report_residuals_are_owned(report, owner):
    return all(_clean_residual(item, owner) for item in report.member_residuals)


def consistent_members(problem, results, owner, assess):
    winner = results[0].best_candidate.candidate_id
    for key, member, result in zip(problem.dataset_ids, problem.problems, results, strict=True):
        if not _owned_report(result.uncertainty, problem, winner, owner):
            return False
        if not assess(member, _joint_member_quality_result(result, key)).passed:
            return False
    return True
