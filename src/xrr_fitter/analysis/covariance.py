"""Total-information covariance with explicit rank and calibration failures."""

from __future__ import annotations

import numpy as np

from xrr_fitter.analysis.boundaries import (
    advisory_boundary_hits,
    joint_limit_owners,
    problem_boundary_hits,
    shared_limits,
)
from xrr_fitter.analysis.derivatives import correlation_from_covariance, physical_parameter_jacobian
from xrr_fitter.analysis.profile_paths import unresolved_spill
from xrr_fitter.analysis.roughness_quality import at_moving_cap
from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    StatisticalUnavailableError,
    encode_physical_vector,
    evaluate_model,
    roughness_dynamic_uppers,
    statistical_information,
    values_by_name,
)
from xrr_fitter.model.analysis import CovarianceEvidence, ResidualEvidence
from xrr_fitter.model.fitting import FitEvaluationContext

RANK_RTOL = 1e-12
# Physical roughness (Å) at which a zero roughness is evaluated; see _variance_coordinate_point.
ZERO_ROUGHNESS_PROBE_A = 1e-6


def covariance_summary(evidence: CovarianceEvidence) -> tuple[np.ndarray, np.ndarray | None]:
    matrix = evidence.matrix
    if matrix is None:
        return np.full((len(evidence.names), len(evidence.names)), np.nan), None
    keep = np.array([name not in evidence.unidentifiable_names for name in evidence.names], dtype=bool)
    correlation = np.full(matrix.shape, np.nan)
    correlation[np.ix_(keep, keep)] = correlation_from_covariance(matrix[np.ix_(keep, keep)])
    return correlation, np.sqrt(np.diag(matrix))


def covariance_method(modes: tuple[str, ...]) -> str:
    methods = {
        frozenset(): "gaussian_known_sigma",
        frozenset({"gaussian"}): "gaussian_known_sigma",
        frozenset({"poisson"}): "poisson_expected_information",
        frozenset({"robust_log"}): "robust_sandwich_iid",
    }
    return methods.get(frozenset(modes), "mixed_sandwich_iid")


def _matrices(values: tuple[np.ndarray, ...], width: int) -> tuple[np.ndarray, ...]:
    result = tuple(np.asarray(value, dtype=float) for value in values)
    if any(value.shape != (width, width) or np.any(~np.isfinite(value)) for value in result):
        raise ValueError("statistical matrices must be finite and match the parameter axis")
    return result


def _rank_evidence(information: np.ndarray, names: tuple[str, ...]):
    scale = np.sqrt(np.maximum(np.diag(information), 0.0))
    scale[scale == 0.0] = 1.0
    normalized = information / scale[:, None] / scale[None, :]
    _left, singular, right = np.linalg.svd(normalized)
    rank = int(np.count_nonzero(singular > (singular[0] * RANK_RTOL if singular.size else 0)))
    null = right[rank:]
    unidentified = tuple(name for index, name in enumerate(names) if np.any(np.abs(null[:, index]) > 1e-6))
    return rank, unidentified, scale


def covariance_from_matrices(
    names: tuple[str, ...],
    data_information: np.ndarray,
    prior_information: np.ndarray,
    meat: np.ndarray,
    physical_jacobian: np.ndarray,
    *,
    method: str,
    unavailable_reason: str | None = None,
    excluded_names: tuple[str, ...] = (),
    nuisance_names: tuple[str, ...] | None = None,
) -> CovarianceEvidence:
    """Invert only full-rank data information; priors never invent observations."""
    data, prior, meat, physical = _matrices((data_information, prior_information, meat, physical_jacobian), len(names))
    rank, unidentified, scales = _rank_evidence(data, names)
    if nuisance_names is None:
        nuisance_names = tuple(name for name in names if name.startswith("instrument."))
    reason = _subspace_unavailable_reason(names, unidentified, physical, unavailable_reason, nuisance_names)
    if reason is not None:
        return CovarianceEvidence(names, None, method, rank, unidentified, reason)
    excluded = tuple(name for name in names if name in (*unidentified, *excluded_names))
    solve_axes = np.array([name not in unidentified for name in names], dtype=bool)
    if names and not np.any(solve_axes):
        return CovarianceEvidence(names, None, method, rank, unidentified, "rank_deficient")
    matrix = _subspace_variance(data, prior, meat, physical, scales, solve_axes)
    return _masked_covariance(names, matrix, excluded, method, rank)


def _subspace_unavailable_reason(names, unidentified, physical, reason, nuisance_names):
    if not unidentified:
        return reason
    if not set(unidentified) <= set(nuisance_names):
        return "rank_deficient"
    keep = np.array([name not in unidentified for name in names], dtype=bool)
    if np.any(physical[np.ix_(keep, ~keep)] != 0.0):
        return "unidentifiable_nuisance_constraint_coupling"
    return reason


def _masked_covariance(names, matrix, excluded, method, rank):
    keep = np.array([name not in excluded for name in names], dtype=bool)
    if names and not np.any(keep):
        return CovarianceEvidence(names, None, method, 0, excluded, "no_identifiable_parameters")
    if np.any(np.diag(matrix)[keep] <= 0.0):
        return CovarianceEvidence(names, None, method, rank, (), "zero_score_variation")
    matrix[~keep] = np.nan
    matrix[:, ~keep] = np.nan
    return CovarianceEvidence(names, matrix, method, int(np.count_nonzero(keep)), excluded)


def _subspace_variance(data, prior, meat, physical, scales, keep):
    selection = np.ix_(keep, keep)
    scale = scales[keep]
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        bread = (data + prior)[selection] / scale[:, None] / scale[None, :]
        variance = meat[selection] / scale[:, None] / scale[None, :]
        inverse_mapping = np.linalg.solve(bread, (physical[selection] / scale[None, :]).T).T
        block = inverse_mapping @ variance @ inverse_mapping.T
    matrix = np.full(data.shape, np.nan)
    matrix[selection] = block * 0.5 + block.T * 0.5
    return matrix


def _calibration_unavailable_reason(
    modes: tuple[str, ...],
    boundary_hits: tuple[str, ...],
    residuals: tuple[ResidualEvidence, ...],
) -> str | None:
    if boundary_hits:
        return "boundary_solution"
    return _robust_calibration_reason(residuals) if "robust_log" in modes else None


def _robust_calibration_reason(residuals):
    if not residuals or any(not evidence.executed for evidence in residuals):
        return "residual_diagnostics_not_executed"
    if any(evidence.autocorrelation for evidence in residuals):
        return "residual_autocorrelation_requires_block_bootstrap"
    return None


def zero_roughness_hits(problem: FitEvaluationContext, values: dict[str, float], hits: tuple[str, ...]):
    """Name roughness coordinates resting on their physical zero, as the profile gate does."""
    fraction = problem.config.confidence.boundary_fraction
    return tuple(
        item.name
        for item in problem.parameter_definitions
        if item.name in hits
        and item.name.endswith("roughness_a")
        and item.lower == 0.0
        and values[item.name] <= fraction * item.upper
    )


def moving_cap_roughness_hits(
    problem: FitEvaluationContext, unit_vector: np.ndarray, values: dict[str, float], hits: tuple[str, ...]
):
    """Name roughness coordinates resting on their moving geometry cap, as the profile gate does.

    The cap is 49 percent of the thinnest neighbouring layer and moves with the fitted
    thicknesses, so it couples the roughness to them rather than boxing it in; the
    information there is regular. A declared upper bound below the cap is a box and
    stays a boundary solution.
    """
    candidates = tuple(name for name in hits if name.endswith("roughness_a"))
    if not candidates:
        return ()
    caps = roughness_dynamic_uppers(problem, unit_vector)
    fraction = problem.config.confidence.boundary_fraction
    return tuple(
        item.name
        for item in problem.parameter_definitions
        if item.name in candidates and at_moving_cap(item, values[item.name], caps.get(item.name, item.upper), fraction)
    )


def _variance_coordinate_point(problem, unit_vector, values, zero):
    """Evaluate information where the zero roughness is resolvable in sigma squared.

    A roughness enters the reflectivity through exp(-2 kz kz' sigma^2): its first
    derivative 2 sigma dR/d(sigma^2) vanishes at zero, while dR/d(sigma^2) does not.
    At ZERO_ROUGHNESS_PROBE_A the exponent stays below 2e-12 for every kz <= 1 1/Å,
    so the model is the published one, and the analytic derivative still resolves
    the axis. The column-scaled inversion below is invariant to that axis' scale,
    so the other marginals are those of the sigma-squared coordinate at zero.
    """
    if not zero:
        return unit_vector
    return encode_physical_vector(problem, values | {name: max(values[name], ZERO_ROUGHNESS_PROBE_A) for name in zero})


def _unsupported_spill(problem, names, unit):
    if problem.config.noise_model != "robust_log":
        return ()

    def objective(point):
        evaluation = evaluate_model(problem, point, fit_only=True)
        return evaluation.objective if evaluation.valid else np.inf

    return unresolved_spill(names, (problem,), (range(len(names)),), unit, objective)


def problem_covariance(
    problem: FitEvaluationContext,
    unit_vector: np.ndarray,
    residuals: tuple[ResidualEvidence, ...],
) -> CovarianceEvidence:
    """Covariance of the published point; a roughness at a physical limit is listed separately.

    A roughness at its physical zero or at its moving geometry cap keeps its fixed-Å
    profile as its interval and stays free for every other axis, at zero in the variance
    coordinate. Holding it at the limit instead would drop the trade-off with the
    neighbouring thickness and report a precise native oxide where the data cannot
    measure one.
    """
    names = tuple(variable.name for variable in problem.variables)
    modes = (problem.config.noise_model,)
    method = covariance_method(modes)
    hits = problem_boundary_hits(problem, unit_vector)
    values = values_by_name(problem, unit_vector)
    excluded = advisory_boundary_hits(problem, values, hits)
    zero = zero_roughness_hits(problem, values, hits)
    capped = moving_cap_roughness_hits(problem, unit_vector, values, tuple(name for name in hits if name not in zero))
    limits = (*zero, *capped)
    blocking = tuple(name for name in hits if name not in excluded and name not in limits)
    reason = _calibration_unavailable_reason(modes, blocking, residuals)
    try:
        point = _variance_coordinate_point(problem, unit_vector, values, zero)
        data, prior, meat = statistical_information(problem, point)
        physical = physical_parameter_jacobian(problem, point)
        return covariance_from_matrices(
            names,
            data,
            prior,
            meat,
            physical,
            method=method,
            unavailable_reason=reason,
            excluded_names=(*excluded, *limits, *_unsupported_spill(problem, names, unit_vector)),
        )
    except (EvaluationConstraintError, StatisticalUnavailableError, FloatingPointError, np.linalg.LinAlgError) as error:
        return CovarianceEvidence(names, None, method, 0, (), f"{type(error).__name__}:{error}")


def joint_covariance(
    names: tuple[str, ...],
    boundary_hits: tuple[str, ...],
    problems: tuple[FitEvaluationContext, ...],
    layout: tuple,
    residuals: tuple[ResidualEvidence, ...],
    *,
    scatter_maps: tuple[tuple[int, ...], ...] | None = None,
    derived_hits: tuple[str, ...] = (),
    unsupported_spill: tuple[str, ...] = (),
) -> CovarianceEvidence:
    """Sum member score contributions after the complete global scatter map."""
    units, scatters, physical, multipliers = layout
    modes = tuple(problem.config.noise_model for problem in problems)
    method = covariance_method(modes)
    advisory, excluded, nuisances = _joint_zero_boundaries(names, problems, units, scatters)
    data, prior, meat = (np.zeros((len(names), len(names))) for _ in range(3))
    try:
        limits, points = _joint_roughness_limits(names, problems, units, scatter_maps, boundary_hits, derived_hits)
        blocking = tuple(name for name in boundary_hits if name in derived_hits or name not in (*advisory, *limits))
        reason = _calibration_unavailable_reason(modes, blocking, residuals)
        for problem, unit, scatter, alpha in zip(problems, points, scatters, multipliers, strict=True):
            local_data, local_prior, local_meat = statistical_information(problem, unit)
            data += alpha * (scatter.T @ local_data @ scatter)
            prior += scatter.T @ local_prior @ scatter
            meat += alpha**2 * (scatter.T @ local_meat @ scatter)
        return covariance_from_matrices(
            names,
            data,
            prior,
            meat,
            physical,
            method=method,
            unavailable_reason=reason,
            excluded_names=(*excluded, *limits, *unsupported_spill),
            nuisance_names=nuisances,
        )
    except (EvaluationConstraintError, StatisticalUnavailableError, FloatingPointError, np.linalg.LinAlgError) as error:
        return CovarianceEvidence(names, None, method, 0, (), f"{type(error).__name__}:{error}")


def _joint_roughness_limits(names, problems, units, scatter_maps, hits, derived):
    """Only direct roughness owners can share a limiting physical coordinate.

    A scatter Jacobian also contains indirect thickness tangents. Use declared
    ownership instead and keep active inequality constraints blocking.
    """
    if scatter_maps is None:
        return (), units
    owners = {name: [] for name in hits if name not in derived}
    local = []
    for problem, unit, mapping in zip(problems, units, scatter_maps, strict=True):
        values = values_by_name(problem, unit)
        active = problem_boundary_hits(problem, unit)
        zero = zero_roughness_hits(problem, values, active)
        capped = moving_cap_roughness_hits(problem, unit, values, active)
        probes = joint_limit_owners(names, problem.variables, mapping, owners, zero, capped)
        local.append((problem, unit, values, probes))
    limits = shared_limits(owners)
    points = tuple(_joint_variance_point(*item, limits) for item in local)
    return limits, points


def _joint_variance_point(problem, unit, values, probes, limits):
    zero = tuple(name for name, axis in probes.items() if axis in limits)
    return _variance_coordinate_point(problem, unit, values, zero)


def _joint_zero_boundaries(names, problems, units, scatters):
    owners = {name: [] for name in names}
    structural = set()
    for problem, unit, scatter in zip(problems, units, scatters, strict=True):
        hits = problem_boundary_hits(problem, unit)
        advisory = advisory_boundary_hits(problem, values_by_name(problem, unit), hits)
        _collect_boundary_owners(owners, structural, names, problem, scatter, advisory)
    return _shared_boundary_qualification(names, owners, structural)


def _shared_boundary_qualification(names, owners, structural):
    """A boundary owner cannot erase information supplied by another member."""
    advisory = tuple(name for name in names if name not in structural and any(owners[name]))
    excluded = tuple(name for name in advisory if all(owners[name]))
    return advisory, excluded, tuple(name for name in names if owners[name] and name not in structural)


def _collect_boundary_owners(owners, structural, names, problem, scatter, advisory):
    for index, variable in enumerate(problem.variables):
        for axis in np.flatnonzero(scatter[index]):
            name = names[axis]
            owners[name].append(variable.name in advisory)
            if not variable.name.startswith("instrument."):
                structural.add(name)
