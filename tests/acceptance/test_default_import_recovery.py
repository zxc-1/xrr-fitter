"""Unseeded filename import acceptance; run explicitly with the offline matrix."""

from __future__ import annotations

import numpy as np
import pytest
from tests.support.automatic_recovery import parameter_value
from tests.support.default_import_metrics import dataset_record
from tests.support.default_import_recovery import (
    BATCH_CASES,
    DEVELOPMENT_CASES,
    NEGATIVE_CASES,
    Acquisition,
    default_bilayer_project,
    default_count_project,
    default_film_project,
)

import xrr_fitter.api as api


@pytest.mark.parametrize("case", DEVELOPMENT_CASES, ids=lambda case: case.identifier)
@pytest.mark.slow
def test_default_count_import_recovers_parameters_and_passes(tmp_path, case):
    imported = default_count_project(tmp_path, (case,))
    result = api.fit_automatically(imported)
    record = dataset_record(result.updated_project, case, Acquisition())
    assert record["acceptance_passed"], record


@pytest.mark.parametrize("case", NEGATIVE_CASES, ids=lambda case: case.identifier)
@pytest.mark.slow
def test_missing_declared_layer_cannot_pass(tmp_path, case):
    imported = default_count_project(tmp_path, (case,))
    result = api.fit_automatically(imported)
    record = dataset_record(result.updated_project, case, Acquisition())
    assert record["status"] != "passed", record
    assert record["negative_control"]["separation_passed"], record
    assert record["statistics_member"] is False


@pytest.mark.slow
def test_default_batch_refines_jointly_and_reports_uniformity(tmp_path):
    imported = default_count_project(tmp_path, BATCH_CASES)
    result = api.fit_automatically(imported)
    rows = [dataset_record(result.updated_project, case, Acquisition()) for case in BATCH_CASES]
    assert all(row["acceptance_passed"] for row in rows), rows
    assert all(row["role"] == "joint" and row["statistics_member"] for row in rows), rows
    thicknesses = [row["parameters"]["component.0.thickness_a"] for row in rows]
    assert thicknesses == sorted(thicknesses)
    uniformity = api.summarize_automatic_results(result.updated_project).uniformity
    assert uniformity and uniformity[0].count == 4


def _assert_default_bilayer_recovery(dataset) -> None:
    result = dataset.last_valid_result
    _assert_clean_residuals(result)
    assert parameter_value(dataset, "component.0.thickness_a") == pytest.approx(40.0, abs=0.5)
    assert parameter_value(dataset, "component.1.thickness_a") == pytest.approx(180.0, abs=0.5)
    assert parameter_value(dataset, "component.1.density_scale") == pytest.approx(0.94, rel=0.01)
    assert "instrument.background" not in result.uncertainty.boundary_hits
    assert dataset.automation.status is api.AutomaticStatus.PASSED


def _assert_clean_residuals(result):
    assert result.best_candidate.objective < 0.005
    assert np.sqrt(np.mean(result.best_candidate.log_residuals_decades**2)) < 0.005
    assert result.uncertainty.systematic_residual is False


@pytest.mark.slow
def test_default_filename_import_recovers_absorbing_bilayer(tmp_path) -> None:
    project = default_bilayer_project(tmp_path)
    initial = project.datasets[0]
    assert tuple(layer.thickness_a for layer in initial.structure.components) == (100.0, 100.0, 10.0)

    fitted = api.fit_automatically(project).updated_project

    _assert_default_bilayer_recovery(fitted.datasets[0])
    saved = tmp_path / "default-bilayer.xrrproj.json"
    api.save_project(fitted, saved)
    loaded = api.load_project(saved)
    assert api.inspect_sources(loaded).valid is True
    assert (
        loaded.datasets[0].last_valid_result.best_candidate.objective
        == fitted.datasets[0].last_valid_result.best_candidate.objective
    )


@pytest.mark.parametrize(("material", "thickness"), (("SiO2", 800.0), ("Mo", 180.0)))
@pytest.mark.slow
def test_default_import_preserves_observed_thickness_basins(tmp_path, material, thickness) -> None:
    project = default_film_project(tmp_path, material, thickness)
    assert project.datasets[0].structure.components[0].thickness_a == 100.0

    fitted = api.fit_automatically(project).updated_project.datasets[0]

    result = fitted.last_valid_result
    assert result is not None, fitted.automation.reason
    _assert_clean_residuals(result)
    assert parameter_value(fitted, "component.0.thickness_a") == pytest.approx(thickness, rel=0.005)
