"""Exact replay of the DE ledger and of checkpointed joint fitting with real pools.

Observe the dispatcher's inputs to the actual stagnation rule, not just its
selected survivors: even a rejected trial can change the stopping generation.
"""

from __future__ import annotations

import json
from dataclasses import replace
from threading import Event, get_ident

import pytest
from tests.unit.fit.test_adaptive_joint_search import _assert_same_result_state, _joint_problem
from tests.unit.fit.test_global_solver import _assert_same_de, _de_case, _de_replay, _population
from tests.unit.fit.test_resume import _assert_equivalent_results

from xrr_fitter.fit import joint_solvers, population_map
from xrr_fitter.fit.adaptive_grid import GenerationStagnation
from xrr_fitter.fit.joint_pipeline import JointFitRequest, run_joint_fit
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.local_search import SearchCancelled, StageSkipped
from xrr_fitter.io.codec_results import _checkpoint_from_dict, _checkpoint_to_dict
from xrr_fitter.services.fitting import _run_global_joint
from xrr_fitter.services.parallel import OrderedTaskRunner


@pytest.mark.parametrize("joint", (False, True))
def test_every_initial_and_trial_row_is_committed_in_serial_order(monkeypatch, joint):
    problem, module, _, solve = _de_case(joint)
    caller, rows, boundaries = get_ident(), [], []

    class Ledger(GenerationStagnation):
        def observe(self, unit, objective):
            assert get_ident() == caller
            rows.append((unit.tobytes(), objective.hex()))
            super().observe(unit, objective)

        def start_generations(self):
            boundaries.append((len(rows), "initial"))
            super().start_generations()

        def finish_generation(self):
            stop = super().finish_generation()
            boundaries.append((len(rows), stop))
            return stop

    monkeypatch.setattr(module, "GenerationStagnation", Ledger)
    reference, progress = _de_replay(solve, problem)
    expected = rows.copy(), boundaries.copy()
    size = len(_population())
    assert boundaries[0] == (size, "initial") and len(boundaries) > 1
    assert [end for end, _ in boundaries] == list(range(size, reference.nfev + 1, size))
    assert len(rows) == reference.nfev
    for workers in (1, 2, 4, 8):
        rows.clear()
        boundaries.clear()
        with OrderedTaskRunner(workers) as runner:
            solved, observed = _de_replay(solve, problem, runner.run)
        assert (rows, boundaries) == expected
        assert observed == progress
        _assert_same_de(reference, solved)


def _request(workers):
    problem = _joint_problem()
    base = problem.problems[0].config
    budget = replace(base.budget, short_de_maxiter=1, full_de_maxiter=1)
    config = replace(base, budget=budget, local_workers=workers)
    members = tuple(replace(member, config=config) for member in problem.problems)
    return JointFitRequest(compile_joint_problem(problem.dataset_ids, members, problem.sharing_rules))


def _restore(batch):
    return tuple(_checkpoint_from_dict(json.loads(json.dumps(_checkpoint_to_dict(item)))) for item in batch)


@pytest.fixture(scope="module")
def serial():
    progress = []
    return run_joint_fit(_request(1), progress=progress.append), progress


def _assert_joint_pool(pools, workers, seeds):
    if workers == 1:
        assert pools == []
    else:
        assert len(set(pools)) == 1 and pools[0].max_workers == workers
        assert len(pools) == 2 * len(seeds)


@pytest.mark.parametrize("workers", (1, 2, 4, 8))
def test_joint_service_replays_progress_and_recovers_the_exact_seed_suffix(serial, workers, monkeypatch):
    request = _request(workers)
    expected, events = serial
    batches, observed, replay, pools = [], [], [], []
    caller = get_ident()
    run = OrderedTaskRunner.run

    def record(pool, tasks, **options):
        assert get_ident() == caller
        pools.append(pool)
        return run(pool, tasks, **options)

    monkeypatch.setattr(OrderedTaskRunner, "run", record)
    fresh = _run_global_joint(request, progress=observed.append, checkpoint=batches.append)
    assert events == observed
    assert [batch[0].stage for batch in batches] == ["B", "C", "D", "E", "E", "E", "E"]
    _assert_joint_pool(pools, workers, fresh[0].child_seeds)
    resumed = _run_global_joint(replace(request, resume_checkpoints=_restore(batches[3])), checkpoint=replay.append)
    assert [batch[0].child_seeds for batch in replay] == [batch[0].child_seeds for batch in batches[4:]]
    for target, actual, continued in zip(expected, fresh, resumed, strict=True):
        for result in (actual, continued):
            _assert_equivalent_results(target, result)
            _assert_same_result_state(target, result)


@pytest.fixture(scope="module")
def after_first_seed():
    request, batches = _request(2), []
    _run_global_joint(request, checkpoint=batches.append)
    return replace(request, resume_checkpoints=_restore(batches[3]))


def _interrupt_trial(monkeypatch, cause):
    trial, started, release, drained = Event(), Event(), Event(), Event()
    caller = get_ident()
    indexed = population_map.indexed_candidate

    class TrialMarker(GenerationStagnation):
        def start_generations(self):
            super().start_generations()
            trial.set()

    def score(index, task):
        assert get_ident() != caller
        if index == 1 and isinstance(cause, ValueError):
            assert started.wait(3)
            release.set()
            raise cause
        started.set()
        assert release.wait(3)
        drained.set()
        return task()

    def cancelled():
        assert get_ident() == caller
        if not started.is_set() or isinstance(cause, ValueError):
            return False
        release.set()
        raise cause

    def candidate(index, task):
        if not trial.is_set():
            return indexed(index, task)
        return indexed(index, lambda: score(index, task))

    monkeypatch.setattr(joint_solvers, "GenerationStagnation", TrialMarker)
    monkeypatch.setattr(population_map, "indexed_candidate", candidate)
    return cancelled, drained


def _assert_skipped_prefix(request, results, checkpoints):
    assert all(result.skipped_stages == ("E",) for result in results)
    assert len(checkpoints) == 1
    for before, after in zip(request.resume_checkpoints, checkpoints[0], strict=True):
        assert before.stage_summaries == after.stage_summaries
        assert before.child_seeds == after.child_seeds


@pytest.mark.parametrize("interrupt", (SearchCancelled, StageSkipped, ValueError))
def test_interrupted_joint_trial_never_checkpoints_a_partial_seed(monkeypatch, after_first_seed, interrupt):
    cause = interrupt("second seed")
    cancelled, drained = _interrupt_trial(monkeypatch, cause)
    checkpoints, progress = [], []
    with OrderedTaskRunner(2) as runner:
        options = dict(
            cancelled=cancelled, checkpoint=checkpoints.append, progress=progress.append, task_runner=runner.run
        )
        if interrupt is StageSkipped:
            results = run_joint_fit(after_first_seed, **options)
            _assert_skipped_prefix(after_first_seed, results, checkpoints)
        else:
            with pytest.raises(SearchCancelled if interrupt is SearchCancelled else RuntimeError) as caught:
                run_joint_fit(after_first_seed, **options)
            if interrupt is ValueError:
                assert "candidate 1" in str(caught.value) and caught.value.__cause__ is cause
            assert checkpoints == []
        assert drained.is_set() and progress == []
        assert runner.run((lambda: 3,)) == (3,)
