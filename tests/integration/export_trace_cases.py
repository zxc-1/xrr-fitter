"""Read the published artifacts independently of the production projections.

Each format stores the same execution evidence in a different location. Check
the structured fields after parsing, including the XLSX source arrays and
the direct summary columns intended for filtering and aggregation.
"""

import csv
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from orsopy import fileio
from tests.support.export_sigma_cases import _automatic_sigma_project

import xrr_fitter.api as api
from xrr_fitter.services.fitting_phases import joint_execution


def dataset_paths(manifest, index):
    return {Path(f.path).name: manifest.run_directory / f.path for f in manifest.datasets[index].files}


def _assert_fields(evidence, **expected):
    assert {name: evidence[name] for name in expected} == expected


def assert_local_execution(evidence, result, name):
    assert result.execution.strategy == "local"
    assert evidence["declared_sources"][name] == "user"
    _assert_fields(
        evidence,
        selected_candidate_id=result.best_candidate.candidate_id,
        strategy="local",
        batch_fit_mode="independent",
        executed_stages=["local"],
        retained_search_stages=["local"],
        statistics_member=False,
        fit_group_id=None,
    )


def assert_execution_views(evidence, paths, manifest, index):
    row = pd.read_excel(paths["fit_result.xlsx"], sheet_name="RunInfo").iloc[0]
    lines = paths["run_log.txt"].read_text(encoding="utf-8").splitlines()
    ort = fileio.load_orso(paths["fit_result.ort"])[0].info.user_data["xrr_fitter.confidence"]
    inventory = json.loads((manifest.run_directory / "export_manifest.json").read_bytes())
    summary = pd.read_excel(manifest.run_directory / "compatibility_summary.xlsx", sheet_name="Summary")
    views = {
        "RunInfo": json.loads(row["fit_execution"]),
        "log": json.loads(next(line.split(": ", 1)[1] for line in lines if line.startswith("fit_execution: "))),
        "ORT": ort["fit_execution"],
        "manifest": inventory["datasets"][index]["fit_execution"],
        "Summary": json.loads(summary.iloc[index]["fit_execution"]),
    }
    for label, value in views.items():
        assert value == evidence, label
    with paths["parameters.csv"].open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert rows and all(json.loads(row["fit_execution"]) == evidence for row in rows)


def assert_weights(evidence, paths, dataset, manifest):
    result = dataset.last_valid_result
    _assert_fields(
        evidence,
        dataset_id=dataset.dataset_id,
        fit_point_count=sum(dataset.fit_mask),
        fit_mask_sha256=sha256(bytes(dataset.fit_mask)).hexdigest(),
        region_weights_sha256=sha256(result.region_weights.astype("<f8").tobytes()).hexdigest(),
        declared_initials={item.name: item.initial for item in result.parameter_definitions},
    )
    model = pd.read_excel(paths["fit_result.xlsx"], sheet_name="ModelResiduals")
    curves = pd.read_excel(manifest.run_directory / "compatibility_summary.xlsx", sheet_name="Curves")
    for frame in (model, curves):
        assert set(frame["selected_candidate_id"]) == {evidence["selected_candidate_id"]}
        np.testing.assert_allclose(frame["region_weight"], result.region_weights)
        np.testing.assert_array_equal(frame["region_label"], result.region_labels)


def export_contents(directory):
    for path in directory.rglob("*"):
        if path.suffix == ".xlsx":
            with ZipFile(path) as workbook:
                yield from (workbook.read(name) for name in workbook.namelist())
        elif path.is_file():
            yield path.read_bytes()


def assert_custom_joint(evidence, dataset, members):
    _assert_fields(
        evidence,
        batch_fit_mode="custom-joint",
        selected_candidate_id=dataset.last_valid_result.best_candidate.candidate_id,
        selected_count=2,
        actual_joint_count=2,
        joint_members=members,
        isolated_retry_count=0,
        passed_count=0,
        statistics_member=False,
        layer_statistics_counts={},
        shared_thickness={"component.0.thickness_a": "shared-thickness"},
        independent_thickness_count=1,
    )


def isolated_project(tmp_path, monkeypatch):
    """Fix only the two quality decisions; run the numerical work and publication."""
    project = _automatic_sigma_project(tmp_path)
    datasets = tuple(replace(project.datasets[i % 2], dataset_id=f"P{i + 1}") for i in range(12))
    project = replace(project, datasets=datasets, ui_state=api.ProjectUiState())
    retry = joint_execution._isolated_retry_result

    def decide(prefits, assess):
        return tuple("prefit quality failed" if p.prepared.dataset_id in {"P4", "P9"} else None for p in prefits)

    def reviewed(isolated, *args, **kwargs):
        outcome = retry(isolated, *args, **kwargs)
        assert outcome.fit_result.best_candidate.valid
        passed = isolated.dataset_id == "P4"
        return replace(outcome, passed=passed, reason=None if passed else "prefit quality failed; unresolved")

    monkeypatch.setattr(joint_execution, "_automatic_isolation_reasons", decide)
    monkeypatch.setattr(joint_execution, "_isolated_retry_result", reviewed)
    return api.fit_automatically(project, strategy="global", batch_fit_mode="auto-joint").updated_project


def assert_batch_members(summary, members, layer):
    assert set(summary["actual_joint_count"]) == {10}
    assert set(summary["layer_statistics_counts"].map(json.loads).map(lambda row: row[layer.layer_path])) == {11}
    assert summary.loc[summary["joint_member"], "dataset_id"].tolist() == members
    assert summary.loc[~summary["statistics_member"], "dataset_id"].tolist() == ["P9"]
    assert summary.loc[summary["role"] == "isolated_retry", "dataset_id"].tolist() == ["P4", "P9"]


def assert_automatic_counts(evidence, dataset, members):
    _assert_fields(
        evidence,
        selected_count=12,
        actual_joint_count=10,
        isolated_retry_count=2,
        passed_count=11,
        layer_statistics_counts={"component.0": 11},
        independent_thickness_count=0,  # Thickness was fixed, only density fitted.
        joint_members=members,
        joint_member=dataset.dataset_id in members,
        statistics_member=dataset.dataset_id != "P9",
        role=dataset.automation.role.value,
        import_batch_id="sigma-auto",
        automatic_reason=dataset.automation.reason,
        automatic_status=dataset.automation.status.value,
    )
    if dataset.dataset_id not in members:
        assert evidence["role"] == "isolated_retry"
        assert "prefit quality failed" in evidence["automatic_reason"]
        assert not evidence["shared_thickness"]
