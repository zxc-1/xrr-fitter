"""A separate experiment, with the same full-precision reference as the old log grid."""

import numpy as np
import pytest


def test_native_screen_protects_order_boundary_and_zero_width(load_tool_module):
    study = load_tool_module("resolution_search_study")
    scan = study._scan(600, 13402109, 0.1)
    point = np.array([0.9891237791913476, 0.09187140988689786])
    stats = study._new_approximate_stats("grid-gh-v1")
    cost = study._approximate_score(scan, point, stats)
    assert stats["reasons"] == {"eligible": 1}
    assert abs(cost - study._exact_score(scan, point)) < 1e-7
    zero = np.array([1.0, 0.0])
    assert study._approximate_score(scan, zero, stats) == study._exact_score(scan, zero)
    assert stats["exact_fallback_calls"] == 1
    assert stats["reasons"] == {"eligible": 1, "zero_width": 1}


def test_native_screen_requires_expanded_review(load_tool_module):
    study = load_tool_module("resolution_search_study")
    with pytest.raises(ValueError, match="eight"):
        study.run_study(screen="grid-gh-v1", finalist_count=4)
    with pytest.raises(ValueError, match="screen"):
        study.run_study(screen="other")


def test_all_eight_distinct_finalists_are_ranked_by_exact_cost(load_tool_module):
    study = load_tool_module("resolution_search_study")
    scan = study._scan(600, 13405100, 0.02)
    seed = 84206000
    report = study._search_report(scan, seed, study._initial_population(seed, 12), 1, 8, 1, 0.02, screen="grid-gh-v1")
    trial = report["approximate_search"]
    finalists = trial["exact_reranked_finalists"]
    vectors = [(item["thickness_scale"], item["relative_sigma"]) for item in finalists]
    assert len(set(vectors)) == trial["exact_finalist_rescore_calls"] == 8
    scores = [study._exact_score(scan, point) for point in vectors]
    assert scores == sorted(scores) == [item["exact_objective"] for item in finalists]
