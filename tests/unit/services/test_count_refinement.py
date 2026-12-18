"""Only a qualified independent count sensitivity review can request a new estimate."""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.fit.test_count_refinement import _problem, _search

from xrr_fitter.fit.count_refinement import COUNT_REFINEMENT, refine_count_search
from xrr_fitter.fit.pipeline import completed_search_checkpoint
from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.services import fitting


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
