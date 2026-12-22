"""Validate the binding of an export to a persisted dataset and candidate.

The source, mask and candidate arrays must describe the same observations.
An inference report, in contrast, may legitimately belong to another candidate:
serializers retain the selected curve and explain why the report is absent.
"""

from pathlib import PurePosixPath

from xrr_fitter.model.analysis import FitResult, UncertaintyReport
from xrr_fitter.model.data import PreparedData
from xrr_fitter.model.fitting import FitCandidate
from xrr_fitter.model.project import DatasetProject, XrrProject


def _mapping_pairs(values: object) -> tuple[tuple[str, str], ...]:
    mapping = tuple(tuple(value) for value in values)
    if any(len(value) != 2 or not all(value) for value in mapping):
        raise ValueError("directory_mapping must contain nonempty pairs")
    return mapping


def _validate_mapping_uniqueness(mapping: tuple[tuple[str, str], ...]) -> None:
    identifiers = tuple(value[0] for value in mapping)
    directories = tuple(value[1] for value in mapping)
    if len(identifiers) != len(set(identifiers)) or len(directories) != len(set(directories)):
        raise ValueError("directory_mapping values must be unique")


def _direct_child(directory: str) -> bool:
    path = PurePosixPath(directory)
    return path.name == directory and directory not in {".", ".."} and "\\" not in directory


def directory_mapping(project: XrrProject, values: object) -> tuple[tuple[str, str], ...]:
    mapping = _mapping_pairs(values)
    _validate_mapping_uniqueness(mapping)
    if any(not _direct_child(value[1]) for value in mapping):
        raise ValueError("dataset directories must be direct relative children")
    expected = tuple(value.dataset_id for value in project.datasets)
    if tuple(value[0] for value in mapping) != expected:
        raise ValueError("directory_mapping must follow project dataset order")
    return mapping


def validate_source(project: XrrProject, dataset: DatasetProject, data: PreparedData) -> None:
    if not isinstance(project, XrrProject):
        raise TypeError("project must be an XrrProject")
    if not isinstance(dataset, DatasetProject):
        raise TypeError("dataset must be a DatasetProject")
    if not isinstance(data, PreparedData):
        raise TypeError("data must be PreparedData")
    if not any(value is dataset for value in project.datasets):
        raise ValueError("dataset must belong to project")
    _validate_data_identity(dataset, data)


def _validate_data_identity(dataset: DatasetProject, data: PreparedData) -> None:
    if data.source_sha256 != dataset.source_sha256:
        raise ValueError("prepared data source hash does not match dataset")
    if data.beam != dataset.beam:
        raise ValueError("prepared data beam does not match dataset")
    if tuple(map(bool, data.fit_mask)) != dataset.fit_mask:
        raise ValueError("prepared data fit mask does not match dataset")


def validate_selection(result: FitResult, selected: FitCandidate, data: PreparedData) -> None:
    if not isinstance(selected, FitCandidate):
        raise TypeError("selected must be a FitCandidate")
    if not any(value is selected for value in result.candidates):
        raise ValueError("selected candidate must belong to persisted result")
    if selected.qz_a_inv.size != data.two_theta_deg.size:
        raise ValueError("selected candidate arrays do not align with prepared data")


def mcmc_absent_reason(report: UncertaintyReport | None, selected: str) -> str | None:
    if report is None or report.mcmc is None:
        return None
    owner = report.mcmc.candidate_id
    if owner != selected:
        return f"mcmc candidate mismatch: selected={selected}, owner={owner}"
    return None


def uncertainty_absent_reason(report: UncertaintyReport | None, selected: str) -> str | None:
    if report is None:
        return "uncertainty not estimated for this fit result"
    if report.candidate_id is None:
        return f"uncertainty candidate is unowned: selected={selected}"
    if report.candidate_id != selected:
        return f"uncertainty candidate mismatch: selected={selected}, owner={report.candidate_id}"
    sampling = report.bootstrap_evidence
    if sampling is not None and sampling.candidate_id not in (None, selected):
        return f"bootstrap candidate mismatch: selected={selected}, owner={sampling.candidate_id}"
    return None
