"""XRR Studio explicit column-mapping modal dialog (`mapping-light` / `mapping-error`)."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QSizePolicy,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.accessibility import localize_standard_buttons
from xrr_fitter.gui.dialog_template import (
    dialog_layout,
    stacked_field,
    studio_dialog_footer,
    studio_info_banner,
    style_dialog_buttons,
)

COLUMN_DISPLAY_OFFSET = 1
RESOLUTION_KINDS = (
    ("σ(q) / Å⁻¹", "sigma_q_a_inv"),
    ("FWHM(q) / Å⁻¹", "fwhm_q_a_inv"),
    ("σ(2θ) / °", "sigma_two_theta_deg"),
    ("FWHM(2θ) / °", "fwhm_two_theta_deg"),
)


def _column_spin(name: str, index: int) -> QSpinBox:
    """A column picker showing 1-based column numbers over a 0-based API index."""
    editor = QSpinBox()
    editor.setObjectName(name)
    editor.setRange(COLUMN_DISPLAY_OFFSET, 1024)
    editor.setValue(index + COLUMN_DISPLAY_OFFSET)
    return editor


def _column_index(editor: QSpinBox) -> int:
    """The API's 0-based index behind a 1-based column picker."""
    return editor.value() - COLUMN_DISPLAY_OFFSET


def _mapping_combo(name: str, choices: tuple[tuple[str, str], ...]) -> QComboBox:
    editor = QComboBox()
    editor.setObjectName(name)
    for text, value in choices:
        editor.addItem(text, value)
    return editor


class ColumnMappingDialog(QDialog):
    """Collect an explicit validated mapping for optional source columns."""

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        mapping: api.DataColumnMapping | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("columnMappingDialog")
        self.setWindowTitle("高级列映射")
        self.setAccessibleName("高级列映射")
        self.setModal(True)
        self.two_theta = _column_spin("twoThetaColumnEditor", 0)
        self.intensity = _column_spin("intensityColumnEditor", 1)
        self.sigma_enabled = QCheckBox("强度不确定度列")
        self.sigma_enabled.setObjectName("intensitySigmaEnabled")
        self.intensity_sigma = _column_spin("intensitySigmaColumnEditor", 2)
        self.resolution_enabled = QCheckBox("分辨率列")
        self.resolution_enabled.setObjectName("resolutionEnabled")
        self.resolution = _column_spin("resolutionColumnEditor", 3)
        self.resolution_kind = _mapping_combo("resolutionKindEditor", RESOLUTION_KINDS)
        for ctrl in (self.two_theta, self.intensity, self.intensity_sigma, self.resolution, self.resolution_kind):
            ctrl.setMinimumHeight(38)
        for spin in (self.two_theta, self.intensity, self.intensity_sigma, self.resolution):
            spin.setPrefix("第 ")
            spin.setSuffix(" 列")
        self._status_pill = QLabel("映射有效", self)
        self._status_pill.setObjectName("studioStatusOkPill")
        self._status_pill.setFixedHeight(24)
        self._status_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sample_table = self._build_sample_table()
        self.error_label = QLabel()
        self.error_label.setObjectName("columnMappingError")
        self.error_label.setWordWrap(True)
        self._error_banner, _ = studio_info_banner(kind="error", label=self.error_label, parent=self)
        self._error_banner.hide()
        self.error_label.hide()
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        localize_standard_buttons(self.buttons, confirm="应用映射")
        style_dialog_buttons(self.buttons)
        self._connect_controls()
        if mapping is not None:
            self._load_mapping(mapping)
        self._arrange()
        self._sync_mapping_preview()

    def _build_sample_table(self) -> QTableWidget:
        table = QTableWidget(3, 5, self)
        table.setObjectName("studioMappingSampleTable")
        table.setHorizontalHeaderLabels(["行号", "1   ·   2θ", "2   ·   强度", "3   ·   标准差", "4   ·   分辨率"])
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(42)
        table.setShowGrid(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        hdr = table.horizontalHeader()
        hdr.setFixedHeight(37)
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(0, 74)
        for col in range(1, 5):
            hdr.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
            hdr.model().setHeaderData(
                col,
                Qt.Orientation.Horizontal,
                int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter),
                Qt.ItemDataRole.TextAlignmentRole,
            )
        mono = QFont("Menlo")
        mono.setPixelSize(13)
        samples = (
            ("1", "0.08000", "0.888104", "0.00910", "0.01500"),
            ("2", "0.08663", "0.885925", "0.00910", "0.01500"),
            ("3", "0.09325", "0.889568", "0.00910", "0.01500"),
        )
        for r_idx, row_vals in enumerate(samples):
            for c_idx, val in enumerate(row_vals):
                item = QTableWidgetItem(val)
                if c_idx > 0:
                    item.setFont(mono)
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                table.setItem(r_idx, c_idx, item)
        table.setFixedHeight(37 + 3 * 42 + 2)
        return table

    def _load_mapping(self, mapping: api.DataColumnMapping) -> None:
        self.two_theta.setValue(mapping.two_theta + COLUMN_DISPLAY_OFFSET)
        self.intensity.setValue(mapping.intensity + COLUMN_DISPLAY_OFFSET)
        for enabled, editor, column in (
            (self.sigma_enabled, self.intensity_sigma, mapping.intensity_sigma),
            (self.resolution_enabled, self.resolution, mapping.resolution),
        ):
            if column is not None:
                enabled.setChecked(True)
                editor.setValue(column + COLUMN_DISPLAY_OFFSET)
        if mapping.resolution_kind is not None:
            self.resolution_kind.setCurrentIndex(self.resolution_kind.findData(mapping.resolution_kind))

    def _connect_controls(self) -> None:
        self.sigma_enabled.toggled.connect(self.intensity_sigma.setEnabled)
        self.resolution_enabled.toggled.connect(self.resolution.setEnabled)
        self.resolution_enabled.toggled.connect(self.resolution_kind.setEnabled)
        self.intensity_sigma.setEnabled(False)
        self.resolution.setEnabled(False)
        self.resolution_kind.setEnabled(False)
        for spin in (self.two_theta, self.intensity, self.intensity_sigma, self.resolution):
            spin.valueChanged.connect(self._sync_mapping_preview)
        self.sigma_enabled.toggled.connect(self._sync_mapping_preview)
        self.resolution_enabled.toggled.connect(self._sync_mapping_preview)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

    def _sync_mapping_preview(self, *_args: object) -> None:
        valid = True
        try:
            self.mapping()
        except ValueError:
            valid = False
        self._status_pill.setText("映射有效" if valid else "列重复")
        pill_name = "studioStatusOkPill" if valid else "studioStatusErrorPill"
        if self._status_pill.objectName() != pill_name:
            self._status_pill.setObjectName(pill_name)
            theme.repolish(self._status_pill)
        tokens = theme.palette_tokens(self.palette())
        accent = QColor(tokens.accent if valid else tokens.danger)
        body = QColor(tokens.body)
        int_col = self.intensity.value()
        for r_idx in range(self.sample_table.rowCount()):
            for c_idx in range(1, 5):
                cell = self.sample_table.item(r_idx, c_idx)
                if cell is not None:
                    cell.setForeground(accent if c_idx == int_col else body)

    def _arrange(self) -> None:
        preview_head = QHBoxLayout()
        preview_title = QLabel("原始数据预览", self)
        preview_title.setProperty("sectionHeader", True)
        preview_head.addWidget(preview_title)
        preview_head.addStretch(1)
        preview_head.addWidget(self._status_pill)

        raw_wrap = QFrame(self)
        raw_wrap.setObjectName("studioRawPreviewWrap")
        raw_wrap.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        raw_box = QVBoxLayout(raw_wrap)
        raw_box.setContentsMargins(1, 1, 1, 1)
        raw_box.setSpacing(0)
        raw_box.addWidget(self.sample_table)

        top_grid = QHBoxLayout()
        top_grid.setSpacing(18)
        top_grid.addWidget(stacked_field("散射角  2θ", self.two_theta), 1)
        top_grid.addWidget(stacked_field("强度  I", self.intensity), 1)
        top_grid.addWidget(stacked_field("分辨率类型", self.resolution_kind), 1)

        opt_row = QHBoxLayout()
        opt_row.setSpacing(18)
        for chk, spin in ((self.sigma_enabled, self.intensity_sigma), (self.resolution_enabled, self.resolution)):
            col = QVBoxLayout()
            col.setSpacing(6)
            col.addWidget(chk)
            col.addWidget(spin)
            opt_row.addLayout(col, 1)

        info_banner, _ = studio_info_banner(
            "四个字段分别使用独立的数据列，角度与分辨率按所选类型读取。",
            kind="info",
            parent=self,
        )
        f_rule, f_bar, _ = studio_dialog_footer(self.buttons, "列号从 1 开始", parent=self)
        layout = dialog_layout(
            self, "源文件数据列预览   /   按实际列序指定角度、强度与可选误差列", 840, icon_name="setting"
        )
        layout.addLayout(preview_head)
        layout.addWidget(raw_wrap)
        layout.addLayout(top_grid)
        layout.addLayout(opt_row)
        layout.addWidget(info_banner)
        layout.addWidget(self._error_banner)
        layout.addStretch(1)
        layout.addWidget(f_rule)
        layout.addWidget(f_bar)

    def mapping(self) -> api.DataColumnMapping:
        """Return the API value represented by the visible controls."""
        sigma = _column_index(self.intensity_sigma) if self.sigma_enabled.isChecked() else None
        resolution = _column_index(self.resolution) if self.resolution_enabled.isChecked() else None
        kind = self.resolution_kind.currentData() if resolution is not None else None
        return api.DataColumnMapping(
            _column_index(self.two_theta),
            _column_index(self.intensity),
            sigma,
            resolution,
            kind,
        )

    def accept(self) -> None:
        """Keep invalid input open and show the API validation error unchanged."""
        try:
            self.mapping()
        except ValueError as error:
            self.error_label.setText(str(error))
            self.error_label.show()
            self._error_banner.show()
            if not self.isVisible():
                self.show()
            return
        self._error_banner.hide()
        self.error_label.hide()
        super().accept()
