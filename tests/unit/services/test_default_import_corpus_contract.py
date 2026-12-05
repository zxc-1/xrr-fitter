"""The realistic recovery oracle checks model identity, not only solver cost."""

from dataclasses import replace

import numpy as np
from tests.support.default_import_metrics import reported_problem, truth_evaluation
from tests.support.default_import_recovery import DEVELOPMENT_CASES, Acquisition, default_count_project

import xrr_fitter.api as api


def test_realistic_corpus_import_uses_fast_defaults_without_truth_start_or_bounds(tmp_path):
    acquisition = Acquisition()
    project = default_count_project(tmp_path, (DEVELOPMENT_CASES[4],), acquisition)
    assert project.fit_config == api.FitConfig.fast(1234)
    dataset = project.datasets[0]
    assert tuple(layer.thickness_a for layer in dataset.structure.components) == (100.0, 10.0)
    problem = reported_problem(project, dataset)
    thickness = problem.parameter_definitions[0]
    assert thickness.lower < 100.0 and thickness.upper > 600.0
    assert np.count_nonzero(problem.data.fit_mask) == 600
    assert np.all(problem.data.intensity_raw == np.floor(problem.data.intensity_raw))


def test_truth_oracle_rejects_a_locked_wrong_parameter_even_if_encode_ignores_it(tmp_path):
    case = DEVELOPMENT_CASES[0]
    project = default_count_project(tmp_path, (case,))
    problem = reported_problem(project, project.datasets[0])
    assert truth_evaluation(problem, case, Acquisition())["errors"] == []
    result = truth_evaluation(_lock_density(problem), case, Acquisition())
    assert result["objective"] is None
    assert any("density_scale: locked" in error for error in result["errors"])


def _lock_density(problem):
    definitions = tuple(
        replace(item, locked=True) if item.name == "component.0.density_scale" else item
        for item in problem.parameter_definitions
    )
    variables = tuple(item for item in problem.variables if item.name != "component.0.density_scale")
    return replace(problem, parameter_definitions=definitions, variables=variables)


def test_interval_oracle_requires_both_weak_truth_information_and_reported_coverage():
    from tests.support import default_import_metrics

    profile = _roughness_support()
    row = {"name": "backing.roughness_a", "value": 0.0, "truth": 3.0, "tolerance": 1.5, "passed": False}
    covered = default_import_metrics.weak_interval_measurement(row, 2.0, (profile,))
    assert covered["passed"]
    assert covered["criterion"] == "reported_support_interval"
    assert not default_import_metrics.weak_interval_measurement(row, 0.1, (profile,))["passed"]
    assert not default_import_metrics.weak_interval_measurement(row, 2.0, ())["passed"]
    outside = row | {"truth": 5.9}
    assert not default_import_metrics.weak_interval_measurement(outside, 2.0, (profile,))["passed"]


def _roughness_support():
    from xrr_fitter.model.analysis import ParameterProfile

    return ParameterProfile(
        "backing.roughness_a",
        np.array([0.0, 3.0, 6.0]),
        np.array([0.1, 0.101, 0.2]),
        False,
        True,
        delta_total=0.002,
        objective_threshold=0.102,
    )


def test_negative_control_oracle_compares_the_complete_truth_on_the_same_observations(tmp_path):
    from tests.support.default_import_metrics import negative_control_comparison
    from tests.support.default_import_recovery import NEGATIVE_CASES

    case = NEGATIVE_CASES[0]
    project = default_count_project(tmp_path, (case,))
    problem = reported_problem(project, project.datasets[0])
    comparison = negative_control_comparison(problem, case, Acquisition(), 3.0)
    assert comparison["complete_truth_errors"] == []
    assert comparison["complete_truth_objective"] < 0.5
    assert comparison["separation_passed"]
    assert not negative_control_comparison(problem, case, Acquisition(), 0.1)["separation_passed"]
