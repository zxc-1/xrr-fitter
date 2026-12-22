"""Prove the CLI exit-code contract maps published results, not labels."""

from __future__ import annotations

import json
from argparse import Namespace
from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import dataset_project, final_fit_result, project

import xrr_fitter.api as api
from xrr_fitter.cli import commands, exit_codes
from xrr_fitter.model.inference import ResidualEvidence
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


def _manual_fit(systematic, autocorrelation):
    report = api.UncertaintyReport(
        correlation_names=(),
        correlation_matrix=np.empty((0, 0)),
        profiles=(),
        bootstrap_intervals=(),
        bootstrap_failure_rate=0.0,
        boundary_hits=(),
        strong_correlations=(),
        diagnostics=(),
        systematic_residual=systematic,
        residual_autocorrelation=autocorrelation,
    )
    return replace(final_fit_result(), confidence=api.ConfidenceClass.CORRELATED, uncertainty=report)


@pytest.mark.parametrize("mode", ("independent", "joint"))
@pytest.mark.parametrize(
    ("systematic", "autocorrelation", "expected"),
    [(True, True, 1), (True, False, 1), (False, True, 1), (False, False, 0), (None, None, 1), (False, None, 1)],
)
def test_manual_exit_requires_clear_residuals_for_every_member(mode, systematic, autocorrelation, expected):
    clean = _manual_fit(False, False)
    other = _manual_fit(systematic, autocorrelation)
    datasets = (dataset_project("a", result=clean), dataset_project("b", result=other))
    results = (DatasetFitResult("a", clean), DatasetFitResult("b", other))
    assert exit_codes.fit_exit_code(api.ProjectFitResult(mode, results, (), project(*datasets))) == expected


@pytest.mark.parametrize("mode", ("independent", "joint"))
def test_manual_exit_requires_results_and_diagnostics(mode):
    result = api.ProjectFitResult(mode, (DatasetFitResult("curve", final_fit_result()),), (), project())
    assert exit_codes.fit_exit_code(result) == 1
    assert exit_codes.fit_exit_code(replace(result, datasets=())) == 1


@pytest.mark.parametrize("flag", (True, False, None))
def test_manual_review_explains_residuals_outside_json_progress(monkeypatch, capsys, flag):
    fitted = _manual_fit(flag, flag)
    value = project(dataset_project(result=fitted))
    result = api.ProjectFitResult("independent", (DatasetFitResult("curve", fitted),), (), value)
    monkeypatch.setattr(commands, "_load", lambda path: value)
    monkeypatch.setattr(api, "inspect_sources", lambda project: api.ProjectValidation(datasets=()))
    monkeypatch.setattr(commands, "_fit_result", lambda *_args: result)
    code = commands.run_fit(Namespace(project="in.json", output=None, json_progress=True, auto=False, noise_model=None))
    output = capsys.readouterr()
    assert json.loads(output.out)["status"] == "manual"
    if flag is False:
        assert "curve" not in output.err
    elif flag is None:
        assert "curve: 残差诊断不可用" in output.err
    else:
        assert "curve" in output.err and "系统性残差" in output.err and "残差自相关" in output.err
    assert code == (0 if flag is False else 1)


def test_manual_joint_warnings_identify_only_the_members_with_residual_issues(capsys):
    members = (
        ResidualEvidence("missing", False, None, None, 0, unavailable_reason="too few points"),
        ResidualEvidence("clean", True, False, False, 600),
        ResidualEvidence("pattern", True, True, False, 600),
        ResidualEvidence("correlated", True, False, True, 600),
    )
    fitted = _manual_fit(True, True)
    shared = replace(fitted, uncertainty=replace(fitted.uncertainty, member_residuals=members))
    ids = ("clean", "pattern", "correlated", "missing")
    datasets = tuple(dataset_project(name, result=shared) for name in ids)
    results = tuple(DatasetFitResult(name, shared) for name in ids)
    result = api.ProjectFitResult("joint", results, (), project(*datasets))

    commands._print_fit_summaries(result, as_json=True)
    output = capsys.readouterr()
    assert exit_codes.fit_exit_code(result) == 1
    assert [json.loads(line)["dataset_id"] for line in output.out.splitlines()] == list(ids)
    assert output.err.splitlines() == [
        "pattern: 检出系统性残差",
        "correlated: 检出残差自相关",
        "missing: 残差诊断不可用",
    ]


@pytest.mark.parametrize("owners", [("a",), ("a", "b", "b")])
def test_joint_member_without_unique_residual_evidence_cannot_report_success(owners):
    members = tuple(ResidualEvidence(name, True, False, False, 600) for name in owners)
    fitted = _manual_fit(False, False)
    shared = replace(fitted, uncertainty=replace(fitted.uncertainty, member_residuals=members))
    datasets = (dataset_project("a", result=shared), dataset_project("b", result=shared))
    results = (DatasetFitResult("a", shared), DatasetFitResult("b", shared))
    result = api.ProjectFitResult("joint", results, (), project(*datasets))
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


@pytest.mark.parametrize("previous", (api.AutomaticStatus.FAILED, api.AutomaticStatus.PASSED, None))
def test_automatic_cli_accounts_for_rows_outside_this_retry(monkeypatch, capsys, previous):
    result = _published_result(api.AutomaticStatus.PASSED)
    current = result.updated_project.datasets[0]
    earlier = dataset_project("earlier")
    if previous is not None:
        automation = replace(
            current.automation,
            status=previous,
            reason="no valid candidate" if previous is api.AutomaticStatus.FAILED else None,
        )
        earlier = replace(earlier, automation=automation)
    value = project(current, earlier)
    monkeypatch.setattr(commands, "_load", lambda path: value)
    monkeypatch.setattr(api, "inspect_sources", lambda project: api.ProjectValidation(datasets=()))
    monkeypatch.setattr(api, "fit_automatically", lambda *_args, **_kwargs: replace(result, updated_project=value))

    code = commands.run_fit(Namespace(project="in.json", output=None, json_progress=True, auto=True, noise_model=None))
    output = capsys.readouterr()
    assert json.loads(output.out)["dataset_id"] == current.dataset_id
    if previous is api.AutomaticStatus.FAILED:
        assert code == 1
        assert "earlier" in output.err and "失败" in output.err and "没有有效候选解" in output.err
    else:
        assert code == 0
        assert "earlier" not in output.err


@pytest.mark.parametrize("status", (api.AutomaticStatus.PASSED, api.AutomaticStatus.REVIEW, api.AutomaticStatus.FAILED))
@pytest.mark.parametrize("as_json", (False, True))
def test_command_reports_status_confidence_thickness_and_translated_warnings(monkeypatch, capsys, status, as_json):
    result = _published_result(status)
    monkeypatch.setattr(commands, "_load", lambda path: result.updated_project)
    monkeypatch.setattr(api, "inspect_sources", lambda project: api.ProjectValidation(datasets=()))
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
