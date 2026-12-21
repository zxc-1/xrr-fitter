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


def _resolved_thickness_totals(problem: FitEvaluationContext, unresolved: set[str]) -> tuple[float, ...]:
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
    corrected = _refracted_peaks(problem, qz, observed, unresolved)
    return _bracket_supported_peaks(peaks, supported, half_bin, corrected)


def _refracted_peaks(problem, qz, observed, unresolved):
    """A single-film phase uses sqrt(q**2 - 16 pi rho), not vacuum q.

    The declared composition supplies a starting refraction correction. Keep
    uncorrected launches alongside it because the fitted density is still free.
    """
    films = _resolvable_films(problem, unresolved)
    if len(films) != 1 or not isinstance(films[0], LayerSpec):
        return ()
    return _layer_refracted_peaks(problem, films[0], qz, observed, bilayer=False)


def _layer_refracted_peaks(problem, layer, qz, observed, *, bilayer):
    rho = material_sld(layer.material, layer.density_scale, problem.data.beam.effective_wavelength_a).real
    critical_squared = max(0.0, 16.0 * np.pi * rho)
    selected = qz > np.sqrt(critical_squared)
    if np.count_nonzero(selected) < 16:
        return ()
    corrected = np.sqrt(qz[selected] ** 2 - critical_squared)
    # Suppress the second film's critical edge when assigning a single mode
    # to one layer. Preserve the original single-film envelope and bracketing.
    envelope = corrected if bilayer else qz[selected]
    transformed = scaled_qz4_with_floor(envelope, observed[selected], problem.data.r_floor)
    return tuple(spectral_thickness_candidates(corrected, transformed, max_candidates=1 if bilayer else 3))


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


def _thickness_partition(
    problem: FitEvaluationContext, baseline: dict[str, float], unresolved: set[str]
) -> tuple[dict[str, float], float]:
    names = _ordinary_thickness_names(problem)
    variable_names = {coordinate.name for coordinate in problem.variables}
    free = {name: baseline[name] for name in names if name in variable_names and name not in unresolved}
    fixed_total = sum(baseline[name] for name in names) - sum(free.values())
    return free, fixed_total


def _native_thickness_names(problem):
    return {
        f"component.{index}.thickness_a"
        for index, layer in enumerate(problem.structure.components)
        if layer.name == "SiO2 native oxide"
    }


def _unresolved_thickness_names(problem: FitEvaluationContext, declared: dict[str, float]) -> set[str]:
    """Layers without a spectral mode keep their declared thickness in feature starts.

    The inserted native oxide is one. So is any ordinary layer declared thinner than one
    Fourier bin, 2*pi/ptp(qz) of the fitted signal: its Kiessig mode cannot separate from
    the zero-frequency term, so a spectral peak belongs to a resolvable film of the stack.
    Without a resolvable free layer the modes have no other owner and are shared as before.
    The declaration decides, not the context's initial values: a stage context carries its
    parent's geometry there.
    """
    native = _native_thickness_names(problem)
    resolution = _fourier_bin(problem)
    if resolution is None:
        return native
    names = {name for name in _ordinary_thickness_names(problem) if name not in native}
    thin = {name for name in names if declared[name] < resolution}
    free = {coordinate.name for coordinate in problem.variables}
    return native | thin if (names & free) - thin else native


def _fourier_bin(problem: FitEvaluationContext) -> float | None:
    qz, _observed = signal_feature_view(problem.data)
    span = float(np.ptp(qz)) if qz.size > 1 else 0.0
    return 2.0 * np.pi / span if span > 0.0 else None


def _resolvable_films(problem: FitEvaluationContext, unresolved: set[str]) -> list[object]:
    components = enumerate(problem.structure.components)
    return [layer for index, layer in components if f"component.{index}.thickness_a" not in unresolved]


def _resolved_film_modes(problem, limits, supported):
    declared = {item.name: item.initial for item in problem.parameter_definitions}
    unresolved = _unresolved_thickness_names(problem, declared)
    if limits.name in unresolved:
        return ()
    qz, observed = signal_feature_view(problem.data)
    modes = _refracted_peaks(problem, qz, observed, unresolved)
    if not modes:
        return ()
    resolution = 2.0 * np.pi / float(np.ptp(qz))
    return tuple(
        float(mode)
        for mode in modes
        if max(resolution, limits.lower) <= mode <= limits.upper
        and any(abs(mode - peak) <= resolution for peak in supported)
    )


def resolved_film_hint(problem: FitEvaluationContext, supported: tuple[float, ...]) -> tuple[str, float] | None:
    """Rank existing fits only when one free film can own a supported spectral mode."""
    if not supported or problem.constraint_rules or len(problem.variables) != 1:
        return None
    axis = problem.variables[0]
    if axis.name not in _ordinary_thickness_names(problem):
        return None
    matches = _resolved_film_modes(problem, problem.parameter_definitions[axis.parameter_index], supported)
    return (axis.name, matches[0]) if len(matches) == 1 else None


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
    Fixed layers and layers without a spectral mode retain their thickness; only
    independent resolvable ordinary-layer axes share the remaining total in their
    declared proportions. Periodic structures
    use their separate period hypotheses in the existing geometry search.
    """
    unresolved = _unresolved_thickness_names(problem, baseline)
    free, fixed_total = _thickness_partition(problem, baseline, unresolved)
    if not free or len(problem.variables) == len(free):
        return ()
    if len(free) > 1:
        return _layer_peak_starts(problem, baseline, free, unresolved)
    free_total = sum(free.values())
    starts = []
    for total in _resolved_thickness_totals(problem, unresolved):
        values = dict(baseline)
        values.update((name, (total - fixed_total) * baseline[name] / free_total) for name in free)
        unit = _encode_feature(problem, values)
        if unit is not None:
            starts.append(unit)
    return tuple(starts)


def first_bin_start(problem, baseline):
    """Test a film making one oscillation, without discarding a spectral bracket."""
    unresolved = _unresolved_thickness_names(problem, baseline)
    free, _fixed = _thickness_partition(problem, baseline, unresolved)
    if len(free) != 1:
        return None
    resolution = _fourier_bin(problem)
    if resolution is None:
        return None
    return _encode_feature(problem, baseline | {next(iter(free)): resolution})


def _layer_peak_starts(problem, baseline, free, unresolved):
    """Keep individual-layer and interface-separation assignments in full refinement.

    Finite Fourier resolution groups equivalent oxide shifts before the bounded
    launch set is filled. The native layer retains its independent declaration.
    """
    geometries = _layer_peak_geometries(problem, baseline, free, unresolved)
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


def _layer_peak_geometries(problem, baseline, free, unresolved):
    films = [
        (index, layer)
        for index, layer in enumerate(problem.structure.components)
        if f"component.{index}.thickness_a" in free
    ]
    fixed = tuple((name, baseline[name]) for name in _ordinary_thickness_names(problem) if name not in free)
    peaks = _resolved_thickness_totals(problem, unresolved)[::3]
    corrected = _bilayer_modes(problem, films, peaks)
    return (*corrected, *_individual_peak_geometries(films, peaks, fixed))


def _bilayer_mode_supported(problem, layer, qz, peaks, mode, resolution):
    """Compare a refracted thickness to modes measured on the vacuum q axis.

    The local frequency of d * sqrt(q² - qc²) is d * q / sqrt(q² - qc²).
    Use the mid-band frequency and its high-q limit to bracket a possible
    observed mode without relying on the singular slope at the edge.
    """
    rho = material_sld(layer.material, layer.density_scale, problem.data.beam.effective_wavelength_a).real
    critical = np.sqrt(max(0.0, 16.0 * np.pi * rho))
    middle = 0.5 * (max(critical, qz[0]) + qz[-1])
    apparent = mode * middle / np.sqrt(middle**2 - critical**2)
    return any(mode - resolution <= peak <= apparent + resolution for peak in peaks)


def _bilayer_modes(problem, films, peaks):
    """A resolved film may have a neighbor whose own fringe is lost in the first bin.

    Use each film's dispersion for its strongest mode and only keep a match
    within one resolution element of an observed peak. These two proposals
    share the nine-start cap with the uncorrected interface assignments.
    """
    if len(films) != 2 or not peaks:
        return ()
    qz, observed = signal_feature_view(problem.data)
    resolution = 2.0 * np.pi / float(np.ptp(qz))
    proposals = []
    for index, layer in films:
        if not isinstance(layer, LayerSpec):
            continue
        modes = _layer_refracted_peaks(problem, layer, qz, observed, bilayer=True)
        if modes and _bilayer_mode_supported(problem, layer, qz, peaks, modes[0], resolution):
            proposals.append(
                tuple((f"component.{i}.thickness_a", modes[0] if i == index else resolution) for i, _ in films)
            )
    return tuple(proposals)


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
