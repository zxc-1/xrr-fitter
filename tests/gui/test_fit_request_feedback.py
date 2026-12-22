"""Exercise request buttons while the worker is still winding down."""

from dataclasses import replace

import pytest
from PySide6.QtCore import Qt
from tests.gui.fit_feedback_cases import with_checkpoint
from tests.gui.test_fit_progress import _FakeJob, _project

import xrr_fitter.api as api
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.fitting.panel import FitPanel
from xrr_fitter.gui.fitting.restart_labels import restart_start_labels
from xrr_fitter.model.refinement_restart import FrozenStart, RefinementRestart


def _with_frozen_restart(project, *, automatic, multistart_once, import_batch_id=None):
    restart = RefinementRestart(
        automatic=automatic,
        import_batch_id=import_batch_id,
        multistart_once=multistart_once,
        starts=tuple(FrozenStart(row.dataset_id, project.master_seed, ()) for row in project.datasets),
        joint_starts=(),
        completed=(),
        owner_sha256="a" * 64,
    )
    return replace(project, refinement_restart=restart)


@pytest.mark.parametrize(
    "checkpoint, automatic_restart, batch_id, expected",
    [
        (
            True,
            True,
            "batch-a",
            (
                "继续拟合",
                "检测到检查点，将从上次进度继续拟合",
                "继续自动拟合",
                "批次 batch-a：有检查点的测点继续拟合，其余测点从冻结起点重算",
            ),
        ),
        (
            False,
            True,
            "batch-a",
            (
                "开始拟合",
                "",
                "从冻结起点重算",
                "从冻结起点重算（批次 batch-a）；不会继续局部迭代",
            ),
        ),
        (
            False,
            False,
            None,
            (
                "从冻结起点重算",
                "从冻结起点重算：下次运行将从该起点重新计算，不会继续局部迭代",
                "自动拟合",
                "运行项目中所有待拟合的自动数据集",
            ),
        ),
        (
            False,
            None,
            None,
            (
                "开始拟合",
                "",
                "自动拟合",
                "运行项目中所有待拟合的自动数据集",
            ),
        ),
    ],
)
def test_restart_start_labels_keep_checkpoint_and_restart_scope(checkpoint, automatic_restart, batch_id, expected):
    labels = restart_start_labels(
        checkpoint, automatic_restart, batch_id, has_frozen_start=automatic_restart is not None
    )

    assert tuple(labels) == expected


def _cancel_run(
    panel,
    job,
    *,
    stages=(),
    once=False,
    checkpoint=False,
    automatic=False,
    batch_id=None,
    restart_project=None,
):
    started = panel.start_automatic_fit(batch_id) if automatic else panel.start_fit(multistart_once=once)
    assert started
    if restart_project is not None:
        panel._publish_checkpoint(restart_project)
    for stage in stages:
        panel.controller.progress_changed.emit(api.FitProgress("curve-0", stage, 1, 3, 1.0, "search"))
    if checkpoint:
        panel._publish_checkpoint(with_checkpoint(panel.document.project))
    panel.request_cancel()
    job.events = (api.OperationEvent(0, "cancelled", cancellation="requested"), api.OperationEvent(1, "stopped"))
    panel.controller.poll_now()
    return panel.status_text()


@pytest.mark.parametrize(
    "strategy, once, stages",
    [("local", False, ()), (None, True, ()), ("smart", False, ("local",)), ("smart", False, ("multistart",))],
)
def test_cancel_refinement_without_checkpoint_explains_restart(qtbot, tmp_path, monkeypatch, strategy, once, stages):
    project = _project(tmp_path)
    project = replace(project, fit_config=replace(project.fit_config, manual_strategy=strategy))
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    job = _FakeJob()
    monkeypatch.setattr(api, "start_fit_job", lambda *_a, **_k: job)

    text = _cancel_run(panel, job, stages=stages, once=once)
    assert "本次未产生检查点" in text
    assert "不能从迭代中途恢复，需从本次起点重新计算" in text
    assert "可从中恢复" not in text and "冻结" not in text


def test_cancellation_tracks_escalation_checkpoint_and_next_run(qtbot, tmp_path, monkeypatch):
    panel = FitPanel(ProjectDocument(_project(tmp_path)))
    qtbot.addWidget(panel)
    jobs = [_FakeJob() for _ in range(4)]
    pending = iter(jobs)
    monkeypatch.setattr(api, "start_fit_job", lambda *_a, **_k: next(pending))
    plain = "已取消：按请求停止，本次未产生检查点"
    assert "重新计算" in _cancel_run(panel, jobs[0], once=True)
    assert _cancel_run(panel, jobs[1]) == plain
    assert panel.set_fit_intent(strategy="smart")
    assert _cancel_run(panel, jobs[2], stages=("local", "multistart", "A")) == plain
    assert (
        _cancel_run(panel, jobs[3], stages=("local",), checkpoint=True)
        == "已取消：按请求停止，已保存检查点，可从中恢复"
    )


@pytest.mark.parametrize(
    "automatic, multistart_once",
    [(True, False), (False, True)],
    ids=["automatic", "multistart-once"],
)
def test_cancel_with_frozen_restart_reports_recalculation_from_frozen_start(
    qtbot, tmp_path, monkeypatch, automatic, multistart_once
):
    project = _project(tmp_path)
    batch_id = "restart-batch" if automatic else None
    if automatic:
        dataset = project.datasets[0]
        project = replace(
            project,
            datasets=(
                replace(
                    dataset,
                    automation=api.DatasetAutomation(
                        import_batch_id=batch_id,
                        role=api.AutomaticRole.UNROUTED,
                        status=api.AutomaticStatus.PENDING,
                    ),
                ),
            ),
        )
        monkeypatch.setattr(api, "preflight_automatic_fit", lambda *_a, **_k: api.FitReadiness(True, "ready"))
    frozen = _with_frozen_restart(
        project,
        automatic=automatic,
        multistart_once=multistart_once,
        import_batch_id=batch_id,
    )
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    job = _FakeJob()
    monkeypatch.setattr(api, "start_fit_job", lambda *_a, **_k: job)
    monkeypatch.setattr(api, "start_automatic_fit_job", lambda *_a, **_k: job)

    text = _cancel_run(
        panel,
        job,
        stages=("local",),
        once=multistart_once,
        automatic=automatic,
        batch_id=batch_id,
        restart_project=frozen,
    )

    assert "从冻结起点重算" in text
    assert "从中途继续" not in text and "可从中恢复" not in text


def test_reopened_automatic_restart_keeps_batch_and_shows_recalculation(qtbot, tmp_path, monkeypatch):
    project = _project(tmp_path)
    batch_id = "saved-batch"
    dataset = project.datasets[0]
    project = replace(
        project,
        datasets=(
            replace(
                dataset,
                automation=api.DatasetAutomation(
                    import_batch_id=batch_id,
                    role=api.AutomaticRole.UNROUTED,
                    status=api.AutomaticStatus.PENDING,
                ),
            ),
        ),
    )
    project = _with_frozen_restart(
        project,
        automatic=True,
        multistart_once=False,
        import_batch_id=batch_id,
    )
    saved = tmp_path / "frozen-restart.xrrproj.json"
    api.save_project(project, saved)
    project = api.load_project(saved)
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    try:
        panel._refresh_start_label()
        assert "从冻结起点重算" in panel.automatic_button.text()
        assert "从冻结起点重算" in panel.automatic_button.toolTip()
        assert "不会继续局部迭代" in panel.automatic_button.toolTip()

        observed = []
        job = _FakeJob()
        monkeypatch.setattr(api, "preflight_automatic_fit", lambda *_a, **_k: api.FitReadiness(True, "ready"))
        monkeypatch.setattr(
            api,
            "start_automatic_fit_job",
            lambda project, import_batch_id=None, *args, **kwargs: observed.append(import_batch_id) or job,
        )
        assert panel.start_automatic_fit()
        assert observed == [batch_id]
    finally:
        panel.deleteLater()


def _mixed_restart(tmp_path, *, automatic):
    project = _project(tmp_path, count=2)
    first, second = project.datasets
    batch = "saved-batch" if automatic else None
    if automatic:
        state = api.DatasetAutomation(
            import_batch_id=batch, role=api.AutomaticRole.UNROUTED, status=api.AutomaticStatus.PENDING
        )
        first, second = replace(first, automation=state), replace(second, automation=state)
    project = replace(project, datasets=(first, second))
    project = replace(project, datasets=(with_checkpoint(project).datasets[0], second))
    return _with_frozen_restart(project, automatic=automatic, multistart_once=False, import_batch_id=batch)


def test_checkpoint_label_keeps_priority_over_frozen_restart(qtbot, tmp_path):
    project = _mixed_restart(tmp_path, automatic=True)
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)

    panel._refresh_start_label()

    assert panel.start_button.text() == "继续拟合"
    assert "检查点" in panel.start_button.toolTip()
    assert "从冻结起点重算" in panel.automatic_button.toolTip()
    assert "saved-batch" in panel.automatic_button.toolTip()


def test_mixed_checkpoint_explains_resume_and_local_recalculation(qtbot, tmp_path):
    project = _mixed_restart(tmp_path, automatic=False)
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    panel._refresh_start_label()
    assert "检查点" in panel.start_button.toolTip()
    assert "从冻结起点重算" in panel.start_button.toolTip()
    panel._checkpoint_saved = True
    panel._show_cancelled("requested")
    assert "检查点" in panel.status_text() and "从冻结起点重算" in panel.status_text()


def test_only_checkpoint_left_in_frozen_batch_does_not_announce_local_recalculation(qtbot, tmp_path):
    from tests.unit.services.test_automatic_restart_scope import _cancel_at, _mixed_automatic

    project = _mixed_automatic(tmp_path)
    batch = project.datasets[0].automation.import_batch_id
    stopped = _cancel_at(project, batch, None, "C", tmp_path / "first.xrrproj.json")
    reopened = _cancel_at(stopped, None, None, "D", tmp_path / "second.xrrproj.json")
    panel = FitPanel(ProjectDocument(reopened))
    qtbot.addWidget(panel)
    panel._refresh_start_label()
    tooltip = panel.automatic_button.toolTip()
    assert batch in tooltip and "检查点" in tooltip
    assert "从冻结起点重算" not in tooltip
    panel._checkpoint_saved = True
    panel._show_cancelled("requested")
    assert "检查点" in panel.status_text()
    assert "从冻结起点重算" not in panel.status_text()


def test_other_batch_checkpoint_cannot_change_frozen_button_or_cancel_status(qtbot, tmp_path):
    project = _mixed_restart(tmp_path, automatic=True)
    other, local = project.datasets
    other = replace(other, automation=replace(other.automation, import_batch_id="other"))
    project = replace(
        project,
        datasets=(other, local),
        refinement_restart=replace(project.refinement_restart, starts=project.refinement_restart.starts[1:]),
    )
    panel = FitPanel(ProjectDocument(project))
    qtbot.addWidget(panel)
    panel._refresh_start_label()
    assert panel.automatic_button.text() == "从冻结起点重算"
    panel._checkpoint_saved = True
    panel._show_cancelled("requested")
    assert "从冻结起点重算" in panel.status_text()
    assert "已保存检查点" not in panel.status_text()


def _running_panel(qtbot, tmp_path, monkeypatch):
    panel = FitPanel(ProjectDocument(_project(tmp_path)))
    qtbot.addWidget(panel)
    panel.show()
    job = _FakeJob()
    calls = []
    job.pause = lambda: calls.append("pause")
    job.resume = lambda: calls.append("resume")
    job.cancel = lambda: calls.append("cancel")
    monkeypatch.setattr(api, "start_fit_job", lambda *_a, **_k: job)
    assert panel.start_fit()
    panel.controller.progress_changed.emit(api.FitProgress("curve-0", "B", 1, 10, 1.0, "search"))
    return panel, job, calls


def test_cancel_disables_conflicting_and_duplicate_requests_but_keeps_force_stop(qtbot, tmp_path, monkeypatch):
    panel, job, calls = _running_panel(qtbot, tmp_path, monkeypatch)
    try:
        qtbot.mouseClick(panel.cancel_button, Qt.MouseButton.LeftButton)

        assert calls == ["cancel"]
        assert not panel.cancel_button.isEnabled()
        assert not panel.pause_button.isEnabled()
        assert not panel.skip_button.isEnabled()
        assert panel.force_button.isVisible() and panel.force_button.isEnabled()
        panel.cancel_shortcut.activated.emit()
        assert calls == ["cancel"]
    finally:
        panel.controller._finish()


def test_pause_button_acknowledges_a_request_without_claiming_worker_ack(qtbot, tmp_path, monkeypatch):
    panel, job, calls = _running_panel(qtbot, tmp_path, monkeypatch)
    try:
        qtbot.mouseClick(panel.pause_button, Qt.MouseButton.LeftButton)

        assert calls == ["pause"]
        assert "暂停已请求" in panel.progress_view.status_summary().position
        assert "已暂停" not in panel.status_text()
        assert "安全" in panel.pause_button.toolTip()
        assert not panel.skip_button.isEnabled()

        qtbot.mouseClick(panel.pause_button, Qt.MouseButton.LeftButton)

        assert calls == ["pause", "resume"]
        assert "暂停已请求" not in panel.progress_view.status_summary().position
        assert panel.skip_button.isEnabled()
    finally:
        panel.controller._finish()


def test_checkpoint_updates_do_not_recompile_preflight_while_running(qtbot, tmp_path, monkeypatch):
    panel, job, calls = _running_panel(qtbot, tmp_path, monkeypatch)
    checks = []

    def ready(kind):
        checks.append(kind)
        return api.FitReadiness(True, "ready")

    monkeypatch.setattr(api, "preflight_fit", lambda _p: ready("manual"))
    monkeypatch.setattr(api, "preflight_automatic_fit", lambda _p: ready("automatic"))
    try:
        panel._publish_checkpoint(with_checkpoint(panel.document.project))

        assert checks == []
        job.events = (api.OperationEvent(0, "cancelled", cancellation="requested"), api.OperationEvent(1, "stopped"))
        panel.controller.poll_now()
        assert checks == ["manual", "automatic"]
        assert "已保存检查点" in panel.status_text()
    finally:
        panel.controller._finish()


def test_automatic_run_clears_last_run_feedback_and_uses_only_selected_batch(qtbot, tmp_path, monkeypatch):
    project = _project(tmp_path, count=2)
    datasets = tuple(
        replace(
            dataset,
            automation=api.DatasetAutomation(
                import_batch_id=f"batch-{index}",
                role=api.AutomaticRole.UNROUTED,
                status=api.AutomaticStatus.PENDING,
            ),
        )
        for index, dataset in enumerate(project.datasets)
    )
    panel = FitPanel(ProjectDocument(replace(project, datasets=datasets)))
    qtbot.addWidget(panel)
    panel._checkpoint_saved = True
    panel._preview_last_emit = 123.0
    panel.progress_view.joint_label.setText("previous joint run")
    panel.progress_view.joint_label.show()
    monkeypatch.setattr(api, "preflight_automatic_fit", lambda *_a: api.FitReadiness(True, "ready"))
    job = _FakeJob()
    monkeypatch.setattr(api, "start_automatic_fit_job", lambda *_a, **_k: job)
    try:
        assert panel.start_automatic_fit("batch-1")

        assert not panel._checkpoint_saved
        assert panel._preview_last_emit is None
        assert panel.progress_view.joint_label.isHidden()
        panel.controller.progress_changed.emit(api.FitProgress("curve-1", "finalizing", 1, 1, 1.0, "done"))
        # 只有选中批次的一条：它到汇总就是整批 99%（终点留给结果发布），而不是两条平均的 50%。
        assert panel.progress_view.overall_percent() == 99
    finally:
        panel.controller._finish()
