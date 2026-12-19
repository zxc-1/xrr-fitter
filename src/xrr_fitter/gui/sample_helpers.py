"""Pure structure and metric formatting helpers for the right-column SampleCard."""

from __future__ import annotations

import xrr_fitter.api as api


def nominal_nm(component) -> float:
    """Return nominal thickness in nm for a single layer or one period of a PeriodicBlock."""
    if isinstance(component, api.PeriodicBlock):
        return sum(layer.thickness_a for layer in component.layers) / 10.0
    return component.thickness_a / 10.0


def _layer_token(layer) -> str:
    """Return concise material formula or layer name."""
    material = getattr(layer, "material", None)
    formula = getattr(material, "formula", None)
    return formula if formula else layer.name


def _component_tokens(comp) -> tuple[str, ...]:
    """Extract material formula or display names from one structure component."""
    if isinstance(comp, api.PeriodicBlock):
        return tuple(_layer_token(layer) for layer in comp.layers)
    return (_layer_token(comp),)


def _unique_nonempty(items: list[str]) -> list[str]:
    """Deduplicate non-empty strings while preserving first-seen order."""
    seen: list[str] = []
    for item in items:
        if item and item not in seen:
            seen.append(item)
    return seen


def callout_labels(structure: api.StructureSpec | None) -> tuple[str, ...]:
    """Derive up to 3 concise material callouts from the active real StructureSpec."""
    if structure is None:
        return ()
    raw = [tok for comp in structure.components for tok in _component_tokens(comp)]
    labels = _unique_nonempty(raw)[:2]
    backing = structure.backing.formula if structure.backing.formula else (structure.backing.name or "Si")
    return (*labels, f"{backing} 基底")


def _dataset_fallback_name(ds: api.DatasetProject) -> str:
    """Return display name or dataset ID."""
    return ds.display_name if ds.display_name else ds.dataset_id


def sample_title_and_repeat(ds: api.DatasetProject, components) -> tuple[str, str]:
    """Return `(stack_title, repeat_pill_text)` for the active dataset."""
    blocks = [c for c in components if isinstance(c, api.PeriodicBlock)]
    if len(blocks) == 1:
        sub_names = " / ".join(layer.name for layer in blocks[0].layers[:2])
        title = f"{sub_names}  周期多层膜" if sub_names else blocks[0].name
        return title, f"× {blocks[0].repeats}"
    joined = " / ".join(c.name for c in components[:3])
    return (joined if joined else _dataset_fallback_name(ds)), ""


def _compact_head_text(ds: api.DatasetProject, components) -> str:
    blocks = [c for c in components if isinstance(c, api.PeriodicBlock)]
    if len(blocks) == 1:
        sub_names = " / ".join(layer.name for layer in blocks[0].layers[:2])
        return f"{sub_names or blocks[0].name}   ·   {blocks[0].repeats} 周期"
    if components:
        joined = " / ".join(c.name for c in components[:3])
        return f"{joined}   ·   {len(components)} 层"
    return _dataset_fallback_name(ds)


def compact_stack_summary(
    ds: api.DatasetProject | None,
    free_count: int,
    *,
    ink_color: str = "",
    mute_color: str = "",
) -> str:
    """Build the 2-line compact viewport summary for `SampleCard`."""
    if ds is None or ds.structure is None:
        return ""
    components = ds.structure.components
    total = sum(nominal_nm(c) * getattr(c, "repeats", 1) for c in components)
    head = _compact_head_text(ds, components)
    ink_style = f"color:{ink_color};" if ink_color else ""
    mute_style = f"color:{mute_color};" if mute_color else ""
    return (
        f"<div style='font-size:15px; font-weight:600; margin-bottom:10px; {ink_style}'>{head}</div>"
        f"<div style='font-size:13px; {mute_style}'>{total:.2f} nm   ·   {free_count} 个自由参数</div>"
    )


def metric_html(caption: str, value_nm: float, mute_color: str) -> str:
    """Format one 2-line inspector thickness metric block."""
    mono_css = "'Meslo LG S','Noto Sans SC',Menlo,Cascadia Mono,Consolas,DejaVu Sans Mono,monospace"
    return (
        f"<span style='font-size:13px; color:{mute_color};'>{caption}</span>"
        f"<br><span style='font-family:{mono_css}; font-size:18px; font-weight:600;'>{value_nm:.2f} nm</span>"
    )
