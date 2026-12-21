"""A later automatic group can be interrupted after earlier groups were published."""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.services import test_joint_recipe_execution as joint
from tests.unit.services.test_refinement_restart import _reopen

import xrr_fitter.api as api
from xrr_fitter.fit import joint_refinement
from xrr_fitter.io.fit_history import HistoryStore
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
