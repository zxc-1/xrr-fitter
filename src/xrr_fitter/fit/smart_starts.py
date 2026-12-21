"""Bounded physical starts used only by automatic single-curve search."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from xrr_fitter.evaluation import EvaluationConstraintError, PhysicalValueError, encode_physical_vector, values_by_name
from xrr_fitter.fit.feature_starts import thickness_feature_starts
from xrr_fitter.fit.global_search import _periodic_geometry_group
from xrr_fitter.fit.initialization import estimate_initial_candidates
from xrr_fitter.fit.thickness_features import (
    autocorrelation_thickness_candidates,
    bragg_period_candidates,
    has_reliable_thickness_feature,
    kiessig_spacing_candidates,
    scaled_qz4_with_floor,
    signal_feature_view,
    spectral_thickness_candidates,
)
from xrr_fitter.model.fitting import FitEvaluationContext
from xrr_fitter.model.structure import GradientLayerSpec, LayerSpec, PeriodicBlock


def _declared_thicknesses(problem: FitEvaluationContext) -> dict[str, float]:
    values = {}
    for index, component in enumerate(problem.structure.components):
        if isinstance(component, (LayerSpec, GradientLayerSpec)):
            values[f"component.{index}.thickness_a"] = component.thickness_a
        elif isinstance(component, PeriodicBlock):
            values.update(
                (f"component.{index}.layer.{layer_index}.thickness_a", layer.thickness_a)
                for layer_index, layer in enumerate(component.layers)
            )
    return values


def _periodic_bragg_periods(problem: FitEvaluationContext) -> tuple[float, ...]:
    if not any(isinstance(component, PeriodicBlock) for component in problem.structure.components):
        return ()
    qz, observed = signal_feature_view(problem.data)
    if qz.size < 16:
        return ()
    transformed = scaled_qz4_with_floor(qz, observed, problem.data.r_floor)
    return bragg_period_candidates(qz, transformed)


def _has_corroborated_thickness(problem: FitEvaluationContext) -> bool:
    qz, observed = signal_feature_view(problem.data)
    if qz.size < 16:
        return False
    transformed = scaled_qz4_with_floor(qz, observed, problem.data.r_floor)
    spectral = spectral_thickness_candidates(qz, transformed)
    autocorrelation = autocorrelation_thickness_candidates(qz, transformed)
    spacing = kiessig_spacing_candidates(qz, transformed)
    resolution = 2.0 * np.pi / float(np.ptp(qz))
    return has_reliable_thickness_feature(spectral, autocorrelation, spacing, resolution)


def _eligible_thickness_names(problem, protected_names):
    declared = _declared_thicknesses(problem)
    free = {coordinate.name for coordinate in problem.variables}
    return (free & set(declared)) - set(protected_names)


def _preserves_other_parameters(values, baseline, eligible):
    return all(
        np.isclose(values[name], baseline[name], rtol=1e-12, atol=1e-12) for name in baseline if name not in eligible
    )


def _changes_eligible_thickness(values, baseline, eligible):
    return any(not np.isclose(values[name], baseline[name], rtol=1e-12, atol=1e-12) for name in eligible)


def _value_identity(values, names):
    return np.asarray([values[name] for name in names], dtype=float).tobytes()


def _periodic_feature_starts(problem, baseline, eligible, periods):
    if not periods:
        return ()
    initial = _periodic_initial(problem, periods)
    proposals = []
    for index, component in enumerate(problem.structure.components):
        if isinstance(component, PeriodicBlock):
            proposals.extend(_periodic_block_starts(problem, baseline, eligible, initial, index, component))
    return tuple(proposals)


def _periodic_initial(problem, periods):
    initial = estimate_initial_candidates(
        problem.data,
        problem.structure,
        problem.instrument,
        np.random.default_rng(problem.config.master_seed),
    )
    return replace(initial, period_a=periods)


def _periodic_block_starts(problem, baseline, eligible, initial, index, component):
    names = tuple(f"component.{index}.layer.{layer_index}.thickness_a" for layer_index in range(len(component.layers)))
    if not set(names).issubset(eligible):
        return ()
    declared = np.asarray([layer.thickness_a for layer in component.layers], dtype=float)
    geometries = _periodic_geometry_group(index, component, initial, np.random.default_rng(problem.config.master_seed))
    starts = []
    for geometry in geometries:
        if _same_period_ratio(geometry, names, declared):
            start = _encode_periodic_start(problem, baseline, geometry)
            if start is not None:
                starts.append(start)
    return tuple(starts)


def _same_period_ratio(geometry, names, declared):
    values = dict(geometry)
    ratios = np.asarray([values[name] for name in names]) / declared
    return np.allclose(ratios, ratios[0], rtol=1e-10, atol=1e-12) and not np.isclose(ratios[0], 1.0)


def _encode_periodic_start(problem, baseline, geometry):
    try:
        return encode_physical_vector(problem, baseline | dict(geometry))
    except (EvaluationConstraintError, PhysicalValueError):
        return None


def _unique_supported_starts(problem, baseline, eligible, maximum, periodic_periods):
    names = tuple(sorted(baseline))
    seen = {_value_identity(baseline, names)}
    selected = []
    periodic_values = _periodic_feature_starts(problem, baseline, eligible, periodic_periods)
    starts = (*thickness_feature_starts(problem, baseline), *periodic_values)
    for start in starts:
        values = values_by_name(problem, start)
        if not _preserves_other_parameters(values, baseline, eligible):
            continue
        if not _changes_eligible_thickness(values, baseline, eligible):
            continue
        key = _value_identity(values, names)
        if key in seen:
            continue
        seen.add(key)
        selected.append(start)
        if len(selected) == maximum:
            break
    return tuple(selected)


def smart_physical_starts(
    problem: FitEvaluationContext,
    baseline: dict[str, float],
    *,
    protected_names: tuple[str, ...] = (),
    limit: int | None = None,
) -> tuple[np.ndarray, ...]:
    """Return distinct, physically supported thickness alternatives.

    ``thickness_feature_starts`` accepts only modes supported by the measured
    curve and declared structure. Its spectral, autocorrelation, and fringe
    spacing checks therefore remain the authority for rejecting isolated peaks.
    """
    maximum = min(3, problem.config.final_seed_count - 1) if limit is None else limit
    if isinstance(maximum, bool) or not isinstance(maximum, int) or maximum < 1:
        raise ValueError("limit must be a positive integer")
    eligible = _eligible_thickness_names(problem, protected_names)
    periodic_periods = _periodic_bragg_periods(problem)
    if not eligible or (not periodic_periods and not _has_corroborated_thickness(problem)):
        return ()
    return _unique_supported_starts(problem, baseline, eligible, maximum, periodic_periods)


__all__ = ["smart_physical_starts"]
