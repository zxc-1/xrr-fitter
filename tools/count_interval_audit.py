"""Offline per-parameter split calibration on independent synthetic count trials.

Input is one JSON object per fit. Use one acquisition design, solver, and
parameterization per pair of files. Eligibility is decided before reading
the truth. Widths learned here are experimental predictions of absolute
error on that design only. They never enter project or fit configuration.
"""

from __future__ import annotations

import argparse
import json
from math import isfinite
from pathlib import Path
from statistics import median

from scipy.stats import binomtest


def _check_axis(axis):
    lower, upper = axis["domain"]
    if not all(isfinite(x) for x in (lower, upper, axis["value"], axis["truth"])) or lower >= upper:
        raise ValueError("invalid parameter domain or measurement")
    if not lower <= axis["value"] <= upper or not lower <= axis["truth"] <= upper:
        raise ValueError("parameter outside physical domain")
    if axis["bounds"] is not None:
        lo, hi = axis["bounds"]
        if not lower <= lo < hi <= upper:
            raise ValueError("invalid covariance bounds")


def _check_design(rows):
    for key in ("seed", "hash"):
        if len({row[key] for row in rows}) != len(rows):
            raise ValueError(f"repeated {key} in calibration or validation")
    if len({row["scenario"] for row in rows}) != 1:
        raise ValueError("inconsistent scenario")
    names = tuple(rows[0]["parameters"])
    for row in rows:
        if not names or set(row["parameters"]) != set(names):
            raise ValueError("inconsistent parameters")
        for axis in row["parameters"].values():
            _check_axis(axis)
    return names


def _eligible(row):
    return row["valid"] is True and row["systematic"] is False and row["autocorrelation"] is False


def _calibrate(axes):
    errors = sorted(abs(axis["value"] - axis["truth"]) for axis in axes)
    # ceil(19 * (n + 1) / 20), using integer arithmetic without interpolation.
    rank = (19 * (len(errors) + 1) + 19) // 20
    result = {"calibration_count": len(errors), "rank": rank, "radius": None, "ties_at_radius": 0}
    if rank > len(errors):
        return result | {"reason": "insufficient_calibration"}
    if all(axis["excluded"] for axis in axes):
        return result | {"reason": "no_identifiable_calibration_axis"}
    radius = errors[rank - 1]
    if radius == 0.0 or errors[0] == errors[-1]:
        return result | {"reason": "degenerate_errors"}
    return result | {"radius": radius, "ties_at_radius": errors.count(radius), "reason": None}


def _range(axis, radius):
    if radius is None:
        return None
    lower, upper = axis["domain"]
    left = max(lower, axis["value"] - radius)
    right = min(upper, axis["value"] + radius)
    if left >= right or (left == lower and right == upper):
        return None
    return left, right


def _coverage(pairs, attempted):
    widths = []
    included = 0
    for axis, bounds in pairs:
        if bounds is not None:
            lo, hi = bounds
            widths.append(hi - lo)
            included += int(lo <= axis["truth"] <= hi)
    n = len(widths)
    interval = binomtest(included, n).proportion_ci(method="exact") if n else None
    return {
        "available": n,
        "missing": attempted - n,
        "covered": included,
        "conditional": included / n if n else None,
        "conditional_binomial_95": list(interval) if interval is not None else None,
        "all_trials": included / attempted,
        "median_width": median(widths) if n else None,
    }


def _axes(rows, name):
    return [row["parameters"][name] for row in rows if _eligible(row)]


def _design_summary(axes, training):
    return {
        "excluded_covariance_axes": sum(axis["excluded"] for axis in axes),
        "distinct_calibration_truths": len({axis["truth"] for axis in training}),
    }


def _metric(name, calibration, validation):
    training = _axes(calibration, name)
    fit = _calibrate(training)
    axes = _axes(validation, name)
    n = len(validation)
    estimates = _coverage(((axis, _range(axis, fit["radius"])) for axis in axes), n)
    normal = _coverage(((axis, axis["bounds"]) for axis in axes), n)
    return {
        "attempted": n,
        "ineligible": n - len(axes),
        **_design_summary(axes, training),
        "confidence_level": None,
        **fit,
        **estimates,
        **{"wald_" + k: v for k, v in normal.items()},
    }


def compare(calibration, validation):
    """Keep failures in the all-trial denominator, with no imputation of missing bounds."""
    if not calibration or not validation:
        raise ValueError("two nonempty independent trial sets required")
    names = _check_design([*calibration, *validation])
    return {name: _metric(name, calibration, validation) for name in names}


def _read(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def _report(calibration, validation):
    metrics = compare(calibration, validation)
    return {
        "scenario": calibration[0]["scenario"],
        "target_marginal_probability": 0.95,
        "scope": "Synthetic split prediction of absolute errors after diagnostics. No per-fit confidence claim.",
        "parameters": metrics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calibration", type=Path)
    parser.add_argument("validation", type=Path)
    args = parser.parse_args()
    report = _report(_read(args.calibration), _read(args.validation))
    print(json.dumps(report, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
