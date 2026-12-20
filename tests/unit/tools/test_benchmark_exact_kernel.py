from __future__ import annotations

import json

import pytest


def test_exact_kernel_report_records_scope_and_numeric_equivalence(load_tool_module) -> None:
    module = load_tool_module("benchmark_exact_kernel")

    report = module.build_report(
        repeats=20,
        points=8,
        repeat_count=2,
        periodic_seconds=(0.2, 0.3),
        expanded_seconds=(0.4, 0.5),
        max_absolute_difference=1.6e-15,
    )

    assert report["schema"] == "xrr-exact-kernel-benchmark-v1"
    assert report["sample"] == "mo-si-periodic"
    assert report["repeats"] == 20
    assert report["points"] == 8
    assert report["max_absolute_difference"] == pytest.approx(1.6e-15)
    assert report["periodic_median_seconds"] == pytest.approx(0.25)
    assert report["expanded_median_seconds"] == pytest.approx(0.45)
    assert json.loads(module.canonical_json(report)) == report


def test_exact_kernel_report_rejects_invalid_measurement(load_tool_module) -> None:
    module = load_tool_module("benchmark_exact_kernel")

    with pytest.raises(ValueError, match="repeat_count"):
        module.build_report(
            repeats=20,
            points=8,
            repeat_count=0,
            periodic_seconds=(0.2,),
            expanded_seconds=(0.4,),
            max_absolute_difference=0.0,
        )
