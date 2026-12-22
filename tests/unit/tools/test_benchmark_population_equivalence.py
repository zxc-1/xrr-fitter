"""The benchmark compares exact work, not differences in worker setup or clocks."""

from __future__ import annotations

from copy import deepcopy

import pytest


def _cell(workers):
    return {
        "workers": workers,
        "route": "single",
        "generations": [[{"rows": 32, "sha256": "initial"}, {"rows": 32, "sha256": "trial"}]],
        "warmup": {"fit_seconds": 99, "result": {"objective": 1.0}},
        "samples": [{"fit_seconds": sec, "result": {"objective": 1.0}} for sec in (4, 1, 3)],
    }


def test_work_comparison_ignores_clocks_but_rejects_one_changed_trial_or_sample(load_tool_module):
    tool = load_tool_module("benchmark_population_equivalence")
    reference, parallel = _cell(1), _cell(8)
    parallel["samples"][0]["fit_seconds"] = 15
    assert tool.differences(reference, parallel) == []
    parallel["generations"][0][1]["sha256"] = "different trial"
    parallel["samples"][2]["result"]["objective"] += 1e-15
    assert tool.differences(reference, parallel) == ["generations", "sample-3"]
    parallel = deepcopy(reference)
    parallel["warmup"]["result"]["objective"] = 2
    assert tool.differences(reference, parallel) == ["warmup"]


def test_matrix_uses_fresh_processes_and_excludes_warmup(load_tool_module, tmp_path, monkeypatch):
    tool = load_tool_module("benchmark_population_equivalence")
    calls = []

    def measure(route, workers, repeat, path):
        calls.append((route, workers, repeat, path))
        return dict(_cell(workers), route=route)

    monkeypatch.setattr(tool, "run_child", measure)
    report = tool.run_matrix(tmp_path / "matrix", 3)
    assert [(r, w) for r, w, _, _ in calls] == [(r, w) for r in ("single", "custom-joint") for w in (1, 2, 4, 8)]
    assert len({path for *_, path in calls}) == 8
    assert report["equivalent"] is True
    assert report["cells"][0]["fit_seconds"] == {"min": 1, "median": 3, "max": 4}
    with pytest.raises(FileExistsError):
        tool.run_matrix(tmp_path / "matrix", 3)
    with pytest.raises(ValueError, match="at least 3"):
        tool.run_matrix(tmp_path / "too-few", 2)


@pytest.mark.parametrize("route,members", [("single", 1), ("custom-joint", 2)])
def test_bounded_real_probe_observes_trials_and_replays_the_public_fit(load_tool_module, tmp_path, route, members):
    tool = load_tool_module("benchmark_population_equivalence")
    cell = tool.measure(route, 2, 1, tmp_path)
    assert len(cell["samples"]) == 1
    assert 1 <= cell["peak_de_scores"] <= 2
    assert len(cell["warmup"]["result"]["members"]) == members
    assert cell["generations"] and all(len(seed) == 2 for seed in cell["generations"])
    assert cell["samples"][0]["result"] == cell["warmup"]["result"]
    assert cell["samples"][0]["fit_seconds"] > 0
    assert cell["scheduler_seconds"]["median"] > 0
    assert cell["process_peak_rss_bytes"] is None or cell["process_peak_rss_bytes"] > 0
