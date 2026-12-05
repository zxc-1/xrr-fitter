from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from tests.support.drift_cases import drift_case
from tests.support.model_cases import prepared_data, simple_structure
from tests.unit.services.test_fitting import _automatic_prepared, _automatic_problem, _stage_e_search

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.analysis.report import AnalysisRequest, run_analysis
from xrr_fitter.evaluation import encode_physical_vector, values_by_name
from xrr_fitter.fit import automatic
from xrr_fitter.fit.automatic import (
    absorption_trial_starts,
    candidate_from_physical_values,
    refit_from_physical_values,
    summarize_search_stage,
)
from xrr_fitter.fit.candidates import best_candidate_index, candidate_from_evaluation
from xrr_fitter.fit.local_search import solve_local
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.pipeline import FitSearchRequest, run_fit_search
from xrr_fitter.fit.problem import compile_fit_problem, with_parameter_freedom
from xrr_fitter.model.fitting import FitConfig, FitStageSummary
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    ParameterFreedom,
    ParameterReference,
    ParameterSetting,
)
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.model.search import evaluation_budget_exhausted
from xrr_fitter.model.structure import MaterialSpec
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure
from xrr_fitter.services.fitting_phases.automatic_absorption import (
    _automatic_absorption_problem,
    _automatic_absorption_search,
    _fixed_absorption_problem,
)

ABSORPTION = "component.0.sld_imag_a2"


@pytest.mark.parametrize("slope", [-3e6, -12e6])
def test_absorption_alternate_respects_absorption_dependent_geometry(slope) -> None:
    original = _automatic_problem()
    layer = replace(original.structure.components[0], thickness_a=20.0, roughness_a=8.0)
    structure = replace(original.structure, components=(layer,))
    rule = ConstraintRule(
        ParameterReference("curve", "component.0.thickness_a"),
        ConstraintNode(
            "add",
            operands=(
                ConstraintNode("const", value=20.0),
                ConstraintNode(
                    "mul",
                    operands=(
                        ConstraintNode("const", value=slope),
                        ConstraintNode("ref", reference=ParameterReference("curve", ABSORPTION)),
                    ),
                ),
            ),
        ),
    )
    problem = compile_fit_problem(
        original.data, structure, original.instrument, original.config, constraint_rules=(rule,)
    )

    prepared, result = _recover(_automatic_prepared(problem), _stage_e_search(problem))

    assert result.best_candidate.valid
    assert prepared.problem.constraint_rules == (rule,)
    if slope == -12e6:
        assert any("absorption start" in warning for warning in result.warnings)


@pytest.mark.parametrize("builder", [_automatic_absorption_problem, _fixed_absorption_problem])
def test_absorption_context_preserves_drift_bounds(builder) -> None:
    data, structure, instrument, config = drift_case()
    block = structure.components[0]
    direct = replace(block.layers[0], material=MaterialSpec("alloy", None, None, 40e-6 + 0j))
    structure = replace(structure, components=(replace(block, layers=(direct, block.layers[1])),))
    problem = compile_fit_problem(data, structure, instrument, config)
    baseline = values_by_name(problem, encode_physical_vector(problem, {}))
    absorption = "component.0.layer.0.sld_imag_a2"
    updated = builder(problem, (absorption,), baseline, with_parameter_freedom=with_parameter_freedom)

    original = {definition.name: definition for definition in problem.parameter_definitions}
    for definition in updated.parameter_definitions:
        assert (definition.lower, definition.upper, definition.constrained) == (
            original[definition.name].lower,
            original[definition.name].upper,
            original[definition.name].constrained,
        )


def _recover(prepared, search, *, refit=refit_from_physical_values):
    return _automatic_absorption_search(
        prepared,
        search,
        (ABSORPTION,),
        cancelled=None,
        with_parameter_freedom=with_parameter_freedom,
        absorption_trial_starts=absorption_trial_starts,
        refit_from_physical_values=refit,
        candidate_from_physical_values=candidate_from_physical_values,
        evaluate_vector=evaluate_vector,
        candidate_from_evaluation=candidate_from_evaluation,
        best_candidate_index=best_candidate_index,
        fit_search_provenance_sha256=fit_search_provenance_sha256,
        summarize_search_stage=summarize_search_stage,
    )


def _coupled_problem(absorption=4e-6):
    base = simple_structure()
    truth = replace(
        base,
        components=(
            replace(
                base.components[0],
                thickness_a=180.0,
                material=MaterialSpec("alloy", None, None, complex(40e-6, absorption)),
            ),
        ),
    )
    theta = np.linspace(0.04, 3.2, 240)
    data = prepared_data(two_theta_deg=2 * theta, size=theta.size)
    intensity = instrument_reflectivity(
        theta,
        expand_structure(truth, data.beam.effective_wavelength_a),
        data.beam,
        background=2e-7,
    )
    data = prepared_data(size=theta.size, two_theta_deg=2 * theta, intensity_raw=intensity)
    start = replace(
        truth,
        components=(replace(truth.components[0], material=MaterialSpec("alloy", None, None, 40e-6 + 0j)),),
    )
    config = replace(FitConfig.fast(1701), scale_prior_enabled=False)
    instrument = InstrumentSpec(footprint_mode="none")
    initial = compile_fit_problem(data, start, instrument, config)
    free = {
        "component.0.thickness_a",
        "component.0.sld_real_a2",
        "component.0.roughness_a",
        "instrument.scale",
        "instrument.background",
    }
    settings = tuple(
        ParameterSetting(d.name, d.initial, d.lower, d.upper, freedom=ParameterFreedom.from_locked(d.name not in free))
        for d in initial.parameter_definitions
    )
    return compile_fit_problem(data, start, instrument, config, settings)


def _limited_local_budget(problem, nfev):
    budget = replace(
        problem.config.budget,
        local_min_nfev=nfev,
        local_nfev_per_parameter=4,
        full_de_maxiter=0,
        short_de_maxiter=0,
    )
    return replace(problem, config=replace(problem.config, budget=budget))


def _physical_stage_e(problem, starts):
    candidates = []
    for index, start in enumerate(starts):
        solved = solve_local(problem, start, max_nfev=100)
        candidates.append(
            candidate_from_evaluation(
                problem,
                solved.unit_vector,
                solved.evaluation,
                f"E-{index}",
                index,
                solved.stop_reason,
                solved.nfev,
            )
        )
    search = _stage_e_search(problem)
    best = best_candidate_index(tuple(candidates))
    stage = FitStageSummary(
        "E",
        tuple(candidate.candidate_id for candidate in candidates),
        candidates[best].objective,
        sum(candidate.nfev for candidate in candidates),
        tuple(candidate.stop_reason for candidate in candidates),
    )
    search = replace(
        search,
        candidates=tuple(candidates),
        best_index=best,
        child_seeds=tuple(range(11, 11 + len(candidates))),
        stage_summaries=(stage,),
    )
    return replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))


@pytest.fixture
def absorption_solves(monkeypatch):
    calls = []

    def observe(problem, start, *, max_nfev, cancelled=None):
        solved = solve_local(problem, start, max_nfev=max_nfev, cancelled=cancelled)
        calls.append((problem, start, max_nfev, solved))
        return solved

    monkeypatch.setattr(automatic, "solve_local", observe)
    return calls


@pytest.fixture
def reselected_absorption(absorption_solves):
    problem = _limited_local_budget(_coupled_problem(), 1)
    declared = encode_physical_vector(problem, {})
    alternate = np.random.default_rng(1701).uniform(0.05, 0.95, (50, declared.size))[4]
    search = _physical_stage_e(problem, (alternate, declared))
    assert search.best_candidate.candidate_id == "E-0"
    assert "ftol" in search.candidates[1].stop_reason

    prepared, recovered = _recover(_automatic_prepared(problem), search)
    return search, prepared, recovered, absorption_solves


def test_reselected_absorption_winner_gets_fixed_model_stop_reason(reselected_absorption) -> None:
    search, prepared, recovered, absorption_solves = reselected_absorption
    winner = recovered.best_candidate
    assert winner.candidate_id == "E-1"
    assert evaluate_vector(prepared.problem, winner.unit_vector).objective == winner.objective
    assert evaluation_budget_exhausted(winner.stop_reason)
    (fixed,) = [
        (start, limit, solved) for context, start, limit, solved in absorption_solves if context is prepared.problem
    ]
    start, limit, solved = fixed
    np.testing.assert_allclose(start, search.candidates[1].unit_vector, rtol=1e-12, atol=1e-12)
    assert limit == 1
    assert winner.stop_reason.endswith(solved.stop_reason)
    assert winner.seed_index == search.candidates[1].seed_index


def test_reselected_absorption_winner_reports_budget_exhausted_for_quality(reselected_absorption) -> None:
    _, prepared, recovered, _ = reselected_absorption
    report = run_analysis(
        AnalysisRequest("curve", prepared.problem, recovered, profile_names=(), bootstrap_enabled=False)
    )
    quality = assess_automatic_quality(prepared.problem, report)
    assert quality.search_upgrade
    assert not quality.passed


def _assert_absorption_work_is_recorded(search, recovered, calls):
    before, after = search.stage_summaries[-1], recovered.stage_summaries[-1]
    assert after.stage == before.stage == "E"
    assert after.total_nfev - before.total_nfev == sum(solved.nfev + 1 for _, _, _, solved in calls)
    assert after.search_evidence == _stage_e_candidate_evidence(recovered)
    existing = set(before.search_evidence)
    added = [item for item in after.search_evidence if item not in existing]
    _assert_absorption_allocations(added, calls)
    _assert_absorption_trial_ownership(search, recovered, added)


def _assert_absorption_allocations(added, calls):
    assert len(added) == len(calls)
    allocated = tuple(allocation for item in added for allocation in item.budget_allocations)
    assert len({item.candidate_id for item in allocated}) == len(calls)
    assert sorted((item.max_nfev, item.nfev) for item in allocated) == sorted(
        (maximum, solved.nfev) for _, _, maximum, solved in calls
    )


def _stage_e_candidate_evidence(search):
    ids = set(search.stage_summaries[-1].candidate_ids)
    return tuple(
        item for candidate in search.candidates if candidate.candidate_id in ids for item in candidate.search_evidence
    )


def _assert_absorption_trial_ownership(search, recovered, added):
    assert recovered.stage_summaries[-1].candidate_ids == search.stage_summaries[-1].candidate_ids
    assert recovered.child_seeds == search.child_seeds
    owned = []
    for before, after in zip(search.candidates, recovered.candidates, strict=True):
        assert after.candidate_id == before.candidate_id
        assert after.search_evidence[: len(before.search_evidence)] == before.search_evidence
        for item in after.search_evidence[len(before.search_evidence) :]:
            assert item.candidate_origin == after.candidate_id
            owned.append(item)
    assert set(owned) == set(added)


def test_absorption_ledger_includes_both_starts_and_final_solve(absorption_solves) -> None:
    problem = _limited_local_budget(_coupled_problem(), 2)
    search = run_fit_search(FitSearchRequest("curve", problem))

    prepared, recovered = _recover(_automatic_prepared(problem), search)

    assert prepared.problem is not problem
    assert [(limit, solved.nfev) for _, _, limit, solved in absorption_solves[:2]] == [(2, 2), (2, 2)]
    _assert_absorption_work_is_recorded(search, recovered, absorption_solves)
    assert len(absorption_solves) == 3
    assert recovered.provenance_sha256 == fit_search_provenance_sha256(prepared.problem, recovered)


def test_rejected_absorption_keeps_point_but_records_executed_trials(absorption_solves) -> None:
    problem = _limited_local_budget(_coupled_problem(absorption=0), 2)
    original = _automatic_prepared(problem)
    search = _physical_stage_e(problem, (encode_physical_vector(problem, {}),))
    assert search.best_candidate.objective < 1e-12

    prepared, recovered = _recover(original, search)

    assert prepared is original
    before, after = search.best_candidate, recovered.best_candidate
    np.testing.assert_array_equal(after.unit_vector, before.unit_vector)
    assert (after.objective, after.stop_reason) == (before.objective, before.stop_reason)
    assert len(absorption_solves) == 2
    _assert_absorption_work_is_recorded(search, recovered, absorption_solves)
    assert recovered.provenance_sha256 == fit_search_provenance_sha256(problem, recovered)


def test_absorption_recovery_refits_coupled_parameters_numerically() -> None:
    problem = _coupled_problem()
    baseline = refit_from_physical_values(problem, ({},), max_nfev=200)
    assert baseline.best_candidate.objective > 0.01

    prepared, recovered = _recover(_automatic_prepared(problem), baseline)

    winner = recovered.best_candidate
    values = {value.name: value.value for value in winner.parameters}
    assert winner.objective < 1e-8
    assert values[ABSORPTION] == pytest.approx(4e-6, rel=0.001)
    assert values["component.0.thickness_a"] == pytest.approx(180.0, rel=0.001)
    assert values["component.0.sld_real_a2"] == pytest.approx(40e-6, rel=0.001)
    assert recovered.provenance_sha256 == fit_search_provenance_sha256(prepared.problem, recovered)
    assert len(winner.unit_vector) == len(problem.variables)


@pytest.mark.parametrize("freedom", [ParameterFreedom.FIXED, ParameterFreedom.FREE])
def test_absorption_recovery_respects_explicit_user_freedom(freedom) -> None:
    original = _automatic_problem()
    setting = ParameterSetting(ABSORPTION, 1e-6, 0.0, 20e-6, freedom=freedom)
    problem = compile_fit_problem(original.data, original.structure, original.instrument, original.config, (setting,))
    prepared = _automatic_prepared(problem)
    prepared = replace(prepared, updated_dataset=replace(prepared.updated_dataset, parameter_settings=(setting,)))
    search = _stage_e_search(problem)

    def forbidden_refit(*_args, **_kwargs):
        pytest.fail("automatic recovery must preserve the user's absorption freedom")

    updated, recovered = _recover(prepared, search, refit=forbidden_refit)

    assert updated is prepared
    assert recovered is search
