from __future__ import annotations

from dataclasses import replace
from importlib import import_module
from importlib.util import find_spec
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import dataset_project, final_fit_result

from xrr_fitter.model.fitting import FitCheckpoint, FitStageSummary
from xrr_fitter.model.parameters import ParameterDefinition, ParameterFreedom, ParameterSetting


def _publication():
    name = "xrr_fitter.services.batch_publication"
    assert find_spec(name) is not None, "dataset publication still belongs to batch execution"
    return import_module(name)


def test_structural_automatic_result_guard_keeps_existing_acceptance():
    publication = _publication()
    prepared = SimpleNamespace(updated_dataset=dataset_project("sample"))
    result = SimpleNamespace(prepared=prepared, fit_result=final_fit_result(), passed=True, reason=None)
    assert publication._automatic_fit_parts(result) == (prepared, result.fit_result, True, None)


def test_preview_never_inherits_an_upstream_pass():
    from xrr_fitter.model.automation import AutomaticStatus
    from xrr_fitter.model.fitting import FitConfig

    current = dataset_project("sample")
    problem = SimpleNamespace(config=replace(FitConfig.fast(101), skip_profiles=True))
    prepared = SimpleNamespace(updated_dataset=current, problem=problem)
    result = SimpleNamespace(prepared=prepared, fit_result=final_fit_result(), passed=True, reason=None)
    publish = _publication()._automatic_result_dataset
    trial, _ = publish(current, prepared, result, refining=True)
    assert trial.automation.status is AutomaticStatus.REFINING
    published, _ = publish(current, prepared, result, refining=False)
    assert published.automation.status is AutomaticStatus.REVIEW
    assert not published.automation.statistics_member
    assert "profiles_skipped" in published.automation.reason
    assert published.last_valid_result is result.fit_result


@pytest.mark.parametrize("passed", [None, 0, 1, "yes"])
def test_structural_automatic_result_guard_rejects_non_boolean_quality(passed):
    publication = _publication()
    result = SimpleNamespace(prepared=object(), fit_result=final_fit_result(), passed=passed)
    with pytest.raises(TypeError, match="passed flag"):
        publication._automatic_fit_parts(result)


def test_failure_arrays_keep_source_length_and_readonly_values():
    publication = _publication()
    dataset = dataset_project("sample")
    result = publication._failure_result(dataset, ValueError("source failed"))
    np.testing.assert_array_equal(result.region_labels, [-1] * len(dataset.fit_mask))
    np.testing.assert_array_equal(result.region_weights, [0.0] * len(dataset.fit_mask))
    assert not result.region_labels.flags.writeable
    assert not result.region_weights.flags.writeable


def test_publication_has_one_owner_used_by_batch():
    from xrr_fitter.services import batch

    publication = _publication()
    assert batch._commit_automatic_result is publication._commit_automatic_result
    assert batch._commit_success is publication._commit_success
    assert batch._replay_checkpoints is publication._replay_checkpoints


def test_publication_keeps_intentional_prepared_lock_and_clears_old_checkpoint():
    definition = ParameterDefinition("scale", "Scale", "", "scale", 0.75, 0.5, 1.5, "linear", False)
    fitted = replace(final_fit_result(), parameter_definitions=(definition,))
    original = replace(
        dataset_project("sample"),
        parameter_settings=(ParameterSetting("scale", 0.75, 0.5, 1.5, ParameterFreedom.RANGE_ONLY),),
    )
    checkpoint = FitCheckpoint("a" * 64, "b" * 64, "c" * 64, "E", fitted.candidates, (101,))
    current = replace(original, checkpoint=checkpoint)
    locked = ParameterSetting("component.0.density_scale", 1.0, 0.5, 1.1, ParameterFreedom.FIXED)
    prepared = replace(original, parameter_settings=(*original.parameter_settings, locked))
    result = SimpleNamespace(
        prepared=SimpleNamespace(updated_dataset=prepared), fit_result=fitted, passed=True, reason=None
    )

    updated, _ = _publication()._automatic_result_dataset(
        current, SimpleNamespace(updated_dataset=original), result, refining=False
    )

    assert updated.parameter_settings == prepared.parameter_settings
    assert updated.checkpoint is None
    assert updated.last_valid_result is fitted


@pytest.mark.parametrize(
    "checkpoint_changes",
    [
        {"joint_layout_fingerprint": "d" * 64},
        {"stage_summaries": (FitStageSummary("E", ("candidate-0",), 2.0, 6, ("converged",)),)},
    ],
    ids=["joint-layout", "stale-search-history"],
)
def test_publication_drops_incompatible_resume_checkpoint(checkpoint_changes):
    fitted = final_fit_result()
    checkpoint = FitCheckpoint("a" * 64, "b" * 64, "c" * 64, "E", fitted.candidates, (101,), **checkpoint_changes)
    original = dataset_project("sample")
    prepared = SimpleNamespace(updated_dataset=original)
    result = SimpleNamespace(prepared=prepared, fit_result=fitted, passed=True, reason=None)

    updated, _ = _publication()._automatic_result_dataset(
        replace(original, checkpoint=checkpoint), prepared, result, refining=False
    )

    assert updated.checkpoint is None
    assert updated.last_valid_result is fitted


def test_saturated_spill_support_survives_automatic_publication_and_reload(monkeypatch, tmp_path):
    from tests.support.model_cases import project
    from tests.unit.analysis.test_background_boundaries import _single_report, _weak_footprint
    from tests.unit.services.test_fitting import _automatic_prepared, _stage_e_search

    from xrr_fitter.model.analysis import ConfidenceClass, FitResult, ParameterProfile
    from xrr_fitter.model.automation import AutomaticRole, DatasetAutomation
    from xrr_fitter.services import fitting

    problem = _weak_footprint()
    prepared = _automatic_prepared(problem)
    dataset = replace(
        prepared.updated_dataset,
        fit_mask=tuple(map(bool, problem.data.fit_mask)),
        automation=DatasetAutomation("batch", "sample", AutomaticRole.SINGLE),
    )
    prepared = replace(prepared, updated_dataset=dataset)
    search = _stage_e_search(problem)
    profiles = tuple(
        ParameterProfile(
            axis.name,
            axis.initial + np.array([-0.1, 0.0, 0.1]),
            np.array([2.0, 0.0, 2.0]),
            True,
            True,
            delta_total=1.0,
        )
        for axis in problem.parameter_definitions[:4]
    )
    report = replace(_single_report(problem), profiles=profiles)
    fitted = FitResult.from_search(search, confidence=ConfidenceClass.TRUSTED, uncertainty=report)
    monkeypatch.setattr(fitting, "run_fit_search", lambda *_args, **_kwargs: search)
    monkeypatch.setattr(fitting, "run_analysis", lambda *_args, **_kwargs: fitted)
    outcome = fitting.fit_automatic_prepared_dataset(prepared, local_workers=1)
    assert outcome.passed
    updated, published = _publication()._commit_automatic_result(project(dataset), 0, prepared, outcome, refining=False)
    assert updated.datasets[0].last_valid_result is published.fit_result is outcome.fit_result
    assert outcome.prepared.updated_dataset.last_valid_result is outcome.fit_result
    _assert_saved_support(updated, profiles, problem, tmp_path / "reported.xrrproj.json")


def _assert_saved_support(updated, profiles, problem, path):
    from xrr_fitter.io.project_codec import load_project, save_project

    save_project(updated, path)
    reopened = load_project(path).datasets[0]
    assert reopened.automation.statistics_member
    *structural, support = reopened.last_valid_result.uncertainty.profiles
    assert [item.name for item in structural] == [item.name for item in profiles]
    assert support.name == "instrument.footprint_spill_angle_deg"
    assert support.method == "flat_footprint_at_fixed_parameters"
    assert support.unavailable_reason == "spill_flat_region_only"
    assert support.confidence_level is None and not support.upper_closed
    np.testing.assert_allclose(support.values, [0.0, problem.data.two_theta_deg[0] / 2])
