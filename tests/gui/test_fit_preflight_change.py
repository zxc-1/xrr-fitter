"""Exercise explicit preflight, edits and launch through the real panel.

Only the job factory is replaced: both readiness checks read temporary source
files, and the dialog buttons run inside their normal Qt event loop.
"""

from dataclasses import replace

import numpy as np
import pytest
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox, QPlainTextEdit
from tests.gui.test_fit_preflight_summary import _read_dialog
from tests.gui.test_fit_progress import _FakeJob, _project
from tests.gui.test_parameter_sharing import _constraint_rule, _rule
from tests.gui.test_parameter_sharing import _project as _joint
from tests.integration.test_joint_fit_workflow import _automatic_joint_project
from tests.unit.services.test_automatic_restart_scope import _two_batches

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.fitting.panel import FitPanel

BUTTON = QDialogButtonBox.StandardButton
THICKNESS = "component.0.thickness_a"


@pytest.fixture
def starts(monkeypatch):
    calls = []

    def start(*args, **kwargs):
        calls.append((args, kwargs))
        return _FakeJob()

    monkeypatch.setattr(api, "start_fit_job", start)
    monkeypatch.setattr(api, "start_automatic_fit_job", start)
    return calls


def _panel(qtbot, project, route="manual"):
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    panel.set_route(route)
    panel.show()
    return panel


def _preview(qtbot, panel):
    return _read_dialog(qtbot, panel, panel.intent_controls.preflight_button)


def _attempt(start, choice=BUTTON.Cancel, during=None):
    seen = []
    timer = QTimer()
    timer.setSingleShot(True)

    def visit():
        dialog = QApplication.activeModalWidget()
        try:
            if during:
                during()
            text = dialog.findChild(QPlainTextEdit).toPlainText()
            buttons = dialog.findChild(QDialogButtonBox)
            seen.append((text, buttons.button(BUTTON.Cancel).isDefault()))
            buttons.button(choice).click()
        finally:
            if isinstance(dialog, QDialog) and dialog.isVisible():
                dialog.reject()

    timer.timeout.connect(visit)
    timer.start(0)
    try:
        return start(), seen
    finally:
        timer.stop()


def _change(project, upper):
    setting = api.ParameterSetting(THICKNESS, 40.0, 20.0, upper, initial_source="user")
    return api.set_parameter_settings(project, "curve-0", (setting,))


def _cancel(start, starts, *labels):
    started, dialogs = _attempt(start)
    assert not started and not starts
    (change,) = dialogs
    text, cancel_is_default = change
    assert cancel_is_default
    for label in labels:
        assert label in text, text


def test_default_intent_preview_preserves_frozen_restart(tmp_path, monkeypatch):
    from tests.unit.services.test_history_execution import _project as single
    from tests.unit.services.test_refinement_restart import _interrupt

    from xrr_fitter.gui.fitting.preflight_diff import FitRequest

    project = single(tmp_path / "fresh")
    config = replace(project.fit_config, strategy_defaults="v1")
    stopped, _ = _interrupt(replace(project, fit_config=config), None, monkeypatch)
    request = FitRequest(stopped, automatic=False)
    detailed = request.check(detailed=True)
    assert detailed.ready and "冻结起点" in detailed.message


def test_bounds_only_change_prompts_again_after_cancel_then_runs_exact_revision(qtbot, tmp_path, starts):
    project = _change(_project(tmp_path), 80.0)
    panel = _panel(qtbot, project)
    assert "求值预算" in _preview(qtbot, panel)
    edited = _change(project, 65.0)
    panel.document.replace_project(edited)
    _cancel(panel.start_fit, starts, "参数", "curve-0", THICKNESS, "80", "65", "求值预算")

    started, dialogs = _attempt(panel.start_fit, BUTTON.Ok)
    assert started and len(dialogs) == 1
    assert len(starts) == 1 and starts[0][0][0] is edited
    panel.controller._finish()


def _masked(project, index):
    mask = np.array(project.datasets[0].fit_mask)
    mask[index] = False
    return api.set_fit_mask(project, "curve-0", mask)


def test_mask_change_with_same_count_and_endpoints_is_not_lost(qtbot, tmp_path, starts):
    project = _project(tmp_path)
    panel = _panel(qtbot, _masked(project, 20))
    _preview(qtbot, panel)
    panel.document.replace_project(_masked(project, 21))
    _cancel(panel.start_fit, starts, "拟合范围", "curve-0", "21", "22")


@pytest.mark.parametrize(
    "edit, label",
    [
        (lambda p: api.set_sharing_rules(p, (_rule(),)), "共享规则"),
        (lambda p: api.set_constraint_rules(p, (_constraint_rule(),)), "约束规则"),
    ],
)
def test_joint_rules_are_compared_before_preparing_a_run(qtbot, tmp_path, starts, edit, label):
    project = _joint(tmp_path)
    panel = _panel(qtbot, project, "joint")
    _preview(qtbot, panel)
    panel.document.replace_project(edit(project))
    _cancel(panel.start_fit, starts, label, "first", "second", THICKNESS)


def test_automatic_batch_scope_is_compared_and_the_worker_gets_only_that_batch(qtbot, tmp_path, starts):
    project = _automatic_joint_project(tmp_path)
    left, right = project.datasets
    right = replace(right, automation=replace(right.automation, import_batch_id="other"))
    panel = _panel(qtbot, replace(project, datasets=(left, right)), "automatic")
    assert "可运行（2）" in _preview(qtbot, panel)

    def run():
        return panel.start_automatic_fit("other")

    _cancel(run, starts, "范围", "left", "right", "本批 other")
    started, dialogs = _attempt(run, BUTTON.Ok)
    assert started and len(dialogs) == 1
    assert starts[0][0][1] == "other"
    assert tuple(panel.progress_view._member_positions) == ("right",)
    panel.controller._finish()


@pytest.mark.parametrize(
    "batch_id, scope, members",
    [
        ("second", "本批 second", ("other-left", "other-right")),
        (None, "全部可运行文件", ("left", "right", "other-left", "other-right")),
    ],
    ids=["second", "whole-project"],
)
def test_frozen_automatic_preview_and_launch_share_the_same_scope(qtbot, tmp_path, starts, batch_id, scope, members):
    def cancel(_event):
        raise InterruptedError("cancelled")

    stopped = api.fit_automatically(
        _two_batches(tmp_path, "smart"), batch_id, progress_callback=cancel, history_read=False, history_write=False
    )
    assert stopped.cancelled and stopped.updated_project.refinement_restart is not None
    path = tmp_path / "restart.xrrproj.json"
    api.save_project(stopped.updated_project, path)
    opened = api.load_project(path)
    panel = _panel(qtbot, opened, "automatic")
    text = _preview(qtbot, panel)
    assert scope in text and f"可运行（{len(members)}）" in text
    snapshot = panel._preflight.baseline
    started, dialogs = _attempt(panel.start_automatic_fit)
    assert not dialogs, dialogs[0][0].splitlines()[0]
    assert started
    assert snapshot.batch_id == batch_id and snapshot.members == members
    assert snapshot.scope() == f"自动拟合 · {scope}（{'、'.join(members)}）"
    assert len(starts) == 1 and starts[0][0][0] is opened and starts[0][0][1] == batch_id
    assert tuple(panel.progress_view._member_positions) == members
    panel.controller._finish()


def _rewrite(tmp_path):
    path = tmp_path / "curve-0.xy"
    path.write_bytes(path.read_bytes().replace(b" 1000\n", b" 1001\n"))


def test_changed_file_is_blocked_until_reloaded_then_still_needs_consent(qtbot, tmp_path, starts):
    project = _project(tmp_path)
    panel = _panel(qtbot, project)
    _preview(qtbot, panel)
    _rewrite(tmp_path)
    assert not panel.start_fit() and not starts
    assert "源文件" in panel.status_text() and "curve-0" in panel.status_text()

    panel.document.accept_source_update(panel.document.preview_source_update("curve-0"))
    before = project.datasets[0].source_sha256
    after = panel.document.project.datasets[0].source_sha256
    _cancel(panel.start_fit, starts, "源文件", "curve-0", before[:8], after[:8])


def test_explicit_strategy_preview_rechecks_file_instead_of_reusing_cached_summary(qtbot, tmp_path):
    panel = _panel(qtbot, _project(tmp_path))
    assert panel.set_fit_intent(strategy="local")
    assert "手动精修" in _preview(qtbot, panel)
    path = tmp_path / "curve-0.xy"
    original = path.read_bytes()
    _rewrite(tmp_path)
    text = _preview(qtbot, panel)
    assert "未就绪" in text and "源文件" in text and "curve-0" in text
    assert not panel.start_button.isEnabled()

    path.write_bytes(original)
    assert "手动精修" in _preview(qtbot, panel)
    assert panel.start_button.isEnabled()


def test_repeat_preview_replaces_baseline_without_history_or_view_side_effects(qtbot, tmp_path, starts, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))
    monkeypatch.setattr(api, "list_fit_history", lambda **kwargs: pytest.fail("preview read history"))
    project = _project(tmp_path, count=2)
    panel = _panel(qtbot, project)
    _preview(qtbot, panel)
    changed = _change(project, 80.0)
    panel.document.replace_project(changed)
    assert _preview(qtbot, panel) == _preview(qtbot, panel)
    assert panel.document.project is changed
    assert not (tmp_path / "history").exists()
    panel.document.select_active_dataset("curve-1")
    assert _attempt(panel.start_fit) == (True, [])
    panel.controller._finish()


def test_source_changed_inside_confirmation_does_not_reach_worker(qtbot, tmp_path, starts):
    project = _project(tmp_path)
    panel = _panel(qtbot, project)
    _preview(qtbot, panel)
    panel.document.replace_project(_change(project, 80.0))
    started, dialogs = _attempt(panel.start_fit, BUTTON.Ok, lambda: _rewrite(tmp_path))
    assert len(dialogs) == 1 and not started and not starts
    assert "源文件" in panel.status_text()


def test_edit_during_confirmation_invalidates_consent_and_keeps_original_preview(qtbot, tmp_path, starts):
    project = _change(_project(tmp_path), 80.0)
    panel = _panel(qtbot, project)
    _preview(qtbot, panel)
    panel.document.replace_project(_change(project, 70.0))
    started, dialogs = _attempt(
        panel.start_fit, BUTTON.Ok, lambda: panel.document.replace_project(_change(project, 60.0))
    )
    assert len(dialogs) == 1 and not started and not starts
    assert "重新预检" in panel.status_text()
    _cancel(panel.start_fit, starts, THICKNESS, "80", "60")
