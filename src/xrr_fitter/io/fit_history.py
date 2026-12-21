"""Strict local JSON persistence for fit history records."""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

from xrr_fitter.io.history_snapshot import SCHEMA_VERSION, encode_record, hydrate_record, snapshot_path
from xrr_fitter.io.project_codec import atomic_replace_bytes
from xrr_fitter.model.fit_history import FitHistoryRecord

PublicationKey = tuple[str, str, tuple[str, ...]]


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


@contextmanager
def _staged(path: Path, encoded: bytes) -> Iterator[str]:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".history-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        yield temporary
    finally:
        Path(temporary).unlink(missing_ok=True)


def _publish_once(staging: ExitStack, path: Path, encoded: bytes) -> bool:
    temporary = staging.enter_context(_staged(path, encoded))
    try:
        os.link(temporary, path)
    except FileExistsError:
        if path.is_symlink() or path.read_bytes() != encoded:
            raise ValueError("history idempotency collision") from None
        return False
    return True


def _checked(path: Path) -> Path:
    if path.is_symlink():
        raise ValueError(f"unexpected symlink in history directory: {path}")
    return path


@contextmanager
def _writer(root: Path) -> Iterator[None]:
    # All mutations, including index maintenance, share a crash-released OS lock.
    root.mkdir(parents=True, exist_ok=True)
    with _checked(root / ".history.lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        yield


def _receipt(path: Path) -> Path:
    # Only the application publication path writes this ledger. The enclosing
    # directory must itself be trusted; a JSON checksum is not an attestation.
    return _checked(path.parent.parent / "published") / path.stem


def _partition(root: Path, signature: object) -> Path:
    key = sha256(_canonical(signature)).hexdigest()
    return _checked(_checked(root / "index") / key)


def _reference(path: Path, record: FitHistoryRecord) -> Path:
    signature = record.model_signature.get("key", record.model_signature)
    return _partition(path.parent.parent, signature) / f"{path.stem}.ref"


def _reference_data(ref: Path, digest: bytes) -> bytes:
    return ref.parent.name.encode("ascii") + b":" + digest


def _revocation(path: Path) -> Path:
    return _checked(_checked(path.parent.parent / "revoked") / path.stem)


def _publish_record(path: Path, record: FitHistoryRecord) -> bool:
    ref = _reference(path, record)
    payload, snapshot_ref, snapshot = encode_record(record.to_dict())
    payload["integrity"] = sha256(_canonical(payload)).hexdigest()
    digest = payload["integrity"].encode("ascii")
    encoded = _canonical(payload) + b"\n"
    # The final link commits the entire group. Unlink staging files only after
    # commit or rollback, so cleanup errors cannot detach a visible receipt.
    with ExitStack() as staging, ExitStack() as rollback:
        if _publish_once(staging, snapshot_path(path.parent.parent, snapshot_ref), snapshot):
            rollback.callback(_remove_unreferenced_snapshot, path.parent, snapshot_ref)
        for target, data in ((_receipt(path), digest), (ref, _reference_data(ref, digest))):
            if _publish_once(staging, target, data):
                rollback.callback(target.unlink)
        created = _publish_once(staging, path, encoded)
        rollback.pop_all()
        return created


def _references(root: Path) -> Iterator[Path]:
    index = _checked(root / "index")
    if not index.exists():
        return
    for directory in index.iterdir():
        if _checked(directory).is_dir():
            yield from (ref for ref in directory.iterdir() if ref.suffix == ".ref")


def _remove_references(path: Path) -> bool:
    removed = False
    for ref in _references(path.parent.parent):
        if ref.stem == path.stem:
            ref.unlink()
            removed = True
    return removed


def _indexed_paths(root: Path, paths: dict[str, Path], partition: Path) -> Iterator[tuple[Path, Path, bytes]]:
    indexed = set()
    for ref in _references(root):
        if ref.stem in indexed:
            raise ValueError(f"duplicate history index reference: {ref}")
        path = paths.pop(ref.stem, None)
        if path is None:
            continue  # No committed JSON, so the reference cannot supply a candidate.
        indexed.add(ref.stem)
        data = _checked(ref).read_bytes()
        if not data.startswith(_reference_data(ref, b"")):
            raise ValueError(f"invalid history index partition: {ref}")
        if ref.parent == partition:
            yield path, ref, data


def _verify_receipt(receipt: Path, expected: str) -> None:
    if receipt.is_symlink() or not receipt.is_file() or receipt.read_bytes() != expected.encode("ascii"):
        raise ValueError("missing or invalid history publication receipt")


def _reject_constant(token: str):
    raise ValueError(f"invalid history number: {token}")


def _read_envelope(path: Path) -> tuple[int, dict, str]:
    try:
        value = json.loads(_checked(path).read_text(encoding="utf-8"), parse_constant=_reject_constant)
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read history record {path}: {exc}") from exc
    if (
        not isinstance(value, dict)
        or type(value.get("schema_version")) is not int
        or value.get("schema_version") not in (1, SCHEMA_VERSION)
    ):
        raise ValueError(f"unsupported history schema or malformed record: {path}")
    supplied = value.pop("integrity", None)
    expected = sha256(_canonical(value)).hexdigest()
    if supplied != expected:
        raise ValueError(f"history record integrity check failed: {path}")
    return value["schema_version"], value, expected


def _remove_unreferenced_snapshot(directory: Path, reference: str) -> None:
    # The caller holds the writer lock. Excluded runs still own their snapshots,
    # even though they no longer appear in the derived signature index.
    if _checked(directory).exists():
        for path in directory.iterdir():
            if path.suffix != ".json":
                continue
            version, envelope, _ = _read_envelope(path)
            if version == SCHEMA_VERSION and envelope.get("snapshot_ref") == reference:
                return
    snapshot_path(directory.parent, reference).unlink(missing_ok=True)


def _delete_record(path: Path) -> None:
    version, envelope, _ = _read_envelope(path)
    if version == 1:
        path.unlink()
        return
    # A failed last-owner cleanup must be retryable without undoing revocation.
    with _staged(path, path.read_bytes()) as backup:
        path.unlink()
        try:
            _remove_unreferenced_snapshot(path.parent, envelope["snapshot_ref"])
        except (OSError, ValueError):
            os.link(backup, path)
            raise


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

    def _record_dir(self) -> Path:
        if self.root is None:
            raise RuntimeError("history directory is not configured")
        return _checked(self.root / "records")

    def _path_for(self, record: FitHistoryRecord) -> Path:
        return self._publication_path(record.idempotency_key)

    def _publication_path(self, publication: PublicationKey) -> Path:
        key = sha256(_canonical(publication)).hexdigest()
        return self._record_dir() / f"{key}.json"

    def publish(self, record: FitHistoryRecord) -> bool:
        if not self.write_enabled or not isinstance(record, FitHistoryRecord):
            return False
        path = self._path_for(record)
        with _writer(path.parent.parent):
            if _revocation(path).exists():
                return False
            if _checked(path).exists():
                # Nested tuples (e.g. period candidates) round-trip as JSON arrays.
                if _canonical(self._read_path(path).to_dict()) != _canonical(record.to_dict()):
                    raise ValueError("history idempotency collision")
                return False
            return _publish_record(path, record)

    def read(self, *, signature: str | None = None) -> tuple[FitHistoryRecord, ...]:
        if not self.read_enabled:
            return ()
        directory = self._record_dir()
        if not directory.exists():
            return ()
        paths = {path.stem: path for path in directory.iterdir() if path.suffix == ".json"}
        records = (
            map(self._read_path, paths.values()) if signature is None else self._matching_records(paths, signature)
        )
        return tuple(sorted(records, key=lambda item: item.record_id))

    def _matching_records(self, paths: dict[str, Path], signature: str) -> Iterator[FitHistoryRecord]:
        root = self._record_dir().parent
        for path, ref, data in _indexed_paths(root, paths, _partition(root, signature)):
            record = self._read_path(path)
            if not record.excluded and data != _reference_data(ref, _receipt(path).read_bytes()):
                raise ValueError(f"invalid history index reference: {ref}")
            if _reference(path, record) != ref:
                raise ValueError(f"invalid history index reference: {ref}")
            yield record
        # Unindexed records (e.g. from an older library) remain discoverable on
        # a read-only volume without creating any files on lookup.
        for record in map(self._read_path, paths.values()):
            if record.model_signature.get("key") == signature:
                yield record

    def exclude(self, record_id: str) -> bool:
        """Withdraw a complete record, keeping it available for manual inspection."""
        return self._revoke(record_id, delete=False)

    def exclude_publication(self, record_id: str, publication: PublicationKey) -> bool:
        """Undo only this job's insertion, without loading unrelated records."""
        return self._revoke(record_id, delete=False, publication=publication)

    def delete(self, record_id: str, *, confirmed: bool = False) -> bool:
        if not isinstance(confirmed, bool):
            raise TypeError("confirmed must be boolean")
        return confirmed and self._revoke(record_id, delete=True)

    def _find_record(self, record_id: str) -> FitHistoryRecord | None:
        matches = [record for record in self.read() if record.record_id == record_id]
        if len(matches) > 1:
            raise ValueError("ambiguous history record id")
        return matches[0] if matches else None

    def _published_record(self, record_id: str, publication: PublicationKey) -> FitHistoryRecord | None:
        path = _checked(self._publication_path(publication))
        if not path.exists():
            return None
        record = self._read_path(path)
        if record.record_id != record_id or record.idempotency_key != publication:
            raise ValueError("history publication identity mismatch")
        return record

    def _revoke(self, record_id: str, *, delete: bool, publication: PublicationKey | None = None) -> bool:
        if not self.read_enabled or not self.write_enabled or not self._record_dir().exists():
            return False
        with _writer(self._record_dir().parent):
            record = (
                self._find_record(record_id) if publication is None else self._published_record(record_id, publication)
            )
            if record is None:
                return False
            path = self._path_for(record)
            # Moving the receipt first blocks delayed publication. If cleanup
            # fails, the remaining JSON is still inspectable, but never eligible.
            revoked = _revocation(path)
            if not revoked.exists():
                revoked.parent.mkdir(exist_ok=True)
                os.replace(_receipt(path), revoked)
            removed = _remove_references(path)
            if delete:
                _delete_record(path)
            return delete or not record.excluded or removed

    def rebuild_index(self) -> int:
        """Reconcile derived references only after validating all committed records."""
        if not self.read_enabled or not self.write_enabled or not self._record_dir().exists():
            return 0
        root = self._record_dir().parent
        with _writer(root):
            expected = self._expected_references()
            for ref, digest in expected.items():
                if _checked(ref).exists() and ref.read_bytes() == digest:
                    continue
                ref.parent.mkdir(parents=True, exist_ok=True)
                atomic_replace_bytes(ref, digest)
            for ref in set(_references(root)).difference(expected):
                ref.unlink()
            return len(expected)

    def _expected_references(self) -> dict[Path, bytes]:
        expected = {}
        for record in self.read():
            if not record.excluded:
                path = self._path_for(record)
                ref = _reference(path, record)
                expected[ref] = _reference_data(ref, _receipt(path).read_bytes())
        return expected

    def _read_path(self, path: Path) -> FitHistoryRecord:
        version, envelope, expected = _read_envelope(path)
        revoked = _revocation(path)
        excluded = revoked.exists()
        _verify_receipt(revoked if excluded else _receipt(path), expected)
        value = envelope.get("record")
        if version == SCHEMA_VERSION:
            value = hydrate_record(path.parent.parent, value, envelope.get("snapshot_ref"))
        record = FitHistoryRecord.from_dict(value)
        if path != self._path_for(record):
            raise ValueError("history record identity mismatch")
        return replace(record, excluded=True) if excluded else record
