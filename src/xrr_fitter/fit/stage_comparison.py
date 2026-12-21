"""Compare complete search winners on the current full-grid objective."""

import numpy as np

from xrr_fitter.fit.joint_candidates import joint_candidate_vectors
from xrr_fitter.fit.joint_evaluation import evaluate_joint_vector
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.model.fitting import candidate_selection_objective


def _same_weights(problem, first, later):
    return np.array_equal(first.region_weights, problem.weights) and np.array_equal(
        later.region_weights, problem.weights
    )


def _score(evaluation):
    return evaluation.objective if evaluation.valid else float("inf")


def single_scores(problem, first, later):
    winners = (first.best_candidate, later.best_candidate)
    if _same_weights(problem, first, later):
        return tuple(candidate_selection_objective(winner) for winner in winners)
    return tuple(_score(evaluate_vector(problem, winner.unit_vector, fit_only=True)) for winner in winners)


def _joint_winner(group):
    winners = tuple(row.best_candidate for row in group)
    if any(c is None or c.candidate_id != winners[0].candidate_id for c in winners):
        raise ValueError("joint comparison requires an aligned winner")
    return winners


def _joint_score(problem, winners):
    rows = tuple((candidate,) for candidate in winners)
    (vector,) = joint_candidate_vectors(problem, rows, (winners[0].candidate_id,))
    return _score(evaluate_joint_vector(problem, vector, fit_only=True))


def joint_scores(problem, first, later):
    groups = (_joint_winner(first), _joint_winner(later))
    current = tuple(_same_weights(*row) for row in zip(problem.problems, first, later, strict=True))
    if all(current):
        return tuple(candidate_selection_objective(winners[0]) for winners in groups)
    return tuple(_joint_score(problem, winners) for winners in groups)


def joint_multistart_scores(problem, group, rows, earlier):
    """Use the original global coordinate layout and one objective per joint start."""
    unchanged = all(
        np.array_equal(member.weights, result.region_weights)
        for member, result in zip(problem.problems, group, strict=True)
    )
    vectors = joint_candidate_vectors(problem, rows, tuple(c.candidate_id for c in rows[0]))
    for candidate, vector in zip(rows[0], vectors, strict=True):
        if candidate is group[0].best_candidate:
            score = earlier
        elif unchanged:
            score = candidate_selection_objective(candidate)
        else:
            score = _score(evaluate_joint_vector(problem, vector, fit_only=True))
        if not np.isfinite(score):
            raise ValueError(f"invalid joint multistart evaluation for {candidate.candidate_id}")
        yield candidate, vector, score
