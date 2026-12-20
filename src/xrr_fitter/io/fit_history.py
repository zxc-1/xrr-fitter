"""Strict local JSON persistence for fit history records."""

from __future__ import annotations

import json
import os
import tempfile
from hashlib import sha256
from pathlib import Path

from xrr_fitter.model.fit_history import FitHistoryRecord

SCHEMA_VERSION = 1


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _publish_once(path: Path, encoded: bytes) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".history-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary, path)
        except FileExistsError:
            if path.is_symlink() or path.read_bytes() != encoded:
                raise ValueError("history idempotency collision") from None
            return False
        return True
    finally:
        os.unlink(temporary)


def _receipt(path: Path) -> Path:
    # Only the application publication path writes this ledger. The enclosing
    # directory must itself be trusted; a JSON checksum is not an attestation.
    return path.parent.parent / "published" / path.stem


def _verify_receipt(path: Path, expected: str) -> None:
    receipt = _receipt(path)
    if (
        path.is_symlink()
        or receipt.is_symlink()
        or not receipt.is_file()
        or receipt.read_bytes() != expected.encode("ascii")
    ):
        raise ValueError("missing or invalid history publication receipt")


def _reject_constant(token: str):
    raise ValueError(f"invalid history number: {token}")


class HistoryStore:
    """Read and write only inside an explicitly supplied history directory."""

    def __init__(self, root: Path | None, *, read_enabled: bool = True, write_enabled: bool = True) -> None:
        self.root = root
        if not isinstance(read_enabled, bool) or not isinstance(write_enabled, bool):
            raise TypeError("history_read and history_write must be boolean")
        self.read_enabled = read_enabled and root is not None
        self.write_enabled = write_enabled and root is not None

    @classmethod
    def from_environment(cls, *, read_enabled: bool = True, write_enabled: bool = True) -> HistoryStore:
        value = os.environ.get("XRR_HISTORY_DIR")
        return cls(Path(value) if value else None, read_enabled=read_enabled, write_enabled=write_enabled)

    def _record_dir(self) -> Path | None:
        return None if self.root is None else self.root / "records"

    def _path_for(self, record: FitHistoryRecord) -> Path:
        directory = self._record_dir()
        if directory is None:
            raise RuntimeError("history directory is not configured")
        key = sha256(_canonical(record.idempotency_key)).hexdigest()
        return directory / f"{key}.json"

    def publish(self, record: FitHistoryRecord) -> bool:
        if not self.write_enabled or not isinstance(record, FitHistoryRecord):
            return False
        path = self._path_for(record)
        payload = {"schema_version": SCHEMA_VERSION, "record": record.to_dict()}
        payload["integrity"] = sha256(_canonical(payload)).hexdigest()
        encoded = _canonical(payload) + b"\n"
        _publish_once(_receipt(path), payload["integrity"].encode("ascii"))
        return _publish_once(path, encoded)

    def read(self) -> tuple[FitHistoryRecord, ...]:
        if not self.read_enabled:
            return ()
        directory = self._record_dir()
        if directory is None or not directory.exists():
            return ()
        records = tuple(self._read_path(path) for path in sorted(directory.iterdir()) if path.suffix == ".json")
        return tuple(sorted(records, key=lambda item: item.record_id))

    def _read_path(self, path: Path) -> FitHistoryRecord:
        try:
            value = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_constant)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"cannot read history record {path}: {exc}") from exc
        if (
            not isinstance(value, dict)
            or type(value.get("schema_version")) is not int
            or value.get("schema_version") != SCHEMA_VERSION
        ):
            raise ValueError(f"unsupported history schema or malformed record: {path}")
        supplied = value.get("integrity")
        unsigned = {key: item for key, item in value.items() if key != "integrity"}
        expected = sha256(_canonical(unsigned)).hexdigest()
        if supplied != expected:
            raise ValueError(f"history record integrity check failed: {path}")
        _verify_receipt(path, expected)
        record = FitHistoryRecord.from_dict(value.get("record"))
        if path != self._path_for(record):
            raise ValueError("history record identity mismatch")
        return record
