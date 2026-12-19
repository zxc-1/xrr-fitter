"""Analytic forward tangents for Parratt and resolution physics."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from xrr_fitter.model.slab_stack import PeriodicSpan, SlabStack
from xrr_fitter.physics import _kernel
from xrr_fitter.physics.parratt import span_tuples
from xrr_fitter.physics.resolution import (
    _C_RULES,
    MAX_QUERY_VALUES,
    RULES,
    _gauss_hermite_average,
    gauss_hermite_values,
    gh_converged,
)

DifferentiableFunction = Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]


@dataclass(frozen=True, slots=True)
class _Inputs:
    qz: np.ndarray
    qz_jacobian: np.ndarray
    thickness_jacobian: np.ndarray
    sld_jacobian: np.ndarray
    roughness_jacobian: np.ndarray
    parameter_count: int


def _inputs(
    qz_a_inv: np.ndarray,
    stack: SlabStack,
    qz_jacobian: np.ndarray,
    thickness_jacobian: np.ndarray,
    sld_jacobian: np.ndarray,
    roughness_jacobian: np.ndarray,
) -> _Inputs:
    # Normalize every tangent to a common trailing parameter axis before any
    # vectorized complex arithmetic begins.
    qz = np.asarray(qz_a_inv, dtype=float)
    if np.any(~np.isfinite(qz)) or np.any(qz < 0.0):
        raise ValueError("qz_a_inv must be finite and nonnegative")
    # Every derivative array shares one trailing real-parameter axis.
    q_tangent = np.asarray(qz_jacobian, dtype=float)
    if q_tangent.ndim != qz.ndim + 1 or q_tangent.shape[:-1] != qz.shape:
        raise ValueError("qz_jacobian must append a parameter axis")
    count = q_tangent.shape[-1]
    thickness = np.asarray(thickness_jacobian, dtype=float)
    sld = np.asarray(sld_jacobian, dtype=np.complex128)
    roughness = np.asarray(roughness_jacobian, dtype=float)
    if thickness.shape != (stack.thickness_a.size, count):
        raise ValueError("thickness_jacobian has invalid shape")
    if sld.shape != (stack.sld_a2.size, count):
        raise ValueError("sld_jacobian has invalid shape")
    if roughness.shape != (stack.roughness_a.size, count):
        raise ValueError("roughness_jacobian has invalid shape")
    arrays = (q_tangent, thickness, sld.real, sld.imag, roughness)
    if any(np.any(~np.isfinite(value)) for value in arrays):
        raise ValueError("Parratt Jacobian inputs must be finite")
    return _Inputs(qz, q_tangent, thickness, sld, roughness, count)


def _kernel_jacobian_call(
    stack: SlabStack,
    inputs: _Inputs,
    *,
    spans: tuple[tuple[int, int, int], ...],
    use_periodic_tangents: bool,
) -> tuple[np.ndarray, np.ndarray]:
    flat_qz = np.ascontiguousarray(inputs.qz.ravel(), dtype=np.float64)
    flat_qjac = np.ascontiguousarray(
        inputs.qz_jacobian.reshape(flat_qz.size, inputs.parameter_count),
        dtype=np.float64,
    )
    values, jacobian = _kernel.parratt_jacobian(
        flat_qz,
        flat_qjac,
        np.ascontiguousarray(stack.sld_a2, dtype=np.complex128),
        np.ascontiguousarray(inputs.sld_jacobian, dtype=np.complex128),
        np.ascontiguousarray(stack.thickness_a, dtype=np.float64),
        np.ascontiguousarray(inputs.thickness_jacobian, dtype=np.float64),
        np.ascontiguousarray(stack.roughness_a, dtype=np.float64),
        np.ascontiguousarray(inputs.roughness_jacobian, dtype=np.float64),
        spans,
        use_periodic_tangents,
    )
    return values.reshape(inputs.qz.shape), jacobian.reshape(inputs.qz.shape + (inputs.parameter_count,))


def _standard_jacobian(stack: SlabStack, inputs: _Inputs) -> tuple[np.ndarray, np.ndarray]:
    return _kernel_jacobian_call(stack, inputs, spans=(), use_periodic_tangents=False)


def _periodic_jacobian(stack: SlabStack, inputs: _Inputs) -> tuple[np.ndarray, np.ndarray]:
    return _kernel_jacobian_call(stack, inputs, spans=span_tuples(stack), use_periodic_tangents=True)


def _normal_cells_repeat(
    values: np.ndarray,
    start: int,
    span: PeriodicSpan,
) -> bool:
    count = span.repeats - 1
    stop = start + count * span.layer_count
    cells = values[start:stop].reshape(count, span.layer_count, values.shape[1])
    return np.array_equal(cells, np.broadcast_to(cells[0], cells.shape))


def _span_normal_tangents_repeat(span: PeriodicSpan, inputs: _Inputs) -> bool:
    # The powered transform represents cells two through N, whose tangents
    # must be exact replicas; the explicit first cell may remain distinct.
    start = span.start_medium + span.layer_count
    return all(
        _normal_cells_repeat(values, start - offset, span)
        for values, offset in (
            (inputs.thickness_jacobian, 0),
            (inputs.sld_jacobian, 0),
            (inputs.roughness_jacobian, 1),
        )
    )


def _active_parameter_mask(inputs: _Inputs) -> np.ndarray:
    """Return columns that can affect the optical recurrence."""
    q_axes = tuple(range(inputs.qz_jacobian.ndim - 1))
    active = np.any(inputs.qz_jacobian != 0.0, axis=q_axes)
    for tangent in (
        inputs.thickness_jacobian,
        inputs.sld_jacobian,
        inputs.roughness_jacobian,
    ):
        active |= np.any(tangent != 0.0, axis=0)
    return active


def _selected_parameter_inputs(inputs: _Inputs, selected: np.ndarray) -> _Inputs:
    return _Inputs(
        inputs.qz,
        inputs.qz_jacobian[..., selected],
        inputs.thickness_jacobian[:, selected],
        inputs.sld_jacobian[:, selected],
        inputs.roughness_jacobian[:, selected],
        int(np.count_nonzero(selected)),
    )


def _jacobian_for_inputs(
    stack: SlabStack,
    inputs: _Inputs,
) -> tuple[np.ndarray, np.ndarray]:
    if stack.periodic_spans:
        if all(_span_normal_tangents_repeat(span, inputs) for span in stack.periodic_spans):
            return _periodic_jacobian(stack, inputs)
        # Keep the public periodic primal grouping while expanding only the
        # analytic tangent recurrence for independently moving cells.
        return _kernel_jacobian_call(stack, inputs, spans=span_tuples(stack), use_periodic_tangents=False)
    return _standard_jacobian(stack, inputs)


def parratt_reflectivity_jacobian(
    qz_a_inv: np.ndarray,
    stack: SlabStack,
    qz_jacobian: np.ndarray,
    thickness_jacobian: np.ndarray,
    sld_jacobian: np.ndarray,
    roughness_jacobian: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Return Parratt reflectivity and its analytic real forward Jacobian."""
    inputs = _inputs(qz_a_inv, stack, qz_jacobian, thickness_jacobian, sld_jacobian, roughness_jacobian)
    active = _active_parameter_mask(inputs)
    if np.all(active):
        return _jacobian_for_inputs(stack, inputs)
    values, reduced = _jacobian_for_inputs(stack, _selected_parameter_inputs(inputs, active))
    jacobian = np.zeros(values.shape + (inputs.parameter_count,), dtype=float)
    jacobian[..., active] = reduced
    return values, jacobian


def _quadrature_tangent(
    samples: np.ndarray,
    sample_tangent: np.ndarray,
    widths: np.ndarray,
    width_tangent: np.ndarray,
    function: DifferentiableFunction,
    order: int,
) -> tuple[np.ndarray, np.ndarray]:
    # Chunking bounds the temporary query tensor while preserving the exact
    # node order used by the scalar resolution implementation.
    nodes, weights = RULES[order]
    count = sample_tangent.shape[1]
    values_out = np.empty(samples.size)
    tangent_out = np.empty((samples.size, count))
    chunk = max(1, MAX_QUERY_VALUES // order)
    for start in range(0, samples.size, chunk):
        stop = min(start + chunk, samples.size)
        with np.errstate(over="ignore", invalid="ignore", under="ignore"):
            query = samples[start:stop, None] + np.sqrt(2.0) * widths[start:stop, None] * nodes
            query_tangent = (
                sample_tangent[start:stop, None] + np.sqrt(2.0) * width_tangent[start:stop, None] * nodes[None, :, None]
            )
        if np.any(~np.isfinite(query)) or np.any(~np.isfinite(query_tangent)):
            raise ValueError("differentiable resolution query must be finite")
        reflected_query = np.abs(query)
        reflected_tangent = np.sign(query)[:, :, None] * query_tangent
        values, tangent = _validated_function_values(
            function(reflected_query, reflected_tangent),
            reflected_query.shape,
            count,
        )
        values_out[start:stop] = _gauss_hermite_average(values, weights)
        tangent_out[start:stop] = _gauss_hermite_average(tangent, weights)
    return values_out, tangent_out


def _validated_function_values(
    result: tuple[np.ndarray, np.ndarray],
    query_shape: tuple[int, ...],
    parameter_count: int,
) -> tuple[np.ndarray, np.ndarray]:
    values = np.asarray(result[0], dtype=float)
    tangent = np.asarray(result[1], dtype=float)
    if values.shape != query_shape or tangent.shape != query_shape + (parameter_count,):
        raise ValueError("differentiable function returned invalid values")
    if np.any(~np.isfinite(values)) or np.any(~np.isfinite(tangent)):
        raise ValueError("differentiable function returned invalid values")
    return values, tangent


def _adaptive_tangent(
    samples: np.ndarray,
    sample_tangent: np.ndarray,
    widths: np.ndarray,
    width_tangent: np.ndarray,
    function: DifferentiableFunction,
    primal_function: Callable[[np.ndarray], np.ndarray] | None,
) -> tuple[np.ndarray, np.ndarray]:
    # Adaptive order is selected from primal values first; tangent evaluation
    # then follows that frozen mask without changing convergence decisions.
    if primal_function is None:
        # Without a separate primal callback, reuse differentiable values for selection.
        values_17, _ = _quadrature_tangent(samples, sample_tangent, widths, width_tangent, function, 17)
        values, tangent = _quadrature_tangent(samples, sample_tangent, widths, width_tangent, function, 33)
        needs_65 = ~gh_converged(values_17, values)
    else:
        # The 33-point tangent pass already returns the canonical primal value.
        # Reusing it removes a complete duplicate 33-point physics traversal while
        # retaining the exact 17-to-33 convergence comparison.
        primal_17 = gauss_hermite_values(samples, widths, primal_function, 17)
        values, tangent = _quadrature_tangent(
            samples,
            sample_tangent,
            widths,
            width_tangent,
            function,
            33,
        )
        needs_65 = ~gh_converged(primal_17, values)
    if np.any(needs_65):
        values[needs_65], tangent[needs_65] = _quadrature_tangent(
            samples[needs_65], sample_tangent[needs_65], widths[needs_65], width_tangent[needs_65], function, 65
        )
    return values, tangent


def _validate_smearing_shapes(
    samples: np.ndarray,
    widths: np.ndarray,
    sample_tangent: np.ndarray,
    width_tangent: np.ndarray,
) -> None:
    if samples.ndim != 1 or widths.shape != samples.shape:
        raise ValueError("differentiable smearing requires equal one-dimensional samples")
    if (
        sample_tangent.ndim != 2
        or sample_tangent.shape[0] != samples.size
        or width_tangent.shape != sample_tangent.shape
    ):
        raise ValueError("smearing Jacobians must have shape (points, parameters)")


def _validate_smearing_values(
    samples: np.ndarray,
    widths: np.ndarray,
    sample_tangent: np.ndarray,
    width_tangent: np.ndarray,
) -> None:
    if np.any(~np.isfinite(samples)) or np.any(samples < 0.0) or np.any(~np.isfinite(widths)) or np.any(widths < 0.0):
        raise ValueError("differentiable smearing inputs must be finite and nonnegative")
    if np.any(~np.isfinite(sample_tangent)) or np.any(~np.isfinite(width_tangent)):
        raise ValueError("differentiable smearing inputs must be finite")


def _smearing_inputs(
    samples: np.ndarray,
    sample_jacobian: np.ndarray,
    widths: np.ndarray,
    width_jacobian: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    sample_values = np.asarray(samples, dtype=float)
    width_values = np.asarray(widths, dtype=float)
    sample_tangent = np.asarray(sample_jacobian, dtype=float)
    width_tangent = np.asarray(width_jacobian, dtype=float)
    _validate_smearing_shapes(
        sample_values,
        width_values,
        sample_tangent,
        width_tangent,
    )
    _validate_smearing_values(
        sample_values,
        width_values,
        sample_tangent,
        width_tangent,
    )
    return sample_values, sample_tangent, width_values, width_tangent


def smear_with_widths_jacobian(
    samples: np.ndarray,
    sample_jacobian: np.ndarray,
    widths: np.ndarray,
    width_jacobian: np.ndarray,
    function: DifferentiableFunction,
    primal_function: Callable[[np.ndarray], np.ndarray] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Propagate tangents through a primal-selected adaptive convolution."""
    # Zero-width rows are exact point evaluations and never enter quadrature;
    # mixed inputs are split once so each row follows one deterministic branch.
    samples, sample_tangent, widths, width_tangent = _smearing_inputs(
        samples,
        sample_jacobian,
        widths,
        width_jacobian,
    )
    if np.all(widths == 0.0):
        values, tangent = _validated_function_values(
            function(samples, sample_tangent),
            samples.shape,
            sample_tangent.shape[1],
        )
        return np.array(values, copy=True), np.array(tangent, copy=True)
    values = np.empty(samples.size)
    tangent = np.empty_like(sample_tangent)
    zero = widths == 0.0
    if np.any(zero):
        exact = _validated_function_values(
            function(samples[zero], sample_tangent[zero]),
            samples[zero].shape,
            sample_tangent.shape[1],
        )
        values[zero], tangent[zero] = exact
    if np.any(~zero):
        values[~zero], tangent[~zero] = _adaptive_tangent(
            samples[~zero], sample_tangent[~zero], widths[~zero], width_tangent[~zero], function, primal_function
        )
    return values, tangent


def smear_parratt_jacobian(
    samples: np.ndarray,
    sample_jacobian: np.ndarray,
    widths: np.ndarray,
    width_jacobian: np.ndarray,
    stack: SlabStack,
    thickness_jacobian: np.ndarray,
    sld_jacobian: np.ndarray,
    roughness_jacobian: np.ndarray,
    *,
    wavelength_a: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Evaluate fused adaptive Gauss-Hermite smeared Parratt reflectivity and Jacobian in C11."""
    samples_v, sample_t, widths_v, width_t = _smearing_inputs(samples, sample_jacobian, widths, width_jacobian)
    inputs = _inputs(samples_v, stack, sample_t, thickness_jacobian, sld_jacobian, roughness_jacobian)
    active = _active_parameter_mask(inputs) | np.any(width_t != 0.0, axis=0)
    (n17, w17), (n33, w33), (n65, w65) = _C_RULES
    selected_inputs = inputs if np.all(active) else _selected_parameter_inputs(inputs, active)
    selected_width_t = width_t if np.all(active) else width_t[:, active]
    use_periodic = bool(stack.periodic_spans) and all(
        _span_normal_tangents_repeat(span, selected_inputs) for span in stack.periodic_spans
    )
    values, reduced = _kernel.smear_parratt_jacobian(
        np.ascontiguousarray(samples_v, dtype=np.float64),
        np.ascontiguousarray(selected_inputs.qz_jacobian, dtype=np.float64),
        np.ascontiguousarray(widths_v, dtype=np.float64),
        np.ascontiguousarray(selected_width_t, dtype=np.float64),
        float(wavelength_a),
        np.ascontiguousarray(stack.sld_a2, dtype=np.complex128),
        np.ascontiguousarray(selected_inputs.sld_jacobian, dtype=np.complex128),
        np.ascontiguousarray(stack.thickness_a, dtype=np.float64),
        np.ascontiguousarray(selected_inputs.thickness_jacobian, dtype=np.float64),
        np.ascontiguousarray(stack.roughness_a, dtype=np.float64),
        np.ascontiguousarray(selected_inputs.roughness_jacobian, dtype=np.float64),
        span_tuples(stack),
        use_periodic,
        n17,
        w17,
        n33,
        w33,
        n65,
        w65,
    )
    if np.all(active):
        return values, reduced
    jacobian = np.zeros((samples_v.size, inputs.parameter_count), dtype=float)
    jacobian[:, active] = reduced
    return values, jacobian
