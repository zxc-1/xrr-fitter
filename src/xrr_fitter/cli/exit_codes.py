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


def fit_exit_code(result: api.ProjectFitResult) -> int:
    """Derive the process exit code from a published project fit result."""
    if result.cancelled:
        return cancelled_exit_code()
    if result.mode == "automatic":
        datasets = {item.dataset_id: item for item in result.updated_project.datasets}
        passed = bool(result.datasets) and all(
            item.dataset_id in datasets and datasets[item.dataset_id].automation.status is api.AutomaticStatus.PASSED
            for item in result.datasets
        )
        return SUCCESS if passed else NOT_CONVERGED
    return worst_exit_code(item.fit_result.confidence for item in result.datasets)


def validation_exit_code(validation: api.ProjectValidation) -> int:
    """Map a source validation onto success or the stale-source code."""
    return SUCCESS if validation.valid else STALE_SOURCE
