from __future__ import annotations

import json
from types import SimpleNamespace

import pytest


def test_strategy_tool_reexports_shared_metric_contract(load_tool_module):
    metrics = load_tool_module("benchmark_fit_metrics")
    strategy = load_tool_module("benchmark_fit_strategy")

    assert strategy.BenchmarkSample.__module__.endswith("benchmark_fit_metrics")
    assert strategy._sample_from_result.__module__.endswith("benchmark_fit_metrics")
    assert metrics.joint_evidence.__name__ == "joint_evidence"


def test_work_key_separates_preview_and_history(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    row = dict(
        case="periodic-truth",
        seed=42,
        skip_profiles=True,
        strategy="global",
        history="off",
        workers=1,
        route="manual",
        points=1,
    )

    assert module.work_key(row) != module.work_key(dict(row, skip_profiles=False))
    assert module.work_key(row) != module.work_key(dict(row, history="hit"))
    assert module.work_key(row) != module.work_key(dict(row, route="manual_joint", points=5))


def test_complete_work_key_separates_each_reproducibility_dimension(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    row = module.default_work_row()

    for field, value in (
        ("device", "other-device"),
        ("build", "other-build"),
        ("data_digest", "other-data"),
        ("initial_digest", "other-initial"),
        ("bounds_digest", "other-bounds"),
        ("budget", "other-budget"),
        ("instrument", "other-instrument"),
        ("shared_layout", "other-layout"),
    ):
        assert module.complete_work_key(row) != module.complete_work_key(row | {field: value})


def test_group_rows_keeps_preview_history_and_route_rows_separate(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    rows = (
        module.default_work_row(),
        module.default_work_row(run_id="preview", skip_profiles=True),
        module.default_work_row(run_id="history", history="hit"),
    )

    groups = module.group_rows(rows)

    assert len(groups) == 3
    assert [len(group) for group in groups.values()] == [1, 1, 1]


def test_sample_rejects_negative_or_nonfinite_wall_clock(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")

    with pytest.raises(ValueError, match="elapsed_seconds"):
        module.BenchmarkSample(run_id="bad", elapsed_seconds=-1.0)
    with pytest.raises(ValueError, match="elapsed_seconds"):
        module.BenchmarkSample(run_id="bad", elapsed_seconds=float("nan"))


def test_build_report_has_stable_schema_and_median(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    samples = (
        module.BenchmarkSample(
            run_id="r1",
            elapsed_seconds=1.0,
            route="single",
            status="passed",
            point_count=1,
            group_count=1,
            solver_nfev=10,
            forward_evaluations=12,
        ),
        module.BenchmarkSample(
            run_id="r2",
            elapsed_seconds=3.0,
            route="single",
            status="passed",
            point_count=1,
            group_count=1,
            solver_nfev=11,
            forward_evaluations=14,
        ),
    )

    report = module.build_report(module.default_work_row(), samples)

    assert report["schema"] == "xrr-fit-strategy-benchmark-v1"
    assert report["sample_count"] == 2
    assert report["median_seconds"] == 2.0
    assert report["runs"][0]["solver_nfev"] == 10
    assert json.loads(module.canonical_json(report)) == report


def test_self_check_rejects_mismatched_point_count(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    row = module.default_work_row(points=2)
    sample = module.BenchmarkSample(
        run_id="bad",
        elapsed_seconds=1.0,
        route="batch-independent",
        status="passed",
        point_count=1,
        group_count=1,
    )

    with pytest.raises(ValueError, match="point_count"):
        module.validate_sample(row, sample)


@pytest.mark.parametrize("count", [1, 2, 3, 4, 12])
def test_workload_matches_real_fixture_members_and_api_mode(load_tool_module, tmp_path, count):
    module = load_tool_module("benchmark_fit_strategy")
    route = "single" if count == 1 else "batch-independent"
    fixture = module.build_fixture(tmp_path, count)
    row = module._benchmark_row(module.parse_args(("--route", route, "--points", str(count))))
    members = [d.dataset_id for d in fixture.project.datasets]
    assert len(members) == count
    assert row["members"] == members
    assert row["case"] == fixture.case_id
    assert row["batch_fit_mode"] == "independent"


def test_run_benchmark_measures_single_and_batch_with_isolated_fixtures(
    load_tool_module,
    monkeypatch,
    tmp_path,
):
    module = load_tool_module("benchmark_fit_strategy")
    built = []

    def build_fixture(root, count, *, skip_profiles=False):
        built.append((root.name, count))
        return SimpleNamespace(
            project=object(),
            import_batch_id="batch",
            targets=tuple(object() for _ in range(count)),
        )

    monkeypatch.setattr(module, "build_fixture", build_fixture)
    monkeypatch.setattr(module.api, "fit_project", lambda *args, **kwargs: object())
    monkeypatch.setattr(module.api, "fit_automatically", lambda *args, **kwargs: object())
    monkeypatch.setattr(
        module,
        "_sample_from_result",
        lambda *args, **kwargs: module.BenchmarkSample(
            run_id="sample",
            elapsed_seconds=0.01,
            route=kwargs["route"],
            status="passed",
            point_count=kwargs["point_count"],
            group_count=kwargs["point_count"],
        ),
    )

    report = module.run_benchmark(
        module.parse_args(("--route", "batch-independent", "--points", "2", "--repeat", "1", "--output", str(tmp_path)))
    )

    assert built == [
        ("-1-batch-independent-2", 2),
        ("0-batch-independent-2", 2),
    ]
    assert report["runs"][0]["point_count"] == 2
    assert report["runs"][0]["route"] == "batch-independent"


def test_stage_metrics_does_not_call_solver_nfev_forward_evaluations(load_tool_module):
    module = load_tool_module("benchmark_fit_metrics")
    result = SimpleNamespace(
        updated_project=SimpleNamespace(
            datasets=(
                SimpleNamespace(
                    last_valid_result=SimpleNamespace(
                        stage_summaries=(SimpleNamespace(total_nfev=7),),
                    )
                ),
            )
        )
    )

    assert module.stage_metrics(result) == (7, None)


def test_run_one_forwards_real_route_strategy_and_batch_mode(load_tool_module, monkeypatch, tmp_path):
    module = load_tool_module("benchmark_fit_strategy")
    calls = []
    fixture = SimpleNamespace(project=object(), import_batch_id="batch", targets=(object(), object()))
    monkeypatch.setattr(module, "build_fixture", lambda *args, **kwargs: fixture)
    monkeypatch.setattr(
        module,
        "_sample_from_result",
        lambda *args, **kwargs: module.BenchmarkSample(
            run_id=kwargs["run_id"],
            elapsed_seconds=0.01,
            route=kwargs["route"],
            status="passed",
            point_count=kwargs["point_count"],
            group_count=kwargs["point_count"],
        ),
    )

    def fit_project(project, **kwargs):
        calls.append(("manual", kwargs))
        return object()

    def fit_automatically(project, batch_id, **kwargs):
        calls.append(("automatic", batch_id, kwargs))
        return object()

    monkeypatch.setattr(module.api, "fit_project", fit_project)
    monkeypatch.setattr(module.api, "fit_automatically", fit_automatically)

    for route, expected_entry, expected_mode in (
        ("batch-independent", "manual", "independent"),
        ("auto-joint", "automatic", "auto-joint"),
        ("custom-joint", "manual", "custom-joint"),
    ):
        row = module.default_work_row(route=route, points=2, strategy="smart", workers=3)
        module._run_one(row, tmp_path / route, 0)
        call = calls[-1]
        assert call[0] == expected_entry
        kwargs = call[1] if expected_entry == "manual" else call[2]
        assert kwargs == {
            "strategy": "smart",
            "batch_fit_mode": expected_mode,
            "history_read": False,
            "history_write": False,
            "progress_callback": kwargs["progress_callback"],
        }


def test_custom_joint_builds_explicit_density_scale_rule(load_tool_module, monkeypatch, tmp_path):
    module = load_tool_module("benchmark_fit_strategy")
    captured = []
    project = SimpleNamespace(
        datasets=tuple(SimpleNamespace(dataset_id=f"P{i}") for i in range(1, 4)), sharing_rules=()
    )
    fixture = SimpleNamespace(project=project, import_batch_id="batch", targets=(object(),) * 3)
    monkeypatch.setattr(module, "build_fixture", lambda *args, **kwargs: fixture)
    monkeypatch.setattr(
        module,
        "_sample_from_result",
        lambda *args, **kwargs: module.BenchmarkSample(
            run_id=kwargs["run_id"],
            elapsed_seconds=0.01,
            route=kwargs["route"],
            status="passed",
            point_count=kwargs["point_count"],
            group_count=1,
        ),
    )
    monkeypatch.setattr(
        module.api, "fit_project", lambda project, **kwargs: captured.append((project, kwargs)) or object()
    )

    row = module.default_work_row(route="custom-joint", points=3)
    module._run_one(row, tmp_path / "custom", 0)

    fitted_project, kwargs = captured[0]
    assert kwargs["batch_fit_mode"] == "custom-joint"
    rule = fitted_project.sharing_rules[0]
    assert rule.sharing_key == "benchmark-density-scale"
    assert tuple(member.dataset_id for member in rule.members) == ("P1", "P2", "P3")
    assert {member.parameter_name for member in rule.members} == {"component.0.density_scale"}


def test_sample_reports_one_group_for_actual_custom_joint_project(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    result = SimpleNamespace(
        updated_project=SimpleNamespace(
            batch_mode="joint",
            datasets=(
                SimpleNamespace(
                    dataset_id="P1",
                    automation=SimpleNamespace(fit_group_id=None, status=SimpleNamespace(value="completed")),
                    last_valid_result=object(),
                ),
                SimpleNamespace(
                    dataset_id="P2",
                    automation=SimpleNamespace(fit_group_id=None, status=SimpleNamespace(value="completed")),
                    last_valid_result=object(),
                ),
            ),
        )
    )

    sample = module._sample_from_result(
        result,
        route="custom-joint",
        point_count=2,
        run_id="custom",
        project=SimpleNamespace(batch_mode="joint", sharing_rules=()),
    )

    assert sample.group_count == 1


def test_sample_does_not_call_shared_fit_group_an_actual_joint(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    datasets = tuple(
        SimpleNamespace(
            dataset_id=f"P{index}",
            automation=SimpleNamespace(
                fit_group_id="automatic-group",
                role=SimpleNamespace(value="joint"),
                statistics_member=True,
            ),
            last_valid_result=object(),
        )
        for index in range(1, 4)
    )
    result = SimpleNamespace(
        mode="automatic",
        updated_project=SimpleNamespace(batch_mode="independent", datasets=datasets),
    )

    sample = module._sample_from_result(
        result,
        route="auto-joint",
        point_count=3,
        run_id="auto",
    )

    assert sample.group_count == 1
    assert sample.actual_joint_count is None
    assert sample.prefit_count is None
    assert sample.joint_members == ()
    assert sample.joint_denominator == 3
    assert "fit_group_id_only" in sample.joint_reason


def test_auto_joint_counts_observed_members_and_only_accepted_denominator(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    datasets = tuple(
        SimpleNamespace(
            dataset_id=f"P{index}",
            automation=SimpleNamespace(
                fit_group_id="group",
                statistics_member=index in {1, 2},
            ),
            last_valid_result=object(),
        )
        for index in range(1, 5)
    )
    sample = module._sample_from_result(
        SimpleNamespace(mode="automatic", updated_project=SimpleNamespace(datasets=datasets)),
        route="auto-joint",
        point_count=4,
        run_id="auto",
        progress_events=(SimpleNamespace(dataset_objectives=(("P1", 1.0), ("P2", 2.0), ("P3", 3.0))),),
    )

    assert sample.actual_joint_count == 1
    assert sample.joint_members == ("P1", "P2", "P3")
    assert sample.joint_denominator == 2
    assert sample.joint_reason == "progress_dataset_objectives"


def test_joint_evidence_helpers_keep_accepted_and_progress_members_distinct(load_tool_module):
    module = load_tool_module("benchmark_fit_metrics")
    datasets = (
        SimpleNamespace(dataset_id="P1", automation=SimpleNamespace(statistics_member=True)),
        SimpleNamespace(dataset_id="P2", automation=SimpleNamespace(statistics_member=False)),
    )
    events = (
        SimpleNamespace(dataset_objectives=(("P1", 1.0), ("P2", 2.0))),
        SimpleNamespace(dataset_objectives=(("P2", 2.1),)),
    )

    accepted, denominator = module._accepted_members(datasets)
    joint_members = module._progress_joint_members(events)

    assert accepted == ("P1",)
    assert denominator == 1
    assert joint_members == ("P1", "P2")


def test_sample_reports_verified_manual_joint_separately_from_prefits(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    datasets = tuple(SimpleNamespace(dataset_id=f"P{index}", last_valid_result=object()) for index in range(1, 4))
    result = SimpleNamespace(
        mode="joint",
        updated_project=SimpleNamespace(batch_mode="joint", datasets=datasets),
    )

    sample = module._sample_from_result(
        result,
        route="custom-joint",
        point_count=3,
        run_id="joint",
    )

    assert sample.actual_joint_count == 1
    assert sample.joint_members == ("P1", "P2", "P3")
    assert sample.joint_denominator is None
    assert sample.prefit_count is None
    assert sample.joint_reason == "project_fit_result_mode:joint"


def test_history_off_reports_explicit_read_write_isolation(load_tool_module, monkeypatch):
    module = load_tool_module("benchmark_fit_strategy")
    monkeypatch.setattr(
        module,
        "_run_one",
        lambda *args, **kwargs: module.BenchmarkSample(
            run_id="0",
            elapsed_seconds=0.1,
            route="single",
            status="passed",
            point_count=1,
            group_count=1,
        ),
    )

    report = module.run_benchmark(module.parse_args(("--history", "off")))

    assert report["history"] == {
        "requested": "off",
        "status": "off",
        "cache_hit": None,
        "read": False,
        "write": False,
        "isolation": "api-flags",
    }


def test_run_benchmark_reports_warmup_and_three_raw_runs(load_tool_module, monkeypatch, tmp_path):
    module = load_tool_module("benchmark_fit_strategy")
    calls = []
    monkeypatch.setattr(
        module,
        "_run_one",
        lambda row, root, repeat_index: (
            calls.append(repeat_index)
            or module.BenchmarkSample(
                run_id=str(repeat_index),
                elapsed_seconds=float(repeat_index + 1),
                route=row["route"],
                status="passed",
                point_count=int(row["points"]),
                group_count=1,
            )
        ),
    )

    report = module.run_benchmark(module.parse_args(("--repeat", "3", "--output", str(tmp_path))))

    assert calls == [-1, 0, 1, 2]
    assert report["warmup"]["run_id"] == "-1"
    assert [run["run_id"] for run in report["runs"]] == ["0", "1", "2"]
    assert report["statistics"]["median_seconds"] == 2.0


def test_history_hit_is_reported_as_unimplemented_without_fake_cache_metrics(load_tool_module, monkeypatch):
    module = load_tool_module("benchmark_fit_strategy")
    monkeypatch.setattr(
        module,
        "_run_one",
        lambda *args, **kwargs: module.BenchmarkSample(
            run_id="0",
            elapsed_seconds=0.1,
            route="single",
            status="passed",
            point_count=1,
            group_count=1,
        ),
    )

    report = module.run_benchmark(module.parse_args(("--history", "hit")))

    assert report["history"]["status"] == "unimplemented"
    assert report["history"]["cache_hit"] is None
