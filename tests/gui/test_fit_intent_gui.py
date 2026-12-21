from __future__ import annotations

from dataclasses import replace

from PySide6.QtWidgets import QApplication, QLabel, QToolButton
from tests.gui.fit_feedback_cases import manual_case, with_checkpoint
from tests.gui.test_fit_progress import _FakeJob, _project
from tests.gui.test_fit_route_is_named import _automatic

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.fit_intent import api_intent_kwargs, effective_gui_intent
from xrr_fitter.gui.fitting.panel import FitPanel
from xrr_fitter.gui.main_window import MainWindow


def test_appearance_toggle_stays_reachable_after_theme_switch(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.resize(1440, 960)
    window.show()
    qtbot.wait(20)
    window.start_page.dismiss()
    qtbot.wait(20)

    button = window.findChild(QToolButton, "appearanceToggleButton")
    assert button is not None and button.isVisible(), (window.size(), window.start_page.isHidden())
    before = QApplication.palette().window().color()

    button.click()
    qtbot.wait(20)
    assert button.isVisible(), (
        window.size(),
        window.findChild(__import__("PySide6.QtWidgets", fromlist=["QToolBar"]).QToolBar, "mainToolbar").size(),
        window.appearance_action.isVisible(),
        window.fit_intent_action.isVisible(),
        button.geometry(),
        window.mainToolbar if hasattr(window, "mainToolbar") else None,
        button.isHidden(),
        button.parentWidget().isVisible() if button.parentWidget() else None,
        button.parentWidget().objectName() if button.parentWidget() else None,
    )
    assert QApplication.palette().window().color() != before

    button.click()
    assert button.isVisible()
    assert QApplication.palette().window().color() == before


def test_old_projects_keep_the_legacy_global_defaults() -> None:
    config = api.new_project().fit_config

    assert effective_gui_intent(config, automatic=False).strategy == "global"
    assert effective_gui_intent(config, automatic=True).strategy == "global"
    assert effective_gui_intent(config, automatic=False).batch_fit_mode == "independent"


def test_legacy_joint_is_not_sent_as_an_explicit_new_batch_intent() -> None:
    config = replace(api.new_project().fit_config, strategy_defaults="v1")

    assert api_intent_kwargs(config, automatic=False, batch_mode="joint") == {}
    assert effective_gui_intent(config, automatic=False, batch_mode="joint").batch_fit_mode == "custom-joint"
    assert effective_gui_intent(config, automatic=True, batch_mode="joint").batch_fit_mode == "custom-joint"


def test_v1_defaults_are_not_sent_as_explicit_strategy_selection() -> None:
    config = replace(api.new_project().fit_config, strategy_defaults="v1")

    assert api_intent_kwargs(config, automatic=False, batch_mode="independent") == {}
    assert api_intent_kwargs(config, automatic=True, batch_mode="independent") == {}


def test_new_gui_projects_default_manual_local_and_automatic_smart() -> None:
    config = replace(api.new_project().fit_config, strategy_defaults="v1")

    assert effective_gui_intent(config, automatic=False).strategy == "local"
    assert effective_gui_intent(config, automatic=True).strategy == "smart"


def test_fit_panel_exposes_three_batch_modes_and_three_strategies(qtbot, tmp_path) -> None:
    panel = FitPanel(ProjectDocument(_project(tmp_path, count=2)))
    qtbot.addWidget(panel)

    assert panel.batch_fit_mode_selector.count() == 3
    assert panel.strategy_selector.count() == 3
    assert {panel.batch_fit_mode_selector.itemData(i) for i in range(3)} == {
        "independent",
        "auto-joint",
        "custom-joint",
    }
    assert {panel.strategy_selector.itemData(i) for i in range(3)} == {"local", "smart", "global"}


def test_main_chrome_exposes_three_batch_modes_and_three_strategies(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.fit_batch_mode_segment.buttons().keys() == {
        "independent",
        "auto-joint",
        "custom-joint",
    }
    assert window.fit_strategy_segment.buttons().keys() == {"local", "smart", "global"}


def test_new_main_window_uses_v1_intent_defaults(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)

    config = window.document.project.fit_config
    assert config.strategy_defaults == "v1"
    assert config.batch_fit_mode == "independent"
    assert effective_gui_intent(config, automatic=False).strategy == "local"


def test_fit_strategy_segment_follows_automatic_route_strategy(qtbot, tmp_path) -> None:
    project = _automatic(_project(tmp_path))
    project = replace(
        project,
        fit_config=replace(
            project.fit_config,
            strategy_defaults="v1",
            manual_strategy="local",
            automatic_strategy="global",
        ),
    )
    window = MainWindow(ProjectDocument(project))
    qtbot.addWidget(window)

    assert window.fit_route_key() == "automatic"
    assert window.fit_strategy_segment.value() == "global"


def test_local_failure_multistart_runs_once_without_changing_intent(qtbot, tmp_path, monkeypatch) -> None:
    project = _project(tmp_path)
    project = replace(project, fit_config=replace(project.fit_config, strategy_defaults="v1"))
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)

    panel._show_failure(api.OperationError("ValueError", "no eligible candidate", "trace"))

    assert not panel.review_multistart_button.isHidden()
    assert not panel.review_adjust_button.isHidden()
    assert not panel.review_global_button.isHidden()
    calls = []
    monkeypatch.setattr(api, "start_fit_job", lambda *args, **kwargs: calls.append(kwargs) or _FakeJob())
    try:
        panel.review_multistart_button.click()
        assert calls == [{"multistart_once": True}]
        assert panel.review_actions.isHidden()
        assert panel.document.project is project
    finally:
        panel.controller._finish()


def test_explicit_auto_joint_uses_the_automatic_primary_route(qtbot, tmp_path) -> None:
    project = _automatic(_project(tmp_path, count=2))
    project = replace(
        project,
        fit_config=replace(project.fit_config, batch_fit_mode="auto-joint", strategy_defaults="v1"),
    )
    window = MainWindow(ProjectDocument(project))
    qtbot.addWidget(window)

    assert window.fit_route_key() == "automatic"
    assert window.findChild(QLabel, "batchModeStatus").text() == "自动联合"
    assert window.findChild(QLabel, "inspectorLiveMetricsSubtitle").text() == "自动联合"


def test_auto_joint_with_no_eligible_members_keeps_automatic_preflight(qtbot, tmp_path) -> None:
    window = MainWindow(ProjectDocument(_project(tmp_path, count=2)))
    qtbot.addWidget(window)
    window.fit_panel.set_fit_intent(batch_fit_mode="auto-joint")

    assert window.fit_route_key() == "automatic"
    assert not window._fit_readiness().ready


def test_selecting_auto_joint_uses_and_displays_automatic_strategy_even_in_expert_mode(qtbot, tmp_path) -> None:
    project = _automatic(_project(tmp_path, count=2))
    project = replace(
        project,
        fit_config=replace(
            project.fit_config,
            strategy_defaults="v1",
            manual_strategy="local",
            automatic_strategy="global",
            batch_fit_mode="independent",
        ),
        ui_state=replace(project.ui_state, expert_mode=True),
    )
    window = MainWindow(ProjectDocument(project))
    qtbot.addWidget(window)
    window.start_page.dismiss()
    qtbot.wait(20)

    window.fit_batch_mode_segment.buttons()["auto-joint"].click()

    assert window.fit_route_key() == "automatic"
    assert window.fit_panel._route == "automatic"
    assert window.fit_strategy_segment.value() == "global"
    assert window.fit_panel.strategy_selector.currentData() == "global"
    assert window.fit_panel.start_button.isHidden() and not window.fit_panel.automatic_button.isHidden()
    assert not window.batch_mode_action.isVisible()


def test_batch_selector_change_does_not_pin_the_visible_default_strategy(qtbot, tmp_path) -> None:
    project = _project(tmp_path, count=2)
    project = replace(project, fit_config=replace(project.fit_config, strategy_defaults="v1"))
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)

    panel.batch_fit_mode_selector.setCurrentIndex(panel.batch_fit_mode_selector.findData("auto-joint"))

    config = panel.document.project.fit_config
    assert config.batch_fit_mode == "auto-joint"
    assert config.manual_strategy is None
    assert config.automatic_strategy is None


def test_explicit_intent_reaches_preflight_and_worker(qtbot, tmp_path, monkeypatch) -> None:
    project = replace(
        _project(tmp_path),
        fit_config=replace(_project(tmp_path).fit_config, strategy_defaults="v1"),
    )
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    panel.strategy_selector.setCurrentIndex(panel.strategy_selector.findData("global"))
    panel.batch_fit_mode_selector.setCurrentIndex(panel.batch_fit_mode_selector.findData("independent"))
    calls = []
    job = _FakeJob()

    monkeypatch.setattr(
        api,
        "preflight_fit",
        lambda _project, **kwargs: calls.append(("preflight", kwargs)) or api.FitReadiness(True, "ready"),
    )
    monkeypatch.setattr(
        api,
        "start_fit_job",
        lambda _project, checkpoint_path=None, **kwargs: calls.append(("start", kwargs)) or job,
    )

    try:
        assert panel.start_fit()
    finally:
        panel.controller._finish()

    assert [item for item in calls if item[1]] == [
        ("preflight", {"strategy": "global"}),
        ("start", {"strategy": "global"}),
    ]


def test_checkpoint_blocks_intent_change_without_confirmation(qtbot, tmp_path, monkeypatch) -> None:
    project = _project(tmp_path)
    project = with_checkpoint(project)
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)

    asked = []
    monkeypatch.setattr(api, "set_fit_config", lambda *_args: asked.append("modified before consent"))
    monkeypatch.setattr(api, "set_batch_mode", lambda *_args: asked.append("modified before consent"))
    monkeypatch.setattr(
        panel,
        "_confirm_intent_change",
        lambda *_args: asked.append(True) or False,
    )

    assert panel.set_fit_intent(batch_fit_mode="auto-joint") is False
    assert asked == [True]
    assert panel.document.project.fit_config.batch_fit_mode is None


def test_local_untrusted_result_offers_review_without_worker_error(qtbot, tmp_path, monkeypatch):
    initial, outcome = manual_case(tmp_path, api.ConfidenceClass.UNTRUSTED)
    config = replace(initial.fit_config, manual_strategy="local")
    panel = FitPanel(ProjectDocument(replace(initial, fit_config=config)))
    qtbot.addWidget(panel)
    updated = replace(outcome.updated_project, fit_config=config)
    monkeypatch.setattr(panel.controller, "accept_fit_result", lambda result: result)
    panel._publish_fit_result(replace(outcome, updated_project=updated))
    assert not panel.review_actions.isHidden()
    assert "复核" in panel.status_text()


def test_local_failure_offers_only_supported_review_actions(qtbot, tmp_path) -> None:
    project = _project(tmp_path)
    project = replace(project, fit_config=replace(project.fit_config, strategy_defaults="v1"))
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)

    panel._show_failure(api.OperationError("ValueError", "no eligible candidate", "trace"))

    assert not panel.review_adjust_button.isHidden()
    assert not panel.review_multistart_button.isHidden()
    assert not panel.review_global_button.isHidden()
    assert "no eligible candidate" in panel.status_text()


def test_progress_card_names_the_frozen_intent(qtbot) -> None:
    from xrr_fitter.gui.fitting.progress import ProgressView

    view = ProgressView()
    qtbot.addWidget(view)
    view.set_intent("auto-joint", "smart")

    assert "自动联合" in view.intent_label.text()
    assert "智能分级" in view.intent_label.text()
