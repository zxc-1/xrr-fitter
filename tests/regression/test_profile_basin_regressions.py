from __future__ import annotations

from dataclasses import replace
from importlib import import_module
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure
from tests.support.synthetic_recovery_layer_cases import _oxide_cap_cases
from tests.support.synthetic_recovery_runtime import _fit_config, _generate_case_intensity, _prepared_case_data

import xrr_fitter.api as api
from xrr_fitter.analysis.profiles import recover_profile_basin
from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    encode_physical_vector,
    evaluate_model,
)
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.local_search import SearchCancelled
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.io.xy import xy_bytes
from xrr_fitter.model.analysis import ProfileBasinDecision
from xrr_fitter.model.fitting import (
    FitCheckpoint,
    FitConfig,
    FitSearchResult,
    FitStageSummary,
)
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure
from xrr_fitter.services.fitting import prepare_dataset_fit


def _import_periodic_profile_project(tmp_path):
    beam = api.BeamSpec("monochromatic", wavelength_a=1.5406)
    mo = api.LayerSpec("Mo", api.MaterialSpec("Mo", "Mo", 10.28), 70.0, roughness_a=2.0)
    oxide = api.LayerSpec("SiO2", api.MaterialSpec("SiO2", "SiO2", 2.20), 50.0, roughness_a=2.0)
    block = api.PeriodicBlock("Mo-silica", (mo, oxide), 3, drift=api.DriftSpec("linear", "thickness", 0.15))
    nominal = api.StructureSpec(
        api.MaterialSpec("Air", None, None, 0j),
        (block,),
        api.MaterialSpec("Si", "Si", 2.329),
        backing_roughness_a=2.0,
    )
    truth_layers = tuple(
        replace(layer, thickness_a=layer.thickness_a * (1.0 + repeat_index * 0.15))
        for repeat_index in range(3)
        for layer in (replace(mo, thickness_a=73.5), oxide)
    )
    truth = replace(nominal, components=truth_layers)
    angles = np.linspace(0.05, 3.20, 96)
    intensity = instrument_reflectivity(angles, expand_structure(truth, beam.wavelength_a), beam, background=2e-7)
    intensity *= 10 ** np.random.default_rng(24).normal(0.0, 0.004, angles.size)
    path = tmp_path / "P1 Mo.xy"
    path.write_bytes(xy_bytes(2.0 * angles, intensity))
    preset = api.MeasurementPreset("periodic-public-audit", beam, api.InstrumentSpec(footprint_mode="none"))
    imported = api.import_dataset_batch(api.new_project(), api.preview_import_batch((path,), preset, "periodic-audit"))
    assert imported.failures == ()
    dataset_id = imported.updated_project.datasets[0].dataset_id
    return api.set_structure(imported.updated_project, dataset_id, nominal)


def _configure_periodic_profile_project(project):
    config = replace(api.FitConfig.fast(2), local_workers=1, profile_steps=5, scale_prior_enabled=False)
    budget = replace(
        config.budget,
        short_de_maxiter=0,
        full_de_maxiter=0,
        local_min_nfev=35,
        local_nfev_per_parameter=2,
        bootstrap_samples=1,
    )
    project = api.set_fit_config(project, replace(config, budget=budget))
    dataset_id = project.datasets[0].dataset_id
    normalization = prepare_dataset_fit(project, dataset_id, 118).problem.data.normalization
    fixed = {
        "instrument.background": 2e-7 / normalization,
        "instrument.angle_offset_deg": 0.0,
        "instrument.relative_sigma": 0.0,
        "instrument.scale": 1.0 / normalization,
    }
    free = {"component.0.layer.0.thickness_a", "component.0.drift_scale"}
    settings = tuple(
        api.ParameterSetting(d.name, fixed.get(d.name, d.initial), d.lower, d.upper, api.ParameterFreedom.FIXED)
        for d in api.describe_parameters(project, dataset_id)
        if not d.constrained and d.name not in free
    )
    return api.set_parameter_settings(project, dataset_id, settings)


def test_automatic_publication_preserves_a_periodic_fit_when_profile_hits_constraint(tmp_path) -> None:
    project = _configure_periodic_profile_project(_import_periodic_profile_project(tmp_path))
    control = api.fit_automatically(project).updated_project.datasets[0]
    assert control.automation.status is api.AutomaticStatus.PASSED
    assert control.last_valid_result.uncertainty.profiles == ()

    # Finite covariance now resolves correlations. Explicit boundary review still
    # exercises physical profile paths across the periodic geometry constraints.
    confidence = replace(project.fit_config.confidence, boundary_fraction=0.49)
    project = api.set_fit_config(project, replace(project.fit_config, confidence=confidence))
    assert api.preflight_automatic_fit(project).ready
    checkpoints = []
    outcome = api.fit_automatically(project, checkpoint_callback=lambda p: checkpoints.append(p.datasets[0].checkpoint))
    stage_e = next(
        checkpoint for checkpoint in reversed(checkpoints) if checkpoint is not None and checkpoint.stage == "E"
    )
    best = min(
        candidate.objective
        for candidate in stage_e.candidates
        if candidate.valid and candidate.candidate_id.startswith("E-")
    )
    _assert_periodic_profile_published(outcome.updated_project.datasets[0], best, control.last_valid_result)


def _assert_periodic_profile_published(dataset, best, control_result) -> None:
    assert dataset.automation.status is api.AutomaticStatus.REVIEW, dataset.automation.reason
    assert dataset.automation.reason == "parameter boundary hit"
    result = dataset.last_valid_result
    assert result.best_candidate.objective == pytest.approx(best)
    assert result.best_candidate.objective == pytest.approx(control_result.best_candidate.objective)
    values = {parameter.name: parameter.value for parameter in result.best_candidate.parameters}
    assert values["component.0.layer.0.thickness_a"] == pytest.approx(73.5, abs=0.05)
    assert values["component.0.drift_scale"] == pytest.approx(0.15, abs=0.002)
    profiles = result.uncertainty.profiles
    assert {profile.name for profile in profiles} == {"component.0.layer.0.thickness_a", "component.0.drift_scale"}
    for profile in profiles:
        _assert_periodic_profile_trace(profile, best)


def _assert_periodic_profile_trace(profile, best) -> None:
    assert np.isfinite(profile.values).all()
    finite = np.flatnonzero(np.isfinite(profile.objectives))
    assert finite.size >= 3
    assert np.array_equal(finite, np.arange(finite[0], finite[-1] + 1))
    assert float(np.min(profile.objectives[finite])) == pytest.approx(best)


def _problem():
    initial = compile_fit_problem(
        prepared_data(size=40),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        replace(FitConfig.fast(947), scale_prior_enabled=False),
    )
    settings = tuple(
        ParameterSetting(
            definition.name,
            definition.initial,
            definition.lower,
            definition.upper,
            freedom=ParameterFreedom.from_locked(definition.name != "component.0.thickness_a"),
        )
        for definition in initial.parameter_definitions
    )
    return compile_fit_problem(
        initial.data,
        initial.structure,
        initial.instrument,
        initial.config,
        settings,
    )


def _state(problem):
    unit = encode_physical_vector(problem, {})
    evaluation = evaluate_model(problem, unit)
    candidates = tuple(
        replace(
            candidate_from_evaluation(
                problem,
                unit,
                evaluation,
                candidate_id=f"E-{index}",
                seed_index=index,
                stop_reason="original stage E",
                nfev=1,
            ),
            objective=evaluation.objective + max(0.10, abs(evaluation.objective) * (0.10 + 0.01 * index)),
        )
        for index in range(4)
    )
    summary = FitStageSummary(
        "E",
        tuple(candidate.candidate_id for candidate in candidates),
        candidates[0].objective,
        4,
        tuple(candidate.stop_reason for candidate in candidates),
    )
    unsealed = FitSearchResult(
        problem.parameter_definitions,
        candidates,
        0,
        (),
        (101, 102, 103, 104),
        (summary,),
        problem.region_labels,
        problem.weights,
    )
    search = replace(
        unsealed,
        provenance_sha256=fit_search_provenance_sha256(problem, unsealed),
    )
    decision = ProfileBasinDecision(
        "component.0.thickness_a",
        unit,
        evaluation.objective,
        ("materially_better_profile_basin",),
    )
    return search, decision, evaluation


def _successful_local(problem, start, *, max_nfev, cancelled=None):
    del max_nfev
    if cancelled is not None and cancelled():
        raise SearchCancelled("search cancelled")
    unit = np.asarray(start, dtype=float)
    return SimpleNamespace(
        unit_vector=unit,
        evaluation=evaluate_model(problem, unit),
        stop_reason="profile reconverged",
        nfev=2,
    )


def _continue_profile_basin(pipeline, problem, search, decision, **kwargs):
    return pipeline.continue_profile_basin(
        problem,
        search,
        decision.unit_vector,
        parameter_name=decision.parameter_name,
        **kwargs,
    )


def _stage_e_candidates(result: FitSearchResult):
    return tuple(candidate for candidate in result.candidates if candidate.candidate_id.startswith("E-"))


def _assert_reconverged_identity(stage_e) -> None:
    assert tuple(candidate.candidate_id for candidate in stage_e) == (
        "E-0",
        "E-1",
        "E-2",
        "E-3",
    )
    assert tuple(candidate.seed_index for candidate in stage_e) == (0, 1, 2, 3)
    assert all(candidate.stop_reason.startswith("profile_basin_rescue:") for candidate in stage_e)


def _assert_reconverged_stage_e(
    result: FitSearchResult,
    search: FitSearchResult,
    starts: list[np.ndarray],
    expected_objective: float,
) -> None:
    _assert_reconverged_identity(_stage_e_candidates(result))
    assert len(starts) == 4
    assert len({start.tobytes() for start in starts}) == 4
    assert result.best_candidate.objective == pytest.approx(expected_objective, rel=1e-3)
    assert result.child_seeds == search.child_seeds
    assert result.stage_summaries[-1].candidate_ids == ("E-0", "E-1", "E-2", "E-3")


def test_fit_dataset_attempts_profile_basin_rescue_before_bootstrap(monkeypatch) -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")
    profile_rescue = import_module("xrr_fitter.fit.profile_rescue")
    problem = _problem()
    search, decision, _evaluation = _state(problem)
    calls: list[str] = []

    def observed(*args, **kwargs):
        calls.append("reconverge")
        return profile_rescue.reconverge_profile_basin(*args, **kwargs)

    monkeypatch.setattr(profile_rescue, "solve_local", _successful_local)
    monkeypatch.setattr(pipeline, "reconverge_profile_basin", observed)

    continued = _continue_profile_basin(pipeline, problem, search, decision)
    calls.append("bootstrap")

    assert continued is not search
    assert calls == ["reconverge", "bootstrap"]


def test_fit_dataset_reconverges_profile_basin_across_four_stage_e_seeds(
    monkeypatch,
) -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")
    profile_rescue = import_module("xrr_fitter.fit.profile_rescue")
    problem = _problem()
    search, decision, evaluation = _state(problem)
    starts: list[np.ndarray] = []

    def observed(problem_value, start, **kwargs):
        starts.append(np.asarray(start, dtype=float).copy())
        return _successful_local(problem_value, start, **kwargs)

    monkeypatch.setattr(profile_rescue, "solve_local", observed)
    result = _continue_profile_basin(pipeline, problem, search, decision)

    _assert_reconverged_stage_e(result, search, starts, evaluation.objective)


@pytest.mark.parametrize(
    "revalidation",
    (
        pytest.param("equivalent", id="equivalent"),
        pytest.param("invalid", id="invalid"),
        pytest.param("nonfinite", id="nonfinite"),
    ),
)
def test_fit_dataset_rejects_unverified_profile_basin_rescue(
    revalidation: str,
    monkeypatch,
) -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")
    problem = _problem()
    search, decision, evaluation = _state(problem)

    if revalidation == "invalid":
        observed = replace(evaluation, valid=False, objective=float("inf"))
    elif revalidation == "nonfinite":
        observed = SimpleNamespace(valid=True, objective=float("nan"))
    else:
        observed = replace(evaluation, objective=search.best_candidate.objective)
    monkeypatch.setattr(pipeline, "evaluate_model", lambda *_args: observed)

    result = _continue_profile_basin(pipeline, problem, search, decision)

    assert result is search


def test_fit_dataset_rejects_constraint_failed_profile_basin_decision(
    monkeypatch,
) -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")
    problem = _problem()
    search, decision, _evaluation = _state(problem)

    def constrained(*_args):
        raise EvaluationConstraintError("constraint_violation:ValueError")

    monkeypatch.setattr(pipeline, "evaluate_model", constrained)

    result = _continue_profile_basin(pipeline, problem, search, decision)

    assert result is search


def test_profile_continuation_rejects_tampered_historical_candidate(
    monkeypatch,
) -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")
    problem = _problem()
    search, decision, _evaluation = _state(problem)
    historical = replace(search.candidates[0], candidate_id="B-0")
    unsealed = replace(
        search,
        candidates=(historical, *search.candidates),
        best_index=1,
        provenance_sha256=None,
    )
    owned = replace(
        unsealed,
        provenance_sha256=fit_search_provenance_sha256(problem, unsealed),
    )
    tampered = replace(
        historical,
        sld_profile_a2=np.zeros_like(historical.sld_profile_a2),
    )
    changed = replace(owned, candidates=(tampered, *owned.candidates[1:]))
    monkeypatch.setattr(
        pipeline,
        "reconverge_profile_basin",
        lambda _problem, candidates, *_args, **_kwargs: candidates,
    )

    with pytest.raises(ValueError, match="search_result|provenance|context"):
        _continue_profile_basin(pipeline, problem, changed, decision)


def test_fit_dataset_cancels_profile_reconvergence_before_state_commit(
    monkeypatch,
) -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")
    profile_rescue = import_module("xrr_fitter.fit.profile_rescue")
    problem = _problem()
    search, decision, _evaluation = _state(problem)
    checkpoints: list[FitCheckpoint] = []
    monkeypatch.setattr(profile_rescue, "solve_local", _successful_local)

    with pytest.raises(SearchCancelled, match="cancelled"):
        _continue_profile_basin(
            pipeline,
            problem,
            search,
            decision,
            cancelled=lambda: True,
            checkpoint=checkpoints.append,
        )

    assert checkpoints == []
    assert search.stage_summaries[-1].stop_reasons == ("original stage E",) * 4


def test_fit_dataset_maps_profile_cancellation_to_cancelled_result(monkeypatch) -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")
    profile_rescue = import_module("xrr_fitter.fit.profile_rescue")
    problem = _problem()
    search, decision, _evaluation = _state(problem)

    def interrupted(*_args, **_kwargs):
        raise SearchCancelled("search cancelled")

    monkeypatch.setattr(profile_rescue, "solve_local", interrupted)

    with pytest.raises(SearchCancelled, match="cancelled"):
        _continue_profile_basin(pipeline, problem, search, decision)


@pytest.mark.parametrize(
    "outcome",
    (
        pytest.param("incomplete", id="incomplete"),
        pytest.param("invalid", id="invalid"),
        pytest.param("nonfinite", id="nonfinite"),
    ),
)
def test_profile_reconvergence_rejects_unpublishable_local_paths(
    outcome: str,
    monkeypatch,
) -> None:
    profile_rescue = import_module("xrr_fitter.fit.profile_rescue")
    problem = _problem()
    search, decision, evaluation = _state(problem)
    calls = 0

    def local(problem_value, start, **_kwargs):
        nonlocal calls
        calls += 1
        if outcome == "incomplete" and calls == 4:
            return None
        if outcome == "invalid":
            observed = replace(evaluation, valid=False, objective=float("inf"))
        elif outcome == "nonfinite":
            observed = SimpleNamespace(valid=True, objective=float("nan"))
        else:
            observed = evaluate_model(problem_value, start)
        return SimpleNamespace(
            unit_vector=np.asarray(start, dtype=float),
            evaluation=observed,
            stop_reason="local",
            nfev=1,
        )

    monkeypatch.setattr(profile_rescue, "solve_local", local)

    result = profile_rescue.reconverge_profile_basin(
        problem,
        search.candidates,
        decision.unit_vector,
        search.child_seeds,
        parameter_name=decision.parameter_name,
    )

    assert result is None


def test_profile_reconvergence_rejects_four_valid_paths_without_material_gain(
    monkeypatch,
) -> None:
    profile_rescue = import_module("xrr_fitter.fit.profile_rescue")
    problem = _problem()
    search, decision, _evaluation = _state(problem)

    def stable_no_gain(problem_value, start, **_kwargs):
        del problem_value, _kwargs
        return SimpleNamespace(
            unit_vector=np.asarray(start, dtype=float),
            evaluation=SimpleNamespace(
                valid=True,
                objective=search.best_candidate.objective,
            ),
            stop_reason="no gain",
            nfev=1,
        )

    monkeypatch.setattr(profile_rescue, "solve_local", stable_no_gain)

    rebuilt = profile_rescue.reconverge_profile_basin(
        problem,
        search.candidates,
        decision.unit_vector,
        search.child_seeds,
        parameter_name=decision.parameter_name,
    )

    assert rebuilt is None


def test_oxide_cap_recovery_finds_the_basin_seen_by_reported_profiles() -> None:
    case = next(case for case in _oxide_cap_cases() if case.case_id == "oxide-cap-14017")
    data = _prepared_case_data(case, _generate_case_intensity(case))
    problem = compile_fit_problem(data, case.fit_structure, case.fit_instrument, _fit_config(case))
    # Frozen failed Stage-E center; exercise the real inference handoff without
    # rerunning the global search or changing the corpus input, seed, or budget.
    unit = np.asarray(
        [
            0.11687643352138376,
            0.9573901326699007,
            0.00082410047806986,
            0.5450205227856092,
            0.521080557016504,
            0.8414340132570994,
            0.019400872852358714,
            0.32138728325358856,
            0.49470604876855967,
            3.4755484498953376e-05,
            0.055184774877327786,
        ]
    )
    observed = evaluate_model(problem, unit)
    candidate = SimpleNamespace(valid=observed.valid, objective=observed.objective, unit_vector=unit)

    decision = recover_profile_basin(problem, candidate)

    assert decision is not None
    assert decision.parameter_name == "component.0.thickness_a"
    assert decision.objective < 0.5 * candidate.objective
    assert evaluate_model(problem, decision.unit_vector).objective == pytest.approx(decision.objective)
