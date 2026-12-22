"""Small deterministic task-runner boundary shared by fit orchestration."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import CancelledError
from functools import partial
from itertools import batched
from typing import Protocol, runtime_checkable

from xrr_fitter.fit.local_search import SearchCancelled, StageSkipped
from xrr_fitter.model.fitting import FitProgress

type Cancellation = Callable[[], bool] | None
type Progress = Callable[[FitProgress], None] | None
type LocalTask[T] = Callable[[int, Cancellation, Progress], T]
type Refinement[T] = Callable[[Cancellation, Progress], T]


class TaskRunner(Protocol):
    """Execute a declared batch and return one result for every task."""

    def __call__[T](
        self,
        tasks: tuple[Callable[[], T], ...],
        /,
    ) -> tuple[T, ...]: ...


@runtime_checkable
class _PollingRunner(Protocol):
    """Optional controls on the owner of the service-injected bound run method."""

    @property
    def max_workers(self) -> int: ...

    def run[T](self, tasks: tuple[Callable[[], T], ...], *, poll: Callable[[], None]) -> tuple[T, ...]: ...


@runtime_checkable
class _ReportingRunner(Protocol):
    """The service owns live reporting and signals to running optimizers."""

    def run_reporting[T](
        self,
        tasks: tuple[Refinement[T], ...],
        *,
        poll: Callable[[], None],
        progress: Progress,
    ) -> tuple[T, ...]: ...


def _polling_runner(task_runner: TaskRunner | None) -> _PollingRunner | None:
    owner = getattr(task_runner, "__self__", None)
    return owner if isinstance(owner, _PollingRunner) and owner.run == task_runner else None


def worker_count(task_runner: TaskRunner | None) -> int | None:
    """Unknown capacity for a plain callable; never infer a pool from the fit config."""
    if task_runner is None:
        return 1
    owner = _polling_runner(task_runner)
    return None if owner is None else owner.max_workers


def indexed_candidate[T](index: int, task: Callable[[], T]) -> T:
    """Keep the cause when SciPy would recast TypeError/ValueError as a bad map."""
    try:
        return task()
    except (SearchCancelled, StageSkipped, CancelledError, InterruptedError):
        raise
    except Exception as error:
        raise RuntimeError(f"candidate {index} failed: {error}") from error


def run_tasks[T](
    tasks: tuple[Callable[[], T], ...],
    task_runner: TaskRunner | None,
    *,
    poll: Callable[[], None] | None = None,
) -> tuple[T, ...]:
    """Run tasks locally or through an injected ordered runner."""
    if task_runner is None:
        results = tuple(task() for task in tasks)
    elif poll is not None and (owner := _polling_runner(task_runner)) is not None:
        results = owner.run(tasks, poll=poll)
    else:
        results = tuple(task_runner(tasks))
    if len(results) != len(tasks):
        raise RuntimeError("task runner returned an unexpected result count")
    return results


def ordered_candidates[T](
    count: int, score: Callable[[int], T], task_runner: TaskRunner | None, poll: Callable[[], None]
) -> Iterator[T]:
    """Publish consecutive scan results, with at most two waves in each chunk."""
    workers = worker_count(task_runner)
    if workers == 1:
        for index in range(count):
            poll()
            yield score(index)
        return
    # Opaque runners own their concurrency limit; keep their batches bounded too.
    for indices in batched(range(count), 2 * workers if workers else 16):
        poll()
        tasks = tuple(partial(indexed_candidate, index, partial(score, index)) for index in indices)
        for candidate in run_tasks(tasks, task_runner, poll=poll):
            poll()
            yield candidate


def _refine[T](solve: LocalTask[T], index: int, stop: Cancellation, report: Progress) -> T:
    return indexed_candidate(index, partial(solve, index, stop, report))


def _recorded_refinements[T](
    jobs: tuple[Refinement[T], ...], task_runner: TaskRunner | None, poll: Callable[[], None], progress: Progress
) -> tuple[T, ...]:
    """A plain callable can return per-start previews but cannot stream them."""

    def recorded(job: Refinement[T]) -> tuple[T, list[FitProgress]]:
        history: list[FitProgress] = []
        result = job(None, history.append if progress is not None else None)
        return result, history

    results = run_tasks(tuple(partial(recorded, job) for job in jobs), task_runner, poll=poll)
    poll()
    if progress is not None:
        for _, history in results:
            for event in history:
                progress(event)
                poll()
    return tuple(result for result, _ in results)


def run_local_tasks[T](
    indices: Iterable[int],
    solve: LocalTask[T],
    task_runner: TaskRunner | None,
    cancelled: Cancellation,
    progress: Progress,
) -> tuple[T, ...]:
    """Run one refinement round without letting solvers consume stage skips."""
    if worker_count(task_runner) == 1:
        tasks = tuple(partial(solve, index, cancelled, progress) for index in indices)
        return run_tasks(tasks, task_runner) if tasks else ()

    def poll() -> None:
        if cancelled is not None and cancelled():
            raise SearchCancelled("search cancelled")

    poll()
    jobs = tuple(partial(_refine, solve, index) for index in indices)
    if not jobs:
        return ()
    owner = _polling_runner(task_runner)
    if isinstance(owner, _ReportingRunner):
        return owner.run_reporting(jobs, poll=poll, progress=progress)
    return _recorded_refinements(jobs, task_runner, poll, progress)
