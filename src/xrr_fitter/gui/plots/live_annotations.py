"""Crosshair tracking, mask-point hit testing, and annotation positioning mixin for live plots."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from xrr_fitter.gui import theme
from xrr_fitter.gui.plots.crosshair import (
    crosshair_card_html,
    crosshair_card_offset,
    drawable_mask_targets,
    fit_range_caption_text,
    is_full_domain_range,
    nearest_mask_target,
    placeholder_html,
    resolve_crosshair_snapshot,
)

MASK_PICK_RADIUS_PX = 6.0


class LiveAnnotationMixin:
    """Manage floating crosshair readout, placeholder text, and point-mask picking without pyqtgraph imports."""

    def _refresh_fit_range_caption(self) -> None:
        if self._released:
            return
        if self._fit_range is None:
            self.fit_range_label_item.hide()
            return
        self.fit_range_label_item.setText(fit_range_caption_text(self._fit_range, self._xlabel))
        full = is_full_domain_range(self.observed_item.getData()[0], self._fit_range)
        self.fit_range_label_item.setOpacity(0.0 if full else 1.0)
        self._style_fit_range_region(full)
        self.fit_range_label_item.show()
        self._reposition_annotations()

    def fit_range_caption(self) -> str | None:
        if self._fit_range is None:
            return None
        return self.fit_range_label_item.toPlainText()

    def show_placeholder(self, text: str) -> None:
        self.apply_palette(theme.current_plot_palette())
        self.clear_series()
        self.clear_fit_range()
        self._placeholder_text = text
        muted = QColor.fromRgbF(*self._palette.muted)
        self._placeholder_item.setHtml(placeholder_html(text, muted.name()))
        self._placeholder_item.show()
        self._reposition_annotations()

    def placeholder_text(self) -> str | None:
        return self._placeholder_text

    def _hide_placeholder(self) -> None:
        self._placeholder_text = None
        self._placeholder_item.hide()

    def _reposition_annotations(self, *_args: object) -> None:
        if self._released:
            return
        view_box = self.plot_item.vb
        size = view_box.size()
        if size.width() <= 0.0 or size.height() <= 0.0:
            return
        (x0, x1), (y0, y1) = view_box.viewRange()
        px_x, px_y = view_box.viewPixelSize()
        self._placeholder_item.setPos((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        if self._fit_range is not None:
            low, high = self._fit_range
            centre = (max(low, x0) + min(high, x1)) / 2.0
            self.fit_range_label_item.setPos(centre, y1 - theme.SPACE_XS * px_y)
        self.sigma_label_item.setPos(x0 + theme.SPACE_XS * px_x, 1.0)

    def _set_crosshair_visible(self, visible: bool) -> None:
        for item in (
            self._crosshair_v,
            self._crosshair_h,
            self._crosshair_halo,
            self._crosshair_dot,
            self._crosshair_label,
        ):
            item.setVisible(visible)

    def _emit_cursor(self, x_view: float, y_view: float) -> None:
        if self._released:
            return
        y = 10.0**y_view if self.plot_item.ctrl.logYCheck.isChecked() else y_view
        self.cursor_moved.emit(float(x_view), float(y))

    def _emit_cursor_left(self) -> None:
        if self._released:
            return
        self.cursor_left.emit()

    def _update_crosshair_at(self, point_x: float, point_y: float) -> None:
        if self._released:
            return
        if not self._crosshair_enabled:
            self._set_crosshair_visible(False)
            return
        is_log = bool(self.plot_item.ctrl.logYCheck.isChecked())
        mod_data = self.model_item.getData()
        mod_vis = self.model_item.isVisible()
        if mod_data[0] is None or len(mod_data[0]) == 0:
            nominal = getattr(self, "nominal_item", None)
            if nominal is not None:
                mod_data = nominal.getData()
                mod_vis = nominal.isVisible()
        snap_x, snap_y, obs_val, mod_val = resolve_crosshair_snapshot(
            self.observed_item.getData(),
            mod_data,
            model_visible=mod_vis,
            point_x=point_x,
            point_y=point_y,
            is_log=is_log,
        )
        tokens = theme.DARK_TOKENS if self._palette is theme.DARK_PLOT_PALETTE else theme.LIGHT_TOKENS
        self._crosshair_v.setPos(snap_x)
        self._crosshair_h.setPos(snap_y)
        self._crosshair_halo.setData([snap_x], [obs_val])
        self._crosshair_dot.setData([snap_x], [obs_val])
        self._crosshair_label.setHtml(crosshair_card_html(tokens, snap_x, obs_val, mod_val))
        anchor, card_x, card_y = crosshair_card_offset(
            snap_x,
            snap_y,
            tuple(self.plot_item.vb.viewRange()[0]),
            tuple(self.plot_item.vb.viewPixelSize()),
        )
        self._crosshair_label.setAnchor(anchor)
        self._crosshair_label.setPos(card_x, card_y)
        self._set_crosshair_visible(True)

    def _on_scene_moved(self, scene_pos: object) -> None:
        if self._released:
            return
        if self.plot_item.sceneBoundingRect().contains(scene_pos):
            point = self.plot_item.vb.mapSceneToView(scene_pos)
            self._update_crosshair_at(point.x(), point.y())
            self._emit_cursor(point.x(), point.y())
        else:
            self._set_crosshair_visible(False)
            self._emit_cursor_left()
        self._set_mask_hover(self._target_at(scene_pos) if self._masking else None)

    def enable_masking(self, enabled: bool) -> None:
        self._masking = bool(enabled)
        if not self._masking:
            self._set_mask_hover(None)

    def _set_mask_targets(self, angles: object, values: object, *, log_axis: bool) -> None:
        self._mask_targets = drawable_mask_targets(angles, values, log_axis=log_axis)
        self._set_mask_hover(None)

    def _target_at(self, scene_pos: object) -> int | None:
        view_box = self.plot_item.vb
        size = view_box.size()
        if size.width() <= 0.0 or size.height() <= 0.0 or not view_box.sceneBoundingRect().contains(scene_pos):
            return None
        point = view_box.mapSceneToView(scene_pos)
        px_x, px_y = view_box.viewPixelSize()
        return nearest_mask_target(
            self._mask_targets,
            point_x=point.x(),
            point_y=point.y(),
            px_x=px_x,
            px_y=px_y,
            is_log=bool(self.plot_item.ctrl.logYCheck.isChecked()),
            pick_radius_px=MASK_PICK_RADIUS_PX,
        )

    def point_index_at(self, scene_pos: object) -> int | None:
        target = self._target_at(scene_pos)
        return None if target is None else int(self._mask_targets[0][target])

    def _set_mask_hover(self, target: int | None) -> None:
        if target == self._hover_target:
            return
        self._hover_target = target
        if target is None:
            self.mask_hover_item.setData([], [])
            self.unsetCursor()
            return
        _indices, x, y = self._mask_targets
        self.mask_hover_item.setData(x[target : target + 1], y[target : target + 1])
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _on_scene_clicked(self, event: object) -> None:
        if self._released or not self._masking or event.button() != Qt.MouseButton.LeftButton:
            return
        index = self.point_index_at(event.scenePos())
        if index is not None:
            self.point_mask_requested.emit(index)
