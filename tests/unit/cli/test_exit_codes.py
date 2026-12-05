"""Prove the CLI exit-code contract maps published results, not labels."""

from __future__ import annotations

import json
from argparse import Namespace
from dataclasses import replace

import pytest
from tests.support.model_cases import dataset_project, final_fit_result, project

import xrr_fitter.api as api
from xrr_fitter.cli import commands, exit_codes
from xrr_fitter.model.operations import DatasetFitResult


def test_codes_are_the_documented_four() -> None:
    assert (
        exit_codes.SUCCESS,
        exit_codes.NOT_CONVERGED,
        exit_codes.INVALID_INPUT,
        exit_codes.STALE_SOURCE,
    ) == (0, 1, 2, 3)


@pytest.mark.parametrize(
    ("confidence", "expected"),
    [
        (api.ConfidenceClass.TRUSTED, 0),
        (api.ConfidenceClass.CORRELATED, 0),
        (api.ConfidenceClass.MULTIPLE, 1),
        (api.ConfidenceClass.UNTRUSTED, 1),
    ],
)
def test_confidence_decides_the_fit_exit_code(confidence, expected) -> None:
    assert exit_codes.confidence_exit_code(confidence) == expected


def test_untrusted_dataset_dominates_a_mixed_result() -> None:
    codes = (
        api.ConfidenceClass.TRUSTED,
        api.ConfidenceClass.UNTRUSTED,
        api.ConfidenceClass.TRUSTED,
    )

    assert exit_codes.worst_exit_code(codes) == exit_codes.NOT_CONVERGED


def test_cancelled_result_is_not_reported_as_success() -> None:
    assert exit_codes.cancelled_exit_code() == exit_codes.NOT_CONVERGED


def test_every_confidence_member_has_a_mapping() -> None:
    for member in api.ConfidenceClass:
        assert exit_codes.confidence_exit_code(member) in {0, 1}


def test_an_empty_dataset_tuple_is_success_not_a_crash() -> None:
    assert exit_codes.worst_exit_code(()) == exit_codes.SUCCESS


@pytest.mark.parametrize("status", tuple(api.AutomaticStatus))
def test_automatic_exit_uses_published_status_even_with_correlated_confidence(status):
    dataset = dataset_project()
    fitted = replace(final_fit_result(), confidence=api.ConfidenceClass.CORRELATED)
    automation = api.DatasetAutomation(
        import_batch_id="cli",
        fit_group_id="cli-group",
        role=api.AutomaticRole.SINGLE,
        status=status,
        reason="review evidence" if status in {api.AutomaticStatus.REVIEW, api.AutomaticStatus.FAILED} else None,
    )
    dataset = replace(dataset, automation=automation)
    result = api.ProjectFitResult("automatic", (DatasetFitResult(dataset.dataset_id, fitted),), (), project(dataset))

    assert exit_codes.fit_exit_code(result) == (0 if status is api.AutomaticStatus.PASSED else 1)


def test_automatic_no_published_datasets_cannot_report_success():
    result = api.ProjectFitResult("automatic", (), (), project())
    assert exit_codes.fit_exit_code(result) == 1


def _published_result(status):
    fitted = final_fit_result()
    candidate = replace(
        fitted.best_candidate,
        parameters=(
            replace(
                fitted.best_candidate.parameters[0],
                name="component.0.thickness_a",
                value=173.0,
                lower=2.0,
                upper=2000.0,
            ),
        ),
    )
    fitted = replace(fitted, candidates=(candidate,), confidence=api.ConfidenceClass.CORRELATED)
    automation = api.DatasetAutomation(
        import_batch_id="cli",
        fit_group_id="cli-group",
        role=api.AutomaticRole.SINGLE,
        status=status,
        reason="systematic residual" if status is not api.AutomaticStatus.PASSED else None,
    )
    dataset = replace(dataset_project(result=fitted), automation=automation)
    return api.ProjectFitResult(
        "automatic",
        (DatasetFitResult(dataset.dataset_id, fitted),),
        ("stage_a_invalid_candidate_evaluation", "unmapped evidence"),
        project(dataset),
    )


@pytest.mark.parametrize("status", (api.AutomaticStatus.PASSED, api.AutomaticStatus.REVIEW, api.AutomaticStatus.FAILED))
@pytest.mark.parametrize("as_json", (False, True))
def test_command_reports_status_confidence_thickness_and_translated_warnings(monkeypatch, capsys, status, as_json):
    result = _published_result(status)
    monkeypatch.setattr(commands, "_load", lambda path: result.updated_project)
    monkeypatch.setattr(commands, "_require_fresh_sources", lambda value: None)
    monkeypatch.setattr(api, "fit_automatically", lambda value, **options: result)

    code = commands.run_fit(
        Namespace(project="input.json", output=None, json_progress=as_json, auto=True, noise_model=None)
    )

    output = capsys.readouterr()
    assert len(output.out.splitlines()) == 1
    if as_json:
        record = json.loads(output.out)
        assert record == {
            "type": "fit_summary",
            "dataset_id": "curve",
            "status": status.value,
            "confidence": api.ConfidenceClass.CORRELATED.value,
            "thickness_a": {"component.0.thickness_a": 173.0},
        }
    else:
        assert all(
            value in output.out for value in ("curve", status.value, api.ConfidenceClass.CORRELATED.value, "173", "Å")
        )
    assert "部分候选解的评估结果无效（stage_a_invalid_candidate_evaluation）" in output.err
    assert "unmapped evidence" in output.err
    assert code == (0 if status is api.AutomaticStatus.PASSED else 1)
