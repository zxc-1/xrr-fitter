"""Service boundary for qualified fit history."""

from __future__ import annotations

from collections.abc import Iterable

from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.model.fit_history import FitHistoryRecord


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


def qualified(store: HistoryStore) -> tuple[FitHistoryRecord, ...]:
    return tuple(record for record in store.read() if eligible(**_eligibility(record)))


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
