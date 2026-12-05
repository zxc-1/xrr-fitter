"""Automatic fast analysis and absorption recovery."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from xrr_fitter.model.fitting import (
    FitCandidate,
    FitEvaluationContext,
    FitSearchResult,
    FitStageSummary,
)
from xrr_fitter.model.parameters import ParameterDefinition, ParameterFreedom, ParameterSetting
from xrr_fitter.model.search import SearchEvidence

from .base import _scale_prior
from .common import CancellationProbe, PreparedDatasetFit


def _automatic_absorption_problem(
    problem: FitEvaluationContext,
    names: tuple[str, ...],
    values: dict[str, float],
    *,
    with_parameter_freedom: Callable,
) -> FitEvaluationContext:
    return with_parameter_freedom(problem, names, values, locked=False)


def _fixed_absorption_problem(
    problem: FitEvaluationContext,
    names: tuple[str, ...],
    values: dict[str, float],
    *,
    with_parameter_freedom: Callable,
) -> FitEvaluationContext:
    return with_parameter_freedom(problem, names, values, locked=True)


def _fixed_absorption_settings(
    prepared: PreparedDatasetFit,
    problem: FitEvaluationContext,
    names: tuple[str, ...],
    values: dict[str, float],
) -> tuple[ParameterSetting, ...]:
    fixed = frozenset(names)
    definitions = {definition.name: definition for definition in problem.parameter_definitions}
    existing = {setting.name for setting in prepared.updated_dataset.parameter_settings}

    def updated(setting: ParameterSetting) -> ParameterSetting:
        if setting.name not in fixed:
            return setting
        definition = definitions[setting.name]
        return ParameterSetting(
            setting.name,
            values[setting.name],
            definition.lower,
            definition.upper,
            freedom=ParameterFreedom.FIXED,
        )

    retained = tuple(updated(setting) for setting in prepared.updated_dataset.parameter_settings)
    appended = tuple(
        ParameterSetting(
            definition.name,
            values[definition.name],
            definition.lower,
            definition.upper,
            freedom=ParameterFreedom.FIXED,
        )
        for definition in problem.parameter_definitions
        if definition.name in fixed and definition.name not in existing
    )
    return (*retained, *appended)


def _candidate_for_problem(
    problem: FitEvaluationContext,
    candidate: FitCandidate,
    *,
    evaluate_vector: Callable,
    candidate_from_evaluation: Callable,
) -> FitCandidate:
    unit = candidate.unit_vector
    evaluation = evaluate_vector(problem, unit)
    replacement = candidate_from_evaluation(
        problem,
        unit,
        evaluation,
        candidate_id=candidate.candidate_id,
        seed_index=candidate.seed_index,
        stop_reason="early_eliminated" if candidate.stop_reason == "early_eliminated" else "absorption_reevaluated",
        nfev=candidate.nfev,
    )
    replacement = replace(replacement, search_evidence=candidate.search_evidence)
    if candidate.ranking_objective is None:
        return replacement
    prior_cost = candidate.ranking_objective - candidate.objective
    return replace(
        replacement,
        ranking_objective=replacement.objective + prior_cost,
    )


def _last_stage_e_index(summaries: tuple[FitStageSummary, ...]) -> int | None:
    return next(
        (index for index in range(len(summaries) - 1, -1, -1) if summaries[index].stage in {"E", "stage-e"}),
        None,
    )


def _with_absorption_result(
    problem: FitEvaluationContext,
    search: FitSearchResult,
    candidates: tuple[FitCandidate, ...],
    best_index: int,
    *,
    fit_search_provenance_sha256: Callable,
    summarize_search_stage: Callable,
) -> FitSearchResult:
    by_id = {candidate.candidate_id: candidate for candidate in candidates}
    summaries = tuple(
        summary if summary.stage == "A" else summarize_search_stage(summary, by_id)
        for summary in search.stage_summaries
    )
    result = replace(
        search,
        parameter_definitions=problem.parameter_definitions,
        candidates=candidates,
        best_index=best_index,
        stage_summaries=summaries,
    )
    return replace(result, provenance_sha256=fit_search_provenance_sha256(problem, result))


def _absorption_evidence(
    evidence: SearchEvidence, owner: str, seed: int, phase: str, round_index: int
) -> SearchEvidence:
    allocations = tuple(
        replace(
            allocation,
            lineage_id=owner,
            candidate_id=f"{owner}-absorption-{phase}-{round_index}-{allocation.candidate_id}",
            round_index=round_index,
        )
        for allocation in evidence.budget_allocations
    )
    return replace(evidence, candidate_origin=owner, seed=seed, budget_allocations=allocations)


def _record_absorption_refit(
    search: FitSearchResult, owner: FitCandidate, trial: FitSearchResult, phase: str, master_seed: int
) -> FitCandidate:
    previous = owner.search_evidence
    rounds = (allocation.round_index for evidence in previous for allocation in evidence.budget_allocations)
    round_index = max(rounds, default=-1) + 1
    seed = previous[-1].seed if previous else master_seed
    stage_index = _last_stage_e_index(search.stage_summaries)
    if not previous and stage_index is not None:
        final_count = len(search.stage_summaries[stage_index].candidate_ids)
        final_seeds = search.child_seeds[-final_count:]
        if 0 <= owner.seed_index < len(final_seeds):
            seed = final_seeds[owner.seed_index]
    summary = trial.stage_summaries[-1]
    evidence = tuple(
        _absorption_evidence(item, owner.candidate_id, seed, phase, round_index) for item in summary.search_evidence
    )
    return replace(owner, nfev=owner.nfev + summary.total_nfev, search_evidence=(*previous, *evidence))


def _active_absorption_definitions(
    prepared: PreparedDatasetFit,
    names: tuple[str, ...],
) -> dict[str, ParameterDefinition]:
    explicit_locks = {setting.name for setting in prepared.updated_dataset.parameter_settings if setting.locked}
    requested = set(names) - explicit_locks
    return {
        definition.name: definition
        for definition in prepared.problem.parameter_definitions
        if definition.name in requested
        and definition.locked
        and not definition.constrained
        and definition.lower < definition.upper
    }


def _absorption_inputs(
    prepared: PreparedDatasetFit,
    baseline,
    names: tuple[str, ...],
) -> tuple[dict[str, float], tuple[str, ...]] | None:
    if baseline is None or not names:
        return None
    baseline_values = {value.name: value.value for value in baseline.parameters}
    definitions = _active_absorption_definitions(prepared, names)
    active = tuple(name for name in names if name in definitions)
    if not active:
        return None
    return baseline_values, active


def _absorption_gain_is_meaningful(problem, baseline, winner) -> bool:
    thresholds = problem.config.confidence
    required = max(
        abs(baseline.objective) * thresholds.equivalent_cost_fraction,
        thresholds.equivalent_cost_floor,
    )
    return baseline.objective - winner.objective > required


def _verify_fixed_absorption(
    problem: FitEvaluationContext,
    search: FitSearchResult,
    leader: FitCandidate,
    *,
    refit_from_physical_values: Callable,
    cancelled: CancellationProbe | None,
) -> FitCandidate:
    result = refit_from_physical_values(
        problem,
        ({value.name: value.value for value in leader.parameters},),
        max_nfev=problem.config.budget.local_min_nfev,
        cancelled=cancelled,
    )
    recorded = _record_absorption_refit(search, leader, result, "fixed", problem.config.master_seed)
    solved = result.candidates[0]
    if not solved.valid or solved.objective > leader.objective:
        raw_stop = recorded.search_evidence[-1].stop_reason
        return replace(recorded, stop_reason=f"local_objective_increased:{raw_stop}")
    ranking = leader.ranking_objective
    if ranking is not None:
        ranking += solved.objective - leader.objective
    return replace(
        solved,
        candidate_id=leader.candidate_id,
        seed_index=leader.seed_index,
        ranking_objective=ranking,
        nfev=recorded.nfev,
        search_evidence=recorded.search_evidence,
    )


def _accepted_absorption_result(
    problem: FitEvaluationContext,
    search: FitSearchResult,
    recorded_baseline: FitCandidate,
    active: tuple[str, ...],
    winner: FitCandidate,
    *,
    cancelled: CancellationProbe | None,
    refit_from_physical_values: Callable,
    with_parameter_freedom: Callable,
    candidate_from_physical_values: Callable,
    evaluate_vector: Callable,
    candidate_from_evaluation: Callable,
    best_candidate_index: Callable,
    fit_search_provenance_sha256: Callable,
    summarize_search_stage: Callable,
) -> tuple[FitEvaluationContext, FitSearchResult, dict[str, float]] | None:
    winner_values = {value.name: value.value for value in winner.parameters}
    accepted_problem = _fixed_absorption_problem(
        problem,
        active,
        winner_values,
        with_parameter_freedom=with_parameter_freedom,
    )
    replacement = candidate_from_physical_values(
        accepted_problem,
        winner_values,
        recorded_baseline,
        stop_reason="absorption_reevaluated",
    )
    replacement = replace(replacement, search_evidence=recorded_baseline.search_evidence)
    if not replacement.valid:
        return None
    candidates = tuple(
        replacement
        if candidate.candidate_id == recorded_baseline.candidate_id
        else _candidate_for_problem(
            accepted_problem,
            candidate,
            evaluate_vector=evaluate_vector,
            candidate_from_evaluation=candidate_from_evaluation,
        )
        for candidate in search.candidates
    )
    stage_index = _last_stage_e_index(search.stage_summaries)
    eligible_ids = search.stage_summaries[stage_index].candidate_ids if stage_index is not None else None
    best_index = best_candidate_index(candidates, eligible_ids=eligible_ids)
    if best_index is None or not _absorption_gain_is_meaningful(problem, recorded_baseline, candidates[best_index]):
        return None
    # Verification can only improve the leading point, so no unverified
    # candidate can overtake it after the fixed-model solve.
    leader = candidates[best_index]
    verified = _verify_fixed_absorption(
        accepted_problem,
        search,
        leader,
        refit_from_physical_values=refit_from_physical_values,
        cancelled=cancelled,
    )
    result = _with_absorption_result(
        accepted_problem,
        search,
        (*candidates[:best_index], verified, *candidates[best_index + 1 :]),
        best_index,
        fit_search_provenance_sha256=fit_search_provenance_sha256,
        summarize_search_stage=summarize_search_stage,
    )
    return accepted_problem, result, winner_values


def _rejected_absorption_result(
    problem: FitEvaluationContext,
    search: FitSearchResult,
    recorded_baseline: FitCandidate,
    *,
    fit_search_provenance_sha256: Callable,
    summarize_search_stage: Callable,
) -> FitSearchResult:
    index = search.best_index
    candidates = (*search.candidates[:index], recorded_baseline, *search.candidates[index + 1 :])
    return _with_absorption_result(
        problem,
        search,
        candidates,
        index,
        fit_search_provenance_sha256=fit_search_provenance_sha256,
        summarize_search_stage=summarize_search_stage,
    )


def _automatic_absorption_search(
    prepared: PreparedDatasetFit,
    search: FitSearchResult,
    names: tuple[str, ...],
    *,
    cancelled: CancellationProbe | None,
    with_parameter_freedom: Callable,
    absorption_trial_starts: Callable,
    refit_from_physical_values: Callable,
    candidate_from_physical_values: Callable,
    evaluate_vector: Callable,
    candidate_from_evaluation: Callable,
    best_candidate_index: Callable,
    fit_search_provenance_sha256: Callable,
    summarize_search_stage: Callable,
) -> tuple[PreparedDatasetFit, FitSearchResult]:
    problem = prepared.problem
    baseline = search.best_candidate
    inputs = _absorption_inputs(prepared, baseline, names)
    if inputs is None:
        return prepared, search
    baseline_values, active = inputs
    trial_problem = _automatic_absorption_problem(
        problem,
        active,
        baseline_values,
        with_parameter_freedom=with_parameter_freedom,
    )
    starts, warnings = absorption_trial_starts(trial_problem, baseline_values, active)
    if warnings:
        search = replace(search, warnings=(*search.warnings, *warnings))
    trial = refit_from_physical_values(
        trial_problem,
        starts,
        max_nfev=problem.config.budget.local_min_nfev,
        cancelled=cancelled,
    )
    recorded = _record_absorption_refit(search, baseline, trial, "trial", problem.config.master_seed)
    winner = trial.best_candidate
    accepted = None
    if winner is not None and _absorption_gain_is_meaningful(problem, baseline, winner):
        accepted = _accepted_absorption_result(
            problem,
            search,
            recorded,
            active,
            winner,
            cancelled=cancelled,
            refit_from_physical_values=refit_from_physical_values,
            with_parameter_freedom=with_parameter_freedom,
            candidate_from_physical_values=candidate_from_physical_values,
            evaluate_vector=evaluate_vector,
            candidate_from_evaluation=candidate_from_evaluation,
            best_candidate_index=best_candidate_index,
            fit_search_provenance_sha256=fit_search_provenance_sha256,
            summarize_search_stage=summarize_search_stage,
        )
    if accepted is None:
        return prepared, _rejected_absorption_result(
            problem,
            search,
            recorded,
            fit_search_provenance_sha256=fit_search_provenance_sha256,
            summarize_search_stage=summarize_search_stage,
        )
    accepted_problem, result, winner_values = accepted
    updated_dataset = replace(
        prepared.updated_dataset,
        parameter_settings=_fixed_absorption_settings(
            prepared,
            accepted_problem,
            active,
            winner_values,
        ),
        scale_prior=_scale_prior(accepted_problem),
        last_valid_result=None,
        checkpoint=None,
    )
    return replace(
        prepared,
        updated_dataset=updated_dataset,
        problem=accepted_problem,
        accepted_absorption_names=active,
    ), result
