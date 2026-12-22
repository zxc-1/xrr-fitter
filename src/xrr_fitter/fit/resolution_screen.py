"""Transient screening decisions and finalist selection for stages A, B and E."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

import numpy as np

from xrr_fitter.model.fit_intent import GRID_GH

_EXACT_PREFIX = f"{GRID_GH}:exact:"


def stage_a_reason(decision: str) -> str:
    """Mark only temporary starts. Every published row gets a fresh exact status."""
    return decision if decision == GRID_GH else _EXACT_PREFIX + decision


def stage_a_counts(evaluated) -> Counter[str]:
    return Counter(
        candidate.stop_reason.removeprefix(_EXACT_PREFIX)
        for _start, candidate in evaluated
        if candidate.stop_reason == GRID_GH or candidate.stop_reason.startswith(_EXACT_PREFIX)
    )


def review_reason(counts: dict[str, int], reason: str) -> str:
    """Keep exact-cache provenance and the per-search decision counts together."""
    if not counts:
        return reason
    details = [f"used={counts.get(GRID_GH, 0)}"]
    details.extend(f"{key}={n}" for key, n in sorted(counts.items()) if key != GRID_GH)
    return f"{GRID_GH}:{','.join(details)}:{reason}"


def distinct_indices(units: np.ndarray, ranked: Iterable[int], limit: int | None = None) -> tuple[int, ...]:
    """Keep the first occurrence of each vector without rounding nearby points."""
    selected = {}
    for index in ranked:
        selected.setdefault(tuple(units[index]), index)
        if len(selected) == limit:
            break
    return tuple(selected.values())


def expanded_indices(units, costs, candidate_ids, mandatory):
    """Protect eight distinct leaders in addition to diversity and declared starts."""
    ranked = sorted(range(len(units)), key=lambda i: (costs[i], candidate_ids[i]))
    leaders = distinct_indices(units, ranked, limit=8)
    return tuple(dict.fromkeys((*mandatory, *leaders)))
