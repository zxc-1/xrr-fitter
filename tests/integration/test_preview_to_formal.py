from __future__ import annotations

from dataclasses import replace

import pytest
from tests.integration.test_automatic_publication_roundtrip import SINGLE_THICKNESS, _synthetic_project

import xrr_fitter.api as api
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.services import fitting


def _observe_search_modes(monkeypatch):
    modes = []
    run_search = fitting._run_single_search

    def observe_search(request, *args, **kwargs):
        modes.append(request.problem.config.skip_profiles)
        return run_search(request, *args, **kwargs)

    monkeypatch.setattr(fitting, "_run_single_search", observe_search)
    return modes


def _assert_preview_dataset(dataset):
    result = dataset.last_valid_result
    assert result.execution.preview is True
    assert result.uncertainty.profiles == ()
    assert result.classification_evidence
    assert dataset.automation.statistics_member is False


def _change_preview_to_formal(project):
    dataset = project.datasets[0]
    settings = tuple(
        replace(item, initial=74.0) if item.name == SINGLE_THICKNESS else item for item in dataset.parameter_settings
    )
    changed = api.set_parameter_settings(project, dataset.dataset_id, settings)
    return api.set_fit_config(changed, replace(changed.fit_config, skip_profiles=False))


def _assert_formal_dataset(dataset):
    result = dataset.last_valid_result
    assert result.execution.preview is False
    assert "profiles_skipped" not in result.classification_evidence


def _assert_not_automatically_archived(project, history_root):
    summary = api.summarize_automatic_results(project)
    assert all(not item.statistics_member for item in summary.datasets)
    assert not summary.uniformity
    assert not history_root.exists()
    assert HistoryStore(history_root).read() == ()


def test_saved_preview_parameter_edit_runs_formal_fit_without_history_or_statistics_leakage(tmp_path, monkeypatch):
    history_root = tmp_path / "isolated-history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(history_root))
    project_dir = tmp_path / "synthetic-project"
    project_dir.mkdir()
    source = _synthetic_project(project_dir, periodic=False)
    preview = api.set_fit_config(
        source,
        replace(source.fit_config, automatic_strategy="smart", skip_profiles=True),
    )

    search_modes = _observe_search_modes(monkeypatch)
    preview_result = api.fit_automatically(preview, history_read=False, history_write=False)
    preview_dataset = preview_result.updated_project.datasets[0]
    _assert_preview_dataset(preview_dataset)
    assert not history_root.exists()

    saved = tmp_path / "preview.xrrproj.json"
    api.save_project(preview_result.updated_project, saved)
    reopened = api.load_project(saved)
    assert reopened.datasets[0].last_valid_result.execution.preview is True

    formal = _change_preview_to_formal(reopened)
    result = api.fit_automatically(formal, history_read=False, history_write=False)

    assert search_modes == [True, False]
    formal_dataset = result.updated_project.datasets[0]
    _assert_formal_dataset(formal_dataset)
    formal_path = tmp_path / "formal.xrrproj.json"
    api.save_project(result.updated_project, formal_path)
    formal_reopened = api.load_project(formal_path)
    reopened_dataset = formal_reopened.datasets[0]
    _assert_formal_dataset(reopened_dataset)
    summary = api.summarize_automatic_results(formal_reopened)
    assert summary.datasets[0].statistics_member is reopened_dataset.automation.statistics_member
    assert summary.datasets[0].statistics_member is (reopened_dataset.automation.status is api.AutomaticStatus.PASSED)
    assert not history_root.exists()
    assert HistoryStore(history_root).read() == ()


@pytest.mark.parametrize(
    ("error", "expected_status"),
    [
        (InterruptedError("cancelled at analysis boundary"), api.AutomaticStatus.REFINING),
        (RuntimeError("analysis failed at boundary"), api.AutomaticStatus.FAILED),
    ],
    ids=("analysis-cancelled", "analysis-failed"),
)
def test_interrupted_or_failed_real_automatic_analysis_is_not_qualified_or_archived(
    tmp_path, monkeypatch, error, expected_status
):
    history_root = tmp_path / "isolated-history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(history_root))
    source = _synthetic_project(tmp_path, periodic=False)
    project = api.set_fit_config(source, replace(source.fit_config, automatic_strategy="smart"))
    analyze = fitting.run_analysis
    analysis_calls = []

    def interrupt_analysis(request, **kwargs):
        analysis_calls.append(request)
        assert analyze(request, **kwargs) is not None
        raise error

    monkeypatch.setattr(fitting, "run_analysis", interrupt_analysis)
    result = api.fit_automatically(project, history_read=False, history_write=True)

    assert analysis_calls
    dataset = result.updated_project.datasets[0]
    assert dataset.automation.status is expected_status
    assert dataset.automation.statistics_member is False
    _assert_not_automatically_archived(result.updated_project, history_root)
