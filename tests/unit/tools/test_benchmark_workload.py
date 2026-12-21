"""A comparison needs the realized inputs and the work of each actual solve."""

from types import SimpleNamespace


def test_joint_projection_is_not_another_solve(load_tool_module):
    metrics = load_tool_module("benchmark_fit_metrics")
    rows = tuple(
        SimpleNamespace(
            dataset_id=name,
            last_valid_result=SimpleNamespace(stage_summaries=(SimpleNamespace(stage="local", total_nfev=9),)),
        )
        for name in ("P1", "P2")
    )
    result = SimpleNamespace(mode="joint", updated_project=SimpleNamespace(datasets=rows))
    assert metrics.stage_metrics(result) == (9, None)
    assert metrics.stage_nfev(result) == (("local", 9),)
    result.mode = "independent"
    assert metrics.stage_metrics(result) == (18, None)


def test_automatic_prefit_copied_for_warning_and_execution_is_not_a_retry(load_tool_module):
    from tests.support.automatic_recovery import AutomaticWorkLedger

    api = load_tool_module("benchmark_fit_strategy").api
    ledger = AutomaticWorkLedger()
    state = SimpleNamespace(role=api.AutomaticRole.JOINT, status=api.AutomaticStatus.REFINING)
    stage = SimpleNamespace(stage="E", total_nfev=13)
    fit = SimpleNamespace(stage_summaries=(stage,), uncertainty=None)
    row = SimpleNamespace(dataset_id="P1", automation=state, last_valid_result=fit, checkpoint=None)
    project = SimpleNamespace(datasets=(row,))
    ledger.observe(project)
    row.last_valid_result = SimpleNamespace(**vars(fit), warnings=("insufficient qualified points",))
    state.role = api.AutomaticRole.ISOLATED_RETRY
    state.status = api.AutomaticStatus.REVIEW
    ledger.observe(project)
    assert ledger.metrics()[0] == (("E", 13),)


def test_failed_fit_keeps_the_error_without_fabricating_groups(load_tool_module):
    tool = load_tool_module("benchmark_fit_strategy")
    row = tool.default_work_row()
    sample = tool.BenchmarkSample(
        run_id="failed",
        elapsed_seconds=0.1,
        route="single",
        status="failed",
        point_count=1,
        group_count=None,
        error="RuntimeError: failed before grouping",
    )
    report = tool.build_report(row, (sample,))
    assert report["runs"][0]["error"] == sample.error
    assert report["runs"][0]["group_count"] is None


def _run(tool, mode):
    args = tool.parse_args(("--case", "history-mo", "--history", mode, "--strategy", "local", "--repeat", "1"))
    return tool.run_benchmark(args)


def _check_build(key):
    assert len(key["data_digest"]) == 64
    assert key["build"]["kernel_sha256"]
    assert key["budget"]["local_min_nfev"] == 100


def test_same_curve_for_all_history_conditions_and_real_work_key(load_tool_module):
    tool = load_tool_module("benchmark_fit_strategy")
    reports = [_run(tool, mode) for mode in ("off", "empty", "hit")]
    keys = [dict(zip(tool.COMPLETE_WORK_KEY_FIELDS, report["complete_work_key"], strict=True)) for report in reports]
    assert [key.pop("history") for key in keys] == ["off", "empty", "hit"]
    assert keys[0] == keys[1] == keys[2]
    _check_build(keys[0])
    assert reports[2]["history"]["status"] == "hit"


def test_batch_history_hit_requires_adoption_on_each_distinct_measurement(load_tool_module):
    tool = load_tool_module("benchmark_fit_strategy")
    args = ("--case", "history-mo", "--route", "batch-independent", "--points", "5", "--strategy", "local")
    report = tool.run_benchmark(tool.parse_args((*args, "--history", "hit", "--repeat", "1")))
    audit = report["history"]
    assert len(set(audit["target_data_sha256s"]) | {audit["seed_data_sha256"]}) == 6
    assert audit["status"] == "hit" and audit["point_hits"] == [5, 5]
    points = report["runs"][0]["physical_results"]
    assert len(points) == 5
    for point in points:
        assert point["history_id"] and point["history_initials"]["component.0.thickness_a"] > 70.0
        assert point["statistics_member"] is False


def test_partial_adoption_cannot_pass_as_a_batch_hit(load_tool_module):
    tool = load_tool_module("benchmark_fit_strategy")
    first = {"dataset": "D1", "history_id": "r", "history_initials": {"x": 2.0}}
    second = {"dataset": "D2", "history_id": None, "history_initials": {}}
    sample = SimpleNamespace(
        history_id="r", history_initials=(("x", 2.0),), point_count=2, physical_results=(first, second)
    )
    audit = {"seed_records": 1, "seed_ids": ["r"], "different_measurement": True}
    tool._record_hits(audit, (sample,))
    assert audit["status"] == "miss" and audit["point_hits"] == [1]


def test_identical_mo_batch_can_be_measured_with_both_joint_routes(load_tool_module):
    tool = load_tool_module("benchmark_fit_strategy")
    args = ("--case", "history-mo", "--points", "5", "--strategy", "local", "--repeat", "1", "--observe-work")
    digests = set()
    for route in ("batch-independent", "custom-joint", "auto-joint"):
        report = tool.run_benchmark(tool.parse_args((*args, "--route", route)))
        row = report["runs"][0]
        assert row["status"] == "completed", row["error"]
        assert len(row["physical_results"]) == 5
        digests.add(row["workload"]["data_digest"])
        if route == "custom-joint":
            assert row["observed_work"]["calls"]["joint_least_squares"] > 0
            assert len(row["joint_members"]) == 5
    assert len(digests) == 1
