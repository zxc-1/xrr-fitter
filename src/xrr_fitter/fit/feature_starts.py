"""Data-resolved ordinary-layer thickness starts for coupled refinement.

Coarse geometry optimization can leave a detected thickness basin while material
and interface parameters are held. A bounded set of full-data spectral modes
provides independent launches with declared nuisance values. Bracketing each
mode by half a Fourier bin accounts for finite thickness resolution without
using specimen-specific starting values or broadening user parameter domains.
"""

from __future__ import annotations

import numpy as np

from xrr_fitter.evaluation import EvaluationConstraintError, PhysicalValueError, encode_physical_vector
from xrr_fitter.fit.global_search import _individual_peak_geometries
from xrr_fitter.fit.structure_evidence import structure_evidence
from xrr_fitter.fit.thickness_features import scaled_qz4_with_floor, signal_feature_view, spectral_thickness_candidates
from xrr_fitter.model.fitting import FitEvaluationContext
from xrr_fitter.model.structure import GradientLayerSpec, LayerSpec, PeriodicBlock
from xrr_fitter.physics.materials import material_sld


def _resolved_thickness_totals(problem: FitEvaluationContext) -> tuple[float, ...]:
    data = problem.data
    qz, observed = signal_feature_view(data)
    if qz.size < 16:
        return ()
    transformed = scaled_qz4_with_floor(qz, observed, data.r_floor)
    peaks = spectral_thickness_candidates(qz, transformed, max_candidates=3)
    strongest = spectral_thickness_candidates(qz, transformed, max_candidates=1)
    peaks = np.asarray(tuple(dict.fromkeys((*strongest, *peaks))))
    supported = structure_evidence(data, problem.structure).peak_positions_a
    half_bin = np.pi / float(np.ptp(qz))
    corrected = _refracted_peaks(problem, qz, observed)
    return _bracket_supported_peaks(peaks, supported, half_bin, corrected)


def _refracted_peaks(problem, qz, observed):
    """A single-film phase uses sqrt(q**2 - 16 pi rho), not vacuum q.

    The declared composition supplies a starting refraction correction. Keep
    uncorrected launches alongside it because the fitted density is still free.
    """
    films = [layer for layer in problem.structure.components if layer.name != "SiO2 native oxide"]
    if len(films) != 1 or not isinstance(films[0], LayerSpec):
        return ()
    layer = films[0]
    rho = material_sld(layer.material, layer.density_scale, problem.data.beam.effective_wavelength_a).real
    critical_squared = max(0.0, 16.0 * np.pi * rho)
    selected = qz > np.sqrt(critical_squared)
    if np.count_nonzero(selected) < 16:
        return ()
    corrected = np.sqrt(qz[selected] ** 2 - critical_squared)
    transformed = scaled_qz4_with_floor(qz[selected], observed[selected], problem.data.r_floor)
    return tuple(spectral_thickness_candidates(corrected, transformed, max_candidates=3))


def _bracket_supported_peaks(
    peaks: np.ndarray, supported: tuple[float, ...], half_bin: float, corrected: tuple[float, ...]
) -> tuple[float, ...]:
    starts = []
    for peak in peaks:
        if not any(abs(peak - observed) <= half_bin for observed in supported):
            continue
        alternative = _refraction_alternative(peak, corrected, half_bin)
        starts.extend((float(peak), float(peak - half_bin), float(alternative)))
    return tuple(starts)


def _refraction_alternative(peak, corrected, half_bin):
    nearby = [value for value in corrected if abs(value - peak) <= 2.0 * half_bin]
    return min(nearby, key=lambda value: abs(value - peak)) if nearby else peak + half_bin


def _ordinary_thickness_names(problem: FitEvaluationContext) -> tuple[str, ...]:
    if any(isinstance(component, PeriodicBlock) for component in problem.structure.components):
        return ()
    return tuple(
        f"component.{index}.thickness_a"
        for index, component in enumerate(problem.structure.components)
        if isinstance(component, (LayerSpec, GradientLayerSpec))
    )


def _thickness_partition(problem: FitEvaluationContext, baseline: dict[str, float]) -> tuple[dict[str, float], float]:
    names = _ordinary_thickness_names(problem)
    variable_names = {coordinate.name for coordinate in problem.variables}
    native = _native_thickness_names(problem)
    free = {name: baseline[name] for name in names if name in variable_names and name not in native}
    fixed_total = sum(baseline[name] for name in names) - sum(free.values())
    return free, fixed_total


def _native_thickness_names(problem):
    return {
        f"component.{index}.thickness_a"
        for index, layer in enumerate(problem.structure.components)
        if layer.name == "SiO2 native oxide"
    }


def native_interface_start(problem, baseline, defaults):
    """Challenge a buried-interface basin after resolving the primary films.

    Reset only independently declared native-layer geometry and the adjoining
    substrate roughness. Keeping film and instrument values avoids losing the
    already resolved high-contrast fringes to another global geometry launch.
    """
    thicknesses = _native_thickness_names(problem)
    if not thicknesses:
        return None
    names = thicknesses | {name.replace("thickness_a", "roughness_a") for name in thicknesses}
    names.add("backing.roughness_a")
    free = {item.name for item in problem.variables}
    reset = {name: defaults[name] for name in names & free}
    if not reset or all(np.isclose(baseline[name], value, rtol=1e-12, atol=1e-14) for name, value in reset.items()):
        return None
    return _encode_feature(problem, baseline | reset)


def thickness_feature_starts(problem: FitEvaluationContext, baseline: dict[str, float]) -> tuple[np.ndarray, ...]:
    """Retain at most nine data-resolved basins for coupled full refinement.

    Use declared nuisance values rather than roughness proportional to a thick
    feature. Half a Fourier bin brackets finite-resolution thickness estimates.
    Fixed layers retain their thickness; only independent ordinary-layer axes
    share the remaining total in their declared proportions. Periodic structures
    use their separate period hypotheses in the existing geometry search.
    """
    free, fixed_total = _thickness_partition(problem, baseline)
    if not free or len(problem.variables) == len(free):
        return ()
    if len(free) > 1:
        return _layer_peak_starts(problem, baseline, free)
    free_total = sum(free.values())
    starts = []
    for total in _resolved_thickness_totals(problem):
        values = dict(baseline)
        values.update((name, (total - fixed_total) * baseline[name] / free_total) for name in free)
        unit = _encode_feature(problem, values)
        if unit is not None:
            starts.append(unit)
    return tuple(starts)


def _layer_peak_starts(problem, baseline, free):
    """Keep individual-layer and interface-separation assignments in full refinement.

    Finite Fourier resolution groups equivalent oxide shifts before the bounded
    launch set is filled. The native layer retains its independent declaration.
    """
    geometries = _layer_peak_geometries(problem, baseline, free)
    qz, _observed = signal_feature_view(problem.data)
    half_bin = np.pi / float(np.ptp(qz))
    selected, starts = [], []
    for geometry in geometries:
        values = baseline | dict(geometry)
        point = np.array([values[name] for name in free])
        if any(np.max(np.abs(point - previous)) < half_bin for previous in selected):
            continue
        unit = _encode_feature(problem, values)
        if unit is None:
            continue
        selected.append(point)
        starts.append(unit)
        if len(starts) == 9:
            break
    return tuple(starts)


def _layer_peak_geometries(problem, baseline, free):
    films = [
        (index, layer)
        for index, layer in enumerate(problem.structure.components)
        if f"component.{index}.thickness_a" in free
    ]
    fixed = tuple((name, baseline[name]) for name in _ordinary_thickness_names(problem) if name not in free)
    peaks = _resolved_thickness_totals(problem)[::3]
    return _individual_peak_geometries(films, peaks, fixed)


def _within_thickness_bounds(problem, values):
    return all(
        definition.lower <= values[definition.name] <= definition.upper
        for definition in problem.parameter_definitions
        if definition.name.endswith(".thickness_a")
    )


def _encode_feature(problem, values):
    if not _within_thickness_bounds(problem, values):
        return None
    try:
        return encode_physical_vector(problem, values)
    except (EvaluationConstraintError, PhysicalValueError):
        # These are proposals, not solver attempts. Only feasible coordinates
        # enter the recorded launch set.
        return None
