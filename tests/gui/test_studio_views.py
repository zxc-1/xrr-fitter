"""Contracts for XRR Studio crosshair math, running progress, and results views."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PySide6.QtWidgets import QPushButton, QTableWidget, QToolButton, QWidget
from tests.gui.test_control_operations_results import result_fixture

import xrr_fitter.api as api
from xrr_fitter.gui.chrome import set_command_bar_running
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.main_window import MainWindow
from xrr_fitter.gui.plots.crosshair import resolve_crosshair_snapshot

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"


def _open_window(qtbot, document: ProjectDocument | None = None) -> MainWindow:
    """Create and expose a standard `1600×1000` Studio main window."""
    window = MainWindow(document)
    qtbot.addWidget(window)
    window.resize(1600, 1000)
    window.show()
    qtbot.waitExposed(window)
    return window


def test_crosshair_snapshot_unwraps_pyqtgraph_log10_display_space() -> None:
    """Ensure crosshair coordinate snapping unwraps log10 display values into physical R."""
    xs = np.array([1.0, 5.1621, 9.0])
    log_obs = np.array([-1.0, -3.7122, -6.0])
    log_mod = np.array([-1.0, -3.7059, -6.0])
    snap_x, snap_y, obs_val, mod_val = resolve_crosshair_snapshot(
        (xs, log_obs),
        (xs, log_mod),
        model_visible=True,
        point_x=5.15,
        point_y=-3.7,
        is_log=True,
    )
    assert np.isclose(snap_x, 5.1621) and np.isclose(snap_y, -3.7122)
    assert np.isclose(obs_val, 10.0 ** (-3.7122))
    assert mod_val is not None and np.isclose(mod_val, 10.0 ** (-3.7059))


def test_studio_progress_hero_and_stage_timeline_track_running_fit(qtbot) -> None:
    """Verify Studio 4-KPI hero, 9-stage timeline, and clean toolbar pause button during a run."""
    window = _open_window(qtbot)
    window.open_project(EXAMPLES / "mo-si-periodic.xrrproj.json")
    window.fit_panel.running_changed.emit(True)
    set_command_bar_running(window, True)
    window.fit_panel.progress_view.set_progress(api.FitProgress("mo-si-periodic", "D", 4, 10, 0.0938, "polishing"))
    qtbot.wait(20)
    hero = window.findChild(QWidget, "studioProgressHero")
    timeline = window.findChild(QWidget, "studioStageTimeline")
    pause_btn = window.findChild(QToolButton, "toolbarPauseButton")
    assert hero is not None and hero.isVisible()
    assert timeline is not None and timeline.isVisible() and timeline.step_pill.text() == "4 / 9"
    assert pause_btn is not None and pause_btn.text() == "暂停拟合"
    set_command_bar_running(window, False)
    window.fit_panel.running_changed.emit(False)


def test_studio_results_view_projects_verdict_layer_summary_and_rerun_command(qtbot, tmp_path) -> None:
    """Verify Studio results step verdict banner, layer summary table, and rerun command."""
    window = _open_window(qtbot, ProjectDocument(result_fixture(tmp_path, multiple=True)))
    banner = window.findChild(QWidget, "studioVerdictBanner")
    layer_table = window.findChild(QTableWidget, "studioLayerResultTable")
    toggle_btn = window.findChild(QPushButton, "studioViewAllParamsButton")
    fit_btn = window.findChild(QToolButton, "startFitToolButton")
    assert banner is not None and banner.isVisible()
    assert layer_table is not None and layer_table.isVisible() and layer_table.rowCount() >= 2
    assert fit_btn is not None and fit_btn.text() == "重新拟合"
    toggle_btn.click()
    assert window.result_panel.result_values.maximumHeight() > 100


def test_compact_minimum_shell_adapts_columns_plot_header_and_parameter_columns(qtbot) -> None:
    """Verify 1272×693 minimum shell narrows rails, collapses slider column, and fuses plot header."""
    window = _open_window(qtbot)
    window.open_project(EXAMPLES / "mo-si-periodic.xrrproj.json")
    window.resize(1272, 693)
    qtbot.wait(25)
    left_w, _mid_w, right_w = window.workspace_splitter.sizes()
    table = window.parameters_panel.parameter_table
    widths = [table.columnWidth(col) for col in range(table.columnCount())]
    subbar = window.findChild(QWidget, "studioReflectivitySubbar")
    assert left_w == 200 and right_w == 271
    assert table.columnWidth(4) == 0 and sum(widths) <= table.viewport().width()
    assert subbar is not None and not subbar.isVisible()


def test_studio_dialogs_expose_icon_badges_and_scientific_previews(qtbot) -> None:
    """Verify PeriodicDialog, PriorDialog, GradientDialog, and OrtOptionDialog render Studio chrome."""
    from xrr_fitter.gui.export.dialog import OrtOptionDialog
    from xrr_fitter.gui.parameters.dialogs import PriorDialog
    from xrr_fitter.gui.structure.dialogs import GradientDialog
    from xrr_fitter.gui.structure.periodic_dialog import PeriodicDialog

    periodic = PeriodicDialog()
    qtbot.addWidget(periodic)
    defn = api.ParameterDefinition(
        name="component.0.thickness_a",
        display_name="厚度",
        initial=28.0,
        lower=2.0,
        upper=100.0,
        unit="Å",
        transform="linear",
        category="structure",
        integer=False,
        locked=False,
    )
    prior = PriorDialog(defn)
    qtbot.addWidget(prior)
    gradient = GradientDialog()
    qtbot.addWidget(gradient)
    export = OrtOptionDialog()
    qtbot.addWidget(export)
    assert periodic.findChild(QWidget, "studioDialogBadge") is not None
    assert periodic.findChild(QWidget, "periodicDriftPreview") is not None
    assert prior.findChild(QWidget, "priorPdfPreview") is not None
    assert gradient.findChild(QWidget, "gradientSldPreview") is not None
    assert export.findChild(QWidget, "exportManifestCard") is not None


def _install_correlation_result(window: MainWindow) -> None:
    from dataclasses import replace

    from tests.support.model_cases import final_fit_result, fit_candidate

    from xrr_fitter.model.inference import CovarianceEvidence

    ds0 = window.document.project.datasets[0]
    n_pts = len(ds0.fit_mask)
    cand = replace(
        fit_candidate("E-01", 0.0834),
        qz_a_inv=np.linspace(0.01, 0.4, n_pts),
        model_normalized=np.geomspace(1.0, 1e-6, n_pts),
        residuals=np.zeros(n_pts),
        weighted_residuals=np.zeros(n_pts),
        log_residuals_decades=np.zeros(n_pts),
    )
    corr = np.array([[1.0, -0.89], [-0.89, 1.0]])
    defs = window.parameters_panel.definitions[:2]
    names = tuple(d.name for d in defs)
    cov_ev = CovarianceEvidence(names=names, matrix=corr, method="gauss_newton_jtwj", rank=len(names))
    unc = api.UncertaintyReport(
        correlation_names=names,
        correlation_matrix=corr,
        profiles=(),
        bootstrap_intervals=(),
        bootstrap_failure_rate=0.0,
        bootstrap_performed=False,
        boundary_hits=(),
        strong_correlations=((names[0], names[1], -0.89),),
        systematic_residual=False,
        diagnostics=(),
        candidate_id="E-01",
        parameter_sigma=np.ones(len(names)),
        covariance_evidence=cov_ev,
    )
    res = replace(final_fit_result(cand), parameter_definitions=defs, uncertainty=unc)
    fitted = replace(window.document.project, datasets=(replace(ds0, last_valid_result=res),))
    window.document.replace_project(fitted, dirty=False)


def test_studio_uncertainty_workspace_renders_correlation_matrix_and_inspector(qtbot) -> None:
    """Verify entering uncertainty analysis reveals the Studio correlation matrix and ranked-pair inspector."""
    window = _open_window(qtbot)
    window.open_project(EXAMPLES / "mo-si-periodic.xrrproj.json")
    _install_correlation_result(window)
    qtbot.wait(20)

    window.findChild(QWidget, "studioEvidence").click()
    qtbot.wait(20)

    assert window.plot_panel.active_analysis_view() == "uncertainty"
    assert window.findChild(QWidget, "studioCorrelationMatrix").isVisible()
    assert window.findChild(QWidget, "studioUncertaintyModeSegment").isVisible()
    assert window.findChild(QWidget, "studioCorrelationInspector").isVisible()
    assert window.findChild(QWidget, "measurementFilterSegment") is not None


def test_studio_onboarding_dialog_steps_through_four_stages_and_shows_restore_toast(qtbot) -> None:
    """Verify the 1010x710 Studio onboarding modal walks 4 read-only stages and displays the restore toast."""
    window = _open_window(qtbot)
    before = window.document.project
    dialog = window.open_onboarding_dialog()
    qtbot.wait(10)

    assert (dialog.objectName(), dialog.width(), dialog.height()) == ("studioOnboardingDialog", 1010, 710)
    expected_headings = ("先核对测量条件", "从表面读到基底", "先检查，再启动", "检查候选与残差")
    primary = dialog.findChild(QPushButton, "studioOnboardingPrimaryButton")
    for idx, heading in enumerate(expected_headings):
        assert (dialog.current_stage(), dialog.current_heading_text()) == (idx, heading)
        primary.click()
        qtbot.wait(10)

    assert not dialog.isVisible()
    assert window.document.project is before
    assert window.findChild(QWidget, "studioRestoreToast").isVisible()
