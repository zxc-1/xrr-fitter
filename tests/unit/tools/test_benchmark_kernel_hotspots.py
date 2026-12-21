from __future__ import annotations

import json

import numpy as np
import pytest


def test_periodic_call_budget(load_tool_module):
    tool = load_tool_module("benchmark_kernel_hotspots")
    tool.check_tangent_calls(1800, 16200)
    with pytest.raises(ValueError, match="18000"):
        tool.check_tangent_calls(1800, 18000)


def test_fixed_cases_measure_active_nodes_and_zero_widths(load_tool_module):
    tool = load_tool_module("benchmark_kernel_hotspots")
    report = tool.measure(16, 1)
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    for shape in ("single", "periodic", "expanded"):
        for domain in ("q", "theta"):
            _check_case(report[shape + "/" + domain])


def _check_case(case):
    assert case["counts"]["zero"] == 4
    assert case["counts"]["17"] == case["counts"]["33"] == 12
    assert 0 <= case["counts"]["65"] <= 12
    assert case["fractions"]["17"] == 0.75
    keys = "ideal 17 33 65 zero mixed jacobian mixed_jacobian residual pack batch4".split()
    assert set(case["seconds"]) == set(case["results"]) == set(keys)
    assert {len(times) for times in case["seconds"].values()} == {1}
    assert case["results"]["batch4"] == [case["results"]["mixed"]] * 4


def test_count_probe_evaluates_one_tangent_per_point(load_tool_module):
    tool = load_tool_module("benchmark_kernel_hotspots")
    assert tool.count_probe(17).shape == (17, 1)


def test_strict_comparison_includes_diagnostics_errors_and_fit(load_tool_module):
    tool = load_tool_module("benchmark_kernel_hotspots")
    reference = {"q": tool.signature(np.array([1.0])), "error": "A", "indices": [2], "fit": {"nfev": 5}}
    assert tool.differences(reference, dict(reference)) == []
    other = {"q": tool.signature(np.array([np.nextafter(1.0, 2.0)])), "error": "B", "fit": {"nfev": 4}}
    assert tool.differences(reference, other) == ["error", "fit", "indices", "q"]
    with pytest.raises(ValueError, match="finite"):
        tool.signature(np.array([np.nan]))


def test_real_kernel_errors_and_synthetic_periodic_fit(tmp_path, load_tool_module):
    tool = load_tool_module("benchmark_kernel_hotspots")
    errors = tool.error_cases()
    assert errors["arithmetic"][0] == errors["tangent"][0] == "FloatingPointError"
    assert errors["theta"][0] == "ValueError"
    project = tool.synthetic_project(tmp_path)
    assert project.datasets[0].structure.components[0].repeats == 20
    first = tool.fit_once(project)[1]
    assert first["nfev"] > 0
    assert first == tool.fit_once(project)[1]
