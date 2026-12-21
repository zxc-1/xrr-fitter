"""Compare the inputs of an explicit preview with the request about to run.

Project edits create immutable revisions. Keep the reviewed revision, but never
compare the entire project: selection, layout and result arrays are not inputs.
Only the public preflight can establish that the imported digests still match
the files on disk, including after the confirmation dialog's nested event loop.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from itertools import zip_longest

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QPlainTextEdit

import xrr_fitter.api as api
from xrr_fitter.gui.dialog_template import StyledDialog, widget_available_geometry
from xrr_fitter.gui.fit_intent import api_intent_kwargs
from xrr_fitter.gui.parameters.constraint_text import expression_text, reference_label

RUNNABLE = {api.AutomaticStatus.PENDING, api.AutomaticStatus.REFINING, api.AutomaticStatus.REVIEW}


@dataclass(frozen=True, eq=False)
class FitRequest:
    project: api.XrrProject
    automatic: bool
    batch_id: str | None = None
    multistart_once: bool = False

    def __post_init__(self):
        # Resolve the same default for the reviewed snapshot and the worker.
        restart = self.project.refinement_restart
        if self.automatic and self.batch_id is None and restart is not None and restart.automatic:
            object.__setattr__(self, "batch_id", restart.import_batch_id)

    @property
    def members(self) -> tuple[str, ...]:
        if not self.automatic:
            return tuple(row.dataset_id for row in self.project.datasets)
        return tuple(
            row.dataset_id
            for row in self.project.datasets
            if row.automation.role is not api.AutomaticRole.MANUAL
            and row.automation.status in RUNNABLE
            and (self.batch_id is None or row.automation.import_batch_id == self.batch_id)
        )

    def _intent(self):
        return api_intent_kwargs(self.project.fit_config, automatic=self.automatic, batch_mode=self.project.batch_mode)

    def worker_kwargs(self):
        kwargs = self._intent()
        if self.multistart_once:
            kwargs["multistart_once"] = True
        return kwargs

    def check(self, *, detailed: bool = False) -> api.FitReadiness:
        kwargs = self._intent()
        # As in the summary, request legacy details without persisting an
        # override or changing the settings frozen into a checkpoint.
        frozen = self.project.refinement_restart is not None or any(
            row.checkpoint is not None for row in self.project.datasets
        )
        if detailed and not frozen:
            kwargs.setdefault("strategy", self.project.fit_config.effective_strategy(self.automatic))
        if self.automatic:
            return api.preflight_automatic_fit(self.project, self.batch_id, **kwargs)
        return api.preflight_fit(self.project, **kwargs)

    def scope(self) -> str:
        route = "自动拟合" if self.automatic else "手动拟合"
        scope = f"本批 {self.batch_id}" if self.batch_id is not None else "全部可运行文件"
        return f"{route} · {scope}（{'、'.join(self.members) or '无'}）"


def _setting_text(setting):
    if setting is None:
        return "默认设置"
    sources = {None: "来源未记录", "default": "默认", "user": "手填", "result": "结果"}
    freedom = {"free": "自由", "fixed": "固定", "range_only": "仅范围"}
    return (
        f"初值 {setting.initial}（{sources[setting.initial_source]}），"
        f"范围 [{setting.lower}, {setting.upper}]，{freedom[setting.freedom]}"
    )


def _parameter_changes(before, after):
    old = {setting.name: setting for setting in before.parameter_settings}
    new = {setting.name: setting for setting in after.parameter_settings}
    for name in sorted(old.keys() | new.keys()):
        if old.get(name) != new.get(name):
            yield f"参数 {name}：{_setting_text(old.get(name))} → {_setting_text(new.get(name))}"


def _mask_changes(before, after):
    if before == after:
        return
    yield f"拟合范围：选中 {sum(before)}/{len(before)} → {sum(after)}/{len(after)} 点"
    # Compare row identity even when the extrema and selected count are equal.
    changes = {True: [], False: []}
    for index, (old, new) in enumerate(zip_longest(before, after, fillvalue=False), 1):
        if old != new:
            changes[new].append(str(index))
    for selected, rows in changes.items():
        if rows:
            action = "纳入" if selected else "排除"
            extra = f" 等 {len(rows)} 点" if len(rows) > 12 else ""
            yield f"{action}行号：{'、'.join(rows[:12])}{extra}"


def _dataset_changes(before, after, automatic):
    if before.source_sha256 != after.source_sha256:
        yield f"源文件内容（SHA-256）：{before.source_sha256[:12]} → {after.source_sha256[:12]}"
    if before.fit_range_two_theta_deg != after.fit_range_two_theta_deg:
        yield f"拟合范围（2θ，度）：{before.fit_range_two_theta_deg} → {after.fit_range_two_theta_deg}"
    yield from _mask_changes(before.fit_mask, after.fit_mask)
    yield from _parameter_changes(before, after)
    inputs = {
        "parameter_priors": "参数先验",
        "scale_prior": "尺度先验",
        "structure": "结构参数",
        "beam": "光束参数",
        "instrument": "仪器参数",
        "column_mapping": "文件列映射",
        "angle_convention": "角度约定",
        "import_angle_offset_deg": "角度偏移",
    }
    if automatic:
        inputs["automation"] = "自动分组设置"
    for key, label in inputs.items():
        if getattr(before, key) != getattr(after, key):
            yield f"{label}已变更"


def _sharing(rules):
    return "；".join(f"{rule.sharing_key}：{'、'.join(map(reference_label, rule.members))}" for rule in rules) or "无"


def _constraints(rules):
    return "；".join(f"{reference_label(rule.target)} = {expression_text(rule.expression)}" for rule in rules) or "无"


def _project_changes(old, new):
    if old.batch_mode != new.batch_mode:
        yield f"批量模式：{old.batch_mode} → {new.batch_mode}"
    if old.sharing_rules != new.sharing_rules:
        yield f"共享规则：{_sharing(old.sharing_rules)} → {_sharing(new.sharing_rules)}"
    if old.constraint_rules != new.constraint_rules:
        yield f"约束规则：{_constraints(old.constraint_rules)} → {_constraints(new.constraint_rules)}"
    for field in fields(old.fit_config):
        before, after = getattr(old.fit_config, field.name), getattr(new.fit_config, field.name)
        if before != after:
            yield f"拟合设置 {field.name}：{before} → {after}"


def _changes(before: FitRequest, after: FitRequest):
    if (before.automatic, before.batch_id, before.members) != (after.automatic, after.batch_id, after.members):
        yield f"范围：{before.scope()} → {after.scope()}"
    if after.multistart_once:
        yield "本次额外尝试多个初值"
    if after.automatic and before.project.measurement_preset != after.project.measurement_preset:
        yield "测量预设已变更"
    yield from _project_changes(before.project, after.project)
    old = {row.dataset_id: row for row in before.project.datasets}
    common = set(before.members).intersection(after.members)
    for row in after.project.datasets:
        if row.dataset_id in common:
            for change in _dataset_changes(old[row.dataset_id], row, after.automatic):
                yield f"{row.dataset_id} · {change}"


def _confirm(panel, changes, summary):
    dialog = StyledDialog("拟合预检已变化", "请核对以下变更，是否按当前设置启动？", parent=panel, flat_body=True)
    dialog.setObjectName("fitPreflightChangeDialog")
    body = QPlainTextEdit(dialog)
    body.setObjectName("fitPreflightChangeBody")
    body.setAccessibleName("上次预检与本次启动的差异")
    body.setReadOnly(True)
    body.setPlainText("\n".join((*changes, "", "本次预检", summary)))
    dialog.body_layout.addWidget(body)
    accept = dialog.button_box.button(QDialogButtonBox.StandardButton.Ok)
    accept.setText("按当前设置启动")
    accept.setAutoDefault(False)
    cancel = dialog.button_box.button(QDialogButtonBox.StandardButton.Cancel)
    cancel.setDefault(True)
    cancel.setFocus()
    screen = widget_available_geometry(dialog)
    dialog.resize(min(800, int(screen.width() * 0.9)), min(620, int(screen.height() * 0.9)))
    try:
        return dialog.exec() == QDialog.DialogCode.Accepted
    finally:
        dialog.deleteLater()


class PreflightGuard:
    """Keep only the latest explicit review, never a background readiness refresh."""

    def __init__(self, panel):
        self.panel = panel
        self.baseline: FitRequest | None = None
        button = panel.intent_controls.preflight_button
        # The existing clicked handler opens the summary using the panel's
        # readiness. Refresh before it opens, but only commit a completed click.
        button.pressed.connect(self._refresh_preview)
        button.clicked.connect(self._remember)
        panel.document.document_replaced.connect(self._reset)
        panel.controller.running_changed.connect(self._running_changed)

    def _reset(self):
        self.baseline = None

    def _running_changed(self, running):
        self.panel.intent_controls.preflight_button.setEnabled(not running)
        if running:
            self._reset()

    def _preview_request(self):
        automatic = self.panel._route == "automatic"
        batch = self.panel._automatic_batch_id if automatic else None
        return FitRequest(self.panel.document.project, automatic, batch)

    def _refresh_preview(self):
        request = self._preview_request()
        self._check(request, detailed=True)

    def _remember(self):
        self.baseline = self._preview_request()

    def _check(self, request, *, detailed=False):
        readiness = request.check(detailed=detailed)
        if request.automatic:
            self.panel._automatic_batch_id = request.batch_id
            self.panel._automatic_readiness = readiness
        else:
            self.panel._readiness = readiness
        self.panel._show_readiness(readiness)
        self.panel._refresh_controls()
        return readiness

    def approve(self, request: FitRequest) -> bool:
        changes = tuple(_changes(self.baseline, request)) if self.baseline is not None else ()
        readiness = self._check(request, detailed=bool(changes))
        if not readiness.ready or not changes:
            return readiness.ready
        summary = readiness.message if readiness.message != "ready" else "继续原检查点，沿用保存的搜索配置和分组。"
        if not _confirm(self.panel, changes, summary):
            return False
        if self.panel.document.project is not request.project:
            self.panel._show_status("确认期间项目已变更，请重新预检。", kind="warn")
            return False
        return self._check(request).ready
