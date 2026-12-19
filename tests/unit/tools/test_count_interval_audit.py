"""Separate count calibration and holdout data by acquisition and parameter."""

import pytest


def _sample(seed, value, truth=3.0, **changes):
    parameter = {"value": value, "truth": truth, "bounds": None, "domain": [0.0, 8.0], "excluded": False}
    return {
        "seed": seed,
        "hash": f"{seed:064x}",
        "scenario": "low",
        "valid": True,
        "systematic": False,
        "autocorrelation": False,
        "parameters": {"roughness": parameter},
    } | changes


def _training(n=39):
    return [_sample(i, 3 + i / 16) for i in range(n)]


def test_finite_sample_rank_uses_only_calibration_and_retains_failed_trials(load_tool_module):
    audit = load_tool_module("count_interval_audit")
    rows = [_sample(100, 1.0), _sample(101, 0.0), _sample(102, 3.0, valid=False), _sample(103, 3.0, systematic=True)]
    rows[0]["parameters"]["roughness"]["bounds"] = [0.9, 1.1]
    summary = audit.compare(_training(), rows)["roughness"]
    assert summary["rank"] == 38
    assert summary["radius"] == 37 / 16
    assert summary["calibration_count"] == 39
    assert summary["attempted"] == 4
    assert summary["available"] == 2
    assert summary["covered"] == 1
    assert summary["conditional"] == 0.5
    assert summary["all_trials"] == 0.25
    assert summary["median_width"] == pytest.approx(37 / 16 + 0.5)
    assert summary["wald_available"] == 1
    assert summary["wald_covered"] == 0
    assert summary["confidence_level"] is None


@pytest.mark.parametrize("key", ("seed", "hash", "scenario", "parameters"))
def test_cross_split_reuse_or_mismatched_design_is_rejected(load_tool_module, key):
    audit = load_tool_module("count_interval_audit")
    sample = _sample(90, 1.0)
    sample[key] = {"seed": 1, "hash": f"{2:064x}", "scenario": "other", "parameters": {}}[key]
    with pytest.raises(ValueError, match=key):
        audit.compare(_training(), [sample])


def test_zero_information_and_too_few_scores_are_unavailable(load_tool_module):
    audit = load_tool_module("count_interval_audit")
    for rows, reason in (
        (_training(18), "insufficient_calibration"),
        ([_sample(i, 3.0) for i in range(39)], "degenerate_errors"),
    ):
        metric = audit.compare(rows, [_sample(90, 3.0)])["roughness"]
        assert metric["reason"] == reason
        assert metric["available"] == 0
        assert metric["conditional"] is None


def test_flat_or_boundary_pinned_parameter_cannot_be_certified_by_repeating_one_truth(load_tool_module):
    audit = load_tool_module("count_interval_audit")
    rows = _training()
    for row in rows:
        row["parameters"]["roughness"]["excluded"] = True
    result = audit.compare(rows, [_sample(100, 1.0)])["roughness"]
    assert result["reason"] == "no_identifiable_calibration_axis"
    assert result["available"] == 0
    rows = [_sample(i, 0) for i in range(39)]
    assert audit.compare(rows, [_sample(100, 0)])["roughness"]["reason"] == "degenerate_errors"


def test_boundary_mass_and_absent_normal_intervals_are_visible(load_tool_module):
    audit = load_tool_module("count_interval_audit")
    rows = _training()
    for row in rows[32:]:
        row["parameters"]["roughness"]["value"] = 0
    result = audit.compare(rows, [_sample(105, 0)])["roughness"]
    assert result["ties_at_radius"] == 7
    assert result["covered"] == result["available"] == 1
    assert result["wald_available"] == 0
    assert result["wald_conditional"] is None
    assert result["confidence_level"] is None


def test_no_interval_promoted_for_an_incomplete_diagnostic(load_tool_module):
    audit = load_tool_module("count_interval_audit")
    metric = audit.compare(_training(), [_sample(100, 3, autocorrelation=None)])["roughness"]
    assert metric["available"] == 0
    assert metric["all_trials"] == 0
    assert metric["conditional"] is None
