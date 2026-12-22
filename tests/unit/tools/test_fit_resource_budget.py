"""Resource acceptance is separate from numerical convergence and ranking."""

import json

import pytest


@pytest.fixture
def bench(load_tool_module, monkeypatch):
    tool = load_tool_module("benchmark_fit_strategy")

    def sample(row, root, repeat_index):
        elapsed, peak = {-1: (40, 1), 0: (2, 1), 1: (3, 2), 2: (1, None)}[repeat_index]
        return tool.BenchmarkSample(
            run_id=str(repeat_index),
            elapsed_seconds=elapsed,
            process_peak_rss_bytes=peak * 1024**2 if peak else None,
            status="completed",
            group_count=1,
            final_objectives=(("P1", 0.25),),
            solver_nfev=17,
        )

    monkeypatch.setattr(tool, "_run_one", sample)
    return tool


def test_explicit_budgets_keep_winners_and_include_every_formal_run(bench, capsys):
    code = bench.main(["--json", "--wall-budget-seconds", "2", "--rss-budget-mib", "1"])
    report = json.loads(capsys.readouterr().out)
    assert code == 1
    assert report["sample_count"] == 3 and report["median_seconds"] == 2
    assert report["resource_budget"] == {
        "wall_seconds": 2,
        "process_peak_rss_bytes": 1024**2,
        "failed_samples": 2,
    }
    _check_winners(report["runs"])


def _check_winners(runs):
    assert all(run["solver_nfev"] == 17 and run["final_objectives"] == [["P1", 0.25]] for run in runs)
    passed, exceeded, unknown = runs
    assert passed["resources"]["remaining_seconds"] == 0
    assert passed["resources"]["status"] == "within_budget"
    assert exceeded["status"] == "completed"
    assert exceeded["resources"] == {
        "status": "incomplete",
        "violations": ["wall_timeout", "process_rss_exceeded"],
        "remaining_seconds": 0,
        "remaining_rss_bytes": 0,
    }
    assert unknown["resources"]["violations"] == ["process_rss_unavailable"]
    assert unknown["resources"]["remaining_rss_bytes"] is None


def test_budget_does_not_filter_warmup_into_formal_results(bench, capsys):
    assert bench.main(["--json", "--wall-budget-seconds", "3.5"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["warmup"]["elapsed_seconds"] == 40
    assert report["resource_budget"]["failed_samples"] == 0
    assert report["runs"][1]["resources"]["remaining_seconds"] == 0.5
    assert bench.main(["--json"]) == 0
    unbounded = json.loads(capsys.readouterr().out)
    assert "resource_budget" not in unbounded
    assert report["work_key"] == unbounded["work_key"]


@pytest.mark.parametrize("value", ["nan", "inf", "-2", "0"])
def test_nonpositive_or_nonfinite_acceptance_limit_is_rejected(bench, value):
    with pytest.raises(SystemExit):
        bench.parse_args(["--wall-budget-seconds", value])
