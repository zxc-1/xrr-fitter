"""Only a qualified independent count sensitivity review can request a new estimate."""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.fit.test_count_refinement import _problem, _search
from tests.unit.services.test_fitting import (
    _automatic_prepared,
    _RecordingTaskRunner,
    final_fit_result,
)

from xrr_fitter.fit.count_refinement import COUNT_REFINEMENT, refine_count_search
from xrr_fitter.fit.pipeline import FitSearchRequest, completed_search_checkpoint, extend_refinement, run_fit_search
from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.services import fitting
from xrr_fitter.services.fitting_phases.automatic_dataset import fit_automatic_prepared_dataset


def _prepared(problem, role=AutomaticRole.SINGLE, checkpoint=None):
    dataset = SimpleNamespace(automation=SimpleNamespace(role=role), checkpoint=checkpoint, last_valid_result=None)
    return SimpleNamespace(problem=problem, updated_dataset=dataset)


@pytest.mark.parametrize(
    "role", [AutomaticRole.JOINT, AutomaticRole.MANUAL, AutomaticRole.SINGLE, AutomaticRole.ISOLATED_RETRY]
)
def test_count_recovery_scope_and_blocking_evidence(role):
    problem = _problem()
    prepared = _prepared(problem, role)
    search = _search(problem)
    result = SimpleNamespace(uncertainty=None)
    reasons = ("count weighting sensitive: component.0.thickness_a",)
    refit = fitting._count_recovery(prepared, search, result, reasons, cancelled=None)
    assert (refit is not None) == (role in (AutomaticRole.SINGLE, AutomaticRole.JOINT))
    if role == AutomaticRole.JOINT:
        revised, recovered = refit
        checkpoint = completed_search_checkpoint(revised, recovered)
        resumed = fitting._restore_count_weights(problem, _prepared(problem, role, checkpoint).updated_dataset)
        np.testing.assert_array_equal(resumed.weights, revised.weights)
    for other in ("systematic residual", "distinct_equivalent_clusters", "analysis_failed:covariance"):
        assert fitting._count_recovery(prepared, search, result, (*reasons, other), cancelled=None) is None


@pytest.mark.parametrize("stage", ("E", "multistart"))
def test_automatic_count_recovery_only_publishes_a_real_e_checkpoint(stage):
    prepared = _automatic_prepared(_problem())
    request = FitSearchRequest("curve", prepared.problem, strategy="local")
    search = _search(prepared.problem) if stage == "E" else extend_refinement(request, run_fit_search(request))
    analyzed = final_fit_result()
    decision = SimpleNamespace(passed=True, search_upgrade=False, profile_names=(), reasons=())
    revised_problem, revised_search = refine_count_search(prepared.problem, search)
    requests = []

    def analyze(request, **_kwargs):
        requests.append(request)
        return analyzed

    _RecordingTaskRunner.reset()
    result = fit_automatic_prepared_dataset(
        prepared,
        local_workers=1,
        fit_search_request=lambda *args, **kwargs: (args, kwargs),
        run_fit_search=lambda *_args, **_kwargs: search,
        analysis_request=lambda *args, **kwargs: (args, kwargs),
        run_analysis=analyze,
        assess_automatic_quality=lambda *_args, **_kwargs: decision,
        automatic_profile_recovery=lambda *_args, **_kwargs: pytest.fail("unexpected profile recovery"),
        completed_search_checkpoint=completed_search_checkpoint,
        count_recovery=lambda *_args, **_kwargs: (revised_problem, revised_search),
        task_runner_factory=_RecordingTaskRunner,
    )

    assert result.fit_result is analyzed
    assert result.prepared.problem is revised_problem
    checkpoint = result.prepared.updated_dataset.checkpoint
    assert (checkpoint is not None) == (stage == "E")
    if checkpoint is not None:
        assert COUNT_REFINEMENT in checkpoint.runtime_warnings
    assert len(requests) == 2


def test_checkpoint_recompiles_identical_weights_without_reapplying_the_refinement():
    problem = _problem()
    revised, search = refine_count_search(problem, _search(problem))
    checkpoint = completed_search_checkpoint(revised, search)
    assert COUNT_REFINEMENT in checkpoint.runtime_warnings
    restored = fitting._restore_count_weights(problem, _prepared(problem, checkpoint=checkpoint).updated_dataset)
    np.testing.assert_array_equal(restored.weights, revised.weights)
    assert refine_count_search(restored, search) is None
    assert fitting._restore_count_weights(problem, _prepared(problem).updated_dataset) is problem


def test_resume_uses_optimizer_evidence_not_translated_warnings():
    problem = _problem()
    revised, search = refine_count_search(problem, _search(problem))
    checkpoint = replace(completed_search_checkpoint(revised, search), runtime_warnings=())
    dataset = _prepared(problem, checkpoint=checkpoint).updated_dataset
    np.testing.assert_array_equal(fitting._restore_count_weights(problem, dataset).weights, revised.weights)
    result_only = _prepared(problem).updated_dataset
    result_only.last_valid_result = replace(search, warnings=())
    np.testing.assert_array_equal(fitting._restore_count_weights(problem, result_only).weights, revised.weights)
    manual = _prepared(problem, AutomaticRole.MANUAL, checkpoint).updated_dataset
    assert fitting._restore_count_weights(problem, manual) is problem
    result_only.last_valid_result = replace(_search(problem), warnings=(COUNT_REFINEMENT,))
    assert fitting._restore_count_weights(problem, result_only) is problem


def test_projected_joint_result_recovers_only_reproducible_count_weights():
    problem = _problem()
    revised, _ = refine_count_search(problem, _search(problem))
    dataset = _prepared(problem, AutomaticRole.JOINT).updated_dataset
    # Joint projection replaces all independent optimizer lineages.
    dataset.last_valid_result = _search(revised)
    restored = fitting._restore_count_weights(problem, dataset)
    np.testing.assert_array_equal(restored.weights, revised.weights)
    dataset.last_valid_result = replace(dataset.last_valid_result, region_weights=2 * revised.weights)
    with pytest.raises(ValueError, match="joint.*weights"):
        fitting._restore_count_weights(problem, dataset)


def test_refit_is_never_requested_for_an_incompatible_data_source():
    problem = _problem()
    data = replace(problem.data, intensity_sigma_raw=np.ones_like(problem.data.intensity_raw))
    modified = replace(problem, data=data)
    reasons = ("count weighting sensitive: component.0.thickness_a",)
    assert fitting._count_recovery(_prepared(modified), _search(modified), None, reasons, cancelled=None) is None


@pytest.mark.parametrize("width, expected", [(1.0, False), (3.0, False), (5.0, True)])
def test_count_recovery_probes_weak_roughness_only_with_usable_evidence(width, expected):
    from tests.unit.fit.test_count_refinement import _instrument_problem

    from xrr_fitter.model.analysis import ParameterProfile

    name = "component.0.roughness_a"
    problem = _instrument_problem(name)
    search = _search(problem)
    profile = ParameterProfile(
        name,
        np.array([0.0, width, width + 1]),
        np.array([0.1, 0.102, 0.11]),
        False,
        True,
        delta_total=1.2,
        objective_point_count=600,
        objective_threshold=0.102,
    )
    report = SimpleNamespace(parameter_members=None, profiles=(profile,), strong_correlations=())
    result = SimpleNamespace(uncertainty=report)

    def recover(reasons=(), role=AutomaticRole.SINGLE):
        return fitting._count_recovery(_prepared(problem, role), search, result, reasons, cancelled=None)

    assert (recover() is not None) == expected
    assert recover(role=AutomaticRole.JOINT) is None
    assert recover(("systematic residual",)) is None
    report.strong_correlations = ((name, "instrument.background", -0.999),)
    assert recover() is None
    assert recover(("count weighting sensitive: component.0.thickness_a",)) is not None
    assert recover(("count weighting sensitive: component.0.thickness_a",), AutomaticRole.JOINT) is not None
    report.strong_correlations = ()
    report.parameter_members = ((),)
    assert recover() is None
    report.parameter_members = None
    report.profiles = (replace(profile, name="instrument.scale"),)
    assert recover() is None


def _incomplete_layer():
    from tests.unit.fit.test_count_refinement import _instrument_problem

    from xrr_fitter.fit.problem import with_parameter_freedom
    from xrr_fitter.model.analysis import ParameterProfile

    name = "component.0.roughness_a"
    layer = "component.0.thickness_a"
    p = _instrument_problem(name)
    p = with_parameter_freedom(p, (layer,), {layer: 20.0}, locked=False)
    definitions = tuple(replace(d, initial=0.0) if d.name == name else d for d in p.parameter_definitions)
    counts = np.linspace(500.0, 100.0, p.data.intensity_raw.size).round()
    data = replace(p.data, intensity_raw=counts, intensity_normalized=counts / p.data.normalization, r_floor=0.02)
    p = replace(p, data=data, parameter_definitions=definitions)
    profile = ParameterProfile(
        name,
        np.array([0.0, 3.5, 5.0]),
        np.array([0.1, 0.101, 0.11]),
        False,
        True,
        delta_total=0.002,
        objective_threshold=0.102,
    )
    report = SimpleNamespace(
        boundary_hits=(name,),
        parameter_members=None,
        profiles=(profile,),
        strong_correlations=((name, "instrument.background", -0.999),),
    )
    return p, SimpleNamespace(uncertainty=report), ("unresolved parameter uncertainty: " + layer,)


def test_missing_layer_and_supported_zero_use_propagated_count_precision_once():
    problem, result, reasons = _incomplete_layer()
    search = _search(problem, unused=50)
    recovered = fitting._count_recovery(_prepared(problem), search, result, reasons, cancelled=None)
    assert recovered is not None
    revised, fitted = recovered
    data = problem.data
    y = data.intensity_normalized[data.fit_mask]
    neighbours = np.r_[y[1], (y[:-2] + y[2:]) / 2, y[-2]]
    expected = (neighbours + data.r_floor) / np.sqrt(np.maximum(neighbours, data.r_floor))
    expected *= np.linalg.norm(problem.weights) / np.linalg.norm(expected)
    np.testing.assert_allclose(revised.weights[data.fit_mask], expected)
    assert revised.config == problem.config
    assert refine_count_search(revised, fitted) is None
    checkpoint = replace(completed_search_checkpoint(revised, fitted), runtime_warnings=())
    for dataset in (_prepared(problem, checkpoint=checkpoint).updated_dataset, _prepared(problem).updated_dataset):
        if dataset.checkpoint is None:
            dataset.last_valid_result = replace(fitted, warnings=())
        restored = fitting._restore_count_weights(problem, dataset)
        np.testing.assert_array_equal(restored.weights, revised.weights)


def test_incomplete_layer_keeps_blockers_sparse_tails_and_prefits_in_review():
    problem, result, reasons = _incomplete_layer()
    search = _search(problem)
    for blocker in ("systematic residual", "distinct_equivalent_clusters", "analysis_failed:profile"):
        assert fitting._count_recovery(_prepared(problem), search, result, (*reasons, blocker), cancelled=None) is None
    assert (
        fitting._count_recovery(_prepared(problem, AutomaticRole.JOINT), search, result, reasons, cancelled=None)
        is None
    )
    assert (
        fitting._count_recovery(_prepared(problem), _search(problem, unused=0), result, reasons, cancelled=None) is None
    )
    sparse = replace(
        problem,
        data=replace(
            problem.data,
            intensity_raw=problem.data.intensity_raw * 0.0,
            intensity_normalized=problem.data.intensity_normalized * 0.0,
        ),
    )
    assert fitting._count_recovery(_prepared(sparse), _search(sparse), result, reasons, cancelled=None) is None
    assert fitting._count_recovery(_prepared(problem), search, result, (), cancelled=None) is None
    profile = result.uncertainty.profiles[0]
    for change in (dict(upper_closed=False), dict(name="instrument.scale"), dict(values=np.array([0.0, 0.5, 1.0]))):
        result.uncertainty.profiles = (replace(profile, **change),)
        assert fitting._count_recovery(_prepared(problem), search, result, reasons, cancelled=None) is None


def test_precision_refit_requires_a_free_layer_reason_and_a_matching_boundary():
    problem, result, reasons = _incomplete_layer()
    search = _search(problem)
    for axis in ("instrument.scale", "component.4.thickness_a", "component.0.roughness_a"):
        unknown = ("unresolved parameter uncertainty: " + axis,)
        assert fitting._count_recovery(_prepared(problem), search, result, unknown, cancelled=None) is None
    result.uncertainty.boundary_hits = ()
    assert fitting._count_recovery(_prepared(problem), search, result, reasons, cancelled=None) is None


def test_background_tradeoff_at_zero_rechecks_a_broad_but_closed_layer():
    from xrr_fitter.fit.count_refinement import count_precision_problem
    from xrr_fitter.model.analysis import ParameterProfile

    problem, result, _ = _incomplete_layer()
    search = _search(problem, unused=50)
    layer = "component.0.thickness_a"
    thickness = ParameterProfile(
        layer,
        np.array([10.0, 15.0, 20.0, 25.0, 30.0]),
        np.array([0.11, 0.101, 0.1, 0.101, 0.11]),
        True,
        True,
        delta_total=0.002,
        objective_threshold=0.102,
    )
    report = result.uncertainty
    roughness = report.profiles[0]
    report.strong_correlations += ((layer, "instrument.background", 0.99),)
    report.profiles = (roughness, thickness)

    def recover(reasons=(), role=AutomaticRole.SINGLE):
        return fitting._count_recovery(_prepared(problem, role), search, result, reasons, cancelled=None)

    recovered = recover()
    assert recovered is not None
    revised, fitted = recovered
    np.testing.assert_array_equal(revised.weights, count_precision_problem(problem, propagated=True).weights)
    assert refine_count_search(revised, fitted) is None
    assert recover(("systematic residual",)) is None
    assert recover(role=AutomaticRole.JOINT) is None
    for change in (
        dict(name="component.7.thickness_a"),
        dict(lower_closed=False),
        dict(upper_closed=False),
        dict(values=np.linspace(18.0, 22.0, 5)),
        dict(values=np.linspace(22.0, 42.0, 5)),
        dict(objectives=np.array([0.11, np.nan, 0.1, 0.101, 0.11])),
    ):
        report.profiles = (roughness, replace(thickness, **change))
        assert recover() is None
    report.profiles = (roughness, thickness)
    report.strong_correlations = report.strong_correlations[:1]
    assert recover() is None


def test_restore_rejects_conflicting_count_precision_records():
    problem, result, reasons = _incomplete_layer()
    search = _search(problem)
    _, regular = refine_count_search(problem, search)
    revised, special = fitting._count_recovery(_prepared(problem), search, result, reasons, cancelled=None)
    checkpoint = completed_search_checkpoint(revised, special)
    mixed = replace(checkpoint, candidates=(regular.candidates[0], *checkpoint.candidates[1:]))
    with pytest.raises(ValueError, match="conflicting count"):
        fitting._restore_count_weights(problem, _prepared(problem, checkpoint=mixed).updated_dataset)
