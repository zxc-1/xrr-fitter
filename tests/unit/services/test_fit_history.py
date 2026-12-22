from __future__ import annotations

import json

import pytest


def test_preview_cannot_seed_history():
    from xrr_fitter.services.fit_history import eligible

    row = dict(status="complete", quality="passed", trusted=True, evidence_complete=True, preview=False, excluded=False)
    assert eligible(**row)
    for change in (
        dict(preview=True),
        dict(quality="review"),
        dict(status="cancelled"),
        dict(trusted=False),
        dict(evidence_complete=False),
        dict(excluded=True),
    ):
        assert not eligible(**(row | change))


def test_history_round_trip_is_atomic_and_rejects_tampered_json(tmp_path, monkeypatch):
    from xrr_fitter.io.fit_history import HistoryStore
    from xrr_fitter.model.fit_history import FitHistoryRecord

    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path))
    store = HistoryStore.from_environment()
    record = FitHistoryRecord(
        record_id="record-1",
        run_id="run-1",
        model_signature={"layers": ["Mo", "Si"], "periods": 20},
        parameters={"mo.thickness": 28.0},
        parameter_metadata={"mo.thickness": {"unit": "A", "role": "thickness"}},
        matching_features={"q_min": 0.01, "q_max": 0.4},
        quality_summary={"objective": 1.2},
        source_summary={"source_id": "source-1"},
        status="complete",
        quality="passed",
        trusted=True,
        evidence_complete=True,
        algorithm_version="test",
        quality_version="test",
    )

    assert store.publish(record) is True
    assert store.publish(record) is False
    assert store.read() == (record,)
    from dataclasses import replace

    with pytest.raises(ValueError, match="collision"):
        store.publish(replace(record, parameters={"mo.thickness": 29.0}))
    path = next(tmp_path.glob("records/*.json"))
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=4) as executor:
        concurrent = replace(record, record_id="parallel", run_id="parallel")
        assert sum(executor.map(store.publish, [concurrent] * 12)) == 1
    assert len(store.read()) == 2
    assert not tuple(tmp_path.glob("records/*.tmp"))
    payload = json.loads(path.read_text(encoding="utf-8"))
    snapshot = tmp_path / "snapshots" / f"{payload['snapshot_ref']}.json"
    snapshot.write_text('{"parameters":{"mo.thickness":999}}', encoding="utf-8")
    with pytest.raises(ValueError, match="integrity"):
        store.read()


def test_external_json_cannot_grant_itself_reuse_even_with_recomputed_checksum(tmp_path):
    from hashlib import sha256

    from xrr_fitter.io.fit_history import HistoryStore, _canonical
    from xrr_fitter.model.fit_history import FitHistoryRecord
    from xrr_fitter.services.fit_history import qualified

    store = HistoryStore(tmp_path)
    record = FitHistoryRecord("r", "s", {}, {"a": 1.0}, {}, {}, {}, {}, "complete", "passed", True, True, "v", "v")
    store.publish(record)
    (path,) = tmp_path.glob("records/*.json")
    data = json.loads(path.read_bytes())
    del data["integrity"]
    data["snapshot_ref"] = "f" * 64
    data["integrity"] = sha256(_canonical(data)).hexdigest()
    path.write_bytes(_canonical(data))
    with pytest.raises(ValueError, match="receipt"):
        qualified(store)


def test_republishing_nested_tuple_features_compares_persisted_json(tmp_path):
    from dataclasses import replace

    from tests.unit.services.test_history_storage import history_record

    from xrr_fitter.io.fit_history import HistoryStore

    row = replace(history_record(), matching_features={"period_candidates": (71.25, 72.0)})
    assert HistoryStore(tmp_path).publish(row)
    reopened = HistoryStore(tmp_path)
    assert not reopened.publish(row)
    assert not reopened.publish(reopened.read()[0])
    with pytest.raises(ValueError, match="collision"):
        reopened.publish(replace(row, matching_features={"period_candidates": (72.0,)}))


def test_history_read_write_disabled_without_explicit_directory(monkeypatch, tmp_path):
    from xrr_fitter.io.fit_history import HistoryStore

    monkeypatch.delenv("XRR_HISTORY_DIR", raising=False)
    store = HistoryStore.from_environment()
    assert store.read() == ()
    assert store.publish(object()) is False
    assert not tuple(tmp_path.iterdir())


def test_service_publishes_only_verified_complete_records(tmp_path, monkeypatch):
    from xrr_fitter.io.fit_history import HistoryStore
    from xrr_fitter.model.fit_history import FitHistoryRecord
    from xrr_fitter.services.fit_history import publish

    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path))
    store = HistoryStore.from_environment()
    record = FitHistoryRecord(
        record_id="record-2",
        run_id="run-2",
        model_signature={"layers": ["Mo"]},
        parameters={"mo.thickness": 28.0},
        parameter_metadata={"mo.thickness": {"unit": "A", "role": "thickness"}},
        matching_features={},
        quality_summary={},
        source_summary={},
        status="complete",
        quality="review",
        trusted=True,
        evidence_complete=True,
        algorithm_version="test",
        quality_version="test",
    )
    assert publish(store, record) is False
    assert store.read() == ()
