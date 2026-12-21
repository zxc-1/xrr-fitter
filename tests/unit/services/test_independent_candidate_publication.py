"""Candidate selections belong to the independent result that supplied them."""

from dataclasses import replace

import pytest
from tests.support.model_cases import final_fit_result, fit_candidate
from tests.unit.services import test_independent_batch as independent
from tests.unit.services.test_skip_profiles import _fast_single_project

import xrr_fitter.api as api
from xrr_fitter.services import batch_publication, fitting


def test_local_rerun_publishes_single_candidate_after_multistart_selection(tmp_path):
    project = _fast_single_project(tmp_path, skip_profiles=True)
    config = replace(
        project.fit_config,
        master_seed=101,
        local_workers=1,
        manual_strategy="local",
        batch_fit_mode="independent",
    )
    project = api.set_fit_config(project, config)
    fitted = fitting.fit_worker_handler(project, None, None, None, multistart_once=True)
    selected = api.select_candidate(fitted.updated_project, "curve", "local-1")

    result = api.fit_project(selected, history_read=False, history_write=False)

    assert not result.cancelled
    updated = result.updated_project
    assert updated.ui_state == replace(selected.ui_state, selected_candidate_ids=())
    (dataset,) = updated.datasets
    assert dataset.last_valid_result is result.datasets[0].fit_result
    (candidate,) = dataset.last_valid_result.candidates
    assert candidate.candidate_id == "local-0" and candidate.valid


@pytest.fixture
def selected_pair(tmp_path):
    project = independent._project(tmp_path)
    prior = final_fit_result(fit_candidate("local-0"), fit_candidate("local-1", 2.0))
    datasets = tuple(replace(dataset, last_valid_result=prior) for dataset in project.datasets)
    project = replace(project, datasets=datasets)
    for dataset in datasets:
        project = api.select_candidate(project, dataset.dataset_id, "local-1")
    return project


@pytest.mark.parametrize(
    "error", [InterruptedError("cancelled"), FloatingPointError("solve failed")], ids=["cancelled", "failed"]
)
def test_only_finished_row_loses_selection_even_when_candidate_id_is_reused(selected_pair, error):
    completed = final_fit_result(fit_candidate("local-0"), fit_candidate("local-1", 3.0))
    saved = independent._stage_checkpoint("C")
    snapshots = []

    def fit(prepared, *, checkpoint, **kwargs):
        checkpoint(saved)
        if prepared.dataset_id == "zeta":
            return completed
        raise error

    result = independent._fit_independently(
        selected_pair, independent._prepared_stub, fit, checkpoint_callback=snapshots.append
    )

    assert result.cancelled is isinstance(error, InterruptedError)
    assert str(error) in result.datasets[1].fit_result.warnings[0]
    assert snapshots[0].ui_state == selected_pair.ui_state
    expected = replace(selected_pair.ui_state, selected_candidate_ids=(("alpha", "local-1"),))
    assert snapshots[1].ui_state == expected
    assert snapshots[-1].ui_state == result.updated_project.ui_state == expected
    first, second = result.updated_project.datasets
    assert first.last_valid_result is completed
    assert second.last_valid_result is selected_pair.datasets[1].last_valid_result
    assert second.checkpoint is saved


def test_preparation_failure_clears_result_and_selection_before_next_row(selected_pair):
    def prepare(project, dataset_id, seed):
        if dataset_id == "zeta":
            raise ValueError("compile failed")
        return independent._prepared_stub(project, dataset_id, seed)

    def fit(prepared, *, checkpoint, **kwargs):
        checkpoint(independent._stage_checkpoint("C"))
        return final_fit_result(fit_candidate("local-0"))

    snapshots = []
    result = independent._fit_independently(selected_pair, prepare, fit, checkpoint_callback=snapshots.append)

    assert not result.cancelled
    assert result.warnings == ("ValueError: compile failed",)
    assert snapshots[0].ui_state.selected_candidate_ids == (("alpha", "local-1"),)
    assert result.updated_project.datasets[0].last_valid_result is None
    assert result.updated_project.datasets[1].last_valid_result is result.datasets[1].fit_result
    assert result.updated_project.ui_state.selected_candidate_ids == ()


def test_automatic_failure_clears_selection_only_for_failed_row(selected_pair):
    original, untouched = selected_pair.datasets
    route = api.DatasetAutomation("batch", "group", api.AutomaticRole.SINGLE, api.AutomaticStatus.REFINING)
    original = replace(original, automation=route, checkpoint=independent._stage_checkpoint("C"))
    project = replace(selected_pair, datasets=(original, untouched))

    updated, row = batch_publication._commit_automatic_failure(project, 0, original, ValueError("fit failed"))

    assert row.fit_result.warnings == ("ValueError: fit failed",)
    failed, other = updated.datasets
    assert failed.automation.status is api.AutomaticStatus.FAILED
    assert failed.last_valid_result is failed.checkpoint is None
    assert other is untouched
    assert updated.ui_state == replace(selected_pair.ui_state, selected_candidate_ids=(("alpha", "local-1"),))
