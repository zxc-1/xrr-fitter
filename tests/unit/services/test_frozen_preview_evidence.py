"""Saved run evidence outranks a later configuration and stale publication flags."""

import json
from dataclasses import replace

import pytest
from tests.unit.io.test_export_tables import _context_with_parameter_metadata
from tests.unit.services.test_joint_recipe_execution import _project

import xrr_fitter.api as api
from xrr_fitter.io.export_tables import dataset_json_bytes
from xrr_fitter.io.project_codec import load_project, save_project
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus, DatasetAutomation
from xrr_fitter.model.fit_intent import FitExecution
from xrr_fitter.services.fit_execution import ExecutionLog


def _reopened_context(tmp_path, preview):
    context = _context_with_parameter_metadata()
    state = DatasetAutomation("batch", "group", AutomaticRole.SINGLE, AutomaticStatus.PASSED, statistics_member=True)
    execution = FitExecution("local", "independent", True, ("local",), (), preview=preview)
    fitted = replace(context.result, execution=execution)
    dataset = replace(context.dataset, automation=state, last_valid_result=fitted)
    config = replace(context.project.fit_config, skip_profiles=preview is False)
    path = tmp_path / "reopened.xrrproj.json"
    save_project(replace(context.project, datasets=(dataset,), fit_config=config), path)
    project = load_project(path)
    (row,) = project.datasets
    return replace(context, project=project, dataset=row, selected=row.last_valid_result.best_candidate)


@pytest.mark.parametrize("preview, member", [(True, False), (False, True), (None, True)])
def test_export_without_batch_statistics_respects_frozen_preview_after_reopen(tmp_path, preview, member):
    context = _reopened_context(tmp_path, preview)
    assert context.statistics is None and context.dataset.automation.statistics_member
    evidence = json.loads(dataset_json_bytes(context))["run_info"]["fit_execution"]
    assert evidence.get("preview") is preview
    assert evidence["statistics_member"] is member
    assert not evidence["joint_member"] and "passed_count" not in evidence


def test_one_frozen_preview_disqualifies_the_whole_passed_joint_history(tmp_path, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))
    original = ExecutionLog._evidence

    def freeze(self, project, dataset, state):
        # Retain real final candidates, residual owners and PASSED flags. Only
        # the second member was frozen against a different analysis setting.
        if dataset.dataset_id == "right" and state is dataset.last_valid_result:
            project = replace(project, fit_config=replace(project.fit_config, skip_profiles=True))
        return original(self, project, dataset, state)

    monkeypatch.setattr(ExecutionLog, "_evidence", freeze)
    project = _project(tmp_path / "joint")
    result = api.fit_project(project, batch_fit_mode="auto-joint", strategy="smart", history_read=False)
    published = result.updated_project
    assert not published.fit_config.skip_profiles
    assert [d.last_valid_result.execution.preview for d in published.datasets] == [False, True]
    assert all(d.automation.status is AutomaticStatus.PASSED for d in published.datasets)
    assert all(d.automation.role is AutomaticRole.JOINT for d in published.datasets)
    assert not api.list_fit_history()
