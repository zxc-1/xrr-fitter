"""Small, anonymous curve summaries used to shortlist recipe history."""

from __future__ import annotations

from math import isfinite, log10, pi
from statistics import median


def summarize_curve(q_values, intensities) -> dict:
    points = _valid_points(q_values, intensities)
    if not points:
        return {
            "q_min": None,
            "q_max": None,
            "fringe_scale": None,
            "period_candidates": (),
            "feature_confidence": 0.0,
        }
    q_values = [point[0] for point in points]
    scale, confidence = _fringe_summary(points)
    periods = (float(2 * pi / scale),) if scale is not None and scale > 0 else ()
    return {
        "q_min": q_values[0],
        "q_max": q_values[-1],
        "fringe_scale": None if scale is None else float(scale),
        "period_candidates": periods,
        "feature_confidence": float(confidence),
    }


def _valid_points(q_values, intensities):
    points = []
    for q, intensity in zip(q_values, intensities, strict=True):
        q, intensity = float(q), float(intensity)
        if isfinite(q) and isfinite(intensity) and intensity > 0:
            points.append((q, intensity))
    return sorted(points)


def _fringe_summary(points):
    peaks = _local_peaks(points)
    spacings = [right - left for left, right in zip(peaks, peaks[1:], strict=False) if right > left]
    if len(spacings) < 2:
        return None, 0.0
    return float(median(spacings)), min(1.0, len(spacings) / 3)


def _local_peaks(points):
    logs = [log10(point[1]) for point in points]
    return [
        points[index][0]
        for index in range(1, len(points) - 1)
        if logs[index] > logs[index - 1] and logs[index] >= logs[index + 1]
    ]


def feature_rank(candidate: dict, current: dict) -> tuple[float, float]:
    q_overlap = _q_overlap(candidate, current)
    scale_delta = _scale_delta(candidate, current)
    return -q_overlap, scale_delta


def _q_overlap(candidate: dict, current: dict) -> float:
    old_min, old_max = candidate.get("q_min"), candidate.get("q_max")
    new_min, new_max = current.get("q_min"), current.get("q_max")
    if not all(isinstance(value, (int, float)) and isfinite(value) for value in (old_min, old_max, new_min, new_max)):
        return 0.0
    width = max(0.0, new_max - new_min)
    if width == 0:
        return float(old_min <= new_min <= old_max)
    return max(0.0, min(old_max, new_max) - max(old_min, new_min)) / width


def _scale_delta(candidate: dict, current: dict) -> float:
    old_scale, new_scale = candidate.get("fringe_scale"), current.get("fringe_scale")
    if not all(isinstance(value, (int, float)) and isfinite(value) and value > 0 for value in (old_scale, new_scale)):
        return 0.0
    return abs(log10(old_scale / new_scale))


def range_is_disjoint(candidate: dict, current: dict) -> bool:
    old_min, old_max = candidate.get("q_min"), candidate.get("q_max")
    new_min, new_max = current.get("q_min"), current.get("q_max")
    if not all(isinstance(value, (int, float)) and isfinite(value) for value in (old_min, old_max, new_min, new_max)):
        return False
    return old_max < new_min or new_max < old_min
