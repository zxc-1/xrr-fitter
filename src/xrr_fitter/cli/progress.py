"""Human-readable and JSON Lines renderings of fit progress."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from math import isfinite

import xrr_fitter.api as api

SEARCH_STAGES = {"local", "multistart", "A", "B", "C", "D", "E"}


def _owners(event: api.FitProgress) -> Iterator[str]:
    if event.decision is not None:
        yield from event.decision.members
        return
    if event.dataset_id is not None:
        yield event.dataset_id
    for member, _ in event.dataset_objectives or ():
        yield member


class SearchTrace:
    """Track current-invocation work by event group and by individual owner.

    A joint event can follow different single-point prefits. Its group path
    must not give one member credit for another member's earlier search.
    """

    def __init__(self, sink: Callable[..., None], **context: object) -> None:
        self._sink = sink
        self.context = context
        self._stages: dict[str, dict[str, None]] = {}
        self._groups: dict[tuple[str, ...], dict[str, None]] = {}

    def __call__(self, event: api.FitProgress) -> None:
        members = tuple(dict.fromkeys(_owners(event)))
        if members and event.completed and event.stage in SEARCH_STAGES:
            self._groups.setdefault(members, {})[event.stage] = None
            for owner in members:
                self._stages.setdefault(owner, {})[event.stage] = None
        if not self.context:
            self._sink(event)
            return
        decision = event.decision
        self._sink(
            event,
            **self.context,
            members=members,
            executed_stages=list(self._groups.get(members, ())),
            reasons=list(decision.reasons) if decision else [],
            **({"decision": decision.summary()} if decision else {}),
        )

    def stages_for(self, dataset_id: str) -> list[str]:
        return list(self._stages.get(dataset_id, {}))


def _objective(value: float) -> float | None:
    return value if isfinite(value) else None


def render_text(progress: api.FitProgress, **context) -> str:
    """Render one progress event as a single human-readable line."""
    dataset = progress.dataset_id or "-"
    objective = _objective(progress.best_objective)
    best = "-" if objective is None else f"{objective:.6g}"
    line = f"[{dataset}] 阶段 {progress.stage} {progress.completed}/{progress.total} best={best} {progress.message}"
    if context:
        line += " " + search_text(context)
    return line


def search_text(context) -> str:
    """Use the same labels for live work and the final per-dataset report."""
    scope = ",".join(context["scope"]) or "-"
    members = ",".join(context["members"]) or "-"
    path = " -> ".join(context["executed_stages"]) or "-"
    route = "自动" if context["automatic"] else "手动"
    return (
        f"范围={scope} 实际成员={members} 入口={route} 批量={context['batch_fit_mode']} "
        f"策略={context['strategy']} 实算路径={path}"
    )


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
