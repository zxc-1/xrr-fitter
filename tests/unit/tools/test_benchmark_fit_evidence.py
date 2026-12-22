"""Separate fitted members, observed joint work and qualified statistics."""

from types import SimpleNamespace


def _manual_result():
    return SimpleNamespace(
        warnings=("observed warning",),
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
        ),
    )


def test_sample_reports_one_group_for_actual_custom_joint_project(load_tool_module):
    module = load_tool_module("benchmark_fit_strategy")
    sample = module._sample_from_result(
        _manual_result(),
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


def test_sample_preserves_recorded_history_and_stage_execution(load_tool_module):
    module = load_tool_module("benchmark_fit_metrics")
    execution = SimpleNamespace(
        history_id="0123456789abcdef0123456789abcdef",
        history_initials=(("component.0.thickness_a", 130.0),),
        executed_stages=("local",),
    )
    result = SimpleNamespace(
        warnings=("observed warning",),
        updated_project=SimpleNamespace(
            datasets=(
                SimpleNamespace(
                    dataset_id="D1",
                    automation=SimpleNamespace(status=SimpleNamespace(value="completed")),
                    last_valid_result=SimpleNamespace(
                        stage_summaries=(),
                        execution=execution,
                        confidence=SimpleNamespace(value="trusted"),
                        skipped_stages=(),
                    ),
                ),
            ),
        ),
    )

    sample = module.sample_from_result(result, route="single", point_count=1, run_id="history")

    assert sample.history_id == execution.history_id
    assert sample.history_initials == execution.history_initials
    assert sample.executed_stages == ("local",)
    assert sample.confidences == (("D1", "trusted"),)
    assert sample.skipped_stages == ()
    assert sample.warnings == ("observed warning",)
