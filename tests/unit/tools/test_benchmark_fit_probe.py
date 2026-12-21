"""Count work at the numerical boundary, independent of result projections."""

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
