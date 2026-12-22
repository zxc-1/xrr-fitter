"""The CLI exit-code contract for unattended orchestration."""

from __future__ import annotations

from collections.abc import Iterable

import xrr_fitter.api as api

SUCCESS = 0
NOT_CONVERGED = 1
INVALID_INPUT = 2
STALE_SOURCE = 3

CONFIDENCE_CODES = {
    api.ConfidenceClass.TRUSTED: SUCCESS,
    api.ConfidenceClass.CORRELATED: SUCCESS,
    api.ConfidenceClass.MULTIPLE: NOT_CONVERGED,
    api.ConfidenceClass.UNTRUSTED: NOT_CONVERGED,
}


def confidence_exit_code(confidence: api.ConfidenceClass) -> int:
    """Map one published confidence class onto its exit code."""
    return CONFIDENCE_CODES[confidence]


def worst_exit_code(values: Iterable[api.ConfidenceClass]) -> int:
    """Return the least favourable exit code across every dataset."""
    return max((confidence_exit_code(item) for item in values), default=SUCCESS)


def cancelled_exit_code() -> int:
    """Report a cancelled run as unconverged rather than successful."""
    return NOT_CONVERGED


def unpublished_automatic_issues(
    result: api.ProjectFitResult, *, import_batch_id: str | None = None
) -> tuple[api.DatasetProject, ...]:
    """Include terminal failures across the requested batch or the whole project."""
    published = {item.dataset_id for item in result.datasets}
    return tuple(
        item
        for item in result.updated_project.datasets
        if item.dataset_id not in published
        and item.automation.role is not api.AutomaticRole.MANUAL
        and (import_batch_id is None or item.automation.import_batch_id == import_batch_id)
        and item.automation.status is not api.AutomaticStatus.PASSED
    )


def _automatic_exit_code(result: api.ProjectFitResult, import_batch_id: str | None) -> int:
    statuses = {item.dataset_id: item.automation.status for item in result.updated_project.datasets}
    if any(statuses.get(item.dataset_id) is not api.AutomaticStatus.PASSED for item in result.datasets):
        return NOT_CONVERGED
    return NOT_CONVERGED if unpublished_automatic_issues(result, import_batch_id=import_batch_id) else SUCCESS


def fit_exit_code(result: api.ProjectFitResult, *, import_batch_id: str | None = None) -> int:
    """Derive the process exit code from a published project fit result."""
    if result.cancelled:
        return cancelled_exit_code()
    if not result.datasets:
        return NOT_CONVERGED
    if result.mode == "automatic":
        return _automatic_exit_code(result, import_batch_id)
    if any(item.residual_review_reasons for item in result.datasets):
        return NOT_CONVERGED
    return worst_exit_code(item.fit_result.confidence for item in result.datasets)


def validation_exit_code(validation: api.ProjectValidation) -> int:
    """Map a source validation onto success or the stale-source code."""
    return SUCCESS if validation.valid else STALE_SOURCE
