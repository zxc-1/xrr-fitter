"""Temporary search windows are explicit, clipped, reversible parameter edits."""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QPushButton
from tests.gui.test_parameter_table import _panel

import xrr_fitter.api as api
from xrr_fitter.gui.parameters.temporary_bounds import TemporaryBoundsController

NAME = "component.0.thickness_a"


def _setting(panel, name=NAME):
    dataset = panel.document.project.datasets[0]
    return next(item for item in dataset.parameter_settings if item.name == name)


def _set_user_bounds(panel):
    panel.set_parameter(NAME, initial=40.0, lower=20.0, upper=60.0, freedom=api.ParameterFreedom.FREE)
    return _setting(panel)


def _fixed_component_settings(panel, *, except_name=None):
    return tuple(
        api.ParameterSetting(item.name, item.initial, item.lower, item.upper, api.ParameterFreedom.FIXED)
        for item in panel.definitions
        if item.name != except_name and item.name.startswith("component.")
    )


def test_temporary_window_clips_to_declaration_and_preserves_initial_source(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    original = _set_user_bounds(panel)

    assert panel.apply_temporary_bounds(percent=5.0)
    narrowed = _setting(panel)
    assert narrowed.lower == 38.0
    assert narrowed.upper == 42.0
    assert narrowed.initial == original.initial
    assert narrowed.initial_source == "user"
    assert panel.has_temporary_bounds()


def test_panel_delegates_temporary_bounds_lifecycle(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)

    assert isinstance(panel._temporary_bounds_controller, TemporaryBoundsController)
    assert not panel.has_temporary_bounds()


def test_temporary_window_restore_is_undoable(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    original = _set_user_bounds(panel)
    assert panel.apply_temporary_bounds(percent=5.0)
    narrowed = _setting(panel)

    assert panel.restore_temporary_bounds()
    assert _setting(panel) == original
    assert not panel.has_temporary_bounds()
    assert panel.document.undo()
    assert _setting(panel) == narrowed
    assert panel.has_temporary_bounds()


def test_temporary_window_excludes_fixed_range_only_and_instrument_parameters(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    original_settings = tuple(
        api.ParameterSetting(
            definition.name,
            definition.initial,
            definition.lower,
            definition.upper,
            api.ParameterFreedom.RANGE_ONLY if definition.name.startswith("component.") else api.ParameterFreedom.FIXED,
            "user",
        )
        for definition in panel.definitions
    )
    panel._commit_settings("sample", original_settings)

    assert not panel.apply_temporary_bounds(percent=5.0)
    dataset = panel.document.project.datasets[0]
    assert dataset.parameter_settings == original_settings
    assert not panel.has_temporary_bounds()


def test_temporary_window_skips_expression_targets(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    definition = next(item for item in panel.definitions if item.name == NAME)
    panel._commit_settings("sample", _fixed_component_settings(panel, except_name=NAME))
    rule = api.ConstraintRule(
        api.ParameterReference("sample", NAME),
        api.ConstraintNode("const", value=definition.initial),
    )
    panel.apply_constraint_rules((rule,))
    before = panel.document.project

    assert not panel.apply_temporary_bounds(percent=5.0)
    assert panel.document.project is before
    assert not panel.has_temporary_bounds()


def test_invalid_intersection_blocks_application(qtbot, tmp_path, monkeypatch):
    panel = _panel(qtbot, tmp_path)
    before = panel.document.project
    monkeypatch.setattr(
        panel,
        "temporary_bounds_preview",
        lambda _percent: ((NAME, "厚度 (Å)", 40.0, 40.0, 40.0, False),),
    )

    assert not panel.apply_temporary_bounds(percent=5.0)
    assert panel.document.project is before
    assert not panel.has_temporary_bounds()


def test_preview_dialog_disables_apply_when_intersection_has_no_solution(qtbot):
    from xrr_fitter.gui.parameters.dialogs import TemporaryBoundsDialog

    dialog = TemporaryBoundsDialog(lambda _percent: ((NAME, "厚度 (Å)", 40.0, 40.0, 40.0, False),))
    qtbot.addWidget(dialog)

    assert not dialog.buttons.button(QDialogButtonBox.StandardButton.Ok).isEnabled()
    assert dialog.preview_table.item(0, 2).text() == "无解"


def test_cancelled_temporary_window_dialog_does_not_change_project(qtbot, tmp_path, monkeypatch):
    from xrr_fitter.gui.parameters import dialogs

    panel = _panel(qtbot, tmp_path)
    before = panel.document.project

    class CancelledDialog:
        def __init__(self, *_args, **_kwargs):
            pass

        def exec(self):
            return QDialog.DialogCode.Rejected

    monkeypatch.setattr(dialogs, "TemporaryBoundsDialog", CancelledDialog)
    panel.open_temporary_bounds_dialog()

    assert panel.document.project is before
    assert not panel.has_temporary_bounds()


def test_temporary_bounds_snapshot_is_discarded_when_document_is_replaced(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    assert panel.apply_temporary_bounds(percent=5.0)
    narrowed = panel.document.project
    saved = tmp_path / "narrowed.xrrproj"

    panel.document.save(saved)
    panel.document.open(saved)

    assert not panel.has_temporary_bounds()
    assert not panel.restore_temporary_bounds()
    assert panel.document.project.datasets[0].parameter_settings == narrowed.datasets[0].parameter_settings


def test_restore_keeps_user_initial_edits_made_while_window_is_active(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    definition = next(item for item in panel.definitions if item.name == NAME)
    original_bounds = (definition.lower, definition.upper)
    assert panel.apply_temporary_bounds(percent=5.0)
    narrowed = _setting(panel)
    edited = replace(narrowed, initial=41.0, initial_source="user")
    panel._commit_setting(edited)

    assert panel.restore_temporary_bounds()
    restored = _setting(panel)
    assert (restored.lower, restored.upper) == original_bounds
    assert restored.initial == 41.0
    assert restored.initial_source == "user"


def test_reapplying_after_restore_uses_new_user_bounds(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    _set_user_bounds(panel)
    assert panel.apply_temporary_bounds(percent=5.0)
    assert panel.restore_temporary_bounds()
    assert panel.set_parameter(NAME, initial=40.0, lower=30.0, upper=50.0, freedom=api.ParameterFreedom.FREE)
    assert not panel.has_temporary_bounds()
    assert not panel.findChild(QPushButton, "restoreTemporaryBoundsAction").isEnabled()

    assert panel.apply_temporary_bounds(percent=5.0)
    assert panel.restore_temporary_bounds()

    restored = _setting(panel)
    assert (restored.lower, restored.upper) == (30.0, 50.0)


def test_restore_preserves_axis_bounds_edited_during_temporary_window(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    _set_user_bounds(panel)
    roughness_name = "component.0.roughness_a"
    panel.set_parameter(roughness_name, initial=3.0, lower=0.0, upper=10.0, freedom=api.ParameterFreedom.FREE)
    roughness = _setting(panel, roughness_name)
    assert panel.apply_temporary_bounds(percent=5.0)
    assert panel.set_parameter(NAME, initial=40.0, lower=25.0, upper=55.0, freedom=api.ParameterFreedom.FREE)

    assert panel.restore_temporary_bounds()

    edited = _setting(panel)
    assert (edited.lower, edited.upper) == (25.0, 55.0)
    assert _setting(panel, roughness_name) == roughness


def test_restore_does_not_apply_snapshot_to_recreated_same_name_axis(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    _set_user_bounds(panel)
    assert panel.apply_temporary_bounds(percent=5.0)
    project = panel.document.project
    dataset = project.datasets[0]
    old_layer = dataset.structure.components[0]
    new_layer = api.LayerSpec(old_layer.name, old_layer.material, 50.0, roughness_a=old_layer.roughness_a)
    structure = replace(dataset.structure, components=(new_layer,))
    panel.document.replace_project(api.set_structure(project, dataset.dataset_id, structure))
    panel.set_parameter(NAME, initial=50.0, lower=45.0, upper=55.0, freedom=api.ParameterFreedom.FREE)
    replacement = _setting(panel)

    assert not panel.restore_temporary_bounds()
    assert _setting(panel) == replacement
