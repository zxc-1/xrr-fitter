"""Synthetic truth labels must stay independent of the production search decision."""

from __future__ import annotations

import json

import pytest


@pytest.fixture
def bench(load_tool_module):
    return load_tool_module("benchmark_refinement_quality")


@pytest.mark.parametrize(
    "recovered,reason,action,expected",
    [
        (False, "accepted", "finish", "false_pass"),
        (True, "accepted", "finish", "correct_pass"),
        (True, "retryable", "global", "false_upgrade"),
        (True, "retryable", "multistart", "false_upgrade"),
        (False, "retryable", "global", "correct_block"),
        (True, "needs_support", "multistart", "insufficient_evidence"),
        (False, "needs_support", "global", "insufficient_evidence"),
        (True, "review_only", "review", "insufficient_evidence"),
        (False, "budget_exhausted", "review", "insufficient_evidence"),
    ],
)
def test_verdict_counts_only_actionable_errors(bench, recovered, reason, action, expected):
    assert bench.verdict(recovered, reason, action) == expected


def test_analysis_failure_is_not_a_negative_control(bench):
    with pytest.raises(ValueError, match="analysis_error"):
        bench.verdict(False, "analysis_error", "fail")


def test_truth_is_measured_after_optimization_without_a_sample_cost_cutoff(bench):
    name = "component.0.thickness_a"
    truth = {name: 173.0}
    assert bench.recovered(truth, {name: 173.5}, 150.0, 149.9)
    assert not bench.recovered(truth, {name: 150.0}, 0.002, 0.001)
    assert not bench.recovered(truth, truth, 0.002, 1.0)
    with pytest.raises(KeyError):
        bench.recovered(truth, {}, 0.002, 0.001)


def test_protocol_pins_the_actual_quality_gate_and_split(bench):
    protocol = bench.protocol()
    assert protocol["quality_version"] == "quality-gate-v3"
    assert protocol["seeds"] == {"development": [3701, 3702, 3703], "holdout": [3711, 3712, 3713]}
    assert protocol["noise_models"] == ["robust_log", "gaussian"]
    assert protocol["point_counts"] == [160, 320]
    assert protocol["confidence"]["strong_correlation"] == 0.95
    assert len(protocol["lock"]) == 64
    assert {
        "src/xrr_fitter/analysis/diagnostics.py",
        "src/xrr_fitter/model/search.py",
        "src/xrr_fitter/evaluation_statistics.py",
        "src/xrr_fitter/services/fitting.py",
        "src/xrr_fitter/services/strategy_comparison.py",
        "src/xrr_fitter/fit/stage_comparison.py",
        "src/xrr_fitter/services/fitting_phases/smart_starts.py",
    } <= protocol["source_sha256"].keys()


def test_holdout_requires_the_exact_protocol_before_generating_data(bench, tmp_path):
    for extra in ([], ["--lock", "wrong"]):
        with pytest.raises(ValueError, match="lock"):
            bench.main(["--split", "holdout", "--output", str(tmp_path / "report.json"), *extra])
    assert not list(tmp_path.iterdir())


def test_split_composition_never_mixes_examples_and_holdout(bench, monkeypatch):
    monkeypatch.setattr(bench, "generated_pair", lambda root, *cell: cell)
    monkeypatch.setattr(bench, "reference_pair", _forbidden)
    for split, seeds in bench.SEEDS.items():
        cells = list(bench._pairs(split, None))
        assert len(cells) == len(set(cells)) == 24
        assert {cell[-1] for cell in cells} == set(seeds)


def test_group_denominator_is_one_per_start_and_not_per_stage(bench):
    def row(model, points, first, final):
        return {
            "noise_model": model,
            "points": points,
            "stages": [{"verdict": first}, {"verdict": final}],
        }

    rows = [
        row("gaussian", 160, "insufficient_evidence", "correct_pass"),
        row("gaussian", 160, "correct_block", "false_pass"),
        row("gaussian", 320, "false_upgrade", "insufficient_evidence"),
        row("robust_log", 160, "correct_pass", "false_upgrade"),
    ]
    groups = {(g["noise_model"], g["points"]): g for g in bench.grouped(rows)}
    assert len(groups) == 3
    assert groups["gaussian", 160]["local"]["insufficient_evidence"] == 1
    assert groups["gaussian", 160]["last"] == {
        "total": 2,
        "correct_pass": 1,
        "correct_block": 0,
        "false_pass": 1,
        "false_upgrade": 0,
        "insufficient_evidence": 0,
    }
    assert groups["gaussian", 320]["last"]["insufficient_evidence"] == 1
    assert groups["robust_log", 160]["last"]["false_upgrade"] == 1


def _forbidden(*args, **kwargs):
    pytest.fail("benchmark attempted global search, history or statistical work")


def _assert_matching_inputs(truth, offset, model):
    assert truth["source_sha256"] == offset["source_sha256"]
    assert truth["truth_objective"] == offset["truth_objective"]
    assert truth["truth"] == offset["truth"]
    assert truth["initial_thickness"] != offset["initial_thickness"]
    assert truth["points"] == 160 and truth["noise_model"] == model


def _assert_probes(truth, offset):
    from xrr_fitter.services.fit_strategy import next_action

    assert truth["stages"][0]["recovered"]
    assert [s["stage"] for s in truth["stages"]] == ["local", "multistart"]
    assert [len(s["candidate_ids"]) for s in truth["stages"]] == [1, 4]
    for stage in truth["stages"] + offset["stages"]:
        assert stage["bootstrap_samples"] == stage["profiles"] == 0
        assert stage["action"] == next_action("smart", stage["stage"], stage["reason"])
        assert stage["nfev"] > 0


@pytest.mark.parametrize("shape,model", [("single", "gaussian"), ("periodic", "robust_log")])
def test_real_paired_probes_use_one_curve_and_production_decisions(bench, shape, model, tmp_path, monkeypatch):
    from xrr_fitter.analysis import report
    from xrr_fitter.fit import pipeline
    from xrr_fitter.io.fit_history import HistoryStore
    from xrr_fitter.services import fitting

    monkeypatch.setattr(report, "bootstrap_problem_local", _forbidden)
    monkeypatch.setattr(report, "build_problem_profiles", _forbidden)
    monkeypatch.setattr(pipeline, "run_stage_a", _forbidden)
    monkeypatch.setattr(HistoryStore, "from_environment", _forbidden)
    pair = bench.generated_pair(tmp_path, shape, model, 160, 3701)
    truth, offset = bench.measure_pair(pair)
    _assert_matching_inputs(truth, offset, model)
    _assert_probes(truth, offset)
    local = truth["stages"][0]
    assert "insufficient_cluster_support" in local["classification_evidence"]
    request = pipeline.FitSearchRequest(shape, pair.problems[0], strategy="local")
    assessment = fitting._assess_refinement(request, pipeline.run_fit_search(request))
    assert local["reason"] == assessment.reason
    assert local["reasons"] == list(assessment.raw_reasons)
    assert json.loads(json.dumps(truth, allow_nan=False)) == truth
    assert offset["stages"][-1]["verdict"] == {"periodic": "correct_pass", "single": "correct_block"}[shape]


def test_measure_pair_runs_production_smart_physical_starts(bench, monkeypatch):
    import numpy as np

    from xrr_fitter.services import fitting

    pair = bench.reference_pair("single")
    calls = []
    forwarded = []
    actual = fitting.smart_physical_starts
    actual_extend = fitting.extend_refinement

    def capture(problem, baseline, **kwargs):
        starts = actual(problem, baseline, **kwargs)
        calls.append((kwargs.get("limit"), kwargs.get("protected_names"), starts))
        return starts

    def capture_extend(request, search, **kwargs):
        forwarded.extend(kwargs.get("additional_starts", ()))
        return actual_extend(request, search, **kwargs)

    monkeypatch.setattr(fitting, "smart_physical_starts", capture)
    monkeypatch.setattr(fitting, "extend_refinement", capture_extend)
    bench.measure_pair(pair)

    assert calls
    assert calls[0][0] > 0
    assert calls[0][1] == pair.protected_initial_names[0]
    assert calls[0][2]
    assert any(np.array_equal(start, forwarded_start) for start in calls[0][2] for forwarded_start in forwarded)


def test_converged_periodic_gaussian_wrong_basin_cannot_pass_on_cluster_support(bench, tmp_path):
    pair = bench.generated_pair(tmp_path, "periodic", "gaussian", 160, 3701)
    truth, offset = bench.measure_pair(pair)
    assert truth["stages"][-1]["verdict"] == "correct_pass"
    bad = offset["stages"][-1]
    assert bad["verdict"] == "correct_block"
    assert bad["residual_autocorrelation"] is False
    assert "gaussian_residual_excess" in bad["reasons"]
    assert (bad["action"], bad["manual_action"]) == ("global", "ask")


def test_report_is_exclusive_and_records_first_and_last_decisions(bench, tmp_path, monkeypatch):
    def tiny_matrix(split, root):
        yield bench.generated_pair(root, "single", "gaussian", 160, 3701)

    monkeypatch.setattr(bench, "_pairs", tiny_matrix)
    output = tmp_path / "report.json"
    args = ["--split", "development", "--output", str(output)]
    assert bench.main(args) == 0
    report = json.loads(output.read_text())
    assert report["protocol"]["lock"] == bench.protocol()["lock"]
    assert report["local"]["insufficient_evidence"] == 1
    assert report["last"]["correct_block"] == report["last"]["correct_pass"] == 1
    assert report["by_case"]["single-150"]["last"]["correct_block"] == 1
    assert list(tmp_path.iterdir()) == [output]
    with pytest.raises(FileExistsError):
        bench.main(args)


def test_refuses_to_score_mismatched_paired_curves(bench, tmp_path):
    from dataclasses import replace

    one = bench.generated_pair(tmp_path, "single", "gaussian", 160, 3701)
    two = bench.generated_pair(tmp_path, "single", "gaussian", 160, 3702)
    with pytest.raises(ValueError, match="paired"):
        bench.measure_pair(replace(one, problems=(one.problems[0], two.problems[1])))


def test_reference_preserves_the_documented_periodic_problem(bench):
    pair = bench.reference_pair("periodic")
    assert pair.cases == ("periodic-truth", "periodic-26-46")
    first, second = pair.problems
    digest = "5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70"
    assert first.data.source_sha256 == second.data.source_sha256 == digest
    assert len(first.variables) == len(second.variables) == 13
    assert first.data.fit_mask.sum() == 1800
    assert first.structure.components[0].repeats == 20
    assert [p.initial for p in second.parameter_definitions if p.name.endswith("thickness_a")] == [26, 46]
