"""Pure formatting and card assembly helpers for the XRR Studio `样品结构` stack editor."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.sample_helpers import nominal_nm
from xrr_fitter.gui.structure import naming, rows
from xrr_fitter.gui.structure.stack import component_fill

CHILD_SWATCHES = ("#007B73", "#316ACE", "#7E63C9", "#D95C19")
NM_DECIMALS = 2
PARAMETERS_PER_LAYER = 3
DRIFT_KIND_LABELS = {"linear": "线性", "sine": "正弦", "random": "随机"}
DRIFT_TARGET_LABELS = {"thickness": "厚度", "roughness": "粗糙度"}

ELEMENT_CN_NAMES = {
    "Mo": "钼",
    "Si": "硅",
    "SiO2": "二氧化硅",
    "Al2O3": "氧化铝",
    "Si3N4": "氮化硅",
    "TaN": "氮化钽",
    "Zr": "锆",
    "Ru": "钌",
    "W": "钨",
    "B4C": "碳化硼",
    "Pt": "铂",
    "Au": "金",
    "Cu": "铜",
    "Air": "空气",
}


def format_nm3(value_a: float) -> str:
    """Format an Ångström length in nm at XRR Studio's 3 fixed decimals."""
    return f"{value_a / 10.0:.3f}"


def format_density3(material: api.MaterialSpec, scale: float = 1.0) -> str:
    """Format effective layer density in g/cm³ at 3 decimals, or `'—'` when unset."""
    if material.bulk_density_g_cm3 is None:
        return "—"
    return f"{float(material.bulk_density_g_cm3) * float(scale):.3f}"


def element_subtitle(material: api.MaterialSpec) -> str:
    """Return the short Chinese element/compound subtitle displayed beside a layer formula."""
    key = (material.formula or material.name or "").strip()
    return ELEMENT_CN_NAMES.get(key, "普通层")


def structure_diagram_caption(structure: api.StructureSpec) -> str:
    """Build the compact summary string painted at the bottom of the 3D structure schematic."""
    components = structure.components
    total_nm = sum(nominal_nm(c) * getattr(c, "repeats", 1) for c in components)
    blocks = [c for c in components if isinstance(c, api.PeriodicBlock)]
    if len(blocks) == 1:
        names = " / ".join(layer.name for layer in blocks[0].layers[:2]) or blocks[0].name
        return f"{names}   × {blocks[0].repeats}   ·   {total_nm:.2f} nm"
    joined = " / ".join(c.name for c in components[:2]) or "单层薄膜"
    return f"{joined}   ·   {total_nm:.2f} nm"


def periodic_block_extra(
    block: api.PeriodicBlock,
    fallback_label: str,
) -> tuple[str, tuple[str, tuple[str, str, str], str]]:
    """Return `(short_title, ROW_EXTRA_ROLE_tuple)` for a `PeriodicBlock` tree item."""
    short_title = " / ".join(layer.name for layer in block.layers[:2]) or fallback_label
    period_a = sum(float(layer.thickness_a) for layer in block.layers)
    mean_sigma_a = sum(float(layer.roughness_a) for layer in block.layers) / len(block.layers) if block.layers else 0.0
    extra = (f"{block.repeats} 个周期", (format_nm3(period_a), "—", format_nm3(mean_sigma_a)), "chevron")
    return short_title, extra


def dress_tree_items(tree: QTreeWidget, row_spec_role: int, row_extra_role: int) -> None:
    """Attach `LayerRow` widgets onto every top-level and child item in `tree`."""
    last = tree.topLevelItemCount() - 1
    for index in range(tree.topLevelItemCount()):
        item = tree.topLevelItem(index)
        spec = item.data(0, row_spec_role)
        extra = item.data(0, row_extra_role) or ("", ("—", "—", "—"), "")
        widget = rows.LayerRow(*spec, subtitle=extra[0], columns=extra[1], branch=extra[2])
        widget.set_semi_infinite(index in (0, last))
        widget.set_last(index == last)
        tree.setItemWidget(item, 0, widget)
        item.setSizeHint(0, widget.sizeHint())
        for child_idx in range(item.childCount()):
            _dress_child_item(tree, item.child(child_idx), row_spec_role, row_extra_role)


def _dress_child_item(tree: QTreeWidget, item: QTreeWidgetItem, row_spec_role: int, row_extra_role: int) -> None:
    """Attach a child `LayerRow` widget onto one periodic sublayer item."""
    extra = item.data(0, row_extra_role) or ("", ("—", "—", "—"), "child")
    widget = rows.LayerRow(*item.data(0, row_spec_role), subtitle=extra[0], columns=extra[1], branch=extra[2])
    tree.setItemWidget(item, 0, widget)
    item.setSizeHint(0, widget.sizeHint())


def install_studio_structure_card(editor: QWidget, stack_body: QVBoxLayout) -> QWidget:
    """Assemble the XRR Studio `样品结构` header bar, 3D schematic, and tabular layer tree."""
    from PySide6.QtWidgets import QSizePolicy

    from xrr_fitter.gui.film_art import FilmIllustration

    card = editor.stack_card
    stack_body.setContentsMargins(0, 12, 0, 16)
    stack_body.setSpacing(0)
    header = stack_body.itemAt(0).layout()
    header.setContentsMargins(22, 0, 20, 12)
    header.setSpacing(12)
    sep = QFrame(card)
    sep.setObjectName("studioStructureHeaderSep")
    sep.setFixedSize(1, 20)
    header.insertWidget(1, sep)
    subtitle = card.findChild(QLabel, "structureStackCardSubtitle")
    if subtitle is not None:
        header.removeWidget(subtitle)
        header.insertWidget(2, subtitle)
    header.addWidget(editor.oxide_button)
    header.addWidget(editor.add_periodic_button)
    header.addWidget(editor.add_layer_button)

    divider = QFrame(card)
    divider.setObjectName("studioReflectivityDivider")
    divider.setFixedHeight(1)
    stack_body.addWidget(divider)

    film = FilmIllustration(mode="structure")
    film.setMinimumWidth(196)
    film.setMaximumWidth(308)
    film.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
    film.setMinimumHeight(290)

    right_col = QVBoxLayout()
    right_col.setContentsMargins(0, 0, 0, 0)
    right_col.setSpacing(0)
    editor.columns_header = rows.StructureColumnsHeader(card)
    col_divider = QFrame(card)
    col_divider.setObjectName("studioReflectivityDivider")
    col_divider.setFixedHeight(1)
    right_col.addWidget(editor.columns_header)
    right_col.addWidget(col_divider)
    right_col.addWidget(editor.tree, 1)

    detail = QHBoxLayout()
    detail.setContentsMargins(20, 16, 20, 0)
    detail.setSpacing(16)
    detail.addWidget(film, 2)
    detail.addLayout(right_col, 3)
    stack_body.addLayout(detail, 1)
    editor.stack.setParent(card)
    editor.stack.hide()
    return film


def _nm2(value_a: float) -> str:
    """Format an Ångström length in nm at 2 decimals for accessible row descriptions."""
    return f"{value_a / 10.0:.{NM_DECIMALS}f}"


def _substance_text(material: api.MaterialSpec) -> str:
    """Describe layer density or explicit SLD source for accessible tooltips."""
    density = material.bulk_density_g_cm3
    if density is not None:
        return f"密度 {density:.{NM_DECIMALS}f}"
    return material.formula.strip() if material.formula is not None else "显式 SLD"


def layer_detail_text(layer: api.LayerSpec) -> str:
    """Build the single-line thickness/roughness/density summary for `layer`."""
    return " · ".join(
        (f"厚度 {_nm2(layer.thickness_a)}", f"粗糙 {_nm2(layer.roughness_a)}", _substance_text(layer.material))
    )


def medium_detail_text(material: api.MaterialSpec, roughness_a: float | None) -> str:
    """Build the accessible summary string for semi-infinite fronting or backing media."""
    if roughness_a is None:
        return "入射介质 · 半无限"
    substance = _substance_text(material)
    if material.bulk_density_g_cm3 is not None:
        substance = f"{substance}（锁定）"
    return f"粗糙 {_nm2(roughness_a)} · {substance}"


def describe_tree_item(item: QTreeWidgetItem, label: str, detail: str) -> None:
    """Populate screen-reader `AccessibleTextRole` and combined hover tooltip on `item`."""
    summary = f"{label} · {detail}" if detail else label
    extra = item.toolTip(0)
    text = f"{summary}\n{extra}" if extra else summary
    item.setToolTip(0, text)
    item.setData(0, Qt.ItemDataRole.AccessibleTextRole, text)


def build_medium_tree_item(
    name: str,
    material: api.MaterialSpec,
    roughness_a: float | None,
    *,
    spec_role: int,
    extra_role: int,
) -> QTreeWidgetItem:
    """Construct a semi-infinite fronting or backing `QTreeWidgetItem`."""
    reading = "半无限" if roughness_a is not None else "SLD 0 · 半无限"
    item = QTreeWidgetItem((name,))
    item.setData(0, Qt.ItemDataRole.UserRole, None)
    detail = medium_detail_text(material, roughness_a)
    item.setData(0, spec_role, (theme.DATA_NEUTRAL, name, detail, reading))
    sub = "入射介质" if roughness_a is None else "基底"
    cols = (
        "∞",
        "—" if roughness_a is None else format_density3(material),
        "—" if roughness_a is None else format_nm3(roughness_a),
    )
    item.setData(0, extra_role, (sub, cols, ""))
    describe_tree_item(item, name, detail)
    return item


def build_layer_tree_item(
    layer: api.LayerSpec,
    *,
    spec_role: int,
    extra_role: int,
    sublayer_role: int,
    swatch: str | None = None,
    branch: str = "",
    sub_index: int | None = None,
) -> QTreeWidgetItem:
    """Construct a tabular `QTreeWidgetItem` for one plain or periodic sublayer."""
    label = naming.expert_name(layer.name)
    short = label.split(naming.SEPARATOR)[0].strip() if branch else label
    item = QTreeWidgetItem((short,))
    if layer.transition is not None:
        branches = "、".join(
            f"{b.kind} 权重 {b.weight:g} 宽度 {b.thickness_a / 10.0:g} nm" for b in layer.transition.branches
        )
        item.setToolTip(0, f"界面过渡取代粗糙度：{branches}；切片上限 {layer.transition.microslab_max_a / 10.0:g} nm")
    cols = (
        format_nm3(layer.thickness_a),
        format_density3(layer.material, layer.density_scale),
        format_nm3(layer.roughness_a),
    )
    item.setData(0, spec_role, (swatch, short, layer_detail_text(layer), f"{PARAMETERS_PER_LAYER} 参数"))
    item.setData(0, extra_role, (element_subtitle(layer.material), cols, branch))
    if sub_index is not None:
        item.setData(0, sublayer_role, sub_index)
    return item


def build_component_tree_item(
    component: object,
    index: int,
    *,
    spec_role: int,
    extra_role: int,
    sublayer_role: int,
) -> QTreeWidgetItem:
    """Construct a top-level `QTreeWidgetItem` for any `StructureSpec` component."""
    label = naming.expert_name(component.name)
    swatch = component_fill(index)
    param_count = (
        PARAMETERS_PER_LAYER * len(component.layers)
        if isinstance(component, api.PeriodicBlock)
        else PARAMETERS_PER_LAYER
    )
    if isinstance(component, api.PeriodicBlock):
        item, label, detail = _build_periodic_tree_item(component, label, spec_role, extra_role, sublayer_role)
        swatch = "#007B73"
    elif isinstance(component, api.GradientLayerSpec):
        item = QTreeWidgetItem((label,))
        detail = f"厚度 {_nm2(component.thickness_a)} · 粗糙 {_nm2(component.roughness_a)} · SLD 梯度"
        item.setData(
            0, extra_role, ("梯度层", (format_nm3(component.thickness_a), "—", format_nm3(component.roughness_a)), "")
        )
    else:
        item = build_layer_tree_item(
            component,
            spec_role=spec_role,
            extra_role=extra_role,
            sublayer_role=sublayer_role,
            swatch=swatch,
        )
        detail = layer_detail_text(component)
    item.setData(0, Qt.ItemDataRole.UserRole, index)
    item.setData(0, spec_role, (swatch, label, detail, f"{param_count} 参数"))
    describe_tree_item(item, label, detail)
    return item


def _build_periodic_tree_item(
    block: api.PeriodicBlock,
    fallback: str,
    spec_role: int,
    extra_role: int,
    sublayer_role: int,
) -> tuple[QTreeWidgetItem, str, str]:
    """Construct an expandable parent tree item and child sublayer items for `block`."""
    short_title, extra = periodic_block_extra(block, fallback)
    display_title = (
        " / ".join(part.strip() for part in fallback.split("/") if part.strip())
        if "/" in fallback
        else (fallback or short_title)
    )
    item = QTreeWidgetItem((fallback or display_title,))
    detail = f"周期 ×{block.repeats} · {len(block.layers)} 层"
    if block.drift is not None:
        kind = DRIFT_KIND_LABELS.get(block.drift.kind, block.drift.kind)
        target = DRIFT_TARGET_LABELS.get(block.drift.target, block.drift.target)
        item.setToolTip(0, f"漂移：{kind} · 作用于{target}")
    item.setData(0, extra_role, extra)
    last = len(block.layers) - 1
    for sub_idx, layer in enumerate(block.layers):
        child = build_layer_tree_item(
            layer,
            spec_role=spec_role,
            extra_role=extra_role,
            sublayer_role=sublayer_role,
            swatch=CHILD_SWATCHES[sub_idx % len(CHILD_SWATCHES)],
            branch="last_child" if sub_idx == last else "child",
            sub_index=sub_idx,
        )
        describe_tree_item(child, naming.expert_name(layer.name), layer_detail_text(layer))
        item.addChild(child)
    return item, display_title, detail
