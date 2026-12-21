"""Immutable, JSON-shaped values used by the local fit history."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import isfinite
from typing import Any

QUALITY_VERSION = "quality-gate-v2"


def _mapping(value: object, name: str) -> dict[str, Any]:
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        raise TypeError(f"{name} must be a string-keyed mapping")
    return dict(value)


def _text(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    return value


def _validate_flags(record: FitHistoryRecord) -> None:
    if not isinstance(record.trusted, bool) or not isinstance(record.evidence_complete, bool):
        raise TypeError("trusted and evidence_complete must be bool")
    if not isinstance(record.preview, bool) or not isinstance(record.excluded, bool):
        raise TypeError("preview and excluded must be bool")


def _validate_parameters(record: FitHistoryRecord) -> None:
    parameters = _mapping(record.parameters, "parameters")
    if any(not isinstance(value, (int, float)) or isinstance(value, bool) for value in parameters.values()):
        raise TypeError("parameters must contain finite numeric values")
    if any(not isfinite(float(value)) for value in parameters.values()):
        raise ValueError("parameters must contain finite numeric values")
    object.__setattr__(record, "parameters", {key: float(value) for key, value in parameters.items()})


def _validate_metadata(record: FitHistoryRecord) -> None:
    metadata = _mapping(record.parameter_metadata, "parameter_metadata")
    if any(not isinstance(value, dict) for value in metadata.values()):
        raise TypeError("parameter_metadata must contain mappings")
    object.__setattr__(record, "parameter_metadata", {key: dict(value) for key, value in metadata.items()})


def _validate_names(record: FitHistoryRecord) -> None:
    for name in ("members", "shared_parameters", "local_parameters"):
        values = tuple(getattr(record, name))
        if any(not isinstance(value, str) or not value for value in values):
            raise TypeError(f"{name} must contain nonempty strings")
        if len(values) != len(set(values)):
            raise ValueError(f"{name} must be unique")
        object.__setattr__(record, name, values)


@dataclass(frozen=True, slots=True)
class FitHistoryRecord:
    """A completed model snapshot suitable for local matching.

    The record deliberately contains summaries and parameter declarations only.
    Raw curves, source paths and executable objects do not belong in this value.
    """

    record_id: str
    run_id: str
    model_signature: dict[str, Any]
    parameters: dict[str, float]
    parameter_metadata: dict[str, dict[str, Any]]
    matching_features: dict[str, Any]
    quality_summary: dict[str, Any]
    source_summary: dict[str, Any]
    status: str
    quality: str
    trusted: bool
    evidence_complete: bool
    algorithm_version: str
    quality_version: str
    kind: str = "single"
    import_batch_id: str | None = None
    members: tuple[str, ...] = ()
    shared_parameters: tuple[str, ...] = ()
    local_parameters: tuple[str, ...] = ()
    constraints: dict[str, Any] = field(default_factory=dict)
    preview: bool = False
    excluded: bool = False

    def __post_init__(self) -> None:
        _text(self.record_id, "record_id")
        _text(self.run_id, "run_id")
        _text(self.status, "status")
        _text(self.quality, "quality")
        _text(self.algorithm_version, "algorithm_version")
        _text(self.quality_version, "quality_version")
        if self.kind not in {"single", "joint"}:
            raise ValueError("kind must be single or joint")
        _validate_flags(self)
        object.__setattr__(self, "model_signature", _mapping(self.model_signature, "model_signature"))
        object.__setattr__(self, "matching_features", _mapping(self.matching_features, "matching_features"))
        object.__setattr__(self, "quality_summary", _mapping(self.quality_summary, "quality_summary"))
        object.__setattr__(self, "source_summary", _mapping(self.source_summary, "source_summary"))
        object.__setattr__(self, "constraints", _mapping(self.constraints, "constraints"))
        _validate_parameters(self)
        _validate_metadata(self)
        _validate_names(self)
        if self.kind == "joint" and len(self.members) < 2:
            raise ValueError("joint history records require at least two members")

    @property
    def idempotency_key(self) -> tuple[str, str, tuple[str, ...]]:
        return self.run_id, self.kind, self.members

    def to_dict(self) -> dict[str, Any]:
        return {
            "record_id": self.record_id,
            "run_id": self.run_id,
            "model_signature": self.model_signature,
            "parameters": self.parameters,
            "parameter_metadata": self.parameter_metadata,
            "matching_features": self.matching_features,
            "quality_summary": self.quality_summary,
            "source_summary": self.source_summary,
            "status": self.status,
            "quality": self.quality,
            "trusted": self.trusted,
            "evidence_complete": self.evidence_complete,
            "algorithm_version": self.algorithm_version,
            "quality_version": self.quality_version,
            "kind": self.kind,
            "import_batch_id": self.import_batch_id,
            "members": list(self.members),
            "shared_parameters": list(self.shared_parameters),
            "local_parameters": list(self.local_parameters),
            "constraints": self.constraints,
            "preview": self.preview,
            "excluded": self.excluded,
        }

    @classmethod
    def from_dict(cls, value: object) -> FitHistoryRecord:
        if not isinstance(value, dict):
            raise ValueError("history record must be a JSON object")
        required = {
            "record_id",
            "run_id",
            "model_signature",
            "parameters",
            "parameter_metadata",
            "matching_features",
            "quality_summary",
            "source_summary",
            "status",
            "quality",
            "trusted",
            "evidence_complete",
            "algorithm_version",
            "quality_version",
            "kind",
            "import_batch_id",
            "members",
            "shared_parameters",
            "local_parameters",
            "constraints",
            "preview",
            "excluded",
        }
        if set(value) != required:
            raise ValueError("invalid history record fields")
        return cls(**value)
