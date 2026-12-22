"""Offline exact-versus-grid-screen DE study on synthetic reflectometry scans."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import replace
from time import perf_counter

import numpy as np
from scipy.optimize import differential_evolution, minimize
from tools import resolution_screen_grid as grid
from tools.resolution_screen_metrics import objective
from tools.resolution_screen_study import MONO, _scan

from xrr_fitter.physics.parratt import parratt_reflectivity
from xrr_fitter.physics.reflectivity import instrument_reflectivity

BOUNDS = ((0.98, 1.02), (0.0, 0.1))
MAX_POINTS = 2500
MAX_ITERATIONS = 50
MAX_POPULATION = 32
MAX_LOCAL_ITERATIONS = 80


def _validate(
    points, development_seed, holdout_seed, truth, search_seed, population_size, maxiter, finalist_count, local_maxiter
):
    if not 600 <= points <= MAX_POINTS:
        raise ValueError(f"points must be in [600, {MAX_POINTS}]")
    if development_seed == holdout_seed:
        raise ValueError("development and holdout seeds must be different")
    if not np.isfinite(truth) or not 0.0 <= truth <= 0.1:
        raise ValueError("truth must be in [0, 0.1]")
    if not 0 <= search_seed <= 2**32 - 1:
        raise ValueError("search_seed must be a uint32 value")
    if not 8 <= population_size <= MAX_POPULATION:
        raise ValueError(f"population_size must be in [8, {MAX_POPULATION}]")
    if not 1 <= maxiter <= MAX_ITERATIONS:
        raise ValueError(f"maxiter must be in [1, {MAX_ITERATIONS}]")
    if not 1 <= finalist_count <= population_size:
        raise ValueError("finalist_count must be in [1, population_size]")
    if not 1 <= local_maxiter <= MAX_LOCAL_ITERATIONS:
        raise ValueError(f"local_maxiter must be in [1, {MAX_LOCAL_ITERATIONS}]")


def _new_approximate_stats(screen="log-q"):
    return {
        "screen": screen,
        "evaluations": 0,
        "eligible_evaluations": 0,
        "exact_fallback_evaluations": 0,
        "exact_fallback_calls": 0,
        "reasons": {},
    }


def _parameters(vector):
    return float(vector[0]), float(vector[1])


def _stack_for(scan, vector):
    scale, _ = _parameters(vector)
    return replace(scan.stack, thickness_a=scan.stack.thickness_a * scale)


def _exact_score(scan, vector):
    stack = _stack_for(scan, vector)
    curve = instrument_reflectivity(scan.theta, stack, MONO, relative_sigma=float(vector[1]), emit_warning=False)
    return float(objective(curve, scan.observed, scan.mask))


def _screen_curve(scan, stack, width, screen):
    if screen == "grid-gh-v1":
        decisions = []
        curve = instrument_reflectivity(
            scan.theta, stack, MONO, relative_sigma=width, emit_warning=False, screen_decision=decisions.append
        )
        (decision,) = decisions
        return curve, None if decision == screen else decision

    def ideal(values):
        return parratt_reflectivity(values, stack)

    reason = grid.eligibility_reason(scan.q, ideal, width)
    if reason is not None:
        return None, reason
    return grid._integrate(scan.q, ideal, width, 1)[0], None


def _approximate_score(scan, vector, stats):
    stack = _stack_for(scan, vector)

    curve, reason = _screen_curve(scan, stack, float(vector[1]), stats["screen"])
    stats["evaluations"] += 1
    label = "eligible" if reason is None else reason
    stats["reasons"][label] = stats["reasons"].get(label, 0) + 1
    if reason is None:
        stats["eligible_evaluations"] += 1
    else:
        stats["exact_fallback_evaluations"] += 1
        stats["exact_fallback_calls"] += 1
        if curve is None:
            return _exact_score(scan, vector)
    return float(objective(curve, scan.observed, scan.mask))


def _initial_population(seed, size):
    population = np.random.default_rng(seed).uniform((0.98, 0.0), (1.02, 0.1), (size, 2))
    population[:3, 1] = (0.0, 0.02, 0.1)
    return population


def _population_digest(population):
    return hashlib.sha256(np.asarray(population, dtype="<f8").tobytes()).hexdigest()


def _run_de(scan, initial, seed, maxiter, approximate_stats=None):
    exact_calls = [0]

    def score(vector):
        if approximate_stats is None:
            exact_calls[0] += 1
            return _exact_score(scan, vector)
        return _approximate_score(scan, vector, approximate_stats)

    start = perf_counter()
    result = differential_evolution(
        score,
        BOUNDS,
        x0=np.array([1.0, 0.05]),
        init=initial,
        seed=seed,
        maxiter=maxiter,
        updating="immediate",
        polish=False,
        workers=1,
        tol=0.0,
        atol=-1.0,
    )
    elapsed = perf_counter() - start
    return result, elapsed, exact_calls[0]


def _unique_finalists(population, energies, count):
    order = np.argsort(energies, kind="stable")
    finalists = []
    seen = set()
    for index in order:
        point = np.asarray(population[index], dtype=float)
        key = tuple(np.round(point, 12))
        if key not in seen:
            finalists.append(point.copy())
            seen.add(key)
        if len(finalists) == count:
            return finalists
    raise RuntimeError("optimizer population did not contain enough distinct finalists")


def _reference_tolerance(score):
    return max(1e-9, abs(float(score)) * 1e-6)


def _local_refinement(scan, start_vector, maxiter):
    calls = [0]

    def score(vector):
        calls[0] += 1
        return _exact_score(scan, vector)

    start = perf_counter()
    result = minimize(
        score,
        start_vector,
        method="L-BFGS-B",
        bounds=BOUNDS,
        options={"maxiter": maxiter, "ftol": 1e-12},
    )
    return result, calls[0], perf_counter() - start


def _search_report(scan, seed, initial, maxiter, finalist_count, local_maxiter, truth, *, screen="log-q"):
    exact_start = perf_counter()
    exact_result, exact_seconds, exact_calls = _run_de(scan, initial, seed, maxiter)
    exact_local, exact_local_calls, exact_local_seconds = _local_refinement(scan, exact_result.x, local_maxiter)
    exact_total_seconds = perf_counter() - exact_start

    approximate_stats = _new_approximate_stats(screen)
    approximate_start = perf_counter()
    approximate_result, approximate_seconds, _ = _run_de(scan, initial, seed, maxiter, approximate_stats)
    review_start = perf_counter()
    finalists = _unique_finalists(approximate_result.population, approximate_result.population_energies, finalist_count)
    exact_finalist_scores = [_exact_score(scan, point) for point in finalists]
    order = np.argsort(exact_finalist_scores, kind="stable")
    reranked = [finalists[int(index)] for index in order]
    reranked_scores = [exact_finalist_scores[int(index)] for index in order]
    review_seconds = perf_counter() - review_start
    rerank_seconds = review_seconds
    local_result, local_calls, local_seconds = _local_refinement(scan, reranked[0], local_maxiter)
    approximate_total_seconds = perf_counter() - approximate_start
    reference_score = float(exact_result.fun)
    tolerance = _reference_tolerance(reference_score)
    finalist_best = float(reranked_scores[0])
    local_score = float(local_result.fun)
    champion_vector_retained = any(np.array_equal(point, exact_result.x) for point in finalists)
    score_within_tolerance = finalist_best <= reference_score + tolerance
    return {
        "exact_search": {
            "optimizer": "scipy_differential_evolution",
            "seed": seed,
            "nfev": int(exact_result.nfev),
            "objective_calls": exact_calls,
            "objective": reference_score,
            "parameters": {"thickness_scale": float(exact_result.x[0]), "relative_sigma": float(exact_result.x[1])},
            "elapsed_seconds": exact_seconds,
            "approximate_kernel_evaluations": 0,
            "initial_population_sha256": _population_digest(initial),
            "local_exact_verification": {
                "success": bool(exact_local.success),
                "message": str(exact_local.message),
                "objective": float(exact_local.fun),
                "parameters": {
                    "thickness_scale": float(exact_local.x[0]),
                    "relative_sigma": float(exact_local.x[1]),
                },
                "nfev": int(exact_local.nfev),
            },
            "local_exact_rescore_calls": exact_local_calls,
            "local_exact_seconds": exact_local_seconds,
            "local_objective_gap_to_reference": float(exact_local.fun) - reference_score,
            "reference_champion_recovered": float(exact_local.fun)
            <= reference_score + _reference_tolerance(reference_score),
            "total_elapsed_seconds": exact_total_seconds,
        },
        "approximate_search": {
            "optimizer": "scipy_differential_evolution",
            "seed": seed,
            "nfev": int(approximate_result.nfev),
            "objective_calls": approximate_stats["evaluations"],
            "objective": float(approximate_result.fun),
            "parameters": {
                "thickness_scale": float(approximate_result.x[0]),
                "relative_sigma": float(approximate_result.x[1]),
            },
            "elapsed_seconds": approximate_seconds,
            "approximate_kernel_evaluations": approximate_stats["eligible_evaluations"],
            "eligible_kernel_evaluations": approximate_stats["eligible_evaluations"],
            "exact_fallback_evaluations": approximate_stats["exact_fallback_evaluations"],
            "exact_fallback_calls": approximate_stats["exact_fallback_calls"],
            "eligibility_reasons": approximate_stats["reasons"],
            "initial_population_sha256": _population_digest(initial),
            "exact_reranked_finalists": [
                {
                    "thickness_scale": float(point[0]),
                    "relative_sigma": float(point[1]),
                    "exact_objective": float(score),
                }
                for point, score in zip(reranked, reranked_scores, strict=True)
            ],
            "exact_finalist_rescore_calls": len(finalists),
            "exact_rerank_seconds": rerank_seconds,
            "finalist_review_seconds": review_seconds,
            "reference_champion_objective": reference_score,
            "reference_champion_parameters": {
                "thickness_scale": float(exact_result.x[0]),
                "relative_sigma": float(exact_result.x[1]),
            },
            "reference_score_tolerance": tolerance,
            "finalist_objective_gap_to_reference": finalist_best - reference_score,
            "reference_champion_vector_retained": champion_vector_retained,
            "reference_score_within_tolerance": score_within_tolerance,
            "finalist_review": {
                "champion_vector_retained": champion_vector_retained,
                "best_score_within_tolerance": score_within_tolerance,
                "best_exact_objective": finalist_best,
            },
            "local_exact_verification": {
                "success": bool(local_result.success),
                "message": str(local_result.message),
                "objective": local_score,
                "parameters": {
                    "thickness_scale": float(local_result.x[0]),
                    "relative_sigma": float(local_result.x[1]),
                },
                "nfev": int(local_result.nfev),
            },
            "local_exact_rescore_calls": local_calls,
            "local_exact_seconds": local_seconds,
            "local_objective_gap_to_reference": local_score - reference_score,
            "reference_champion_recovered": local_score <= reference_score + tolerance,
            "recovered_parameters": {
                "thickness_scale_abs_error": abs(float(local_result.x[0]) - 1.0),
                "relative_sigma_abs_error": abs(float(local_result.x[1]) - truth),
            },
            "total_elapsed_seconds": approximate_total_seconds,
        },
    }


def _validate_screen(screen, finalist_count):
    if screen not in ("log-q", "grid-gh-v1"):
        raise ValueError("unknown resolution screen")
    if screen == "grid-gh-v1" and finalist_count < 8:
        raise ValueError("grid-gh-v1 requires at least eight exact finalist reviews")


def run_study(
    *,
    points=600,
    development_seed=1701,
    holdout_seed=1702,
    truth=0.02,
    search_seed=73,
    population_size=8,
    maxiter=2,
    finalist_count=4,
    local_maxiter=8,
    screen="log-q",
):
    _validate_screen(screen, finalist_count)
    _validate(
        points,
        development_seed,
        holdout_seed,
        truth,
        search_seed,
        population_size,
        maxiter,
        finalist_count,
        local_maxiter,
    )
    scans = {
        "development": _scan(points, development_seed, truth),
        "holdout": _scan(points, holdout_seed, truth),
    }
    splits = {}
    for offset, (name, scan) in enumerate(scans.items()):
        seed = search_seed + offset
        if seed > 2**32 - 1:
            raise ValueError("search_seed plus split index must fit uint32")
        initial = _initial_population(seed, population_size)
        split = _search_report(scan, seed, initial, maxiter, finalist_count, local_maxiter, truth, screen=screen)
        splits[name] = split
    exact_de_total = sum(row["exact_search"]["elapsed_seconds"] for row in splits.values())
    exact_total = sum(row["exact_search"]["total_elapsed_seconds"] for row in splits.values())
    approximate_de_total = sum(row["approximate_search"]["elapsed_seconds"] for row in splits.values())
    approximate_total = sum(row["approximate_search"]["total_elapsed_seconds"] for row in splits.values())
    return {
        "schema": "xrr-resolution-search-study-v2",
        "study_scope": "offline synthetic experiment; not evidence for online quality",
        "production_search_enabled": False,
        "decision_source": "exact_reference_and_exact_finalist_rescore",
        "controls": {
            "screen": screen,
            "points": points,
            "development_seed": development_seed,
            "holdout_seed": holdout_seed,
            "truth_relative_sigma": truth,
            "search_seed": search_seed,
            "population_size": population_size,
            "maxiter": maxiter,
            "finalist_count": finalist_count,
            "local_maxiter": local_maxiter,
            "bounds": [[low, high] for low, high in BOUNDS],
            "workers": 1,
            "polish": False,
        },
        "splits": splits,
        "timing_seconds": {
            "exact_de_total": exact_de_total,
            "exact_reference_total": exact_total,
            "approximate_de_total": approximate_de_total,
            "approximate_total_including_exact_work": approximate_total,
            "speedup_claim": None,
            "note": "Eligible evaluations use the selected screen, including its safeguards. "
            "All ineligible evaluations use exact fallback. Timing includes finalist review and local exact verification.",
        },
    }


def _parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--points", type=int, default=600)
    parser.add_argument("--development-seed", type=int, default=1701)
    parser.add_argument("--holdout-seed", type=int, default=1702)
    parser.add_argument("--truth", type=float, default=0.02)
    parser.add_argument("--search-seed", type=int, default=73)
    parser.add_argument("--population-size", type=int, default=8)
    parser.add_argument("--maxiter", type=int, default=2)
    parser.add_argument("--finalist-count", type=int, default=4)
    parser.add_argument("--local-maxiter", type=int, default=8)
    parser.add_argument("--screen", choices=("log-q", "grid-gh-v1"), default="log-q")
    parser.add_argument("--output")
    return parser


def main(argv=None):
    arguments = vars(_parser().parse_args(argv))
    output = arguments.pop("output")
    text = json.dumps(run_study(**arguments), indent=2, sort_keys=True) + "\n"
    if output:
        with open(output, "w", encoding="utf-8") as stream:
            stream.write(text)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
