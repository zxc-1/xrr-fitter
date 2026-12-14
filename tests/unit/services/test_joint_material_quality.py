"""Final joint quality controls material transfer to isolated datasets."""

from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import dataset_project, prepared_data, simple_structure

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.analysis.report import AnalysisRequest, run_analysis
from xrr_fitter.evaluation import encode_physical_vector, evaluate_model
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.local_search import solve_local
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus, DatasetAutomation
from xrr_fitter.model.fitting import FitConfig, FitSearchResult, FitStageSummary
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.services.fitting import fit_automatic_joint_group
from xrr_fitter.services.fitting_phases.common import AutomaticPreparedResult, PreparedDatasetFit
from xrr_fitter.services.fitting_phases.joint_selection import _locked_material_prepared, _unlocked_joint_prepared
from xrr_fitter.services.fitting_phases.sharing import automatic_sharing_rules

DENSITY = "component.0.density_scale"
GROUP = "material-quality"


def _sample(index, dataset_id, truth):
    config = replace(FitConfig.fast(17), noise_model="gaussian", scale_prior_enabled=False, local_workers=1)
    budget = replace(
        config.budget,
        short_de_maxiter=0,
        full_de_maxiter=0,
        local_min_nfev=1,
        local_nfev_per_parameter=1,
        bootstrap_samples=1,
    )
    config = replace(config, budget=budget)
    size = 120
    data = replace(
        prepared_data(size=size, two_theta_deg=np.linspace(0.15, 4.3, size)),
        intensity_sigma_normalized=np.full(size, 0.0001),
        intensity_sigma_raw=np.full(size, 0.1),
    )
    structure = simple_structure()
    instrument = InstrumentSpec(footprint_mode="none")
    initial = compile_fit_problem(data, structure, instrument, config)
    settings = _density_only_settings(initial)
    problem = compile_fit_problem(data, structure, instrument, config, settings)
    unit = encode_physical_vector(problem, {DENSITY: truth})
    modeled = evaluate_model(problem, unit).model_normalized
    observed = modeled + np.random.default_rng(17 + index).normal(0.0, 0.0001, size)
    data = replace(data, intensity_normalized=observed, intensity_raw=observed * data.normalization)
    problem = compile_fit_problem(data, structure, instrument, config, settings)
    automation = DatasetAutomation(
        import_batch_id="test", fit_group_id=GROUP, role=AutomaticRole.JOINT, status=AutomaticStatus.PENDING
    )
    dataset = replace(
        dataset_project(dataset_id),
        structure=structure,
        instrument=instrument,
        parameter_settings=settings,
        automation=automation,
    )
    return PreparedDatasetFit(dataset_id, index, dataset, problem)


def _density_only_settings(problem):
    return tuple(
        ParameterSetting(
            item.name, item.initial, item.lower, item.upper, freedom=ParameterFreedom.from_locked(item.name != DENSITY)
        )
        for item in problem.parameter_definitions
    )


def _density_setting(item):
    return next(setting for setting in item.updated_dataset.parameter_settings if setting.name == DENSITY)


def _prefit(prepared, cap):
    problem = prepared.problem
    solved = solve_local(problem, encode_physical_vector(problem, {}), max_nfev=cap)
    candidates = tuple(
        candidate_from_evaluation(
            problem, solved.unit_vector, solved.evaluation, f"E-{index}", index, solved.stop_reason, solved.nfev
        )
        for index in range(4)
    )
    stage = FitStageSummary(
        "E",
        tuple(candidate.candidate_id for candidate in candidates),
        solved.evaluation.objective,
        solved.nfev * len(candidates),
        tuple(candidate.stop_reason for candidate in candidates),
    )
    search = FitSearchResult(
        problem.parameter_definitions, candidates, 0, (), (1, 2, 3, 4), (stage,), problem.region_labels, problem.weights
    )
    search = replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))
    result = run_analysis(AnalysisRequest(prepared.dataset_id, problem, search, bootstrap_enabled=False))
    decision = assess_automatic_quality(problem, result)
    return AutomaticPreparedResult(prepared, result, decision.passed, "; ".join(decision.reasons) or None)


def test_systematic_joint_donors_cannot_lock_isolated_material():
    samples = (("left", 0.85), ("right", 1.05), ("isolated", 0.95))
    prepared = tuple(_sample(index, *sample) for index, sample in enumerate(samples))
    prefits = tuple(_prefit(item, cap) for item, cap in zip(prepared, (80, 80, 1), strict=True))
    assert tuple(prefit.passed for prefit in prefits) == (True, True, False)

    left, right, isolated = fit_automatic_joint_group(prepared, prefits, GROUP)

    assert all(not donor.passed and "systematic residual" in donor.reason for donor in (left, right))
    assert isolated.prepared.updated_dataset.automation.role is AutomaticRole.ISOLATED_RETRY
    assert _density_setting(isolated.prepared).freedom is ParameterFreedom.FREE
    assert isolated.fit_result.best_candidate.stop_reason != "no_free_parameters"


def _with_density_setting(prepared, declaration):
    settings = tuple(
        declaration if item.name == DENSITY else item for item in prepared.updated_dataset.parameter_settings
    )
    problem = prepared.problem
    return replace(
        prepared,
        updated_dataset=replace(prepared.updated_dataset, parameter_settings=settings),
        problem=compile_fit_problem(problem.data, problem.structure, problem.instrument, problem.config, settings),
    )


def test_joint_consensus_retains_each_prefit_objective() -> None:
    left, right = _sample(0, "left", 0.85), _sample(1, "right", 0.86)
    weights = np.array(left.problem.weights, copy=True)
    weights[left.problem.data.fit_mask] *= np.linspace(0.7, 1.3, left.problem.data.fit_mask.sum())
    left = replace(left, problem=replace(left.problem, weights=weights))
    prepared = (left, right)
    prefits = tuple(_prefit(item, 80) for item in prepared)
    rules = automatic_sharing_rules(prepared, GROUP, share_roughness=False)
    joint = _unlocked_joint_prepared(prepared, prefits, rules, compile_fit_problem=compile_fit_problem)

    for prior, revised in zip(prepared, joint, strict=True):
        np.testing.assert_array_equal(prior.problem.weights, revised.problem.weights)


def test_joint_consensus_keeps_explicit_range_only_declaration() -> None:
    declaration = ParameterSetting(DENSITY, 0.9, 0.7, 1.02, freedom=ParameterFreedom.RANGE_ONLY)
    left = _with_density_setting(_sample(0, "left", 0.85), declaration)
    right = _sample(1, "right", 0.86)
    prepared = (left, right)
    prefits = tuple(_prefit(item, 80) for item in prepared)
    rules = automatic_sharing_rules(prepared, GROUP, share_roughness=False)

    joint_left, _ = _unlocked_joint_prepared(prepared, prefits, rules, compile_fit_problem=compile_fit_problem)

    assert _density_setting(joint_left) == declaration
    assert joint_left.problem.parameter_definitions == left.problem.parameter_definitions


@pytest.mark.parametrize(
    ("freedom", "bounds"),
    [
        (ParameterFreedom.FIXED, (0.7, 1.05)),
        (ParameterFreedom.RANGE_ONLY, (0.7, 1.05)),
        (ParameterFreedom.FREE, (0.8, 0.9)),
    ],
    ids=["explicit-fixed", "range-only", "out-of-range"],
)
def test_isolated_retry_preserves_declaration_when_donor_is_incompatible(freedom, bounds):
    setting = ParameterSetting(DENSITY, 0.85, *bounds, freedom=freedom)
    prepared = _with_density_setting(_sample(0, "isolated", 0.85), setting)

    isolated = _locked_material_prepared(
        prepared, {("SiO2", "density_scale"): 0.96}, "isolated", compile_fit_problem=compile_fit_problem
    )

    assert _density_setting(isolated) == setting
    assert isolated.problem.parameter_definitions == prepared.problem.parameter_definitions
    assert _prefit(isolated, 80).fit_result.best_candidate.valid


def test_automatic_sharing_keeps_independent_axes_for_incompatible_hard_bounds():
    left = _sample(0, "left", 0.85)
    declaration = ParameterSetting(DENSITY, 0.85, 0.7, 1.05, freedom=ParameterFreedom.FREE)
    right = _with_density_setting(_sample(1, "right", 0.85), declaration)

    rules = automatic_sharing_rules((left, right), GROUP, share_roughness=False)

    assert rules == ()
    joint = compile_joint_problem(("left", "right"), (left.problem, right.problem), rules)
    assert tuple(variable.name for variable in joint.global_variables) == (f"left:{DENSITY}", f"right:{DENSITY}")
