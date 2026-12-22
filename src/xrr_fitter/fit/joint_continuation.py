"""One bounded, aligned local continuation for the automatic joint fit."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from xrr_fitter.fit.joint_candidates import (
    joint_candidate_vectors,
)
from xrr_fitter.fit.joint_candidates import (
    joint_summary as _summary,
)
from xrr_fitter.fit.joint_candidates import (
    project_candidate as _project_candidate,
)
from xrr_fitter.fit.joint_pipeline import (
    JointFitRequest,
    _JointState,
    _result_tuple,
)
from xrr_fitter.fit.joint_problem import JointFitProblem
from xrr_fitter.fit.joint_refinement import local_budget as _local_budget
from xrr_fitter.fit.joint_solvers import poll, solve_joint
from xrr_fitter.model.fitting import FitSearchResult, candidate_selection_objective
from xrr_fitter.model.search import SearchAllocation, SearchEvidence


def _continuation_evidence(winner, solved, seed, maximum):
    previous = winner.search_evidence
    rounds = (entry.round_index for evidence in previous for entry in evidence.budget_allocations)
    origin = winner.candidate_id
    allocation = SearchAllocation(origin, f"{origin}-local-retry", max(rounds, default=-1) + 1, maximum, solved.nfev)
    return (*previous, SearchEvidence(origin, seed, (), (allocation,), solved.stop_reason))


def _continued_candidate(problem, aligned, unit, seed, cancelled):
    winner = aligned[0]
    maximum = _local_budget(problem)
    solved = solve_joint(problem, unit, maximum, cancelled)
    poll(cancelled)
    evidence = _continuation_evidence(winner, solved, seed, maximum)
    work = winner.nfev + solved.nfev
    if (
        solved.objective_increased
        or not solved.evaluation.valid
        or solved.evaluation.objective > candidate_selection_objective(winner)
    ):
        return tuple(replace(candidate, nfev=work, search_evidence=evidence) for candidate in aligned)
    retry = replace(solved, stop_reason=f"budget_retry:{solved.stop_reason}", nfev=work, search_evidence=evidence)
    return _project_candidate(problem, retry, winner.candidate_id, winner.seed_index)


def _continued_state(search, candidates, updated):
    index = search.best_index
    rows = tuple(
        row[:index] + (candidate,) + row[index + 1 :] for row, candidate in zip(candidates, updated, strict=True)
    )
    final = search.stage_summaries[-1]
    final_rows = tuple(row for row in zip(*rows, strict=True) if row[0].candidate_id in final.candidate_ids)
    summaries = (*search.stage_summaries[:-1], _summary("E", final_rows))
    return _JointState(rows, search.warnings, summaries, search.skipped_stages)


def continue_joint_search(
    problem: JointFitProblem,
    searches: tuple[FitSearchResult, ...],
    *,
    cancelled: Callable[[], bool] | None = None,
) -> tuple[FitSearchResult, ...]:
    """Recheck the aligned Stage-E winner with one bounded local solve."""
    first = searches[0]
    winner = first.best_candidate
    if winner is None or first.terminated_early or not problem.global_variables:
        return searches
    final = first.stage_summaries[-1]
    if final.stage != "E" or winner.candidate_id not in final.candidate_ids:
        return searches
    candidates = tuple(search.candidates for search in searches)
    (unit,) = joint_candidate_vectors(problem, candidates, (winner.candidate_id,))
    winner_index = first.best_index
    aligned = tuple(row[winner_index] for row in candidates)
    seed = first.child_seeds[winner.seed_index + 1]
    updated = _continued_candidate(problem, aligned, unit, seed, cancelled)
    state = _continued_state(first, candidates, updated)
    return _result_tuple(JointFitRequest(problem), state, first.child_seeds)
