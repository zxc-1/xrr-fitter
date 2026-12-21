"""Candidate ranking and intensity diagnostics for the offline resolution study."""

from __future__ import annotations

import numpy as np

from xrr_fitter.evaluation_objective import log_residuals, robust_log_cost

R_FLOOR = 1e-12
# Stage E admits population_starts[:4] in addition to non-population incumbents.
LOCAL_SLOTS = 4


def ranking(exact_scores, approximate_scores, k: int, *, ids=None) -> dict:
    exact = np.asarray(exact_scores, dtype=float)
    approximate = np.asarray(approximate_scores, dtype=float)
    if exact.ndim != 1 or exact.shape != approximate.shape or not np.all(np.isfinite([exact, approximate])):
        raise ValueError("candidate scores must be matching finite one-dimensional arrays")
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)) or not 1 <= k <= exact.size:
        raise ValueError("candidate_top_k must be within the candidate count")
    labels = np.arange(exact.size) if ids is None else np.asarray(ids)
    if labels.shape != exact.shape or np.unique(labels).size != exact.size:
        raise ValueError("candidate IDs must be unique and aligned")
    # Candidate order is the deterministic tie breaker, also for the eligible subset.
    first = np.argsort(exact, kind="stable")
    second = np.argsort(approximate, kind="stable")
    exact_top = labels[first[:k]].tolist()
    approximate_top = labels[second[:k]].tolist()
    retained = len(set(exact_top) & set(approximate_top))
    second_ranks = np.argsort(second)
    return {
        "k": int(k),
        "count": int(exact.size),
        "exact_top_ids": exact_top,
        "approximate_top_ids": approximate_top,
        "retained": retained,
        "retention_fraction": float(retained / k),
        "exact_winner_approximate_rank": int(second_ranks[first[0]] + 1),
        "mean_absolute_rank_change": float(np.mean(np.abs(np.argsort(first) - second_ranks))),
        "max_absolute_score_error": float(np.max(np.abs(exact - approximate))),
    }


def rank_rows(rows: list[dict]) -> dict | None:
    if len(rows) < LOCAL_SLOTS:
        return None
    return ranking(
        [row["exact_score"] for row in rows],
        [row["approximate_score"] for row in rows],
        LOCAL_SLOTS,
        ids=[row["id"] for row in rows],
    )


def objective(curve: np.ndarray, observed: np.ndarray, mask: np.ndarray) -> float:
    delta = log_residuals(curve[mask], observed[mask], R_FLOOR)
    return robust_log_cost(delta, np.ones_like(delta))


def region_error(exact: np.ndarray, approximate: np.ndarray, observed: np.ndarray, mask: np.ndarray) -> dict:
    first, second, measured = exact[mask], approximate[mask], observed[mask]
    delta = log_residuals(first, measured, R_FLOOR)
    screened = log_residuals(second, measured, R_FLOOR)
    return {
        "points": int(first.size),
        "max_absolute_error": float(np.max(np.abs(first - second))),
        "max_relative_error": float(np.max(np.abs(first - second) / np.maximum(first, R_FLOOR))),
        "max_log10_error": float(np.max(np.abs(delta - screened))),
        "exact_log_rms": float(np.sqrt(np.mean(delta**2))),
        "approximate_log_rms": float(np.sqrt(np.mean(screened**2))),
    }


def region_masks(q: np.ndarray, ideal: np.ndarray, mask: np.ndarray, critical: float, bragg: float) -> dict:
    """Fix regions on the control stack before scoring any trial thickness or width."""
    distance = np.abs(q - bragg)
    after_lobes = np.flatnonzero(mask & (q > bragg + 0.015) & (q < 0.15))
    valley = q[after_lobes[np.argmin(ideal[after_lobes])]]
    return {
        "critical": mask & (np.abs(q - critical) <= 0.004),
        "bragg_main": mask & (distance <= 0.0045),
        "sidelobes": mask & (distance > 0.0045) & (distance <= 0.014),
        "valley": mask & (np.abs(q - valley) <= 0.002),
    }


def region_summary(q: np.ndarray, masks: dict, eligible: list[dict]) -> dict:
    """Report worst per-candidate metrics, excluding exact fallbacks and duplicates."""
    if not eligible:
        return {}
    result = {}
    for name, selected in masks.items():
        metrics = [row["regions"][name] for row in eligible]
        result[name] = {
            "q_min": float(q[selected].min()),
            "q_max": float(q[selected].max()),
            **{key: max(item[key] for item in metrics) for key in metrics[0]},
        }
    return result
