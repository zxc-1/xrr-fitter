"""Cancellation and failures at the boundary between scoring and publication."""

from __future__ import annotations

from concurrent.futures import CancelledError
from threading import Event

import pytest


@pytest.mark.parametrize("workers", (1, 2, 4, 8))
def test_cancel_from_final_poll_prevents_publication_and_allows_retry(workers):
    from xrr_fitter.services.parallel import OrderedTaskRunner

    published = []
    with OrderedTaskRunner(workers) as runner:
        with pytest.raises(CancelledError):
            runner.run((lambda: 5,), completed=lambda *item: published.append(item), poll=runner.cancel)
        assert published == []
        assert runner.run((lambda: 7,)) == (7,)


@pytest.mark.parametrize("workers", (1, 2))
def test_cancel_inside_last_completion_does_not_return_a_successful_batch(workers):
    from xrr_fitter.services.parallel import OrderedTaskRunner

    with OrderedTaskRunner(workers) as runner:
        with pytest.raises(CancelledError):
            runner.run((lambda: 1,), completed=lambda _index, _value: runner.cancel())
        assert runner.run((lambda: 2,)) == (2,)


@pytest.mark.parametrize("workers", (1, 2))
def test_cancel_from_first_preview_suppresses_buffered_previews(workers):
    from xrr_fitter.services.parallel import OrderedTaskRunner

    published = []

    def report(_stop, emit):
        emit(1)
        emit(2)

    with OrderedTaskRunner(workers) as runner:

        def publish(value):
            published.append(value)
            runner.cancel()

        with pytest.raises(CancelledError):
            runner.run_reporting((report,), poll=lambda: None, progress=publish)
        assert published == [1]
        assert runner.run(()) == ()


def test_failure_while_publishing_a_success_stops_replenishing_the_pool(monkeypatch):
    from xrr_fitter.services import parallel

    publishing, failed = Event(), Event()
    cause = ValueError("second task failed")
    submitted = []
    submit = parallel.ThreadPoolExecutor.submit

    def observe(executor, task):
        future = submit(executor, task)
        submitted.append(future)
        if len(submitted) == 2:
            future.add_done_callback(lambda _: failed.set())
        return future

    def fail():
        assert publishing.wait(3)
        raise cause

    def publish(index, value):
        assert (index, value) == (0, "first")
        publishing.set()
        assert failed.wait(3)

    monkeypatch.setattr(parallel.ThreadPoolExecutor, "submit", observe)
    with parallel.OrderedTaskRunner(2) as runner:
        with pytest.raises(ValueError) as caught:
            runner.run((lambda: "first", fail, lambda: "queued"), completed=publish)
        assert caught.value is cause
        assert len(submitted) == 2
        assert runner.run((lambda: 1,)) == (1,)
