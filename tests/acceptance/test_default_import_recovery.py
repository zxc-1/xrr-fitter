"""Unseeded filename import acceptance; run explicitly with the offline matrix."""

from __future__ import annotations

import pytest
from tests.support.default_import_metrics import dataset_record
from tests.support.default_import_recovery import (
    BATCH_CASES,
    DEVELOPMENT_CASES,
    NEGATIVE_CASES,
    Acquisition,
    default_count_project,
)

import xrr_fitter.api as api

pytestmark = pytest.mark.slow


@pytest.mark.parametrize("case", DEVELOPMENT_CASES, ids=lambda case: case.identifier)
def test_default_count_import_recovers_parameters_and_passes(tmp_path, case):
    imported = default_count_project(tmp_path, (case,))
    result = api.fit_automatically(imported)
    record = dataset_record(result.updated_project, case, Acquisition())
    assert record["acceptance_passed"], record


@pytest.mark.parametrize("case", NEGATIVE_CASES, ids=lambda case: case.identifier)
def test_missing_declared_layer_cannot_pass(tmp_path, case):
    imported = default_count_project(tmp_path, (case,))
    result = api.fit_automatically(imported)
    record = dataset_record(result.updated_project, case, Acquisition())
    assert record["status"] != "passed", record
    assert record["statistics_member"] is False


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
