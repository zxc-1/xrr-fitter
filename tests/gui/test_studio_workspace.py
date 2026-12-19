"""End-to-end contracts for the studio workspace using shipped example data."""

from pathlib import Path

from PySide6.QtWidgets import QLabel, QPushButton, QWidget

from xrr_fitter.gui import theme
from xrr_fitter.gui.main_window import MainWindow

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"


def _open(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    window.resize(1600, 1000)
    window.show()
    qtbot.waitExposed(window)
    return window


def _open_periodic(window):
    window.open_project(EXAMPLES / "mo-si-periodic.xrrproj.json")


def test_start_to_example_then_guide_is_reversible(qtbot):
    """Verify welcome launch card transitions cleanly to example workspace and back."""
    window = _open(qtbot)
    start = window.findChild(QWidget, "studioStart")
    assert start is not None and start.isVisible()
    window.set_guidance_visible(True)
    assert not start.isVisible()
    window.set_guidance_visible(False)
    assert start.isVisible()
    window.findChild(QPushButton, "openPeriodicExample").click()
    qtbot.waitUntil(lambda: not start.isVisible())
    assert window.document.project.datasets[0].dataset_id == "mo-si-periodic"
    assert not window.document.is_dirty
    window.new_project()
    assert start.isVisible()


def test_parameters_and_measurements_share_the_canvas_with_the_curve(qtbot):
    """Verify step 0 and step 2 split the central canvas beneath the reflectivity curve."""
    window = _open(qtbot)
    _open_periodic(window)
    qtbot.wait(20)
    assert window.pipeline_nav.current_step_index() == 2
    assert window.plot_panel.canvas_pane_keys() == ("reflectivity",)
    assert window.parameters_panel.isVisible()
    assert (
        window.plot_panel.mapTo(window, window.plot_panel.rect().topLeft()).y()
        < window.parameters_panel.mapTo(window, window.parameters_panel.rect().topLeft()).y()
    )
    _verify_structure_and_measurements(window)


def _verify_structure_and_measurements(window):
    window.pipeline_nav.select_step(1)
    assert window.plot_panel.canvas_pane_keys() == ("sld",)
    assert window.structure_panel.isVisible()
    window.pipeline_nav.select_step(0)
    assert window.plot_panel.canvas_pane_keys() == ("reflectivity",)
    readout = window.findChild(QLabel, "measurementWavelength")
    assert readout is not None and readout.isVisible()
    assert "1.5406" in readout.text()
    window.pipeline_nav.select_step(2)
    assert not window.document.is_dirty


def test_shell_theme_preserves_foreground_contrast(qtbot):
    assert theme.LIGHT_TOKENS.accent == "#007B73"
    assert theme.DARK_TOKENS.accent == "#56DFCA"
    for tokens in (theme.LIGHT_TOKENS, theme.DARK_TOKENS):
        assert theme._contrast_ratio(tokens.accent, tokens.accent_text) >= 4.5


def test_periodic_order_roundtrips_the_complete_sublayers(qtbot):
    from xrr_fitter.gui.structure.periodic_dialog import PeriodicDialog

    window = _open(qtbot)
    _open_periodic(window)
    original = window.document.project.datasets[0].structure.components[0]
    dialog = PeriodicDialog(block=original)
    qtbot.addWidget(dialog)
    dialog.table.setCurrentCell(1, 1)
    dialog.findChild(QPushButton, "periodicMoveUp").click()
    assert dialog.table.currentRow() == 0
    assert not dialog.findChild(QPushButton, "periodicMoveUp").isEnabled()
    dialog._accept_fields()
    assert dialog.block().layers == original.layers[::-1]


def test_data_step_exposes_actual_points_and_tracks_switches(qtbot):
    from PySide6.QtWidgets import QTableView

    window = _open(qtbot)
    _open_periodic(window)
    window.pipeline_nav.select_step(0)
    grid = window.findChild(QTableView, "measurementPoints")
    assert grid is not None and grid.isVisible()
    assert grid.model().rowCount() == 1800
    assert "0.08" in grid.model().index(0, 1).data()
    window.open_project(EXAMPLES / "single-layer.xrrproj.json")
    window.pipeline_nav.select_step(0)
    assert grid.model().rowCount() == 1200
    window.pipeline_nav.select_step(2)
    assert not grid.isVisible()


def test_parameter_find_preserves_domain_and_header(qtbot):
    from PySide6.QtWidgets import QLineEdit

    window = _open(qtbot)
    _open_periodic(window)
    table = window.parameters_panel.parameter_table
    search = window.findChild(QLineEdit, "parameterSearch")
    assert search is not None
    search.setText("Mo")
    _verify_filtered(table)
    search.clear()
    assert all(not table.isRowHidden(i) for i in range(table.rowCount()))
    assert not window.document.is_dirty


def _verify_filtered(table):
    rows = [table.item(i, 0).text() for i in range(table.rowCount()) if not table.isRowHidden(i)]
    assert any("Mo" in name for name in rows)
    assert not any("Si " in name for name in rows)


def test_range_editor_commits_both_edges_and_rejects_inverted_range(qtbot):
    from PySide6.QtWidgets import QDoubleSpinBox

    window = _open(qtbot)
    _open_periodic(window)
    low = window.findChild(QDoubleSpinBox, "studioRangeLow")
    high = window.findChild(QDoubleSpinBox, "studioRangeHigh")
    assert low is not None and high is not None
    low.setValue(0.5)
    high.setValue(9.25)
    high.editingFinished.emit()
    limits = window.document.project.datasets[0].fit_range_two_theta_deg
    assert 0.5 <= limits[0] < 0.51 and 9.24 < limits[1] <= 9.25
    low.setValue(10)
    low.editingFinished.emit()
    assert window.document.project.datasets[0].fit_range_two_theta_deg == limits
    assert low.value() == round(limits[0], 6)
    window.document.undo()
    assert low.value() == 0.08 and high.value() == 12


def test_welcome_exposes_only_relevant_commands_and_restores_workspace(qtbot):
    window = _open(qtbot)
    assert not window.start_fit_button.isVisible()
    assert not window.project_actions.isVisible()
    window.findChild(QPushButton, "enterWorkspace").click()
    assert window.start_fit_button.isVisible()
    assert window.project_actions.isVisible()
    window.new_project()
    assert not window.start_fit_button.isVisible()


def test_fit_results_and_inference_remain_reachable(qtbot, tmp_path):
    from tests.gui.test_control_operations_results import result_fixture

    from xrr_fitter.gui.document import ProjectDocument

    project = result_fixture(tmp_path)
    window = MainWindow(ProjectDocument(project))
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)
    table = window.result_panel.result_values
    assert window.canvas_column.isAncestorOf(table)
    assert table.isVisible()
    window.findChild(QPushButton, "studioEvidence").click()
    assert window.plot_panel.active_analysis_view() == "uncertainty"
    window.findChild(QPushButton, "studioRunMcmcButton").click()
    dialog = window.result_panel.open_uncertainty_dialog(sampling=False)
    assert dialog.isVisible()
    dialog.reject()
    window.pipeline_nav.select_step(2)
    assert not table.isVisible()


def test_structure_summary_uses_the_active_stack_and_repeat_count(qtbot):
    window = _open(qtbot)
    _open_periodic(window)
    assert "7.00 nm" in window.findChild(QLabel, "nominalPeriod").text()
    assert "140.00 nm" in window.findChild(QLabel, "nominalThickness").text()
    window.open_project(EXAMPLES / "single-layer.xrrproj.json")
    assert window.findChild(QLabel, "nominalPeriod").isHidden()
    assert "140.00 nm" not in window.findChild(QLabel, "nominalThickness").text()


def test_running_does_not_crop_the_progress_bar(qtbot):
    window = _open(qtbot)
    _open_periodic(window)
    view = window.fit_panel.progress_view
    view.show()
    window.fit_panel.running_changed.emit(True)
    qtbot.wait(25)
    bottom = view.bar.mapTo(view, view.bar.rect().bottomLeft()).y()
    assert 0 < bottom < view.height()
    assert view.height() >= 240
    window.fit_panel.running_changed.emit(False)
