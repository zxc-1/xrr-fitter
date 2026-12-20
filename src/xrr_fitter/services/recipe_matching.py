"""Pure matching and starting-value helpers shared by manual and automatic fits."""

from __future__ import annotations

import json
from hashlib import sha256
from math import isfinite
from typing import Any


def rank_current(rows: list[tuple[str, float]] | tuple[tuple[str, float], ...]) -> tuple[str, ...]:
    valid = [(cost, key) for key, cost in rows if isfinite(cost) and cost >= 0]
    return tuple(key for cost, key in sorted(valid, key=lambda item: (item[0], item[1])))


def fill_defaults(
    current: dict[str, float],
    record: dict[str, float],
    *,
    allowed: set[str],
    sources: dict[str, str | None] | None = None,
) -> dict[str, float]:
    return {
        key: record[key]
        if key in allowed and key in record and (sources is None or sources.get(key) == "default")
        else value
        for key, value in current.items()
    }


def physical_signature(value: dict[str, Any]) -> str:
    free = set(value.get("free_parameters", ()))

    def normalize_leaf(item: Any, path: str) -> Any:
        if path.startswith("parameters.") and path.removeprefix("parameters.") in free:
            return "<free>"
        return item

    def normalize(item: Any, path: str = "") -> Any:
        if isinstance(item, dict):
            return normalize_mapping(item, path)
        if isinstance(item, (tuple, list)):
            return [normalize(child, path) for child in item]
        return normalize_leaf(item, path)

    def normalize_mapping(item: dict[str, Any], path: str) -> dict[str, Any]:
        return {
            key: normalize(child, f"{path}.{key}" if path else key)
            for key, child in sorted(item.items())
            if key not in {"import_batch_id", "automatic_group_id"}
        }

    normalized = normalize(value)
    return sha256(
        json.dumps(normalized, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
    ).hexdigest()


def compatible_candidates(records, *, signature: str, signatures) -> tuple:
    return tuple(record for record in records if signatures(record) == signature)


def score_candidates(candidates, *, score) -> tuple:
    return tuple(
        candidates[index]
        for index in sorted(range(len(candidates)), key=lambda index: (score(candidates[index]), index))
    )
