"""A later automatic group can be interrupted after earlier groups were published."""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.services import test_history_execution as single
from tests.unit.services import test_joint_recipe_execution as joint
from tests.unit.services.test_refinement_restart import _reopen

import xrr_fitter.api as api
from xrr_fitter.fit import joint_refinement
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.model.provenance import _dataclass_payload, _identity_sha256
from xrr_fitter.services.batch_routing import resolve_fit
from xrr_fitter.services.fitting import automatic_worker_handler


@pytest.fixture
def store(tmp_path, monkeypatch):
    root = tmp_path / "recipes"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(root))
    return HistoryStore(root)


def _two_batches(tmp_path, strategy):
    target = joint._project(tmp_path / "first")
    extra = tuple(
        replace(d, dataset_id="other-" + d.dataset_id, automation=replace(d.automation, import_batch_id="second"))
        for d in target.datasets
    )
    project = replace(target, datasets=(*target.datasets, *extra))
    return resolve_fit(project, strategy=strategy, batch_fit_mode="auto-joint")[0]


def test_unspecified_batch_uses_frozen_scope_only(tmp_path, store, monkeypatch):
    project = _two_batches(tmp_path, "local")
    result = automatic_worker_handler(project, "second", None, None, lambda: True, store=store)
    assert result.cancelled
    opened = _reopen(result.updated_project, tmp_path, monkeypatch)
    assert not api.preflight_automatic_fit(opened, "first").ready
    readiness = api.preflight_automatic_fit(opened)
    assert readiness.ready and "本批 second" in readiness.message
    assert [d.dataset_id for d in api.fit_automatically(opened).datasets] == ["other-left", "other-right"]


def test_edit_outside_frozen_batch_keeps_original_scope(tmp_path, store, monkeypatch):
    project = _two_batches(tmp_path, "local")
    result = automatic_worker_handler(project, "second", None, None, lambda: True, store=store)
    opened = _reopen(result.updated_project, tmp_path, monkeypatch)
    other = opened.datasets[0]
    mask = np.array((False, *other.fit_mask[1:]))
    changed = api.set_fit_mask(opened, other.dataset_id, mask)
    assert changed.refinement_restart == opened.refinement_restart
    readiness = api.preflight_automatic_fit(changed)
    assert readiness.ready and "本批 second" in readiness.message
    assert [d.dataset_id for d in api.fit_automatically(changed).datasets] == ["other-left", "other-right"]


def test_second_group_interruption_never_reuses_completed_group_vector(tmp_path, store, monkeypatch):
    project = _two_batches(tmp_path, "smart")
    seen = []
    original = joint_refinement.solve_joint

    def stop_second(problem, start, *args, **kwargs):
        if problem.dataset_ids[0] == "other-left":
            seen.append(tuple(start))
            raise InterruptedError("cancelled")
        return original(problem, start, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(joint_refinement, "solve_joint", stop_second)
        result = automatic_worker_handler(project, None, None, None, lambda: False, store=store)
    assert result.cancelled and seen
    opened = _reopen(result.updated_project, tmp_path, monkeypatch)
    assert opened.datasets[0].automation.status is api.AutomaticStatus.PASSED
    retried = api.fit_automatically(opened)
    assert [d.dataset_id for d in retried.datasets] == ["other-left", "other-right"]
    assert all(d.fit_result.best_candidate is not None for d in retried.datasets), retried.warnings


def _original_owner(project):
    # The first v1 writer bound every dataset, even outside the requested batch.
    excluded = frozenset({"source_path", "display_name", "last_valid_result", "checkpoint", "structure_evidence"})
    return _identity_sha256(
        (
            "refinement-restart-v1",
            project.algorithm_version,
            project.fit_config,
            project.batch_mode,
            project.sharing_rules,
            project.constraint_rules,
            project.measurement_preset,
            tuple(_dataclass_payload(row, excluded) for row in project.datasets),
            _dataclass_payload(project.refinement_restart, frozenset({"owner_sha256"})),
        )
    )


@pytest.mark.parametrize("changed", [False, True])
def test_original_scoped_snapshot_requires_intact_whole_project_before_rebinding(tmp_path, store, changed):
    project = _two_batches(tmp_path, "smart")
    first = api.fit_automatically(project, "first", history_read=False, history_write=False)
    stopped = automatic_worker_handler(first.updated_project, "second", None, None, lambda: True, store=store)
    saved = stopped.updated_project
    assert stopped.cancelled and all(d.checkpoint is None for d in saved.datasets)
    restart = replace(saved.refinement_restart, owner_sha256=_original_owner(saved))
    previous = replace(saved, refinement_restart=restart)
    if changed:
        previous = replace(previous, fit_config=replace(previous.fit_config, profile_steps=9))
    path = tmp_path / "original.xrrproj.json"
    api.save_project(previous, path)
    reopened = api.load_project(path)
    if changed:
        assert not api.preflight_automatic_fit(reopened).ready
        return
    assert api.preflight_automatic_fit(reopened).ready
    assert reopened.refinement_restart == saved.refinement_restart
    result = api.fit_automatically(reopened, history_write=False)
    assert [row.dataset_id for row in result.datasets] == ["other-left", "other-right"]


def _mixed_automatic(root):
    project = single._project(root / "first")
    (first,) = project.datasets
    settings = tuple(
        replace(s, initial=60.0, initial_source="user", freedom=api.ParameterFreedom.FREE)
        if s.name == single.SINGLE_THICKNESS
        else s
        for s in first.parameter_settings
    )
    second = replace(first, dataset_id="P2", parameter_settings=settings)
    outside = replace(first, dataset_id="Z1", automation=replace(first.automation, import_batch_id="outside"))
    project = replace(project, datasets=(first, second, outside))
    return resolve_fit(project, strategy="smart", batch_fit_mode="independent", automatic=True)[0]


def _cancel_at(project, batch, store, stage, path):
    events, snapshots = [], []

    def cancelled():
        return bool(events) and events[-1].dataset_id == "P2" and events[-1].stage == stage

    stopped = automatic_worker_handler(project, batch, events.append, snapshots.append, cancelled, store=store)
    assert stopped.cancelled and stopped.updated_project == snapshots[-1]
    api.save_project(stopped.updated_project, path)
    reopened = api.load_project(path)
    assert reopened.datasets[0].automation.status is api.AutomaticStatus.PASSED
    assert reopened.datasets[1].checkpoint.stage == stage
    return reopened


def test_batch_survives_second_cancel_when_only_checkpoint_member_remains(tmp_path, store):
    project = _mixed_automatic(tmp_path)
    batch = project.datasets[0].automation.import_batch_id
    first = _cancel_at(project, batch, store, "C", tmp_path / "first.xrrproj.json")
    second = _cancel_at(first, None, store, "D", tmp_path / "second.xrrproj.json")
    assert second.refinement_restart is not None
    assert second.refinement_restart.import_batch_id == batch
    preflight = api.preflight_automatic_fit(second)
    assert preflight.ready and "P2 从检查点继续" in preflight.message
    assert "其余测点" not in preflight.message
    result = api.fit_automatically(second, history_write=False)
    assert [row.dataset_id for row in result.datasets] == ["P2"]
    assert result.updated_project.refinement_restart is None
