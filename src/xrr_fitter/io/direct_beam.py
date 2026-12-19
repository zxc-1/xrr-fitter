"""Find a direct-beam spike at the detector zero and the points it still dominates.

At recorded 2θ ≈ 0 the detector looks straight into the unreflected beam, a peak
centered on the detector zero. The specular signal there is held down by the
footprint: below the spill angle the sample intercepts a share of the beam that
grows with sin θ, so the reflected intensity rises from (almost) nothing. A beam
therefore appears as "fall, then rise" — a spike falling away from the first
points, a trough, and then the footprint rise.

The search only looks at points with qz below ``SUBCRITICAL_QZ_A_INV``, under the
total-reflection edge of any dense film. There the specular part is a background
plus a footprint rise that saturates at an unknown spill angle, so a Gaussian beam
on top of that two-segment line is the local alternative. A beam must pass
a search-adjusted test at a nominal 5σ threshold before its refined width
and share of the fitted intensity decide which leading
points the import leaves out of the default fit mask.

The physics above is that of a raw, footprint-limited scan. A curve that has been
footprint-corrected or simulated without a footprint has a flat sub-critical
plateau instead; a beam on it never "rises" again and is not claimed, but an
artificial dip carved into such a plateau would be read as one. Every exclusion is
therefore named in the import warning and can be undone in the fit mask.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, sqrt

import numpy as np

DIRECT_BEAM_EXCLUDED = "direct_beam_excluded"
DIRECT_BEAM_DETECTED = "direct_beam_detected"
DIRECT_BEAM_RESTORED = "direct_beam_restored"
# A point stays out of the default fit while the fitted beam is more than this
# share of its fitted intensity.
BEAM_SHARE_LIMIT = 1e-3
# One-sided normal tail probability beyond 5σ, the conventional discovery level.
DISCOVERY_P_VALUE = 2.866515718791939e-07
# Below the total-reflection edge of every dense film material: the lightest ones,
# liquid hydrocarbons and polymers, have qc ≈ 0.018–0.022 Å⁻¹ (water 0.0217 Å⁻¹).
SUBCRITICAL_QZ_A_INV = 0.015
# Gaussian amplitude, width and center, plus background, footprint slope and spill
# knee. Two further points leave the F statistic two residual degrees of freedom.
FULL_PARAMETERS = 6
MINIMUM_POINTS = FULL_PARAMETERS + 2
# The rise after the trough, and the beam-free part of it, each need points of
# their own rather than one or two readings.
MINIMUM_RISE_POINTS = 3
# The detector zero must sit inside the spike's core (two widths of its center).
CENTER_REACH_WIDTHS = 2.0
# Search resolution only; the width is refined continuously afterwards.
WIDTH_GRID = 48
KNEE_GRID = 24
CENTER_STEP = 0.25
REFINE_STEPS = 40
# Fraction kept per golden-section step.
GOLDEN_SECTION = (sqrt(5.0) - 1.0) / 2.0


@dataclass(frozen=True, slots=True)
class DirectBeam:
    """A significant spike at the detector zero and the leading points it dominates."""

    center_deg: float
    width_deg: float
    peak_intensity: float
    p_value: float
    cut_deg: float
    excluded: np.ndarray


@dataclass(frozen=True, slots=True)
class _Window:
    """Sub-critical points on the recorded 2θ axis, ascending."""

    x: np.ndarray
    y: np.ndarray
    weights: np.ndarray
    spacing: float
    peak: int
    trough: int


@dataclass(frozen=True, slots=True)
class _Fit:
    rss: float
    coefficients: np.ndarray
    width: float
    center: float
    knee: float


def _median3(values: np.ndarray) -> np.ndarray:
    smoothed = values.copy()
    smoothed[1:-1] = np.median(np.stack((values[:-2], values[1:-1], values[2:])), axis=0)
    return smoothed


def _reaches_detector_zero(angles: np.ndarray, spacing: float) -> bool:
    non_negative = angles[angles >= 0.0]
    if non_negative.size == 0:
        return False
    return bool(np.any(angles < 0.0) or np.min(non_negative) <= 0.5 * spacing)


def _uncertainty(y: np.ndarray, sigma: np.ndarray, region: np.ndarray) -> np.ndarray:
    declared = sigma[region]
    if np.all(np.isfinite(declared) & (declared > 0.0)):
        return declared
    return np.sqrt(y)


def _window(
    two_theta: np.ndarray,
    intensity: np.ndarray,
    qz: np.ndarray,
    sigma: np.ndarray,
) -> _Window | None:
    """The sub-critical points of a scan that reaches the detector zero and falls, then rises."""
    finite = np.isfinite(two_theta) & np.isfinite(intensity)
    angles = np.unique(two_theta[finite])
    if angles.size < MINIMUM_POINTS:
        return None
    spacing = float(np.median(np.diff(angles)))
    if not _reaches_detector_zero(angles, spacing):
        return None
    with np.errstate(invalid="ignore"):
        subcritical = finite & (two_theta >= 0.0) & np.isfinite(qz) & (qz < SUBCRITICAL_QZ_A_INV) & (intensity > 0.0)
    region = np.flatnonzero(subcritical)
    if region.size < MINIMUM_POINTS:
        return None
    y = intensity[region]
    trough = int(np.argmin(_median3(y)))
    peak = int(np.argmax(y[: trough + 1]))
    if peak == trough or region.size - 1 - trough < MINIMUM_RISE_POINTS:
        return None
    weights = 1.0 / _uncertainty(y, sigma, region)
    return _Window(two_theta[region], y, weights, spacing, peak, trough)


def _solve(columns: np.ndarray, window: _Window) -> tuple[np.ndarray, float]:
    weighted = columns * window.weights[:, None]
    target = window.y * window.weights
    coefficients, *_ = np.linalg.lstsq(weighted, target, rcond=None)
    residual = target - weighted @ coefficients
    return coefficients, float(residual @ residual)


def _knees(window: _Window) -> np.ndarray:
    candidates = window.x[window.trough + 1 :]
    if candidates.size > KNEE_GRID:
        candidates = candidates[np.linspace(0, candidates.size - 1, KNEE_GRID).round().astype(int)]
    return np.append(candidates, np.inf)


def _beam_free_rss(window: _Window) -> float:
    """Envelope of all possible spill knees, independent of the selected trough.

    A clipped line with its knee between adjacent samples is a linear
    combination of the two adjacent clipped lines. Allow both coefficients
    to vary freely, including a straight rise at the final knot.
    """
    ones = np.ones_like(window.x)
    return min(
        _solve(np.column_stack((ones, np.minimum(window.x, left), np.minimum(window.x, right))), window)[1]
        for left, right in zip(window.x[:-1], window.x[1:], strict=True)
    )


def _batched(window: _Window, footprint: np.ndarray, gaussians: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Weighted least squares for every candidate width at once."""
    base = np.broadcast_to(np.stack((np.ones_like(window.x), footprint)), (gaussians.shape[0], 2, window.x.size))
    design = np.concatenate((gaussians[:, None, :], base), axis=1) * window.weights
    target = window.y * window.weights
    normal = design @ np.swapaxes(design, 1, 2)
    coefficients = (np.linalg.pinv(normal) @ (design @ target)[..., None])[..., 0]
    residual = target - np.einsum("mk,mkn->mn", coefficients, design)
    rss = np.einsum("mn,mn->m", residual, residual)
    return coefficients, np.where(coefficients[:, 0] > 0.0, rss, np.inf)


def _grid_fit(window: _Window, knees: np.ndarray, widths: np.ndarray) -> tuple[_Fit, int] | None:
    step = CENTER_STEP * window.spacing
    centers = np.arange(window.x[0] - window.spacing, window.x[window.peak] + window.spacing + 0.5 * step, step)
    best: tuple[_Fit, int] | None = None
    for center in centers:
        gaussians = np.exp(-0.5 * ((window.x[None, :] - center) / widths[:, None]) ** 2)
        for knee in knees:
            coefficients, rss = _batched(window, np.minimum(window.x, knee), gaussians)
            index = int(np.argmin(rss))
            if np.isfinite(rss[index]) and (best is None or rss[index] < best[0].rss):
                fit = _Fit(float(rss[index]), coefficients[index], float(widths[index]), float(center), float(knee))
                best = (fit, index)
    return best


def _fit_at_width(window: _Window, fit: _Fit, width: float) -> _Fit:
    gaussian = np.exp(-0.5 * ((window.x - fit.center) / width) ** 2)
    columns = np.column_stack((gaussian, np.ones_like(window.x), np.minimum(window.x, fit.knee)))
    coefficients, rss = _solve(columns, window)
    return _Fit(rss if coefficients[0] > 0.0 else np.inf, coefficients, width, fit.center, fit.knee)


def _refined(window: _Window, fit: _Fit, widths: np.ndarray, index: int) -> _Fit:
    """Golden-section search of the width between the grid neighbours of the best one."""
    low = np.log(widths[max(index - 1, 0)])
    high = np.log(widths[min(index + 1, widths.size - 1)])
    for _ in range(REFINE_STEPS):
        left, right = high - GOLDEN_SECTION * (high - low), low + GOLDEN_SECTION * (high - low)
        if _fit_at_width(window, fit, float(np.exp(left))).rss < _fit_at_width(window, fit, float(np.exp(right))).rss:
            high = right
        else:
            low = left
    refined = _fit_at_width(window, fit, float(np.exp(0.5 * (low + high))))
    return refined if refined.rss < fit.rss else fit


def _beam_fit(window: _Window, knees: np.ndarray) -> tuple[_Fit, float] | None:
    widths = np.geomspace(0.25 * window.spacing, float(window.x[-1]), WIDTH_GRID)
    found = _grid_fit(window, knees, widths)
    if found is None:
        return None
    fit, index = found
    # The continuous width is only for estimating the mask, never for discovery.
    p_value = _search_probability(window, fit.rss)
    return _refined(window, fit, widths, index), p_value


def _search_probability(window: _Window, grid_rss: float) -> float:
    """Bonferroni bound under independent Gaussian errors with fixed relative precision.

    For the true knee interval the null has at most three columns. Adding
    a fixed grid Gaussian and a different clipped rise adds at most two.
    The joint five-column fit cannot have higher RSS than the grid fit,
    and the best null RSS cannot exceed the true interval's RSS. Thus the
    F(2, n-5) tail for their ratio is conservative. Count every possible
    centre and knee before the data-dependent peak/trough restrictions.
    Precision inferred from observed counts makes the bound approximate.
    """
    null_rss = _beam_free_rss(window)
    if null_rss <= 0.0 or grid_rss >= null_rss:
        return 1.0
    centers = 1 + ceil((np.ptp(window.x) / window.spacing + 2.0) / CENTER_STEP)
    trials = centers * WIDTH_GRID * (window.x.size + 1)
    tail = (grid_rss / null_rss) ** (0.5 * (window.x.size - 5))
    return min(1.0, float(trials * tail))


def _beam(window: _Window, fit: _Fit) -> np.ndarray:
    return fit.coefficients[0] * np.exp(-0.5 * ((window.x - fit.center) / fit.width) ** 2)


def _model(window: _Window, fit: _Fit) -> np.ndarray:
    background, slope = fit.coefficients[1:]
    return _beam(window, fit) + background + slope * np.minimum(window.x, fit.knee)


def _falls_then_rises(window: _Window, fit: _Fit) -> bool:
    model = _model(window, fit)
    lowest = float(np.min(model))
    return bool(model[window.peak] > lowest < model[-1])


def _accepted(window: _Window, fit: _Fit, p_value: float) -> bool:
    return bool(
        p_value < DISCOVERY_P_VALUE
        and fit.coefficients[2] > 0.0
        and abs(fit.center) <= CENTER_REACH_WIDTHS * fit.width
        and _falls_then_rises(window, fit)
    )


def _cut(window: _Window, fit: _Fit) -> float | None:
    """First angle from the peak on where the beam is within its share limit.

    The beam-free footprint rise must itself be observed below the critical edge;
    a beam that only clears its limit at the last few sub-critical points leaves
    its separation from the specular curve to extrapolation, so it is refused.
    """
    beam = _beam(window, fit)[window.peak :]
    clear = np.flatnonzero(beam <= BEAM_SHARE_LIMIT * _model(window, fit)[window.peak :])
    if clear.size == 0 or beam.size - clear[0] < MINIMUM_RISE_POINTS:
        return None
    return float(window.x[window.peak + clear[0]])


def detect_direct_beam(
    two_theta_deg: np.ndarray,
    intensity: np.ndarray,
    qz_a_inv: np.ndarray,
    intensity_sigma: np.ndarray,
) -> DirectBeam | None:
    """Return the beam and the points it dominates, or ``None`` when none is evident.

    ``None`` also covers spikes that cannot be separated from the specular curve:
    a scan that never reaches the detector zero, too few sub-critical points, or a
    beam still above its share limit at the last sub-critical point.
    """
    two_theta = np.asarray(two_theta_deg, dtype=float)
    window = _window(
        two_theta,
        np.asarray(intensity, dtype=float),
        np.asarray(qz_a_inv, dtype=float),
        np.asarray(intensity_sigma, dtype=float),
    )
    if window is None:
        return None
    knees = _knees(window)
    found = _beam_fit(window, knees)
    if found is None:
        return None
    fit, p_value = found
    cut = _cut(window, fit) if _accepted(window, fit, p_value) else None
    if cut is None:
        return None
    with np.errstate(invalid="ignore"):
        excluded = np.isfinite(two_theta) & (two_theta < cut)
    return DirectBeam(fit.center, fit.width, float(fit.coefficients[0]), p_value, cut, excluded)


def direct_beam_warning(beam: DirectBeam, removed_two_theta_deg: np.ndarray) -> str:
    """Describe the detection and the import's own default mask decision."""
    found = (
        f"检测到 2θ≈{beam.center_deg:.3f}° 处的直射束尖峰（高斯宽度 σ={beam.width_deg:.4f}°，"
        f"峰值≈{beam.peak_intensity:.3g}，搜索校正后估计 p={beam.p_value:.1e}）"
    )
    if removed_two_theta_deg.size == 0:
        return f"{DIRECT_BEAM_DETECTED}: {found}；有效点上直射束占计数都不超过 0.1%，拟合掩码未改动。"
    return (
        f"{DIRECT_BEAM_EXCLUDED}: {found}；导入默认掩码已排除直射束仍占计数超过 0.1% 的 "
        f"{removed_two_theta_deg.size} 个点（2θ ≤ {float(np.max(removed_two_theta_deg)):.3f}°），"
        "可在拟合范围或点掩码中恢复。"
    )


def _near_zero_notice(two_theta: np.ndarray, offset: float) -> list[str]:
    theta = two_theta / 2.0 + offset
    angles = np.unique(theta[np.isfinite(theta)])
    if angles.size < 2:
        return []
    half_spacing = 0.5 * float(np.median(np.diff(angles)))
    if np.min(np.abs(angles)) > half_spacing:
        return []
    return [
        "near_zero_incident_angle: 数据含入射角零点附近观测，导入未检测到可与反射曲线分开的直射束尖峰，"
        "拟合掩码未改动；若低角区仍有直射束，请对受影响的点设置掩码。"
    ]


def default_fit_mask(
    two_theta_deg: np.ndarray,
    intensity: np.ndarray,
    qz_a_inv: np.ndarray,
    intensity_sigma: np.ndarray,
    validation: np.ndarray,
    angle_offset_deg: float,
) -> tuple[np.ndarray, list[str]]:
    """The import's own fit mask: every valid point except a detected direct beam.

    Validity is a property of the data and stays untouched; only the default fit
    choice changes, and the returned warning names what it left out.
    """
    two_theta = np.asarray(two_theta_deg, dtype=float)
    beam = detect_direct_beam(two_theta, intensity, qz_a_inv, intensity_sigma)
    if beam is None:
        return validation, _near_zero_notice(two_theta, angle_offset_deg)
    removed = validation & beam.excluded
    return validation & ~beam.excluded, [direct_beam_warning(beam, two_theta[removed])]


def restored_direct_beam_warning(restored_two_theta_deg: np.ndarray) -> str:
    """State that the current mask puts beam-dominated points back into the fit."""
    return (
        f"{DIRECT_BEAM_RESTORED}: 当前拟合掩码重新纳入了导入时按直射束排除的 "
        f"{restored_two_theta_deg.size} 个点（2θ ≤ {float(np.max(restored_two_theta_deg)):.3f}°），"
        "这些点仍含直射束贡献。"
    )
