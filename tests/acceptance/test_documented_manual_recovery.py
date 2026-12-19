"""Opt-in manual acceptance; scheduling stays separate from ordinary PR jobs."""

from __future__ import annotations

import json

import pytest
from tests.support.default_import_metrics import dataset_record
from tests.support.default_import_recovery import DEVELOPMENT_CASES, NEGATIVE_CASES, Acquisition, default_count_project
from tests.support.manual_recovery import (
    COUNT_CASES,
    EXAMPLE_CASES,
    QUALIFIED,
    documented_settings,
    example_project,
    example_truth_metrics,
    manual_count_project,
    negative_control_downgraded,
    run_documented_manual,
)

EXAMPLES = tuple(EXAMPLE_CASES.values())
MANUAL_CASES = tuple(value for name, value in COUNT_CASES.items() if name != "N1-free")


@pytest.mark.slow
@pytest.mark.parametrize(
    "stem, thicknesses", EXAMPLES, ids=("single-truth", "single-150", "periodic-truth", "periodic-26-46")
)
def test_documented_examples_recover_without_bootstrap_veto(tmp_path, stem, thicknesses):
    project = example_project(stem, thicknesses)

    updated, record = run_documented_manual(project, tmp_path)
    record.update(example_truth_metrics(updated, stem))
    (tmp_path / "manual-metrics.json").write_text(json.dumps(record, indent=2))

    assert updated.datasets[0].last_valid_result.confidence in QUALIFIED, record
    assert record["objective"] <= record["truth_objective"] + max(0.01, 0.005 * record["truth_objective"]), record
    assert all(item["passed"] for item in record["measurements"]), record


@pytest.mark.slow
@pytest.mark.parametrize("identifier, thicknesses, fixed_resolution", MANUAL_CASES, ids=("N1-fixed", "A1", "C1"))
def test_manual_count_recovery_uses_the_documented_material_and_default_budget(
    tmp_path, identifier, thicknesses, fixed_resolution
):
    case = next(item for item in DEVELOPMENT_CASES if item.identifier == identifier)
    project = manual_count_project(tmp_path, case, thicknesses, fixed_resolution=fixed_resolution)

    updated, timing = run_documented_manual(project, tmp_path)
    record = dataset_record(updated, case, Acquisition()) | timing
    (tmp_path / "manual-metrics.json").write_text(json.dumps(record, indent=2))

    assert record["numerically_correct"], record
    assert updated.datasets[0].last_valid_result.confidence in QUALIFIED, record


@pytest.mark.slow
@pytest.mark.parametrize("case", NEGATIVE_CASES, ids=lambda case: case.identifier)
def test_manual_missing_layer_is_never_trusted(tmp_path, case):
    project = documented_settings(default_count_project(tmp_path, (case,)))

    updated, timing = run_documented_manual(project, tmp_path)
    record = dataset_record(updated, case, Acquisition()) | timing
    (tmp_path / "manual-metrics.json").write_text(json.dumps(record, indent=2))

    assert record["negative_control"]["separation_passed"], record
    assert negative_control_downgraded(updated.datasets[0].last_valid_result), record


@pytest.mark.slow
def test_free_resolution_cannot_make_a_wrong_n1_solution_trusted(tmp_path):
    case = next(item for item in DEVELOPMENT_CASES if item.identifier == "N1")
    project = manual_count_project(tmp_path, case, (550.0,))

    updated, timing = run_documented_manual(project, tmp_path)
    record = dataset_record(updated, case, Acquisition()) | timing
    (tmp_path / "manual-metrics.json").write_text(json.dumps(record, indent=2))

    if not record["numerically_correct"]:
        assert updated.datasets[0].last_valid_result.confidence not in QUALIFIED, record
