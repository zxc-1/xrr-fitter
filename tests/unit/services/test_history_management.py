from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

import pytest
from tests.unit.services.test_history_storage import _refs, history_record

import xrr_fitter.api as api
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.services.fit_history import qualified


@pytest.fixture
def library(tmp_path, monkeypatch):
    root = tmp_path / "library"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(root))
    return HistoryStore(root)


def test_unconfigured_management_never_creates_a_default_library(monkeypatch, tmp_path):
    monkeypatch.delenv("XRR_HISTORY_DIR", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    assert (api.fit_history_configured(), api.list_fit_history(), api.rebuild_fit_history_index()) == (False, (), 0)
    assert not api.exclude_fit_history("missing")
    assert not api.delete_fit_history("missing", confirmed=True)
    assert not tuple(tmp_path.iterdir())


def test_rejection_persists_across_restart_rebuild_and_duplicate_callback(library):
    joint = history_record("group", members=("anon-a", "anon-b"))
    other = history_record("single")
    library.publish(joint)
    library.publish(other)
    assert api.exclude_fit_history(joint.record_id)
    assert (len(_refs(library.root)), api.rebuild_fit_history_index()) == (1, 1)
    reopened = HistoryStore.from_environment()
    assert not reopened.publish(joint)
    assert not api.exclude_fit_history(joint.record_id)
    assert api.list_fit_history() == (replace(joint, excluded=True), other)
    assert qualified(reopened) == qualified(reopened, signature="film") == (other,)


@pytest.mark.parametrize("excluded", [False, True])
def test_confirmed_delete_removes_only_one_whole_group_and_blocks_republication(library, excluded):
    victim = history_record("first", members=("alpha", "beta"))
    other = replace(victim, record_id="second", run_id="second-run")
    library.publish(victim)
    library.publish(other)
    if excluded:
        api.exclude_fit_history(victim.record_id)
    assert api.delete_fit_history(victim.record_id, confirmed=True)
    reopened = HistoryStore.from_environment()
    assert (reopened.publish(victim), api.rebuild_fit_history_index(), qualified(reopened)) == (False, 1, (other,))
    assert not api.delete_fit_history(victim.record_id, confirmed=True)
    assert api.list_fit_history() == (other,)
    (path,) = (library.root / "records").glob("*.json")
    (receipt,) = (library.root / "published").iterdir()
    (ref,) = _refs(library.root)
    assert receipt.name == ref.stem == path.stem


def test_delete_requires_explicit_boolean_confirmation_and_an_unambiguous_record_id(library):
    record = history_record()
    library.publish(record)
    assert not api.delete_fit_history(record.record_id)
    with pytest.raises(TypeError, match="confirmed"):
        api.delete_fit_history(record.record_id, confirmed="yes")
    assert not api.delete_fit_history("unknown", confirmed=True)
    library.publish(replace(record, run_id="different"))
    with pytest.raises(ValueError, match="ambiguous"):
        api.delete_fit_history(record.record_id, confirmed=True)
    assert len(library.read()) == 2


def test_lookup_exposes_matching_evidence_without_granting_eligibility(library):
    record = history_record()
    library.publish(record)
    library.publish(history_record("other", signature="other"))
    (row,) = api.list_fit_history(signature="film")
    assert isinstance(row, api.FitHistoryRecord)
    assert (row.model_signature, row.matching_features) == (record.model_signature, record.matching_features)
    row.parameters["mo.thickness"] = 999
    assert qualified(library, signature="film") == (record,)


def test_unknown_schema_never_turns_into_a_cache_miss_or_a_new_receipt(library):
    library.publish(history_record())
    (path,) = (library.root / "records").glob("*.json")
    payload = json.loads(path.read_bytes())
    payload["schema_version"] = 37
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="unsupported history schema"):
        api.list_fit_history()
    with pytest.raises(ValueError, match="unsupported history schema"):
        api.rebuild_fit_history_index()


@pytest.mark.parametrize("target", ["reference", "record"])
def test_interrupted_delete_leaves_the_group_excluded_and_cleanup_retryable(library, monkeypatch, target):
    record = history_record("group", members=("a", "b"))
    library.publish(record)
    (path,) = library.root.glob("records/*.json")
    (ref,) = _refs(library.root)
    blocked = path if target == "record" else ref
    unlink = Path.unlink

    def deny_delete(self, **kwargs):
        if self == blocked:
            raise PermissionError("file is in use")
        return unlink(self, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", deny_delete)
        with pytest.raises(PermissionError, match="file is in use"):
            api.delete_fit_history(record.record_id, confirmed=True)
    assert qualified(library) == qualified(library, signature="film") == ()
    assert not library.publish(record)
    assert api.list_fit_history() == (replace(record, excluded=True),)
    assert api.delete_fit_history(record.record_id, confirmed=True)
    assert not path.exists() and not ref.exists()
    assert not tuple((library.root / "published").iterdir())
    assert api.list_fit_history() == ()


@pytest.mark.parametrize("delete", [True, False])
def test_withdrawal_cleans_up_misplaced_indexes_of_only_its_own_record(library, delete):
    victim = history_record("first")
    library.publish(victim)
    (ref,) = _refs(library.root)
    extra = ref.parent.parent / ("e" * 64) / ref.name
    extra.parent.mkdir()
    extra.write_bytes(ref.read_bytes())
    library.publish(history_record("second"))
    if delete:
        assert api.delete_fit_history(victim.record_id, confirmed=True)
    else:
        assert api.exclude_fit_history(victim.record_id)
    assert len(_refs(library.root)) == 1
    assert qualified(library, signature="film") == (history_record("second"),)


def test_interrupted_exclusion_can_finish_cleaning_the_index_on_retry(library, monkeypatch):
    row = history_record()
    library.publish(row)
    (ref,) = _refs(library.root)
    unlink = Path.unlink

    def fail_once(self, **kwargs):
        if self == ref:
            raise PermissionError("locked")
        return unlink(self, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", fail_once)
        with pytest.raises(PermissionError, match="locked"):
            api.exclude_fit_history(row.record_id)
    assert not qualified(library)
    assert api.exclude_fit_history(row.record_id)
    assert not ref.exists()
    assert not api.exclude_fit_history(row.record_id)


def test_rebuild_delete_and_repeat_publication_are_serialized(library):
    group = history_record("group", members=("a", "b"))
    other = history_record("other")
    library.publish(group)
    library.publish(other)
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [
            pool.submit(api.rebuild_fit_history_index),
            pool.submit(api.exclude_fit_history, group.record_id),
            pool.submit(api.delete_fit_history, group.record_id, confirmed=True),
            pool.submit(library.publish, group),
        ]
        _, _, deleted, republished = (item.result(timeout=5) for item in futures)
    assert deleted and not republished
    assert qualified(library, signature="film") == api.list_fit_history() == (other,)
    assert len(_refs(library.root)) == 1


def test_withdraw_owned_publication_skips_unrelated_records_even_if_an_id_repeats(library, monkeypatch):
    published = history_record("same", members=("a", "b"))
    sibling = replace(published, run_id="previous")
    for record in (published, sibling):
        assert library.publish(record)
    target = library._path_for(published)
    original = library._read_path

    def owned_only(path):
        assert path == target
        return original(path)

    with monkeypatch.context() as patch:
        patch.setattr(library, "_read_path", owned_only)
        assert library.exclude_publication(published.record_id, published.idempotency_key)
        assert not library.exclude_publication(published.record_id, published.idempotency_key)
    assert qualified(library) == (sibling,)
    assert not library.publish(published)


def test_withdraw_rejects_mismatched_publication_and_preserves_manual_deletion(library):
    record = history_record()
    assert library.publish(record)
    with pytest.raises(ValueError, match="identity"):
        library.exclude_publication("unrelated", record.idempotency_key)
    assert qualified(library) == (record,)
    assert library.delete(record.record_id, confirmed=True)
    assert not library.exclude_publication(record.record_id, record.idempotency_key)
    assert not library.publish(record)
