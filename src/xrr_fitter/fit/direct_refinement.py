"""Full-grid refinement of the compiled declaration, without global stages."""

from __future__ import annotations

from dataclasses import replace
from functools import partial
from itertools import chain

import numpy as np

from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.local_budget import local_stage_seed, optimizer_evidence
from xrr_fitter.fit.local_search import solve_local
from xrr_fitter.fit.perturbations import bounded_perturbations
from xrr_fitter.fit.stages import StageOutcome, _poll, _summary
from xrr_fitter.fit.tasking import run_tasks
from xrr_fitter.model.fitting import FitEvaluationContext, FitProgress


def declared_start(problem: FitEvaluationContext) -> np.ndarray:
    return encode_physical_vector(problem, {})


def refine_start(problem, start, *, index=0, cancelled=None):
    budget = problem.config.budget
    maximum = max(budget.local_min_nfev, budget.local_nfev_per_parameter * (start.size + 1)) if start.size else 1
    solved = solve_local(problem, start, max_nfev=maximum, cancelled=cancelled)
    _poll(cancelled)
    name = f"local-{index}"
    candidate = candidate_from_evaluation(
        problem, solved.unit_vector, solved.evaluation, name, index, solved.stop_reason, solved.nfev
    )
    evidence = optimizer_evidence(name, local_stage_seed(problem, "L", index), name, maximum, solved, 0)
    return replace(candidate, search_evidence=(evidence,))


def run_direct_refinement(problem, dataset_id, *, progress=None, cancelled=None, initials=()):
    _poll(cancelled)
    start = encode_physical_vector(problem, dict(initials)) if initials else declared_start(problem)
    candidate = refine_start(problem, start, cancelled=cancelled)
    if progress is not None:
        progress(
            FitProgress(
                dataset_id,
                "local",
                1,
                1,
                candidate.objective,
                "local refinement complete",
                candidate.qz_a_inv,
                candidate.model_normalized,
                nfev=candidate.nfev,
            )
        )
    return StageOutcome((candidate,), _summary("local", (candidate,)))


def additional_starts(problem, center):
    for index in range(1, problem.config.final_seed_count):
        seed = local_stage_seed(problem, "L", index)
        yield bounded_perturbations(center, 1, seed=seed, sigma=0.025)[0]


def multistart_summary(candidates):
    # The first candidate participates in ranking but its work belongs to local.
    added = candidates[1:]
    return replace(
        _summary("multistart", candidates),
        total_nfev=sum(c.nfev for c in added),
        search_evidence=tuple(e for c in added for e in c.search_evidence),
    )


def cross_check(
    problem,
    dataset_id,
    first,
    *,
    additional=(),
    tried_starts=(),
    cancelled=None,
    progress=None,
    task_runner=None,
):
    """Keep the first solution in scope without allocating its work twice."""
    starts = _unique_cross_check_starts(problem, first, additional, tried_starts=tried_starts)
    tasks = tuple(
        partial(refine_start, problem, start, index=i, cancelled=cancelled) for i, start in enumerate(starts, 1)
    )
    _poll(cancelled)
    added = run_tasks(tasks, task_runner, poll=partial(_poll, cancelled))
    _poll(cancelled)
    candidates = (first, *added)
    summary = multistart_summary(candidates)
    if progress is not None:
        best = min(candidates, key=lambda c: c.objective if c.valid else float("inf"))
        progress(
            FitProgress(
                dataset_id,
                "multistart",
                len(added),
                len(added),
                summary.best_objective,
                "cross-check complete",
                best.qz_a_inv,
                best.model_normalized,
                nfev=summary.total_nfev,
            )
        )
    return StageOutcome(added, summary)


def _unique_cross_check_starts(problem, first, additional, *, tried_starts=()):
    maximum = min(3, max(0, problem.config.final_seed_count - 1))
    if not maximum:
        return ()
    selected = []
    seen = {np.asarray(first.unit_vector, dtype=float).tobytes()}
    seen.update(np.asarray(start, dtype=float).tobytes() for start in tried_starts)
    proposals = chain(additional, additional_starts(problem, first.unit_vector))
    for proposal in proposals:
        vector = np.asarray(proposal, dtype=float)
        identity = vector.tobytes()
        if identity in seen:
            continue
        seen.add(identity)
        selected.append(vector)
        if len(selected) >= maximum:
            break
    return tuple(selected)
