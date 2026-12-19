"""Pure math, formatting, and floating crosshair readout card helpers for live plots."""

from __future__ import annotations

import math
import re

import numpy as np
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen

from xrr_fitter.gui import theme
from xrr_fitter.gui.plots.series_key import overlay_style

SUPERSCRIPT_DIGITS = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
FINAL_UNIT = re.compile(r"\(([^()]*)\)\s*$")
TIGHT_UNITS = ("°",)


def without_decades(values: list[float], decades: list[float]) -> list[float]:
    """Preserve minor tick order while removing ticks coinciding with integer decades."""
    return [value for value in values if all(abs(value - decade) > 1e-9 for decade in decades)]


def decade_tick_levels(
    levels: list[tuple[float | None, list[float]]],
    min_val: float,
    max_val: float,
) -> list[tuple[float | None, list[float]]]:
    """Ensure integer powers of 10 occupy level 0 when at least one decade is visible."""
    low, high = sorted((float(min_val), float(max_val)))
    decades = [float(exponent) for exponent in range(math.ceil(low), math.floor(high) + 1)]
    if not decades:
        return levels
    if levels and all(abs(value - round(value)) <= 1e-9 for value in levels[0][1]):
        return levels
    thinned = [(spacing, without_decades(values, decades)) for spacing, values in levels]
    return [(1.0, decades), *thinned]


def format_decade_strings(values: object, scale: float) -> list[str] | None:
    """Format integer log exponents as `10ⁿ`; return `None` when values are non-integer."""
    vals = [float(v) for v in values]
    exponents = [round(v) for v in vals]
    if scale != 1.0 or any(abs(v - exp) > 1e-9 for v, exp in zip(vals, exponents, strict=True)):
        return None
    return [f"10{str(exponent).translate(SUPERSCRIPT_DIGITS)}" for exponent in exponents]


def fit_range_caption_text(span: tuple[float, float], xlabel: str) -> str:
    """Format `'拟合窗口 <low>–<high><unit>'` extracting the unit from `xlabel`."""
    low, high = span
    match = FINAL_UNIT.search(xlabel)
    unit = match.group(1) if match else ""
    suffix = unit if unit in TIGHT_UNITS else (f" {unit}" if unit else "")
    return f"拟合窗口 {low:g}–{high:g}{suffix}"


def is_full_domain_range(xs: object, span: tuple[float, float]) -> bool:
    """Return True when `span` covers at least 98% of the finite `xs` domain."""
    if xs is None or len(xs) < 2:
        return False
    arr = np.asarray(xs, dtype=float)
    finite = arr[np.isfinite(arr)]
    if finite.size < 2:
        return False
    domain_lo = float(np.min(finite))
    domain_hi = float(np.max(finite))
    domain_span = domain_hi - domain_lo
    if domain_span <= 0.0:
        return False
    lo, hi = span
    return (min(hi, domain_hi) - max(lo, domain_lo)) >= 0.98 * domain_span


def residual_edge_symbols(values: object) -> tuple[np.ndarray, list[str]]:
    """Return `(y_array, symbols)` orienting clamp triangles away from zero."""
    y = np.asarray(values, dtype=float)
    symbols = ["t1" if value > 0.0 else "t" for value in y]
    return y, symbols


def drawable_mask_targets(
    angles: object, values: object, *, log_axis: bool
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Filter finite (and positive on log axes) points into `(indices, x, y)` arrays."""
    x = np.asarray(angles, dtype=float)
    y = np.asarray(values, dtype=float)
    drawable = np.isfinite(x) & np.isfinite(y)
    if log_axis:
        drawable &= y > 0.0
    return (np.flatnonzero(drawable), x[drawable], y[drawable])


def nearest_mask_target(
    targets: tuple[np.ndarray, np.ndarray, np.ndarray],
    *,
    point_x: float,
    point_y: float,
    px_x: float,
    px_y: float,
    is_log: bool,
    pick_radius_px: float,
) -> int | None:
    """Return the index into `targets` within `pick_radius_px` screen pixels, or `None`."""
    indices, x, y = targets
    if not indices.size or px_x == 0.0 or px_y == 0.0:
        return None
    y_view = np.log10(y) if is_log else y
    distance = np.hypot((x - point_x) / px_x, (y_view - point_y) / px_y)
    nearest = int(np.argmin(distance))
    return nearest if float(distance[nearest]) <= pick_radius_px else None


def prepare_log_series(
    angles: object,
    observed: object,
    model: object | None,
    *,
    r_floor: float,
    mask: object | None,
) -> tuple[
    np.ndarray,
    np.ndarray,
    tuple[np.ndarray, np.ndarray],
    tuple[np.ndarray, np.ndarray],
    tuple[np.ndarray, np.ndarray],
    np.ndarray | None,
]:
    """Slice finite/excluded/clipped arrays and floored model values for log-R plots."""
    floor = float(r_floor)
    x = np.asarray(angles, dtype=float)
    values = np.asarray(observed, dtype=float)
    shown = np.maximum(values, floor)
    keep = np.ones(x.shape, dtype=bool) if mask is None else np.asarray(mask, dtype=bool)
    excluded = ~keep & np.isfinite(x) & np.isfinite(shown)
    clipped = np.isfinite(values) & (values < floor)
    floored_model = None if model is None else np.maximum(np.asarray(model, dtype=float), floor)
    return (
        x,
        shown,
        (x[keep], shown[keep]),
        (x[excluded], shown[excluded]),
        (x[clipped], np.full_like(x[clipped], floor)),
        floored_model,
    )


def prepare_raw_series(
    angles: object,
    raw: object,
    mask: object,
) -> tuple[np.ndarray, np.ndarray, tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]:
    """Split finite raw intensity points into included and excluded arrays."""
    x = np.asarray(angles, dtype=float)
    y = np.asarray(raw, dtype=float)
    keep = np.asarray(mask, dtype=bool)
    finite = np.isfinite(x) & np.isfinite(y)
    included = finite & keep
    excluded = finite & ~keep
    return x, y, (x[included], y[included]), (x[excluded], y[excluded])


def prepare_residual_series(
    angles: object,
    weighted: object,
    *,
    clamp_sigma: float,
    sigma_reference: bool,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Clamp weighted residuals and compute out-of-band edge coordinates and zero line."""
    x = np.asarray(angles, dtype=float)
    y = np.asarray(weighted, dtype=float)
    limit = clamp_sigma if sigma_reference else np.inf
    beyond = np.isfinite(y) & (np.abs(y) > limit)
    return x, np.clip(y, -limit, limit), x[beyond], np.sign(y[beyond]) * limit, np.zeros_like(x)


def placeholder_html(text: str, muted_hex: str) -> str:
    """Format centered placeholder HTML for empty diagnostic or live panes."""
    return (
        f'<div style="text-align:center; color:{muted_hex};">'
        f'<p style="font-size:13px; font-weight:500; margin:0;">{text}</p></div>'
    )


def prepare_overlay_entries(
    datasets: tuple[tuple[str, object, object], ...],
) -> list[tuple[str, str, str, np.ndarray, np.ndarray]]:
    """Compute decade-offset `(caption, colour, dash, x, y)` entries for overlay datasets."""
    entries: list[tuple[str, str, str, np.ndarray, np.ndarray]] = []
    for index, (label, angles, values) in enumerate(datasets):
        colour, dash = overlay_style(index)
        caption = label if index == 0 else f"{label} ×10{str(-index).translate(SUPERSCRIPT_DIGITS)}"
        entries.append(
            (
                caption,
                colour,
                dash,
                np.asarray(angles, dtype=float),
                np.asarray(values, dtype=float) * 10.0**-index,
            )
        )
    return entries


def nearest_series_point(xs: object, ys: object, x_val: float) -> tuple[float, float] | None:
    """Return the nearest `(x, y)` sample to `x_val` from 1D series arrays."""
    if xs is None or ys is None or len(xs) == 0:
        return None
    x_arr = np.asarray(xs, dtype=float)
    y_arr = np.asarray(ys, dtype=float)
    idx = int(np.argmin(np.abs(x_arr - x_val)))
    return float(x_arr[idx]), float(y_arr[idx])


def resolve_crosshair_snapshot(
    observed_data: tuple[object, object],
    model_data: tuple[object, object],
    *,
    model_visible: bool,
    point_x: float,
    point_y: float,
    is_log: bool,
) -> tuple[float, float, float, float | None]:
    """Compute `(snap_x, snap_view_y, obs_val, mod_val)` for the live crosshair.

    When `is_log=True`, pyqtgraph's `PlotDataItem.getData()` already yields Y
    coordinates in `log10` display space, so `nearest[1]` is `snap_view_y` and
    `10 ** snap_view_y` is the physical reflectance value.
    """
    nearest = nearest_series_point(observed_data[0], observed_data[1], point_x)
    snap_x = nearest[0] if nearest is not None else point_x
    snap_y = nearest[1] if nearest is not None else point_y
    obs_val = 10.0**snap_y if is_log else snap_y
    mod_pair = nearest_series_point(model_data[0], model_data[1], snap_x) if model_visible else None
    if mod_pair is None:
        mod_val = None
    else:
        mod_val = 10.0 ** mod_pair[1] if is_log else mod_pair[1]
    return snap_x, snap_y, obs_val, mod_val


def paint_crosshair_card(painter: QPainter, bounds: QRectF, tokens: theme.ThemeTokens, *, dark: bool) -> None:
    """Paint the floating rounded readout card background, stroke, and drop shadow."""
    rect = bounds.adjusted(1.0, 1.0, -1.0, -1.0)
    shadow = QColor(0, 0, 0, 72) if dark else QColor(20, 46, 68, 22)
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(shadow)
    painter.drawRoundedRect(rect.translated(0.0, 2.0), 9.0, 9.0)
    painter.setBrush(QColor(tokens.base))
    painter.setPen(QPen(QColor(tokens.stroke), 1.0))
    painter.drawRoundedRect(rect, 9.0, 9.0)
    painter.restore()


def crosshair_card_offset(
    snap_x: float,
    snap_y: float,
    x_range: tuple[float, float],
    pixel_size: tuple[float, float],
) -> tuple[tuple[int, int], float, float]:
    """Compute `(anchor, card_x, card_y)` keeping the readout card clear of the right border."""
    x0, x1 = x_range
    px_x, px_y = pixel_size
    on_right_edge = (x1 > x0) and (snap_x > x0 + 0.72 * (x1 - x0))
    anchor = (1, 1) if on_right_edge else (0, 1)
    dx = (-14.0 if on_right_edge else 14.0) * abs(px_x)
    dy = 12.0 * abs(px_y)
    return anchor, snap_x + dx, snap_y + dy


def crosshair_card_html(
    tokens: theme.ThemeTokens,
    x_val: float,
    obs_val: float | None,
    mod_val: float | None,
) -> str:
    """Render the inner table HTML for `CrosshairCardItem`."""
    mono_css = "'Meslo LG S','Noto Sans SC',Menlo,'Cascadia Mono',Consolas,'DejaVu Sans Mono',monospace"
    obs_row = (
        f'<tr><td style="padding:3px 16px 2px 0; color:{tokens.mute};">'
        f'<span style="color:{tokens.blue};">●</span> 观测</td>'
        f'<td style="text-align:right; font-family:{mono_css}; color:{tokens.body};">'
        f"{obs_val:.4e}</td></tr>"
        if obs_val is not None
        else ""
    )
    mod_row = (
        f'<tr><td style="padding:2px 16px 0 0; color:{tokens.mute};">'
        f'<span style="color:{tokens.orange};">●</span> 模型</td>'
        f'<td style="text-align:right; font-family:{mono_css}; color:{tokens.body};">'
        f"{mod_val:.4e}</td></tr>"
        if mod_val is not None
        else ""
    )
    return (
        f'<div style="padding:6px 10px; font-size:12px;">'
        f'<table cellspacing="0" cellpadding="0">'
        f'<tr><td style="padding:0 16px 4px 0; color:{tokens.mute}; font-weight:600;">2θ</td>'
        f'<td style="text-align:right; padding-bottom:4px; font-family:{mono_css};'
        f' font-weight:600; color:{tokens.ink};">{x_val:.4f}°</td></tr>'
        f'<tr><td colspan="2" style="border-top:1px solid {tokens.stroke}; padding-top:4px;"></td></tr>'
        f"{obs_row}{mod_row}</table></div>"
    )
