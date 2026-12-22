"""Interrupt actual local solves at the first call or after a completed stage.

The persisted object describes inputs, not an optimizer state. Reopening must
recompute from the same vectors even when the recipe store is no longer usable.
"""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.services import test_history_execution as single
from tests.unit.services import test_joint_recipe_execution as joint

import xrr_fitter.api as api
from xrr_fitter.fit import direct_refinement, joint_refinement
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.io.project_codec import project_from_dict, project_to_dict
from xrr_fitter.services.batch_routing import resolve_fit
from xrr_fitter.services.datasets import service_seed_branches
from xrr_fitter.services.fitting import automatic_worker_handler, fit_worker_handler


@pytest.fixture
def store(tmp_path, monkeypatch):
    root = tmp_path / "recipes"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(root))
    return HistoryStore(root)


def _interrupt(project, store, monkeypatch, *, joint_fit=False, after=0, once=False, automatic=False):
    solver, name = (joint_refinement, "solve_joint") if joint_fit else (direct_refinement, "solve_local")
    original = getattr(solver, name)
    starts, snapshots = [], []

    def stop(problem, start, *args, **kwargs):
        starts.append(np.array(start, copy=True))
        if len(starts) > after:
            raise InterruptedError("cancelled")
        return original(problem, start, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(solver, name, stop)
        if automatic:
            result = automatic_worker_handler(project, None, None, snapshots.append, lambda: False, store=store)
        else:
            result = fit_worker_handler(
                project, None, snapshots.append, lambda: False, store=store, multistart_once=once
            )
    assert result.cancelled and len(starts) == after + 1
    saved = result.updated_project
    assert saved.refinement_restart is not None
    assert snapshots[-1] == saved
    assert all(d.checkpoint is None and not d.automation.statistics_member for d in saved.datasets)
    if not (joint_fit and automatic):
        assert all(d.last_valid_result is None for d in saved.datasets)
    return saved, starts


def _reopen(project, tmp_path, monkeypatch):
    path = tmp_path / "stopped.xrrproj.json"
    api.save_project(project, path)
    saved = api.load_project(path)
    assert saved.refinement_restart == project.refinement_restart
    monkeypatch.setattr(HistoryStore, "read", lambda *a, **k: pytest.fail("restart queried live history"))
    return saved


@pytest.mark.parametrize("automatic", [False, True])
def test_restart_uses_selected_recipe_even_after_removal(tmp_path, store, monkeypatch, automatic):
    api.fit_project(single._project(tmp_path / "seed"), strategy="smart", history_read=False)
    (record,) = store.read()
    target = single._project(tmp_path / "target", shift=True)
    project, _ = resolve_fit(target, strategy="local", automatic=automatic)
    saved, _ = _interrupt(project, store, monkeypatch, automatic=automatic)
    assert store.read() == (record,)
    assert store.delete(record.record_id, confirmed=True)
    opened = _reopen(saved, tmp_path, monkeypatch)
    starts = single._starts(monkeypatch)
    fit = api.fit_automatically if automatic else api.fit_project
    result = fit(opened, history_write=False)
    assert starts == pytest.approx([record.parameters[single.SINGLE_THICKNESS]])
    assert result.datasets[0].fit_result.execution.history_id == record.record_id
    assert result.updated_project.datasets[0].parameter_settings == target.datasets[0].parameter_settings
    assert result.updated_project.refinement_restart is None


def test_one_off_multistart_restarts_first_solve_and_keeps_completed_boundary(tmp_path, store, monkeypatch):
    project, _ = resolve_fit(single._project(tmp_path / "target"), strategy="local")
    saved, starts = _interrupt(project, store, monkeypatch, after=1, once=True)
    assert saved.refinement_restart.multistart_once
    assert saved.refinement_restart.completed[0].stage == "local"
    assert saved.refinement_restart.completed[0].nfev > 0
    opened = _reopen(saved, tmp_path, monkeypatch)
    second, repeated = _interrupt(opened, store, monkeypatch, after=1)
    np.testing.assert_array_equal(repeated, starts)
    assert second.refinement_restart == saved.refinement_restart
    result = api.fit_project(opened, history_read=False, history_write=False)
    assert result.datasets[0].fit_result.execution.executed_stages == ("local", "multistart")


def test_joint_restart_uses_frozen_shared_vector(tmp_path, store, monkeypatch):
    record = joint._seed(tmp_path, store)
    target = joint._custom(joint._project(tmp_path / "target", shift=True, initial=0.9))
    project, _ = resolve_fit(target, strategy="local", batch_fit_mode="custom-joint")
    saved, _ = _interrupt(project, store, monkeypatch, joint_fit=True)
    store.exclude(record.record_id)
    opened = _reopen(saved, tmp_path, monkeypatch)
    readiness = api.preflight_fit(opened)
    shared = record.parameters[record.shared_parameters[0]]
    assert readiness.ready and f"共享起点：another-label={shared:.9g}" in readiness.message
    starts = joint._starts(monkeypatch)
    result = api.fit_project(opened, history_write=False)
    assert starts == [pytest.approx([record.parameters[record.shared_parameters[0]]] * 2)]
    assert all(d.fit_result.execution.history_id == record.record_id for d in result.datasets)
    assert result.updated_project.refinement_restart is None


def _mixed_project(tmp_path):
    target = single._project(tmp_path / "target", shift=True)
    (point,) = target.datasets
    settings = tuple(
        replace(s, initial=60.0, initial_source="user", freedom=api.ParameterFreedom.FREE)
        if s.name == single.SINGLE_THICKNESS
        else s
        for s in point.parameter_settings
    )
    first = replace(point, dataset_id="P2", parameter_settings=settings)
    project = replace(target, datasets=(first, point))
    return resolve_fit(project, strategy="smart", batch_fit_mode="independent")[0]


def _interrupt_second_dataset(project, store, monkeypatch):
    snapshots = []
    solve = direct_refinement.solve_local

    def stop_recipient(problem, start, **kwargs):
        if problem.config.master_seed == target_seed:
            raise InterruptedError("cancelled")
        return solve(problem, start, **kwargs)

    target_id = project.datasets[1].dataset_id
    target_seed = service_seed_branches(project)[0][target_id]
    with monkeypatch.context() as patch:
        patch.setattr(direct_refinement, "solve_local", stop_recipient)
        result = fit_worker_handler(project, None, snapshots.append, lambda: False, store=store)
    assert result.cancelled
    assert snapshots[-1] == result.updated_project
    return snapshots[-1]


def _assert_mixed_checkpoint_ownership(saved):
    completed, interrupted = saved.datasets
    assert completed.checkpoint is not None and completed.checkpoint.stage == "E"
    assert interrupted.checkpoint is None
    assert saved.refinement_restart is not None
    assert completed.last_valid_result.execution is not None
    damaged = replace(saved, datasets=(replace(completed, checkpoint=None), interrupted))
    assert not api.preflight_fit(damaged).ready


def test_mixed_cancel_preserves_completed_checkpoint_and_other_frozen_history(tmp_path, store, monkeypatch):
    record = single._nearby_records(tmp_path, store.root)
    saved = _interrupt_second_dataset(_mixed_project(tmp_path), store, monkeypatch)
    _assert_mixed_checkpoint_ownership(saved)
    assert store.delete(record.record_id, confirmed=True)
    reopened = _reopen(saved, tmp_path, monkeypatch)
    message = api.preflight_fit(reopened).message
    assert "P2 从检查点继续" in message and "从冻结起点重算" in message
    starts = single._starts(monkeypatch)
    replay = api.fit_project(reopened, history_write=False)
    assert starts == pytest.approx([record.parameters[single.SINGLE_THICKNESS], 70.0, 72.5, 72.0])
    assert replay.datasets[1].fit_result.execution.history_id == record.record_id
    assert replay.updated_project.refinement_restart is None


def test_automatic_joint_repeats_prefits_then_reuses_joint_vector(tmp_path, monkeypatch, store):
    joint._seed(tmp_path, store)
    target = joint._project(tmp_path / "target", shift=True, initial=0.9)
    project, _ = resolve_fit(target, strategy="local", batch_fit_mode="auto-joint")
    saved, starts = _interrupt(project, store, monkeypatch, joint_fit=True, automatic=True)
    opened = _reopen(saved, tmp_path, monkeypatch)
    _, repeated = _interrupt(opened, store, monkeypatch, joint_fit=True, automatic=True)
    np.testing.assert_array_equal(repeated, starts)
    assert all(not s.recipes for s in saved.refinement_restart.starts)
    assert len(saved.refinement_restart.joint_starts) == 1


@pytest.fixture
def stopped(tmp_path, store, monkeypatch):
    project, _ = resolve_fit(single._project(tmp_path / "target"), strategy="local")
    return _interrupt(project, store, monkeypatch, after=1, once=True)[0]


def _damage(payload, cause):
    frozen = payload["refinement_restart"]
    dataset = payload["datasets"][0]
    if cause == "scope":
        frozen["starts"][0]["dataset_id"] = "another"
    elif cause == "seed":
        frozen["starts"][0]["seed"] += 1
    elif cause == "stage":
        frozen["completed"][0]["stage"] = "multistart"
    elif cause == "budget":
        payload["fit_config"]["budget"]["local_min_nfev"] += 1
    elif cause == "mask":
        dataset["fit_mask"][8] = False
    else:
        next(s for s in dataset["parameter_settings"] if s["name"] == single.SINGLE_THICKNESS)["initial_source"] = (
            "user"
        )


@pytest.mark.parametrize("cause", ["scope", "seed", "stage", "budget", "mask", "source"])
def test_restart_rejects_modified_evidence_and_physics(stopped, cause, monkeypatch):
    payload = project_to_dict(stopped)
    _damage(payload, cause)
    starts = single._starts(monkeypatch)
    with pytest.raises(ValueError, match="restart"):
        api.fit_project(project_from_dict(payload))
    assert not starts


def test_explicit_edits_drop_restart_but_navigation_does_not(stopped):
    dataset = stopped.datasets[0]
    changed = replace(stopped.fit_config, skip_profiles=not stopped.fit_config.skip_profiles)
    assert api.set_fit_config(stopped, changed).refinement_restart is None
    assert api.clear_fit_results(stopped, [dataset.dataset_id]).refinement_restart is None
    mask = np.asarray((False, *dataset.fit_mask[1:]))
    assert api.set_fit_mask(stopped, dataset.dataset_id, mask).refinement_restart is None
    assert api.select_active_dataset(stopped, dataset.dataset_id).refinement_restart == stopped.refinement_restart


def test_preflight_does_not_offer_new_search_or_wrong_entry_for_restart(stopped):
    readiness = api.preflight_fit(stopped)
    assert readiness.ready and "冻结起点" in readiness.message and "多起点" in readiness.message
    assert "起点为声明初值" not in readiness.message
    assert not api.preflight_fit(stopped, strategy="global").ready
    assert not api.preflight_automatic_fit(stopped).ready


def test_earlier_interruption_does_not_forget_pending_joint_start(tmp_path, monkeypatch, store):
    target = joint._project(tmp_path / "target", shift=True, initial=0.9)
    project, _ = resolve_fit(target, strategy="local", batch_fit_mode="auto-joint")
    saved, _ = _interrupt(project, store, monkeypatch, joint_fit=True, automatic=True)
    opened = _reopen(saved, tmp_path, monkeypatch)
    result = automatic_worker_handler(opened, None, None, None, lambda: True, store=store)
    assert result.cancelled
    assert result.updated_project.refinement_restart.joint_starts == saved.refinement_restart.joint_starts


def test_smart_restart_freezes_alternatives_and_does_not_republish(tmp_path, store, monkeypatch):
    record = single._nearby_records(tmp_path, store.root)
    project, _ = resolve_fit(single._project(tmp_path / "target", shift=True), strategy="smart")
    saved, _ = _interrupt(project, store, monkeypatch, after=1)
    assert len(saved.refinement_restart.starts[0].recipes) == 3
    assert store.delete(record.record_id, confirmed=True)
    added = replace(record, run_id="new-run", record_id="e" * 32, source_summary={"measurement_id": "new"})
    assert store.publish(added)
    opened = _reopen(saved, tmp_path, monkeypatch)
    monkeypatch.setattr(HistoryStore, "publish", lambda *a: pytest.fail("restart published twice"))
    starts = single._starts(monkeypatch)
    result = api.fit_project(opened)
    assert starts == pytest.approx([record.parameters[single.SINGLE_THICKNESS], 70.0, 72.5, 72.0])
    assert result.datasets[0].fit_result.execution.history_id == record.record_id


@pytest.mark.parametrize("strategy", ["global", "local"])
def test_history_off_skips_joint_recipe_graph(tmp_path, monkeypatch, strategy):
    from xrr_fitter.services import joint_recipe

    def unexpected(*args, **kwargs):
        pytest.fail("history disabled but recipe graph constructed")

    monkeypatch.setattr(joint_recipe, "JointRecipe", unexpected)
    project = joint._custom(joint._project(tmp_path / "target"))
    result = api.fit_project(
        project, strategy=strategy, batch_fit_mode="custom-joint", history_read=False, history_write=False
    )
    assert len(result.datasets) == 2
