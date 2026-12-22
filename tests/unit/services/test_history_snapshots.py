from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest
from tests.unit.services.test_history_storage import history_record

from xrr_fitter.io.fit_history import HistoryStore, _canonical
from xrr_fitter.io.history_snapshot import encode_record
from xrr_fitter.services.fit_history import qualified


def test_runs_share_one_recipe_snapshot_without_sharing_run_metadata(tmp_path):
    store = HistoryStore(tmp_path)
    first = history_record("first")
    second = history_record("second")

    assert store.publish(first)
    assert store.publish(second)

    paths = tuple((tmp_path / "records").glob("*.json"))
    snapshots = tuple((tmp_path / "snapshots").glob("*.json"))
    envelopes = tuple(json.loads(path.read_bytes()) for path in paths)
    assert len(snapshots) == 1
    assert {item["snapshot_ref"] for item in envelopes} == {snapshots[0].stem}
    assert store.read() == tuple(sorted((first, second), key=lambda item: item.record_id))


def test_deleting_one_run_keeps_snapshot_until_last_reference_is_deleted(tmp_path):
    store = HistoryStore(tmp_path)
    first = history_record("first")
    second = history_record("second")
    store.publish(first)
    store.publish(second)
    (snapshot,) = (tmp_path / "snapshots").glob("*.json")

    assert store.delete(first.record_id, confirmed=True)
    assert snapshot.is_file()
    assert store.read() == (second,)
    assert store.delete(second.record_id, confirmed=True)
    assert not snapshot.exists()


def test_corrupt_shared_snapshot_is_rejected_without_repair(tmp_path):
    store = HistoryStore(tmp_path)
    first = history_record("first")
    second = history_record("second")
    store.publish(first)
    store.publish(second)
    (snapshot,) = (tmp_path / "snapshots").glob("*.json")
    snapshot.write_bytes(b'{"parameters":{}}')

    with pytest.raises(ValueError, match="snapshot.*integrity"):
        store.read()
    with pytest.raises(ValueError, match="snapshot.*integrity"):
        store.rebuild_index()


def _write_inline(store, record):
    envelope = {"schema_version": 1, "record": record.to_dict()}
    envelope["integrity"] = sha256(_canonical(envelope)).hexdigest()
    path = store._path_for(record)
    path.parent.mkdir(parents=True)
    path.write_bytes(_canonical(envelope) + b"\n")
    receipt = store.root / "published" / path.stem
    receipt.parent.mkdir()
    receipt.write_text(envelope["integrity"], encoding="ascii")


def test_valid_v1_inline_record_remains_readable(tmp_path):
    store = HistoryStore(tmp_path)
    record = history_record("legacy")
    _write_inline(store, record)
    assert store.read() == (record,)
    assert not store.publish(record)


def test_inline_record_never_owns_a_snapshot_with_coincident_contents(tmp_path):
    store = HistoryStore(tmp_path)
    legacy = history_record("legacy")
    _write_inline(store, legacy)
    _, reference, content = encode_record(legacy.to_dict())
    snapshot = tmp_path / "snapshots" / f"{reference}.json"
    snapshot.parent.mkdir()
    snapshot.write_bytes(content)

    assert store.delete(legacy.record_id, confirmed=True)
    assert snapshot.read_bytes() == content


@pytest.mark.parametrize("action", ["read", "lookup", "publish", "delete", "rebuild"])
def test_snapshot_directory_symlink_never_redirects_history_operations(tmp_path, action):
    root = tmp_path / "library"
    store = HistoryStore(root)
    row = history_record()
    store.publish(row)
    snapshots = root / "snapshots"
    outside = snapshots.rename(tmp_path / "outside")
    snapshots.symlink_to(outside, target_is_directory=True)
    (original,) = outside.iterdir()
    before = original.read_bytes()
    operations = {
        "read": store.read,
        "lookup": lambda: store.read(signature="film"),
        "publish": lambda: store.publish(history_record("new", signature="different")),
        "delete": lambda: store.delete(row.record_id, confirmed=True),
        "rebuild": store.rebuild_index,
    }
    with pytest.raises(ValueError, match="symlink"):
        operations[action]()
    assert tuple(outside.iterdir()) == (original,)
    assert original.read_bytes() == before
    snapshots.unlink()
    outside.rename(snapshots)
    assert qualified(store) == (row,)


def test_dangling_snapshot_directory_symlink_is_rejected_before_staging(tmp_path):
    missing = tmp_path / "missing"
    (tmp_path / "snapshots").symlink_to(missing, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        HistoryStore(tmp_path).publish(history_record())
    assert not missing.exists()


def _fail_link(monkeypatch, root, stage):
    link = os.link

    def publish(source, target):
        if Path(target).relative_to(root).parts[0] == stage:
            raise OSError("publication interrupted")
        return link(source, target)

    monkeypatch.setattr(os, "link", publish)


@pytest.mark.parametrize("stage", ["snapshots", "published", "index", "records"])
@pytest.mark.parametrize("shared", [False, True])
def test_failed_publication_removes_only_its_own_new_files(tmp_path, monkeypatch, stage, shared):
    store = HistoryStore(tmp_path)
    accepted = history_record("accepted")
    store.publish(accepted)
    incoming = history_record("incoming", signature="film" if shared else "other")
    before = _files(tmp_path)
    with monkeypatch.context() as patch:
        _fail_link(patch, tmp_path, stage)
        with pytest.raises(OSError, match="publication interrupted"):
            store.publish(incoming)
    assert _files(tmp_path) == before
    assert HistoryStore(tmp_path).read() == (accepted,)
    assert (store.publish(incoming), store.publish(incoming)) == (True, False)
    assert store.read() == (accepted, incoming)


def _files(root):
    return {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}


def test_failed_publish_keeps_a_recreated_snapshot_owned_by_another_run(tmp_path, monkeypatch):
    store = HistoryStore(tmp_path)
    original = history_record("original")
    store.publish(original)
    (snapshot,) = tmp_path.glob("snapshots/*.json")
    snapshot.unlink()
    with pytest.raises(ValueError, match="snapshot.*integrity"):
        store.read()
    with monkeypatch.context() as patch:
        _fail_link(patch, tmp_path, "records")
        with pytest.raises(OSError, match="publication interrupted"):
            store.publish(history_record("incoming"))
    assert qualified(store) == (original,)


def test_temp_cleanup_error_after_commit_never_detaches_the_receipt(tmp_path, monkeypatch):
    store = HistoryStore(tmp_path)
    row = history_record("committed")
    unlink = Path.unlink

    def deny(self, **kwargs):
        if self.parent == tmp_path / "records" and self.suffix == ".tmp":
            raise PermissionError("staging file in use")
        return unlink(self, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", deny)
        with pytest.raises(PermissionError, match="staging file in use"):
            store.publish(row)
    assert qualified(store, signature="film") == (row,)
    assert not store.publish(row)
    assert len(tuple(tmp_path.glob("index/*/*.ref"))) == 1


def test_snapshot_delete_failure_keeps_an_excluded_record_for_retry(tmp_path, monkeypatch):
    store = HistoryStore(tmp_path)
    row = history_record()
    store.publish(row)
    (snapshot,) = tmp_path.glob("snapshots/*.json")
    unlink = Path.unlink

    def deny(self, **kwargs):
        if self == snapshot:
            raise PermissionError("snapshot locked")
        return unlink(self, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", deny)
        with pytest.raises(PermissionError, match="snapshot locked"):
            store.delete(row.record_id, confirmed=True)
    assert store.read() == (replace(row, excluded=True),)
    assert not store.publish(row)
    assert HistoryStore(tmp_path).delete(row.record_id, confirmed=True)
    assert not snapshot.exists()


def test_concurrent_publish_and_delete_preserve_excluded_and_active_owners(tmp_path):
    store = HistoryStore(tmp_path)
    first, second, third = (history_record(key) for key in ("a", "b", "c"))
    store.publish(first)
    store.publish(second)
    store.exclude(first.record_id)
    (snapshot,) = tmp_path.glob("snapshots/*.json")
    with ThreadPoolExecutor(max_workers=3) as pool:
        delete = pool.submit(store.delete, second.record_id, confirmed=True)
        writes = [pool.submit(HistoryStore(tmp_path).publish, third) for _ in range(2)]
        assert delete.result(timeout=5)
        assert sum(f.result(timeout=5) for f in writes) == 1
    assert qualified(store) == (third,)
    store.delete(third.record_id, confirmed=True)
    assert snapshot.is_file()
    assert store.read() == (replace(first, excluded=True),)
    store.delete(first.record_id, confirmed=True)
    assert not snapshot.exists()
