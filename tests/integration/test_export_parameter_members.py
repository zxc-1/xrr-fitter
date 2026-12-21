"""Verify ownership across fit, save, reopen, selection and export.

The current curve belongs to the selected candidate, while the complete
snapshot can still own inference for the winner. Batch tests distinguish
actual joint members, isolated retries and the final layer denominator.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from orsopy import fileio
from tests.integration import export_trace_cases as trace
from tests.integration.test_export_workflow import (
    _assert_export_matches_saved_result,
    _export_inference_views,
    _mode_project,
    _thickness_only,
)
from tests.support.export_sigma_cases import _assert_saved_sigmas, _assert_thickness_sigma, _automatic_sigma_project
from tests.unit.services.test_history_execution import SINGLE_THICKNESS
from tests.unit.services.test_history_execution import _project as _history_project

import xrr_fitter.api as api
from xrr_fitter.io.fit_history import HistoryStore

TRACE_FORMATS = (api.ExportFormat.JSON, api.ExportFormat.XLSX, api.ExportFormat.CSV, api.ExportFormat.ORT)


def test_local_export_retains_declared_sources_and_selected_stages_after_reopen(tmp_path):
    project = _mode_project(tmp_path, "gaussian", False)
    dataset = project.datasets[0]
    name = "component.0.thickness_a"
    settings = tuple(replace(s, initial_source="user") if s.name == name else s for s in dataset.parameter_settings)
    project = api.set_parameter_settings(project, dataset.dataset_id, settings)
    fitted = api.fit_project(project, strategy="local", batch_fit_mode="independent").updated_project
    saved = tmp_path / "local.xrrproj.json"
    api.save_project(fitted, saved)
    loaded = api.load_project(saved)
    manifest = api.export_result(loaded, tmp_path / "exports", formats=TRACE_FORMATS)
    paths = trace.dataset_paths(manifest, 0)
    info = json.loads(paths["fit_result.json"].read_bytes())["run_info"]
    evidence = info["fit_execution"]
    trace.assert_local_execution(evidence, loaded.datasets[0].last_valid_result, name)
    trace.assert_execution_views(evidence, paths, manifest, 0)
    trace.assert_weights(evidence, paths, loaded.datasets[0], manifest)


def _reopen(project, tmp_path):
    path = tmp_path / "fitted.xrrproj.json"
    api.save_project(project, path)
    return api.load_project(path)


def test_preview_stays_provisional_after_reopen_and_export(tmp_path, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))
    source = _history_project(tmp_path / "input")
    preview = api.set_fit_config(source, replace(source.fit_config, skip_profiles=True))
    events = []
    result = api.fit_project(preview, strategy="local", progress_callback=events.append)
    assert next(e for e in events if e.stage == "local").preview_model_normalized is not None
    loaded = _reopen(result.updated_project, tmp_path)
    fitted = loaded.datasets[0].last_valid_result
    assert fitted.execution.preview is True
    assert not fitted.uncertainty.profiles
    assert not loaded.datasets[0].automation.statistics_member
    assert not api.list_fit_history()
    _assert_exported_preview(loaded, tmp_path)
    formal = api.set_fit_config(loaded, replace(loaded.fit_config, skip_profiles=False))
    assert formal.datasets[0].last_valid_result is None
    published = api.fit_project(formal, strategy="local")
    assert published.datasets[0].fit_result.execution.preview is False


def _assert_exported_preview(loaded, tmp_path):
    manifest = api.export_result(loaded, tmp_path / "exports", formats=TRACE_FORMATS)
    paths = trace.dataset_paths(manifest, 0)
    info = json.loads(paths["fit_result.json"].read_bytes())["run_info"]["fit_execution"]
    assert info["preview"] is True and info["statistics_member"] is False
    trace.assert_execution_views(info, paths, manifest, 0)


def test_export_history_reopens_without_store_and_only_identifies_anonymous_start(tmp_path, monkeypatch):
    history = tmp_path / "private-history-marker"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(history))
    donor = _history_project(tmp_path / "private-donor-marker")
    original = replace(donor.datasets[0], display_name="private-display-marker")
    api.fit_project(replace(donor, datasets=(original,)), strategy="smart", history_read=False)
    (record,) = HistoryStore(history).read()
    new = _history_project(tmp_path / "next", shift=True)
    fitted = api.fit_project(new, strategy="local", history_write=False).updated_project
    monkeypatch.delenv("XRR_HISTORY_DIR")
    loaded = _reopen(fitted, tmp_path)
    manifest = api.export_result(loaded, tmp_path / "exports", formats=TRACE_FORMATS)
    paths = trace.dataset_paths(manifest, 0)
    evidence = json.loads(paths["fit_result.json"].read_bytes())["run_info"]["fit_execution"]
    trace.assert_execution_views(evidence, paths, manifest, 0)
    assert evidence["history_id"] == record.record_id
    assert evidence["history_initials"] == {SINGLE_THICKNESS: record.parameters[SINGLE_THICKNESS]}
    assert evidence["declared_initials"][SINGLE_THICKNESS] == 70.0
    assert evidence["declared_sources"][SINGLE_THICKNESS] == "default"
    assert evidence["replay"]["members"] == [loaded.datasets[0].dataset_id]
    for content in trace.export_contents(manifest.run_directory):
        assert b"private-" not in content
        assert original.source_sha256.encode() not in content


def _sampled_project(tmp_path):
    source = _mode_project(tmp_path, "gaussian", False)
    fitted = api.fit_project(source, strategy="global", batch_fit_mode="independent").updated_project
    (dataset,) = fitted.datasets
    winner = dataset.last_valid_result.best_candidate
    sampled = api.run_mcmc(fitted, dataset.dataset_id, winner.candidate_id, api.McmcConfig(8, 1, 4))
    report = sampled.datasets[0].last_valid_result.uncertainty
    assert report.mcmc.candidate_id == winner.candidate_id
    assert report.bootstrap_evidence is not None
    return sampled


def test_selected_alternative_does_not_export_winner_inference_after_reopen(tmp_path):
    sampled = _sampled_project(tmp_path)
    (dataset,) = sampled.datasets
    result = dataset.last_valid_result
    other = next(c for c in result.candidates if c.valid and c is not result.best_candidate)
    selected = api.select_candidate(sampled, dataset.dataset_id, other.candidate_id)
    manifest = api.export_result(_reopen(selected, tmp_path), tmp_path / "exports", formats=TRACE_FORMATS)
    paths = trace.dataset_paths(manifest, 0)
    payload = json.loads(paths["fit_result.json"].read_bytes())
    evidence = payload["run_info"]["fit_execution"]
    assert evidence["best_candidate_id"] == result.best_candidate.candidate_id
    assert evidence["selected_candidate_id"] == payload["model_residuals"]["candidate_id"] == other.candidate_id
    assert payload["fit_result"]["uncertainty"] is None
    assert not fileio.load_orso(paths["fit_result.ort"])[0].info.user_data["xrr_fitter.confidence"]["error_bars"]
    trace.assert_execution_views(evidence, paths, manifest, 0)
    _assert_no_selected_inference(manifest)
    snapshot = api.load_project(manifest.run_directory / "project_snapshot.xrrproj.json")
    assert snapshot.datasets[0].last_valid_result.uncertainty.mcmc.candidate_id == result.best_candidate.candidate_id


def _assert_no_selected_inference(manifest):
    for view in _export_inference_views(manifest.run_directory, manifest.datasets[0].files):
        assert view["bootstrap_evidence"] is None and not view["profiles"]
        assert "candidate mismatch" in view["unavailable_reason"]


def test_model_mask_or_constraints_invalidate_sampled_result_after_reopen(tmp_path):
    sampled = _sampled_project(tmp_path)
    (dataset,) = sampled.datasets
    mask = np.array(dataset.fit_mask)
    mask[np.flatnonzero(mask)[0]] = False
    (layer,) = dataset.structure.components
    stack = replace(dataset.structure, components=(replace(layer, thickness_a=layer.thickness_a + 1),))
    target = api.ParameterReference(dataset.dataset_id, SINGLE_THICKNESS)
    rule = api.ConstraintRule(target, api.ConstraintNode("const", value=layer.thickness_a))
    for changed in (
        api.set_fit_mask(sampled, dataset.dataset_id, mask),
        api.set_structure(sampled, dataset.dataset_id, stack),
        api.set_constraint_rules(sampled, (rule,)),
    ):
        loaded = _reopen(changed, tmp_path)
        assert loaded.datasets[0].last_valid_result is None
        with pytest.raises(ValueError, match="no fit result"):
            api.export_result(loaded, tmp_path / "invalid", formats=TRACE_FORMATS)


def test_removed_automatic_joint_member_invalidates_remaining_statistics_and_export(tmp_path):
    project = _automatic_sigma_project(tmp_path)
    fitted = api.fit_automatically(project, strategy="global", batch_fit_mode="auto-joint").updated_project
    assert api.summarize_automatic_results(fitted).uniformity[0].count == 2
    loaded = _reopen(api.remove_dataset(fitted, fitted.datasets[-1].dataset_id), tmp_path)
    summary = api.summarize_automatic_results(loaded)
    assert not summary.uniformity
    assert not summary.datasets[0].statistics_member
    with pytest.raises(ValueError, match="joint members|no fit result"):
        api.export_result(loaded, tmp_path / "invalid", formats=TRACE_FORMATS)


def test_export_preflights_saved_joint_bootstrap_against_current_layout(tmp_path):
    project = _mode_project(tmp_path, "gaussian", True)
    fitted = api.fit_project(project, strategy="global", batch_fit_mode="custom-joint").updated_project
    assert fitted.datasets[0].last_valid_result.uncertainty.bootstrap_evidence is not None
    (rule,) = fitted.sharing_rules
    stale = replace(fitted, sharing_rules=(replace(rule, sharing_key="replaced"),))
    with pytest.raises(ValueError, match="joint bootstrap"):
        api.export_result(stale, tmp_path / "invalid", formats=TRACE_FORMATS)
    assert not (tmp_path / "invalid").exists()


def test_custom_joint_counts_shared_thickness_once_after_reopen(tmp_path):
    project = _mode_project(tmp_path, "gaussian", True)
    fitted = api.fit_project(project, strategy="local", batch_fit_mode="custom-joint").updated_project
    loaded = _reopen(fitted, tmp_path)
    manifest = api.export_result(loaded, tmp_path / "joint", formats=TRACE_FORMATS)
    workbook = manifest.run_directory / "batch_summary.xlsx"
    summary = pd.read_excel(workbook, sheet_name="Summary")
    members = [d.dataset_id for d in loaded.datasets]
    assert list(summary["dataset_id"]) == members
    for index, dataset in enumerate(loaded.datasets):
        paths = trace.dataset_paths(manifest, index)
        evidence = json.loads(paths["fit_result.json"].read_bytes())["run_info"]["fit_execution"]
        trace.assert_execution_views(evidence, paths, manifest, index)
        assert json.loads(summary.iloc[index]["fit_execution"]) == evidence
        trace.assert_custom_joint(evidence, dataset, members)
    assert list(summary["independent_thickness_count"]) == [1, 1]
    assert summary["joint_member"].all()
    assert not summary["statistics_member"].any()
    parameters = pd.read_excel(workbook, sheet_name="Parameters")
    assert list(parameters["shared_thickness_axis"].dropna()) == ["shared-thickness"] * 2


def test_automatic_export_separates_joint_retries_and_layer_denominators(tmp_path, monkeypatch):
    fitted = trace.isolated_project(tmp_path, monkeypatch)
    loaded = _reopen(fitted, tmp_path)
    assert api.summarize_automatic_results(loaded) == api.summarize_automatic_results(fitted)
    (layer,) = api.summarize_automatic_results(loaded).uniformity
    assert layer.count == 11
    manifest = api.export_result(loaded, tmp_path / "batch", formats=TRACE_FORMATS)
    summary = pd.read_excel(manifest.run_directory / "batch_summary.xlsx", sheet_name="Summary")
    assert list(summary["dataset_id"]) == [f"P{i + 1}" for i in range(12)]
    members = [key for key in summary["dataset_id"] if key not in {"P4", "P9"}]
    for i, dataset in enumerate(loaded.datasets):
        evidence = json.loads(summary.iloc[i]["fit_execution"])
        trace.assert_automatic_counts(evidence, dataset, members)
        if i in {0, 3, 8}:
            trace.assert_execution_views(evidence, trace.dataset_paths(manifest, i), manifest, i)
    trace.assert_batch_members(summary, members, layer)


def _nonshared_project(tmp_path: Path, noise_model: str) -> api.XrrProject:
    value = api.set_sharing_rules(_mode_project(tmp_path, noise_model, True), ())
    second = value.datasets[1]
    observations = np.loadtxt(tmp_path / "observations.xy")
    observations[:, 2 if noise_model == "gaussian" else 1] *= 2
    source = tmp_path / "second-observations.xy"
    np.savetxt(source, observations, fmt="%.17g")
    value = api.remove_dataset(value, second.dataset_id)
    value = api.add_dataset(value, source, second.instrument, beam=second.beam, column_mapping=second.column_mapping)
    dataset_id = value.datasets[-1].dataset_id
    value = api.set_structure(value, dataset_id, second.structure)
    value = _thickness_only(value, dataset_id)
    return api.set_batch_mode(value, "joint")


def _assert_nonshared_member_axis(project: api.XrrProject) -> None:
    report = project.datasets[0].last_valid_result.uncertainty
    assert report.covariance is not None
    assert report.parameter_sigma[0] != report.parameter_sigma[1]
    expected_members = tuple(
        (api.ParameterReference(item.dataset_id, "component.0.thickness_a"),) for item in project.datasets
    )
    assert report.parameter_members == expected_members


@pytest.mark.parametrize("noise_model", ("gaussian", "poisson"))
def test_nonshared_joint_exports_each_members_own_saved_sigma(tmp_path: Path, noise_model: str) -> None:
    value = _nonshared_project(tmp_path, noise_model)
    operation = api.fit_project(value)
    assert all(item.fit_result.best_candidate is not None for item in operation.datasets), operation.warnings
    fitted = operation.updated_project
    project_path = tmp_path / "nonshared.xrrproj.json"
    api.save_project(fitted, project_path)
    loaded = api.load_project(project_path)
    manifest = api.export_result(
        loaded, tmp_path / "exports", formats=(*api.DEFAULT_FORMATS, api.ExportFormat.ORT, api.ExportFormat.CSV)
    )

    _assert_nonshared_member_axis(loaded)
    for dataset in loaded.datasets:
        _assert_thickness_sigma(manifest, dataset, f"{dataset.dataset_id}:component.0.thickness_a")
        _assert_export_matches_saved_result(manifest, dataset)


def _assert_automatic_member(dataset, members, manifest) -> None:
    assert dataset.automation.role is api.AutomaticRole.JOINT
    assert dataset.automation.status is api.AutomaticStatus.PASSED
    report = dataset.last_valid_result.uncertainty
    assert report.parameter_members == members
    assert report.covariance is not None
    assert report.parameter_sigma[0] > 0.0
    expected = {parameter.name: None for parameter in dataset.last_valid_result.best_candidate.parameters}
    expected["component.0.density_scale"] = float(report.parameter_sigma[0])
    _assert_saved_sigmas(manifest, dataset.dataset_id, expected)
    _assert_export_matches_saved_result(manifest, dataset)


def test_automatic_joint_exports_saved_sigma_without_persisted_project_sharing_rules(tmp_path: Path) -> None:
    value = _automatic_sigma_project(tmp_path)
    fitted = api.fit_automatically(value).updated_project
    project_path = tmp_path / "automatic.xrrproj.json"
    api.save_project(fitted, project_path)
    loaded = api.load_project(project_path)
    manifest = api.export_result(
        loaded, tmp_path / "exports", formats=(*api.DEFAULT_FORMATS, api.ExportFormat.ORT, api.ExportFormat.CSV)
    )

    assert loaded.batch_mode == "independent"
    assert loaded.sharing_rules == ()
    members = (
        tuple(api.ParameterReference(dataset.dataset_id, "component.0.density_scale") for dataset in loaded.datasets),
    )
    for dataset in loaded.datasets:
        _assert_automatic_member(dataset, members, manifest)
