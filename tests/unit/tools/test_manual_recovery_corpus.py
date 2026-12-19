"""Scheduling/receipts are tested without running an XRR fit."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


def _tool(load_tool_module):
    assert (ROOT / "tools/manual_recovery_corpus.py").is_file(), "manual recovery runner is missing"
    return load_tool_module("manual_recovery_corpus")


def test_manual_mode_stays_outside_ordinary_ci_and_release(load_tool_module):
    module = load_tool_module("verify")
    assert "manual-recovery" in module.MODE_REGISTRY
    assert "manual-recovery" not in module.RELEASE_ORDER
    command = module.MODE_REGISTRY["manual-recovery"].commands[0]
    assert command == module.PYTEST_PREFIX + ("tests/acceptance/test_documented_manual_recovery.py", "-q")


def test_resume_loads_saved_checkpoint_without_rebuilding_truth_starts(tmp_path, monkeypatch, load_tool_module):
    module = _tool(load_tool_module)
    checkpoint = tmp_path / "checkpoint.xrrproj.json"
    checkpoint.write_text("saved checkpoint")
    loaded = object()
    monkeypatch.setattr(module.api, "load_project", lambda path: loaded if path == checkpoint else None)
    monkeypatch.setattr(module, "manual_case_project", lambda *_args: pytest.fail("resume rebuilt a new problem"))

    assert module.starting_project("single-150", tmp_path, resume=True) is loaded


def test_resume_without_checkpoint_fails_explicitly(tmp_path, monkeypatch, load_tool_module):
    module = _tool(load_tool_module)
    monkeypatch.setattr(module, "manual_case_project", lambda *_args: pytest.fail("silent fresh-search fallback"))

    with pytest.raises(FileNotFoundError, match="checkpoint"):
        module.starting_project("single-150", tmp_path, resume=True)


def test_matrix_keeps_order_summary_and_nonzero_status_for_failed_acceptance(tmp_path, monkeypatch, load_tool_module):
    module = _tool(load_tool_module)
    calls = []

    def run_case(identifier, target, resume):
        calls.append((identifier, resume))
        return {
            "case": identifier,
            "acceptance_passed": identifier == "single-truth",
            "confidence": "untrusted",
            "objective": 2.0,
            "truth_objective": 1.0,
            "measurements": [],
            "elapsed_s": 3.0,
            "load_before": [1, 1, 1],
            "load_after": [2, 2, 2],
            "source_commit": "a" * 40,
        }

    monkeypatch.setattr(module, "run_case", run_case)
    status = module.run_matrix(tmp_path, ("single-truth", "single-150"), resume=False)

    assert status == 1
    assert calls == [("single-truth", False), ("single-150", False)]
    rows = [json.loads(line) for line in (tmp_path / "results.jsonl").read_text().splitlines()]
    assert [row["acceptance_passed"] for row in rows] == [True, False]
    summary = (tmp_path / "results.md").read_text()
    assert "single-truth" in summary and "single-150" in summary and "FAIL" in summary


@pytest.mark.parametrize(
    ("confidence", "evidence", "downgraded"),
    (
        ("TRUSTED", (), False),
        ("CORRELATED", ("boundary_hit", "profile_interval_open"), False),
        ("CORRELATED", ("boundary_hit", "systematic_residual"), True),
        ("CORRELATED", ("residual_autocorrelation",), True),
        ("MULTIPLE", ("distinct_equivalent_clusters",), True),
        ("UNTRUSTED", ("insufficient_cluster_support",), True),
    ),
)
def test_a_negative_control_is_correlated_only_because_of_its_residual(confidence, evidence, downgraded):
    from types import SimpleNamespace

    from tests.support.manual_recovery import negative_control_downgraded

    import xrr_fitter.api as api

    result = SimpleNamespace(confidence=getattr(api.ConfidenceClass, confidence), classification_evidence=evidence)

    assert negative_control_downgraded(result) is downgraded
