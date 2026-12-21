"""Initial-value intent must survive the real table editor and the document's undo stack."""

from __future__ import annotations

from dataclasses import replace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLineEdit
from tests.gui.control_operation_driver import controls as controls
from tests.gui.test_parameter_table import _panel, _project
from tests.support.model_cases import final_fit_result, fit_candidate

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.parameters.panel import ParametersPanel
from xrr_fitter.gui.parameters.table import SLIDER_COLUMN

NAME = "component.0.thickness_a"
DEFAULT = api.ParameterSetting(NAME, 40.0, 20.0, 60.0, initial_source="default")


def _with_setting(qtbot, tmp_path, setting=DEFAULT, *, result=None, selected=None):
    project = _project(tmp_path)
    dataset = replace(project.datasets[0], parameter_settings=(setting,), last_valid_result=result)
    selection = (("sample", selected),) if selected else ()
    state = replace(project.ui_state, selected_candidate_ids=selection)
    panel = ParametersPanel(ProjectDocument(replace(project, datasets=(dataset,), ui_state=state)))
    qtbot.addWidget(panel)
    return panel


def _setting(panel, name=NAME):
    return next(item for item in panel.document.project.datasets[0].parameter_settings if item.name == name)


@pytest.mark.parametrize(
    ("source", "label"),
    [(None, "来源未知"), ("default", "软件默认"), ("user", "用户输入"), ("result", "拟合结果")],
)
def test_initial_cell_exposes_persisted_source(qtbot, tmp_path, source, label):
    panel = _with_setting(qtbot, tmp_path, replace(DEFAULT, initial_source=source))
    table = panel.parameter_table
    cell = table.item(table.row_names.index(NAME), 1)
    assert f"初值来源：{label}" in cell.toolTip()


def _edit(qtbot, panel, text, key=Qt.Key.Key_Return):
    panel.resize(820, 480)
    panel.show()
    qtbot.waitExposed(panel)
    table = panel.parameter_table
    item = table.item(table.row_names.index(NAME), 1)
    table.setCurrentItem(item)
    table.editItem(item)
    editor = table.findChild(QLineEdit)
    assert editor is not None
    if text is not None:
        editor.selectAll()
        qtbot.keyClicks(editor, text)
    qtbot.keyClick(editor, key)
    qtbot.waitUntil(lambda: table.findChild(QLineEdit) is None)


@pytest.mark.parametrize("source", [None, "default", "result"])
def test_retyping_identical_initial_is_one_user_edit_and_is_undoable(qtbot, tmp_path, source):
    original = replace(DEFAULT, initial_source=source)
    panel = _with_setting(qtbot, tmp_path, original)
    events = []
    panel.settings_changed.connect(lambda _id, settings: events.append(settings))
    _edit(qtbot, panel, "4")
    edited = replace(original, initial_source="user")
    assert _setting(panel) == edited
    assert events == [(edited,)]
    assert panel.document.undo() and _setting(panel) == original
    assert not panel.document.can_undo
    assert panel.document.redo() and _setting(panel) == edited


@pytest.mark.parametrize(("text", "key"), [(None, Qt.Key.Key_Return), ("4", Qt.Key.Key_Escape)])
def test_opening_or_cancelling_the_editor_is_not_an_edit(qtbot, tmp_path, text, key):
    panel = _with_setting(qtbot, tmp_path)
    before = panel.document.project
    _edit(qtbot, panel, text, key)
    assert panel.document.project is before
    assert not panel.document.can_undo


def test_new_cell_edit_and_same_position_slider_are_explicit_initials(qtbot, tmp_path):
    panel = _panel(qtbot, tmp_path)
    _edit(qtbot, panel, "4.5")
    assert _setting(panel).initial == 45.0
    assert _setting(panel).initial_source == "user"
    generated = _with_setting(qtbot, tmp_path)
    table = generated.parameter_table
    table._scrub_row_ratio(table.row_names.index(NAME), 0.5)
    assert _setting(generated) == replace(DEFAULT, initial_source="user")


def test_slider_right_click_does_not_edit_or_discard_results(qtbot, tmp_path):
    panel = _with_setting(qtbot, tmp_path, result=final_fit_result(_candidate("best", 45.0)))
    panel.resize(900, 480)
    panel.show()
    qtbot.waitExposed(panel)
    table = panel.parameter_table
    before = panel.document.project
    item = table.item(table.row_names.index(NAME), SLIDER_COLUMN)
    pos = table.visualItemRect(item).center()
    qtbot.mousePress(table.viewport(), Qt.MouseButton.RightButton, pos=pos)
    qtbot.mouseRelease(table.viewport(), Qt.MouseButton.RightButton, pos=pos)
    assert panel.document.project is before


@pytest.mark.parametrize("source", [None, "default", "user", "result"])
def test_bounds_and_single_or_group_gears_preserve_initial_and_source(qtbot, tmp_path, source):
    original = replace(DEFAULT, initial=41.123456789123, initial_source=source)
    panel = _with_setting(qtbot, tmp_path, original)
    table = panel.parameter_table
    row = table.row_names.index(NAME)
    table.item(row, 2).setText("3")
    expected = replace(original, lower=30.0)
    assert _setting(panel) == expected
    table.item(row, 0).setCheckState(Qt.CheckState.PartiallyChecked)
    assert _setting(panel) == replace(expected, freedom=api.ParameterFreedom.RANGE_ONLY)
    panel.set_group_freedom("component.0", api.ParameterFreedom.FIXED)
    assert _setting(panel) == replace(expected, freedom=api.ParameterFreedom.FIXED)
    panel.set_group_freedom("component.0", api.ParameterFreedom.FREE)
    assert _setting(panel) == expected


def test_pending_initial_survives_a_bound_correction(qtbot, tmp_path):
    panel = _with_setting(qtbot, tmp_path)
    table = panel.parameter_table
    row = table.row_names.index(NAME)
    table.item(row, 1).setText("7")
    assert "上限" in panel.status_label.text()
    assert _setting(panel) == DEFAULT
    table.item(row, 3).setText("8")
    assert _setting(panel) == replace(DEFAULT, initial=70.0, upper=80.0, initial_source="user")


def _choose(panel, controls, action_name, name=NAME):
    panel.resize(820, 480)
    panel.show()
    controls.qtbot.waitExposed(panel)
    table = panel.parameter_table
    item = table.item(table.row_names.index(name), 1)
    controls.context_menu(table.viewport(), table.visualItemRect(item).center(), action_name)


@pytest.mark.parametrize("source", [None, "user", "result"])
def test_explicit_default_only_restores_the_initial_and_can_be_undone(qtbot, tmp_path, controls, source):
    original = replace(DEFAULT, initial=45.0, initial_source=source, freedom=api.ParameterFreedom.RANGE_ONLY)
    panel = _with_setting(qtbot, tmp_path, original)
    _choose(panel, controls, "resetInitialAction")
    assert _setting(panel) == replace(original, initial=40.0, initial_source="default")
    assert panel.document.undo() and _setting(panel) == original
    assert not panel.document.can_undo


def test_default_outside_edited_interval_is_rejected_visibly(qtbot, tmp_path, controls):
    panel = _with_setting(qtbot, tmp_path, replace(DEFAULT, initial=50.0, lower=45.0, initial_source="user"))
    original = panel.document.project
    _choose(panel, controls, "resetInitialAction")
    assert panel.document.project is original
    assert "下限" in panel.status_label.text()


def _candidate(candidate_id, value, *, name=NAME):
    candidate = fit_candidate(candidate_id)
    parameter = replace(candidate.parameters[0], name=name, value=value, lower=0.0, upper=100.0)
    return replace(candidate, parameters=(parameter,))


@pytest.mark.parametrize(("selected", "expected"), [(None, 40.0), ("adopted", 47.123456789)])
def test_result_action_reads_adopted_or_best_in_physical_units(qtbot, tmp_path, controls, selected, expected):
    result = final_fit_result(_candidate("best", 40.0), _candidate("adopted", 47.123456789))
    panel = _with_setting(qtbot, tmp_path, result=result, selected=selected)
    _choose(panel, controls, "useResultInitialAction")
    assert _setting(panel) == replace(DEFAULT, initial=expected, initial_source="result")
    assert panel.document.project.datasets[0].last_valid_result is None
    assert panel.document.undo() and _setting(panel) == DEFAULT
    assert panel.document.project.datasets[0].last_valid_result is result
    assert not panel.document.can_undo


@pytest.mark.parametrize(
    ("setting", "result"),
    [
        (DEFAULT, None),
        (DEFAULT, final_fit_result(_candidate("other", 30.0, name="component.1.thickness_a"))),
        (DEFAULT, final_fit_result(_candidate("outside", 80.0))),
        (
            replace(DEFAULT, lower=1.0, freedom=api.ParameterFreedom.RANGE_ONLY),
            final_fit_result(_candidate("outside-hard-bounds", 2.0)),
        ),
        (replace(DEFAULT, freedom=api.ParameterFreedom.FIXED), final_fit_result(_candidate("best", 42.0))),
    ],
)
def test_result_action_is_disabled_for_missing_inapplicable_or_fixed_rows(qtbot, tmp_path, setting, result):
    panel = _with_setting(qtbot, tmp_path, setting, result=result)
    menu = panel._row_context_menu(NAME)
    actions = {action.objectName(): action for action in menu.actions()}
    assert not actions["useResultInitialAction"].isEnabled()
    assert not panel.document.can_undo


def test_constraint_disables_both_initial_actions(qtbot, tmp_path):
    panel = _with_setting(qtbot, tmp_path)
    rule = api.ConstraintRule(api.ParameterReference("sample", NAME), api.ConstraintNode("const", value=42.0))
    panel.apply_constraint_rules((rule,))
    menu = panel._row_context_menu(NAME)
    actions = {action.objectName(): action for action in menu.actions()}
    for name in ("resetInitialAction", "useResultInitialAction"):
        assert not actions[name].isEnabled()
        assert "约束" in actions[name].toolTip()
