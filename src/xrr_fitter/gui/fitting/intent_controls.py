"""GUI controls for the immutable intent of one fit run."""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui.fit_intent import (
    BATCH_FIT_MODE_SPECS,
    STRATEGY_SPECS,
    checkpoint_routes,
    effective_gui_intent,
    intent_impact,
)
from xrr_fitter.gui.fitting.history import FitHistoryDialog
from xrr_fitter.gui.fitting.preflight_summary import install_preflight_summary
from xrr_fitter.gui.project import dialogs
from xrr_fitter.gui.studio_icons import studio_icon
from xrr_fitter.gui.wrapping import wrapping_row


class IntentControls:
    """Own intent selectors and review actions while delegating project changes to the panel."""

    def __init__(self, panel: object, parent: QWidget) -> None:
        self.panel = panel
        self.row = QVBoxLayout()
        selectors = QHBoxLayout()
        self.row.addLayout(selectors)
        self.batch_fit_mode_selector = self._selector(
            "batchFitModeSelector", "本次批量方式", BATCH_FIT_MODE_SPECS, parent
        )
        self.strategy_selector = self._selector("fitStrategySelector", "搜索策略", STRATEGY_SPECS, parent)
        selectors.addWidget(QLabel("批量", parent))
        selectors.addWidget(self.batch_fit_mode_selector, 1)
        selectors.addWidget(QLabel("策略", parent))
        selectors.addWidget(self.strategy_selector, 1)
        self.intent_label = QLabel("", parent)
        self.intent_label.setObjectName("fitIntentSummary")
        self.intent_label.setProperty("mutedText", True)
        self.intent_label.setMinimumWidth(0)
        self.intent_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.row.addWidget(self.intent_label)
        self._build_history_controls(parent)
        self.batch_fit_mode_selector.currentIndexChanged.connect(self._batch_mode_changed)
        self.strategy_selector.currentIndexChanged.connect(self._strategy_changed)

        self.review_actions = QWidget(parent)
        self.review_actions.setObjectName("fitReviewActions")
        review_layout = QHBoxLayout(self.review_actions)
        review_layout.setContentsMargins(0, 0, 0, 0)
        self.review_adjust_button = QPushButton("调整参数", self.review_actions)
        self.review_adjust_button.setObjectName("fitReviewAdjustButton")
        self.review_multistart_button = QPushButton("尝试多个初值", self.review_actions)
        self.review_multistart_button.setObjectName("fitReviewMultistartButton")
        self.review_global_button = QPushButton("扩大搜索", self.review_actions)
        self.review_global_button.setObjectName("fitReviewGlobalButton")
        review_layout.addWidget(self.review_adjust_button)
        review_layout.addWidget(self.review_multistart_button)
        review_layout.addWidget(self.review_global_button)
        self.review_multistart_button.clicked.connect(lambda: self.panel.start_fit(multistart_once=True))
        self.review_actions.hide()
        self.review_adjust_button.clicked.connect(self.adjust_parameters)
        self.review_global_button.clicked.connect(lambda: self.choose_review_strategy("global"))

    def _build_history_controls(self, parent: QWidget) -> None:
        host, row = wrapping_row(parent, name="fitHistoryControls", spacing=4)
        row.addWidget(QLabel("本项目", host))
        self.history_read = QCheckBox("自动查找", host)
        self.history_read.setObjectName("fitHistoryRead")
        self.history_write = QCheckBox("自动留档", host)
        self.history_write.setObjectName("fitHistoryWrite")
        self.history_button = QPushButton(studio_icon("database"), "历史", host)
        self.history_button.setObjectName("manageFitHistoryButton")
        self.history_button.setAccessibleName("管理本机拟合历史")
        self.history_button.clicked.connect(self._open_history)
        for control in (self.history_read, self.history_write):
            row.addWidget(control)
            control.toggled.connect(self._history_changed)
        row.addWidget(self.history_button)
        self.preflight_button = install_preflight_summary(self.panel, host)
        row.addWidget(self.preflight_button)
        self.row.addWidget(host)
        self.panel.document.document_replaced.connect(self._reset_history)
        self.panel.controller.running_changed.connect(self._sync_history_enabled)
        self._reset_history()

    def _reset_history(self) -> None:
        self._configured = api.fit_history_configured()
        with QSignalBlocker(self.history_read), QSignalBlocker(self.history_write):
            self.history_read.setChecked(self._configured)
            self.history_write.setChecked(self._configured)
        self._history_changed()

    def _history_changed(self) -> None:
        self.panel.controller.set_history_options(
            history_read=self.history_read.isChecked(), history_write=self.history_write.isChecked()
        )
        self._sync_history_enabled()

    def _sync_history_enabled(self) -> None:
        enabled = self._configured and not self.panel.controller.is_running
        self.history_read.setEnabled(enabled)
        self.history_write.setEnabled(enabled)
        self.history_button.setEnabled(enabled and (self.history_read.isChecked() or self.history_write.isChecked()))
        unavailable = "未配置 XRR_HISTORY_DIR，本机拟合历史已关闭"
        self.history_read.setToolTip("仅本项目：查找可复用的历史初值" if self._configured else unavailable)
        self.history_write.setToolTip("仅本项目：留档已确认的合格结果" if self._configured else unavailable)
        self.history_button.setToolTip("管理本机拟合历史" if self._configured else unavailable)

    def _open_history(self) -> None:
        dialog = FitHistoryDialog(self.panel)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.open()

    @staticmethod
    def _selector(
        object_name: str,
        accessible_name: str,
        specs: tuple[tuple[str, str, str], ...],
        parent: QWidget,
    ) -> QComboBox:
        selector = QComboBox(parent)
        selector.setObjectName(object_name)
        selector.setAccessibleName(accessible_name)
        selector.setMinimumWidth(0)
        selector.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        for key, label, detail in specs:
            selector.addItem(label, key)
            selector.setItemData(selector.count() - 1, detail, Qt.ItemDataRole.ToolTipRole)
        return selector

    def sync(self) -> None:
        project = self.panel.document.project
        intent = effective_gui_intent(
            project.fit_config,
            automatic=self.panel._route == "automatic",
            batch_mode=project.batch_mode,
        )
        with QSignalBlocker(self.batch_fit_mode_selector), QSignalBlocker(self.strategy_selector):
            self.batch_fit_mode_selector.setCurrentIndex(self.batch_fit_mode_selector.findData(intent.batch_fit_mode))
            self.strategy_selector.setCurrentIndex(self.strategy_selector.findData(intent.strategy))
        mode = self.batch_fit_mode_selector.currentText()
        if project.fit_config.batch_fit_mode is None:
            mode = {
                "independent": "原设置将逐条拟合",
                "auto-joint": "原设置将自动组队",
                "custom-joint": "原设置将按规则联合",
            }[intent.batch_fit_mode]
        text = f"{mode} · {self.strategy_selector.currentText()}"
        self.intent_label.setText(text)
        self.intent_label.setToolTip(text)

    def _batch_mode_changed(self, *_args: object) -> None:
        if not hasattr(self.panel, "batch_fit_mode_selector"):
            return
        self.set_fit_intent(batch_fit_mode=self.batch_fit_mode_selector.currentData())

    def _strategy_changed(self, *_args: object) -> None:
        if not hasattr(self.panel, "strategy_selector"):
            return
        self.set_fit_intent(strategy=self.strategy_selector.currentData())

    def set_fit_intent(self, *, strategy: str | None = None, batch_fit_mode: str | None = None) -> bool:
        current = self.panel.document.project
        if batch_fit_mode == "custom-joint" and len(current.datasets) < 2:
            message = "自定义联合拟合至少需要两个数据集"
            self.panel._show_status(message, kind="warn")
            self.panel.intent_rejected.emit(message)
            self.sync()
            return False
        return self._apply_change(current, strategy, batch_fit_mode)

    def _apply_change(self, current, strategy, batch_fit_mode):
        strategy_field = "automatic_strategy" if self.panel._route == "automatic" else "manual_strategy"
        updates = {
            key: value
            for key, value in {
                strategy_field: strategy,
                "batch_fit_mode": batch_fit_mode,
            }.items()
            if value is not None
        }
        config = replace(current.fit_config, **updates)
        mode = (
            current.batch_mode
            if batch_fit_mode is None
            else ("joint" if batch_fit_mode == "custom-joint" else "independent")
        )
        if config == current.fit_config and mode == current.batch_mode:
            return True
        restart = self.panel.has_resumable_checkpoint()
        if not self.panel._confirm_intent_change("修改拟合意图", current, config):
            self.sync()
            return False
        updated = api.set_fit_config(api.set_batch_mode(current, mode), config)
        self.panel.document.replace_project(updated)
        self.sync()
        self.review_actions.hide()
        if restart:
            self.start_current_route()
        return True

    def confirm_change(self, change: str, current: api.XrrProject, config: api.FitConfig) -> bool:
        details = intent_impact(current)
        if not details:
            return True
        impact = "\n".join(details)
        if not self.panel.has_resumable_checkpoint():
            return dialogs.confirm_dropping_results(self.panel, change, len(details), impact=impact)
        choice = self.ask_checkpoint(f"按新设置重跑将清除下列结果和检查点：\n{impact}")
        if choice == "resume":
            self.sync()
            self._resume_original_route(current)
        return choice == "rerun"

    def _resume_original_route(self, project):
        routes = checkpoint_routes(project)
        if len(routes) > 1:
            self.panel._show_status("检查点来自不同的拟合入口，无法一起继续。", kind="warn")
            return
        if not routes:
            self.start_current_route()
        elif True in routes:
            self.panel.start_automatic_fit()
        else:
            self.panel.start_fit()

    def start_current_route(self):
        if self.panel._route == "automatic":
            return self.panel.start_automatic_fit()
        return self.panel.start_fit()

    def _ask(self, title, details, choices):
        box = QMessageBox(self.panel)
        box.setWindowTitle(title)
        box.setText(details)
        box.setIcon(QMessageBox.Icon.Warning)
        actions = {box.addButton(label, QMessageBox.ButtonRole.ActionRole): key for key, label in choices}
        cancel = box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.setEscapeButton(cancel)
        box.exec()
        choice = actions.get(box.clickedButton(), "cancel")
        box.deleteLater()
        return choice

    def ask_checkpoint(self, details):
        return self._ask("已有可恢复的检查点", details, (("resume", "继续原任务"), ("rerun", "按新设置重跑")))

    def ask_bounds(self):
        return self._ask(
            "扩大搜索",
            "是否只撤销当前测点的临时窄窗？手动设置的原边界保持不变。",
            (("restore", "撤销临时窄窗"), ("keep", "保留窄窗")),
        )

    def has_bounds(self):
        panel = getattr(self.panel.window(), "parameters_panel", None)
        return panel is not None and panel.has_temporary_bounds()

    def restore_bounds(self):
        return self.panel.window().parameters_panel.restore_temporary_bounds()

    def adjust_parameters(self):
        window = self.panel.window()
        if hasattr(window, "parameters_panel"):
            window.parameters_panel.tabs.setCurrentIndex(0)
            window.structure_panel.editor.canvas_view_changed.emit("parameters")
            window.parameters_panel.parameter_table.setFocus()
        self.panel._show_status("请调整参数后重新运行", kind="warn")

    def show_failure_actions(self) -> None:
        project = self.panel.document.project
        intent = effective_gui_intent(
            project.fit_config,
            automatic=self.panel._route == "automatic",
            batch_mode=project.batch_mode,
        )
        self.review_actions.setVisible(intent.strategy == "local" and self.panel._route != "automatic")

    def choose_review_strategy(self, strategy: str) -> None:
        if strategy == "global" and self.has_bounds():
            choice = self.ask_bounds()
            if choice == "cancel" or (choice == "restore" and not self.restore_bounds()):
                return
        if self.set_fit_intent(strategy=strategy):
            self.panel._show_status(
                "已选择智能分级，请重新运行" if strategy == "smart" else "已选择深度全局，请重新运行",
                kind="warn",
            )
