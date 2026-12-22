"""Persistence boundaries for the local, explicitly configured recipe library."""

from __future__ import annotations

import errno
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import pytest

from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.model.fit_history import FitHistoryRecord
from xrr_fitter.services.fit_history import publish, qualified


def history_record(identifier="one", *, signature="film", members=()):
    return FitHistoryRecord(
        record_id=identifier,
        run_id=f"run-{identifier}",
        kind="joint" if len(members) > 1 else "single",
        members=members,
        model_signature={"key": signature, "payload": {"layers": ["Mo", "Si"]}},
        parameters={"mo.thickness": 28.0},
        parameter_metadata={"mo.thickness": {"unit": "A"}},
        matching_features={"q_min": 0.01, "q_max": 0.42, "noise_model": "robust_log"},
        quality_summary={"objective": 1.2},
        source_summary={"measurement_id": f"measurement-{identifier}"},
        status="complete",
        quality="passed",
        trusted=True,
        evidence_complete=True,
        algorithm_version="algorithm-test",
        quality_version="quality-test",
    )


def _refs(root):
    return sorted((root / "index").glob("*/*.ref"))


def _publish_concurrently(tmp_path, records):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return sum(pool.map(lambda row: publish(HistoryStore(tmp_path), row), records * 3))


def test_parallel_publish_builds_one_ref_per_run_in_physical_partitions(tmp_path):
    records = [history_record(str(i), signature=f"../film/{i % 2}") for i in range(8)]
    assert _publish_concurrently(tmp_path, records) == len(records)
    refs = _refs(tmp_path)
    assert (len(refs), len({ref.parent for ref in refs})) == (len(records), 2)
    assert not (tmp_path / "film").exists()
    store = HistoryStore(tmp_path, write_enabled=False)
    assert qualified(store, signature="../film/1") == tuple(records[1::2])
    assert (qualified(store, signature="missing"), store.read()) == ((), tuple(records))


def test_signature_query_only_decodes_its_partition_and_rechecks_receipts(tmp_path):
    store = HistoryStore(tmp_path)
    first = history_record()
    store.publish(first)
    (receipt,) = (tmp_path / "published").iterdir()
    store.publish(history_record("second", signature="other"))
    receipt.unlink()
    assert qualified(store, signature="other")[0].record_id == "second"
    with pytest.raises(ValueError, match="receipt"):
        qualified(store, signature="film")
    with pytest.raises(ValueError, match="receipt"):
        store.rebuild_index()
    assert len(_refs(tmp_path)) == 2


def test_index_rebuild_restores_missing_and_corrupt_refs_without_rewriting_records(tmp_path):
    store = HistoryStore(tmp_path)
    first, second = history_record(), history_record("second")
    store.publish(first)
    store.publish(second)
    before = {p: p.read_bytes() for p in tmp_path.glob("records/*.json")}
    original = {p: p.read_bytes() for p in _refs(tmp_path)}
    missing, corrupt = original
    missing.unlink()
    corrupt.write_bytes(b"partial")
    stale = corrupt.with_name("a" * 64 + ".ref")
    stale.write_bytes(b"stale")
    (tmp_path / "records" / ".history-crash.tmp").write_bytes(b"{")
    assert store.read() == (first, second)
    assert HistoryStore(tmp_path).rebuild_index() == 2
    assert {p: p.read_bytes() for p in _refs(tmp_path)} == original
    assert {p: p.read_bytes() for p in before} == before
    assert qualified(HistoryStore(tmp_path), signature="film") == (first, second)


@pytest.mark.parametrize("failed_dir", ["index", "records"])
def test_interrupted_joint_publish_never_exposes_half_a_group_and_can_retry(tmp_path, monkeypatch, failed_dir):
    store = HistoryStore(tmp_path)
    accepted = history_record()
    joint = history_record("group", members=("anon-1", "anon-2"))
    store.publish(accepted)
    link = os.link

    def fail_publication(source, target):
        if failed_dir in Path(target).relative_to(tmp_path).parts:
            raise OSError(errno.ENOSPC, "disk full")
        link(source, target)

    with monkeypatch.context() as patch:
        patch.setattr(os, "link", fail_publication)
        with pytest.raises(OSError, match="disk full"):
            publish(store, joint)
    assert qualified(HistoryStore(tmp_path)) == (accepted,)
    assert len(_refs(tmp_path)) == len(list((tmp_path / "published").iterdir())) == 1
    assert not tuple(tmp_path.rglob("*.tmp"))
    assert (publish(store, joint), publish(store, joint)) == (True, False)
    assert len(_refs(tmp_path)) == len(tuple(tmp_path.glob("records/*.json"))) == 2
    assert qualified(HistoryStore(tmp_path), signature="film") == (joint, accepted)


def test_disabled_store_never_touches_existing_or_missing_libraries(tmp_path, monkeypatch):
    root = tmp_path / "missing"
    record = history_record()
    disabled = HistoryStore(root, read_enabled=False, write_enabled=False)
    with monkeypatch.context() as patch:
        patch.setattr(Path, "stat", lambda *_args, **_kwargs: pytest.fail("unexpected filesystem probe"))
        assert (disabled.publish(record), disabled.read(), disabled.rebuild_index()) == (False, (), 0)
        assert disabled.exclude(record.record_id) is False
        assert disabled.delete(record.record_id, confirmed=True) is False
    assert not root.exists()


def test_only_reading_never_repairs_index_or_modifies_records(tmp_path):
    root = tmp_path / "missing"
    record = history_record()
    writer = HistoryStore(root, read_enabled=False)
    assert (writer.publish(record), writer.read()) == (True, ())
    (ref,) = _refs(root)
    ref.unlink()
    reader = HistoryStore(root, write_enabled=False)
    assert (reader.read(), reader.rebuild_index()) == ((record,), 0)
    assert qualified(reader, signature="film") == (record,)
    assert not reader.publish(replace(record, run_id="new"))
    assert not ref.exists()


@pytest.mark.parametrize("duplicated", [False, True])
def test_wrong_partition_is_reported_even_if_the_requested_partition_is_empty(tmp_path, duplicated):
    store = HistoryStore(tmp_path)
    row = history_record()
    store.publish(row)
    (ref,) = _refs(tmp_path)
    wrong = ref.parent.parent / ("f" * 64) / ref.name
    wrong.parent.mkdir()
    wrong.write_bytes(ref.read_bytes())
    if not duplicated:
        ref.unlink()
    with pytest.raises(ValueError, match="history index"):
        qualified(store, signature="film")
    assert store.rebuild_index() == 1
    assert _refs(tmp_path) == [ref]
    assert qualified(store, signature="film") == (row,)


def test_uncommitted_orphan_metadata_cannot_seed_history_and_retries_only_once(tmp_path):
    store = HistoryStore(tmp_path)
    row = history_record("group", members=("a", "b"))
    store.publish(row)
    (path,) = tmp_path.glob("records/*.json")
    path.unlink()  # Simulate process exit after the index link but before the record link.
    restarted = HistoryStore(tmp_path)
    assert qualified(restarted) == qualified(restarted, signature="film") == ()
    assert restarted.rebuild_index() == 0
    assert not _refs(tmp_path)
    assert restarted.publish(row) and not restarted.publish(row)
    assert qualified(restarted, signature="film") == (row,)


def test_read_only_publication_failure_preserves_existing_rows_and_allows_retry(tmp_path, monkeypatch):
    store = HistoryStore(tmp_path)
    original = history_record()
    new = history_record("other")
    store.publish(original)
    open_path = Path.open

    def read_only(self, mode="r", *args, **kwargs):
        if self.is_relative_to(tmp_path) and any(flag in mode for flag in "wax+"):
            raise PermissionError(errno.EROFS, "read-only file system")
        return open_path(self, mode, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", read_only)
        assert qualified(store, signature="film") == (original,)
        with pytest.raises(PermissionError, match="read-only"):
            store.publish(new)
        with pytest.raises(PermissionError, match="read-only"):
            store.delete(original.record_id, confirmed=True)
    assert store.publish(new)
    assert qualified(store) == (original, new)
