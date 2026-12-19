"""XRR Studio 5-column layer-grouped parameter result table (`参数结果`).

Projects fitted thickness `d (nm)`, effective density `ρ (g/cm³)`, interface
roughness `σ (nm)`, and parameter boundary status (`范围内` / `固定` / `触及边界`)
per physical film layer and substrate.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from PySide6.QtCore import QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui import theme

STUDIO_RESULT_HEADERS: tuple[str, ...] = (
    "膜层",
    "厚度 d (nm)",
    "密度 ρ (g/cm³)",
    "粗糙度 σ (nm)",
    "状态",
)

LAYER_SWATCH_ROLE = Qt.ItemDataRole.UserRole + 21
PILL_KIND_ROLE = Qt.ItemDataRole.UserRole + 22
PALETTE_SWATCH_CYCLE: tuple[str, ...] = ("accent", "blue", "lav", "orange")


def _mono_font(px: int, weight: QFont.Weight = QFont.Weight.Medium) -> QFont:
    """Return a tabular monospace font for physical layer quantities."""
    font = QFont("Menlo")
    font.setStyleHint(QFont.StyleHint.Monospace)
    font.setPixelSize(px)
    font.setWeight(weight)
    return font


@dataclass(frozen=True, slots=True)
class LayerSummaryRow:
    """One rendered layer or substrate row in `StudioLayerResultTable`."""

    name: str
    swatch_role: str
    thickness_nm: str
    density_gcm3: str
    roughness_nm: str
    status_text: str
    status_kind: str


class _StudioLayerTableDelegate(QStyledItemDelegate):
    """Paint material color swatches, subtle row hairlines, and semantic status pills."""

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: N802 - Qt override
        """Custom-paint column 0 swatch, column 4 status pill, and bottom row divider."""
        tokens = theme.palette_tokens(option.palette)
        rect = option.rect
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(QPen(QColor(tokens.grid), 1.0))
        painter.drawLine(rect.left(), rect.bottom(), rect.right(), rect.bottom())

        col = index.column()
        if col == 0:
            self._paint_layer_cell(painter, option, tokens, rect, index)
        elif col == 4:
            self._paint_status_pill(painter, option, tokens, rect, index)
        else:
            painter.setFont(_mono_font(14, QFont.Weight.Medium))
            painter.setPen(QColor(tokens.body))
            painter.drawText(
                rect,
                int(Qt.AlignmentFlag.AlignCenter),
                str(index.data(Qt.ItemDataRole.DisplayRole) or "—"),
            )
        painter.restore()

    def _paint_layer_cell(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        tokens: theme.ThemeTokens,
        rect: QRect,
        index,
    ) -> None:
        """Draw the `10×10 rx=3` material swatch and bold layer symbol."""
        role = str(index.data(LAYER_SWATCH_ROLE) or "accent")
        swatch_col = getattr(tokens, role, tokens.accent)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(swatch_col))
        painter.drawRoundedRect(QRectF(rect.left() + 24.0, rect.center().y() - 5.0, 10.0, 10.0), 3.0, 3.0)
        t_font = QFont(option.font)
        t_font.setPixelSize(15)
        t_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(t_font)
        painter.setPen(QColor(tokens.ink))
        painter.drawText(
            QRect(rect.left() + 46, rect.top(), max(20, rect.width() - 52), rect.height()),
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            str(index.data(Qt.ItemDataRole.DisplayRole) or ""),
        )

    def _paint_status_pill(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        tokens: theme.ThemeTokens,
        rect: QRect,
        index,
    ) -> None:
        """Draw the `70×23` semantic status capsule (`范围内` / `固定` / `触及边界`)."""
        kind = str(index.data(PILL_KIND_ROLE) or "ok")
        text = str(index.data(Qt.ItemDataRole.DisplayRole) or "范围内")
        if kind == "warn":
            bg = QColor(tokens.orange)
            bg.setAlpha(32)
            fg = QColor(tokens.orange)
        elif kind == "fixed":
            bg = QColor(tokens.soft)
            fg = QColor(tokens.mute)
        else:
            bg = QColor(tokens.green_bg)
            fg = QColor(tokens.green)
        pill = QRectF(rect.center().x() - 35.0, rect.center().y() - 11.5, 70.0, 23.0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(bg)
        painter.drawRoundedRect(pill, 11.5, 11.5)
        p_font = QFont(option.font)
        p_font.setPixelSize(12)
        p_font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(p_font)
        painter.setPen(fg)
        painter.drawText(pill, int(Qt.AlignmentFlag.AlignCenter), text)


def _status_for_keys(
    keys: tuple[str, ...],
    defs: dict[str, api.ParameterDefinition],
    hits: set[str],
) -> tuple[str, str]:
    """Classify a layer's fitted status pill (`范围内`, `固定`, or `触及边界`)."""
    present = [defs[k] for k in keys if k in defs]
    if any(k in hits for k in keys):
        return "触及边界", "warn"
    if not present or all(d.locked or d.constrained for d in present):
        return "固定", "fixed"
    return "范围内", "ok"


def _layer_spec_row(
    layer: api.LayerSpec,
    prefix: str,
    swatch: str,
    values: dict[str, float],
    defs: dict[str, api.ParameterDefinition],
    hits: set[str],
) -> LayerSummaryRow:
    """Format one homogeneous film layer row."""
    k_d, k_r, k_s = f"{prefix}.thickness_a", f"{prefix}.density_scale", f"{prefix}.roughness_a"
    d_nm = values.get(k_d, layer.thickness_a) / 10.0
    bulk = layer.material.bulk_density_g_cm3
    rho_str = "—" if bulk is None else f"{values.get(k_r, 1.0) * bulk:.3f}"
    sig_nm = values.get(k_s, layer.roughness_a) / 10.0
    st_text, st_kind = _status_for_keys((k_d, k_r, k_s), defs, hits)
    short_name = layer.material.name.split(" · ")[0] or layer.name.split(" · ")[0]
    return LayerSummaryRow(short_name, swatch, f"{d_nm:.3f}", rho_str, f"{sig_nm:.3f}", st_text, st_kind)


def _component_rows(
    comp: object,
    comp_idx: int,
    color_idx: int,
    values: dict[str, float],
    defs: dict[str, api.ParameterDefinition],
    hits: set[str],
) -> tuple[list[LayerSummaryRow], int]:
    """Expand one structure component (normal, periodic, or gradient) into table rows."""
    prefix = f"component.{comp_idx}"
    if isinstance(comp, api.PeriodicBlock):
        built: list[LayerSummaryRow] = []
        for sub_idx, sub in enumerate(comp.layers):
            swatch = PALETTE_SWATCH_CYCLE[color_idx % len(PALETTE_SWATCH_CYCLE)]
            built.append(_layer_spec_row(sub, f"{prefix}.layer.{sub_idx}", swatch, values, defs, hits))
            color_idx += 1
        return built, color_idx
    swatch = PALETTE_SWATCH_CYCLE[color_idx % len(PALETTE_SWATCH_CYCLE)]
    if isinstance(comp, api.LayerSpec):
        return [_layer_spec_row(comp, prefix, swatch, values, defs, hits)], color_idx + 1
    if isinstance(comp, api.GradientLayerSpec):
        k_d, k_s = f"{prefix}.thickness_a", f"{prefix}.slice_roughness_a"
        d_nm = values.get(k_d, comp.thickness_a) / 10.0
        sig_nm = values.get(k_s, comp.slice_roughness_a) / 10.0
        st_text, st_kind = _status_for_keys((k_d, k_s), defs, hits)
        row = LayerSummaryRow(
            comp.name.split(" · ")[0], swatch, f"{d_nm:.3f}", "梯度", f"{sig_nm:.3f}", st_text, st_kind
        )
        return [row], color_idx + 1
    return [], color_idx


def _backing_spec_row(
    structure: api.StructureSpec,
    values: dict[str, float],
    defs: dict[str, api.ParameterDefinition],
    hits: set[str],
) -> LayerSummaryRow:
    """Format the semi-infinite substrate row (`∞` thickness)."""
    k_s = "backing.roughness_a"
    sig_nm = values.get(k_s, structure.backing_roughness_a) / 10.0
    bulk = structure.backing.bulk_density_g_cm3
    rho_str = "—" if bulk is None else f"{bulk:.3f}"
    st_text, st_kind = _status_for_keys((k_s,), defs, hits)
    base_name = structure.backing.name.split(" · ")[0]
    title = base_name if base_name.endswith("基底") else f"{base_name} 基底"
    return LayerSummaryRow(title, "subtle", "∞", rho_str, f"{sig_nm:.3f}", st_text, st_kind)


def _component_prefixes(defs: dict[str, api.ParameterDefinition]) -> list[str]:
    """Collect unique component parameter prefixes in declaration order."""
    prefixes: list[str] = []
    for name in defs:
        if not name.startswith("component."):
            continue
        parts = name.split(".")
        pref = ".".join(parts[:4]) if len(parts) >= 5 and parts[2] == "layer" else ".".join(parts[:2])
        if pref not in prefixes:
            prefixes.append(pref)
    return prefixes


def _fallback_definition_rows(
    defs: dict[str, api.ParameterDefinition],
    values: dict[str, float],
    hits: set[str],
) -> list[LayerSummaryRow]:
    """Synthesize layer rows when a fixture provides a `FitResult` without a `StructureSpec`."""
    rows: list[LayerSummaryRow] = []
    for idx, pref in enumerate(_component_prefixes(defs)):
        k_d, k_s = f"{pref}.thickness_a", f"{pref}.roughness_a"
        d_str = f"{values[k_d] / 10.0:.3f}" if k_d in values else "—"
        s_str = f"{values[k_s] / 10.0:.3f}" if k_s in values else "—"
        st_text, st_kind = _status_for_keys((k_d, f"{pref}.density_scale", k_s), defs, hits)
        swatch = "accent" if idx % 2 == 0 else "blue"
        rows.append(LayerSummaryRow(f"膜层 {idx + 1}", swatch, d_str, "—", s_str, st_text, st_kind))
    if "backing.roughness_a" in defs:
        s_val = values.get("backing.roughness_a", 0.0)
        st_text, st_kind = _status_for_keys(("backing.roughness_a",), defs, hits)
        rows.append(LayerSummaryRow("基底", "subtle", "∞", "—", f"{s_val / 10.0:.3f}", st_text, st_kind))
    return rows


def extract_layer_rows(
    structure: api.StructureSpec | None,
    result: object,
    candidate: object,
) -> list[LayerSummaryRow]:
    """Build layer-grouped result rows from fitted parameter values and `structure`."""
    values = {p.name: float(p.value) for p in candidate.parameters}
    defs = {d.name: d for d in result.parameter_definitions}
    unc = getattr(result, "uncertainty", None)
    hits = set(getattr(unc, "boundary_hits", ()) or ()) if unc is not None else set()
    if structure is None:
        return _fallback_definition_rows(defs, values, hits)
    rows: list[LayerSummaryRow] = []
    color_idx = 0
    for comp_idx, comp in enumerate(structure.components):
        built, color_idx = _component_rows(comp, comp_idx, color_idx, values, defs, hits)
        rows.extend(built)
    rows.append(_backing_spec_row(structure, values, defs, hits))
    return rows


class StudioLayerResultTable(QTableWidget):
    """5-column XRR Studio `参数结果` table (`膜层 | 厚度 | 密度 | 粗糙度 | 状态`)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        """Configure the read-only 5-column Studio layer summary table."""
        super().__init__(0, len(STUDIO_RESULT_HEADERS), parent)
        self.setObjectName("studioLayerResultTable")
        self.setHorizontalHeaderLabels(STUDIO_RESULT_HEADERS)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setShowGrid(False)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setItemDelegate(_StudioLayerTableDelegate(self))
        self.verticalHeader().hide()
        self.verticalHeader().setDefaultSectionSize(48)

        hdr = self.horizontalHeader()
        hdr.setFixedHeight(36)
        hdr.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        for col in (0, 1, 2, 3):
            hdr.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.setColumnWidth(4, 130)
        first_hdr = self.horizontalHeaderItem(0)
        if first_hdr is not None:
            first_hdr.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

    def project_layers(
        self,
        structure: api.StructureSpec | None,
        result: object | None,
        candidate: object | None,
    ) -> None:
        """Populate the 5-column layer table from the viewed candidate."""
        if result is None or candidate is None:
            self.setRowCount(0)
            return
        rows = extract_layer_rows(structure, result, candidate)
        self.setRowCount(len(rows))
        for r_idx, entry in enumerate(rows):
            self.setRowHeight(r_idx, 48)
            c0 = QTableWidgetItem(entry.name)
            c0.setData(LAYER_SWATCH_ROLE, entry.swatch_role)
            self.setItem(r_idx, 0, c0)
            self.setItem(r_idx, 1, QTableWidgetItem(entry.thickness_nm))
            self.setItem(r_idx, 2, QTableWidgetItem(entry.density_gcm3))
            self.setItem(r_idx, 3, QTableWidgetItem(entry.roughness_nm))
            c4 = QTableWidgetItem(entry.status_text)
            c4.setData(PILL_KIND_ROLE, entry.status_kind)
            self.setItem(r_idx, 4, c4)


def build_studio_values_header(
    parent: QWidget,
    on_toggle_all: Callable[[], None],
) -> tuple[QWidget, QLabel, QPushButton]:
    """Build the `参数结果` + `候选解 01` pill + `查看全部参数 →` header strip."""
    bar = QWidget(parent)
    bar.setFixedHeight(58)
    row = QHBoxLayout(bar)
    row.setContentsMargins(24, 6, 24, 4)
    row.setSpacing(12)

    title = QLabel("参数结果", bar)
    title.setObjectName("studioResultsTableTitle")
    pill = QLabel("候选解 01", bar)
    pill.setObjectName("studioRepeatPill")
    pill.setFixedHeight(23)
    pill.setAlignment(Qt.AlignmentFlag.AlignCenter)

    toggle = QPushButton("查看全部参数  →", bar)
    toggle.setObjectName("studioViewAllParamsButton")
    toggle.setCursor(Qt.CursorShape.PointingHandCursor)
    toggle.clicked.connect(on_toggle_all)

    row.addWidget(title)
    row.addWidget(pill)
    row.addStretch(1)
    row.addWidget(toggle)
    return bar, pill, toggle
