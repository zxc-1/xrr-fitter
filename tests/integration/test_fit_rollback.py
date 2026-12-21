"""Exercise global CLI fitting without mutating its source or history."""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

from tests.integration.test_automatic_publication_roundtrip import _synthetic_project
from tests.integration.test_cli_workflow import ROOT, _guarded_environment

import xrr_fitter.api as api
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.model.fit_history import FitHistoryRecord


def _project(directory: Path) -> api.XrrProject:
    directory.mkdir(parents=True)
    value = _synthetic_project(directory, periodic=False)
    config = value.fit_config
    budget = replace(
        config.budget,
        short_de_maxiter=0,
        full_de_maxiter=0,
        local_min_nfev=5,
        local_nfev_per_parameter=1,
        bootstrap_samples=1,
    )
    return api.set_fit_config(
        value,
        replace(config, budget=budget, local_workers=1, skip_profiles=True, scale_prior_enabled=False),
    )


def _existing_history() -> FitHistoryRecord:
    return FitHistoryRecord(
        record_id="a" * 32,
        run_id="synthetic-prior-run",
        model_signature={"key": "synthetic-signature"},
        parameters={"component.0.thickness_a": 73.5},
        parameter_metadata={},
        matching_features={"fixture": "synthetic"},
        quality_summary={"objective": 0.01},
        source_summary={"recorded_at": "2026-12-21T00:00:00+00:00"},
        status="complete",
        quality="passed",
        trusted=True,
        evidence_complete=True,
        algorithm_version="synthetic-test-v1",
        quality_version="synthetic-test-v1",
    )


def _tree_snapshot(root: Path) -> dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def _run_global_cli(source: Path, output: Path, history_root: Path, tmp_path: Path) -> subprocess.CompletedProcess:
    environment = _guarded_environment(tmp_path)
    environment["XRR_HISTORY_DIR"] = str(history_root)
    return subprocess.run(
        (
            sys.executable,
            "-m",
            "xrr_fitter.cli.main",
            "fit",
            str(source),
            "--strategy",
            "global",
            "--no-history-read",
            "--no-history-write",
            "--skip-profiles",
            "--json-progress",
            "--output",
            str(output),
        ),
        cwd=ROOT,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )


def _assert_cli_stage_evidence(result: subprocess.CompletedProcess) -> None:
    assert result.returncode in {0, 1}, result.stdout + result.stderr
    records = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    (summary,) = [record for record in records if record.get("type") == "fit_summary"]
    assert summary["strategy"] == "global"
    assert summary["batch_fit_mode"] == "independent"
    assert summary["executed_stages"] == ["A", "B", "C", "D", "E"]


def _assert_saved_stage_evidence(output: Path) -> None:
    reopened = api.load_project(output)
    assert reopened.fit_config.local_workers == 1
    (dataset,) = reopened.datasets
    fitted = dataset.last_valid_result
    assert fitted is not None
    assert fitted.execution.strategy == "global"
    assert fitted.execution.executed_stages == ("A", "B", "C", "D", "E")
    assert tuple(item.stage for item in fitted.stage_summaries if item.stage != "uncertainty") == (
        "A",
        "B",
        "C",
        "D",
        "E",
    )


def test_global_cli_preserves_source_history_and_saved_stage_evidence(tmp_path: Path) -> None:
    source = tmp_path / "legacy-project.xrrproj.json"
    output = tmp_path / "global-output.xrrproj.json"
    history_root = tmp_path / "isolated-history"
    api.save_project(_project(tmp_path / "synthetic-source"), source)
    source_before = source.read_bytes()
    assert HistoryStore(history_root).publish(_existing_history())
    history_before = _tree_snapshot(history_root)

    result = _run_global_cli(source, output, history_root, tmp_path)

    _assert_cli_stage_evidence(result)
    assert source.read_bytes() == source_before
    assert _tree_snapshot(history_root) == history_before
    _assert_saved_stage_evidence(output)
