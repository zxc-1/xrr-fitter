"""Content-addressed recipe snapshots for fit-history records."""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 2
SNAPSHOT_FIELDS = frozenset({"model_signature", "parameters", "parameter_metadata", "matching_features", "constraints"})


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def encode_record(value: dict[str, Any]) -> tuple[dict[str, Any], str, bytes]:
    snapshot = {key: value[key] for key in SNAPSHOT_FIELDS}
    record = {key: item for key, item in value.items() if key not in SNAPSHOT_FIELDS}
    content = _canonical(snapshot)
    reference = sha256(content).hexdigest()
    return {"schema_version": SCHEMA_VERSION, "record": record, "snapshot_ref": reference}, reference, content


def snapshot_path(root: Path, reference: str) -> Path:
    if len(reference) != 64 or any(char not in "0123456789abcdef" for char in reference):
        raise ValueError("invalid history snapshot reference")
    path = root / "snapshots" / f"{reference}.json"
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError(f"unexpected symlink in history snapshot: {path}")
    return path


def hydrate_record(root: Path, record: object, reference: object) -> dict[str, Any]:
    if not isinstance(record, dict) or not isinstance(reference, str):
        raise ValueError("malformed history snapshot reference")
    path = snapshot_path(root, reference)
    try:
        content = path.read_bytes()
        if sha256(content).hexdigest() != reference:
            raise ValueError("history snapshot integrity check failed")
        snapshot = json.loads(content, parse_constant=_reject_constant)
    except (OSError, ValueError) as exc:
        raise ValueError(f"history snapshot integrity check failed: {path}: {exc}") from exc
    if not isinstance(snapshot, dict) or set(snapshot) != SNAPSHOT_FIELDS or _canonical(snapshot) != content:
        raise ValueError(f"malformed history snapshot: {path}")
    if SNAPSHOT_FIELDS.intersection(record):
        raise ValueError("malformed history snapshot record")
    return {**record, **snapshot}


def _reject_constant(token: str) -> None:
    raise ValueError(f"invalid history snapshot number: {token}")
