from __future__ import annotations

import json

import numpy as np
import pytest


def test_exact_starts_survive_approximate_winner_change_and_ties(load_tool_module):
    metrics = load_tool_module("resolution_screen_metrics")
    ranked = metrics.ranking([0.2, 0.1, 0.1, 0.9], [0.1, 0.9, 0.2, 0.3], k=2)
    assert ranked["exact_top_ids"] == [1, 2]
    assert ranked["approximate_top_ids"] == [0, 2]
    assert ranked["retained"] == 1 and ranked["retention_fraction"] == 0.5
    assert ranked["exact_winner_approximate_rank"] == 4
    assert ranked["mean_absolute_rank_change"] == 1.5
    with pytest.raises(ValueError):
        metrics.ranking([0.1], [np.nan], k=1)
    with pytest.raises(ValueError):
        metrics.ranking([0.1], [0.2], k=2)


def test_region_errors_use_the_same_mask_and_log_floor(load_tool_module):
    metrics = load_tool_module("resolution_screen_metrics")
    exact = np.array([0.0, 0.9, 0.0, 0.01])
    approximate = np.array([1e-12, 1000.0, 0.0, 0.01])
    include = np.array([True, False, True, True])
    observed = np.array([1e-12, 0.9, 0.0, 0.01])
    result = metrics.region_error(exact, approximate, observed, include)
    assert result["points"] == 3
    assert result["max_absolute_error"] == 1e-12
    assert result["max_log10_error"] == pytest.approx(np.log10(2))
    assert result["exact_log_rms"] == pytest.approx(np.log10(2) / np.sqrt(3))
    assert result["approximate_log_rms"] == 0.0


def test_legacy_single_width_study_handles_exact_zero(load_tool_module, monkeypatch):
    tool = load_tool_module("benchmark_resolution_screen")
    q = np.geomspace(0.02, 0.2, 64)
    monkeypatch.setattr(tool, "_sample_curve", lambda *_: (q, np.square, {}))
    report = tool.run_benchmark(None, 64, 0.0, 4)
    assert report["screen_reason"] == "zero_width"
    assert report["max_absolute_error"] == 0.0 and report["speedup"] is None
    assert report["candidate_screened_count"] == 0
    assert report["candidate_top_k_retained"] == 4


@pytest.fixture(scope="module")
def report(tmp_path_factory):
    from tools import benchmark_resolution_screen as tool

    path = tmp_path_factory.mktemp("screen") / "screen.json"
    argv = ["--synthetic", "--points", "600", "--seed", "1701", "--output", str(path)]
    assert tool.main(argv) == 0
    return json.loads(path.read_text(encoding="utf-8"))


def test_synthetic_cli_records_fixed_controls(report):
    assert report["production_screen_enabled"] is False and report["decision_source"] == "exact"
    assert report["controls"]["seed"] == 1701
    assert report["controls"]["relative_sigma_bounds"] == [0.0, 0.1]
    assert report["controls"]["initial_relative_sigma"] == 0.0
    assert set(report["convergence"]) == {"0.02", "0.1"}
    assert set(report["stages"]) == {"A", "B", "E"}


def test_domain_probes_reuse_the_exact_results(report):
    assert {
        "zero_width",
        "width_undersampled",
        "peak_undersampled",
        "irregular_grid",
        "near_zero_q",
        "theta_domain",
        "mixed_wavelength",
        "absolute_width",
        "point_width",
    } <= set(report["probes"])
    assert all(row["exact_reused"] for row in report["probes"].values())


def test_rankings_exclude_repeated_controls_but_time_all_attempts(report):
    stage = report["stages"]["E"]
    assert stage["ranking"]["k"] == 4
    assert report["local_start_ids"] == stage["ranking"]["exact_top_ids"]
    assert 0 < stage["eligible_count"] < len(stage["candidates"])
    assert stage["eligible_ranking"]["k"] == 4
    assert stage["ranking"]["count"] == len(stage["candidates"]) - 1
    assert stage["candidates"][4]["exact_rank"] is None
    assert stage["candidates"][stage["ranking"]["approximate_top_ids"][0]]["approximate_rank"] == 1


def test_timing_charges_exact_fallback_once(report):
    stage = report["stages"]["E"]
    assert stage["kernel_seconds"] > 0 and stage["exact_seconds"] > 0 and stage["screen_seconds"] > 0
    assert stage["screen_with_fallback_seconds"] == pytest.approx(
        stage["screen_seconds"] + stage["fallback_exact_seconds"]
    )
    coarse = report["stages"]["A"]
    assert coarse["eligible_ranking"] is None
    assert coarse["screen_with_fallback_seconds"] >= coarse["exact_seconds"]


def test_interleaved_scores_and_applicability_accounting(report):
    stage = report["stages"]["E"]
    assert [row["relative_sigma"] for row in stage["candidates"][:5]] == [0.0, 0.02, 0.1, 1e-14, 0.02]
    assert stage["candidates"][1]["approximate_score"] == stage["candidates"][4]["approximate_score"]
    assert stage["eligible_fraction"] == pytest.approx(stage["eligible_count"] / len(stage["candidates"]))
    assert sum(stage["reasons"].values()) == len(stage["candidates"])


def test_regional_coverage_uses_masked_interior_windows(report):
    stage = report["stages"]["E"]
    assert stage["mask_count"] < stage["points"]
    assert set(stage["regions"]) == {"critical", "bragg_main", "sidelobes", "valley"}
    for region in stage["regions"].values():
        assert region["points"] > 0 and region["max_log10_error"] > 0
    assert stage["regions"]["critical"]["q_max"] < stage["regions"]["bragg_main"]["q_min"]
    assert stage["regions"]["valley"]["q_min"] > stage["regions"]["bragg_main"]["q_max"]


def test_rejected_candidates_preserve_exact_scores(report):
    stage = report["stages"]["E"]
    for row in stage["candidates"]:
        if row["reason"] != "eligible":
            assert row["exact_score"] == row["approximate_score"] and row["kernel_seconds"] == 0


def test_synthetic_slot_count_is_not_a_report_knob(load_tool_module):
    tool = load_tool_module("benchmark_resolution_screen")
    with pytest.raises(SystemExit):
        tool.parse_args(["--synthetic", "--top-k", "20"])


@pytest.mark.parametrize("r", [-0.01, 0.11, np.nan])
def test_synthetic_truth_must_be_in_declared_bounds(load_tool_module, r):
    study = load_tool_module("resolution_screen_study")
    with pytest.raises(ValueError, match="relative_sigma"):
        study.run_synthetic(600, 1701, r)
