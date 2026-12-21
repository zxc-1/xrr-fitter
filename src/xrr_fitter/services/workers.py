"""Spawn process, queue protocol, cancellation, and worker lifecycle owner.

Child processes emit ordered progress, checkpoint, terminal, and stopped events;
the parent validates that protocol before exposing immutable operation values.
Checkpoint persistence stays in the worker so every published snapshot matches
the bytes available for crash recovery.
"""

from __future__ import annotations

import multiprocessing
import traceback as traceback_module
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from queue import Empty
from time import monotonic

from xrr_fitter.io.fit_history import HistoryStore, PublicationKey
from xrr_fitter.model.analysis import McmcConfig
from xrr_fitter.model.operations import OperationError, OperationEvent
from xrr_fitter.model.project import XrrProject
from xrr_fitter.services.batch_routing import resolve_fit
from xrr_fitter.services.fitting import (
    automatic_worker_handler,
    build_cancellation_probe,
    fit_worker_handler,
    mcmc_worker_handler,
    pause_aware_probe,
)
from xrr_fitter.services.projects import save_project
from xrr_fitter.services.recipe_execution import PendingFit

TERMINAL_KINDS = frozenset({"fit_result", "mcmc_result", "cancelled", "error"})
PAYLOAD_KINDS = frozenset({"progress", "checkpoint", *TERMINAL_KINDS, "stopped"})
FORCE_KILL_AFTER_SECONDS = 0.5


@dataclass(frozen=True, slots=True)
class _FitJobRequest:
    project: XrrProject
    checkpoint_path: str | None
    store: HistoryStore
    multistart_once: bool = False


@dataclass(frozen=True, slots=True)
class _AutomaticFitJobRequest:
    project: XrrProject
    import_batch_id: str | None
    checkpoint_path: str | None
    store: HistoryStore


@dataclass(frozen=True, slots=True)
class _McmcJobRequest:
    project: XrrProject
    dataset_id: str
    candidate_id: str
    config: McmcConfig


def _operation_error(error: BaseException) -> OperationError:
    return OperationError(
        type(error).__name__,
        str(error) or type(error).__name__,
        traceback_module.format_exc(),
    )


# 暂停/跳过探针的实现住在 ``services.fitting``：抛 ``StageSkipped`` 是一次对 ``fit`` 的
# 依赖，而架构门禁只允许那一个模块跨过去。这里留两个入口，进程边界的读者不必换地方找。
def _pause_aware_probe(cancellation, pause, skip=None, **kwargs):
    return pause_aware_probe(cancellation, pause, skip, **kwargs)


def _probe(cancellation, pause, skip=None):
    return build_cancellation_probe(cancellation, pause, skip)


def _put(queue, kind: str, payload) -> None:
    queue.put((kind, payload))


def _run_fit_worker(request: _FitJobRequest, queue, cancellation, pause=None, skip=None) -> None:
    try:

        def progress(value) -> None:
            _put(queue, "progress", value)

        def checkpoint(value) -> None:
            if request.checkpoint_path is not None:
                save_project(value, request.checkpoint_path)
            _put(queue, "checkpoint", value)

        pending = []
        result = fit_worker_handler(
            request.project,
            progress,
            checkpoint,
            _probe(cancellation, pause, skip),
            store=request.store,
            pending=pending,
            multistart_once=request.multistart_once,
        )
        if result.cancelled:
            _put(queue, "cancelled", "requested")
        else:
            _put(queue, "fit_result", PendingFit(result, tuple(pending)))
    except BaseException as error:
        _put(queue, "error", _operation_error(error))
    finally:
        _put(queue, "stopped", None)


def _run_automatic_fit_worker(
    request: _AutomaticFitJobRequest,
    queue,
    cancellation,
    pause=None,
    skip=None,
) -> None:
    try:

        def progress(value) -> None:
            _put(queue, "progress", value)

        def checkpoint(value) -> None:
            if request.checkpoint_path is not None:
                save_project(value, request.checkpoint_path)
            _put(queue, "checkpoint", value)

        pending = []
        result = automatic_worker_handler(
            request.project,
            request.import_batch_id,
            progress,
            checkpoint,
            _probe(cancellation, pause, skip),
            store=request.store,
            pending=pending,
        )
        if result.cancelled:
            _put(queue, "cancelled", "requested")
        else:
            _put(queue, "fit_result", PendingFit(result, tuple(pending)))
    except BaseException as error:
        _put(queue, "error", _operation_error(error))
    finally:
        _put(queue, "stopped", None)


def _run_mcmc_worker(request: _McmcJobRequest, queue, cancellation, pause=None, skip=None) -> None:
    try:
        result = mcmc_worker_handler(
            request.project,
            request.dataset_id,
            request.candidate_id,
            request.config,
            lambda value: _put(queue, "progress", value),
            _probe(cancellation, pause, skip),
        )
        _put(queue, "mcmc_result", result)
    except BaseException as error:
        if type(error).__name__ in {"SearchCancelled", "InterruptedError"}:
            _put(queue, "cancelled", "requested")
        else:
            _put(queue, "error", _operation_error(error))
    finally:
        _put(queue, "stopped", None)


def _protocol_error(message: str) -> OperationError:
    return OperationError(
        "WorkerProtocolError",
        message,
        "worker protocol validation failed",
    )


def _event(sequence: int, kind: str, payload) -> OperationEvent:
    if kind == "stopped":
        return OperationEvent(sequence, kind)
    return OperationEvent(sequence, kind, **{kind if kind != "cancelled" else "cancellation": payload})


def _exclude_published_history(root: Path, publications: tuple[tuple[str, PublicationKey], ...]) -> tuple[str, ...]:
    # Searching for initial values can be off even when archiving is on.
    # Use the original library with management access, independent of later settings.
    store = HistoryStore(root)
    warnings = []
    for record_id, publication in publications:
        try:
            # A user may have already excluded or removed the record in the
            # history dialog. Both leave nothing eligible for undo to withdraw.
            store.exclude_publication(record_id, publication)
        except (OSError, TypeError, ValueError) as error:
            detail = str(error).replace(str(root), "<history>")
            warnings.append(f"{record_id}：{detail}")
    return tuple(warnings)


class OperationJob:
    """One concrete process job with a validated event stream."""

    def __init__(self, process, queue, cancellation, pause=None, skip=None, *, store=None) -> None:
        self._process = process
        self._queue = queue
        self._cancellation = cancellation
        self._pause = pause
        self._skip = skip
        self._sequence = 0
        self._pending_terminal: tuple[str, object] | None = None
        self._protocol_failed = False
        self._stop_received = False
        self._stopped = False
        self._force_started: float | None = None
        self._closed = False
        self._store = store
        self._pending_fit = None
        self._confirmed_fit = None
        self._fit_history_undo: Callable[[], tuple[str, ...]] | None = None
        self._cancel_requested = False

    @property
    def pid(self) -> int:
        value = self._process.pid
        if not isinstance(value, int):
            raise RuntimeError("worker process has no pid")
        return value

    @property
    def is_running(self) -> bool:
        return not self._stopped

    def _append(self, events: list[OperationEvent], kind: str, payload=None) -> None:
        events.append(_event(self._sequence, kind, payload))
        self._sequence += 1

    def _fail_protocol(self, events: list[OperationEvent], message: str) -> None:
        del events
        if not self._protocol_failed:
            self._pending_terminal = ("error", _protocol_error(message))
            self._protocol_failed = True
        if self._process.is_alive():
            if self._force_started is None:
                self._force_started = monotonic()
            self._process.terminate()

    def _accept_message(self, events: list[OperationEvent], message) -> None:
        if self._protocol_failed:
            return
        if not isinstance(message, tuple) or len(message) != 2:
            self._fail_protocol(events, f"malformed worker message: {message!r}")
            return
        kind, payload = message
        if kind not in PAYLOAD_KINDS:
            self._fail_protocol(events, f"unexpected worker event kind: {kind!r}")
            return
        if kind == "stopped":
            self._accept_stopped(events, payload)
            return
        self._accept_payload(events, kind, payload)

    def _accept_stopped(self, events: list[OperationEvent], payload) -> None:
        if payload is not None or self._pending_terminal is None:
            self._fail_protocol(events, "stopped must follow one terminal event")
            return
        if self._stop_received:
            self._fail_protocol(events, "stopped event must occur exactly once")
            return
        self._stop_received = True

    def _accept_payload(self, events: list[OperationEvent], kind: str, payload) -> None:
        if self._pending_terminal is not None:
            self._fail_protocol(events, f"event after terminal: {kind}")
            return
        try:
            if kind in TERMINAL_KINDS:
                if kind == "fit_result" and isinstance(payload, PendingFit):
                    self._pending_fit = payload
                    payload = payload.result
                _event(self._sequence, kind, payload)
                self._pending_terminal = (kind, payload)
            else:
                self._append(events, kind, payload)
        except (TypeError, ValueError) as error:
            self._fail_protocol(events, f"invalid {kind} payload: {error}")

    def _drain(self, events: list[OperationEvent]) -> None:
        while True:
            try:
                message = self._queue.get_nowait()
            except Empty:
                return
            except (EOFError, OSError) as error:
                self._fail_protocol(events, f"worker queue failed: {error}")
                return
            self._accept_message(events, message)

    def _advance_force_stop(self) -> None:
        if self._force_started is None or not self._process.is_alive():
            return
        if monotonic() - self._force_started >= FORCE_KILL_AFTER_SECONDS:
            self._process.kill()

    def _finish_exited(self, events: list[OperationEvent]) -> None:
        if self._process.is_alive():
            return
        self._process.join(timeout=0)
        self._drain(events)
        terminal = self._terminal_after_exit()
        if terminal[0] != "fit_result":
            self._pending_fit = None
        self._append(events, terminal[0], terminal[1])
        if not self._stopped:
            self._append(events, "stopped")
            self._stopped = True

    def _terminal_after_exit(self) -> tuple[str, object]:
        if self._protocol_failed:
            assert self._pending_terminal is not None
            return self._pending_terminal
        if self._force_started is not None and self._pending_terminal is None:
            return "cancelled", "force_stop"
        if self._pending_terminal is None:
            return (
                "error",
                _protocol_error(f"worker exited without terminal event: {self._process.exitcode}"),
            )
        if not self._stop_received:
            return (
                "error",
                _protocol_error(f"worker exited without stopped event: {self._process.exitcode}"),
            )
        if self._process.exitcode != 0:
            return (
                "error",
                _protocol_error(f"worker exited with unexpected exit status {self._process.exitcode}"),
            )
        if self._cancel_requested and self._pending_terminal[0] == "fit_result":
            return "cancelled", "requested"
        return self._pending_terminal

    def accept_fit_result(self, result):
        """Publish history once, only after the caller has adopted this job's result.

        A terminal event still has to pass document projection. Until acceptance
        neither the library nor an undo step should claim the pending records.
        Repeated acceptance returns the same result and keeps the first receipt.
        """
        pending = self._pending_fit
        if self._closed or not self._stopped or pending is None or pending.result is not result:
            raise ValueError("expected this job's accepted terminal fit result")
        if self._confirmed_fit is None:
            # Another writer can win publication of the same record. Only the
            # store's successful insert gives this job ownership for undo.
            publications: list[tuple[str, PublicationKey]] = []
            self._confirmed_fit = pending.publish(self._store, publications=publications)
            if publications:
                self._fit_history_undo = partial(
                    _exclude_published_history, self._store.root.absolute(), tuple(publications)
                )
        return self._confirmed_fit

    @property
    def fit_history_undo(self) -> Callable[[], tuple[str, ...]] | None:
        """Return the accepted fit's withdrawal action, or None if it created no records.

        The action survives close() without retaining the job or its result arrays.
        Calling it returns one warning per failed exclusion so a bad record does
        not prevent the remaining members of an independent batch being withdrawn.
        """
        return self._fit_history_undo

    def poll(self) -> tuple[OperationEvent, ...]:
        """Return all currently available events without blocking."""
        if self._closed:
            raise RuntimeError("operation job is closed")
        if self._stopped:
            return ()
        events: list[OperationEvent] = []
        self._drain(events)
        self._advance_force_stop()
        self._finish_exited(events)
        return tuple(events)

    @property
    def is_paused(self) -> bool:
        return self._pause is not None and bool(self._pause.is_set())

    def pause(self) -> None:
        """让 worker 在下一个阶段边界停住，已跑完的阶段和当前最优都留着。"""
        if self._pause is not None and self.is_running:
            self._pause.set()

    def resume(self) -> None:
        if self._pause is not None:
            self._pause.clear()

    def skip_stage(self) -> None:
        """作废当前这一个阶段，搜索接着往下跑；已跑完的阶段与候选都留着。"""
        if self._skip is not None and self.is_running:
            self._skip.set()

    def cancel(self) -> None:
        # 暂停中按停止：先放开停车点，否则 worker 永远走不到听见取消的那一步。
        self.resume()
        if self.is_running:
            self._cancel_requested = True
            self._cancellation.set()

    def force_stop(self) -> None:
        if not self.is_running or self._force_started is not None:
            return
        self._cancel_requested = True
        self._cancellation.set()
        self._force_started = monotonic()
        if self._process.is_alive():
            self._process.terminate()

    def close(self) -> None:
        if self.is_running:
            raise RuntimeError("cannot close a running operation job")
        if self._closed:
            return
        self._queue.close()
        self._queue.join_thread()
        self._process.close()
        self._pending_fit = None
        self._confirmed_fit = None
        self._closed = True


def _spawn_context():
    return multiprocessing.get_context("spawn")


def _start(target, request) -> OperationJob:
    context = _spawn_context()
    queue = context.Queue()
    cancellation = context.Event()
    pause = context.Event()
    skip = context.Event()
    process = context.Process(target=target, args=(request, queue, cancellation, pause, skip))
    try:
        process.start()
    except BaseException:
        queue.close()
        queue.join_thread()
        try:
            process.close()
        except ValueError:
            pass
        raise
    store = None if isinstance(request, _McmcJobRequest) else request.store
    return OperationJob(process, queue, cancellation, pause, skip, store=store)


def start_fit_job(
    project: XrrProject,
    checkpoint_path: str | Path | None = None,
    *,
    strategy: str | None = None,
    batch_fit_mode: str | None = None,
    history_read: bool = True,
    history_write: bool = True,
    multistart_once: bool = False,
) -> OperationJob:
    project, automatic = resolve_fit(project, strategy=strategy, batch_fit_mode=batch_fit_mode)
    if not isinstance(multistart_once, bool):
        raise TypeError("multistart_once must be a bool")
    if multistart_once and (
        automatic
        or project.fit_config.effective_strategy(False) != "local"
        or any(dataset.checkpoint is not None for dataset in project.datasets)
    ):
        raise ValueError("multistart_once requires a fresh manual local fit")
    if automatic:
        return start_automatic_fit_job(
            project, checkpoint_path=checkpoint_path, history_read=history_read, history_write=history_write
        )
    path = None if checkpoint_path is None else str(checkpoint_path)
    store = HistoryStore.from_environment(read_enabled=history_read, write_enabled=history_write)
    return _start(_run_fit_worker, _FitJobRequest(project, path, store, multistart_once))


def start_automatic_fit_job(
    project: XrrProject,
    import_batch_id: str | None = None,
    checkpoint_path: str | Path | None = None,
    *,
    strategy: str | None = None,
    batch_fit_mode: str | None = None,
    history_read: bool = True,
    history_write: bool = True,
) -> OperationJob:
    project, _ = resolve_fit(project, automatic=True, strategy=strategy, batch_fit_mode=batch_fit_mode)
    path = None if checkpoint_path is None else str(checkpoint_path)
    store = HistoryStore.from_environment(read_enabled=history_read, write_enabled=history_write)
    request = _AutomaticFitJobRequest(project, import_batch_id, path, store)
    return _start(_run_automatic_fit_worker, request)


def start_mcmc_job(
    project: XrrProject,
    dataset_id: str,
    candidate_id: str,
    config: McmcConfig,
) -> OperationJob:
    return _start(
        _run_mcmc_worker,
        _McmcJobRequest(project, dataset_id, candidate_id, config),
    )
