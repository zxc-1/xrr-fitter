import json
from dataclasses import replace

import pytest

from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.services import recipe_execution


def test_fixed_groups_are_disjoint(load_tool_module):
    tool = load_tool_module("benchmark_recipe_selection")
    assert tool.SIZES == (0, 1000, 10000)
    assert set(tool.SEEDS) == {"development", "holdout"}
    assert set(tool.SEEDS["development"]).isdisjoint(tool.SEEDS["holdout"])


def _check_costs(row):
    assert len(row["query_ms"]) == 3
    assert min(row["query_ms"]) > 0
    assert row["peak_bytes"] > 0
    expected = (8, 1) if row["size"] else (0, 0)
    assert (row["history_evaluations"], row["declared_evaluations"]) == expected


def _check_group(group):
    assert group["queries"] == 1
    if group["size"] == 0:
        assert (group["retention_rate"], group["wrong_pick_rate"]) == (None, None)
        assert group["history_picks"] == group["eligible_truths"] == 0


def test_in_memory_report_does_not_count_repeats_as_recall(load_tool_module, tmp_path, monkeypatch):
    tool = load_tool_module("benchmark_recipe_selection")
    monkeypatch.setattr(HistoryStore, "read", lambda *a, **kw: pytest.fail("history read"))
    monkeypatch.setattr(HistoryStore, "publish", lambda *a, **kw: pytest.fail("history write"))
    monkeypatch.setattr(tool, "SEEDS", {key: seeds[:1] for key, seeds in tool.SEEDS.items()})
    monkeypatch.setattr(tool, "SIZES", (0, 32))
    output = tmp_path / "report.json"
    assert tool.main(["--output", str(output)]) == 0
    assert list(tmp_path.iterdir()) == [output]
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["protocol"]["includes_io"] is False
    assert len(report["trials"]) == len(report["summary"]) == 4
    for row in report["trials"]:
        _check_costs(row)
    for group in report["summary"]:
        _check_group(group)


def _check_records(records, name):
    assert isinstance(records, tuple)
    assert len(records) == 1000
    assert len({r.model_signature["key"] for r in records}) == 1
    assert len({r.record_id for r in records}) == 1000
    assert len({r.parameters[name] for r in records}) == 999


@pytest.mark.parametrize("seed", [5401, 5402, 5403, 5404])
def test_large_noisy_shortlist_retains_distinct_resolved_film(load_tool_module, tmp_path, seed):
    tool = load_tool_module("benchmark_recipe_selection")
    prepared, truth = tool.make_query(tmp_path, seed)
    records = tool.make_records(prepared, truth, seed, 10_000)
    row = tool.audit(prepared, records, truth)
    assert row["history_evaluations"] == 8
    assert row["truth_rank"] is not None
    assert row["selected_history_a"] == truth


def test_real_shortlist_deduplicates_and_scores_the_planted_truth(load_tool_module, tmp_path):
    tool = load_tool_module("benchmark_recipe_selection")
    prepared, truth = tool.make_query(tmp_path, 5401)
    records = tool.make_records(prepared, truth, 5401, 1000)
    _check_records(records, tool.THICKNESS)
    # A single full-window truth must outrank every partial-window distractor.
    others = tuple(replace(r, matching_features={**r.matching_features, "q_max": 0.3}) for r in records[5:])
    fixed = records[:5] + others
    row = tool.audit(prepared, fixed, truth)
    assert row == tool.audit(prepared, fixed[::-1], truth)
    assert row["rejected"] == {
        "candidate_limit": 988,
        "same_or_unknown_measurement": 1,
        "preview_or_excluded": 1,
        "q_range": 1,
    }
    assert row["deduplicated"] == 1
    assert (row["truth_rank"], row["selected_id"]) == (1, records[0].record_id)
    assert row["selected_objective"] == row["truth_objective"] < row["declared_objective"]
    assert row["history_evaluations"] == len(row["shortlist"]) == 8


def test_cutoff_miss_distinguishes_wrong_adoption_from_declared_fallback(load_tool_module, tmp_path):
    tool = load_tool_module("benchmark_recipe_selection")
    prepared, truth = tool.make_query(tmp_path, 5411)
    records = tool.make_records(prepared, truth, 5411, 32)
    good = records[0]
    partial = replace(good, matching_features={**good.matching_features, "q_max": 0.3})

    def trial(start):
        rivals = tuple(
            replace(r, parameters={tool.THICKNESS: start + i / 100}, matching_features=good.matching_features)
            for i, r in enumerate(records[5:13])
        )
        return tool.audit(prepared, (partial, *rivals), truth)

    wrong, fallback = trial(74.0), trial(90.0)
    assert wrong["truth_rank"] is fallback["truth_rank"] is None
    assert wrong["selected_id"] and fallback["selected_id"] is None
    assert wrong["truth_objective"] < wrong["selected_objective"] < wrong["declared_objective"]
    kept = tool.audit(prepared, (good,), truth)
    counts = tool.quality([wrong, fallback, kept])
    assert counts["retained_at_k"] == {"1": 1, "2": 1, "4": 1, "8": 1}
    assert counts["retention_rate"] == pytest.approx(1 / 3)
    assert (counts["retained"], counts["history_picks"], counts["wrong_picks"]) == (1, 2, 1)
    assert counts["wrong_pick_rate"] == 0.5


def test_audit_detects_extra_real_scoring_even_with_a_shortlist_of_eight(load_tool_module, tmp_path, monkeypatch):
    tool = load_tool_module("benchmark_recipe_selection")
    prepared, truth = tool.make_query(tmp_path, 5412)
    records = tool.make_records(prepared, truth, 5412, 32)
    original = recipe_execution.select_start

    def extra(row, history):
        recipe_execution._objective(row.problem, {tool.THICKNESS: 75.0})
        return original(row, history)

    monkeypatch.setattr(recipe_execution, "select_start", extra)
    with pytest.raises(AssertionError, match="eight"):
        tool.audit(prepared, records, truth)
