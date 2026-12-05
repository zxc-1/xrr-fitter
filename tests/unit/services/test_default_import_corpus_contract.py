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
