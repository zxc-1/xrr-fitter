"""Check whether a better full-grid score resolves an observed multistart ambiguity."""

from itertools import combinations
from math import dist, isfinite, sqrt

from xrr_fitter.evaluation import EvaluationConstraintError, evaluate_model
from xrr_fitter.model.fitting import candidate_selection_objective, final_summary


def _refinement_records(search):
    # The first solve participates in the final ensemble but charges its work to local.
    stages = (s for s in search.stage_summaries if s.stage in {"local", "multistart"})
    return tuple(record for stage in stages for record in stage.search_evidence)


def _owned_start(candidate, records):
    if not candidate.search_evidence:
        return False
    record = candidate.search_evidence[-1]
    return (
        record in records
        and record.candidate_origin == candidate.candidate_id
        and record.stop_reason == candidate.stop_reason
        and record.optimizer_nfev == candidate.nfev > 0
    )


def _eligible(candidate, summary, records):
    return (
        candidate.candidate_id in summary.candidate_ids
        and candidate.valid
        and candidate.stop_reason != "early_eliminated"
        and _owned_start(candidate, records)
    )


def _multistart_candidates(search):
    summary = final_summary(search.stage_summaries)
    if summary is None or summary.stage != "multistart":
        return ()
    records = _refinement_records(search)
    return tuple(c for c in search.candidates if _eligible(c, summary, records))


def _current_score(problem, candidate, same_weights):
    if same_weights:
        return candidate_selection_objective(candidate)
    try:
        evaluation = evaluate_model(problem, candidate.unit_vector, fit_only=True)
    except EvaluationConstraintError as error:
        raise ValueError(f"cannot rescore multistart candidate {candidate.candidate_id}: {error}") from error
    if not evaluation.valid or not isfinite(evaluation.objective):
        raise ValueError(f"invalid multistart evaluation for {candidate.candidate_id}")
    return evaluation.objective


def _nearby_candidates(problem, search, earlier, limit):
    same_weights = (search.region_weights == problem.weights).all()
    for candidate in _multistart_candidates(search):
        score = earlier if candidate is search.best_candidate else _current_score(problem, candidate, same_weights)
        if score <= limit:
            yield candidate, candidate.unit_vector


def _independent_solutions(first, second, distance):
    left, x = first
    right, y = second
    if left.seed_index == right.seed_index or left.search_evidence[-1].seed == right.search_evidence[-1].seed:
        return False
    return dist(x, y) / sqrt(x.size) >= distance


def _start_keys(row):
    return tuple((c.candidate_id, c.seed_index, c.search_evidence[-1].seed) for c in row)


def _joint_candidates(problem, group, earlier, limit, score_joint_starts):
    rows = tuple(_multistart_candidates(search) for search in group)
    keys = tuple(map(_start_keys, rows))
    if any(key != keys[0] for key in keys[1:]):
        raise ValueError("joint multistart evidence is not aligned")
    for candidate, vector, score in score_joint_starts(problem, group, rows, earlier):
        if score <= limit:
            yield candidate, vector


def unresolved_multistart(problem, search, earlier, later, score_joint_starts=None):
    """Retain the original ensemble only while two distinct solutions remain competitive."""
    joint = isinstance(search, tuple)
    thresholds = (problem.problems[0] if joint else problem).config.confidence
    limit = later + max(thresholds.equivalent_cost_floor, thresholds.equivalent_cost_fraction * abs(later))
    if not isfinite(later) or earlier > limit:
        return False
    candidates = (
        _joint_candidates(problem, search, earlier, limit, score_joint_starts)
        if joint
        else _nearby_candidates(problem, search, earlier, limit)
    )
    return any(
        _independent_solutions(first, second, thresholds.distinct_cluster_distance)
        for first, second in combinations(candidates, 2)
    )
