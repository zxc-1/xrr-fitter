"""Resolve saved projections without treating a requested joint fit as executed.

Automatic projects persist each projection separately, so deleting a member
can leave the original joint report on its neighbours. Validate the complete
axis before using those reports in either the UI summary or a file export.
"""

from collections import defaultdict

from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.model.project import DatasetProject


def group_key(dataset: DatasetProject):
    state = dataset.automation
    result = dataset.last_valid_result
    execution = None if result is None else result.execution
    independent = execution is not None and execution.batch_fit_mode == "independent"
    return state.fit_group_id, state.import_batch_id, dataset.dataset_id if independent else None


def joint_projection(dataset: DatasetProject) -> bool:
    result = dataset.last_valid_result
    if result is None:
        return False
    if result.uncertainty is not None:
        return result.uncertainty.parameter_members is not None
    # An interrupted joint search may not yet own an analysis. Ranking alone
    # also occurs in single-point prefits and cannot establish membership.
    if result.execution is None or not _joint_route(dataset, result.execution):
        return False
    return result.best_candidate is not None and result.best_candidate.ranking_objective is not None


def _joint_route(dataset, execution):
    if execution.automatic:
        return execution.batch_fit_mode != "independent" and dataset.automation.role is AutomaticRole.JOINT
    return execution.batch_fit_mode in {"custom-joint", "legacy-joint"}


def _joint_report_matches(report, members, winner):
    if report is None:
        return True
    if report.candidate_id not in (None, winner):
        return False
    if report.member_residuals and tuple(m.dataset_id for m in report.member_residuals) != members:
        return False
    identifiers = {ref.dataset_id for axis in report.parameter_members for ref in axis}
    return identifiers.issubset(members)


def _matches_execution(dataset, members):
    result = dataset.last_valid_result
    execution = result.execution
    if execution is None:
        return True
    if not _joint_route(dataset, execution):
        return False
    replay = execution.replay
    return replay is None or result.uncertainty is None or replay.members == members


def _current_projection(dataset, members, winner):
    result = dataset.last_valid_result
    best = result.best_candidate
    if best is None or best.candidate_id != winner:
        return False
    return _matches_execution(dataset, members) and _joint_report_matches(result.uncertainty, members, winner)


def _current_group(group, members):
    best = group[0].last_valid_result.best_candidate
    if len(group) < 2 or best is None:
        return False
    return all(_current_projection(d, members, best.candidate_id) for d in group)


def _projection_key(dataset):
    execution = dataset.last_valid_result.execution
    automatic = execution.automatic if execution else dataset.automation.role is not AutomaticRole.MANUAL
    return group_key(dataset) if automatic else None


def stale_joint_members(datasets):
    groups = defaultdict(list)
    for dataset in datasets:
        if joint_projection(dataset):
            groups[_projection_key(dataset)].append(dataset)
    stale = set()
    for group in groups.values():
        members = tuple(d.dataset_id for d in group)
        if not _current_group(group, members):
            stale.update(members)
    return stale
