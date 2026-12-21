"""Prove SciPy's real DE map uses concurrent threads without changing its result."""

from __future__ import annotations

import json
from threading import Barrier, Lock, get_ident

import numpy as np
import pytest
from tests.unit.fit.test_adaptive_joint_search import _joint_problem
from tests.unit.fit.test_global_solver import _assert_same_de, _problem
from tests.unit.fit.test_joint_pipeline import _assert_equivalent_results

from xrr_fitter.fit import joint_solvers
from xrr_fitter.fit.global_search import solve_global
from xrr_fitter.fit.joint_pipeline import JointFitRequest, run_joint_fit
from xrr_fitter.io.codec_results import _checkpoint_from_dict, _checkpoint_to_dict
from xrr_fitter.services.parallel import OrderedTaskRunner


@pytest.mark.parametrize("workers", (4, 8))
def test_real_scipy_de_initial_map_is_concurrent_and_serially_equivalent(monkeypatch, workers):
    problem = _problem()
    start = np.asarray([0.5])
    population = np.linspace(0.05, 0.95, workers * 2)[:, None]
    effective_population = population.copy()
    effective_population[0] = start
    seed = 913
    expected_progress = []
    expected = solve_global(
        problem,
        start,
        population=population,
        seed=seed,
        maxiter=0,
        generation_callback=lambda *event: expected_progress.append(event),
    )

    module = __import__("xrr_fitter.fit.global_search", fromlist=["evaluate_vector"])
    evaluate = module.evaluate_vector
    caller = get_ident()
    rendezvous = Barrier(workers, timeout=3)
    observations = []
    progress = []

    def observed(context, row, *, fit_only=False):
        if fit_only:
            thread_id = get_ident()
            observations.append((tuple(row), thread_id))
            rendezvous.wait()
        return evaluate(context, row, fit_only=fit_only)

    monkeypatch.setattr(module, "evaluate_vector", observed)
    with OrderedTaskRunner(workers) as runner:
        actual = solve_global(
            problem,
            start,
            population=population,
            seed=seed,
            maxiter=0,
            generation_callback=lambda *event: progress.append(event),
            task_runner=runner.run,
        )

    assert len(observations) == len(population)
    assert {row for row, _thread in observations} == {tuple(row) for row in effective_population}
    assert len({thread for _row, thread in observations}) == workers
    assert caller not in {thread for _row, thread in observations}
    assert progress == expected_progress == []
    assert actual.trace == expected.trace
    assert actual.nfev == expected.nfev == len(population)
    _assert_same_de(expected, actual)


def _assert_same_joint_work(expected, actual):
    for left, right in zip(expected, actual, strict=True):
        assert left.child_seeds == right.child_seeds
        assert left.stage_summaries == right.stage_summaries
        for first, second in zip(left.candidates, right.candidates, strict=True):
            assert first.objective == second.objective
            assert first.nfev == second.nfev
            assert first.stop_reason == second.stop_reason
            assert first.search_evidence == second.search_evidence
            np.testing.assert_array_equal(first.unit_vector, second.unit_vector)


def _observe_joint_threads(monkeypatch, workers):
    barrier = Barrier(workers, timeout=3)
    guard = Lock()
    thread_ids = set()
    state = {"rendezvous_count": 0}
    evaluate = joint_solvers.evaluate_joint_vector

    def observed(context, row, *, fit_only=False):
        if fit_only:
            thread_id = get_ident()
            thread_ids.add(thread_id)
            with guard:
                should_wait = state["rendezvous_count"] < workers
                state["rendezvous_count"] += should_wait
            if should_wait:
                barrier.wait()
        return evaluate(context, row, fit_only=fit_only)

    monkeypatch.setattr(joint_solvers, "evaluate_joint_vector", observed)
    return thread_ids, state


def _assert_joint_threads(workers, caller, thread_ids, state):
    assert state["rendezvous_count"] == workers
    expected_count = 1 if workers == 1 else workers
    assert len(thread_ids) >= expected_count
    assert (caller in thread_ids) == (workers == 1)


def _assert_joint_replays(serial, parallel, resumed):
    for result in (parallel, resumed):
        _assert_equivalent_results(serial, result)
        _assert_same_joint_work(serial, result)


@pytest.mark.parametrize("workers", (1, 4, 8))
def test_joint_search_real_workers_and_checkpoint_resume_match_serial(monkeypatch, workers):
    problem = _joint_problem()
    request = JointFitRequest(problem)
    serial = run_joint_fit(request)
    caller = get_ident()
    thread_ids, state = _observe_joint_threads(monkeypatch, workers)
    checkpoints = []
    with OrderedTaskRunner(workers) as runner:
        parallel = run_joint_fit(request, checkpoint=checkpoints.append, task_runner=runner.run)
        (start_checkpoint,) = checkpoints[:1]
        restored_checkpoint = tuple(
            _checkpoint_from_dict(json.loads(json.dumps(_checkpoint_to_dict(value)))) for value in start_checkpoint
        )
        resumed = run_joint_fit(
            JointFitRequest(problem, resume_checkpoints=restored_checkpoint),
            task_runner=runner.run,
        )

    assert checkpoints[0][0].stage == "B"
    _assert_joint_threads(workers, caller, thread_ids, state)
    _assert_joint_replays(serial, parallel, resumed)
