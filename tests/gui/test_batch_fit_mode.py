"""Exercise the actual automatic transaction behind the GUI's batch choice."""

from dataclasses import replace
from unittest.mock import Mock

from PySide6.QtWidgets import QLabel
from tests.gui.test_fit_progress import _FakeJob
from tests.integration.test_joint_fit_workflow import _automatic_joint_project

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.main_window import MainWindow
from xrr_fitter.services import fitting


def _legacy_window(qtbot, tmp_path):
    project = _automatic_joint_project(tmp_path)
    first = project.datasets[0]
    members = tuple(replace(first, dataset_id=f"P{i}", display_name=f"P{i}") for i in range(1, 13))
    config = replace(project.fit_config, automatic_strategy="local", skip_profiles=True)
    ui = replace(project.ui_state, active_dataset_id="P1", expert_mode=False)
    window = MainWindow(ProjectDocument(replace(project, datasets=members, ui_state=ui, fit_config=config)))
    qtbot.addWidget(window)
    window.start_page.dismiss()
    return window


def test_legacy_automatic_batch_shows_grouping_without_writing_an_override(qtbot, tmp_path):
    window = _legacy_window(qtbot, tmp_path)
    panel = window.fit_panel
    assert window.fit_route_key() == "automatic"
    assert window.fit_batch_mode_segment.value() == "auto-joint"
    assert panel.batch_fit_mode_selector.currentData() == "auto-joint"
    assert "原设置" in panel.intent_controls.intent_label.text()
    assert window.findChild(QLabel, "batchModeStatus").text() == "自动联合"
    assert (window.document.is_dirty, window.document.project.fit_config.batch_fit_mode) == (False, None)


def test_explicit_independent_click_never_compiles_or_solves_joint(qtbot, tmp_path, monkeypatch):
    window = _legacy_window(qtbot, tmp_path)
    compile_joint = Mock(wraps=fitting.compile_joint_problem)
    solve_joint = Mock(wraps=fitting.run_joint_fit)
    monkeypatch.setattr(fitting, "compile_joint_problem", compile_joint)
    monkeypatch.setattr(fitting, "run_joint_fit", solve_joint)
    results = []

    def run(project, batch, checkpoint, **intent):
        results.append(api.fit_automatically(project, batch, history_read=False, history_write=False, **intent))
        return _FakeJob()

    monkeypatch.setattr(api, "start_automatic_fit_job", run)
    window.fit_batch_mode_segment.buttons()["independent"].click()
    try:
        assert window.start_fit()
    finally:
        window.fit_panel.controller._finish()
    assert (compile_joint.call_count, solve_joint.call_count) == (0, 0)
    (result,) = results
    assert len(result.datasets) == 12
    states = [d.automation for d in result.updated_project.datasets]
    assert {state.role for state in states} == {api.AutomaticRole.SINGLE}
    assert len({state.fit_group_id for state in states}) == 12
