"""Only undoing an accepted fit withdraws the history it actually published."""

from dataclasses import replace

import pytest
from tests.gui.fit_feedback_cases import manual_case, with_checkpoint
from tests.unit.services.test_history_execution import _project
from tests.unit.services.test_history_storage import history_record
from tests.unit.services.test_workers import FakeEvent, FakeProcess, FakeQueue

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.fitting.panel import FitPanel
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.services.recipe_execution import PendingFit


@pytest.fixture
def library(tmp_path, monkeypatch):
    root = tmp_path / "history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(root))
    return root


def _fit(qtbot, tmp_path, *, automatic=False, write=True):
    project = _project(tmp_path / "source")
    config = replace(
        project.fit_config, manual_strategy="smart", automatic_strategy="smart", batch_fit_mode="independent"
    )
    panel = FitPanel(ProjectDocument(api.set_fit_config(project, config)))
    qtbot.addWidget(panel)
    panel.intent_controls.history_read.setChecked(False)
    panel.intent_controls.history_write.setChecked(write)
    published = []
    panel.result_published.connect(published.append)
    start = panel.start_automatic_fit if automatic else panel.start_fit
    assert start(), panel.status_text()
    qtbot.waitUntil(lambda: not panel.is_running, timeout=30000)
    assert len(published) == 1, panel.status_text()
    assert panel.document.project.datasets[0].last_valid_result.confidence is api.ConfidenceClass.TRUSTED
    return panel


def _reused_id(project):
    result = api.fit_project(project, strategy="local", history_write=False)
    return result.datasets[0].fit_result.execution.history_id


def _clear_and_restore_result(document, record):
    document.replace_project(api.clear_fit_results(document.project, (document.project.datasets[0].dataset_id,)))
    assert api.list_fit_history() == (record,)
    assert document.undo()
    assert document.project.datasets[0].last_valid_result is not None
    assert api.list_fit_history() == (record,)


def _assert_redo_restores_only_the_result(document, follow):
    assert document.redo()
    assert document.project.datasets[0].last_valid_result is not None
    assert api.rebuild_fit_history_index() == 0
    assert _reused_id(follow) is None


@pytest.mark.parametrize("automatic", [False, True])
def test_undo_accepted_fit_retires_its_start_even_after_redo(qtbot, tmp_path, library, automatic):
    document = _fit(qtbot, tmp_path, automatic=automatic).document
    (record,) = api.list_fit_history()
    follow = _project(tmp_path / "follow", shift=True)
    assert _reused_id(follow) == record.record_id
    _clear_and_restore_result(document, record)

    assert document.undo()
    assert document.project.datasets[0].last_valid_result is None
    assert not document.can_undo
    assert _reused_id(follow) is None
    assert api.list_fit_history() == (replace(record, excluded=True),)
    _assert_redo_restores_only_the_result(document, follow)


def test_disabled_history_stays_absent_across_undo_and_redo(qtbot, tmp_path, library):
    document = _fit(qtbot, tmp_path, write=False).document
    assert document.undo() and document.redo()
    assert not library.exists()


def _accept(qtbot, tmp_path, monkeypatch, store, *records):
    initial, result = manual_case(tmp_path, api.ConfidenceClass.TRUSTED)
    panel = FitPanel(ProjectDocument(initial))
    qtbot.addWidget(panel)
    pending = PendingFit(result, tuple((initial.datasets[0].dataset_id, record) for record in records))
    queue = FakeQueue((("checkpoint", with_checkpoint(initial)), ("fit_result", pending), ("stopped", None)))
    job = api.OperationJob(FakeProcess(alive=False), queue, FakeEvent(), store=store)
    monkeypatch.setattr(api, "start_fit_job", lambda *_args, **_kwargs: job)
    assert panel.start_fit()
    panel.controller.poll_now()
    assert queue.closed and panel.document.project.datasets[0].last_valid_result is result.datasets[0].fit_result
    return panel


def test_only_new_publications_belong_to_the_amended_step(qtbot, tmp_path, library, monkeypatch):
    store = HistoryStore(library)
    existing, racing, other, own = map(history_record, ("existing", "racing", "other", "own"))
    joint = history_record("group", members=("left", "right"))
    assert store.publish(existing)
    writer = HistoryStore(library)
    publish = store.publish

    def interleave(record):
        if record is racing:
            assert writer.publish(racing)
            assert writer.publish(other)
        return publish(record)

    monkeypatch.setattr(store, "publish", interleave)
    collision = replace(existing, parameters={"mo.thickness": 31.0})
    panel = _accept(qtbot, tmp_path, monkeypatch, store, existing, own, racing, collision, joint)
    assert "历史保存失败" in panel.status_text()
    assert panel.document.undo() and not panel.document.can_undo
    assert {r.record_id: r.excluded for r in store.read()} == {
        "existing": False,
        "racing": False,
        "other": False,
        "own": True,
        "group": True,
    }


def test_exclusion_stays_with_original_library_and_only_after_projection_succeeds(
    qtbot, tmp_path, library, monkeypatch
):
    record = history_record()
    store = HistoryStore(library)
    document = _accept(qtbot, tmp_path, monkeypatch, store, record).document
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "unrelated"))
    assert HistoryStore.from_environment().publish(record)

    def reject(project):
        if project.datasets[0].last_valid_result is None:
            raise RuntimeError("projection failed")

    document.register_project_projection(reject)
    with pytest.raises(RuntimeError, match="projection failed"):
        document.undo()
    assert store.read() == (record,)
    document.unregister_project_projection(reject)
    assert document.undo()
    assert store.read() == (replace(record, excluded=True),)
    assert api.list_fit_history() == (record,)


def test_exclusion_error_is_visible_and_other_new_records_are_still_excluded(qtbot, tmp_path, library, monkeypatch):
    store = HistoryStore(library)
    panel = _accept(qtbot, tmp_path, monkeypatch, store, history_record("a"), history_record("b"))
    exclude = HistoryStore.exclude_publication

    def deny_first(self, record_id, publication):
        if record_id == "a":
            raise PermissionError(f"read-only {library}")
        return exclude(self, record_id, publication)

    monkeypatch.setattr(HistoryStore, "exclude_publication", deny_first)
    assert panel.document.undo()
    assert "历史排除失败" in panel.status_text() and "read-only" in panel.status_text()
    assert str(library) not in panel.status_text()
    assert {r.record_id: r.excluded for r in store.read()} == {"a": False, "b": True}


def test_replacing_document_discards_undo_ownership_without_exclusion(qtbot, tmp_path, library, monkeypatch):
    store = HistoryStore(library)
    record = history_record()
    document = _accept(qtbot, tmp_path, monkeypatch, store, record).document
    fitted = document.project
    document.new()
    document.adopt_operation_result(fitted)
    assert document.undo() and not document.can_undo
    assert store.read() == (record,)


def test_undo_uses_the_published_run_without_decoding_unrelated_history(qtbot, tmp_path, library, monkeypatch):
    store = HistoryStore(library)
    own = history_record("same")
    unrelated = replace(own, run_id="unrelated")
    assert store.publish(unrelated)
    document = _accept(qtbot, tmp_path, monkeypatch, store, own).document
    with monkeypatch.context() as patch:
        patch.setattr(HistoryStore, "read", lambda *_a, **_k: pytest.fail("undo loaded the entire library"))
        assert document.undo()
    assert {(record.run_id, record.excluded) for record in store.read()} == {
        (own.run_id, True),
        (unrelated.run_id, False),
    }
