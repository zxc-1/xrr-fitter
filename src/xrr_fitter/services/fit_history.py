"""Service boundary for qualified fit history."""

from __future__ import annotations

from collections.abc import Iterable

from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.model.fit_history import FitHistoryRecord


def fit_history_configured() -> bool:
    """Check explicit configuration only, without probing or creating a directory."""
    return HistoryStore.from_environment().root is not None


def list_fit_history(*, signature: str | None = None) -> tuple[FitHistoryRecord, ...]:
    """Inspect anonymous matching evidence, including records excluded from reuse."""
    return HistoryStore.from_environment(write_enabled=False).read(signature=signature)


def exclude_fit_history(record_id: str) -> bool:
    """Permanently exclude one local record, including all its joint members."""
    return HistoryStore.from_environment().exclude(record_id)


def delete_fit_history(record_id: str, *, confirmed: bool = False) -> bool:
    """Delete one local record only after explicit confirmation of its scope."""
    return HistoryStore.from_environment().delete(record_id, confirmed=confirmed)


def rebuild_fit_history_index() -> int:
    """Rebuild the local signature index and return the number of indexed records."""
    return HistoryStore.from_environment().rebuild_index()


def eligible(*, status, quality, trusted, evidence_complete, preview, excluded) -> bool:
    return (
        status == "complete"
        and quality == "passed"
        and trusted is True
        and evidence_complete is True
        and preview is False
        and excluded is False
    )


def publish(store: HistoryStore, record: FitHistoryRecord) -> bool:
    if not isinstance(record, FitHistoryRecord):
        return False
    if not eligible(
        status=record.status,
        quality=record.quality,
        trusted=record.trusted,
        evidence_complete=record.evidence_complete,
        preview=record.preview,
        excluded=record.excluded,
    ):
        return False
    return store.publish(record)


def qualified(store: HistoryStore, *, signature: str | None = None) -> tuple[FitHistoryRecord, ...]:
    records = store.read() if signature is None else store.read(signature=signature)
    return tuple(record for record in records if eligible(**_eligibility(record)))


def _eligibility(record: FitHistoryRecord) -> dict[str, object]:
    return {
        "status": record.status,
        "quality": record.quality,
        "trusted": record.trusted,
        "evidence_complete": record.evidence_complete,
        "preview": record.preview,
        "excluded": record.excluded,
    }


def select_by_signature(records: Iterable[FitHistoryRecord], signature: str) -> tuple[FitHistoryRecord, ...]:
    return tuple(
        record
        for record in records
        if record.model_signature.get("key") == signature and eligible(**_eligibility(record))
    )
