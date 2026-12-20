"""Separate independent DE scores from the caller's ordered generation state."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from functools import partial

import numpy as np

from xrr_fitter.fit.tasking import TaskRunner, indexed_candidate, run_tasks, worker_count

type Score = Callable[[np.ndarray], float]
type Commit = Callable[[np.ndarray, float], None]
type PopulationMap = Callable[[Score, Iterable[np.ndarray]], list[float]]


def make_population_map(runner: TaskRunner, commit: Commit, poll: Callable[[], None]) -> PopulationMap:
    """Return a SciPy map that publishes only complete, ordered generations."""

    def ordered(score: Score, iterable: Iterable[np.ndarray]) -> list[float]:
        poll()
        rows = tuple(np.array(row, dtype=float, copy=True) for row in iterable)
        tasks = tuple(partial(indexed_candidate, index, partial(score, row)) for index, row in enumerate(rows))
        costs = run_tasks(tasks, runner, poll=poll) if tasks else ()
        poll()
        for row, cost in zip(rows, costs, strict=True):
            commit(row, cost)
        return list(costs)

    return ordered


def serial_objective(score: Score, commit: Commit, poll: Callable[[], None]) -> Score:
    """Keep SciPy's serial objective path for a single worker."""

    def objective(row: np.ndarray) -> float:
        poll()
        cost = score(row)
        commit(row, cost)
        return cost

    return objective


def population_objective(
    score: Score, commit: Commit, poll: Callable[[], None], runner: TaskRunner | None
) -> tuple[Score, int | PopulationMap]:
    """Place accounting in exactly one of the objective or the map."""
    if runner is None or worker_count(runner) == 1:
        return serial_objective(score, commit, poll), 1
    return score, make_population_map(runner, commit, poll)
