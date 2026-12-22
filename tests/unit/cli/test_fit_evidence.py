"""Fit evidence belongs to the event or published result, never a stale neighbour."""

import json
from dataclasses import replace

import pytest
from tests.support.model_cases import dataset_project, final_fit_result, project
from tests.unit.cli.test_exit_codes import _published_result

import xrr_fitter.api as api
from xrr_fitter.cli import commands, exit_codes
from xrr_fitter.model.fit_intent import FitExecution, FitReplay
from xrr_fitter.model.operations import DatasetFitResult


def _summary(result, capsys):
    commands._print_fit_summaries(result, as_json=True)
    return json.loads(capsys.readouterr().out)


def _explicit(result, **choices):
    value = result.updated_project
    config = replace(value.fit_config, **choices)
    return replace(result, updated_project=replace(value, fit_config=config))


@pytest.mark.parametrize("cancelled, expected", [(True, "cancelled"), (False, "preview")])
def test_new_auto_output_separates_result_status_from_preview_and_cancellation(capsys, cancelled, expected):
    result = _explicit(_published_result(api.AutomaticStatus.PASSED), automatic_strategy="smart", skip_profiles=True)
    result = replace(result, cancelled=cancelled)
    row = _summary(result, capsys)
    assert row["status"] == expected
    assert row["automatic_status"] == "passed"
    assert row["preview"] is True
    assert exit_codes.fit_exit_code(result) == (1 if cancelled else 0)


def test_failure_does_not_borrow_prior_valid_starts_or_members(capsys):
    old = final_fit_result()
    stale = replace(old, execution=FitExecution("global", "independent", False, ("A",), ()))
    value = project(dataset_project(result=stale))
    failed = api.FitResult.failed("analysis_failed:bad input", 32)
    result = api.ProjectFitResult("independent", (DatasetFitResult("curve", failed),), (), value)
    row = _summary(_explicit(result, manual_strategy="local"), capsys)
    assert row["status"] == "failed"
    assert "analysis_failed:bad input" in row["reasons"]
    assert row["executed_stages"] == []
    assert row["members"] == []
    assert not {"history_id", "declared_sources", "declared_initials"}.intersection(row)


def test_snapshot_wins_over_changed_intent_and_keeps_rejection_owners_separate(capsys):
    original = final_fit_result()
    ids = tuple(c.candidate_id for c in original.candidates)
    replay = FitReplay(42, ("curve",), ("manual",), ids, "a" * 64, "b" * 64)
    evidence = FitExecution("smart", "independent", False, ("local", "multistart"), (), replay=replay)
    fitted = replace(original, execution=evidence)
    value = project(dataset_project(result=fitted))
    messages = (
        "curve: 历史候选未改善本次目标值，使用声明初值",
        "curve2: 历史未命中; 历史候选淘汰：version=1",
        "联合历史候选未改善本组目标或存在逐点退化，保留当前起点",
        "历史读取失败，使用声明初值：<history>",
    )
    result = api.ProjectFitResult("independent", (DatasetFitResult("curve", fitted),), messages, value)
    row = _summary(_explicit(result, manual_strategy="global"), capsys)
    assert row["strategy"] == "smart"
    assert row["members"] == ["curve"]
    assert row["executed_stages"] == ["local", "multistart"]
    assert row["history_rejections"] == [messages[0].removeprefix("curve: ")]
    assert row["job_history_rejections"] == [messages[2]]


def test_explicit_cancel_without_publications_has_a_job_terminal_not_a_spurious_dataset(capsys):
    result = api.ProjectFitResult("independent", (), (), project(), cancelled=True)
    row = _summary(_explicit(result, manual_strategy="smart"), capsys)
    assert row["type"] == "fit_job_summary"
    assert row["status"] == "cancelled"
    assert row["members"] == []
    assert "dataset_id" not in row


def test_cli_reports_frozen_history_cross_checks_in_order(capsys):
    execution = FitExecution(
        "smart",
        "independent",
        False,
        ("local", "multistart"),
        (("t", "default"),),
        "c" * 32,
        (("t", 45.0),),
        preview=True,
        history_alternatives=(("b" * 32, (("t", 44.0),)), ("a" * 32, (("t", 43.0),))),
    )
    fitted = replace(final_fit_result(), execution=execution)
    value = project(dataset_project(result=fitted))
    result = api.ProjectFitResult("independent", (DatasetFitResult("curve", fitted),), (), value)
    result = _explicit(result, manual_strategy="smart", skip_profiles=False)
    row = _summary(result, capsys)
    assert row["preview"] is True
    assert row["status"] == "review"
    reasons = result.datasets[0].residual_review_reasons
    assert reasons and set(reasons) <= set(row["reasons"])
    assert row["history_alternatives"] == [
        {"history_id": "b" * 32, "initials": {"t": 44.0}},
        {"history_id": "a" * 32, "initials": {"t": 43.0}},
    ]
    commands._print_fit_summaries(result, as_json=False)
    text = capsys.readouterr().out
    assert text.index("b" * 32) < text.index("a" * 32)


def _history_warning_summary(capsys, *messages):
    result = _explicit(_published_result(api.AutomaticStatus.REVIEW), automatic_strategy="local")
    return _summary(replace(result, warnings=messages), capsys)


def test_miss_is_not_a_rejected_history_candidate(capsys):
    messages = ("curve: 历史未命中", "联合历史未命中", "curve: 首片 other，历史未命中")
    row = _history_warning_summary(capsys, *messages)
    assert row["job_warnings"] == list(messages)
    assert not {"history_rejections", "job_history_rejections", "history_id"}.intersection(row)


def test_rejection_does_not_include_adoption_or_infer_history_id_from_a_warning(capsys):
    reason = "历史候选淘汰：version=1, q_range=2"
    message = f"curve: 采用历史 {'a' * 32}，本次目标值 3 -> 1，density: 1 -> 0.9; {reason}"
    row = _history_warning_summary(capsys, message)
    assert row["history_rejections"] == [reason]
    assert "history_id" not in row
    assert row["job_warnings"] == [message]


def test_local_nonqualified_status_includes_explanation_and_raw_reason(capsys):
    fitted = replace(final_fit_result(), classification_evidence=("insufficient_cluster_support",))
    result = api.ProjectFitResult("independent", (DatasetFitResult("curve", fitted),), (), project())
    commands._print_fit_summaries(_explicit(result, manual_strategy="local"), as_json=False)
    (line,) = capsys.readouterr().out.splitlines()
    assert "缺少独立起点支持" in line
    assert "insufficient_cluster_support" in line
