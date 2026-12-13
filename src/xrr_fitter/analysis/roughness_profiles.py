"""Fixed-Å profiles for roughness coordinates whose caps move with geometry.

Scan coordinates use declared physical bounds. For ordinary joint layers the
fixed value implies independent lower bounds on thickness. Other layouts use
an equality on decoded physical roughness. A trial that cannot
represent its requested Å value has infinite reported objective; a projected
optimizer start is never published as if it represented that requested value.

A solve that stops at its iteration limit is still a feasible point on the
requested slice. It is returned with ``converged=False`` so the generic scan can
use it only where an upper bound suffices; any other unsuccessful exit is a
numerical failure.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares, minimize

from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    cached_least_squares_callbacks,
    roughness_dynamic_uppers,
    values_and_jacobians,
    values_by_name,
)
from xrr_fitter.model.structure import LayerSpec

# SciPy SLSQP exit mode 9, "Iteration limit reached": the iteration budget ran out
# at a point SLSQP did not reject; every other unsuccessful mode is a numerical failure.
SLSQP_ITERATION_LIMIT = 9


@dataclass(frozen=True, slots=True)
class _RoughnessCoordinate:
    problem: object
    name: str
    index: int
    lower: float
    upper: float

    @property
    def span(self) -> float:
        return self.upper - self.lower

    def reported(self, transformed: np.ndarray) -> float:
        return float(self.lower + transformed[self.index] * self.span)

    @property
    def point_count(self):
        return self.problem.objective_point_count

    def physical(self, original):
        return values_by_name(self.problem, original)[self.name]

    def cap(self, original):
        return min(self.upper, roughness_dynamic_uppers(self.problem, original)[self.name])

    def encode(self, original: np.ndarray) -> np.ndarray:
        result = np.array(original, copy=True)
        value = self.physical(original)
        result[self.index] = (value - self.lower) / self.span
        return result

    def decode(self, transformed: np.ndarray, *, optimizer_start: bool = False) -> np.ndarray:
        result = np.array(transformed, copy=True)
        target = self.reported(transformed)
        result[self.index] = 0.0
        upper = self.cap(result)
        if upper == self.lower and (target == self.lower or optimizer_start):
            return result
        if upper <= self.lower:
            raise EvaluationConstraintError("roughness_profile_outside_geometry")
        fraction = (target - self.lower) / (upper - self.lower)
        if not optimizer_start and not 0.0 <= fraction <= 1.0:
            raise EvaluationConstraintError("roughness_profile_outside_geometry")
        result[self.index] = np.clip(fraction, 0.0, 1.0)
        return result

    def value_tangent(self, original):
        values, tangents = values_and_jacobians(self.problem, original)
        return values[self.name], tangents[self.name]

    def equality(self, original: np.ndarray, target: float) -> tuple[float, np.ndarray]:
        value, tangent = self.value_tangent(original)
        return (value - target) / self.span, tangent / self.span


@dataclass(frozen=True, slots=True)
class JointRoughnessCoordinate(_RoughnessCoordinate):
    """Read the physical coordinate through the same map as all joint members."""

    value_at: Callable
    physical_jacobian: Callable

    @property
    def point_count(self):
        return sum(member.objective_point_count for member in self.problem.problems)

    def physical(self, original):
        return self.value_at(original)

    def cap(self, original):
        probe = original.copy()
        probe[self.index] = 1.0
        return self.physical(probe)

    def value_tangent(self, original):
        return self.physical(original), self.physical_jacobian(original)[self.index]


def _loss_gradient(coordinate, residual, jacobian, loss):
    rho = loss(residual**2)
    return jacobian.T @ (rho[1] * residual) / coordinate.point_count


def _feasible_start(coordinate, start, target, maximum, poll):
    if abs(coordinate.equality(start, target)[0]) <= 1e-12:
        return start

    def equality(original):
        poll()
        return coordinate.equality(original, target)[0]

    solved = minimize(
        lambda original: float(0.5 * np.sum((original - start) ** 2)),
        start,
        jac=lambda original: original - start,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * start.size,
        constraints=(
            {"type": "eq", "fun": equality, "jac": lambda original: coordinate.equality(original, target)[1]},
        ),
        options={"ftol": 1e-12, "maxiter": maximum},
    )
    if not solved.success or abs(equality(solved.x)) > 1e-9:
        return None
    return np.clip(solved.x, 0.0, 1.0)


def _restore_slice_roundoff(coordinate, original, target):
    """Restore the requested Å value by moving geometry by representable ulps.

    SLSQP can satisfy an equality one ulp below a moving cap. Do not clip the
    reported roughness to that cap: move an available cap tangent inward and
    let the ordinary decoder recheck the unchanged physical target instead.
    Larger constraint violations remain unsupported profile points.
    """
    restored = np.array(original, copy=True)
    for _attempt in range(restored.size + 1):
        probe = restored.copy()
        probe[coordinate.index] = 1.0
        cap, derivative = coordinate.value_tangent(probe)
        if target <= cap:
            return restored
        tolerance = 64.0 * np.finfo(float).eps * max(abs(target), abs(cap), 1.0)
        if target - cap > tolerance:
            return None
        tangent = np.array(derivative, copy=True)
        tangent[coordinate.index] = 0.0
        tangent[((tangent > 0.0) & (restored >= 1.0)) | ((tangent < 0.0) & (restored <= 0.0))] = 0.0
        index = int(np.argmax(np.abs(tangent)))
        if tangent[index] == 0.0:
            return None
        direction = np.inf if tangent[index] > 0.0 else -np.inf
        value = restored[index] + (target - cap) / tangent[index]
        restored[index] = np.clip(np.nextafter(value, direction), 0.0, 1.0)
    return None


def _verified_slice(coordinate, original, target, parameter_index, fixed):
    if parameter_index is None:
        return coordinate.encode(original)
    if abs(coordinate.equality(original, target)[0]) > 1e-9:
        return None
    original = _restore_slice_roundoff(coordinate, original, target)
    if original is None:
        return None
    result = coordinate.encode(original)
    result[coordinate.index] = fixed
    return result


def _independent_thickness_limits(coordinate):
    """For ordinary layers the shared cap is a minimum of independent slab limits."""
    if not isinstance(coordinate, JointRoughnessCoordinate):
        return False
    problem = coordinate.problem
    return not problem.constraint_rules and all(
        isinstance(layer, LayerSpec) and layer.transition is None
        for member in problem.problems
        for layer in member.structure.components
    )


def _thickness_bounds(coordinate, target, poll):
    """Invert the existing geometry cap for each axis with all other slabs at maximum."""
    problem = coordinate.problem
    lower = np.zeros(len(problem.global_variables))
    for ref in problem.global_variables[coordinate.index].members:
        dataset = problem.dataset_ids.index(ref.dataset_id)
        if not _raise_thickness_bounds(problem, dataset, ref.parameter_name, target, lower, poll):
            return None
    return lower


def _raise_thickness_bounds(problem, dataset, name, target, lower, poll):
    member = problem.problems[dataset]
    unit = np.ones(len(member.variables))

    def feasible():
        poll()
        return roughness_dynamic_uppers(member, unit)[name] >= target

    if not feasible():
        return False
    for index, variable in enumerate(member.variables):
        if not variable.name.endswith(".thickness_a"):
            continue
        unit[index] = 0.0
        if not feasible():
            axis = problem.scatter_maps[dataset][index]
            lower[axis] = max(lower[axis], _first_feasible_unit(unit, index, feasible))
        unit[index] = 1.0
    return True


def _first_feasible_unit(unit, index, feasible):
    low, high = 0.0, 1.0
    while True:
        mid = 0.5 * (low + high)
        if mid == low or mid == high:
            return high
        unit[index] = mid
        if feasible():
            high = mid
        else:
            low = mid


def _project_thickness(coordinate, trial, lower):
    """Keep the other interfaces at their warm physical values when caps grow.

    Each affine roughness coordinate's diagonal derivative is its current span.
    Raising thickness preserves its lower bound and can only increase that span.
    """
    point = np.maximum(trial, lower)
    if np.array_equal(trial, point):
        return point
    before = np.diag(coordinate.physical_jacobian(trial))
    after = np.diag(coordinate.physical_jacobian(point))
    for axis, variable in enumerate(coordinate.problem.global_variables):
        if axis == coordinate.index or variable.transform not in {"roughness_fraction", "shared_roughness_physical"}:
            continue
        if after[axis] > before[axis]:
            point[axis] *= before[axis] / after[axis]
    return point


def _bounded_joint_slice(coordinate, trial, system, loss, maximum, poll):
    """Eliminate the fixed physical value and re-optimize the remaining coordinates."""
    lower = _thickness_bounds(coordinate, coordinate.reported(trial), poll)
    if lower is None:
        return None
    point = _project_thickness(coordinate, trial, lower)
    free = lower < 1.0
    free[coordinate.index] = False
    if not np.any(free):
        return point, True

    def reduced(nuisance):
        poll()
        point[free] = nuisance
        unit = coordinate.decode(point)
        residual, jacobian = system(coordinate.problem, unit)
        tangent = coordinate.physical_jacobian(unit)[coordinate.index]
        if tangent[coordinate.index] == 0.0:
            # A collapsed interval decodes its unique value at unit zero.
            return residual, jacobian[:, free]
        # d sigma = 0 on the slice, including when the limiting member changes.
        derivative = -tangent[free] / tangent[coordinate.index]
        return residual, jacobian[:, free] + jacobian[:, coordinate.index, None] * derivative

    residual, jacobian = cached_least_squares_callbacks(reduced)
    solved = least_squares(
        residual,
        point[free],
        jac=jacobian,
        bounds=(lower[free], 1.0),
        method="dogbox",
        loss=loss,
        x_scale="jac",
        max_nfev=maximum,
        ftol=1e-9,
        xtol=1e-9,
        gtol=1e-9,
    )
    poll()
    if solved.status < 0 or not np.all(np.isfinite(solved.x)):
        return None
    point[free] = solved.x
    coordinate.decode(point)
    return point, bool(solved.success)


def _coordinate_solver(coordinate, objective, system, loss, maximum, poll):
    problem = coordinate.problem

    def optimize(transformed, parameter_index, fixed):
        poll()
        if parameter_index is not None and _independent_thickness_limits(coordinate):
            return _bounded_joint_slice(coordinate, transformed, system, loss, maximum, poll)
        start = coordinate.decode(transformed, optimizer_start=True)
        target = coordinate.reported(transformed)
        if parameter_index is not None:
            start = _feasible_start(coordinate, start, target, maximum, poll)
            if start is None:
                return None
        initial = system(problem, start)
        norms = np.linalg.norm(initial[1], axis=0) / np.sqrt(coordinate.point_count)
        scales = 1.0 / np.maximum(norms, 1.0)

        def original(scaled):
            return np.clip(start + scales * scaled, 0.0, 1.0)

        def cost(scaled):
            poll()
            try:
                return objective(original(scaled))
            except EvaluationConstraintError:
                return np.inf

        def gradient(scaled):
            poll()
            unit = original(scaled)
            # SLSQP requests the gradient at the point already used for scaling.
            residual, jacobian = initial if np.array_equal(unit, start) else system(problem, unit)
            return scales * _loss_gradient(coordinate, residual, jacobian, loss)

        constraints = (
            ()
            if parameter_index is None
            else (
                {
                    "type": "eq",
                    "fun": lambda scaled: coordinate.equality(original(scaled), target)[0],
                    "jac": lambda scaled: coordinate.equality(original(scaled), target)[1] * scales,
                },
            )
        )
        solved = minimize(
            cost,
            np.zeros_like(start),
            jac=gradient,
            method="SLSQP",
            bounds=list(zip(-start / scales, (1.0 - start) / scales, strict=True)),
            constraints=constraints,
            options={"ftol": 1e-9, "maxiter": maximum},
        )
        poll()
        if not (solved.success or solved.status == SLSQP_ITERATION_LIMIT) or not np.all(np.isfinite(solved.x)):
            return None
        verified = _verified_slice(coordinate, original(solved.x), target, parameter_index, fixed)
        return None if verified is None else (verified, bool(solved.success))

    def solve(transformed, parameter_index, fixed):
        try:
            return optimize(transformed, parameter_index, fixed)
        except EvaluationConstraintError:
            # The shared scan retains this coordinate with infinite objective.
            # Unexpected implementation failures must still escape analysis.
            return None

    return solve


def fixed_roughness_options(coordinate, unit_vector, objective, system, loss, maximum, cancelled):
    """Share the same fixed-angstrom solver between independent and joint profiles."""

    def poll():
        if cancelled is not None and cancelled():
            raise InterruptedError("cancelled")

    def transformed_objective(transformed):
        try:
            return objective(coordinate.decode(transformed))
        except EvaluationConstraintError:
            return np.inf

    return {
        "objective": transformed_objective,
        "center_unit": coordinate.encode(unit_vector),
        "value_mapper": coordinate.reported,
        "coordinate_solver": _coordinate_solver(coordinate, objective, system, loss, maximum, poll),
    }


def prepare_roughness_profile(
    problem,
    unit_vector,
    name,
    *,
    prepare_plan,
    evaluate,
    system,
    loss,
    interval_options,
    cancelled: Callable[[], bool] | None,
):
    index = next(index for index, variable in enumerate(problem.variables) if variable.name == name)
    definition = problem.parameter_definitions[problem.variables[index].parameter_index]
    coordinate = _RoughnessCoordinate(problem, name, index, definition.lower, definition.upper)

    def original_objective(original):
        evaluation = evaluate(problem, original)
        return evaluation.objective if evaluation.valid else np.inf

    maximum = max(
        problem.config.budget.local_min_nfev,
        problem.config.budget.local_nfev_per_parameter * max(1, len(problem.variables)),
    )
    return prepare_plan(
        parameter_index=index,
        name=name,
        steps=problem.config.profile_steps,
        cancelled=cancelled,
        **fixed_roughness_options(
            coordinate, unit_vector, original_objective, system, loss(problem), maximum, cancelled
        ),
        **interval_options,
    )
