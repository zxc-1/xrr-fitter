"""Fixed fitting stage graph and deterministic child-stream reservation.

The stage graph keeps orchestration separate from solver implementation.
Stage A evaluates feature-diverse declared starts and applies screening.
Stage B performs short coarse global searches and protects the baseline.
Stage C refines active Stage-B lineages on the full dataset.
Stage D consumes reclaimed local budgets without reviving archived evidence.
Stage E runs four named global seeds, bounded local restarts, and elite carry.

Every published candidate is reevaluated against the full compiled problem.
Progress may preview work in flight, but only complete outcomes are returned
for checkpointing. Candidate IDs, child seeds, summaries, and continuation budgets
remain stable inputs for checkpoint and resume validation.
Resume suffixes therefore consume the same lineage and seed ledger as fresh runs.

The caller owns seed order, random draws, interactive controls and publication.
One injected runner is shared across stages, never across nested batches. The
initial scan can release consecutive chunks as soon as they are scored. Within
each chunk the original pool index breaks ties and identifies failures. A DE
launch instead needs the whole ordered generation before SciPy can select its
survivors; neither the seed loop nor the generation callback runs in the pool.

Coarse contexts are compiled from the same declarations as the full problem;
only prepared observations are downsampled. Stage candidates are always decoded
through their stage context and then reevaluated on the full context before
publication. Coarse objectives therefore guide work but never become reported
full-data evidence.

Stage A retains a broad audit set while selecting a smaller, feature-diverse
launch set. Stage B preserves the declared launch beside differential-evolution
evidence and groups candidates only by structure coordinates. Invalid or
unselectable candidates remain auditable but do not become continuation parents.

Stages C and D preserve lineage identifiers while perturbing one representative
per parent. Reclaimed perturbation counts travel with the outcome instead of
being recomputed from an archived candidate list after resume.

Stage E combines ranked coarse population members, full-data incumbents, and
bounded deterministic restarts. A better candidate becomes an elite start for a
later seed only after exceeding the configured material-gain threshold.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from functools import partial

import numpy as np

from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    PhysicalValueError,
    encode_physical_vector,
    least_squares_system,
    values_by_name,
)
from xrr_fitter.fit.adaptive_grid import initial_grid_points
from xrr_fitter.fit.adaptive_review import (
    compile_grid_problem,
    review_single_population,
    review_stage_a,
)
from xrr_fitter.fit.candidates import (
    CandidateStart,
    StageBArchive,
    archive_stage_b_candidates,
    best_candidate_index,
    build_candidate_pool,
    candidate_from_evaluation,
    materially_improves,
    rank_candidate_indices,
    select_coarse_candidates,
    select_full_search_candidates,
)
from xrr_fitter.fit.feature_starts import first_bin_start, native_interface_start, thickness_feature_starts
from xrr_fitter.fit.footprint_sampling import footprint_population
from xrr_fitter.fit.global_search import (
    GlobalSearchResult,
    build_de_population,
    build_stage_e_population,
    solve_global,
)
from xrr_fitter.fit.local_budget import local_stage_setups, next_local_round, optimizer_evidence
from xrr_fitter.fit.local_search import LocalSearchResult, SearchCancelled, solve_local
from xrr_fitter.fit.objective import evaluate_screen_trial, evaluate_vector
from xrr_fitter.fit.perturbations import bounded_perturbations, sensitivity_scaled_start
from xrr_fitter.fit.problem import compile_stage_problem
from xrr_fitter.fit.progress import (
    best_preview_candidate as _best_candidate,
)
from xrr_fitter.fit.progress import (
    emit_progress as _emit,
)
from xrr_fitter.fit.resolution_screen import stage_a_reason
from xrr_fitter.fit.screening import FringeScreenResult, fringe_count_screen
from xrr_fitter.fit.stage_schedule import (
    STAGE_ORDER,  # noqa: F401
    ChildSeed,  # noqa: F401
    remaining_stages,  # noqa: F401
    reserve_child_seeds,  # noqa: F401
)
from xrr_fitter.fit.tasking import Cancellation, Progress, TaskRunner, ordered_candidates, run_local_tasks
from xrr_fitter.model.fit_intent import GRID_GH
from xrr_fitter.model.fitting import FitCandidate, FitEvaluationContext, FitProgress, FitStageSummary
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.model.search import GridReview, SearchEvidence


@dataclass(frozen=True, slots=True)
class StageOutcome:
    """Published stage evidence plus continuation-only budget metadata.

    Warnings and perturbation counts retain source order so fresh and resumed
    pipelines consume the same state.
    """

    candidates: tuple[FitCandidate, ...]
    summary: FitStageSummary
    warnings: tuple[str, ...] = ()
    perturbation_counts: tuple[int, ...] = ()


@dataclass(frozen=True, slots=True)
class _StageESetup:
    """Shared full/coarse contexts and deterministic Stage-E launch geometry.

    Centers are coarse DE coordinates. Full incumbents are independently encoded
    against the complete context and may include the declared initial point.
    """

    coarse_problem: FitEvaluationContext
    full_problem: FitEvaluationContext
    centers: tuple[np.ndarray, ...]
    full_incumbents: tuple[np.ndarray, ...]
    population_size: int
    feature_starts: tuple[np.ndarray, ...] = ()
    local_candidates: dict[bytes, FitCandidate] = field(default_factory=dict, compare=False)


#
# Parameter settings
#
def _parameter_settings(problem: FitEvaluationContext) -> tuple[ParameterSetting, ...]:
    return tuple(
        ParameterSetting(
            definition.name,
            definition.initial,
            definition.lower,
            definition.upper,
            ParameterFreedom.from_locked(definition.locked),
        )
        for definition in problem.parameter_definitions
    )


#
# Compile coarse problem
#
def compile_coarse_problem(problem: FitEvaluationContext) -> FitEvaluationContext:
    """Subset the numerical grid without recompiling full-data evidence."""
    return compile_grid_problem(problem, initial_grid_points(problem.data))


#
# Stage problems
#
def _stage_problems(
    problem: FitEvaluationContext,
    stage: str,
    current_values: dict[str, float],
) -> tuple[FitEvaluationContext, FitEvaluationContext]:
    full = compile_stage_problem(problem, stage, current_values)
    coarse = compile_coarse_problem(problem)
    return compile_stage_problem(coarse, stage, current_values), full


#
# Poll
#
def _poll(cancelled: Callable[[], bool] | None) -> None:
    if cancelled is not None and cancelled():
        raise SearchCancelled("search cancelled")


#
# Candidate values
#
def _candidate_values(candidate: FitCandidate) -> dict[str, float]:
    return {value.name: value.value for value in candidate.parameters}


#
# Complete values
#
def _complete_values(problem: FitEvaluationContext, values: dict[str, float]) -> dict[str, float]:
    return {
        definition.name: values.get(definition.name, definition.initial) for definition in problem.parameter_definitions
    }


#
# Published candidate
#
def _published_candidate(
    problem: FitEvaluationContext,
    stage_problem: FitEvaluationContext,
    stage_unit: np.ndarray,
    candidate_id: str,
    seed_index: int,
    stop_reason: str,
    nfev: int,
) -> FitCandidate:
    """Reevaluate a stage solution and publish only full-data evidence.

    Physical values bridge different stage coordinate layouts. The final
    evaluation receives one additional work count because publication itself
    performs a complete model evaluation.
    """
    values = values_by_name(stage_problem, stage_unit)
    full_unit = encode_physical_vector(problem, values)
    full_evaluation = evaluate_vector(problem, full_unit)
    return candidate_from_evaluation(
        problem,
        full_unit,
        full_evaluation,
        candidate_id,
        seed_index,
        stop_reason,
        nfev + 1,
    )


#
# Summary
#
def _summary(stage: str, candidates: tuple[FitCandidate, ...]) -> FitStageSummary:
    selectable = rank_candidate_indices(candidates)
    best = candidates[selectable[0]].objective if selectable else float("inf")
    return FitStageSummary(
        stage,
        tuple(candidate.candidate_id for candidate in candidates),
        best,
        sum(candidate.nfev for candidate in candidates),
        tuple(candidate.stop_reason for candidate in candidates),
        tuple(evidence for candidate in candidates for evidence in candidate.search_evidence),
    )


#
# Coarse log curve
#
def _coarse_log_curve(problem: FitEvaluationContext, candidate: FitCandidate) -> np.ndarray:
    modeled = candidate.model_normalized[problem.data.fit_mask]
    return np.log10(np.maximum(modeled, problem.data.r_floor))


#
# Unique feature ids
#
def _unique_feature_ids(starts: tuple[CandidateStart, ...]) -> tuple[str, ...]:
    counts: dict[str, int] = {}
    result: list[str] = []
    for start in starts:
        count = counts.get(start.feature_key, 0)
        result.append(start.feature_key if count == 0 else f"{start.feature_key}:{count}")
        counts[start.feature_key] = count + 1
    return tuple(result)


#
# Ensure two starts
#
def _ensure_two_starts(starts: tuple[CandidateStart, ...]) -> tuple[CandidateStart, ...]:
    if not starts:
        raise ValueError("stage A produced no valid fitting candidates")
    unique: dict[tuple[tuple[str, float], ...], CandidateStart] = {}
    for start in starts:
        unique.setdefault(start.values, start)
    return tuple(unique.values())[:2]


#
# Stage a candidate
#
def _stage_a_candidate(problem: FitEvaluationContext, start: CandidateStart, index: int) -> FitCandidate | None:
    try:
        unit = encode_physical_vector(problem, dict(start.values))
    except (EvaluationConstraintError, PhysicalValueError):
        return None
    if problem.config.resolution_screen is None:
        evaluation, reason = evaluate_vector(problem, unit), "evaluated"
    else:
        evaluation, decision = evaluate_screen_trial(problem, unit)
        reason = stage_a_reason(decision)
    return candidate_from_evaluation(problem, unit, evaluation, f"A-{index}", -1, reason, 1)


def _stage_a_preview(problem: FitEvaluationContext, candidate: FitCandidate, progress: Progress) -> FitCandidate:
    if progress is None or candidate.stop_reason != GRID_GH:
        return candidate
    unit = candidate.unit_vector
    return candidate_from_evaluation(
        problem, unit, evaluate_vector(problem, unit), candidate.candidate_id, -1, "running", 1
    )


#
# Evaluate stage a pool
#
def _evaluate_stage_a_pool(
    problem: FitEvaluationContext,
    dataset_id: str | None,
    pool: tuple[CandidateStart, ...],
    progress: Callable[[FitProgress], None] | None,
    cancelled: Callable[[], bool] | None,
    task_runner: TaskRunner | None = None,
) -> tuple[tuple[tuple[CandidateStart, FitCandidate], ...], int, int]:
    evaluated: list[tuple[CandidateStart, FitCandidate]] = []
    rejected_count = 0
    invalid_count = 0
    best = float("inf")
    incumbent: FitCandidate | None = None
    candidates = ordered_candidates(
        len(pool), lambda index: _stage_a_candidate(problem, pool[index], index), task_runner, partial(_poll, cancelled)
    )
    for index, candidate in enumerate(candidates):
        if candidate is None:
            rejected_count += 1
        elif candidate.valid and np.isfinite(candidate.objective):
            evaluated.append((pool[index], candidate))
            if candidate.objective < best:
                best = candidate.objective
                incumbent = _stage_a_preview(problem, candidate, progress)
        else:
            invalid_count += 1
        message = (
            f"processed initial candidate {index + 1}; "
            f"physically rejected {rejected_count}; "
            f"invalid evaluations {invalid_count}"
        )
        # Always emit the current incumbent so the preview curve stays alive
        # even during long stretches without improvement. The panel-side
        # throttle (50ms) prevents canvas flicker.
        # Physically rejected starts never reach the objective. Reserve one
        # final progress unit for adaptive full-grid review and screening; the
        # coarse scan alone is not a committed Stage-A completion.
        _emit(
            progress,
            dataset_id,
            "A",
            index + 1,
            len(pool) + 1,
            incumbent.objective if incumbent is not None else best,
            message,
            incumbent,
            nfev=index + 1 - rejected_count,
        )
    return tuple(evaluated), rejected_count, invalid_count


#
# Stage a warnings
#
def _stage_a_warnings(
    screen_warnings: tuple[str, ...],
    evaluated_count: int,
    accepted_count: int,
    rejected_count: int,
    invalid_count: int,
) -> tuple[str, ...]:
    warnings: tuple[str, ...] = ()
    if rejected_count:
        warnings += ("stage_a_physical_candidate_rejected",)
    if invalid_count:
        warnings += ("stage_a_invalid_candidate_evaluation",)
    warnings += screen_warnings
    if accepted_count < evaluated_count:
        warnings += ("stage_a_fringe_candidate_rejected",)
    return warnings


#
# Stage a stop reasons
#
def _stage_a_stop_reasons(
    accepted: tuple[tuple[CandidateStart, FitCandidate], ...],
    rejected_count: int,
    invalid_count: int,
    fringe_rejected_count: int,
) -> tuple[str, ...]:
    reasons = ["evaluated" if accepted else "fallback_initial"]
    counts = (
        ("physical_rejected", rejected_count),
        ("invalid_evaluation", invalid_count),
        ("fringe_rejected", fringe_rejected_count),
    )
    reasons.extend(f"{label}:{count}" for label, count in counts if count)
    return tuple(reasons)


def _screen_stage_a(
    problem: FitEvaluationContext,
    reviewed: tuple[tuple[CandidateStart, FitCandidate], ...],
) -> tuple[tuple[tuple[CandidateStart, FitCandidate], ...], FringeScreenResult, int, tuple]:
    screen = fringe_count_screen(problem, tuple(candidate for _start, candidate in reviewed))
    survivors = {candidate.candidate_id for candidate in screen.candidates}
    accepted = tuple(item for item in reviewed if item[1].candidate_id in survivors)
    screen_accepted_count = len(accepted)
    expanded = _expanded_feature_review(problem)
    if not accepted and reviewed:
        accepted = reviewed
        screen = replace(screen, warnings=screen.warnings + ("stage_a_expanded_geometry_after_screen_rejection",))
    feasible = tuple(item for item in expanded if item[1].valid)
    distinct: dict[tuple[tuple[str, float], ...], tuple[CandidateStart, FitCandidate]] = {}
    for start, candidate in (*accepted, *feasible):
        distinct.setdefault(start.values, (start, candidate))
    return tuple(distinct.values()), screen, screen_accepted_count, expanded


def _expanded_feature_review(problem: FitEvaluationContext) -> tuple[tuple[CandidateStart, FitCandidate], ...]:
    baseline = {item.name: item.initial for item in problem.parameter_definitions}
    expanded = []
    for index, unit in enumerate(thickness_feature_starts(problem, baseline)):
        values = values_by_name(problem, unit)
        start = CandidateStart(tuple(sorted(values.items())), f"expanded-feature-{index}")
        evaluation = evaluate_vector(problem, unit)
        candidate = candidate_from_evaluation(
            problem, unit, evaluation, f"A-feature-{index}", -1, "full_grid_reviewed", 1
        )
        expanded.append((start, candidate))
    return tuple(expanded)


def _feature_review_evidence(
    problem: FitEvaluationContext, expanded: tuple[tuple[CandidateStart, FitCandidate], ...]
) -> SearchEvidence:
    identifiers = tuple(candidate.candidate_id for _start, candidate in expanded)
    costs = tuple(candidate.objective for _start, candidate in expanded)
    review = GridReview(
        (int(np.count_nonzero(problem.data.fit_mask)),), identifiers, costs, costs, False, len(expanded), 0
    )
    reasons = tuple(candidate.stop_reason for _start, candidate in expanded if not candidate.valid)
    status = "full_grid_reviewed" if not reasons else "infeasible_features:" + ";".join(reasons)
    return SearchEvidence("observed-thickness-modes", problem.config.master_seed, (review,), (), status)


def _select_stage_a_starts(
    scored: tuple[tuple[float, CandidateStart], ...],
    curves: dict[CandidateStart, np.ndarray],
    expanded: tuple[tuple[CandidateStart, FitCandidate], ...],
) -> tuple[CandidateStart, ...]:
    ranked = select_full_search_candidates(scored, curves, limit=8)
    # A wrong starting material can give a strong observed fringe basin a poor
    # initial cost. Protect that measured geometry until the material is free.
    strongest = tuple(
        item
        for item in expanded
        if item[1].valid and item[0].feature_key in ("expanded-feature-0", "expanded-feature-1", "expanded-feature-2")
    )
    protected = () if not strongest else (min(strongest, key=lambda item: item[1].objective)[0],)
    return _ensure_two_starts((*protected, *ranked))


#
# Run stage a
#
def run_stage_a(
    problem: FitEvaluationContext,
    dataset_id: str | None,
    *,
    coarse_problem: FitEvaluationContext | None = None,
    progress: Callable[[FitProgress], None] | None,
    cancelled: Callable[[], bool] | None,
    task_runner: TaskRunner | None = None,
) -> tuple[tuple[CandidateStart, ...], FitStageSummary, tuple[str, ...]]:
    """Evaluate, screen, and deterministically select coarse Stage-B starts.

    The audit summary retains up to twenty-four feature-diverse IDs, while the
    full-search selector returns the two stable starts required by Stage B.
    Physical rejection, invalid evaluation, and fringe rejection remain distinct
    warning and stop-reason counts.
    """
    coarse = compile_coarse_problem(problem) if coarse_problem is None else coarse_problem
    pool = build_candidate_pool(
        problem.data,
        problem.structure,
        problem.instrument,
        np.random.default_rng(problem.config.master_seed),
        parameter_definitions=problem.parameter_definitions,
    )
    evaluate = _evaluate_stage_a_pool
    if task_runner is not None:
        evaluate = partial(evaluate, task_runner=task_runner)
    evaluated, rejected_count, invalid_count = evaluate(coarse, dataset_id, pool, progress, cancelled)
    reviewed, evidence = review_stage_a(
        problem, evaluated, len(pool) - rejected_count, cancelled, evaluated_problem=coarse
    )
    accepted, screen, screen_accepted_count, expanded = _screen_stage_a(problem, reviewed)
    scored = tuple((candidate.objective, start) for start, candidate in accepted)
    curves = {start: _coarse_log_curve(problem, candidate) for start, candidate in accepted}
    reported = select_coarse_candidates(scored, curves, limit=24)
    selected = _select_stage_a_starts(scored, curves, expanded)
    warnings = _stage_a_warnings(
        tuple(screen.warnings),
        len(reviewed),
        screen_accepted_count,
        rejected_count,
        invalid_count,
    )
    if screen.stop_reason is not None and screen_accepted_count == 0:
        warnings = (*warnings, screen.stop_reason)
    stop_reasons = _stage_a_stop_reasons(
        accepted,
        rejected_count,
        invalid_count,
        len(reviewed) - screen_accepted_count,
    )
    summary = FitStageSummary(
        "A",
        _unique_feature_ids(reported),
        min(cost for cost, _start in scored),
        len(pool) - rejected_count + len(expanded),
        stop_reasons,
        (evidence, _feature_review_evidence(problem, expanded)),
    )
    _emit(
        progress,
        dataset_id,
        "A",
        len(pool) + 1,
        len(pool) + 1,
        summary.best_objective,
        "completed initial full-grid review and screening",
        _best_candidate(tuple(candidate for _start, candidate in accepted)),
        nfev=evidence.grid_review_evaluations + evidence.full_review_evaluations + len(expanded),
    )
    return selected, summary, warnings


#
# Stage b candidate
#
def _stage_b_candidate(
    problem: FitEvaluationContext,
    start: CandidateStart,
    index: int,
    seed: int,
    cancelled: Callable[[], bool] | None,
    progress: Callable[[FitProgress], None] | None = None,
    dataset_id: str | None = None,
    total_launches: int = 1,
    task_runner: TaskRunner | None = None,
) -> FitCandidate:
    values = _complete_values(problem, dict(start.values))
    coarse_problem, full_problem = _stage_problems(problem, "B", values)
    unit = encode_physical_vector(coarse_problem, values)
    evidence: tuple[SearchEvidence, ...]
    solved: GlobalSearchResult | LocalSearchResult
    if unit.size == 0:
        solved = solve_local(full_problem, unit, max_nfev=1, cancelled=cancelled)
        evidence = (optimizer_evidence(f"B-{index}", seed, f"B-{index}", 1, solved, 0),)
    else:
        population = footprint_population(
            coarse_problem,
            problem.data,
            (unit,),
            lambda centers: build_de_population(centers[0], seed=seed, population_size=max(32, 6 * unit.size)),
            (0,),
        )

        #
        # B gen callback
        #
        def _b_gen_callback(xk: np.ndarray, best_obj: float, generation: int, nfev: int) -> None:
            preview = _published_candidate(problem, coarse_problem, xk, f"B-{index}", index, "running", 0)
            _emit(
                progress,
                dataset_id,
                "B",
                index + 1,
                total_launches,
                preview.objective if problem.config.resolution_screen else best_obj,
                f"DE generation (launch {index + 1})",
                preview,
                iteration=generation,
                nfev=nfev,
            )

        solved = solve_global(
            coarse_problem,
            unit,
            population=population,
            seed=seed,
            maxiter=problem.config.budget.short_de_maxiter,
            cancelled=cancelled,
            generation_callback=_b_gen_callback if progress else None,
            task_runner=task_runner,
        )
        reviewed, record = review_single_population(
            full_problem,
            solved,
            f"B-{index}",
            seed,
            len(population) * (problem.config.budget.short_de_maxiter + 1),
            cancelled=cancelled,
        )
        evidence = (record,)
        selected_unit = reviewed[0]
    if not unit.size:
        selected_unit = solved.unit_vector
    _poll(cancelled)
    candidate = _published_candidate(
        problem,
        full_problem,
        selected_unit,
        f"B-{index}",
        index,
        solved.stop_reason,
        solved.nfev,
    )
    _poll(cancelled)
    return replace(candidate, search_evidence=evidence)


#
# Stage b launch evidence
#
def _stage_b_launch_evidence(
    problem: FitEvaluationContext,
    start: CandidateStart,
    optimized: FitCandidate,
    index: int,
) -> tuple[FitCandidate, ...]:
    if start.feature_key != "declared-baseline":
        return (optimized,)
    values = _complete_values(problem, dict(start.values))
    baseline = _published_candidate(
        problem,
        problem,
        encode_physical_vector(problem, values),
        "B-declared-start",
        index,
        "declared_baseline",
        0,
    )
    return baseline, optimized


#
# Stage b geometry indices
#
def _stage_b_geometry_indices(problem: FitEvaluationContext) -> tuple[int, ...]:
    return tuple(
        index
        for index, variable in enumerate(problem.variables)
        if problem.parameter_definitions[variable.parameter_index].category == "structure"
    )


#
# Stage b geometry distance
#
def _stage_b_geometry_distance(
    first: FitCandidate,
    second: FitCandidate,
    indices: tuple[int, ...],
) -> float:
    if not indices:
        return 0.0
    positions = list(indices)
    difference = first.unit_vector[positions] - second.unit_vector[positions]
    return float(np.sqrt(np.mean(difference**2)))


#
# Stage b geometry group
#
def _stage_b_geometry_group(
    problem: FitEvaluationContext,
    candidates: tuple[FitCandidate, ...],
    groups: list[list[int]],
    candidate_index: int,
    geometry_indices: tuple[int, ...],
) -> list[int] | None:
    return next(
        (
            group
            for group in groups
            if _stage_b_geometry_distance(
                candidates[candidate_index],
                candidates[group[0]],
                geometry_indices,
            )
            <= problem.config.confidence.cluster_join_distance
        ),
        None,
    )


#
# Stage b representatives
#
def _stage_b_representatives(
    problem: FitEvaluationContext,
    candidates: tuple[FitCandidate, ...],
    limit: int = 4,
) -> tuple[FitCandidate, ...]:
    """Retain objective-ranked representatives of distinct structure geometry.

    Instrument-only coordinate differences cannot split a group. Published order
    follows original launch order after ranked grouping, and unselectable evidence
    remains visible even though it cannot represent a continuation group.
    """
    expected_shape = (len(problem.variables),)
    if any(candidate.unit_vector.shape != expected_shape for candidate in candidates):
        raise ValueError("Stage-B candidate unit layout does not match problem")
    ranked = sorted(
        rank_candidate_indices(candidates),
        key=lambda index: (
            candidates[index].objective,
            candidates[index].candidate_id,
            index,
        ),
    )
    geometry_indices = _stage_b_geometry_indices(problem)
    groups: list[list[int]] = []
    for index in ranked:
        target = _stage_b_geometry_group(
            problem,
            candidates,
            groups,
            index,
            geometry_indices,
        )
        if target is not None:
            target.append(index)
        elif len(groups) < limit:
            groups.append([index])
    representatives = {group[0] for group in groups}
    unselectable = set(range(len(candidates))) - set(ranked)
    retained = representatives | unselectable
    return tuple(candidate for index, candidate in enumerate(candidates) if index in retained)


#
# Best objective
#
def _best_objective(candidates: tuple[FitCandidate, ...]) -> float:
    winner = best_candidate_index(candidates)
    return float("inf") if winner is None else candidates[winner].objective


def _retain_stage_b_work(
    representatives: tuple[FitCandidate, ...],
    candidates: tuple[FitCandidate, ...],
) -> tuple[FitCandidate, ...]:
    """Geometry deduplication must not discard the work done by merged launches."""
    retained_ids = {candidate.candidate_id for candidate in representatives}
    merged = tuple(candidate for candidate in candidates if candidate.candidate_id not in retained_ids)
    if not merged:
        return representatives
    owner = representatives[0]
    evidence = tuple(
        record
        for candidate in candidates
        if candidate.candidate_id == owner.candidate_id or candidate.candidate_id not in retained_ids
        for record in candidate.search_evidence
    )
    retained = replace(owner, nfev=owner.nfev + sum(candidate.nfev for candidate in merged), search_evidence=evidence)
    return (retained, *representatives[1:])


#
# Run stage b
#
def run_stage_b(
    problem: FitEvaluationContext,
    dataset_id: str | None,
    starts: tuple[CandidateStart, ...],
    seeds: tuple[int, ...],
    *,
    progress: Callable[[FitProgress], None] | None,
    cancelled: Callable[[], bool] | None,
    task_runner: TaskRunner | None = None,
) -> StageOutcome:
    """Run each short DE launch and archive stable geometry representatives.

    A declared launch contributes both baseline and optimizer evidence. Grouping
    occurs only after every launch completes, then archive policy marks active
    representatives without changing publication order.
    """
    candidates: list[FitCandidate] = []
    for index, (start, seed) in enumerate(zip(starts, seeds, strict=True)):
        optimized = _stage_b_candidate(
            problem,
            start,
            index,
            seed,
            cancelled,
            progress=progress,
            dataset_id=dataset_id,
            total_launches=len(starts),
            task_runner=task_runner,
        )
        candidates.extend(_stage_b_launch_evidence(problem, start, optimized, index))
        current = tuple(candidates)
        _emit(
            progress,
            dataset_id,
            "B",
            index + 1,
            len(starts),
            _best_objective(current),
            f"completed short differential evolution {index + 1}",
            _best_candidate(current),
        )
    completed = tuple(candidates)
    representatives = _stage_b_representatives(problem, completed)
    representatives = _retain_stage_b_work(representatives, completed)
    archive = archive_stage_b_candidates(representatives)
    archived_by_id = {candidate.candidate_id: candidate for candidate in archive.active + archive.archived}
    values = tuple(archived_by_id[candidate.candidate_id] for candidate in representatives)
    _parents, counts = _ordered_stage_b_continuation(values, archive)
    return StageOutcome(
        values,
        _summary("B", values),
        perturbation_counts=counts,
    )


#
# Local stage candidate
#
def _local_stage_candidate(
    problem: FitEvaluationContext,
    stage_problem: FitEvaluationContext,
    start: np.ndarray,
    candidate_id: str,
    seed_index: int,
    cancelled: Callable[[], bool] | None,
    iteration_callback: Callable[[np.ndarray, int, int, float | None], None] | None = None,
    *,
    origin: str,
    seed: int,
    round_index: int,
) -> FitCandidate:
    maximum = max(
        problem.config.budget.local_min_nfev,
        problem.config.budget.local_nfev_per_parameter * (start.size + 1),
    )
    solved = solve_local(
        stage_problem,
        start,
        max_nfev=maximum,
        cancelled=cancelled,
        iteration_callback=iteration_callback,
    )
    _poll(cancelled)
    candidate = _published_candidate(
        problem,
        stage_problem,
        solved.unit_vector,
        candidate_id,
        seed_index,
        solved.stop_reason,
        solved.nfev,
    )
    _poll(cancelled)
    evidence = optimizer_evidence(origin, seed, candidate_id, maximum, solved, round_index)
    return replace(candidate, search_evidence=(evidence,))


def _local_preview(
    problem: FitEvaluationContext,
    stage_problem: FitEvaluationContext,
    candidate_id: str,
    seed_index: int,
    progress: Progress,
    dataset_id: str | None,
    stage: str,
    position: int,
    total: int,
    message: str,
) -> Callable[[np.ndarray, int, int, float | None], None] | None:
    """Build a bounded progress snapshot while the solver owns its unit vector."""
    if progress is None:
        return None

    def preview(unit: np.ndarray, iteration: int, nfev: int, step: float | None) -> None:
        current = _published_candidate(problem, stage_problem, unit, candidate_id, seed_index, "running", 0)
        _emit(
            progress,
            dataset_id,
            stage,
            position,
            total,
            current.objective,
            message,
            current,
            iteration=iteration,
            nfev=nfev,
            step_size=step,
        )

    return preview


def run_local_stage(
    problem: FitEvaluationContext,
    dataset_id: str | None,
    stage: str,
    parents: tuple[FitCandidate, ...],
    *,
    perturbation_counts: tuple[int, ...] | None = None,
    progress: Callable[[FitProgress], None] | None,
    cancelled: Callable[[], bool] | None,
    task_runner: TaskRunner | None = None,
) -> StageOutcome:
    """Refine every lineage once, then allocate the bounded pool by full cost.

    Each subsequent round visits a lineage at most once. Independent lineages
    may run concurrently within a round; the next round waits for every result
    and ranks their complete objectives rather than worker completion order.
    """
    counts = (0,) * len(parents) if perturbation_counts is None else tuple(perturbation_counts)
    if len(counts) != len(parents):
        raise ValueError("local perturbation counts must align with parent clusters")
    setups = local_stage_setups(problem, stage, parents, counts)
    total = len(parents) + min(sum(counts), sum(len(setup.starts) - 1 for setup in setups))
    groups: list[list[FitCandidate]] = [[] for _parent in parents]
    candidates: list[FitCandidate] = []
    completed = 0
    message = {
        "C": "full-resolution density refinement",
        "D": "full-resolution roughness/instrument refinement",
    }.get(stage, f"completed local stage {stage}")

    def refine(index: int, stop: Cancellation, report: Progress) -> FitCandidate:
        setup = setups[index]
        round_index = len(groups[index])
        candidate_id = f"{stage}-{index}-{round_index}"
        callback = _local_preview(
            problem, setup.problem, candidate_id, index, report, dataset_id, stage, completed + 1, total, message
        )
        return _local_stage_candidate(
            problem,
            setup.problem,
            setup.starts[round_index],
            candidate_id,
            index,
            stop,
            callback,
            origin=f"{stage}-{index}",
            seed=setup.seed,
            round_index=round_index,
        )

    selected = tuple(range(len(parents)))
    while selected:
        solved = run_local_tasks(selected, refine, task_runner, cancelled, progress)
        for index, candidate in zip(selected, solved, strict=True):
            groups[index].append(candidate)
            candidates.append(candidate)
            completed += 1
            current = tuple(candidates)
            _emit(
                progress,
                dataset_id,
                stage,
                completed,
                total,
                _best_objective(current),
                message,
                _best_candidate(current),
            )
        selected = next_local_round(stage, setups, groups, total - completed)
    values = tuple(candidates)
    retained = tuple(max(0, len(group) - 1) for group in groups)
    return StageOutcome(values, _summary(stage, values), perturbation_counts=retained)


#
# Stage b continuation
#
def stage_b_continuation(
    candidates: tuple[FitCandidate, ...],
    perturbation_counts: tuple[int, ...] = (),
) -> tuple[tuple[FitCandidate, ...], tuple[int, ...]]:
    """Recover active Stage-B parents and their reclaimed local budgets.

    Fresh outcome counts follow publication order. Resume reconstructs that
    same order, keeping each count and index-derived seed on its original parent
    even when the archive's full-cost ranking differs from publication order.
    """
    active = _active_stage_b_candidates(candidates)
    if perturbation_counts:
        if len(active) != len(perturbation_counts):
            raise ValueError("Stage-B perturbation counts do not match active candidates")
        return active, perturbation_counts
    return _archive_stage_b_candidates(candidates)


def _active_stage_b_candidates(candidates: tuple[FitCandidate, ...]) -> tuple[FitCandidate, ...]:
    return tuple(candidate for candidate in candidates if rank_candidate_indices((candidate,)))


def _archive_stage_b_candidates(
    candidates: tuple[FitCandidate, ...],
) -> tuple[tuple[FitCandidate, ...], tuple[int, ...]]:
    archive = archive_stage_b_candidates(candidates)
    return _ordered_stage_b_continuation(candidates, archive)


def _ordered_stage_b_continuation(
    candidates: tuple[FitCandidate, ...],
    archive: StageBArchive,
) -> tuple[tuple[FitCandidate, ...], tuple[int, ...]]:
    counts = {
        candidate.candidate_id: count
        for candidate, count in zip(archive.active, archive.perturbation_counts, strict=True)
    }
    active = tuple(candidate for candidate in candidates if candidate.candidate_id in counts)
    return active, tuple(counts[candidate.candidate_id] for candidate in active)


#
# Local stage continuation
#
def local_stage_continuation(
    candidates: tuple[FitCandidate, ...],
    perturbation_counts: tuple[int, ...] = (),
) -> tuple[tuple[FitCandidate, ...], tuple[int, ...]]:
    """Select one stable representative and retained budget per lineage.

    Group insertion order preserves parent order. A supplied resumed budget is
    accepted only when every lineage has one corresponding count.
    """
    grouped: dict[str, list[FitCandidate]] = {}
    for candidate in candidates:
        grouped.setdefault(candidate.candidate_id.split("-")[1], []).append(candidate)
    parents: list[FitCandidate] = []
    counts: list[int] = []
    for group in grouped.values():
        values = tuple(group)
        winner = best_candidate_index(values)
        parents.append(values[0 if winner is None else winner])
        counts.append(max(0, len(values) - 1))
    retained = tuple(perturbation_counts) if perturbation_counts else tuple(counts)
    if len(retained) != len(parents):
        raise ValueError("local perturbation counts do not match candidate lineages")
    return tuple(parents), retained


#
# Stage e setup
#
def _stage_e_setup(problem: FitEvaluationContext, parents: tuple[FitCandidate, ...]) -> _StageESetup:
    """Build Stage-E coarse centers and complete full-data incumbent starts.

    Only selectable parents participate. The declared initial vector is appended
    when no incumbent already represents it within the frozen unit tolerance.
    Population size scales deterministically with the coarse free dimension.
    """
    ranked = rank_candidate_indices(parents)
    if not ranked:
        raise ValueError("stage E has no selectable parent candidate")
    selected = tuple(parents[index] for index in ranked)
    values = _candidate_values(selected[0])
    coarse_problem, full_problem = _stage_problems(problem, "E", values)
    centers = tuple(encode_physical_vector(coarse_problem, _candidate_values(candidate)) for candidate in selected)
    incumbents = [encode_physical_vector(full_problem, _candidate_values(candidate)) for candidate in selected]
    declared = encode_physical_vector(
        full_problem,
        {definition.name: definition.initial for definition in problem.parameter_definitions},
    )
    if not any(np.allclose(item, declared, rtol=0.0, atol=1e-14) for item in incumbents):
        incumbents.append(declared)
    return _StageESetup(
        coarse_problem,
        full_problem,
        centers,
        tuple(incumbents),
        max(64, 8 * len(coarse_problem.variables)),
        thickness_feature_starts(
            full_problem, {definition.name: definition.initial for definition in problem.parameter_definitions}
        ),
    )


#
# Incumbent starts
#
def _incumbent_starts(
    setup: _StageESetup,
    seed_index: int,
    child_seed: int,
    elite: np.ndarray | None,
) -> tuple[np.ndarray, ...]:
    """Return exact first-seed incumbents or later seeded perturbations.

    Later seeds include a materially improved elite when available. Each source
    incumbent receives its own derived perturbation stream. Only the extra elite
    proposal contracts in sensitive residual coordinates; a rounded exact copy
    cannot supply an independent challenge and is omitted.
    """
    if seed_index == 0:
        return setup.full_incumbents + setup.feature_starts
    incumbents = setup.full_incumbents + (() if elite is None else (elite,))
    starts: list[np.ndarray] = []
    for index, incumbent in enumerate(incumbents):
        seed = int(
            np.random.SeedSequence([child_seed, ord("I"), index]).generate_state(
                1,
                dtype=np.uint64,
            )[0]
        )
        starts.extend(bounded_perturbations(incumbent, 1, seed=seed, sigma=0.002))
    if elite is not None and elite.size:
        _residual, jacobian = least_squares_system(setup.full_problem, elite)
        starts[-1] = sensitivity_scaled_start(elite, starts[-1], jacobian)
        if np.array_equal(starts[-1], elite):
            starts.pop()
    return tuple(starts)


#
# Stage e local candidate
#
def _stage_e_local_candidate(
    problem: FitEvaluationContext,
    setup: _StageESetup,
    start: np.ndarray,
    candidate_id: str,
    seed_index: int,
    cancelled: Callable[[], bool] | None,
    iteration_callback: Callable[[np.ndarray, int, int, float | None], None] | None = None,
    *,
    source_seed: int,
    round_index: int,
) -> FitCandidate:
    return _local_stage_candidate(
        problem,
        setup.full_problem,
        start,
        candidate_id,
        seed_index,
        cancelled,
        iteration_callback,
        origin=f"E-{seed_index}",
        seed=source_seed,
        round_index=round_index,
    )


#
# Run stage e locals
#
def _reused_stage_e_candidate(
    candidate: FitCandidate, candidate_id: str, seed_index: int, source_seed: int
) -> FitCandidate:
    reason = f"reused_exact_start:{candidate.candidate_id}"
    evidence = SearchEvidence(f"E-{seed_index}", source_seed, (), (), reason)
    return replace(candidate, candidate_id=candidate_id, seed_index=seed_index, nfev=0, search_evidence=(evidence,))


def _run_stage_e_locals(
    problem: FitEvaluationContext,
    setup: _StageESetup,
    starts: tuple[np.ndarray, ...],
    seed_index: int,
    kind: str,
    cancelled: Callable[[], bool] | None,
    task_runner: TaskRunner | None,
    progress: Callable[[FitProgress], None] | None = None,
    dataset_id: str | None = None,
    total_seeds: int = 1,
    *,
    source_seed: int,
) -> list[FitCandidate]:
    # Result positions retain start order so winner selection and nfev totals
    # are independent of worker completion timing.
    _poll(cancelled)
    keys = tuple(start.tobytes() for start in starts)
    missing: dict[bytes, int] = {}
    for index, key in enumerate(keys):
        if key not in setup.local_candidates:
            missing.setdefault(key, index)

    def refine(index: int, stop: Cancellation, report: Progress) -> FitCandidate:
        candidate_id = f"E-{seed_index}-{kind}-{index}"
        callback = _local_preview(
            problem,
            setup.full_problem,
            candidate_id,
            seed_index,
            report,
            dataset_id,
            "E",
            seed_index + 1,
            total_seeds,
            f"local refinement (seed {seed_index + 1})",
        )
        return _stage_e_local_candidate(
            problem,
            setup,
            starts[index],
            candidate_id,
            seed_index,
            stop,
            callback,
            source_seed=source_seed,
            round_index=1 if kind == "local" else 2,
        )

    solved = run_local_tasks(missing.values(), refine, task_runner, cancelled, progress)
    _poll(cancelled)
    # Commit only a complete batch. The cache belongs to this immutable full
    # problem and uses exact bytes, never approximate basin/parameter equality.
    setup.local_candidates.update(zip(missing, solved, strict=True))
    result: list[FitCandidate] = []
    for index, key in enumerate(keys):
        candidate = setup.local_candidates[key]
        candidate_id = f"E-{seed_index}-{kind}-{index}"
        if candidate.candidate_id != candidate_id:
            candidate = _reused_stage_e_candidate(candidate, candidate_id, seed_index, source_seed)
        result.append(candidate)
    return result


#
# Stage e seed
#
def _stage_e_restart_starts(
    problem: FitEvaluationContext, setup: _StageESetup, winner: FitCandidate, seed: int
) -> tuple[np.ndarray, ...]:
    values = _candidate_values(winner)
    starts = bounded_perturbations(encode_physical_vector(setup.full_problem, values), 2, seed=seed)
    declared = {item.name: item.initial for item in problem.parameter_definitions}
    interface = native_interface_start(setup.full_problem, values, declared)
    first, second = starts
    if winner.seed_index == 0 and setup.feature_starts:
        low = first_bin_start(setup.full_problem, declared)
        if low is not None and low.tobytes() not in setup.local_candidates:
            first = low
    return first, second if interface is None else interface


def _stage_e_seed(
    problem: FitEvaluationContext,
    setup: _StageESetup,
    seed_index: int,
    child_seed: int,
    elite: np.ndarray | None,
    cancelled: Callable[[], bool] | None,
    task_runner: TaskRunner | None,
    progress: Callable[[FitProgress], None] | None = None,
    dataset_id: str | None = None,
    total_seeds: int = 1,
) -> FitCandidate:
    """Run one complete Stage-E global, local, and restart path.

    Four ranked DE population members join incumbent starts. If no local attempt
    is selectable, the DE result is published as the fallback. Two deterministic
    perturbation restarts then challenge the current winner, and the final public
    candidate aggregates all work under the seed's stable ``E-N`` identity.
    """
    if not setup.coarse_problem.variables:
        return _stage_e_local_candidate(
            problem,
            setup,
            setup.full_incumbents[0],
            f"E-{seed_index}",
            seed_index,
            cancelled,
            source_seed=child_seed,
            round_index=0,
        )
    population = footprint_population(
        setup.coarse_problem,
        problem.data,
        setup.centers,
        lambda centers: build_stage_e_population(
            centers,
            seed=child_seed,
            population_size=setup.population_size,
            perturbations_per_center=2,
        ),
        tuple(3 * index for index in range(len(setup.centers))),
    )

    #
    # E gen callback
    #
    def _e_gen_callback(xk: np.ndarray, best_obj: float, generation: int, nfev: int) -> None:
        preview = _published_candidate(
            problem,
            setup.coarse_problem,
            xk,
            f"E-{seed_index}",
            seed_index,
            "running",
            0,
        )
        _emit(
            progress,
            dataset_id,
            "E",
            seed_index + 1,
            total_seeds,
            preview.objective if problem.config.resolution_screen else best_obj,
            f"DE generation (seed {seed_index + 1})",
            preview,
            iteration=generation,
            nfev=nfev,
        )

    solved = solve_global(
        setup.coarse_problem,
        setup.centers[0],
        population=population,
        seed=child_seed,
        maxiter=problem.config.budget.full_de_maxiter,
        cancelled=cancelled,
        generation_callback=_e_gen_callback if progress else None,
        task_runner=task_runner,
    )
    population_starts, evidence = review_single_population(
        setup.full_problem,
        solved,
        f"E-{seed_index}",
        child_seed,
        len(population) * (problem.config.budget.full_de_maxiter + 1),
        cancelled=cancelled,
    )
    starts = _incumbent_starts(setup, seed_index, child_seed, elite)
    starts += population_starts[:4]
    attempts = _run_stage_e_locals(
        problem,
        setup,
        starts,
        seed_index,
        "local",
        cancelled,
        task_runner,
        progress=progress,
        dataset_id=dataset_id,
        total_seeds=total_seeds,
        source_seed=child_seed,
    )
    winner_index = best_candidate_index(tuple(attempts))
    if winner_index is None:
        fallback = _published_candidate(
            problem,
            setup.full_problem,
            solved.unit_vector,
            f"E-{seed_index}-de-fallback",
            seed_index,
            solved.stop_reason,
            solved.nfev,
        )
    else:
        fallback = attempts[winner_index]
    restart_seed = int(
        np.random.SeedSequence([child_seed, ord("R")]).generate_state(
            1,
            dtype=np.uint64,
        )[0]
    )
    restart_starts = _stage_e_restart_starts(problem, setup, fallback, restart_seed)
    attempts.extend(
        _run_stage_e_locals(
            problem,
            setup,
            restart_starts,
            seed_index,
            "restart",
            cancelled,
            task_runner,
            progress=progress,
            dataset_id=dataset_id,
            total_seeds=total_seeds,
            source_seed=restart_seed,
        )
    )
    winner = best_candidate_index(tuple(attempts))
    selected = fallback if winner is None else attempts[winner]
    return replace(
        selected,
        candidate_id=f"E-{seed_index}",
        seed_index=seed_index,
        # Count the elite's extra analytic system evaluation even when its
        # contracted proposal rounds to the center or hits the local cache.
        nfev=solved.nfev + sum(candidate.nfev for candidate in attempts) + int(seed_index > 0 and elite is not None),
        search_evidence=(evidence, *(record for candidate in attempts for record in candidate.search_evidence)),
    )


#
# Run stage e
#
def run_stage_e(
    problem: FitEvaluationContext,
    dataset_id: str | None,
    parents: tuple[FitCandidate, ...],
    seeds: tuple[int, ...],
    *,
    progress: Callable[[FitProgress], None] | None,
    cancelled: Callable[[], bool] | None,
    task_runner: TaskRunner | None = None,
) -> StageOutcome:
    """Run final named seeds and carry only materially improved elite state.

    The first selectable result is compared with the best full-data parent.
    One public candidate is emitted per seed. Progress follows successful seed
    completion, and the outcome summary preserves seed order regardless of which
    candidate becomes the current best.
    """
    # Seed paths stay sequential because the next seed may consume the prior
    # elite; only local attempts within one path are independent.
    setup = _stage_e_setup(problem, parents)
    candidates: list[FitCandidate] = []
    incumbent = parents[rank_candidate_indices(parents)[0]]
    elite: np.ndarray | None = None
    for index, seed in enumerate(seeds):
        _poll(cancelled)
        candidate = _stage_e_seed(
            problem,
            setup,
            index,
            seed,
            elite,
            cancelled,
            task_runner,
            progress=progress,
            dataset_id=dataset_id,
            total_seeds=len(seeds),
        )
        candidates.append(candidate)
        winner = best_candidate_index(tuple(candidates))
        best = None if winner is None else candidates[winner]
        if best is not None and best is not incumbent:
            if materially_improves(problem, incumbent, best):
                elite = encode_physical_vector(
                    setup.full_problem,
                    _candidate_values(best),
                )
            incumbent = best
        objective = float("inf") if best is None else best.objective
        _emit(
            progress,
            dataset_id,
            "E",
            index + 1,
            len(seeds),
            objective,
            f"completed final seed {index + 1}",
            best,
        )
    values = tuple(candidates)
    return StageOutcome(values, _summary("E", values))
