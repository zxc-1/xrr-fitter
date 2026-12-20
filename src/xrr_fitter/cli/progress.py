"""Human-readable and JSON Lines renderings of fit progress."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from math import isfinite

import xrr_fitter.api as api

SEARCH_STAGES = {"local", "multistart", "A", "B", "C", "D", "E"}


def _owners(event: api.FitProgress) -> Iterator[str]:
    if event.dataset_id is not None:
        yield event.dataset_id
    for member, _ in event.dataset_objectives or ():
        yield member


class SearchTrace:
    """Forward progress and retain only search work observed in this invocation."""

    def __init__(self, sink: Callable[[api.FitProgress], None]) -> None:
        self._sink = sink
        self._stages: dict[str, dict[str, None]] = {}

    def __call__(self, event: api.FitProgress) -> None:
        self._sink(event)
        if event.completed and event.stage in SEARCH_STAGES:
            for owner in _owners(event):
                self._stages.setdefault(owner, {})[event.stage] = None

    def stages_for(self, dataset_id: str) -> list[str]:
        return list(self._stages.get(dataset_id, {}))


def _objective(value: float) -> float | None:
    return value if isfinite(value) else None


def render_text(progress: api.FitProgress) -> str:
    """Render one progress event as a single human-readable line."""
    dataset = progress.dataset_id or "-"
    objective = _objective(progress.best_objective)
    best = "-" if objective is None else f"{objective:.6g}"
    return f"[{dataset}] 阶段 {progress.stage} {progress.completed}/{progress.total} best={best} {progress.message}"


def render_json(progress: api.FitProgress, **context: object) -> str:
    """Render one progress event as a single JSON Lines record."""
    return json.dumps(
        {
            "dataset_id": progress.dataset_id,
            "stage": progress.stage,
            "completed": progress.completed,
            "total": progress.total,
            "best_objective": _objective(progress.best_objective),
            "message": progress.message,
            **context,
        },
        ensure_ascii=False,
        sort_keys=True,
    )
