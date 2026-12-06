"""Fixed-Å profiles for roughness coordinates whose caps move with geometry.

Scan coordinates use declared physical bounds. The constrained optimizer works
in the original compiled coordinates, where all geometry caps remain active,
and imposes an equality on decoded physical roughness. A trial that cannot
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
from scipy.optimize import minimize

from xrr_fitter.evaluation import (
    EvaluationConstraintError,
    roughness_dynamic_uppers,
    values_and_jacobians,
    values_by_name,
)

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

    def encode(self, original: np.ndarray) -> np.ndarray:
        result = np.array(original, copy=True)
        value = values_by_name(self.problem, original)[self.name]
        result[self.index] = (value - self.lower) / self.span
        return result

    def decode(self, transformed: np.ndarray, *, optimizer_start: bool = False) -> np.ndarray:
        result = np.array(transformed, copy=True)
        target = self.reported(transformed)
        result[self.index] = 0.0
        upper = min(self.upper, roughness_dynamic_uppers(self.problem, result)[self.name])
        fraction = (target - self.lower) / (upper - self.lower)
        if not optimizer_start and not 0.0 <= fraction <= 1.0:
            raise EvaluationConstraintError("roughness_profile_outside_geometry")
        result[self.index] = np.clip(fraction, 0.0, 1.0)
        return result

    def equality(self, original: np.ndarray, target: float) -> tuple[float, np.ndarray]:
        values, tangents = values_and_jacobians(self.problem, original)
        return (values[self.name] - target) / self.span, tangents[self.name] / self.span


def _loss_gradient(problem, original, system, loss):
    residual, jacobian = system(problem, original)
    rho = loss(residual**2)
    return jacobian.T @ (rho[1] * residual) / problem.objective_point_count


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
        values, tangents = values_and_jacobians(coordinate.problem, probe)
        cap = values[coordinate.name]
        if target <= cap:
            return restored
        tolerance = 64.0 * np.finfo(float).eps * max(abs(target), abs(cap), 1.0)
        if target - cap > tolerance:
            return None
        tangent = np.array(tangents[coordinate.name], copy=True)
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


def _coordinate_solver(coordinate, objective, system, loss, maximum, poll):
    problem = coordinate.problem

    def optimize(transformed, parameter_index, fixed):
        poll()
        start = coordinate.decode(transformed, optimizer_start=True)
        target = coordinate.reported(transformed)
        if parameter_index is not None:
            start = _feasible_start(coordinate, start, target, maximum, poll)
            if start is None:
                return None
        _residual, initial_jacobian = system(problem, start)
        norms = np.linalg.norm(initial_jacobian, axis=0) / np.sqrt(problem.objective_point_count)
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
            return scales * _loss_gradient(problem, original(scaled), system, loss)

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

    def poll():
        if cancelled is not None and cancelled():
            raise InterruptedError("cancelled")

    def original_objective(original):
        evaluation = evaluate(problem, original)
        return evaluation.objective if evaluation.valid else np.inf

    def objective(transformed):
        try:
            return original_objective(coordinate.decode(transformed))
        except EvaluationConstraintError:
            return np.inf

    maximum = max(
        problem.config.budget.local_min_nfev,
        problem.config.budget.local_nfev_per_parameter * max(1, len(problem.variables)),
    )
    return prepare_plan(
        objective,
        coordinate.encode(unit_vector),
        parameter_index=index,
        name=name,
        value_mapper=coordinate.reported,
        steps=problem.config.profile_steps,
        cancelled=cancelled,
        coordinate_solver=_coordinate_solver(coordinate, original_objective, system, loss(problem), maximum, poll),
        **interval_options,
    )
