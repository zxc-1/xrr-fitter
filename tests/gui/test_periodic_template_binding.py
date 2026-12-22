"""One reversible edit applies the active periodic declaration to imported points."""

from dataclasses import replace

import numpy as np
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox, QLabel, QPushButton, QTreeWidget
from tests.integration.test_gui_synthetic_xy_workflow import _run_modal

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.structure.panel import StructurePanel

SI = api.MaterialSpec("Si", "Si", 2.329)
MO = api.MaterialSpec("Mo", "Mo", 10.28)
CELL = api.PeriodicBlock("cell", (api.LayerSpec("Mo", MO, 28.0), api.LayerSpec("Si", SI, 42.0)), 20)
TEMPLATE = api.StructureSpec(api.MaterialSpec("Air", None, None, 0j), (CELL,), SI)


@pytest.fixture
def panel(qtbot, tmp_path):
    paths = [tmp_path / f"P{i}.xy" for i in range(4)]
    for path in paths:
        np.savetxt(path, np.column_stack((np.linspace(0.1, 4.3, 90), np.geomspace(1, 1e-6, 90))))
    preset = api.MeasurementPreset("lab", api.BeamSpec("monochromatic"), api.InstrumentSpec(footprint_mode="none"))
    imported = api.import_dataset_batch(api.new_project(), api.preview_import_batch(paths, preset))
    assert not imported.failures
    project = api.add_dataset(imported.updated_project, paths[0], preset.instrument)
    project = api.set_structure(project, "P0", TEMPLATE)
    panel = StructurePanel(ProjectDocument(api.select_active_dataset(project, "P0")))
    qtbot.addWidget(panel)
    panel.show()
    return panel


def _button(panel):
    button = panel.findChild(QPushButton, "bindPeriodicTemplateButton")
    assert button is not None and button.isVisible()
    return button


def _controls(dialog):
    tree = dialog.findChild(QTreeWidget, "periodicTemplateTargets")
    rows = {tree.topLevelItem(i).text(0): tree.topLevelItem(i) for i in range(tree.topLevelItemCount())}
    assert tuple(rows) == ("P1", "P2", "P3")
    confirm = dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Ok)
    assert not confirm.isEnabled()
    return rows, confirm


def test_selected_points_change_in_one_undo_step_and_keep_the_source_active(panel):
    changes = []
    panel.structure_changed.connect(lambda point, stack: changes.append((point, stack)))

    def apply(dialog):
        source = dialog.findChild(QLabel, "periodicTemplateSource").text()
        assert all(text in source for text in ("P0", "Mo/Si", "20"))
        rows, confirm = _controls(dialog)
        for point in ("P1", "P3"):
            rows[point].setCheckState(0, Qt.CheckState.Checked)
        confirm.click()
        assert not dialog.isVisible()

    _run_modal(_button(panel).click, "periodicTemplateDialog", apply)
    assert changes == [("P1", TEMPLATE), ("P3", TEMPLATE)]
    assert panel.active_dataset_id == "P0"
    assert panel.document.project.datasets[2].structure is None
    assert panel.document.undo()
    assert all(item.structure is None for item in panel.document.project.datasets[1:4])
    assert not panel.document.can_undo
    assert panel.document.redo()
    assert [item.structure for item in panel.document.project.datasets[:4]] == [TEMPLATE, TEMPLATE, None, TEMPLATE]


def test_conflict_keeps_selection_editable_without_publishing_any_target(panel):
    other = replace(TEMPLATE, components=(replace(CELL, repeats=21),))
    panel.document.replace_project(api.set_structure(panel.document.project, "P2", other))
    before = panel.document.project

    def correct(dialog):
        rows, confirm = _controls(dialog)
        assert "21" in rows["P2"].text(1)
        for point in ("P1", "P2"):
            rows[point].setCheckState(0, Qt.CheckState.Checked)
        confirm.click()
        error = dialog.findChild(QLabel, "periodicTemplateError")
        assert dialog.isVisible() and error.isVisible()
        assert all(text in error.text() for text in ("P0", "P2", "不兼容"))
        assert panel.document.project is before
        rows["P2"].setCheckState(0, Qt.CheckState.Unchecked)
        confirm.click()
        assert not dialog.isVisible()

    _run_modal(_button(panel).click, "periodicTemplateDialog", correct)
    assert panel.document.project.datasets[1].structure == TEMPLATE
    assert panel.document.project.datasets[2].structure == other


def test_cancel_and_noop_do_not_create_an_undo_entry(panel):
    def cancel(dialog):
        rows, _ = _controls(dialog)
        rows["P2"].setCheckState(0, Qt.CheckState.Checked)
        dialog.reject()

    _run_modal(_button(panel).click, "periodicTemplateDialog", cancel)
    assert not panel.document.can_undo
    assert panel.document.project.datasets[2].structure is None
    assert panel.bind_periodic_template(("P2",))
    assert not panel.bind_periodic_template(("P2",))
    assert panel.document.undo() and not panel.document.can_undo


def test_action_tracks_periodic_source_and_excludes_expert_joint_mode(panel):
    button = _button(panel)
    panel.document.select_active_dataset("P1")
    assert button.isHidden()
    panel.set_structure(replace(TEMPLATE, components=CELL.layers))
    assert button.isHidden()
    panel.document.select_active_dataset("P0")
    assert button.isVisible()
    current = panel.document.project
    panel.document.replace_project(
        replace(current, fit_config=replace(current.fit_config, batch_fit_mode="custom-joint"))
    )
    assert button.isHidden()
