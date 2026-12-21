"""Count work and time actual dataset tasks, independent of result projections."""

from dataclasses import dataclass, replace
from types import SimpleNamespace

import numpy as np
import pytest


def _run(tool, *args):
    return tool.run_benchmark(tool.parse_args((*args, "--repeat", "1")))


def test_observed_local_calls_are_separate_from_solver_iterations(load_tool_module):
    tool = load_tool_module("benchmark_fit_strategy")
    args = ("--strategy", "local", "--case", "history-mo", "--history", "hit")
    plain = _run(tool, *args)
    audited = _run(tool, *args, "--observe-work")
    assert plain["work_key"] != audited["work_key"]
    plain_row, row = plain["runs"][0], audited["runs"][0]
    assert plain_row["forward_evaluations"] is None
    assert row["solver_nfev"] == plain_row["solver_nfev"]
    assert row["final_objectives"] == plain_row["final_objectives"]
    assert row["forward_evaluations"] == sum(row["observed_work"]["native_calls"].values()) > 0
    _assert_local_work(row)


def _assert_local_work(row):
    assert row["cache_reuses"] == 0
    calls = row["observed_work"]["calls"]
    assert calls["single_de"] == calls["joint_de"] == 0
    assert calls["single_least_squares"] >= 1
    assert calls["history_read"] == 1 and calls["history_score"] == 2
    assert row["observed_work"]["spans"]["local"]["wall_seconds"] > 0
    assert 0 < row["first_result_seconds"] <= row["fit_call_seconds"]


def test_joint_population_work_counted_once_not_per_member(load_tool_module):
    tool = load_tool_module("benchmark_fit_strategy")
    report = _run(tool, "--route", "custom-joint", "--points", "2", "--observe-work", "--skip-profiles")
    row = report["runs"][0]
    observed = row["observed_work"]
    assert observed["calls"]["joint_de"] == observed["calls"]["review"] == 5
    assert observed["calls"]["single_de"] == observed["calls"]["history_read"] == 0
    assert row["cache_reuses"] == 0  # 128 of 140 rows is not a complete grid.
    assert observed["spans"]["joint_search"]["wall_seconds"] <= row["fit_call_seconds"]
    assert row["first_result_seconds"] is None


def test_complete_grid_hook_counts_only_verified_costs(load_tool_module):
    from xrr_fitter.fit import adaptive_review

    module = load_tool_module("benchmark_fit_probe")
    units = np.array([[0.1], [0.2]])
    with module.observe_work(True) as probe:
        adaptive_review.review_on_grids(
            units,
            np.array([1.0, 2.0]),
            ("a", "b"),
            ((64,),),
            lambda *_: 2.0,
            verified_costs={(0.1,): 1.0},
            reuse_reason="verified_exact",
        )
    assert probe.reuses == 1


def test_thread_overlap_is_not_sequential_wall_time(load_tool_module):
    module = load_tool_module("benchmark_fit_probe")
    spans = module._span([(2, 5), (1, 4), (8, 10)])
    assert spans == {"wall_seconds": 6.0, "summed_seconds": 8.0, "overlap_seconds": 2.0}


def test_probe_restores_native_hooks_on_failure(load_tool_module):
    from xrr_fitter.physics import _kernel

    module = load_tool_module("benchmark_fit_probe")
    original = _kernel.parratt_reflectivity
    with pytest.raises(RuntimeError, match="probe test"), module.observe_work(True):
        assert _kernel.parratt_reflectivity is not original
        raise RuntimeError("probe test")
    assert _kernel.parratt_reflectivity is original


def _point(key, role="single"):
    return SimpleNamespace(dataset_id=key, automation=SimpleNamespace(role=role), last_valid_result=object())


def _result(*datasets, mode="independent", cancelled=False):
    return SimpleNamespace(mode=mode, updated_project=SimpleNamespace(datasets=datasets), cancelled=cancelled)


def test_point_clocks_follow_tasks_not_order_or_serialized_publication(load_tool_module):
    from xrr_fitter.services import batch

    probe = load_tool_module("benchmark_fit_probe")
    first, second = _point("D1"), _point("D2")
    original = batch._dataset_fit
    ticks = iter((11.0, 13.0, 14.0, 18.0))

    def fit(item, **kwargs):
        if item is second:
            batch._dataset_fit(first, 1, fit, None, None)
        return item.last_valid_result

    with probe.observe_points(ticks.__next__) as timer:
        batch._dataset_fit(second, 1, fit, None, None)
    assert batch._dataset_fit is original
    assert timer.for_result(_result(first, second), 10.0) == {
        "D1": {"start_seconds": 3.0, "elapsed_seconds": 1.0, "wait_seconds": 4.0},
        "D2": {"start_seconds": 1.0, "elapsed_seconds": 7.0, "wait_seconds": 8.0},
    }


def test_point_clocks_exclude_failures_missing_tasks_repeats_and_prefits(load_tool_module):
    from xrr_fitter.services import batch

    probe = load_tool_module("benchmark_fit_probe")
    ok, missing, failed, repeated = map(_point, ("ok", "missing", "failed", "repeated"))
    joint, retry = _point("joint", "joint"), _point("retry", "isolated_retry")

    def fit(item, **kwargs):
        if item is failed:
            raise RuntimeError("point failed")
        return item.last_valid_result

    with probe.observe_points(iter(range(1, 13)).__next__) as timer:
        for item in (ok, failed, repeated, repeated, joint, retry):
            batch._dataset_fit(item, 1, fit, None, None)
    result = _result(ok, missing, failed, repeated, joint, retry, mode="automatic")
    times = timer.for_result(result, 0.0)
    assert times.pop("ok") == {"start_seconds": 1.0, "elapsed_seconds": 1.0, "wait_seconds": 2.0}
    assert times == dict.fromkeys(("missing", "failed", "repeated", "joint", "retry"))
    assert timer.for_result(_result(ok, cancelled=True), 0.0) is None
    assert timer.for_result(_result(ok, mode="joint"), 0.0) is None


@pytest.mark.parametrize(("route", "workers"), [("batch-independent", "2"), ("auto-joint", "1")])
def test_real_mo_points_include_queue_wait_and_exclude_fixture(load_tool_module, route, workers):
    tool = load_tool_module("benchmark_fit_strategy")
    args = ("--case", "history-mo", "--route", route, "--points", "5", "--strategy", "local")
    report = _run(tool, *args, "--workers", workers)
    assert report["point_timing"]["clock"] == "monotonic"
    for row in (report["warmup"], *report["runs"]):
        times = row["point_timings"]
        assert set(times) == set(row["members"]) == {"D1", "D2", "D3", "D4", "D5"}
        assert row["max_point_wait_seconds"] == max(t["wait_seconds"] for t in times.values())
        assert row["max_point_elapsed_seconds"] == max(t["elapsed_seconds"] for t in times.values())
        assert 0 < row["max_point_elapsed_seconds"] < row["max_point_wait_seconds"] < row["fit_call_seconds"]
        for point in times.values():
            assert point["wait_seconds"] == pytest.approx(point["start_seconds"] + point["elapsed_seconds"])
    assert report["max_point_wait_seconds"] == report["runs"][0]["max_point_wait_seconds"]


@pytest.mark.parametrize("route", ["custom-joint", "auto-joint"])
def test_real_zr_joint_has_no_independent_completion_clock(load_tool_module, route):
    tool = load_tool_module("benchmark_fit_strategy")
    report = _run(tool, "--route", route, "--points", "2", "--strategy", "local", "--skip-profiles", "--observe-work")
    row = report["runs"][0]
    assert row["observed_work"]["calls"]["joint_search"] > 0
    assert row["observed_work"]["calls"]["joint_local"] > 0
    assert row["observed_work"]["spans"]["joint_local"]["wall_seconds"] > 0
    assert "joint_multistart" in row["observed_work"]["calls"]
    assert row["point_timings"] is None
    assert row["max_point_wait_seconds"] is report["max_point_wait_seconds"] is None
    assert row["max_point_elapsed_seconds"] is report["max_point_elapsed_seconds"] is None


def test_joint_generator_timing_excludes_time_between_yields(load_tool_module, monkeypatch):
    module = load_tool_module("benchmark_fit_probe")
    from xrr_fitter.services import fitting

    ticks = iter((1.0, 2.0, 100.0, 104.0))
    monkeypatch.setattr(module, "monotonic", ticks.__next__)

    def refinements(*_args, **_kwargs):
        yield "local-result"
        yield "multistart-result"

    with monkeypatch.context() as context:
        context.setattr(fitting, "joint_refinements", refinements)
        with module.observe_work(True) as probe:
            iterator = fitting.joint_refinements(None)
            results = [next(iterator), next(iterator)]

    assert results == ["local-result", "multistart-result"]

    @dataclass(frozen=True)
    class Sample:
        forward_evaluations: int = 0
        cache_reuses: int = 0
        observed_work: dict | None = None

    sample = Sample()
    observed = probe.attach(sample).observed_work
    assert observed["calls"]["joint_local"] == 1
    assert observed["calls"]["joint_multistart"] == 1
    assert observed["spans"]["joint_local"]["wall_seconds"] == 1.0
    assert observed["spans"]["joint_multistart"]["wall_seconds"] == 4.0


def test_real_auto_joint_history_retry_and_quality_hooks_are_observed(load_tool_module, monkeypatch):
    tool = load_tool_module("benchmark_fit_strategy")
    from xrr_fitter.services.fitting_phases import joint_execution

    monkeypatch.setattr(joint_execution, "_joint_result_conflicts", lambda *_args: True)
    report = _run(
        tool,
        "--route",
        "auto-joint",
        "--points",
        "2",
        "--strategy",
        "smart",
        "--history",
        "empty",
        "--observe-work",
    )
    calls = report["runs"][0]["observed_work"]["calls"]
    assert calls["joint_problem_compile"] > 0
    assert calls["joint_history_select"] > 0
    assert calls["joint_history_score"] > 0
    assert calls["joint_quality"] > 0
    assert calls["joint_refinement_pass"] >= 2
    assert calls["joint_local"] > 0
    assert calls["joint_multistart"] > 0


def test_point_maxima_require_complete_formal_coverage(load_tool_module, monkeypatch):
    tool = load_tool_module("benchmark_fit_strategy")

    def run(row, root, index):
        wait = {-1: 40.0, 0: 4.0, 1: 3.0}[index]
        return tool.BenchmarkSample(
            run_id=str(index),
            elapsed_seconds=50.0,
            route="batch-independent",
            status="completed",
            point_count=2,
            group_count=2,
            members=("P1", "P2"),
            point_timings={
                "P1": {"start_seconds": 0.5, "wait_seconds": 2.5, "elapsed_seconds": 2.0},
                "P2": {"start_seconds": wait - 1, "wait_seconds": wait, "elapsed_seconds": 1.0},
            },
        )

    monkeypatch.setattr(tool, "_run_one", run)
    args = tool.parse_args(("--route", "batch-independent", "--points", "2", "--repeat", "2"))
    report = tool.run_benchmark(args)
    assert report["warmup"]["max_point_wait_seconds"] == 40.0
    assert report["max_point_wait_seconds"] == report["statistics"]["max_point_wait_seconds"] == 4.0
    assert report["max_point_elapsed_seconds"] == 2.0
    row = tool._benchmark_row(args)
    first = run(row, None, 0)
    partial = replace(first, point_timings=first.point_timings | {"P1": None})
    report = tool.build_report(row, (partial, run(row, None, 1)))
    assert report["runs"][0]["max_point_wait_seconds"] is report["max_point_wait_seconds"] is None
    assert report["max_point_elapsed_seconds"] is None


def test_api_failure_leaves_null_wait_and_restores_point_hook(load_tool_module, monkeypatch):
    from xrr_fitter.services import batch

    tool = load_tool_module("benchmark_fit_strategy")
    original = batch._dataset_fit

    def fail(*args, **kwargs):
        raise RuntimeError("no point returned")

    monkeypatch.setattr(tool.api, "fit_project", fail)
    report = _run(tool, "--route", "batch-independent", "--points", "2", "--strategy", "local")
    row = report["runs"][0]
    assert batch._dataset_fit is original
    assert row["status"] == "failed" and "no point returned" in row["error"]
    assert row["point_timings"] is row["max_point_wait_seconds"] is report["max_point_wait_seconds"] is None
