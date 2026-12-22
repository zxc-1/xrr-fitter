from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialogButtonBox, QLabel, QPushButton, QTableWidget, QTreeWidget
from tests.integration.test_gui_synthetic_xy_workflow import _run_modal
from tests.support.model_cases import final_fit_result, fit_candidate

import xrr_fitter.api as api
from xrr_fitter.model.parameters import ParameterValue
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure


def _write_curve(path: Path) -> Path:
    path.write_text(
        "\n".join(f"{0.05 + index * 0.02:.6f} {1000.0 / (index + 1):.12g}" for index in range(32)) + "\n",
        encoding="utf-8",
    )
    return path


class FakeJob:
    is_running = True

    def __init__(self, project: api.XrrProject) -> None:
        candidate = replace(
            fit_candidate(),
            parameters=tuple(
                ParameterValue(name, value, lower, upper)
                for name, value, lower, upper in (
                    ("component.0.thickness_a", 100.0, 1.0, 1000.0),
                    ("component.0.roughness_a", 3.0, 0.0, 20.0),
                    ("component.0.density_scale", 1.0, 0.5, 1.5),
                    ("component.1.thickness_a", 10.0, 2.0, 50.0),
                    ("component.1.roughness_a", 3.0, 0.0, 20.0),
                    ("component.1.density_scale", 1.0, 1.0, 1.0),
                )
            ),
            qz_a_inv=np.linspace(0.01, 0.2, 32),
            model_normalized=np.linspace(1.0, 0.1, 32),
            log_residuals_decades=np.zeros(32),
            residuals=np.zeros(32),
            weighted_residuals=np.zeros(32),
        )
        dataset = replace(
            project.datasets[0],
            last_valid_result=final_fit_result(candidate),
        )
        checkpoint = replace(project, datasets=(dataset, *project.datasets[1:]))
        self.events = (
            api.OperationEvent(0, "checkpoint", checkpoint=checkpoint),
            api.OperationEvent(1, "cancelled", cancellation="requested"),
            api.OperationEvent(2, "stopped"),
        )

    def poll(self):
        events, self.events = self.events, ()
        if events:
            self.is_running = False
        return events

    def cancel(self) -> None:
        self.is_running = False

    def force_stop(self) -> None:
        self.is_running = False

    def close(self) -> None:
        pass


def test_opening_a_shipped_example_enables_the_automatic_fit_button(
    qtbot,
    tmp_path,
) -> None:
    """The shipped examples exist to demonstrate the headline automatic action.

    They are built rather than imported, so they used to carry neither the
    project preset nor the automation markers the preflight requires, leaving
    「自动拟合」 greyed out on exactly the projects meant to showcase it.
    """
    from xrr_fitter.gui.document import ProjectDocument
    from xrr_fitter.gui.main_window import MainWindow
    from xrr_fitter.io.examples import write_examples

    destination = tmp_path / "examples"
    write_examples(destination)
    window = MainWindow(ProjectDocument())
    qtbot.addWidget(window)

    for stem in ("single-layer", "mo-si-periodic"):
        window.document.open(destination / f"{stem}.xrrproj.json")

        assert window.fit_panel.automatic_button.isEnabled(), stem


def test_partial_import_waits_for_manual_fit_keeps_failure_recovery_and_publishes_curve(
    qtbot,
    tmp_path,
    monkeypatch,
) -> None:
    from xrr_fitter.gui.document import ProjectDocument
    from xrr_fitter.gui.main_window import MainWindow

    preset = api.MeasurementPreset(
        "integration-lab",
        api.BeamSpec("monochromatic", wavelength_a=1.5406),
        api.InstrumentSpec(instrument_id="integration-lab"),
    )
    project = replace(api.new_project(), measurement_preset=preset)
    window = MainWindow(ProjectDocument(project))
    qtbot.addWidget(window)
    starts: list[tuple[api.XrrProject, str | None]] = []

    def start(value, import_batch_id=None, checkpoint_path=None):
        del checkpoint_path
        starts.append((value, import_batch_id))
        return FakeJob(value)

    monkeypatch.setattr(api, "start_automatic_fit_job", start, raising=False)
    valid = _write_curve(tmp_path / "P1 Zr.xy")
    bad = tmp_path / "bad-name.xy"
    bad.write_text("not numeric\n", encoding="utf-8")

    result = window.data_panel.import_paths((valid, bad))

    dataset = window.document.project.datasets[0]
    assert (
        starts,
        dataset.automation.status.value,
        dataset.last_valid_result,
        window.fit_panel.automatic_button.isEnabled(),
    ) == ([], "pending", None, True)

    window.fit_panel.automatic_button.click()

    assert (
        len(starts),
        starts[0][0] is result.updated_project,
        starts[0][1],
    ) == (1, True, None)

    window.fit_panel.controller.poll_now()

    failures = window.data_panel.findChild(QTableWidget, "importFailureTable")
    assert (
        window.document.project.datasets[0].last_valid_result is not None,
        failures.rowCount(),
        failures.item(0, 0).text(),
        bool(failures.item(0, 2).text()),
    ) == (True, 1, "bad-name.xy", True)


def test_home_fit_action_uses_automatic_pipeline_for_imported_data(qtbot, tmp_path, monkeypatch) -> None:
    from xrr_fitter.gui.document import ProjectDocument
    from xrr_fitter.gui.main_window import MainWindow

    preset = api.MeasurementPreset("lab", api.BeamSpec("monochromatic"), api.InstrumentSpec())
    window = MainWindow(ProjectDocument(replace(api.new_project(), measurement_preset=preset)))
    qtbot.addWidget(window)
    window.data_panel.import_paths((_write_curve(tmp_path / "P1 Zr.xy"),))
    routes = []
    monkeypatch.setattr(window.fit_panel, "start_fit", lambda: routes.append("full") or True)
    monkeypatch.setattr(window.fit_panel, "start_automatic_fit", lambda: routes.append("automatic") or True)

    window._workflow_actions["startFitAction"].trigger()

    assert routes == ["automatic"]


def test_home_fit_action_respects_automatic_readiness_without_full_search_fallback(
    qtbot, tmp_path, monkeypatch
) -> None:
    from xrr_fitter.gui.document import ProjectDocument
    from xrr_fitter.gui.main_window import MainWindow

    preset = api.MeasurementPreset("lab", api.BeamSpec("monochromatic"), api.InstrumentSpec())
    window = MainWindow(ProjectDocument(replace(api.new_project(), measurement_preset=preset)))
    qtbot.addWidget(window)
    window.data_panel.import_paths((_write_curve(tmp_path / "P1 Zr.xy"),))
    monkeypatch.setattr(
        api, "preflight_automatic_fit", lambda project: api.FitReadiness(False, "no runnable automatic datasets")
    )

    window._refresh_operation_state()

    assert not window._workflow_actions["startFitAction"].isEnabled()


def _periodic_inputs(directory, beam):
    si = api.MaterialSpec("Si", "Si", 2.329)
    layers = (
        api.LayerSpec("Mo", api.MaterialSpec("Mo", "Mo", 10.28), 28.0, roughness_a=2.0),
        api.LayerSpec("Si", si, 42.0, roughness_a=3.0),
    )
    block = api.PeriodicBlock("cell", layers, 20, top_roughness_a=1.0)
    template = api.StructureSpec(api.MaterialSpec("Air", None, None, 0j), (block,), si, backing_roughness_a=2.0)
    stacks = (template,) * 5 + (
        replace(template, components=(replace(block, repeats=21),)),
        replace(template, components=(replace(block, layers=layers[::-1]),)),
    )
    angles = np.linspace(0.15, 4.3, 120)
    paths = []
    for index, stack in enumerate(stacks):
        cell = stack.components[0]
        actual = tuple(
            replace(
                layer, density_scale=0.93 if layer.name == "Mo" else 1.0, thickness_a=layer.thickness_a + 0.01 * index
            )
            for layer in cell.layers
        )
        truth = replace(stack, components=(replace(cell, layers=actual),))
        signal = instrument_reflectivity(angles / 2, expand_structure(truth, beam.wavelength_a), beam)
        sigma = np.full(angles.size, 0.0001)
        observed = signal + np.random.default_rng(17 + index).normal(0, sigma)
        if index == 3:
            observed += 0.001 * np.sin(angles * 4)
        path = directory / f"P{index}.xy"
        np.savetxt(path, np.column_stack((angles, observed, sigma)), fmt="%.17g")
        paths.append(path)
    return paths, stacks


def _bind_periodic_points(window, stacks):
    panel = window.structure_panel
    assert panel.active_dataset_id == "P0"
    assert panel.set_structure(stacks[0])

    def choose(dialog):
        tree = dialog.findChild(QTreeWidget, "periodicTemplateTargets")
        for row in range(4):
            item = tree.topLevelItem(row)
            assert item.text(0) == f"P{row + 1}"
            item.setCheckState(0, Qt.CheckState.Checked)
        dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Ok).click()
        assert not dialog.isVisible(), dialog.findChild(QLabel, "periodicTemplateError").text()

    button = panel.findChild(QPushButton, "bindPeriodicTemplateButton")
    assert button is not None and not button.isHidden()
    _run_modal(button.click, "periodicTemplateDialog", choose)
    for index in (5, 6):
        window.document.select_active_dataset(f"P{index}")
        assert panel.set_structure(stacks[index])
    window.document.select_active_dataset("P0")
    assert tuple(d.structure for d in window.document.project.datasets) == stacks


def _free_periodic_layers(project, mapping):
    for dataset in project.datasets:
        data = api.import_data(dataset.source_path, dataset.beam, column_mapping=mapping, noise_model="gaussian")
        settings = tuple(
            api.ParameterSetting(
                item.name,
                1 / data.normalization if item.name == "instrument.scale" else item.initial,
                item.lower,
                item.upper,
                freedom=api.ParameterFreedom.FIXED,
            )
            for item in api.describe_parameters(project, dataset.dataset_id)
            if not item.constrained and not item.name.endswith((".density_scale", ".thickness_a"))
        )
        project = api.set_parameter_settings(project, dataset.dataset_id, settings)
    return project


def _assert_periodic_fit(project):
    states = [d.automation for d in project.datasets]
    assert len({s.fit_group_id for s in states[:5]}) == 1
    assert len({s.fit_group_id for s in states}) == 3
    assert [s.role for s in states[5:]] == [api.AutomaticRole.SINGLE] * 2
    assert states[3].role is api.AutomaticRole.ISOLATED_RETRY, states
    assert "systematic residual" in states[3].reason
    _assert_periodic_axes(project)
    return _periodic_summary(project)


def _assert_periodic_axes(project):
    members = ("P0", "P1", "P2", "P4")
    shared = {
        tuple(api.ParameterReference(key, f"component.0.layer.{layer}.density_scale") for key in members)
        for layer in (0, 1)
    }
    independent = {
        (api.ParameterReference(key, f"component.0.layer.{layer}.thickness_a"),) for key in members for layer in (0, 1)
    }
    for index in (0, 1, 2, 4):
        dataset = project.datasets[index]
        assert dataset.automation.role is api.AutomaticRole.JOINT, dataset.automation
        report = dataset.last_valid_result.uncertainty
        assert tuple(item.dataset_id for item in report.member_residuals) == members
        assert set(report.parameter_members) == shared | independent


def _periodic_summary(project):
    summary = api.summarize_automatic_results(project)
    assert not summary.uniformity
    assert not any(s.statistics_member for s in summary.datasets)
    assert all(len(d.layers) == 2 for d in summary.datasets)
    assert [row.material_name for row in summary.datasets[0].layers] == ["Mo", "Si"]
    assert [row.material_name for row in summary.datasets[6].layers] == ["Si", "Mo"]
    assert summary.datasets[0].layers[0].density_scale == pytest.approx(0.93, abs=0.001)
    return summary


def _assert_periodic_export(window, directory, summary):
    manifest = window.export_workflow.export_results(directory, formats=(api.ExportFormat.XLSX,))
    sheets = pd.read_excel(manifest.run_directory / "batch_summary.xlsx", sheet_name=None)
    points = sheets["Summary"].set_index("dataset_id", verify_integrity=True)
    values = sheets["Parameters"].set_index(["dataset_id", "parameter_name"], verify_integrity=True)["value"]
    for dataset, point in zip(window.document.project.datasets, summary.datasets, strict=True):
        key = dataset.dataset_id
        assert points.loc[key, "automatic_status"] == dataset.automation.status.value
        evidence = json.loads(points.loc[key, "fit_execution"])
        assert evidence["fit_group_id"] == dataset.automation.fit_group_id
        assert evidence["role"] == dataset.automation.role.value
        assert not evidence["statistics_member"]
        assert values.loc[key, "component.0.repeats"] == (21 if key == "P5" else 20)
        for layer in point.layers:
            assert values.loc[key, f"{layer.layer_path}.thickness_a"] == pytest.approx(layer.thickness_a)


def _periodic_window(qtbot, tmp_path):
    from xrr_fitter.gui.document import ProjectDocument
    from xrr_fitter.gui.main_window import MainWindow

    preset = api.MeasurementPreset("periodic", api.BeamSpec("monochromatic"), api.InstrumentSpec(footprint_mode="none"))
    config = replace(
        api.FitConfig.fast(17),
        automatic_strategy="local",
        batch_fit_mode="auto-joint",
        noise_model="gaussian",
        local_workers=1,
        scale_prior_enabled=False,
        skip_profiles=True,
    )
    document = ProjectDocument(replace(api.new_project(), measurement_preset=preset, fit_config=config))
    window = MainWindow(document)
    qtbot.addWidget(window)
    paths, stacks = _periodic_inputs(tmp_path, preset.beam)
    mapping = api.DataColumnMapping(intensity_sigma=2)
    imported = window.data_panel.import_paths(paths, column_mapping=mapping)
    assert not imported.failures
    assert imported.imported_dataset_ids == tuple(f"P{i}" for i in range(7))
    assert all(item.structure is None for item in document.project.datasets)
    _bind_periodic_points(window, stacks)
    document.replace_project(_free_periodic_layers(document.project, mapping))
    return window, stacks


@pytest.mark.spawn
def test_import_periodic_template_automatic_joint_isolation_reopen_and_xlsx(qtbot, tmp_path):
    window, stacks = _periodic_window(qtbot, tmp_path)
    document = window.document
    table = window.findChild(QTableWidget, "automaticPointLayerTable")
    assert table.rowCount() == 0
    errors = []
    window.fit_panel.controller.failed.connect(errors.append)
    window.fit_panel.automatic_button.click()
    assert window.fit_panel.is_running, (errors, window.fit_panel.status_text())
    qtbot.waitUntil(lambda: not window.fit_panel.is_running, timeout=40_000)
    assert not errors
    summary = _assert_periodic_fit(document.project)
    target = tmp_path / "periodic.xrrproj.json"
    document.save(target)
    document.open(target)
    assert api.inspect_sources(document.project).valid
    assert tuple(item.structure for item in document.project.datasets) == stacks
    assert _assert_periodic_fit(document.project) == summary
    assert table.rowCount() == 14
    assert [table.item(i, 3).text() for i in range(2)] == ["Mo", "Si"]
    assert [table.item(i, 13).text() for i in range(10, 14)] == ["21", "21", "20", "20"]
    _assert_periodic_export(window, tmp_path / "export", summary)
