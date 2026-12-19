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


def test_multilayer_feature_launches_preserve_individual_and_sum_peak_assignments(tmp_path):
    from tests.support.default_import_recovery import DEVELOPMENT_CASES, default_count_project

    from xrr_fitter.fit.feature_starts import thickness_feature_starts
    from xrr_fitter.fit.thickness_features import signal_feature_view

    case = next(case for case in DEVELOPMENT_CASES if case.identifier == "C1")
    project = default_count_project(tmp_path, (case,))
    problem = prepare_dataset_fit(project, project.datasets[0].dataset_id, project.master_seed).problem
    baseline = {item.name: item.initial for item in problem.parameter_definitions}
    starts = thickness_feature_starts(problem, baseline)
    qz, _observed = signal_feature_view(problem.data)
    resolution = 2 * np.pi / np.ptp(qz)
    decoded = [values_by_name(problem, start) for start in starts]

    assert any(
        abs(row["component.0.thickness_a"] - 200.0) < resolution
        and abs(row["component.1.thickness_a"] - 30.0) < resolution
        for row in decoded
    )
    np.testing.assert_allclose(
        [row["component.2.thickness_a"] for row in decoded], baseline["component.2.thickness_a"], rtol=1e-14
    )
    assert len(starts) <= 9


def _statistical_case_problem(case_id):
    from tests.support.synthetic_recovery import build_corpus
    from tests.support.synthetic_recovery_runtime import _fit_config, _generate_case_intensity, _prepared_case_data

    from xrr_fitter.fit.problem import compile_fit_problem

    case = next(item for item in build_corpus() if item.case_id == case_id)
    data = _prepared_case_data(case, _generate_case_intensity(case))
    return case, compile_fit_problem(data, case.fit_structure, case.fit_instrument, _fit_config(case))


def _fourier_bin(problem):
    from xrr_fitter.fit.thickness_features import signal_feature_view

    qz, _observed = signal_feature_view(problem.data)
    return 2 * np.pi / np.ptp(qz)


def test_single_resolved_mode_preserves_both_brackets_and_peak(tmp_path):
    from xrr_fitter.fit.feature_starts import _resolved_thickness_totals

    project = default_film_project(tmp_path, "Mo", 800.0)
    problem, setup = _setup(project)
    starts = [values_by_name(setup.full_problem, unit) for unit in setup.feature_starts]
    assert len(starts) <= 9
    assert all(np.isclose(row["component.1.thickness_a"], 10.0) for row in starts)
    peaks = _resolved_thickness_totals(problem, {"component.1.thickness_a"})
    assert peaks
    assert len(starts) == len(peaks)
    np.testing.assert_allclose([row["component.0.thickness_a"] + 10.0 for row in starts], peaks)


def test_first_bin_challenges_the_first_seed_once_within_two_restart_slots(tmp_path):
    from xrr_fitter.fit.stages import _stage_e_restart_starts

    project = default_film_project(tmp_path, "Mo", 800.0)
    problem, setup = _setup(project)
    unit = encode_physical_vector(problem, {"component.0.thickness_a": 265.0})
    resolution = _fourier_bin(problem)
    for seed in range(2):
        winner = candidate_from_evaluation(problem, unit, evaluate_vector(problem, unit), f"E-{seed}", seed, "ftol", 1)
        starts = _stage_e_restart_starts(problem, setup, winner, 101 + seed)
        assert len(starts) == 2
        decoded = [values_by_name(setup.full_problem, u) for u in starts]
        low = [x for x in decoded if np.isclose(x["component.0.thickness_a"], resolution)]
        assert len(low) == int(seed == 0)
        if low:
            assert np.isclose(low[0]["component.1.thickness_a"], 10.0)


def test_a_layer_thinner_than_one_fourier_bin_keeps_its_declaration_in_feature_starts():
    """A declared cap below one Fourier bin has no Kiessig mode; the resolvable film takes it.

    oxide-cap-14004 of the statistical corpus declares a 14.2 Å SiO2 cap, named
    ``native-oxide`` rather than the inserted ``SiO2 native oxide``, on a 230.9 Å Mo
    film; one bin of its fitted range is 15.6 Å. Assigning spectral modes to the cap
    (446.6/270.4 Å and similar) left no feature start near the generating 12.3/245.6 Å
    geometry.
    """
    from xrr_fitter.fit.feature_starts import thickness_feature_starts

    case, problem = _statistical_case_problem("oxide-cap-14004")
    baseline = {item.name: item.initial for item in problem.parameter_definitions}
    resolution = _fourier_bin(problem)
    film = case.generating_structure.components[1].thickness_a
    decoded = [values_by_name(problem, start) for start in thickness_feature_starts(problem, baseline)]

    assert baseline["component.0.thickness_a"] < resolution < baseline["component.1.thickness_a"]
    assert decoded
    np.testing.assert_allclose(
        [row["component.0.thickness_a"] for row in decoded], baseline["component.0.thickness_a"], rtol=1e-12
    )
    assert any(abs(row["component.1.thickness_a"] - film) < resolution / 2 for row in decoded)


def test_a_lone_film_below_one_fourier_bin_still_owns_the_spectral_modes():
    """Without a resolvable layer in the stack there is no other owner for a spectral mode."""
    from xrr_fitter.fit.feature_starts import _unresolved_thickness_names

    _case, problem = _statistical_case_problem("ambiguous-low-q-16000")
    initial = {item.name: item.initial for item in problem.parameter_definitions}

    assert initial["component.0.thickness_a"] < _fourier_bin(problem)
    assert _unresolved_thickness_names(problem, initial) == set()


def test_stage_e_feature_starts_follow_the_declaration_not_the_parent_geometry(tmp_path):
    """A stage context carries its parent's values as initial values; feature starts must not read them.

    B1 declares its SiO2 and Mo films at 100 Å. A Stage-D parent with the SiO2 film at 10 Å,
    below one Fourier bin, made the below-resolution rule treat that film as unresolved in
    Stage E, so Mo took every spectral mode and the default route lost the 40/180 Å basin.
    """
    from tests.support.default_import_recovery import DEVELOPMENT_CASES, default_count_project

    from xrr_fitter.fit.feature_starts import thickness_feature_starts

    case = next(case for case in DEVELOPMENT_CASES if case.identifier == "B1")
    project = default_count_project(tmp_path, (case,))
    problem = prepare_dataset_fit(project, project.datasets[0].dataset_id, project.master_seed).problem
    declared = {item.name: item.initial for item in problem.parameter_definitions}
    unit = encode_physical_vector(problem, {"component.0.thickness_a": 10.0, "component.1.thickness_a": 186.0})
    parent = candidate_from_evaluation(problem, unit, evaluate_vector(problem, unit), "D-0-0", 0, "ftol", 1)
    setup = _stage_e_setup(problem, (parent,))
    names = ("component.0.thickness_a", "component.1.thickness_a", "component.2.thickness_a")

    def thicknesses(context, starts):
        return [[values_by_name(context, start)[name] for name in names] for start in starts]

    assert 10.0 < _fourier_bin(problem) < declared["component.0.thickness_a"]
    np.testing.assert_allclose(setup.full_problem.parameter_definitions[0].initial, 10.0, rtol=1e-12)
    expected = thicknesses(problem, thickness_feature_starts(problem, declared))
    assert expected
    np.testing.assert_allclose(thicknesses(setup.full_problem, setup.feature_starts), expected, rtol=1e-12)


def test_refinement_restarts_the_native_interface_without_losing_the_resolved_film(tmp_path, monkeypatch):
    from tests.support.default_import_recovery import DEVELOPMENT_CASES, default_count_project
    from tests.unit.fit.test_stage_e_elite import _capture_local_starts

    project = default_count_project(tmp_path, (DEVELOPMENT_CASES[0],))
    problem, _setup_value = _setup(project)
    values = {"component.0.thickness_a": 800.0, "component.1.thickness_a": 40.0, "backing.roughness_a": 8.0}
    unit = encode_physical_vector(problem, values)
    parent = candidate_from_evaluation(problem, unit, evaluate_vector(problem, unit), "D-0-0", 0, "ftol", 1)
    launches = _capture_local_starts(monkeypatch, problem, (parent,), (unit, unit, unit))
    restarts = [values_by_name(problem, start) for start in launches[0][-2:]]
    defaults = {item.name: item.initial for item in problem.parameter_definitions}

    assert any(
        np.isclose(row["component.0.thickness_a"], 800.0)
        and np.isclose(row["component.1.thickness_a"], defaults["component.1.thickness_a"])
        and np.isclose(row["backing.roughness_a"], defaults["backing.roughness_a"])
        for row in restarts
    )
