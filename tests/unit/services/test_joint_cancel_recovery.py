"""Recover custom joint fits at the last complete search boundary."""

from dataclasses import replace

import pytest
from tests.unit.services import test_history_execution as single
from tests.unit.services import test_joint_recipe_execution as joint

import xrr_fitter.api as api
from xrr_fitter.io.project_codec import project_to_dict
from xrr_fitter.model.fit_intent import SEARCH_STAGES
from xrr_fitter.services import fitting
from xrr_fitter.services.batch_routing import resolve_fit


def _smart_joint(root):
    project = single._project(root)
    (film,) = project.datasets
    settings = tuple(
        replace(s, initial=90.0) if s.name == single.SINGLE_THICKNESS else s for s in film.parameter_settings
    )
    members = ("left", "right")
    datasets = tuple(replace(film, dataset_id=key, display_name=key, parameter_settings=settings) for key in members)
    project = replace(project, datasets=datasets, ui_state=api.ProjectUiState(active_dataset_id="left"))
    # This seed keeps the multistart fit in the wrong thickness basin, triggering global search.
    config = project.fit_config
    budget = replace(config.budget, local_min_nfev=200)
    project = api.set_fit_config(project, replace(config, master_seed=3, budget=budget, skip_profiles=True))
    refs = tuple(api.ParameterReference(key, single.SINGLE_THICKNESS) for key in members)
    project = api.set_sharing_rules(project, (api.SharingRule("shared-thickness", refs),))
    return resolve_fit(project, strategy="smart", batch_fit_mode="custom-joint")[0]


def _cancel_after(project, path, prefix):
    snapshots, progress = [], []

    def publish(value):
        snapshots.append(value)
        api.save_project(value, path)

    result = fitting.fit_worker_handler(
        project, progress.append, publish, lambda: bool(progress) and progress[-1].stage == prefix[-1]
    )
    assert result.cancelled
    assert [event.decision.action for event in progress if event.decision] == ["multistart", "global"]
    return result.updated_project, snapshots


def _check_saved_prefix(saved, snapshots, prefix):
    assert [tuple(d.checkpoint and d.checkpoint.stage for d in p.datasets) for p in snapshots] == [
        (stage, stage) for stage in prefix
    ]
    assert saved.refinement_restart is None
    assert project_to_dict(saved) == project_to_dict(snapshots[-1])


def _check_reopened_joint(reopened, prefix):
    assert reopened.refinement_restart is None
    left, right = (d.checkpoint for d in reopened.datasets)
    assert left.stage == right.stage == prefix[-1]
    assert left.joint_layout_fingerprint and left.joint_layout_fingerprint == right.joint_layout_fingerprint
    assert left.execution.replay.members == right.execution.replay.members == ("left", "right")
    assert left.execution.executed_stages == right.execution.executed_stages == ("local", "multistart", *prefix)
    assert left.execution.decisions == right.execution.decisions
    return left.execution.decisions


@pytest.mark.parametrize(
    ("prefix", "remaining"),
    [(("B", "C"), ("D", "E", "E", "E", "E")), (("B", "C", "D"), ("E",) * 4)],
    ids=["after-C", "after-D"],
)
def test_smart_joint_cancel_preserves_global_checkpoints_and_resumes_only_the_suffix(tmp_path, prefix, remaining):
    project = _smart_joint(tmp_path / "film")
    path = tmp_path / "stopped.xrrproj.json"
    saved, snapshots = _cancel_after(project, path, prefix)
    _check_saved_prefix(saved, snapshots, prefix)
    reopened = api.load_project(path)
    assert project_to_dict(reopened) == project_to_dict(saved)
    decisions = _check_reopened_joint(reopened, prefix)

    progress = []
    resumed = api.fit_project(reopened, progress_callback=progress.append, history_read=False, history_write=False)
    assert [e.stage for e in progress if e.stage in SEARCH_STAGES] == list(remaining)
    for row in resumed.datasets:
        assert row.fit_result.best_candidate.valid
        assert row.fit_result.execution.decisions == decisions
        assert row.fit_result.execution.executed_stages == ("local", "multistart", "B", "C", "D", "E")


def _fitted_joint(root, strategy):
    result = api.fit_project(
        joint._custom(joint._project(root)),
        strategy=strategy,
        batch_fit_mode="custom-joint",
        history_read=False,
        history_write=False,
    )
    assert all(d.last_valid_result.best_candidate.valid for d in result.updated_project.datasets)
    return result.updated_project


def _cancel_and_reopen(project, tmp_path):
    snapshots = []
    result = fitting.fit_worker_handler(project, None, snapshots.append, lambda: True)

    assert result.cancelled
    (saved,) = snapshots
    assert saved == result.updated_project
    assert saved.refinement_restart is not None
    assert all(d.checkpoint is None for d in saved.datasets)
    path = tmp_path / "stopped.xrrproj.json"
    api.save_project(saved, path)
    reopened = api.load_project(path)
    assert project_to_dict(reopened)["datasets"] == project_to_dict(project)["datasets"]
    return reopened


def test_cancel_before_first_joint_checkpoint_keeps_results_and_selection_on_reopen(tmp_path):
    project = api.select_candidate(_fitted_joint(tmp_path / "local", "local"), "left", "local-0")
    reopened = _cancel_and_reopen(project, tmp_path)
    assert reopened.ui_state.selected_candidate_ids == (("left", "local-0"),)


def _reopen_after_multistart(tmp_path):
    initial = joint._custom(joint._project(tmp_path / "local"))
    local, _ = resolve_fit(initial, strategy="local", batch_fit_mode="custom-joint")
    fitted = fitting.fit_worker_handler(local, None, None, None, multistart_once=True)
    project = api.select_candidate(fitted.updated_project, "left", "local-1")
    project = api.select_candidate(project, "right", "local-0")
    reopened = _cancel_and_reopen(project, tmp_path)
    assert reopened.ui_state.selected_candidate_ids == (("left", "local-1"), ("right", "local-0"))
    return reopened


def test_reopened_joint_publishes_new_local_results_without_previous_selections(tmp_path):
    project = _reopen_after_multistart(tmp_path)
    result = api.fit_project(project, history_read=False, history_write=False)

    assert not result.cancelled
    assert all(row.fit_result.best_candidate is not None for row in result.datasets), result.warnings
    updated = result.updated_project
    assert updated.refinement_restart is None
    assert updated.ui_state == replace(project.ui_state, selected_candidate_ids=())
    assert [d.dataset_id for d in updated.datasets] == ["left", "right"]
    for dataset in updated.datasets:
        (candidate,) = dataset.last_valid_result.candidates
        assert candidate.candidate_id == "local-0" and candidate.valid


@pytest.mark.parametrize("strategy", ["global", "local"])
def test_joint_numerical_failure_clears_results_checkpoints_and_selections(tmp_path, monkeypatch, strategy):
    if strategy == "local":
        project = _reopen_after_multistart(tmp_path)
    else:
        fitted = _fitted_joint(tmp_path / "global", "global")
        assert all(d.checkpoint.stage == "E" for d in fitted.datasets)
        project = api.select_candidate(fitted, "left", fitted.datasets[0].last_valid_result.best_candidate.candidate_id)

    def fail_analysis(*args, **kwargs):
        raise FloatingPointError("joint analysis failed")

    monkeypatch.setattr(fitting, "_analyze_joint_searches", fail_analysis)
    result = api.fit_project(project, history_read=False, history_write=False)

    assert not result.cancelled
    assert result.warnings == ("FloatingPointError: joint analysis failed",) * 2
    assert all(row.fit_result.confidence is api.ConfidenceClass.UNTRUSTED for row in result.datasets)
    cleared = result.updated_project
    assert cleared.ui_state == replace(project.ui_state, selected_candidate_ids=())
    assert all(
        d.last_valid_result is None and d.checkpoint is None and not d.scale_prior.enabled for d in cleared.datasets
    )
