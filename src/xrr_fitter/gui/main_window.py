"""Main application shell and asynchronous close coordination.

The window composes visible panels while :class:`ProjectDocument` owns the
immutable project identity.  Plot projection is registered synchronously at
that document boundary; ordinary Qt signals run only after a successful
precommit.  Close handling remains asynchronous so active workers never block
the GUI event loop.
"""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import QTimer
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QLabel, QMainWindow, QMessageBox, QWidget

import xrr_fitter.api as api
from xrr_fitter.gui import messages, status_bar, theme
from xrr_fitter.gui.accessibility import (
    configure_accessibility,
    configure_focus_navigation,
)
from xrr_fitter.gui.app_guards import install_app_guards, remove_app_guards
from xrr_fitter.gui.chrome import install_chrome, refresh_run_summary, refresh_sampling_summary, set_command_bar_guided
from xrr_fitter.gui.document import ProjectDocument
from xrr_fitter.gui.export.dialog import ExportWorkflow, export_unavailable_reason, show_export_unavailable_reason
from xrr_fitter.gui.fit_intent import visible_batch_mode
from xrr_fitter.gui.operation_state import (
    has_exportable_results,
    operation_controllers,
    operation_is_running,
    refresh_operation_state,
)
from xrr_fitter.gui.project import dialogs
from xrr_fitter.gui.project.autosave import AutosaveController
from xrr_fitter.gui.studio import StartPage
from xrr_fitter.gui.window_layout import (
    MINIMUM_SHELL_HEIGHT,
    MINIMUM_SHELL_WIDTH,
    apply_default_columns,
    apply_step_scope,
    install_workflow_actions,
    install_workspace,
    refresh_sampling_footer,
    sync_compact_shell,
)
from xrr_fitter.gui.workspace import (
    WorkspaceView,
    capture_project,
    configure_splitters,
    restore_project,
)

# 开跑时状态栏报出路线的时长：够读完一句，又不压住随后的进度摘要。
ROUTE_MESSAGE_MS = 6000
# 一次编辑清掉了已有结果时留在状态栏的那句。比路线那句留得久：读者要有时间注意到并去撤销。
DROPPED_RESULTS_TEMPLATE = "{count} 个数据集的拟合结果已随这次修改清除，可在「编辑 ▸ 撤销」恢复。"
DROPPED_RESULTS_MESSAGE_MS = 10000


def _new_gui_project() -> api.XrrProject:
    """Create the GUI's current intent defaults without changing API defaults."""
    project = api.new_project()
    config = replace(project.fit_config, strategy_defaults="v1", batch_fit_mode="independent")
    return api.set_fit_config(project, config)


class MainWindow(QMainWindow):
    """Own a document and the stable three-column desktop workspace."""

    def __init__(
        self,
        document: ProjectDocument | None = None,
        *,
        operation_controller: object | None = None,
    ) -> None:
        super().__init__()
        self.setObjectName("mainWindow")
        self.document = ProjectDocument(_new_gui_project()) if document is None else document
        self._operation_controller: object | None = None
        self._close_pending = False
        self._resume_user_close = False
        self._force_close_prompt: QMessageBox | None = None
        self._workspace_released = False
        # 先于任何子控件装上：滚轮守卫要赶在数值框被 polish 之前到场。
        self._app_guards = install_app_guards(self, self.confirm_application_quit)
        self._columns_settled = False
        self._compact_shell = False
        self._capture_scheduled = False
        # 帧③ 底栏第一段的判据：层堆叠被提交过一次编辑，而这次编辑还没存盘。只看
        # ``document.is_dirty`` 太松——切换活动数据集也会置脏；只看「站在结构这一步」是撒
        # 谎——读者可以什么都没改就走过来。所以要两件事的与，编辑那一半记在这里。
        self._structure_edit_unsaved = False
        # Owned by the window so a pending capture dies with it. A bare
        # QTimer.singleShot would still fire after the window is gone and touch a
        # deleted C++ object, which in a long test run disturbs whichever window
        # is active by then.
        self._capture_timer = QTimer(self)
        self._capture_timer.setObjectName("workspaceCaptureTimer")
        self._capture_timer.setSingleShot(True)
        self._capture_timer.setInterval(0)
        self._capture_timer.timeout.connect(self._capture_scheduled_layout)
        self._close_cancel_timer = QTimer(self)
        self._close_cancel_timer.setObjectName("closeCancelTimer")
        self._close_cancel_timer.setSingleShot(True)
        self._close_cancel_timer.setInterval(5000)
        self._close_cancel_timer.timeout.connect(self.close_cancel_deadline_reached)
        self.autosave = AutosaveController(self.document, parent=self)
        self.autosave.start()
        install_workspace(self, self.document)
        self.workspace_view = WorkspaceView.from_root(self)
        # Stretch and collapse rules live with the persistence view because both
        # concern the same two splitters, and ``install_workspace`` runs before
        # that view exists.  Without them the canvas is not the column that
        # absorbs spare width and a side column can be dragged shut.
        configure_splitters(self.workspace_view)
        self.export_workflow = ExportWorkflow(
            self.document,
            is_running=self._operation_is_running,
        )
        install_workflow_actions(self)
        self.start_page = StartPage(self)
        install_chrome(self)

        self._register_project_projections()
        self._connect_workflows()
        configure_accessibility(self)
        configure_focus_navigation(self)
        # Default to the full workspace. Guided mode is available from the View
        # menu for users who prefer a step-by-step workflow.
        self.set_guidance_visible(False)
        self._refresh_operation_state()
        self._refresh_window_title()
        self.resize(1600, 1000)
        self.setMinimumSize(MINIMUM_SHELL_WIDTH, MINIMUM_SHELL_HEIGHT)
        if operation_controller is not None:
            self.set_operation_controller(operation_controller)
        # 文档挂到窗口下，随窗口一起析构。不挂的话它是个无父对象，而菜单栏那几条接在
        # ``project_changed`` 上的 lambda 都捕获着窗口：连接存在 C++ 侧，gc 看不见这个环，
        # 窗口关掉以后 Python 那一侧连同 pyqtgraph 那些无父菜单就一直活着。放在最后挂：
        # 子对象按挂上的先后析构，上面造出来的都读文档，文档该最后一个走。
        self.document.setParent(self)

    def _connect_workflows(self) -> None:
        self.document.results_dropped.connect(self._announce_dropped_results)
        self.plot_panel.fit_range_requested.connect(self._plot_range_requested)
        self.plot_panel.point_mask_requested.connect(self._plot_point_requested)
        self.plot_panel.view_changed.connect(self._plot_tab_changed)
        self.plot_panel.import_requested.connect(self.data_panel.import_files_button.click)
        self.plot_panel.folder_import_requested.connect(self.data_panel.import_folder_button.click)
        # 空状态提示念的按键与菜单那一条同源，按平台写（macOS 上是 ⌘I）。
        self.plot_panel.set_import_shortcut_text(
            self.data_panel.import_files_action.shortcut().toString(QKeySequence.SequenceFormat.NativeText)
        )
        self.plot_panel.structure_edit_requested.connect(self._plot_structure_edited)
        # Geometry is only worth persisting when a handle moved, and
        # ``splitterMoved`` is emitted for that alone: ``setSizes``, which is how
        # the defaults, ``reset_layout`` and a restore are all applied, stays
        # silent.  That is what makes this signal enough on its own, with none of
        # the "is a restore in flight" bookkeeping the dock notifications needed.
        # The three columns are pinned (``window_layout._pin_columns``), so what
        # this can still report is the left column's own split.
        for splitter in (self.workspace_splitter, self.workspace_view.left_splitter):
            if splitter is not None:
                splitter.splitterMoved.connect(self._layout_changed)
        self.guidance.leave_requested.connect(lambda: self.set_guidance_visible(False))
        self.guidance.step_changed.connect(self._refresh_guidance_status)
        self.result_panel.candidate_selected.connect(self._project_candidate)
        self.result_panel.candidate_inspected.connect(self._project_candidate)
        self.fit_panel.running_changed.connect(self._operation_running_changed)
        self.fit_panel.preview_available.connect(self._project_preview)
        self.fit_panel.running_changed.connect(self._discard_preview_when_idle)
        # 帧④ 左栏的成员行小字报的是这一次运行（「拟合中 · J=2.14↓」），所以运行状态和
        # 进度都得走到数据面板——它自己订阅不到求解器。
        self.fit_panel.running_changed.connect(self.data_panel.set_running)
        self.fit_panel.controller.progress_changed.connect(self.data_panel.set_run_progress)
        # Guided mode hides the inspector holding the progress card, so the card
        # publishes its position for the status bar to repeat.
        self.fit_panel.progress_view.summary_changed.connect(self._project_run_summary)
        self.result_panel.mcmc_progress.summary_changed.connect(lambda summary: refresh_sampling_summary(self, summary))
        self.result_panel.controller.running_changed.connect(self._operation_running_changed)
        # 帧⑤ 左栏页脚那句 walkers 下界预告的是「下一次采样会不会被拦」，所以它跟着 spin box
        # 走而不是跟着报告走：读者把 walkers 从 32 调到 8，页脚要当即改口说未满足。
        self.result_panel.walkers.valueChanged.connect(self._refresh_sampling_footer)
        self.document.project_changed.connect(self._refresh_operation_state)
        self.document.dirty_changed.connect(self._refresh_window_title)
        self.document.path_changed.connect(self._refresh_window_title)
        # 结构面板提交一次编辑之后底栏要改口（帧③「结构已修改（未保存）」）。这一路必须自己
        # 再刷一遍状态：``replace_project`` 先发 ``project_changed``（底栏由此刷过一次），
        # ``structure_changed`` 才跟着出来，闩上的时候上一次刷新已经过去了。
        self.structure_panel.structure_changed.connect(self._structure_edited)
        self.document.dirty_changed.connect(self._dirty_changed)

    def _structure_edited(self) -> None:
        """记下「这一叠层被改过」，并把底栏第一段重刷一遍。"""
        if self._structure_edit_unsaved:
            return
        self._structure_edit_unsaved = True
        self._refresh_operation_state()

    def _dirty_changed(self, dirty: bool) -> None:
        """存过盘之后那句话必须消失，否则它报的是「改过」而不是「没存」。"""
        if dirty or not self._structure_edit_unsaved:
            return
        self._structure_edit_unsaved = False
        self._refresh_operation_state()

    @property
    def structure_edit_unsaved(self) -> bool:
        """层堆叠被改过、而这次改动还没存盘。底栏第一段读它。"""
        return self._structure_edit_unsaved and self.document.is_dirty

    @property
    def close_pending(self) -> bool:
        return self._close_pending

    @property
    def close_cancel_timer(self) -> QTimer:
        return self._close_cancel_timer

    @property
    def force_close_prompt(self) -> QMessageBox | None:
        return self._force_close_prompt

    def _register_project_projections(self) -> None:
        projections = (self._project_plots, self._project_workspace)
        registered = []
        try:
            for projection in projections:
                self.document.register_project_projection(projection)
                registered.append(projection)
                projection(self.document.project)
        except Exception:
            for projection in reversed(registered):
                self.document.unregister_project_projection(projection)
            raise

    def _project_plots(self, project: api.XrrProject) -> None:
        self.plot_panel.project_project(project)

    def _project_workspace(self, project: api.XrrProject) -> None:
        restore_project(self.workspace_view, project)

    def _project_candidate(self, candidate_id: str) -> None:
        dataset_id = self.document.active_dataset_id
        dataset = next(
            (value for value in self.document.project.datasets if value.dataset_id == dataset_id),
            None,
        )
        if dataset is None or dataset.last_valid_result is None:
            raise RuntimeError("candidate projection requires an active fit result")
        self.plot_panel.set_result(dataset.last_valid_result, candidate_id)

    def _project_preview(self, qz_a_inv: object, model_normalized: object) -> None:
        """Show the searching model without touching committed project state."""
        self.plot_panel.set_preview_curve(qz_a_inv, model_normalized)

    def _plot_structure_edited(self, structure: api.StructureSpec) -> None:
        """Commit a structure hand-edited by dragging on the SLD companion pane.

        The drag emits the whole edited :class:`StructureSpec`; routing it
        through the structure panel's ``set_structure`` means a dragged edit and
        a typed edit take exactly the same validated, refit-triggering path.
        """
        self.structure_panel.set_structure(structure)

    def _announce_dropped_results(self, dataset_ids: tuple[str, ...]) -> None:
        """Say that an edit cleared fit results; a layer or range edit used to do it silently."""
        self.statusBar().showMessage(
            DROPPED_RESULTS_TEMPLATE.format(count=len(dataset_ids)),
            DROPPED_RESULTS_MESSAGE_MS,
        )

    def _discard_preview_when_idle(self, running: bool) -> None:
        if not running:
            self.plot_panel.clear_preview_curve()

    def _plot_range_requested(self, lower: float, upper: float) -> None:
        dataset_id = self.document.active_dataset_id
        if dataset_id is None:
            raise RuntimeError("plot range requires an active dataset")
        self.data_panel.set_fit_range(dataset_id, lower, upper)

    def _plot_point_requested(self, index: int) -> None:
        """Toggle the clicked point: a second click on the same point puts it back."""
        dataset_id = self.document.active_dataset_id
        if dataset_id is None:
            raise RuntimeError("plot point mask requires an active dataset")
        dataset = next(item for item in self.document.project.datasets if item.dataset_id == dataset_id)
        try:
            self.data_panel.set_point_enabled(dataset_id, index, not dataset.fit_mask[index])
        except ValueError as error:
            # 放回一个本身无效的点（强度非正、角度越界）会被服务拒绝；这是读者能看懂的一句，
            # 不是程序错误，所以报在状态栏而不是从槽里抛出去。
            self.statusBar().showMessage(f"该点不能纳入拟合：{messages.readiness_text(str(error))}", ROUTE_MESSAGE_MS)

    def _plot_tab_changed(self, index: int) -> None:
        """换了画布那一页，右栏跟着重算一次该摆哪三段。

        帧① 与帧⑤ 在实现里是同一个流程步，差别只在画布列停在哪一页——不确定度页问的是「这条
        链能不能当证据用」，右栏得换成收敛/后验/自助那三段。步骤没变，所以 ``step_changed``
        那条边一声不响，这一声必须由换页自己发。
        """
        self._capture_workspace()
        apply_step_scope(self)

    def _layout_changed(self, *_args) -> None:
        """Persist the geometry a moved handle produced.

        A drag emits ``splitterMoved`` on every mouse move and every capture
        replaces the project, so persisting inline would push one undo entry per
        pixel crossed.  The window-owned single-shot timer collapses a whole drag
        into the single width it ended on.

        While a fit is running, preview updates repaint the plot at high
        frequency; replacing the project in that window re-projects every panel
        mid-paint, so capture waits until the fit ends.
        """
        if self._operation_is_running():
            return
        if self._capture_scheduled:
            return
        self._capture_scheduled = True
        self._capture_timer.start()

    def _capture_scheduled_layout(self) -> None:
        """Capture the settled widths once the drag's own delivery is finished."""
        self._capture_scheduled = False
        if self._workspace_released:
            return
        self._capture_workspace()

    def showEvent(self, event: object) -> None:
        """Divide the shell's real width the first time there is one to divide."""
        super().showEvent(event)
        if not self._columns_settled:
            self._columns_settled = True
            apply_default_columns(self.workspace_splitter)
            restore_project(self.workspace_view, self.document.project)
            compact = theme.is_compact_shell(self)
            if compact != self._compact_shell:
                self._compact_shell = compact
                sync_compact_shell(self, compact)

    def resizeEvent(self, event: object) -> None:  # noqa: N802 - Qt override
        """Switch between standard 1600×1000 and minimum 1272×693 Studio chrome cleanly."""
        super().resizeEvent(event)
        compact = theme.is_compact_shell(self)
        if compact != self._compact_shell:
            self._compact_shell = compact
            sync_compact_shell(self, compact)

    def _capture_workspace(self) -> None:
        """Record the page and column widths on screen into the project.

        Where the reader is looking is not an edit, so it is applied as a view
        update; only the expert toggle, which picks the fit route, still counts
        as one.
        """
        current = self.document.project
        updated = capture_project(current, self.workspace_view)
        if updated is current:
            return
        try:
            if updated.ui_state.expert_mode == current.ui_state.expert_mode:
                self.document.apply_view(updated)
            else:
                self.document.replace_project(updated)
        except Exception:
            restore_project(self.workspace_view, current)

    def open_onboarding_dialog(self, stage: int = 0):
        """Open XRR Studio's 1010x710 read-only onboarding dialog (`guide1`..`guide4`)."""
        from xrr_fitter.gui.guidance.studio_onboarding import open_studio_onboarding

        return open_studio_onboarding(self, stage=stage)

    def set_guidance_visible(self, visible: bool) -> None:
        """Swap between the guided flow and the three-column workspace.

        Both surfaces read the same document, so switching changes only what is
        on screen.  Frame ② draws no ``appbody`` at all -- only ``cmdbar`` →
        ``wizhead`` → ``wizbody`` → ``statusbar`` -- so the guided step owns the
        full shell and both side columns step aside.  ``.appbody.two``
        (``grid-template-columns:264px 1fr``) is defined in the mockup and never
        applied to anything, so it cannot be read as leaving the rail up; the
        frame's own lead states the requirement outright: 「隐藏停靠面板与高级批量
        选项」.  Keeping the rail also put two competing numberings on one screen,
        the六段管线 beside the header's 第 N 步 / 共 4 步.
        """
        self.central_stack.setCurrentWidget(self.guidance if visible else self.plot_panel)
        self.start_page.refresh()
        self.inspector_column.setVisible(not visible)
        self.nav_column.setVisible(not visible)
        # 层堆叠栏在画布列里是 ``central_stack`` 的兄弟，换页换不掉它：不显式收起，专家结构
        # 编辑器就压在引导抬头上方，而第 2 步自己已经用平实语言把同一个结构列了一遍。
        #
        # 只有收起这一侧写在这里。放回去归 ``apply_step_scope``：专家模式下层堆叠是否在画布
        # 里由走到哪一步说话（帧③ 有、帧① 没有），这里无条件放回就会在结果态把两张图各挤掉
        # 一半——而这正是从引导切回专家最常落到的那一步。
        stack_pane = self.canvas_column.findChild(QWidget, "structurePanelScroll")
        if stack_pane is not None and visible:
            stack_pane.setVisible(False)
        apply_step_scope(self)
        set_command_bar_guided(self, visible)
        action = self.chrome_actions.get("guidanceModeAction")
        if action is not None and action.isChecked() != visible:
            action.setChecked(visible)
        self._refresh_guidance_status()
        # 底栏第一段报的是模式（引导模式 / 项目就绪），换模式就得重投一次；那一段还带着
        # 语义色的圆点，不重投会留着上一模式的颜色。
        self._refresh_operation_state()

    def _refresh_guidance_status(self, *_args) -> None:
        """Say which guided step is open, in the one place a guided user can see.

        Guided mode takes the inspector away, so the status bar is the only surface
        left that can report position at all.  Expert mode has no step to report,
        so the segment hides rather than keeping a number that stopped moving.

        序号与它两边的说明文字分开写：设计稿帧② 这一段是「第 <b>2</b> 步 / 共 4 步」，
        只有序号加粗，所以「第 」与「 步 / 共 4 步」是段里另外两片（见 ``status_bar``）。
        """
        label = self.findChild(QLabel, "guidanceStepStatus")
        tail = self.findChild(QLabel, "guidanceStepTail")
        if label is None or tail is None:
            return
        visible = self.guidance_is_visible()
        status_bar.allow(self, ("statusStepSpan",), allowed=visible)
        if visible:
            names = self.guidance.step_names()
            label.setText(str(names.index(self.guidance.current_step()) + 1))
            tail.setText(f" 步 / 共 {len(names)} 步")
        status_bar.sync(self)

    def guidance_is_visible(self) -> bool:
        return self.central_stack.currentWidget() is self.guidance

    def reset_layout(self) -> None:
        """Return the columns to the widths the design gives them.

        The way back from a drag that went too far.  It runs the same arithmetic
        the first show performs, so "reset" and "as opened" are one arrangement
        rather than two that can drift apart, and the result is captured because
        a reset the next open discards is not a reset.
        """
        apply_default_columns(self.workspace_splitter)
        self._capture_workspace()

    def _refresh_window_title(self, *_args) -> None:
        """Reflect the project name and unsaved state in the window title.

        The title uses Qt's ``[*]`` modification placeholder so each platform
        renders the unsaved marker natively (the close-button dot on macOS, a
        leading asterisk elsewhere) instead of a hand-placed asterisk that the
        window manager would not understand.

        破折号后面写的是这个软件的正式名。``README`` 首行、``docs/user-guide.md`` 与设计稿五帧
        的标题栏（``aSi_multilayer_2024-03 ● — XRR Fitter``）用的都是它——标题栏是这个名字最
        显眼的一处，只有这里写成一句功能描述，读者在任务栏、窗口列表和文档里看到的就是两个
        不同的软件。
        """
        path = self.document.path
        name = path.stem if path is not None else "未命名项目"
        self.setWindowTitle(f"{name}[*] — XRR Fitter")
        self.setWindowModified(self.document.is_dirty)

    def _require_idle(self, operation: str) -> None:
        if self._operation_is_running():
            raise RuntimeError(f"cannot {operation} while an operation is running")

    def new_project(self, *, discard_unsaved: bool = False) -> None:
        self._require_idle("create a project")
        if self.document.is_dirty and not discard_unsaved:
            raise RuntimeError("unsaved project changes require explicit discard")
        with self.autosave.discard_after_replacement():
            self.document.new(_new_gui_project())

    def open_project(
        self,
        path: str | object,
        *,
        discard_unsaved: bool = False,
    ) -> None:
        self._require_idle("open a project")
        if self.document.is_dirty and not discard_unsaved:
            raise RuntimeError("unsaved project changes require explicit discard")
        with self.autosave.discard_after_replacement():
            self.document.open(path)
        self._offer_draft_recovery()

    def maybe_recover_draft(self, path: str | object) -> bool:
        """Open a project and offer to restore any leftover autosave draft."""
        self.document.open(path)
        return self._offer_draft_recovery()

    def _offer_draft_recovery(self) -> bool:
        """Prompt to adopt a leftover draft, or clear it when declined.

        A draft beside the just-opened project means the previous session ended
        without a clean save; adopting it restores that unsaved work as dirty so
        the user can persist it, while declining removes the stale draft.
        """
        if not self.autosave.has_recoverable_draft():
            return False
        if self._confirm_recover_draft():
            self.document.replace_project(self.autosave.recover(), dirty=True)
            return True
        self.autosave.discard_draft()
        return False

    def _confirm_recover_draft(self) -> bool:
        response = QMessageBox.question(
            self,
            "恢复自动保存草稿",
            "检测到上次会话遗留的自动保存草稿。是否恢复其中未保存的更改？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        return response == QMessageBox.StandardButton.Yes

    def save_project(self, path: str | object | None = None):
        self._require_idle("save a project")
        self.document.save(path)
        # A successful save supersedes any draft, so clear it to avoid a false
        # recovery offer on the next open.
        self.autosave.discard_draft()
        return self.document.path

    def start_fit(self) -> bool:
        if self._operation_is_running():
            raise RuntimeError("cannot start fit while an operation is running")
        route = self.fit_route()
        started = self.fit_panel.start_automatic_fit() if self._uses_automatic_fit() else self.fit_panel.start_fit()
        if started:
            self.statusBar().showMessage(f"已开始{route[0]}：{route[1]}", ROUTE_MESSAGE_MS)
        return started

    def cancel_fit(self) -> None:
        self.fit_panel.request_cancel()

    def _request_stop(self, *, force: bool) -> None:
        """Stop every running operation through the card that shows it.

        The cards own the stopping state, so asking their controllers directly
        left the fit card saying 运行中 with a live stop button while it wound down.
        """
        for panel in (self.fit_panel, self.result_panel):
            if panel.controller.is_running:
                (panel.request_force_stop if force else panel.request_cancel)()
        external = self._operation_controller
        if external is not None and external.is_running:
            (external.force_stop if force else external.cancel)()

    def export_results(self, directory: str | object):
        manifest = self.export_workflow.export_results(directory)
        self._refresh_operation_state()
        return manifest

    def export_results_dialog(self) -> object | None:
        manifest = self.export_workflow.export_results_dialog(self)
        self._refresh_operation_state()
        return manifest

    def export_summary_text(self) -> str:
        return self.export_workflow.summary_text

    def fit_is_ready(self) -> bool:
        return self._fit_readiness().ready

    def fit_readiness_text(self) -> str:
        readiness = self._fit_readiness()
        return "已就绪" if readiness.ready else messages.readiness_text(readiness.message)

    def _could_fit_automatically(self) -> bool:
        """The project qualifies for the automatic route, whatever the advanced switch says."""
        project = self.document.project
        return (
            project.fit_config.batch_fit_mode in {None, "independent", "auto-joint"}
            and project.batch_mode == "independent"
            and bool(project.datasets)
            and all(dataset.automation.role is not api.AutomaticRole.MANUAL for dataset in project.datasets)
        )

    def _uses_automatic_fit(self) -> bool:
        project = self.document.project
        if project.fit_config.batch_fit_mode == "auto-joint":
            return True
        return self._could_fit_automatically() and not project.ui_state.expert_mode

    def fit_route(self) -> tuple[str, str]:
        """Name the route 一键拟合 takes right now, with one line on what it does.

        The advanced switch decides the route, so the command has to say which one
        it is; otherwise ticking a checkbox silently swaps how the same button fits.
        """
        return messages.FIT_ROUTES[self.fit_route_key()]

    def fit_route_key(self) -> str:
        """The ``messages.FIT_ROUTES`` key of the route 一键拟合 takes right now."""
        if self._uses_automatic_fit():
            return "automatic"
        return "joint" if self.document.project.batch_mode == "joint" else "manual"

    def fit_batch_choice(self) -> str:
        project = self.document.project
        return visible_batch_mode(
            project.fit_config, automatic=self._uses_automatic_fit(), batch_mode=project.batch_mode
        )

    def fit_route_hint(self) -> str:
        """Say how to reach the automatic route when only the advanced switch blocks it."""
        if self._uses_automatic_fit() or not self._could_fit_automatically():
            return ""
        label = self.parameters_panel.expert_toggle.text()
        return f"取消勾选「{label}」可改走{messages.FIT_ROUTES['automatic'][0]}。"

    def _fit_readiness(self) -> api.FitReadiness:
        if self._operation_is_running():
            return api.FitReadiness(False, "操作进行中")
        try:
            if self._uses_automatic_fit():
                return api.preflight_automatic_fit(self.document.project)
            return api.preflight_fit(self.document.project)
        except (OSError, ValueError) as error:
            return api.FitReadiness(False, str(error))

    def select_active_dataset(self, dataset_id: str | None) -> None:
        self.document.select_active_dataset(dataset_id)

    def new_project_dialog(self, _checked: bool = False) -> None:
        self.project_actions.new_project()

    def open_project_dialog(self, _checked: bool = False) -> None:
        self.project_actions.open_project()

    def save_project_dialog(self, _checked: bool = False) -> None:
        self.project_actions.save_project(save_as=False)

    def save_project_as_dialog(self, _checked: bool = False) -> None:
        self.project_actions.save_project(save_as=True)

    def reload_source_dialog(self, _checked: bool = False) -> None:
        self.project_actions.reload_source()

    def relink_source_dialog(self, _checked: bool = False) -> None:
        self.project_actions.relink_source()

    def source_hash_status(self, dataset_id: str) -> str:
        return self.document.source_status(dataset_id)

    def source_warning_text(self, dataset_id: str) -> str:
        return self.document.source_warning(dataset_id)

    def set_operation_controller(self, controller: object) -> None:
        if self._operation_controller is not None:
            raise RuntimeError("operation controller is already attached")
        controller.running_changed.connect(self._resume_pending_close)
        controller.running_changed.connect(self._refresh_operation_state)
        self._operation_controller = controller
        self._refresh_operation_state()

    def _operation_is_running(self) -> bool:
        return operation_is_running(self)

    def _operation_controllers(self) -> tuple[object, ...]:
        return operation_controllers(self)

    def _operation_running_changed(self, running: bool) -> None:
        self._refresh_operation_state()
        self._resume_pending_close(running)

    def _has_exportable_results(self) -> bool:
        return has_exportable_results(self)

    def _refresh_operation_state(self, *_args) -> None:
        refresh_operation_state(self)
        show_export_unavailable_reason(
            (self.export_button, self._workflow_actions["exportResultsAction"]),
            export_unavailable_reason(self.document.project, running=self._operation_is_running()),
        )

    def _refresh_sampling_footer(self, *_args) -> None:
        refresh_sampling_footer(self)

    def _project_run_summary(self, summary: object) -> None:
        refresh_run_summary(self, summary)

    def _is_user_close(self, event: object) -> bool:
        if self._resume_user_close:
            return True
        if not self.isVisible():
            return False
        spontaneous = event.spontaneous
        return bool(spontaneous())

    def confirm_application_quit(self) -> bool:
        """Answer an application quit (⌘Q, Dock 退出, logout) before Qt closes this window.

        The close events of the quit are programmatic and ask nothing, so both questions
        a user close would ask are asked here. A pending close already has its answer.
        """
        if self._workspace_released or not self.isVisible() or self._close_pending:
            return True
        if self._operation_is_running():
            return dialogs.confirm_stop_for_exit(self)
        return self.project_actions.resolve_unsaved_changes()

    def _accept_idle_close(self, event: object, *, user_close: bool) -> None:
        if user_close and not self.project_actions.resolve_unsaved_changes():
            event.ignore()
            return
        event.accept()
        self._release_workspace()

    def _release_workspace(self) -> None:
        if self._workspace_released:
            return
        self._workspace_released = True
        remove_app_guards(self._app_guards)
        # A clean shutdown must not leave a recovery draft behind; only an
        # uncleanly terminated session (which never reaches here) should.
        self.autosave.stop()
        self.autosave.discard_draft()
        self.document.unregister_project_projection(self._project_plots)
        self.document.unregister_project_projection(self._project_workspace)
        self.plot_panel.release_resources()

    def closeEvent(self, event: object) -> None:
        user_close = self._is_user_close(event)
        self._resume_user_close = False
        if not self._operation_is_running():
            self._accept_idle_close(event, user_close=user_close)
            return
        event.ignore()
        if self._close_pending:
            return
        # 关窗等于按「停止」，跑了很久的拟合不该因为点错红灯就停下，所以先问。程序发起的
        # 关闭（测试收尾、退出时 Qt 的 closeAllWindows）不问，退出那一问由 QuitGuard 先问过。
        if user_close and not dialogs.confirm_stop_for_exit(self):
            return
        self._close_pending = True
        self._close_cancel_timer.start()
        self._request_stop(force=False)

    def _resume_pending_close(self, running: bool) -> None:
        if running or self._operation_is_running() or not self._close_pending:
            return
        self._close_cancel_timer.stop()
        prompt = self._force_close_prompt
        self._force_close_prompt = None
        if prompt is not None:
            prompt.deleteLater()
        self._close_pending = False
        self._resume_user_close = True
        QTimer.singleShot(0, self.close)

    def _force_prompt_finished(self, _result: int) -> None:
        prompt = self._force_close_prompt
        if prompt is None:
            return
        response = prompt.standardButton(prompt.clickedButton())
        self._force_close_prompt = None
        prompt.deleteLater()
        if not self._close_pending:
            return
        if response != QMessageBox.StandardButton.Yes:
            self._close_pending = False
            self._close_cancel_timer.stop()
            return
        self._request_stop(force=True)

    def close_cancel_deadline_reached(self) -> None:
        self._close_cancel_timer.stop()
        if not self._close_pending or self._force_close_prompt is not None:
            return
        if not self._operation_is_running():
            self._resume_pending_close(False)
            return
        prompt = QMessageBox(self)
        prompt.setObjectName("forceClosePrompt")
        prompt.setWindowTitle("拟合仍在运行")
        prompt.setAccessibleName("确认强制结束后台任务")
        prompt.setIcon(QMessageBox.Icon.Warning)
        prompt.setText(
            "后台任务未在 5 秒内停止。强制结束可能丢失尚未写入的检查点，并可能损坏未完成的工作状态。是否继续？"
        )
        prompt.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        prompt.setDefaultButton(QMessageBox.StandardButton.No)
        prompt.setModal(True)
        prompt.finished.connect(self._force_prompt_finished)
        self._force_close_prompt = prompt
        prompt.open()
