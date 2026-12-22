"""Progressive candidate review over frozen single or joint numerical contexts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, fields, replace

import numpy as np

from xrr_fitter.evaluation import values_by_name
from xrr_fitter.fit.adaptive_grid import grid_levels, initial_grid_points, review_candidate_indices, should_promote
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.feature_grid import feature_grid_indices
from xrr_fitter.fit.global_search import GlobalSearchResult, downsample_prepared_data
from xrr_fitter.fit.joint_constraint_compilation import definitions_by_reference
from xrr_fitter.fit.joint_problem import JointFitProblem
from xrr_fitter.fit.local_search import SearchCancelled
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.resolution_screen import distinct_indices, expanded_indices, review_reason, stage_a_counts
from xrr_fitter.model.data import PreparedData
from xrr_fitter.model.fit_intent import GRID_GH
from xrr_fitter.model.fitting import FitEvaluationContext, GridReview, SearchAllocation, SearchEvidence


def _same_context(left, right) -> bool:
    """Compare the entire compiled layout, not just its checkpoint identity.

    Stage compilation owns fresh array copies; a joint grid also owns a new
    outer problem. Neither the row count nor a shared layout fingerprint binds
    the observations, integration mass and member projections used by a score.
    """
    if left is right:
        return True
    if type(left) is not type(right):
        return False
    if isinstance(left, np.ndarray):
        return (left.dtype, left.shape, left.tobytes()) == (right.dtype, right.shape, right.tobytes())
    if isinstance(left, (FitEvaluationContext, JointFitProblem, PreparedData)):
        return all(_same_context(getattr(left, f.name), getattr(right, f.name)) for f in fields(left))
    if isinstance(left, tuple):
        return len(left) == len(right) and all(_same_context(a, b) for a, b in zip(left, right, strict=True))
    return left == right


def _reuse_reason(contexts, source) -> str:
    target = contexts[-1]
    members = target.problems if isinstance(target, JointFitProblem) else (target,)
    if len(contexts) != 1 or any(p.objective_point_count != np.count_nonzero(p.data.fit_mask) for p in members):
        return "coarse_grid"
    if source is None:
        return "missing_source"
    if not _same_context(target, source):
        return "context_mismatch"
    if any((p.config.objective_name, p.config.objective_version) != ("xrr_noise_model", "2") for p in members):
        return "unsupported_objective"
    return "verified_exact"


def _unit_matrix(units, width: int | None = None) -> np.ndarray:
    rows = np.asarray(units, dtype=float)
    if rows.ndim != 2 or not len(rows) or (width is not None and rows.shape[1] != width):
        raise ValueError("invalid population layout for compiled unit vectors")
    if not np.all((rows >= 0.0) & (rows <= 1.0)):
        raise ValueError("invalid unit vector")
    return rows


def verified_cost_map(units, costs, *, equivalent: bool) -> dict[tuple[float, ...], float]:
    """Build an exact-key, review-local cache only after proving equivalence."""
    if not equivalent:
        return {}
    rows = _unit_matrix(units)
    values = np.asarray(costs, dtype=float)
    if values.shape != (len(rows),):
        raise ValueError("population energies must align with population rows")
    if np.any(np.isnan(values)) or np.any(values < 0.0):
        raise ValueError("invalid objective")
    result = {}
    for row, value in zip(rows, values, strict=True):
        if value == np.inf:
            continue
        key = tuple(row)
        if key in result and result[key] != value:
            raise ValueError("conflicting objective for the same vector")
        result[key] = float(value)
    return result


def compile_grid_problem(problem: FitEvaluationContext, max_points: int) -> FitEvaluationContext:
    """Subset observations while preserving full-data priors, regions, and mass."""
    indices = feature_grid_indices(problem.data, max_points)
    if len(indices) == np.count_nonzero(problem.data.fit_mask):
        return problem
    data = downsample_prepared_data(problem.data, indices)
    mass = problem.sampling_multipliers[indices].copy()
    selected = data.fit_mask
    mass[selected] *= np.sum(problem.sampling_multipliers[problem.data.fit_mask]) / np.sum(mass[selected])
    return replace(
        problem,
        data=data,
        region_labels=problem.region_labels[indices],
        weights=problem.weights[indices],
        sampling_multipliers=mass,
    )


def single_grid_contexts(problem: FitEvaluationContext) -> tuple[FitEvaluationContext, ...]:
    minimum = initial_grid_points(problem.data)
    return tuple(
        compile_grid_problem(problem, level)
        for level in grid_levels(int(np.count_nonzero(problem.data.fit_mask)))
        if level >= minimum
    )


def joint_grid_contexts(problem: object) -> tuple[object, ...]:
    """Build aligned joint contexts without inventing rows for short members."""
    local_contexts = tuple(single_grid_contexts(member) for member in problem.problems)
    level_count = max(len(contexts) for contexts in local_contexts)
    result = []
    for level in range(level_count):
        members = tuple(contexts[min(level, len(contexts) - 1)] for contexts in local_contexts)
        result.append(replace(problem, problems=members))
    return tuple(result)


@dataclass(frozen=True, slots=True)
class ReviewedPopulation:
    indices: tuple[int, ...]
    objectives: np.ndarray
    reviews: tuple[GridReview, ...]

    def __post_init__(self) -> None:
        values = np.array(self.objectives, dtype=float, copy=True)
        values.setflags(write=False)
        object.__setattr__(self, "objectives", values)


def _declared_baseline_indices(evaluated) -> tuple[int, ...]:
    return tuple(
        index for index, (start, _candidate) in enumerate(evaluated) if start.feature_key == "declared-baseline"
    )


def _complete_snapshot(problem, candidate) -> bool:
    """Bind a published curve to the decoded vector, including locked values."""
    if not candidate.valid or candidate.expanded_stack is None or candidate.noise_model != problem.config.noise_model:
        return False
    if candidate.qz_a_inv.shape != problem.data.qz_a_inv.shape or not candidate.sld_depth_a.size:
        return False
    arrays = (candidate.qz_a_inv, candidate.model_normalized, candidate.residuals, candidate.weighted_residuals)
    if not all(np.all(np.isfinite(array)) for array in arrays):
        return False
    values = values_by_name(problem, candidate.unit_vector)
    expected = tuple((p.name, values[p.name], p.lower, p.upper) for p in problem.parameter_definitions)
    return expected == tuple((p.name, p.value, p.lower, p.upper) for p in candidate.parameters)


def _stage_a_cache(contexts, source, evaluated, units, costs, cancelled):
    reason = _reuse_reason(contexts, source)
    if reason != "verified_exact":
        return {}, {}, reason
    # Stage A evaluates the full source curve. fit_only additionally masks
    # excluded rows before physics, so both snapshots agree only when every
    # row is fitted. Objective equality alone cannot establish curve equality.
    if not np.all(source.data.fit_mask):
        return {}, {}, "fit_only_mask"
    verified = verified_cost_map(units, costs, equivalent=True)
    snapshots = {}
    for _start, candidate in evaluated:
        _poll(cancelled)
        if _complete_snapshot(source, candidate):
            snapshots[tuple(candidate.unit_vector)] = candidate
    if len(snapshots) != len(verified):
        reason = "incomplete_candidate"
    return snapshots, {key: verified[key] for key in snapshots}, reason


def _reviewed_candidate(problem, original, snapshots, full_evaluations):
    # Distinct starts may compile to one unit vector. Share its physical
    # result, never its identity in the selection or publication order.
    key = tuple(original.unit_vector)
    if key in snapshots:
        return replace(
            snapshots[key], candidate_id=original.candidate_id, seed_index=-1, stop_reason="full_grid_reviewed", nfev=1
        )
    return candidate_from_evaluation(
        problem, original.unit_vector, full_evaluations[key], original.candidate_id, -1, "full_grid_reviewed", 1
    )


def review_stage_a(problem, evaluated, initial_evaluations, cancelled, *, evaluated_problem=None):
    if not evaluated:
        raise ValueError("stage A produced no valid fitting candidates")
    contexts = single_grid_contexts(problem)
    full_evaluations = {}

    def evaluate(level, unit):
        observed = evaluate_vector(contexts[level], unit, fit_only=True)
        if level == len(contexts) - 1:
            full_evaluations[tuple(unit)] = observed
        return observed.objective

    units = _unit_matrix([candidate.unit_vector for _start, candidate in evaluated], len(problem.variables))
    costs = np.asarray([candidate.objective for _start, candidate in evaluated])
    counts = stage_a_counts(evaluated)
    if counts[GRID_GH]:
        snapshots, verified, reason = {}, {}, "screened"
    else:
        snapshots, verified, reason = _stage_a_cache(contexts, evaluated_problem, evaluated, units, costs, cancelled)
    geometry = [
        index
        for index, coordinate in enumerate(problem.variables)
        if problem.parameter_definitions[coordinate.parameter_index].category == "structure"
    ]
    reviewed = review_on_grids(
        units,
        costs,
        tuple(candidate.candidate_id for _start, candidate in evaluated),
        tuple((int(np.count_nonzero(context.data.fit_mask)),) for context in contexts),
        evaluate,
        initial_evaluations=initial_evaluations,
        geometry=units[:, list(geometry)],
        cancelled=cancelled,
        mandatory_indices=_declared_baseline_indices(evaluated),
        verified_costs=verified,
        reuse_reason=review_reason(counts, reason),
        screened=bool(counts[GRID_GH]),
    )
    candidates = tuple(
        (
            evaluated[index][0],
            _reviewed_candidate(problem, evaluated[index][1], snapshots, full_evaluations),
        )
        for index in reviewed.indices
    )
    evidence = SearchEvidence(
        "initial-candidate-pool", problem.config.master_seed, reviewed.reviews, (), "full_grid_reviewed"
    )
    return candidates, evidence


def _poll(cancelled: Callable[[], bool] | None) -> None:
    if cancelled is not None and cancelled():
        raise SearchCancelled("search cancelled")


def _cached_full_cost(
    index: int,
    units: np.ndarray,
    complete: dict[tuple[float, ...], float],
    full_costs: dict[int, float],
    evaluate: Callable[[int, np.ndarray], float],
    full_index: int,
    cancelled: Callable[[], bool] | None,
) -> float:
    _poll(cancelled)
    key = tuple(units[index])
    if key not in complete:
        complete[key] = float(evaluate(full_index, units[index]))
    full_costs[index] = complete[key]
    return complete[key]


def _grid_level(
    level: int,
    full_index: int,
    units: np.ndarray,
    coordinates: np.ndarray,
    costs: np.ndarray,
    candidate_ids: tuple[str, ...],
    initial_evaluations: int,
    evaluate: Callable[[int, np.ndarray], float],
    cancelled: Callable[[], bool] | None,
) -> tuple[np.ndarray, tuple[int, ...], int]:
    grid_count = initial_evaluations if level == 0 else 0
    if level == full_index:
        return costs, tuple(range(len(units))), grid_count
    if level:
        costs = np.asarray([_review_cost(evaluate, level, row, cancelled) for row in units])
        grid_count = len(units)
    selected = review_candidate_indices(coordinates, costs, candidate_ids)
    return costs, selected, grid_count


def _grid_review(
    points: tuple[int, ...],
    selected: tuple[int, ...],
    costs: np.ndarray,
    checked: np.ndarray,
    promoted: bool,
    grid_count: int,
    full_count: int,
    candidate_ids: tuple[str, ...],
    full_reuses: int,
    reuse_reason: str | None,
) -> GridReview:
    return GridReview(
        points,
        tuple(candidate_ids[index] for index in selected),
        tuple(float(value) for value in costs),
        tuple(float(value) for value in checked),
        promoted,
        grid_count,
        full_count,
        full_reuses,
        reuse_reason,
    )


def _validated_mandatory_indices(values, candidate_count: int) -> tuple[int, ...]:
    indices = tuple(values)
    valid = all(
        isinstance(index, (int, np.integer))
        and not isinstance(index, (bool, np.bool_))
        and 0 <= index < candidate_count
        for index in indices
    )
    if not valid or len(set(indices)) != len(indices):
        raise ValueError("mandatory review indices must be unique candidate indices")
    return tuple(int(index) for index in indices)


def _initial_costs(full_index, verified_costs, screened):
    # Only a full-resolution first level can supply verified scores. Later
    # levels share the original, lazily populated review cache.
    if screened or full_index or verified_costs is None:
        return {}
    return dict(verified_costs)


def review_on_grids(
    unit_vectors: np.ndarray,
    objectives: np.ndarray,
    candidate_ids: tuple[str, ...],
    grid_points: tuple[tuple[int, ...], ...],
    evaluate: Callable[[int, np.ndarray], float],
    *,
    initial_evaluations: int = 0,
    geometry: np.ndarray | None = None,
    cancelled: Callable[[], bool] | None = None,
    mandatory_indices: tuple[int, ...] = (),
    verified_costs: dict[tuple[float, ...], float] | None = None,
    reuse_reason: str | None = None,
    screened: bool = False,
) -> ReviewedPopulation:
    """Review before elimination; retain every reviewed full-cost winner."""
    units = _unit_matrix(unit_vectors)
    coordinates = units if geometry is None else np.asarray(geometry, dtype=float)
    costs = np.array(objectives, dtype=float, copy=True)
    review_candidate_indices(coordinates, costs, candidate_ids)
    mandatory = _validated_mandatory_indices(mandatory_indices, len(units))
    if not grid_points:
        raise ValueError("review requires at least one numerical grid")
    full_index = len(grid_points) - 1
    if screened:
        mandatory = expanded_indices(units, costs, candidate_ids, mandatory)
    complete = _initial_costs(full_index, verified_costs, screened)
    reuses = len(complete)
    full_costs: dict[int, float] = {}
    reviews = []

    for level, points in enumerate(grid_points):
        _poll(cancelled)
        before = len(complete)
        costs, selected, grid_count = _grid_level(
            level,
            full_index,
            units,
            coordinates,
            costs,
            candidate_ids,
            initial_evaluations,
            evaluate,
            cancelled,
        )
        selected = tuple(dict.fromkeys((*selected, *mandatory)))
        checked = np.asarray(
            [
                _cached_full_cost(index, units, complete, full_costs, evaluate, full_index, cancelled)
                for index in selected
            ]
        )
        original = checked if level == full_index else costs[list(selected)]
        promote = level < full_index and should_promote(original, checked)
        reviews.append(
            _grid_review(
                points,
                selected,
                original,
                checked,
                promote,
                grid_count,
                len(complete) - before,
                candidate_ids,
                reuses,
                reuse_reason,
            )
        )
        if not promote:
            break
    _poll(cancelled)
    ranked = tuple(sorted(full_costs, key=lambda index: (full_costs[index], candidate_ids[index])))
    return ReviewedPopulation(ranked, np.asarray([full_costs[index] for index in ranked]), tuple(reviews))


def _review_cost(evaluate, level: int, unit: np.ndarray, cancelled) -> float:
    _poll(cancelled)
    return float(evaluate(level, unit))


def _review_de(contexts, solved, population, origin, grid_points, geometry, evaluate, cancelled):
    """Use only the aligned final population; the optimizer trace spans generations."""
    _poll(cancelled)
    energies = getattr(solved, "population_energies", None)
    reason = _reuse_reason(contexts, getattr(solved, "evaluated_problem", None))
    initial_count = 0
    if energies is None:
        reason = "missing_energies"
        if len(contexts) > 1:
            energies = [_review_cost(evaluate, 0, row, cancelled) for row in population]
            initial_count = len(population)
        else:
            # No coarse selection is needed; full review resolves every row.
            energies = np.full(len(population), np.inf)
    counts = dict(getattr(solved, "screen_counts", ()))
    if counts.get(GRID_GH):
        reason = "screened"
    costs = verified_cost_map(population, energies, equivalent=reason == "verified_exact")
    if reason == "verified_exact" and np.any(np.isposinf(energies)):
        reason = "invalid_energy"
    return review_on_grids(
        population,
        energies,
        tuple(f"{origin}-population-{index:04d}" for index in range(len(population))),
        grid_points,
        evaluate,
        initial_evaluations=initial_count,
        geometry=geometry,
        cancelled=cancelled,
        verified_costs=costs,
        reuse_reason=review_reason(counts, reason),
        screened=bool(counts.get(GRID_GH)),
    )


def review_single_population(
    problem: FitEvaluationContext,
    solved: GlobalSearchResult,
    origin: str,
    seed: int,
    max_nfev: int,
    *,
    cancelled: Callable[[], bool] | None = None,
) -> tuple[tuple[np.ndarray, ...], SearchEvidence]:
    """Rank the final DE population by full objective before local refinement."""
    contexts = single_grid_contexts(problem)
    population = _unit_matrix(solved.population, len(problem.variables))
    geometry = [
        index
        for index, coordinate in enumerate(problem.variables)
        if problem.parameter_definitions[coordinate.parameter_index].category == "structure"
    ]

    def evaluate(level, row):
        return evaluate_vector(contexts[level], row, fit_only=True).objective

    reviewed = _review_de(
        contexts,
        solved,
        population,
        origin,
        tuple((int(np.count_nonzero(context.data.fit_mask)),) for context in contexts),
        population[:, geometry],
        evaluate,
        cancelled,
    )
    allocation = SearchAllocation(origin, origin, 0, max_nfev, solved.nfev)
    evidence = SearchEvidence(origin, seed, reviewed.reviews, (allocation,), solved.stop_reason)
    ranked = reviewed.indices
    if dict(getattr(solved, "screen_counts", ())).get(GRID_GH):
        # Duplicate identities remain in the evidence but cannot consume local slots.
        ranked = distinct_indices(population, ranked)
    return tuple(np.array(population[index], copy=True) for index in ranked), evidence


def _joint_structure_axes(problem) -> list[int]:
    definitions = definitions_by_reference(problem.dataset_ids, problem.problems)
    return [
        index
        for index, variable in enumerate(problem.global_variables)
        if any(definitions[member].category == "structure" for member in variable.members)
    ]


def review_joint_population(problem, solved, origin: str, seed: int, max_nfev: int, *, cancelled=None):
    """Rank a joint DE population on aligned progressively denser grids."""
    population = _unit_matrix(solved.population, len(problem.global_variables))
    contexts = joint_grid_contexts(problem)

    def evaluate(level, row):
        from xrr_fitter.fit.joint_evaluation import evaluate_joint_vector

        return evaluate_joint_vector(contexts[level], row, fit_only=True).objective

    reviewed = _review_de(
        contexts,
        solved,
        population,
        origin,
        tuple(
            tuple(int(np.count_nonzero(member.data.fit_mask)) for member in context.problems) for context in contexts
        ),
        population[:, _joint_structure_axes(problem)],
        evaluate,
        cancelled,
    )
    allocation = SearchAllocation(origin, origin, 0, max_nfev, solved.nfev)
    evidence = SearchEvidence(origin, seed, reviewed.reviews, (allocation,), solved.stop_reason)
    return tuple(np.array(population[index], copy=True) for index in reviewed.indices), evidence
