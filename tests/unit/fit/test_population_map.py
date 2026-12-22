"""Whole-generation scoring with caller-owned, ordered accounting."""

from __future__ import annotations

from concurrent.futures import CancelledError
from threading import Event, get_ident

import numpy as np
import pytest

from xrr_fitter.fit.local_search import SearchCancelled, StageSkipped
from xrr_fitter.services.parallel import OrderedTaskRunner


def _reverse(tasks):
    return tuple(reversed([task() for task in reversed(tasks)]))


def test_commit_follows_input_order_and_snapshots_reused_row_storage():
    from xrr_fitter.fit.population_map import make_population_map

    scored, committed = [], []

    def rows():
        row = np.zeros(1)
        for value in (3, 1, 2):
            row[0] = value
            yield row

    def score(row):
        scored.append(row[0])
        return float(row[0] ** 2)

    ordered = make_population_map(_reverse, lambda row, cost: committed.append((row[0], cost)), lambda: None)
    assert ordered(score, rows()) == [9.0, 1.0, 4.0]
    assert scored == [2, 1, 3]
    assert committed == [(3, 9.0), (1, 1.0), (2, 4.0)]


def test_real_workers_finish_out_of_order_but_caller_owns_every_commit_and_poll():
    from xrr_fitter.fit.population_map import make_population_map

    caller = get_ident()
    first, release = Event(), Event()
    scored, committed = [], []

    def score(row):
        assert get_ident() != caller
        if row[0] == 0.0:
            first.set()
            assert release.wait(2)
        assert first.wait(2)
        scored.append(row[0])
        release.set()
        return 1.0 - row[0]

    def poll():
        assert get_ident() == caller

    with OrderedTaskRunner(2) as runner:
        ordered = make_population_map(runner.run, lambda row, cost: committed.append((get_ident(), cost)), poll)
        assert ordered(score, [[0.0], [1.0]]) == [1.0, 0.0]
    assert scored == [1.0, 0.0]
    assert committed == [(caller, 1.0), (caller, 0.0)]


def test_empty_and_short_batches_never_commit_partial_results():
    from xrr_fitter.fit.population_map import make_population_map

    committed = []
    ordered = make_population_map(lambda tasks: (), lambda *args: committed.append(args), lambda: None)
    assert ordered(sum, []) == []
    with pytest.raises(RuntimeError, match="result count"):
        ordered(sum, [[1.0]])
    assert committed == []


@pytest.mark.parametrize("error", (StageSkipped, SearchCancelled))
def test_dispatcher_interrupt_during_scoring_discards_the_whole_generation(error):
    from xrr_fitter.fit.population_map import make_population_map

    caller = get_ident()
    started, release = Event(), Event()
    committed, ran = [], []

    def score(row):
        ran.append(row[0])
        started.set()
        assert release.wait(2)
        return 0.0

    def poll():
        assert get_ident() == caller
        if started.is_set():
            release.set()
            raise error("stop")

    with OrderedTaskRunner(2) as runner:
        ordered = make_population_map(runner.run, lambda *args: committed.append(args), poll)
        with pytest.raises(error, match="stop"):
            ordered(score, np.arange(20)[:, None])
        assert 0 < len(ran) <= 2
        assert committed == []
        assert runner.run((lambda: 7,)) == (7,)


def test_skip_requested_after_last_score_still_disables_all_commits():
    from xrr_fitter.fit.population_map import make_population_map

    scored, committed = [], []

    def poll():
        if len(scored) == 2:
            raise StageSkipped("last candidate")

    ordered = make_population_map(_reverse, lambda *args: committed.append(args), poll)
    with pytest.raises(StageSkipped, match="last candidate"):
        ordered(lambda row: scored.append(row[0]) or 1.0, [[1.0], [2.0]])
    assert committed == []


def test_runner_cancel_from_last_score_poll_discards_the_generation():
    from xrr_fitter.fit.population_map import make_population_map

    scored, committed = Event(), []
    with OrderedTaskRunner(2) as runner:

        def poll():
            if scored.is_set():
                runner.cancel()

        ordered = make_population_map(runner.run, lambda *item: committed.append(item), poll)
        with pytest.raises(CancelledError):
            ordered(lambda row: scored.set() or row[0], [[0.3]])
        assert committed == []
        assert runner.run((lambda: 3,)) == (3,)


def test_parallel_failure_reports_input_index_and_original_error_without_commits():
    from xrr_fitter.fit.population_map import make_population_map

    error = ValueError("unusable row")
    committed = []

    def score(row):
        if row[0] == 5.0:
            raise error
        return row[0]

    ordered = make_population_map(_reverse, lambda *args: committed.append(args), lambda: None)
    with pytest.raises(RuntimeError, match="candidate 1") as captured:
        ordered(score, [[3.0], [5.0], [1.0]])
    assert captured.value.__cause__ is error
    assert committed == []


def test_serial_objective_polls_then_scores_then_commits_once_per_row():
    from xrr_fitter.fit.population_map import serial_objective

    events = []

    def score(row):
        events.append("score")
        return row[0] ** 2

    objective = serial_objective(score, lambda row, cost: events.append((row[0], cost)), lambda: events.append("poll"))
    assert objective(np.array([2.0])) == 4.0
    assert events == ["poll", "score", (2.0, 4.0)]
