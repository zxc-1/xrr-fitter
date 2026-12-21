"""Ordered task batches at fit orchestration boundaries.

The recording runner exposes exact batch ownership and order. Real pools use
events to force out-of-order completion without timing a physics evaluation.
Only the caller may consume a skip or publish progress and checkpoints.
"""

from __future__ import annotations

from dataclasses import replace
from threading import Event, get_ident
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.fit.test_resume import _assert_equivalent_results
from tests.unit.fit.test_stage_search import (
    _candidate,
    _pipeline_api,
    _problem,
    _stages_api,
    _unchanged_local_solution,
)

from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit import profile_rescue, stages
from xrr_fitter.fit.candidates import CandidateStart
from xrr_fitter.fit.local_search import SearchCancelled, StageSkipped
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.services.parallel import OrderedTaskRunner


class _BatchRunner:
    def __init__(self) -> None:
        self.sizes: list[int] = []

    def __call__(self, tasks):
        batch = tuple(tasks)
        self.sizes.append(len(batch))
        return tuple(task() for task in batch)


def test_pipeline_routes_stage_work_through_injected_task_runner() -> None:
    pipeline = _pipeline_api()
    runner = _BatchRunner()

    pipeline.run_fit_search(
        pipeline.FitSearchRequest("curve", _problem(seed=758)),
        task_runner=runner,
    )

    assert runner.sizes


def _parallel_problem():
    base = _problem(seed=758)
    budget = replace(base.config.budget, short_de_maxiter=1, full_de_maxiter=1)
    return replace(base, config=replace(base.config, budget=budget, local_workers=8))


def _starts(size):
    names = ("declared-baseline", *(f"trial-{index}" for index in range(1, size)))
    return tuple(CandidateStart((), name) for name in names[:size])


def _progress_key(value):
    preview = None if value.preview_model_normalized is None else value.preview_model_normalized.tobytes()
    return (
        value.stage,
        value.completed,
        value.total,
        value.best_objective,
        value.message,
        value.iteration,
        value.nfev,
        preview,
    )


def test_stage_a_chunks_a_generated_pool_with_tail_and_keeps_first_tie(monkeypatch):
    problem = _parallel_problem()
    original = _candidate(problem, "A-0", encode_physical_vector(problem, {}))
    batches, progress = [], []
    pool = _starts(67)

    def score(context, start, index):
        if index == 1:
            return None
        if index == 2:
            return replace(original, valid=False, objective=np.inf)
        return replace(original, candidate_id=f"A-{index}", model_normalized=original.model_normalized + index)

    def reverse(tasks):
        batches.append(len(tasks))
        return tuple(reversed([task() for task in reversed(tasks)]))

    monkeypatch.setattr(stages, "_stage_a_candidate", score)
    selected, rejected, invalid = stages._evaluate_stage_a_pool(
        problem, "curve", pool, progress.append, None, task_runner=reverse
    )
    assert len(batches) > 1 and batches[-1] < batches[0]
    assert sum(batches) == len(pool)
    assert (rejected, invalid) == (1, 1)
    assert [start for start, _candidate in selected] == [pool[0], *pool[3:]]
    assert [event.completed for event in progress] == list(range(1, len(pool) + 1))
    assert [event.nfev for event in progress] == [1, *range(1, len(pool))]
    assert all(event.total == len(pool) + 1 for event in progress)
    np.testing.assert_array_equal(progress[-1].preview_model_normalized, original.model_normalized)


def test_stage_a_empty_pool_never_submits_an_empty_batch():
    runner = _BatchRunner()
    assert stages._evaluate_stage_a_pool(_problem(), None, (), None, None, task_runner=runner) == ((), 0, 0)
    assert runner.sizes == []


def test_stage_a_real_workers_cannot_consume_skips_or_publish_progress(monkeypatch):
    problem = _parallel_problem()
    caller, ready = get_ident(), Event()
    original = stages._stage_a_candidate
    scored, published = [], []

    def score(context, start, index):
        assert get_ident() != caller
        if index == 0:
            assert ready.wait(2)
        candidate = original(context, start, index)
        scored.append(index)
        ready.set()
        return candidate

    def cancelled():
        assert get_ident() == caller
        if published:
            raise StageSkipped("skip after one")
        return False

    def progress(event):
        assert get_ident() == caller
        published.append(event.completed)

    monkeypatch.setattr(stages, "_stage_a_candidate", score)
    with OrderedTaskRunner(2) as runner:
        with pytest.raises(StageSkipped, match="skip after one"):
            stages._evaluate_stage_a_pool(problem, None, _starts(67), progress, cancelled, task_runner=runner.run)
    assert 1 < len(scored) < 67
    assert scored[0] == 1
    assert published == [1]


def test_stage_a_failure_in_a_later_chunk_reports_the_original_pool_index(monkeypatch):
    error = LookupError("malformed geometry")
    published = []

    def score(context, start, index):
        if index == 66:
            raise error
        return None

    monkeypatch.setattr(stages, "_stage_a_candidate", score)
    with OrderedTaskRunner(2) as runner:
        with pytest.raises(RuntimeError, match="candidate 66") as captured:
            stages._evaluate_stage_a_pool(_parallel_problem(), None, _starts(67), published.append, None, runner.run)
    assert captured.value.__cause__ is error
    assert 0 < len(published) < 67


def test_stage_a_uses_generated_count_and_replays_serial_screening_and_progress():
    problem = _parallel_problem()
    runner = _BatchRunner()
    serial, parallel = [], []
    reference = stages.run_stage_a(problem, "curve", progress=serial.append, cancelled=None)
    observed = stages.run_stage_a(problem, "curve", progress=parallel.append, cancelled=None, task_runner=runner)
    assert observed == reference
    evidence = observed[1].search_evidence[0]
    assert evidence.full_review_reuses > 0 and evidence.full_review_evaluations == 0
    assert sum(runner.sizes) == len(serial) - 1
    assert list(map(_progress_key, parallel)) == list(map(_progress_key, serial))


@pytest.mark.parametrize("stage", ("B", "E"))
def test_de_stages_share_a_runner_across_seeds_without_nested_calls(stage):
    problem = _parallel_problem()
    caller = get_ident()
    progress, batches = [], []
    seeds = (791, 799)
    if stage == "B":
        run, parents = stages.run_stage_b, _starts(2)
    else:
        parent = _candidate(problem, "D-0-0", encode_physical_vector(problem, {}))
        run, parents = stages.run_stage_e, (parent,)

    def publish(event):
        assert get_ident() == caller
        progress.append(_progress_key(event))

    with OrderedTaskRunner(4) as runner:

        def batch(tasks):
            assert get_ident() == caller
            batches.append(len(tasks))
            return runner.run(tasks)

        observed = run(problem, "curve", parents, seeds, progress=publish, cancelled=None, task_runner=batch)
    reference_progress = []
    reference = run(problem, "curve", parents, seeds, progress=reference_progress.append, cancelled=None)
    assert len([size for size in batches if size >= 32]) == 2 * len(seeds)
    assert observed.summary == reference.summary
    assert progress == list(map(_progress_key, reference_progress))
    for expected, actual in zip(reference.candidates, observed.candidates, strict=True):
        np.testing.assert_array_equal(expected.unit_vector, actual.unit_vector)


@pytest.mark.parametrize("stage", ("C", "E"))
def test_local_refinements_leave_interactive_control_on_dispatcher(monkeypatch, stage):
    problem, caller = _parallel_problem(), get_ident()
    unit = encode_physical_vector(problem, {})
    parent = _candidate(problem, "B-0", unit)
    progress = []

    def cancelled():
        assert get_ident() == caller
        return False

    def observe(event):
        assert get_ident() == caller
        progress.append(event.iteration)

    def solve(context, start, *, cancelled, iteration_callback, **kwargs):
        assert get_ident() != caller
        assert not cancelled()
        iteration_callback(start, 1, 10, None)
        return _unchanged_local_solution(context, start)

    monkeypatch.setattr(stages, "solve_local", solve)
    with OrderedTaskRunner(2) as runner:
        if stage == "C":
            stages.run_local_stage(
                problem, None, "C", (parent,), progress=observe, cancelled=cancelled, task_runner=runner.run
            )
        else:
            setup = stages._stage_e_setup(problem, (parent,))
            stages._run_stage_e_locals(
                problem, setup, (unit,), 0, "local", cancelled, runner.run, progress=observe, source_seed=77
            )
    assert progress[0] == 1


@pytest.mark.parametrize("interrupt", (StageSkipped, SearchCancelled))
def test_live_local_progress_can_interrupt_an_active_batch_without_caching_it(monkeypatch, interrupt):
    problem, caller = _parallel_problem(), get_ident()
    unit = encode_physical_vector(problem, {})
    setup = stages._stage_e_setup(problem, (_candidate(problem, "D-0", unit),))
    published, stopped = Event(), Event()

    def observe(event):
        assert get_ident() == caller
        published.set()

    def cancelled():
        assert get_ident() == caller
        if published.is_set() and interrupt is StageSkipped:
            raise StageSkipped("skip")
        return published.is_set()

    def until_interrupted(context, start, *, cancelled, iteration_callback, **kwargs):
        iteration_callback(start, 1, 10, None)
        assert published.wait(2)
        for _ in range(200):
            if cancelled():
                stopped.set()
                raise SearchCancelled("worker stopped")
            stopped.wait(0.01)
        pytest.fail("active solver did not receive the stop signal")

    monkeypatch.setattr(stages, "solve_local", until_interrupted)
    with OrderedTaskRunner(2) as runner:
        with pytest.raises(interrupt):
            stages._run_stage_e_locals(
                problem, setup, (unit,), 0, "local", cancelled, runner.run, progress=observe, source_seed=77
            )
        assert stopped.is_set() and not setup.local_candidates
        assert runner.run((lambda: 1,)) == (1,)


@pytest.mark.parametrize("workers", (1, 2, 4, 8))
def test_search_replays_serial_seeds_and_resumes_after_b_with_a_real_runner(workers):
    pipeline = _pipeline_api()
    request = pipeline.FitSearchRequest("curve", _parallel_problem())
    checkpoints, serial, parallel = [], [], []
    expected = pipeline.run_fit_search(request, progress=serial.append)
    with OrderedTaskRunner(workers) as runner:
        observed = pipeline.run_fit_search(
            request, progress=parallel.append, checkpoint=checkpoints.append, task_runner=runner.run
        )
        resumed = pipeline.run_fit_search(replace(request, resume_checkpoint=checkpoints[0]), task_runner=runner.run)
    assert checkpoints[0].stage == "B"
    _assert_equivalent_results(expected, observed)
    _assert_equivalent_results(expected, resumed)
    assert list(map(_progress_key, parallel)) == list(map(_progress_key, serial))


def test_profile_continuation_forwards_task_runner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pipeline = _pipeline_api()
    problem = _problem(seed=741)
    search = pipeline.run_fit_search(pipeline.FitSearchRequest("curve", problem))
    best = search.best_candidate
    assert best is not None
    required = max(
        problem.config.confidence.equivalent_cost_fraction * abs(best.objective),
        problem.config.confidence.equivalent_cost_floor,
    )
    runner = _BatchRunner()
    observed = []

    monkeypatch.setattr(
        pipeline,
        "evaluate_model",
        lambda *_args: SimpleNamespace(
            valid=True,
            objective=best.objective - 2.0 * required,
        ),
    )

    def reconverge(_problem, candidates, *_args, **kwargs):
        observed.append(kwargs["task_runner"])
        return candidates

    monkeypatch.setattr(pipeline, "reconverge_profile_basin", reconverge)

    pipeline.continue_profile_basin(
        problem,
        search,
        best.unit_vector,
        parameter_name="component.0.thickness_a",
        task_runner=runner,
    )

    assert observed == [runner]


def test_local_stage_waits_for_each_reprioritized_budget_round(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stages = _stages_api()
    problem = _problem(seed=762)
    parent = _candidate(problem, "B-0", np.full(len(problem.variables), 0.5))
    runner = _BatchRunner()
    monkeypatch.setattr(stages, "solve_local", _unchanged_local_solution)

    outcome = stages.run_local_stage(
        problem,
        "curve",
        "C",
        (parent,),
        perturbation_counts=(2,),
        progress=None,
        cancelled=None,
        task_runner=runner,
    )

    assert runner.sizes == [1, 1, 1]
    assert tuple(candidate.candidate_id for candidate in outcome.candidates) == (
        "C-0-0",
        "C-0-1",
        "C-0-2",
    )


def test_stage_e_batches_ranked_locals_before_restarts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stages = _stages_api()
    problem = _problem(seed=761)
    declared = {definition.name: definition.initial for definition in problem.parameter_definitions}
    declared_unit = encode_physical_vector(problem, declared)
    parents = (
        _candidate(problem, "D-0-0", declared_unit),
        _candidate(problem, "D-1-0", np.clip(declared_unit + 0.03, 0.0, 1.0)),
    )
    runner = _BatchRunner()

    def no_op_global(problem_value, start, *, population, **_kwargs):
        return SimpleNamespace(
            unit_vector=np.array(start, copy=True),
            evaluation=evaluate_vector(problem_value, start),
            population=np.array(population, copy=True),
            trace=(),
            stop_reason="captured global",
            nfev=1,
        )

    monkeypatch.setattr(stages, "solve_global", no_op_global)
    monkeypatch.setattr(stages, "solve_local", _unchanged_local_solution)

    stages.run_stage_e(
        problem,
        "curve",
        parents,
        (991,),
        progress=None,
        cancelled=None,
        task_runner=runner,
    )

    assert runner.sizes == [6, 2]


def test_profile_rescue_batches_all_four_paths(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    problem = _problem(seed=775)
    center = encode_physical_vector(
        problem,
        {definition.name: definition.initial for definition in problem.parameter_definitions},
    )
    candidates = tuple(replace(_candidate(problem, f"E-{index}", center), seed_index=index) for index in range(4))
    runner = _BatchRunner()
    monkeypatch.setattr(profile_rescue, "solve_local", _unchanged_local_solution)
    monkeypatch.setattr(
        profile_rescue,
        "_publish_profile_rescue",
        lambda _problem, originals, *_args: originals,
    )

    rebuilt = profile_rescue.reconverge_profile_basin(
        problem,
        candidates,
        center,
        (101, 202, 303, 404),
        parameter_name="component.0.thickness_a",
        task_runner=runner,
    )

    assert rebuilt == candidates
    assert runner.sizes == [4]
