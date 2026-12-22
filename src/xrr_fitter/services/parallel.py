"""Reusable ordered thread scheduling for independent fitting tasks."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable
from concurrent.futures import CancelledError, Future, ThreadPoolExecutor, wait
from functools import partial
from queue import Empty, SimpleQueue
from threading import Event, Lock
from typing import TypeVar, cast

T = TypeVar("T")
POLL_SECONDS = 0.05
type ReportingTask[R, P] = Callable[[Callable[[], bool], Callable[[P], None] | None], R]


class _BatchReports[P]:
    """Keep live previews in start order, independent of task finish order."""

    def __init__(
        self, stop: Callable[[], bool], poll: Callable[[], None], progress: Callable[[P], None] | None
    ) -> None:
        self._poll = poll
        self._progress = progress
        self._stop = stop
        self._streams: deque[SimpleQueue[P | None]] = deque()

    def bind[R](self, task: ReportingTask[R, P]) -> Callable[[], R]:
        if self._progress is None:
            return partial(task, self._stop, None)
        stream: SimpleQueue[P | None] = SimpleQueue()
        self._streams.append(stream)

        def run() -> R:
            result = task(self._stop, stream.put)
            stream.put(None)
            return result

        return run

    def poll(self) -> None:
        self._poll()
        while self._streams:
            try:
                value = self._streams[0].get_nowait()
            except Empty:
                return
            if value is None:
                self._streams.popleft()
            elif self._progress is not None:
                self._progress(value)
                self._poll()


class OrderedTaskRunner:
    """Run independent callables concurrently and observe them in input order."""

    def __init__(self, max_workers: int) -> None:
        if isinstance(max_workers, bool) or not isinstance(max_workers, int) or max_workers < 1:
            raise ValueError("max_workers must be a positive integer")
        self._max_workers = max_workers
        self._executor = (
            None
            if max_workers == 1
            else ThreadPoolExecutor(
                max_workers=max_workers,
                thread_name_prefix="xrr-fit-local",
            )
        )
        self._lock = Lock()
        self._active: tuple[Future[object], ...] = ()
        self._running = False
        self._cancel_requested = Event()
        self._closed = False

    @property
    def max_workers(self) -> int:
        """The actual allocation, which may be smaller than the job budget."""
        return self._max_workers

    def __enter__(self) -> OrderedTaskRunner:
        return self

    def __exit__(self, _exc_type, _exc, _traceback) -> None:
        self.close()

    def _begin(self) -> None:
        with self._lock:
            if self._closed:
                raise RuntimeError("ordered task runner is closed")
            if self._running:
                raise RuntimeError("ordered task runner is already running")
            self._running = True
            self._cancel_requested.clear()

    def _finish(self) -> bool:
        """Close the cancellation window atomically with the transition to idle."""
        with self._lock:
            self._active = ()
            self._running = False
            return self._cancel_requested.is_set()

    def _check_cancelled(self) -> None:
        if self._cancel_requested.is_set():
            raise CancelledError()

    def _poll(self, poll: Callable[[], None] | None) -> None:
        self._check_cancelled()
        if poll is not None:
            poll()
            self._check_cancelled()

    @staticmethod
    def _validated_tasks(
        tasks: Iterable[Callable[[], T]],
        completed: Callable[[int, T], None] | None,
    ) -> tuple[Callable[[], T], ...]:
        values = tuple(tasks)
        if any(not callable(task) for task in values):
            raise TypeError("ordered tasks must be callable")
        if completed is not None and not callable(completed):
            raise TypeError("completed callback must be callable")
        return values

    def _run_inline(
        self,
        tasks: tuple[Callable[[], T], ...],
        completed: Callable[[int, T], None] | None,
        poll: Callable[[], None] | None,
    ) -> tuple[T, ...]:
        results = []
        for index, task in enumerate(tasks):
            self._check_cancelled()
            value = task()
            self._poll(poll)
            results.append(value)
            if completed is not None:
                completed(index, value)
        return tuple(results)

    @staticmethod
    def _cancel_and_drain(futures: tuple[Future[T], ...]) -> None:
        # A skipped batch must not outlive its search scope or overlap a retry.
        for future in futures:
            future.cancel()
        wait([future for future in futures if not future.done()])

    def _submit(
        self,
        index: int,
        task: Callable[[], T],
        completed_positions: SimpleQueue[int],
        active: dict[int, Future[T]],
        failed: Event,
    ) -> None:
        if self._executor is None:
            raise RuntimeError("threaded execution requires an executor")
        self._check_cancelled()
        if failed.is_set():
            return

        def observed_task() -> T:
            try:
                self._check_cancelled()
                if failed.is_set():
                    raise CancelledError()
                value = task()
            except BaseException:
                # Queue the cause before a not-yet-started peer can report cancellation.
                completed_positions.put(index)
                failed.set()
                raise
            completed_positions.put(index)
            return value

        future = self._executor.submit(observed_task)
        active[index] = future
        future.add_done_callback(lambda value: completed_positions.put(index) if value.cancelled() else None)
        with self._lock:
            self._active = tuple(active.values())
        self._check_cancelled()

    def _next_completed(self, positions: SimpleQueue[int], poll: Callable[[], None] | None) -> int:
        if poll is None:
            return positions.get()
        while True:
            try:
                return positions.get(timeout=POLL_SECONDS)
            except Empty:
                self._poll(poll)

    def _run_threaded(
        self,
        tasks: tuple[Callable[[], T], ...],
        completed: Callable[[int, T], None] | None,
        poll: Callable[[], None] | None,
    ) -> tuple[T, ...]:
        completed_positions: SimpleQueue[int] = SimpleQueue()
        failed = Event()
        active: dict[int, Future[T]] = {}
        results: list[T | None] = [None] * len(tasks)
        pending = iter(enumerate(tasks))
        try:
            for _ in range(min(self.max_workers, len(tasks))):
                self._submit(*next(pending), completed_positions, active, failed)
            while active:
                index = self._next_completed(completed_positions, poll)
                value = active.pop(index).result()
                self._poll(poll)
                results[index] = value
                if completed is not None:
                    completed(index, value)
                if (item := next(pending, None)) is not None:
                    self._submit(*item, completed_positions, active, failed)
        except BaseException:
            # Stop cooperative solvers before waiting; preserve the first failure.
            self._cancel_requested.set()
            self._cancel_and_drain(tuple(active.values()))
            raise
        return tuple(cast(T, value) for value in results)

    def run(
        self,
        tasks: Iterable[Callable[[], T]],
        completed: Callable[[int, T], None] | None = None,
        *,
        poll: Callable[[], None] | None = None,
    ) -> tuple[T, ...]:
        """Publish in finish order; only the caller polls interactive controls."""
        values = self._validated_tasks(tasks, completed)
        self._begin()
        try:
            run = self._run_inline if self._executor is None else self._run_threaded
            results = run(values, completed, poll)
        finally:
            cancelled = self._finish()
        if cancelled:
            raise CancelledError()
        return results

    def run_reporting[R, P](
        self,
        tasks: tuple[ReportingTask[R, P], ...],
        *,
        poll: Callable[[], None],
        progress: Callable[[P], None] | None,
    ) -> tuple[R, ...]:
        """Run cooperative tasks on the same pool, with caller-owned controls."""
        reports = _BatchReports(self._cancel_requested.is_set, partial(self._poll, poll), progress)
        return self.run(tuple(reports.bind(task) for task in tasks), poll=reports.poll)

    def cancel(self) -> None:
        """Cancel every task in the current batch that has not started."""
        with self._lock:
            if not self._running:
                return
            self._cancel_requested.set()
            futures = self._active
        for future in futures:
            future.cancel()

    def close(self) -> None:
        """Release thread resources after cancelling queued work."""
        with self._lock:
            if self._closed:
                return
            self._closed = True
            self._cancel_requested.set()
            futures = self._active
            executor = self._executor
        for future in futures:
            future.cancel()
        if executor is not None:
            executor.shutdown(wait=True, cancel_futures=True)
