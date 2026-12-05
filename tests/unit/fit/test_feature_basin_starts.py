"""Full refinement keeps observed thickness modes after coarse geometry moves."""

import numpy as np
from tests.support.default_import_recovery import default_film_project

import xrr_fitter.api as api
from xrr_fitter.evaluation import encode_physical_vector, values_by_name
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.stages import _incumbent_starts, _stage_e_setup
from xrr_fitter.services.fitting import prepare_dataset_fit


def _setup(project):
    prepared = prepare_dataset_fit(project, project.datasets[0].dataset_id, project.master_seed)
    problem = prepared.problem
    unit = encode_physical_vector(problem, {"component.0.thickness_a": 265.0})
    parent = candidate_from_evaluation(problem, unit, evaluate_vector(problem, unit), "D-0-0", 0, "ftol", 1)
    return problem, _stage_e_setup(problem, (parent,))


def test_full_refinement_can_reach_a_thickness_mode_lost_by_coarse_search(tmp_path):
    project = default_film_project(tmp_path, "SiO2", 800.0)
    problem, setup = _setup(project)

    starts = _incumbent_starts(setup, 0, 42, None)
    thicknesses = [values_by_name(setup.full_problem, start)["component.0.thickness_a"] for start in starts]

    assert any(abs(thickness - 800.0) < 2.0 for thickness in thicknesses)
    assert problem.parameter_definitions[0].initial == 100.0
    assert len(starts) <= len(setup.centers) + 10


def test_feature_starts_preserve_fixed_nuisance_values_and_explicit_thickness_bounds(tmp_path):
    project = default_film_project(tmp_path, "SiO2", 800.0)
    settings = (
        api.ParameterSetting("component.0.thickness_a", 100.0, 50.0, 300.0),
        api.ParameterSetting("instrument.relative_sigma", 0.007, 0.0, 0.1, api.ParameterFreedom.FIXED),
    )
    project = api.set_parameter_settings(project, project.datasets[0].dataset_id, settings)
    _problem, setup = _setup(project)

    for start in _incumbent_starts(setup, 0, 42, None):
        physical = values_by_name(setup.full_problem, start)
        assert 50.0 <= physical["component.0.thickness_a"] <= 300.0
        assert physical["instrument.relative_sigma"] == 0.007
        assert np.all(np.isfinite(start))
