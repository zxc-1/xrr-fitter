"""Check the editing layout, toolbar and effective intent at document boundaries."""

from tests.gui.fit_feedback_cases import with_checkpoint
from tests.gui.test_fit_progress import _project

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.main_window import MainWindow


def test_new_project_command_uses_gui_defaults_without_an_undo_entry(qtbot) -> None:
    window = MainWindow(ProjectDocument(api.new_project()))
    qtbot.addWidget(window)
    assert window.document.project.fit_config.strategy_defaults is None

    window.new_project()

    config = window.document.project.fit_config
    assert (config.strategy_defaults, config.batch_fit_mode) == ("v1", "independent")
    assert (window.document.is_dirty, window.document.can_undo) == (False, False)
    assert window.fit_strategy_segment.value() == "local"


def _select_custom_joint(qtbot, tmp_path):
    project = api.set_expert_mode(_project(tmp_path, count=2), True)
    window = MainWindow(ProjectDocument(project))
    qtbot.addWidget(window)
    window.start_page.dismiss()
    window.fit_batch_mode_segment.buttons()["custom-joint"].click()
    return window


def test_custom_joint_exposes_shared_layout_and_only_the_manual_start(qtbot, tmp_path) -> None:
    window = _select_custom_joint(qtbot, tmp_path)
    panel = window.fit_panel

    assert window.document.project.fit_config.batch_fit_mode == "custom-joint"
    assert (window.batch_mode_segment.value(), window.fit_route_key()) == ("joint", "joint")
    assert panel._joint_layout() is not None
    assert (panel.start_button.isHidden(), panel.automatic_button.isHidden()) == (False, True)


def test_each_batch_edit_restores_layout_and_intent_in_one_undo(qtbot, tmp_path) -> None:
    window = _select_custom_joint(qtbot, tmp_path)
    panel = window.fit_panel

    assert panel.set_batch_mode("independent")
    config = window.document.project.fit_config
    assert (config.batch_fit_mode, window.fit_batch_mode_segment.value()) == ("independent", "independent")
    assert window.document.undo()
    assert (window.document.project.batch_mode, panel.batch_fit_mode_selector.currentData()) == (
        "joint",
        "custom-joint",
    )
    assert window.document.undo()
    original = window.document.project
    assert (original.batch_mode, original.fit_config.batch_fit_mode) == ("independent", None)


def test_single_dataset_cannot_enter_custom_joint_from_panel_or_toolbar(qtbot, tmp_path) -> None:
    window = MainWindow(ProjectDocument(_project(tmp_path)))
    qtbot.addWidget(window)
    selector = window.fit_panel.batch_fit_mode_selector

    selector.setCurrentIndex(selector.findData("custom-joint"))
    assert selector.currentData() == "independent"
    assert "联合" in window.fit_panel.status_text()
    window.fit_batch_mode_segment.buttons()["custom-joint"].click()
    assert window.fit_batch_mode_segment.value() == "independent"
    assert not window.document.is_dirty


def test_declining_checkpoint_loss_restores_both_toolbar_selections(qtbot, tmp_path, monkeypatch) -> None:
    window = MainWindow(ProjectDocument(with_checkpoint(_project(tmp_path, count=2))))
    qtbot.addWidget(window)
    asked = []
    monkeypatch.setattr(window.fit_panel, "_confirm_intent_change", lambda *_args: asked.append(True) or False)

    window.fit_strategy_segment.buttons()["local"].click()
    window.fit_batch_mode_segment.buttons()["custom-joint"].click()

    assert asked == [True, True]
    assert (window.fit_strategy_segment.value(), window.fit_batch_mode_segment.value()) == ("global", "independent")
    assert window.document.project.batch_mode == "independent"
    assert not window.document.is_dirty
