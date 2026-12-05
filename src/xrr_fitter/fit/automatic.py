"""Bounded local refits used by the automatic fitting policy."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import replace
from math import isfinite

import xrr_fitter.evaluation as evaluation
from xrr_fitter.fit.candidates import (
    best_candidate_index,
    candidate_from_evaluation,
)
from xrr_fitter.fit.local_budget import optimizer_evidence
from xrr_fitter.fit.local_search import LocalSearchResult, SearchCancelled, solve_local
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.stages import _summary
from xrr_fitter.model.fitting import FitCandidate, FitEvaluationContext, FitSearchResult, FitStageSummary
from xrr_fitter.model.parameters import PhysicalValueError, physical_to_unit
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.model.search import evaluation_budget_exhausted


def _bounded_nfev(problem: object, max_nfev: int) -> int:
    if isinstance(max_nfev, bool) or not isinstance(max_nfev, int) or max_nfev <= 0:
        raise ValueError("max_nfev must be a positive integer")
    configured = int(problem.config.budget.local_min_nfev)
    return max(1, min(max_nfev, configured))


def absorption_trial_starts(
    problem: FitEvaluationContext,
    baseline_values: dict[str, float],
    names: tuple[str, ...],
) -> tuple[tuple[dict[str, float], ...], tuple[str, ...]]:
    """Preserve relative roughness while generating optional absorption starts."""
    baseline_unit = evaluation.encode_physical_vector(problem, baseline_values)
    indices = {coordinate.name: index for index, coordinate in enumerate(problem.variables)}
    starts = [dict(baseline_values)]
    warnings = []
    for name in names:
        index = indices[name]
        definition = problem.parameter_definitions[problem.variables[index].parameter_index]
        value = max(definition.lower, min(2e-6, definition.upper))
        unit = baseline_unit.copy()
        unit[index] = physical_to_unit(definition, value)
        try:
            starts.append(evaluation.values_by_name(problem, unit))
        except (evaluation.EvaluationConstraintError, PhysicalValueError) as error:
            warnings.append(f"absorption start omitted for {name}: {error}")
    return tuple(starts), tuple(warnings)


def _start_mapping(start: object) -> dict[object, object]:
    """Copy a mapping-like start while preserving the public error contract."""
    if isinstance(start, Mapping):
        return dict(start)
    try:
        return dict(start)
    except (TypeError, ValueError) as error:
        raise TypeError("automatic starts must be physical mappings") from error


def _validate_start_mapping(problem: object, values: dict[object, object]) -> None:
    """Reject unknown, non-string, or nonfinite physical start entries."""
    names = {definition.name for definition in problem.parameter_definitions}
    unknown = sorted(set(values) - names)
    if unknown:
        raise ValueError(f"automatic start contains unknown parameters: {unknown[0]}")
    if any(not isinstance(name, str) for name in values):
        raise TypeError("automatic start parameter names must be strings")
    if any(not isfinite(float(value)) for value in values.values()):
        raise ValueError("automatic start values must be finite")


def _physical_start(problem: object, start: object) -> dict[str, float]:
    values = _start_mapping(start)
    _validate_start_mapping(problem, values)
    return {name: float(value) for name, value in values.items()}


def candidate_from_physical_values(
    problem: object,
    physical_values: object,
    template: object,
    *,
    stop_reason: str | None = None,
    nfev: int | None = None,
):
    """Re-evaluate one candidate identity after a physical-value handoff."""
    physical = _physical_start(problem, physical_values)
    unit = evaluation.encode_physical_vector(problem, physical)
    evaluated = evaluate_vector(problem, unit)
    candidate = candidate_from_evaluation(
        problem,
        unit,
        evaluated,
        candidate_id=template.candidate_id,
        seed_index=template.seed_index,
        stop_reason=template.stop_reason if stop_reason is None else stop_reason,
        nfev=template.nfev if nfev is None else nfev,
    )
    if template.ranking_objective is None:
        return candidate
    prior_cost = template.ranking_objective - template.objective
    return replace(
        candidate,
        ranking_objective=candidate.objective + prior_cost,
    )


def _retry_candidate(
    problem: FitEvaluationContext, baseline: FitCandidate, solved: LocalSearchResult, maximum: int
) -> FitCandidate:
    previous = baseline.search_evidence
    rounds = (allocation.round_index for item in previous for allocation in item.budget_allocations)
    seed = previous[-1].seed if previous else problem.config.master_seed
    origin = baseline.candidate_id
    round_index = max(rounds, default=-1) + 1
    evidence = optimizer_evidence(origin, seed, f"{origin}-budget-retry-{round_index}", maximum, solved, round_index)
    work = baseline.nfev + solved.nfev
    point = solved.evaluation
    acceptable = all(
        (
            point.valid,
            point.objective <= baseline.objective,
            not solved.stop_reason.startswith("local_objective_increased"),
        )
    )
    if not acceptable:
        return replace(baseline, nfev=work, search_evidence=(*previous, evidence))
    candidate = candidate_from_evaluation(
        problem, solved.unit_vector, point, origin, baseline.seed_index, f"budget_retry:{solved.stop_reason}", work
    )
    ranking = baseline.ranking_objective
    if ranking is not None:
        ranking += candidate.objective - baseline.objective
    return replace(candidate, ranking_objective=ranking, search_evidence=(*previous, evidence))


def summarize_search_stage(stage: FitStageSummary, candidates_by_id: Mapping[str, FitCandidate]) -> FitStageSummary:
    """Update an existing stage using its candidate order and current evidence."""
    return _summary(stage.stage, tuple(candidates_by_id[name] for name in stage.candidate_ids))


def _with_retry(
    problem: FitEvaluationContext, search: FitSearchResult, winner: FitCandidate, stage_index: int
) -> FitSearchResult:
    candidates = list(search.candidates)
    candidates[search.best_index] = winner
    by_id = {candidate.candidate_id: candidate for candidate in candidates}
    summaries = list(search.stage_summaries)
    summaries[stage_index] = summarize_search_stage(summaries[stage_index], by_id)
    result = replace(search, candidates=tuple(candidates), stage_summaries=tuple(summaries))
    return replace(result, provenance_sha256=fit_search_provenance_sha256(problem, result))


def _final_stage_index(search: FitSearchResult) -> int | None:
    indices = range(len(search.stage_summaries) - 1, -1, -1)
    return next((index for index in indices if search.stage_summaries[index].stage in {"E", "stage-e"}), None)


def continue_local_search(
    problem: FitEvaluationContext,
    search: FitSearchResult,
    *,
    cancelled: Callable[[], bool] | None = None,
) -> FitSearchResult:
    """Spend one configured local budget on the selected Stage-E candidate."""
    winner = search.best_candidate
    if winner is None or search.terminated_early or not evaluation_budget_exhausted(winner.stop_reason):
        return search
    stage_index = _final_stage_index(search)
    if stage_index is None or winner.candidate_id not in search.stage_summaries[stage_index].candidate_ids:
        return search
    if search.provenance_sha256 != fit_search_provenance_sha256(problem, search):
        raise ValueError("search_result provenance does not match context")
    maximum = problem.config.budget.local_min_nfev
    trial = solve_local(problem, winner.unit_vector, max_nfev=maximum, cancelled=cancelled)
    if cancelled is not None and cancelled():
        raise SearchCancelled("search cancelled")
    return _with_retry(problem, search, _retry_candidate(problem, winner, trial, maximum), stage_index)


def _refit_candidate(problem: FitEvaluationContext, start: object, index: int, maximum: int, cancelled) -> FitCandidate:
    physical = _physical_start(problem, start)
    unit = evaluation.encode_physical_vector(problem, physical)
    solved = solve_local(problem, unit, max_nfev=maximum, cancelled=cancelled)
    identifier = f"automatic-refit-{index}"
    evidence = optimizer_evidence(identifier, index, identifier, maximum, solved, 0)
    candidate = candidate_from_evaluation(
        problem, solved.unit_vector, solved.evaluation, identifier, index, solved.stop_reason, solved.nfev + 1
    )
    return replace(candidate, search_evidence=(evidence,))


def refit_from_physical_values(
    problem: object,
    starts: object,
    max_nfev: int,
    cancelled=None,
) -> FitSearchResult:
    """Run a deterministic, bounded local refit from physical-value starts."""
    starts = tuple(starts)
    if not starts:
        raise ValueError("automatic refit requires at least one start")
    maximum = _bounded_nfev(problem, max_nfev)
    values = tuple(_refit_candidate(problem, start, index, maximum, cancelled) for index, start in enumerate(starts))
    candidate_ids = tuple(candidate.candidate_id for candidate in values)
    selectable = best_candidate_index(values)
    best_objective = float("inf") if selectable is None else values[selectable].objective
    summary = FitStageSummary(
        "automatic-refit",
        candidate_ids,
        best_objective,
        sum(candidate.nfev for candidate in values),
        tuple(candidate.stop_reason for candidate in values),
        tuple(evidence for candidate in values for evidence in candidate.search_evidence),
    )
    result = FitSearchResult(
        parameter_definitions=problem.parameter_definitions,
        candidates=values,
        best_index=selectable,
        warnings=tuple(problem.warnings),
        child_seeds=tuple(range(len(values))),
        stage_summaries=(summary,),
        region_labels=problem.region_labels,
        region_weights=problem.weights,
    )
    return replace(
        result,
        provenance_sha256=fit_search_provenance_sha256(problem, result),
    )
