"""Realistic noise must not erase observable thicknesses before local search."""

import numpy as np
import pytest
from tests.support.default_import_recovery import DEVELOPMENT_CASES, Acquisition, default_count_project

import xrr_fitter.api as api
import xrr_fitter.fit.stages as stages
from xrr_fitter.evaluation import values_by_name
from xrr_fitter.fit.candidates import build_candidate_pool
from xrr_fitter.fit.feature_starts import thickness_feature_starts
from xrr_fitter.fit.initialization import estimate_initial_candidates
from xrr_fitter.fit.stages import run_stage_a
from xrr_fitter.services.fitting import prepare_dataset_fit


def _problem(tmp_path, identifier):
    case = next(case for case in DEVELOPMENT_CASES if case.identifier == identifier)
    project = default_count_project(tmp_path, (case,))
    return case, prepare_dataset_fit(project, project.datasets[0].dataset_id, 1234).problem


@pytest.mark.parametrize("identifier", ("N1", "A1"))
def test_signal_supported_thickness_survives_poisson_noise_tail(tmp_path, identifier):
    case, problem = _problem(tmp_path, identifier)
    initial = estimate_initial_candidates(
        problem.data, problem.structure, problem.instrument, np.random.default_rng(1234)
    )
    expected = case.films[0][1] + case.oxide_a
    assert any(abs(value - expected) < 0.05 * expected for value in initial.thickness_a), initial


@pytest.mark.parametrize("identifier", ("N1", "A1"))
def test_stage_a_keeps_distinct_thickness_basins_near_observed_fringe(tmp_path, identifier):
    case, problem = _problem(tmp_path, identifier)
    starts, _summary, _warnings = run_stage_a(problem, identifier, progress=None, cancelled=None)
    assert len({start.values for start in starts}) == len(starts)
    assert len(starts) >= 2
    expected = case.films[0][1]
    thicknesses = [dict(start.values)["component.0.thickness_a"] for start in starts]
    assert any(abs(value - expected) < 0.08 * expected for value in thicknesses), thicknesses


def test_generated_native_oxide_geometries_respect_compiled_limits(tmp_path):
    _case, problem = _problem(tmp_path, "N1")
    pool = build_candidate_pool(problem.data, problem.structure, problem.instrument, np.random.default_rng(1234))
    oxide = next(item for item in problem.parameter_definitions if item.name == "component.1.thickness_a")
    values = [dict(start.values)[oxide.name] for start in pool]
    assert all(oxide.lower <= value <= oxide.upper for value in values), values


def test_optional_bilayer_features_cannot_construct_a_subminimum_oxide(tmp_path):
    _case, problem = _problem(tmp_path, "B1")
    baseline = {item.name: item.initial for item in problem.parameter_definitions}
    starts = thickness_feature_starts(problem, baseline)
    for start in starts:
        assert 2.0 <= values_by_name(problem, start)["component.2.thickness_a"] <= 50.0


def test_bilayer_pool_contains_individual_layer_and_sum_hypotheses(tmp_path):
    _case, problem = _problem(tmp_path, "C1")
    pool = build_candidate_pool(problem.data, problem.structure, problem.instrument, np.random.default_rng(1234))
    geometries = [dict(start.values) for start in pool]
    assert any(
        abs(values["component.0.thickness_a"] - 200.0) < 20.0
        and abs(values["component.1.thickness_a"] - 30.0) < 10.0
        and 2.0 <= values["component.2.thickness_a"] <= 50.0
        for values in geometries
    )


@pytest.mark.parametrize(
    "acquisition",
    [
        Acquisition(incident_counts=1e6, data_seed=8),
        Acquisition(points=1000, maximum_theta_deg=2.0, data_seed=9),
        Acquisition(data_seed=16, master_seed=2027),
    ],
)
def test_refraction_corrected_bilayer_starts_include_thin_neighbor(tmp_path, acquisition):
    case = next(item for item in DEVELOPMENT_CASES if item.identifier == "C1")
    project = default_count_project(tmp_path, (case,), acquisition)
    problem = prepare_dataset_fit(project, project.datasets[0].dataset_id, acquisition.master_seed).problem
    declared = {item.name: item.initial for item in problem.parameter_definitions}
    proposals = [values_by_name(problem, unit) for unit in thickness_feature_starts(problem, declared)]
    assert 0 < len(proposals) <= 9
    assert all(p["component.2.thickness_a"] == pytest.approx(declared["component.2.thickness_a"]) for p in proposals)
    assert any(
        abs(p["component.0.thickness_a"] - case.films[0][1]) < 5
        and abs(p["component.1.thickness_a"] - case.films[1][1]) < 10
        for p in proposals
    )


def test_stage_a_proposals_obey_user_thickness_domain_before_encoding(tmp_path, monkeypatch):
    case = next(case for case in DEVELOPMENT_CASES if case.identifier == "N1")
    project = default_count_project(tmp_path, (case,))
    identifier = project.datasets[0].dataset_id
    settings = tuple(
        setting for setting in project.datasets[0].parameter_settings if setting.name != "component.0.thickness_a"
    )
    project = api.set_parameter_settings(
        project, identifier, (*settings, api.ParameterSetting("component.0.thickness_a", 550.0, 500.0, 700.0))
    )
    problem = prepare_dataset_fit(project, identifier, 1234).problem
    evaluate = stages._evaluate_stage_a_pool

    def check(problem, identifier, pool, progress, cancelled):
        assert all(500.0 <= dict(start.values)["component.0.thickness_a"] <= 700.0 for start in pool)
        return evaluate(problem, identifier, pool, progress, cancelled)

    monkeypatch.setattr(stages, "_evaluate_stage_a_pool", check)
    stages.run_stage_a(problem, identifier, progress=None, cancelled=None)
