"""Deterministic candidate clustering and confidence classification."""

from __future__ import annotations

from collections.abc import Callable
from math import isfinite

import numpy as np

from xrr_fitter.analysis.bootstrap_samples import bootstrap_failure_blocks
from xrr_fitter.model.analysis import ConfidenceClass
from xrr_fitter.model.diagnostic_calibration import RESIDUAL_ADVISORY_CODES
from xrr_fitter.model.fitting import (
    ConfidenceThresholds,
    FitEvaluationContext,
    candidate_selection_objective,
)
from xrr_fitter.model.instrument import PhysicsDiagnostic


def converged_numerical_witness(vectors, costs, valid, stop_reasons, winner: int) -> bool:
    """Require a separately converged point equal at floating-point resolution.

    sqrt(eps) is the precision of a stationary location inferred from quadratic
    objective differences. Statistical basin equivalence is deliberately broader
    and cannot establish optimizer convergence.
    """
    resolution = float(np.sqrt(np.finfo(float).eps))
    tolerance = max(np.finfo(float).eps, resolution * abs(costs[winner]))
    for index, reason in enumerate(stop_reasons):
        if index == winner or not valid[index] or "termination condition is satisfied." not in reason:
            continue
        if abs(costs[index] - costs[winner]) <= tolerance and np.allclose(
            vectors[index], vectors[winner], rtol=0.0, atol=resolution
        ):
            return True
    return False


def _validated_vectors(vectors: object) -> np.ndarray:
    values = np.asarray(vectors, dtype=float)
    if values.ndim != 2 or values.shape[0] < 1 or np.any(~np.isfinite(values)):
        raise ValueError("vectors must be a nonempty finite matrix")
    return values


def _rms_distance(first: np.ndarray, second: np.ndarray) -> float:
    # A fully locked model has exactly one point in its zero-dimensional space.
    if first.size == 0:
        return 0.0
    return float(np.sqrt(np.mean((first - second) ** 2)))


def cluster_unit_vectors(
    vectors: np.ndarray,
    join_distance: float = 0.05,
) -> tuple[tuple[int, ...], ...]:
    values = _validated_vectors(vectors)
    if not isfinite(join_distance) or join_distance <= 0.0:
        raise ValueError("join_distance must be positive and finite")
    remaining = set(range(values.shape[0]))
    clusters: list[tuple[int, ...]] = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        frontier = [first]
        cluster = {first}
        while frontier:
            current = frontier.pop()
            linked = {index for index in remaining if _rms_distance(values[current], values[index]) < join_distance}
            remaining.difference_update(linked)
            cluster.update(linked)
            frontier.extend(sorted(linked))
        clusters.append(tuple(sorted(cluster)))
    return tuple(clusters)


def cluster_candidates(
    candidates: tuple[object, ...],
    join_distance: float = 0.05,
) -> tuple[tuple[int, ...], ...]:
    values = tuple(candidates)
    if not values:
        raise ValueError("candidates must be nonempty")
    vectors = tuple(np.asarray(candidate.unit_vector, dtype=float) for candidate in values)
    if any(vector.ndim != 1 or vector.shape != vectors[0].shape for vector in vectors):
        raise ValueError("candidate unit vectors must be matching finite vectors")
    return cluster_unit_vectors(np.vstack(vectors), join_distance)


def _candidate_arrays(
    vectors: np.ndarray,
    costs: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    values = np.asarray(vectors, dtype=float)
    objective = np.asarray(costs, dtype=float)
    if values.ndim != 2 or values.shape[0] == 0 or objective.shape != (values.shape[0],):
        raise ValueError("candidate vectors and costs have incompatible shapes")
    return values, objective


def _validate_cluster_partition(
    clusters: tuple[tuple[int, ...], ...],
    candidate_count: int,
) -> None:
    flattened = tuple(index for cluster in clusters for index in cluster)
    if sorted(flattened) != list(range(candidate_count)) or len(flattened) != len(set(flattened)):
        raise ValueError("clusters must partition candidate indices")


def _validity_mask(valid: np.ndarray | None, candidate_count: int) -> np.ndarray:
    mask = np.ones(candidate_count, dtype=bool) if valid is None else np.asarray(valid, dtype=bool)
    if mask.shape != (candidate_count,):
        raise ValueError("valid mask has incompatible shape")
    return mask


def _validated_evidence(
    vectors: np.ndarray,
    costs: np.ndarray,
    clusters: tuple[tuple[int, ...], ...] | None,
    valid: np.ndarray | None,
    join_distance: float,
) -> tuple[np.ndarray, np.ndarray, tuple[tuple[int, ...], ...], tuple[str, ...]]:
    values, objective = _candidate_arrays(vectors, costs)
    if clusters is not None:
        _validate_cluster_partition(clusters, values.shape[0])
    mask = _validity_mask(valid, values.shape[0])
    finite = np.all(np.isfinite(values), axis=1) & np.isfinite(objective)
    usable = mask & finite
    reasons = _rejected_attempt_evidence(mask, finite)
    if not np.all(usable) or clusters is None:
        # Recluster the subset: a rejected point must not connect valid basins.
        values, objective = values[usable], objective[usable]
        clusters = cluster_unit_vectors(values, join_distance) if values.shape[0] else ()
    return values, objective, clusters, reasons


def _rejected_attempt_evidence(valid: np.ndarray, finite: np.ndarray) -> tuple[str, ...]:
    rejected = int(np.count_nonzero(~(valid & finite)))
    if not rejected:
        return ()
    reasons = ("invalid_candidate_evidence",) if not np.any(valid & finite) or np.any(valid & ~finite) else ()
    return (*reasons, f"invalid_candidate_attempts:{rejected}")


def _cluster_representatives(
    clusters: tuple[tuple[int, ...], ...],
    costs: np.ndarray,
) -> tuple[tuple[int, ...], int, tuple[int, ...], float, float]:
    representatives = tuple(min(cluster, key=lambda index: (costs[index], index)) for cluster in clusters)
    best_position = min(
        range(len(clusters)),
        key=lambda position: (costs[representatives[position]], representatives[position]),
    )
    best_cluster = clusters[best_position]
    best_objective = float(costs[representatives[best_position]])
    return representatives, best_position, best_cluster, best_objective, representatives[best_position]


def _equivalent_primary_position(
    clusters: tuple[tuple[int, ...], ...],
    representatives: tuple[int, ...],
    costs: np.ndarray,
    global_best_objective: float,
    equivalent_delta: float,
) -> int:
    """Choose the best-supported cluster inside the global cost-equivalence band."""
    limit = global_best_objective + equivalent_delta
    equivalent = tuple(
        position for position, representative in enumerate(representatives) if costs[representative] <= limit
    )
    return min(
        equivalent,
        key=lambda position: (
            -len(clusters[position]),
            costs[representatives[position]],
            representatives[position],
        ),
    )


def _multiple_reason(
    vectors: np.ndarray,
    costs: np.ndarray,
    clusters: tuple[tuple[int, ...], ...],
    *,
    best_position: int,
    best_index: int,
    equivalent_limit: float,
    distinct_cluster_distance: float,
    profile_path_merge: Callable[[np.ndarray, np.ndarray, float], bool] | None,
) -> str | None:
    representatives = tuple(min(cluster, key=lambda index: (costs[index], index)) for cluster in clusters)
    for position, other_index in enumerate(representatives):
        if position == best_position or costs[other_index] > equivalent_limit:
            continue
        if _rms_distance(vectors[best_index], vectors[other_index]) >= distinct_cluster_distance:
            return "distinct_equivalent_clusters"
        if profile_path_merge is not None and not profile_path_merge(
            vectors[best_index], vectors[other_index], equivalent_limit
        ):
            return "profile_path_merge_failed"
    return None


# An approximation inside the forward model left its validated range at some points: the
# Nevot-Croce roughness factor, or the adaptive Gauss-Hermite tolerance at its 65-point
# ceiling. The prediction stays defined, so these limit trust to a correlated result
# instead of condemning the fit; the automatic quality gate still sends them to review.
ACCURACY_NOTICE_CODES = ("nevot_croce_applicability_exceeded", "gauss_hermite_unconverged")


def _correlated_reasons(
    best_cluster: tuple[int, ...],
    boundary_hits: tuple[str, ...],
    strong_correlations: tuple[tuple[str, str, float], ...],
    profiles_closed: bool,
    systematic_residual: bool | None,
    diagnostics: tuple[PhysicsDiagnostic, ...],
    covariance_available: bool,
    residual_autocorrelation: bool | None = None,
    profiles_skipped: bool = False,
) -> tuple[str, ...]:
    """Name each reason that keeps an otherwise supported result from 可信.

    A resolved systematic residual or residual ACF is reported under its own name, never
    as a parameter correlation. It limits the result to 可用但相关 as docs/user-guide.md
    section 9 defines, because the pattern shows that the model misses some feature of the
    data, not that the published parameters are wrong: the statistical recovery corpus
    recovers fits with an unmodelled high-angle background and exact noise-free fits
    pulled by the weak scale prior, and requires them not to be 不可信. The automatic
    quality gate still sends every such result to review.
    """
    present = {value.code for value in diagnostics}
    conditions = (
        (len(best_cluster) == 2, "two_seed_cluster_support"),
        (bool(boundary_hits), "boundary_hit"),
        (bool(strong_correlations), "strong_correlation"),
        (not profiles_closed, "profile_interval_open"),
        (profiles_skipped, "profiles_skipped"),
        (systematic_residual is True, "systematic_residual"),
        (residual_autocorrelation is True, "residual_autocorrelation"),
        (systematic_residual is None, "residual_diagnostics_not_executed"),
        (not covariance_available, "covariance_unavailable"),
        *((code in present, code) for code in ACCURACY_NOTICE_CODES),
    )
    return tuple(reason for active, reason in conditions if active)


def _blocking_model_reasons(diagnostics) -> tuple[str, ...]:
    """A failed forward model is not correlation: an ideal reflectivity above one blocks."""
    advisory = RESIDUAL_ADVISORY_CODES | set(ACCURACY_NOTICE_CODES)
    return tuple(dict.fromkeys(f"physical_diagnostic:{item.code}" for item in diagnostics if item.code not in advisory))


def classify_candidate_evidence_with_reasons(
    vectors: np.ndarray,
    costs: np.ndarray,
    clusters: tuple[tuple[int, ...], ...] | None = None,
    *,
    profile_path_merge: Callable[[np.ndarray, np.ndarray, float], bool] | None = None,
    valid: np.ndarray | None = None,
    boundary_hits: tuple[str, ...] = (),
    strong_correlations: tuple[tuple[str, str, float], ...] = (),
    profiles_closed: bool = True,
    fully_open_primary_profile: bool = False,
    systematic_residual: bool | None = None,
    covariance_available: bool = True,
    residual_autocorrelation: bool | None = None,
    profiles_skipped: bool = False,
    diagnostics: tuple[PhysicsDiagnostic, ...] = (),
    cluster_join_distance: float = 0.05,
    distinct_cluster_distance: float = 0.10,
    equivalent_cost_fraction: float = 0.02,
    equivalent_cost_floor: float = 1e-5,
) -> tuple[ConfidenceClass, tuple[str, ...]]:
    if clusters == ():
        return ConfidenceClass.UNTRUSTED, ("missing_candidate_clusters",)
    values, objective, clusters, attempts = _validated_evidence(vectors, costs, clusters, valid, cluster_join_distance)
    if not clusters:
        return ConfidenceClass.UNTRUSTED, attempts
    blocking = _blocking_model_reasons(diagnostics)
    if blocking:
        return ConfidenceClass.UNTRUSTED, (*blocking, *attempts)
    representatives, _raw_best_position, _raw_best_cluster, best_objective, _raw_best_index = _cluster_representatives(
        clusters, objective
    )
    delta = max(equivalent_cost_fraction * abs(best_objective), equivalent_cost_floor)
    equivalent_limit = best_objective + delta
    best_position = _equivalent_primary_position(
        clusters,
        representatives,
        objective,
        best_objective,
        delta,
    )
    best_cluster = clusters[best_position]
    best_index = representatives[best_position]
    multiple = _multiple_reason(
        values,
        objective,
        clusters,
        best_position=best_position,
        best_index=best_index,
        equivalent_limit=equivalent_limit,
        distinct_cluster_distance=distinct_cluster_distance,
        profile_path_merge=None if len(best_cluster) < 2 else profile_path_merge,
    )
    if multiple is not None:
        return ConfidenceClass.MULTIPLE, (multiple, *attempts)
    if len(best_cluster) < 2:
        return ConfidenceClass.UNTRUSTED, ("insufficient_cluster_support", *attempts)
    if fully_open_primary_profile:
        return ConfidenceClass.MULTIPLE, ("primary_profile_open", *attempts)
    reasons = _correlated_reasons(
        best_cluster,
        tuple(boundary_hits),
        tuple(strong_correlations),
        profiles_closed,
        systematic_residual,
        tuple(diagnostics),
        covariance_available,
        residual_autocorrelation,
        profiles_skipped,
    )
    confidence = ConfidenceClass.CORRELATED if reasons else ConfidenceClass.TRUSTED
    if "invalid_candidate_evidence" in attempts:
        confidence = ConfidenceClass.UNTRUSTED
    return confidence, reasons + attempts


def classify_candidate_evidence(*args, **kwargs) -> ConfidenceClass:
    return classify_candidate_evidence_with_reasons(*args, **kwargs)[0]


def _thresholds(problem: object) -> ConfidenceThresholds:
    config = getattr(problem, "config", None)
    return getattr(config, "confidence", ConfidenceThresholds())


def profile_closure_flags(profiles: tuple[object, ...]) -> tuple[bool, bool]:
    """Return whether every profile closed and whether a primary profile is open on both sides."""
    values = tuple(profiles)
    return _profiles_closed(values), _fully_open_primary(values)


def _profiles_closed(profiles: tuple[object, ...]) -> bool:
    return all(profile.lower_closed and profile.upper_closed for profile in profiles)


def _fully_open_primary(profiles: tuple[object, ...]) -> bool:
    return any(
        ("thickness_a" in profile.name or "period_a" in profile.name)
        and not profile.lower_closed
        and not profile.upper_closed
        for profile in profiles
    )


def _path_infeasibility_evidence(reasons: list[str]) -> tuple[str, ...]:
    return tuple(f"profile_path_infeasible:{reason}" for reason in reasons)


def _profiles_skipped(problem: object, report: object) -> bool:
    return bool(getattr(getattr(problem, "config", None), "skip_profiles", False)) and not report.profiles


def _sparse_fringe_span(qz, thickness):
    """Use the same four samples per Kiessig fringe as the thickness feature screen.

    Weight gaps by q span so repeated observations in a narrow window cannot
    manufacture coverage. Require multiple large gaps, a majority of the span
    poorly sampled and less than one full fringe of well-sampled support.
    """
    phase = np.diff(np.sort(qz)) * thickness
    sparse = phase > np.pi / 2
    resolved = phase[~sparse].sum()
    return bool(np.count_nonzero(sparse) >= 2 and phase[sparse].sum() > resolved and resolved < 2 * np.pi)


def insufficient_fringe_sampling(problems, winners, scatter_maps):
    """A shared thickness needs coverage from at least one of its actual owners."""
    sparse, resolved = set(), set()
    for problem, winner, scatter in zip(problems, winners, scatter_maps, strict=True):
        values = {p.name: p.value for p in winner.parameters}
        for variable, axis in zip(problem.variables, scatter, strict=True):
            if axis < 0 or not variable.name.endswith(".thickness_a"):
                continue
            qz = winner.qz_a_inv[problem.data.fit_mask]
            target = sparse if _sparse_fringe_span(qz, values[variable.name]) else resolved
            target.add(axis)
    return bool(sparse - resolved)


def _single_sampling(problem, candidates, report):
    if not isinstance(problem, FitEvaluationContext) or report.candidate_id is None:
        return False
    winner = next(c for c in candidates if c.candidate_id == report.candidate_id)
    return insufficient_fringe_sampling((problem,), (winner,), (range(len(problem.variables)),))


def sampling_confidence(confidence, evidence, insufficient):
    if insufficient and confidence in (ConfidenceClass.TRUSTED, ConfidenceClass.CORRELATED):
        return ConfidenceClass.CORRELATED, (*evidence, "insufficient_fringe_sampling")
    return confidence, evidence


def classify_result_with_evidence(
    problem: FitEvaluationContext,
    candidates: tuple[object, ...],
    report: object,
    *,
    profile_path_merge: Callable[[np.ndarray, np.ndarray, float], bool] | None = None,
) -> tuple[ConfidenceClass, tuple[str, ...]]:
    if bootstrap_failure_blocks(report):
        return ConfidenceClass.UNTRUSTED, ("bootstrap_failure_rate",)
    active = tuple(
        candidate for candidate in candidates if getattr(candidate, "stop_reason", None) != "early_eliminated"
    )
    if not active:
        return ConfidenceClass.UNTRUSTED, ("no_active_candidates",)
    vectors = np.vstack([candidate.unit_vector for candidate in active])
    costs = np.asarray(
        [candidate_selection_objective(candidate) for candidate in active],
        dtype=float,
    )
    valid = np.asarray([candidate.valid for candidate in active], dtype=bool)
    thresholds = _thresholds(problem)
    merge = profile_path_merge
    infeasible_reasons: list[str] = []
    if merge is None and hasattr(problem, "variables"):
        from xrr_fitter.analysis.profiles import default_profile_path_merge

        def merge(first, second, limit):
            return default_profile_path_merge(problem, first, second, limit, infeasible_reasons=infeasible_reasons)

    profiles_closed, fully_open_primary = profile_closure_flags(report.profiles)
    confidence, evidence = classify_candidate_evidence_with_reasons(
        vectors,
        costs,
        profile_path_merge=merge,
        valid=valid,
        boundary_hits=tuple(report.boundary_hits),
        strong_correlations=tuple(report.strong_correlations),
        profiles_closed=profiles_closed,
        fully_open_primary_profile=fully_open_primary,
        systematic_residual=report.systematic_residual,
        residual_autocorrelation=report.residual_autocorrelation,
        profiles_skipped=_profiles_skipped(problem, report),
        covariance_available=report.covariance is not None,
        diagnostics=tuple(report.diagnostics),
        cluster_join_distance=thresholds.cluster_join_distance,
        distinct_cluster_distance=thresholds.distinct_cluster_distance,
        equivalent_cost_fraction=thresholds.equivalent_cost_fraction,
        equivalent_cost_floor=thresholds.equivalent_cost_floor,
    )
    evidence += _path_infeasibility_evidence(infeasible_reasons)
    return sampling_confidence(confidence, evidence, _single_sampling(problem, active, report))


def classify_result(*args, **kwargs) -> ConfidenceClass:
    return classify_result_with_evidence(*args, **kwargs)[0]
