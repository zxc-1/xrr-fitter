"""Immutable dataset result and checkpoint publication for batch transactions.

The transaction owner determines execution order and cancellation boundaries.
These helpers update dataset values without scheduling work or calling solvers.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from xrr_fitter.model.analysis import FitResult
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus
from xrr_fitter.model.fitting import FitCheckpoint
from xrr_fitter.model.operations import DatasetFitResult
from xrr_fitter.model.project import DatasetProject, ScalePriorState, XrrProject
from xrr_fitter.services.fitting_phases.common import AutomaticPreparedResult, PreparedDatasetFit


def _clear_dataset(dataset: DatasetProject) -> DatasetProject:
    """Remove numerical state while retaining declared dataset inputs.

    Source, structure, instrument, and parameter declarations remain intact.
    """

    return replace(
        dataset,
        scale_prior=ScalePriorState(enabled=False),
        last_valid_result=None,
        checkpoint=None,
    )


def _replace_dataset(project: XrrProject, index: int, dataset: DatasetProject) -> XrrProject:
    """Publish one dataset replacement without mutating the project.

    Candidate IDs can recur across fits, so a selection belongs to the
    result object. Checkpoint updates retain that object and its selection.
    """

    datasets = list(project.datasets)
    previous = datasets[index]
    datasets[index] = dataset
    ui_state = project.ui_state
    if previous.last_valid_result is not dataset.last_valid_result:
        selected = tuple(item for item in ui_state.selected_candidate_ids if item[0] != previous.dataset_id)
        if selected != ui_state.selected_candidate_ids:
            ui_state = replace(ui_state, selected_candidate_ids=selected)
    return replace(project, datasets=tuple(datasets), ui_state=ui_state)


def _clear_all(project: XrrProject) -> XrrProject:
    """Invalidate every result participating in an expert joint graph.

    A joint result is not publishable when any member transaction fails.
    """

    return replace(
        project,
        datasets=tuple(map(_clear_dataset, project.datasets)),
        ui_state=replace(project.ui_state, selected_candidate_ids=()),
    )


def _failure_result(dataset: DatasetProject, error: BaseException | str) -> FitResult:
    """Represent a transaction failure as an untrusted dataset result.

    Region arrays retain source length so downstream rendering stays aligned.
    """

    message = error if isinstance(error, str) else f"{type(error).__name__}: {error}"
    return FitResult.failed(message, len(dataset.fit_mask))


def _warnings(results: tuple[DatasetFitResult, ...]) -> tuple[str, ...]:
    """Flatten dataset warnings in publication order.

    The project result preserves dataset order and warning order within rows.
    """

    return tuple(warning for item in results for warning in item.fit_result.warnings)


def _checkpoint_with_result_diagnostics(
    checkpoint: FitCheckpoint | None,
    result: FitResult,
) -> FitCheckpoint | None:
    """Project final candidate diagnostics back onto a saved checkpoint.

    Candidate identity, rather than tuple position, controls the replacement.
    """

    if checkpoint is None:
        return None
    result_candidates = {candidate.candidate_id: candidate for candidate in result.candidates}
    candidates = tuple(
        replace(
            candidate,
            diagnostics=result_candidates[candidate.candidate_id].diagnostics,
        )
        if candidate.candidate_id in result_candidates
        else candidate
        for candidate in checkpoint.candidates
    )
    return replace(checkpoint, candidates=candidates)


def _replay_checkpoints(
    working: XrrProject,
    index: int,
    checkpoints: tuple[FitCheckpoint | None, ...],
    checkpoint_callback: Callable[[XrrProject], None] | None,
) -> XrrProject:
    """Commit one dataset's checkpoints in project order after it finishes."""
    for value in checkpoints:
        dataset = replace(working.datasets[index], checkpoint=value)
        working = _replace_dataset(working, index, dataset)
        if checkpoint_callback is not None:
            checkpoint_callback(working)
    return working


def _commit_success(
    working: XrrProject,
    index: int,
    fit_result: FitResult,
) -> XrrProject:
    """Publish one successful independent fit and its final diagnostics.

    The latest checkpoint is retained as resumable provenance for the result.
    """

    dataset = working.datasets[index]
    dataset = replace(
        dataset,
        last_valid_result=fit_result,
        checkpoint=_checkpoint_with_result_diagnostics(
            dataset.checkpoint,
            fit_result,
        ),
    )
    return _replace_dataset(working, index, dataset)


def _automatic_fit_parts(result: AutomaticPreparedResult) -> tuple[PreparedDatasetFit, FitResult, bool, str | None]:
    """Validate the structural result contract returned by a fit service.

    Batch publication depends only on these four service-owned fields.
    """

    prepared = getattr(result, "prepared", None)
    fit_result = getattr(result, "fit_result", None)
    passed = getattr(result, "passed", None)
    reason = getattr(result, "reason", None)
    if prepared is None or not isinstance(fit_result, FitResult):
        raise TypeError("automatic fit must return AutomaticPreparedResult")
    if not isinstance(passed, bool):
        raise TypeError("automatic fit result passed flag must be bool")
    problem = getattr(prepared, "problem", None)
    if passed and problem is not None and problem.config.skip_profiles:
        return prepared, fit_result, False, "profiles_skipped"
    return prepared, fit_result, passed, reason


def _automatic_checkpoint(
    checkpoint: FitCheckpoint | None,
    fit_result: FitResult,
) -> FitCheckpoint | None:
    """Retain a matching independent checkpoint for a later automatic prefit."""
    if checkpoint is None or checkpoint.joint_layout_fingerprint:
        return None
    search_history = tuple(summary for summary in fit_result.stage_summaries if summary.stage != "uncertainty")
    if checkpoint.stage_summaries != search_history or checkpoint.skipped_stages != fit_result.skipped_stages:
        return None
    return _checkpoint_with_result_diagnostics(checkpoint, fit_result)


def _automatic_status(
    fit_result: FitResult,
    passed: bool,
    refining: bool,
) -> AutomaticStatus:
    """Map candidate validity and quality state onto publication status.

    Joint prefits remain ``REFINING`` until their group decision completes.
    """

    best = fit_result.best_candidate
    if best is None or not best.valid:
        return AutomaticStatus.FAILED
    if refining:
        return AutomaticStatus.REFINING
    return AutomaticStatus.PASSED if passed else AutomaticStatus.REVIEW


def _automatic_reason(
    status: AutomaticStatus,
    reason: str | None,
    role: AutomaticRole,
) -> str | None:
    """Normalize the audit reason associated with an automatic status.

    Successful isolated retries retain their isolation reason for provenance.
    """

    if status is AutomaticStatus.PASSED:
        return reason if role is AutomaticRole.ISOLATED_RETRY else None
    if status is AutomaticStatus.REFINING:
        return reason
    if reason:
        return reason
    if status is AutomaticStatus.FAILED:
        return "no valid automatic candidate"
    return "automatic quality review required"


def _automatic_result_dataset(
    current: DatasetProject,
    previous_prepared: PreparedDatasetFit | None,
    result: AutomaticPreparedResult,
    *,
    refining: bool,
) -> tuple[DatasetProject, DatasetFitResult]:
    """Build one automatic dataset result without publishing a partial project.

    The prepared dataset owns the declarations, including any deliberate locks.
    The winning physical vector belongs to the fit result and checkpoint.
    """

    prepared, fit_result, passed, reason = _automatic_fit_parts(result)
    prepared_dataset = prepared.updated_dataset
    changed_settings = (
        previous_prepared is not None
        and prepared_dataset.parameter_settings != previous_prepared.updated_dataset.parameter_settings
    )
    status = _automatic_status(fit_result, passed, refining)
    if status is AutomaticStatus.FAILED:
        checkpoint = None
        last_valid_result = None
    else:
        checkpoint = _automatic_checkpoint(prepared_dataset.checkpoint, fit_result)
        if checkpoint is None and not changed_settings:
            checkpoint = _automatic_checkpoint(current.checkpoint, fit_result)
        last_valid_result = fit_result
    automation = replace(
        prepared_dataset.automation,
        status=status,
        statistics_member=status is AutomaticStatus.PASSED,
        reason=_automatic_reason(
            status,
            (
                prepared_dataset.automation.reason
                if status is AutomaticStatus.PASSED
                else reason or prepared_dataset.automation.reason
            ),
            prepared_dataset.automation.role,
        ),
    )
    dataset = replace(
        prepared_dataset,
        automation=automation,
        last_valid_result=last_valid_result,
        checkpoint=checkpoint,
    )
    return dataset, DatasetFitResult(dataset.dataset_id, fit_result)


def _commit_automatic_result(
    working: XrrProject,
    index: int,
    previous_prepared: PreparedDatasetFit | None,
    result: AutomaticPreparedResult,
    *,
    refining: bool,
) -> tuple[XrrProject, DatasetFitResult]:
    """Publish one independent automatic result after building its dataset."""

    dataset, published = _automatic_result_dataset(
        working.datasets[index], previous_prepared, result, refining=refining
    )
    return _replace_dataset(working, index, dataset), published


def _automatic_failure_dataset(
    current: DatasetProject,
    original: DatasetProject,
    error: BaseException,
) -> tuple[DatasetProject, DatasetFitResult]:
    """Build a row-level automatic failure without publishing a partial project.

    The exception type and message become both warning and automation reason.
    """

    fit_result = _failure_result(original, error)
    message = f"{type(error).__name__}: {error}"
    automation = replace(
        current.automation,
        status=AutomaticStatus.FAILED,
        statistics_member=False,
        reason=message,
    )
    dataset = replace(
        current,
        automation=automation,
        last_valid_result=None,
        checkpoint=None,
    )
    return dataset, DatasetFitResult(dataset.dataset_id, fit_result)


def _commit_automatic_failure(
    working: XrrProject,
    index: int,
    original: DatasetProject,
    error: BaseException,
) -> tuple[XrrProject, DatasetFitResult]:
    """Publish one independent automatic failure without a stale candidate."""

    dataset, published = _automatic_failure_dataset(working.datasets[index], original, error)
    return _replace_dataset(working, index, dataset), published
