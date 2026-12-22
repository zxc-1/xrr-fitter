"""Candidate-owned uncertainty, classification, and warning projection.

The project stores all scientific values in their domain units.  This module
only formats copies for display: physical length evidence is shown in nm,
MCMC diagnostics retain an explicit unavailable state, and every warning keeps
the candidate identity that owns it.  No NumPy operation is needed at the GUI
boundary because reports already expose immutable iterable arrays.

The four evidence pages are drawn from those same reports, but Matplotlib and
NumPy are confined to ``gui.plots`` by the dependency gate, so this module hosts
a finished ``UncertaintyPages`` widget rather than plotting anything itself.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from math import isfinite

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLayout,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

import xrr_fitter.api as api
from xrr_fitter.gui import theme
from xrr_fitter.gui.dialog_template import studio_info_banner
from xrr_fitter.gui.noise import candidate_mode_lines
from xrr_fitter.gui.plots.parameter_labels import label_map, short_label
from xrr_fitter.gui.plots.posterior import UncertaintyPages
from xrr_fitter.gui.results.convergence import (
    EFFECTIVE_SAMPLE_FLOOR,
    SPLIT_RHAT_LIMIT,
    _finite_values,
    unmixed_chain_reason,
)
from xrr_fitter.gui.results.inference_text import (
    bootstrap_metadata,
    correlation_unavailable_reason,
    covariance_metadata,
    interval_metadata,
    residual_diagnostic_lines,
)

CLASSIFICATION_LABELS = {
    "bootstrap_failure_rate": "Bootstrap 失败率超过阈值",
    "boundary_hit": "参数触及边界",
    "distinct_equivalent_clusters": "存在相互分离的近等价候选簇",
    "gauss_hermite_unconverged": "Gauss-Hermite 积分未收敛",
    "insufficient_cluster_support": "最佳聚类支持不足",
    "insufficient_fringe_sampling": "条纹采样不足，厚度需复核",
    "invalid_candidate_evidence": "候选证据无效",
    "missing_candidate_clusters": "缺少候选聚类证据",
    "nevot_croce_applicability_exceeded": "Nevot-Croce 适用范围超限",
    "no_active_candidates": "无活动候选",
    "primary_profile_open": "主要参数 profile 区间双侧开放",
    "profile_interval_open": "profile 区间未闭合",
    "profiles_skipped": "已跳过似然剖面（快速预览）",
    "profile_path_merge_failed": "profile 路径合并失败",
    "strong_correlation": "参数强相关",
    "systematic_residual": "检出系统性残差",
    "residual_autocorrelation": "检出残差自相关",
    "two_seed_cluster_support": "最佳聚类仅有两个种子支持",
    "covariance_unavailable": "协方差不可用",
    "residual_diagnostics_not_executed": "残差诊断未执行",
}

# ``FitResult.from_incomplete_search`` 拼的那句证据是英文句子而不是码，前缀固定，阶段列在后面。
INCOMPLETE_SEARCH_PREFIX = "incomplete search: skipped stages "
# 阻断置信度的物理诊断以「前缀:诊断码」报出，诊断码按下面的诊断表翻译。
PHYSICAL_DIAGNOSTIC_PREFIX = "physical_diagnostic:"

DIAGNOSTIC_LABELS = {
    "gaussian_residual_excess": "标准化残差整体超出高斯测量误差范围",
    "gauss_hermite_unconverged": "Gauss-Hermite 积分未收敛",
    "ideal_reflectivity_above_one": "理想反射率超过 1",
    "nevot_croce_applicability_exceeded": "Nevot-Croce 适用范围超限",
    "surface_thin_layer_residual": "疑似表面薄层残差",
    "suspected_diffuse_background": "疑似漫散射背景",
    "suspected_unmodeled_footprint": "疑似未建模的足迹效应",
}

LENGTH_SUFFIXES = (
    "thickness_a",
    "period_a",
    "roughness_a",
    "microslab_max_a",
)

DISPLAY_UNITS = (
    ("_deg", "°"),
    ("absolute_sigma_a_inv", "Å⁻¹"),
    ("sld_real_a2", "Å⁻²"),
    ("sld_imag_a2", "Å⁻²"),
    ("linear_background_per_a_inv", "Å"),
)

# An empty text view reports a fixed 192px height whatever it holds, and the
# evidence starts out as a single placeholder line.  The floor keeps a short
# report from collapsing into an unreadable sliver; past the ceiling the view
# scrolls rather than pushing the rest of the dock out.
EVIDENCE_LINE_FLOOR = 3
EVIDENCE_LINE_CEILING = 12

# 设计稿在相关矩阵旁给强相关配的判读。证据清单已经报了是哪一对、系数多少；缺的是这
# 个数对读数方式的要求——纠缠的两个参数各自的 ±1σ 偏窄，要换 Profile 似然去读。措辞
# 不点名具体参数，因为一次拟合可能有多对强相关，而这条要求对每一对都一样。
CORRELATION_CALLOUT_TEXT = (
    "⚠ <b>存在强相关参数：</b>纠缠的参数难以同时唯一确定，单看 ±1σ 会低估真实不确定度，需结合参数剖面判读。"
)


def _joined(values: object) -> str:
    return "、".join(str(value) for value in values)


def _joined_or(values: object, default: str) -> str:
    return _joined(values) or default


def _display_value(name: str, value: float) -> float:
    return value / 10.0 if name.endswith(LENGTH_SUFFIXES) else value


def _display_unit(name: str) -> str:
    """The unit a value is shown in; empty for a ratio such as a density scale."""
    if name.endswith(LENGTH_SUFFIXES):
        return "nm"
    for suffix, unit in DISPLAY_UNITS:
        if name.endswith(suffix):
            return unit
    return ""


def _with_unit(text: str, name: str) -> str:
    unit = _display_unit(name)
    return f"{text} {unit}" if unit else text


def _interval_text(interval: object) -> str:
    name, lower, upper = interval
    low = _display_value(name, float(lower))
    high = _display_value(name, float(upper))
    return _with_unit(f"{name} [{low:g}, {high:g}]", name)


def _roughness_axis(report, name):
    if report.parameter_members is None:
        return name.endswith(".roughness_a")
    if name not in report.correlation_names:
        return False
    members = report.parameter_members[report.correlation_names.index(name)]
    return bool(members) and all(ref.parameter_name.endswith(".roughness_a") for ref in members)


def _support_text(report, profile):
    bounds = profile.support_interval
    if bounds is None:
        return "连续支撑范围不可用"
    text = f"连续支撑范围 {bounds[0]:.6g}–{bounds[1]:.6g}"
    if bounds[0] == 0.0 and bounds[1] > 0.0 and _roughness_axis(report, profile.name):
        text += "，数据无法排除零粗糙度，也支持非零值"
    return text


def _profile_text(report, profile: object) -> str:
    lower = "闭合" if profile.lower_closed else "开放"
    upper = "闭合" if profile.upper_closed else "开放"
    return f"{profile.name}（下侧{lower}，上侧{upper}，{_support_text(report, profile)}，{interval_metadata(profile)}）"


def _correlation_text(report: object, definitions: Iterable[object]) -> str:
    """强相关那一行，名字与同屏相关矩阵的刻度取自同一套短名。

    两处讲的是同一件事：读者拿着这一行里的一对参数去矩阵上找那一格。一边写机器路径、另一边
    写 ``d·ox``，中间就多了一次翻译，而它恰好发生在读者最需要相信「说的是同一对」的时候。
    """
    reason = correlation_unavailable_reason(report)
    if reason is not None:
        return f"不可用：{reason}"
    labels = label_map(definitions)
    pairs = (
        f"{labels.get(left, short_label(left))}/{labels.get(right, short_label(right))}={value:.3g}"
        for left, right, value in report.strong_correlations
    )
    return _joined(pairs) or "无强相关"


def _report_lines(report: object, definitions: Iterable[object] = ()) -> list[str]:
    boundaries = _joined_or(report.boundary_hits, "无")
    correlations = _correlation_text(report, definitions)
    profiles = _joined(_profile_text(report, profile) for profile in report.profiles)
    intervals = _joined(_interval_text(item) for item in report.bootstrap_intervals)
    # 次数来自 sampling evidence 的实际尝试数；没有证据就是未执行，不是旧格式缺字段。
    resamples = report.bootstrap_sample_count if report.bootstrap_performed else "未执行"
    lines = [
        *covariance_metadata(report),
        f"Bootstrap 重采样次数：{resamples}",
        *bootstrap_metadata(report),
        f"边界命中（可疑）：{boundaries}",
        f"先验冲突（信息）：{_joined_or(report.prior_conflicts, '无')}",
        f"强相关：{correlations}",
        f"profile 区间：{profiles or '不可用'}",
        f"bootstrap 区间：{intervals or '不可用'}",
        *residual_diagnostic_lines(report),
    ]
    return lines


def _metric_extreme(
    values: object,
    choose: Callable[[tuple[float, ...]], float],
) -> str:
    finite = _finite_values(values)
    return "不可用" if finite is None else f"{choose(finite):g}"


def _acceptance_text(values: object) -> str:
    finite = _finite_values(values)
    if finite is None:
        return "不可用"
    return f"{min(finite):g}–{max(finite):g}"


def _linear_quantile(values: tuple[float, ...], probability: float) -> float:
    position = (len(values) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    fraction = position - lower
    return values[lower] + fraction * (values[upper] - values[lower])


def _sample_row(row: object, width: int) -> tuple[float, ...] | None:
    try:
        converted = tuple(float(value) for value in row)
    except (TypeError, ValueError, OverflowError):
        return None
    if len(converted) != width or not all(isfinite(value) for value in converted):
        return None
    return converted


def _sample_columns(report: object) -> tuple[tuple[float, ...], ...] | None:
    names = tuple(report.parameter_names)
    rows = tuple(_sample_row(row, len(names)) for row in report.samples_physical)
    if not names or not rows or any(row is None for row in rows):
        return None
    return tuple(tuple(row[index] for row in rows) for index in range(len(names)))


def _quantile_lines(report: object) -> list[str]:
    columns = _sample_columns(report)
    if columns is None:
        return ["后验分位数：不可用"]
    reason = unmixed_chain_reason(report)
    # 专家散文照旧列出数值（排查一条坏链时要看各 walker 停在哪），但抬头先说它们不是分位。
    lines = [
        "后验分位数（P16 / P50 / P84）："
        if reason is None
        else f"后验分位数（P16 / P50 / P84）不可信：{reason}，以下数值仅供诊断，不是后验分位："
    ]
    for name, column in zip(report.parameter_names, columns, strict=True):
        ordered = tuple(sorted(column))
        quantiles = (_linear_quantile(ordered, value) for value in (0.16, 0.5, 0.84))
        values = " / ".join(f"{_display_value(name, value):g}" for value in quantiles)
        lines.append(_with_unit(f"{name}：{values}", name))
    return lines


def _mcmc_lines(report: object, candidate_id: str) -> list[str]:
    mcmc = report.mcmc
    if mcmc is None:
        return []
    owner = mcmc.candidate_id
    if owner is None:
        return [f"存在未归属的 MCMC 证据；不能将其作为当前候选 {candidate_id} 的证据"]
    if owner != candidate_id:
        return [f"当前候选 {candidate_id} 暂无 MCMC 证据；现有证据属于 {owner}"]
    lines = [
        "MCMC：目标函数伪后验",
        f"接受率范围：{_acceptance_text(mcmc.acceptance_fraction)}",
        f"最大 split-Rhat：{_metric_extreme(mcmc.split_rhat, max)}",
        f"最小 ESS：{_metric_extreme(mcmc.effective_sample_size, min)}",
        f"MCMC 边界命中（可疑）：{_joined_or(mcmc.boundary_hits, '无')}",
        f"MCMC 先验冲突（信息）：{_joined_or(mcmc.prior_conflicts, '无')}",
    ]
    lines.extend(_quantile_lines(mcmc))
    lines.extend(f"MCMC 警告：{warning}" for warning in mcmc.warnings)
    return lines


def sampling_readings(result: object, candidate_id: str | None) -> tuple[str, str, str]:
    """底栏采样那一段的两个读数与它们的颜色：``(split-R̂, ESS, kind)``。

    设计稿帧⑤ 写作「split-R̂ <b style="color:var(--ok)">1.008</b> · ESS <b>1,240</b>」。报的
    是全部参数里最坏的那一个——收敛这件事没有平均可言，一个参数没收敛，整条链就不能当收敛
    用，所以 R̂ 取最大、ESS 取最小，与右栏证据那两行同一个口径。

    证据的归属照 ``_mcmc_lines`` 的规矩：别的候选解的 MCMC 不是这条候选解的证据，宁可整段
    空着（调用方会把段藏起来）也不借来一个读数。
    """
    report = None if result is None else result.uncertainty
    mcmc = None if report is None else report.mcmc
    if mcmc is None or candidate_id is None or mcmc.candidate_id != candidate_id:
        return "", "", ""
    rhats = _finite_values(mcmc.split_rhat)
    sizes = _finite_values(mcmc.effective_sample_size)
    if rhats is None or sizes is None:
        return "", "", ""
    worst_rhat = max(rhats)
    worst_size = min(sizes)
    converged = worst_rhat < SPLIT_RHAT_LIMIT and worst_size >= EFFECTIVE_SAMPLE_FLOOR
    # 千位分隔照设计稿的「1,240」；R̂ 固定三位小数，免得 1.008 与 1.01 在同一段里跳宽。
    return f"{worst_rhat:.3f}", f"{round(worst_size):,}", "ok" if converged else "warn"


def classification_label(code: str) -> str:
    """一条分类证据的中文；没登记的码原样返回，好拿去日志里对。"""
    if code.startswith(INCOMPLETE_SEARCH_PREFIX):
        stages = code.removeprefix(INCOMPLETE_SEARCH_PREFIX).split(", ")
        return f"搜索未完成：跳过了阶段 {'、'.join(stages)}"
    if code.startswith(PHYSICAL_DIAGNOSTIC_PREFIX):
        diagnostic = code.removeprefix(PHYSICAL_DIAGNOSTIC_PREFIX)
        return f"物理诊断：{DIAGNOSTIC_LABELS.get(diagnostic, diagnostic)}"
    return CLASSIFICATION_LABELS.get(code, code)


def _classification_lines(result: object) -> list[str]:
    return [f"分类证据：{classification_label(code)}（{code}）" for code in result.classification_evidence]


def classification_summary(result: object) -> str:
    """Condense the confidence reasons into one hover-sized line.

    The confidence badge sits far from the evidence panel, so a user reading a
    red "不可信" badge has to hunt downward for the cause. Surfacing the same
    reasons as a badge tooltip answers "why" exactly where the question is asked.
    Returns an empty string when no reasons exist, so the caller can fall back to
    the bare classification name rather than assert a meaning the data lacks.

    「可用但相关」是分类器的兜底档：贴边、区间未闭合、协方差不可用都落在这一档。强相关不在原因
    里时先说破，否则判定写着「相关」，紧挨着的徽章写着「无强相关」或「相关不可用」，读者只能认定
    其中一处说错了。
    """
    codes = tuple(result.classification_evidence)
    reasons = "；".join(classification_label(code) for code in codes)
    if result.confidence == api.ConfidenceClass.CORRELATED and reasons and "strong_correlation" not in codes:
        return f"原因（非强相关）：{reasons}"
    return reasons


def _diagnostic_text(diagnostic: object) -> str:
    code = diagnostic.code
    message = diagnostic.message
    label = DIAGNOSTIC_LABELS.get(code)
    if label is None:
        return f"{code}: {message}"
    return f"{label}（{code}: {message}）"


def _owned_warning(owner: str | None, text: str) -> str:
    return text if owner is None else f"{owner}: {text}"


def _warning_lines(result: object) -> tuple[str, ...]:
    lines = list(result.warning_messages)
    for candidate in result.candidates:
        lines.extend(
            _owned_warning(candidate.candidate_id, _diagnostic_text(diagnostic)) for diagnostic in candidate.diagnostics
        )
    report = result.uncertainty
    if report is None:
        return tuple(lines)
    lines.extend(_owned_warning(report.candidate_id, _diagnostic_text(diagnostic)) for diagnostic in report.diagnostics)
    if report.mcmc is not None:
        lines.extend(_owned_warning(report.mcmc.candidate_id, f"MCMC: {warning}") for warning in report.mcmc.warnings)
    return tuple(dict.fromkeys(lines))


def _evidence_lines(result: object, candidate_id: str | None) -> list[str]:
    lines = ["可信度仅针对当前结构模型", *_classification_lines(result)]
    if candidate_id is None:
        return [*lines, "尚未选择候选解"]
    candidate = next((value for value in result.candidates if value.candidate_id == candidate_id), None)
    if candidate is not None:
        lines.extend(candidate_mode_lines(candidate))
    report = result.uncertainty
    if report is None:
        return [*lines, f"当前候选 {candidate_id} 暂无不确定度证据"]
    owner = report.candidate_id
    if owner is None:
        return [*lines, f"存在未归属的不确定度证据；不能将其作为当前候选 {candidate_id} 的证据"]
    if owner != candidate_id:
        return [
            *lines,
            f"当前候选 {candidate_id} 暂无不确定度证据",
            f"现有证据属于 {owner}",
        ]
    lines.extend([f"不确定度证据候选：{owner}", *_report_lines(report, getattr(result, "parameter_definitions", ()))])
    lines.extend(_mcmc_lines(report, candidate_id))
    return lines


def _has_owned_strong_correlation(result: object, candidate_id: str | None) -> bool:
    """Whether the inspected candidate itself reported a strong correlation.

    The ownership test is the same one the evidence lines apply: a report from
    another candidate is not evidence about this one, so a caution drawn from it
    would be describing a fit the user is not looking at.
    """
    if candidate_id is None:
        return False
    report = result.uncertainty
    if report is None or report.candidate_id != candidate_id:
        return False
    return correlation_unavailable_reason(report) is None and bool(report.strong_correlations)


def _spin(
    object_name: str,
    accessible_name: str,
    minimum: int,
    maximum: int,
) -> QSpinBox:
    widget = QSpinBox()
    widget.setObjectName(object_name)
    widget.setAccessibleName(accessible_name)
    widget.setRange(minimum, maximum)
    widget.setMinimumHeight(36)
    return widget


def _build_mcmc_kpi_strip(parent: QWidget) -> tuple[QFrame, QLabel, QLabel, QLabel]:
    strip = QFrame(parent)
    strip.setObjectName("mcmcSummaryStrip")
    strip.setProperty("substrateStackCard", "true")
    strip.setFixedHeight(88)
    row = QHBoxLayout(strip)
    row.setContentsMargins(18, 14, 18, 14)
    row.setSpacing(18)
    values: list[QLabel] = []
    for idx, caption in enumerate(("自由参数", "最少 walkers", "当前候选")):
        if idx > 0:
            sep = QFrame(strip)
            sep.setObjectName("studioDialogHeaderDivider")
            sep.setFixedSize(1, 50)
            row.addWidget(sep, 0, Qt.AlignmentFlag.AlignVCenter)
        col = QVBoxLayout()
        col.setSpacing(4)
        cap = QLabel(caption, strip)
        cap.setProperty("mutedText", True)
        val = QLabel("—", strip)
        val_font = val.font()
        val_font.setPixelSize(21)
        val_font.setWeight(val_font.Weight.DemiBold)
        val.setFont(val_font)
        col.addWidget(cap)
        col.addWidget(val)
        row.addLayout(col, 1)
        values.append(val)
    return strip, values[0], values[1], values[2]


class McmcControls(QGroupBox):
    """Own MCMC input widgets and their operation-state projection."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("", parent)
        self._configured_candidate_id: str | None = None
        self._free_count = 0
        self.setObjectName("expertMcmcGroup")
        self.setProperty("flatExportGroup", "true")
        self._kpi_strip, self._kpi_free, self._kpi_min_w, self._kpi_cand = _build_mcmc_kpi_strip(self)
        self.walkers = _spin("mcmcWalkers", "MCMC walkers 数", 2, 100000)
        self.walkers.setSingleStep(2)
        self.burn_in = _spin("mcmcBurnIn", "MCMC burn-in 步数", 0, 10000000)
        self.production = _spin(
            "mcmcProduction",
            "MCMC production 步数",
            1,
            10000000,
        )
        self.thin = _spin("mcmcThin", "MCMC thinning 间隔", 1, 1000000)
        self.walkers_hint = QLabel("")
        self.walkers_hint.setObjectName("mcmcWalkersHint")
        self.walkers_hint.setWordWrap(True)
        self._walkers_banner, _ = studio_info_banner(kind="info", label=self.walkers_hint, parent=self)
        self.recommend_button = QPushButton("推荐配置")
        self.recommend_button.setObjectName("mcmcRecommendButton")
        self.recommend_button.setToolTip("根据当前候选的自由参数数量填入推荐采样参数")
        self.recommend_button.clicked.connect(self.apply_recommended)
        self.run_button = QPushButton("运行 MCMC")
        self.run_button.setObjectName("mcmcButton")
        self.run_button.setProperty("primary", True)
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setObjectName("cancelMcmcButton")
        self.force_button = QPushButton("强制停止")
        self.force_button.setObjectName("forceStopMcmcButton")
        self._configuration_widgets = [
            self._kpi_strip,
            self.walkers,
            self.burn_in,
            self.production,
            self.thin,
            self.recommend_button,
            self.run_button,
            self._walkers_banner,
        ]
        buttons = QHBoxLayout()
        buttons.addWidget(self.recommend_button)
        buttons.addStretch(1)
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.force_button)
        buttons.addWidget(self.run_button)
        form = QGridLayout(self)
        form.setContentsMargins(0, 6, 0, 4)
        form.setHorizontalSpacing(20)
        form.setVerticalSpacing(10)
        form.addWidget(self._kpi_strip, 0, 0, 1, 2)
        for row, values in zip(
            (1, 3),
            (
                (("采样链  walkers", self.walkers), ("预热步数  burn-in", self.burn_in)),
                (("正式步数  production", self.production), ("抽稀间隔  thin", self.thin)),
            ),
            strict=True,
        ):
            for column, (text, control) in enumerate(values):
                label = QLabel(text)
                label.setProperty("studioDialogFieldLabel", True)
                label.setBuddy(control)
                self._configuration_widgets.append(label)
                form.addWidget(label, row, column)
                form.addWidget(control, row + 1, column)
            form.setRowMinimumHeight(row + 1, max(control.minimumSizeHint().height() for _text, control in values))
        self._configuration_widgets.append(self.walkers_hint)
        form.addWidget(self._walkers_banner, 5, 0, 1, 2)
        form.addLayout(buttons, 6, 0, 1, 2)
        form.setColumnStretch(0, 1)
        form.setColumnStretch(1, 1)
        form.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.walkers.valueChanged.connect(self._sync_kpi_banner)

    def _sync_kpi_banner(self) -> None:
        required = 2 * self._free_count + 2 if self._free_count > 0 else 4
        walkers = self.walkers.value()
        bad = self._free_count > 0 and (walkers < required or walkers % 2 != 0)
        kind = "error" if bad else "info"
        if bad:
            self.walkers_hint.setText(
                f"walkers 需为偶数且至少 {required}（2 × {self._free_count} + 2），当前为 {walkers}。"
            )
        else:
            self.walkers_hint.setText("walkers 最小值为 2 × 自由参数数目 + 2。当前配置符合要求。")
        if self._walkers_banner.property("studioBanner") != kind:
            self._walkers_banner.setProperty("studioBanner", kind)
            self.walkers_hint.setProperty("studioBannerText", kind)
            theme.repolish(self._walkers_banner)
            theme.repolish(self.walkers_hint)

    def configure(self, candidate_id: str | None, free_count: int) -> None:
        self._free_count = free_count
        self._kpi_free.setText(str(free_count) if free_count > 0 else "—")
        self._kpi_min_w.setText(str(2 * free_count + 2) if free_count > 0 else "—")
        short_cand = "01"
        if candidate_id:
            tail = "".join(ch for ch in candidate_id if ch.isdigit())
            short_cand = f"{int(tail):02d}" if tail else candidate_id
        self._kpi_cand.setText(f"{short_cand}  ·  有效" if candidate_id else "—")
        self._sync_kpi_banner()
        if candidate_id == self._configured_candidate_id:
            return
        self._configured_candidate_id = candidate_id
        if free_count == 0:
            return
        self._fill_recommended(free_count)

    def apply_recommended(self) -> bool:
        """Reset the inputs to the standard config for the current candidate.

        ``configure`` short-circuits when the candidate is unchanged, so a user
        who has hand-edited the fields cannot recover the defaults by reselecting
        the same candidate. This button gives them an unconditional way back.
        """
        if self._free_count == 0:
            return False
        self._fill_recommended(self._free_count)
        return True

    def _fill_recommended(self, free_count: int) -> None:
        config = api.McmcConfig.standard(free_count)
        self.walkers.setValue(config.walkers)
        self.burn_in.setValue(config.burn_in)
        self.production.setValue(config.production_steps)
        self.thin.setValue(config.thin)

    def config(self) -> api.McmcConfig:
        return api.McmcConfig(
            walkers=self.walkers.value(),
            burn_in=self.burn_in.value(),
            production_steps=self.production.value(),
            thin=self.thin.value(),
        )

    def validated_config(self, free_count: int) -> api.McmcConfig:
        """Check the inputs before ``McmcConfig`` sees them, and say the actual numbers.

        ``McmcConfig`` rejects an odd walker count with an English message; the bound
        is stated here first, as the count the reader has to type.
        """
        walkers = self.walkers.value()
        required = 2 * free_count + 2
        if walkers < required or walkers % 2:
            raise ValueError(f"walkers 需为偶数且至少 {required}（{free_count} 个自由参数 × 2 + 2），当前 {walkers}")
        production, thin = self.production.value(), self.thin.value()
        if production < 4 or thin >= production:
            raise ValueError(f"采样步数至少 4，且抽稀间隔要小于采样步数（当前 {production} 步、间隔 {thin}）")
        return self.config()

    def set_operation_state(self, *, running: bool, ready: bool) -> None:
        self.run_button.setEnabled(ready and not running)
        self.cancel_button.setEnabled(running)
        self.force_button.setEnabled(running)
        self.recommend_button.setEnabled(not running)
        for widget in (self.walkers, self.burn_in, self.production, self.thin):
            widget.setEnabled(not running)

    def set_sampling_visible(self, visible: bool) -> None:
        """Hide configuration/start in read-only mode, preserving the same live controls."""
        for widget in self._configuration_widgets:
            widget.setVisible(visible)
        for row_idx, controls in zip((2, 4), ((self.walkers, self.burn_in), (self.production, self.thin)), strict=True):
            height = max(control.minimumSizeHint().height() for control in controls) if visible else 0
            self.layout().setRowMinimumHeight(row_idx, height)


class UncertaintyView(QWidget):
    """Show only evidence owned by the currently inspected candidate."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._warnings: tuple[str, ...] = ()
        self.setObjectName("uncertaintyView")
        self.setAccessibleName("不确定度诊断")
        self.evidence = QPlainTextEdit()
        self.evidence.setObjectName("uncertaintyEvidence")
        self.evidence.setAccessibleName("候选解不确定度证据")
        self.evidence.setReadOnly(True)
        self.correlation_callout = QLabel(CORRELATION_CALLOUT_TEXT)
        self.correlation_callout.setObjectName("uncertaintyCorrelationCallout")
        theme.set_status_kind(self.correlation_callout, "warn")
        theme.mark_hint(self.correlation_callout)
        self.correlation_callout.setWordWrap(True)
        self.correlation_callout.hide()
        self.pages = UncertaintyPages()
        self._card, card_layout = theme.titled_card(
            self, "uncertaintyCard", "不确定度证据", "仅列出选中候选解自有的诊断"
        )
        # Callout first because it comments on the correlation page it sits above;
        # the prose last because it is the reading a viewer checks after seeing the
        # shapes, not the thing they look at instead of them.
        card_layout.addWidget(self.correlation_callout)
        card_layout.addWidget(self.pages)
        card_layout.addWidget(self.evidence)
        self._header = (
            self._card.findChild(QLabel, "uncertaintyCardTitle"),
            self._card.findChild(QLabel, "uncertaintyCardSubtitle"),
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._card)

    def _card_chrome(self) -> int:
        """Height the headed card spends on everything that is not the evidence.

        The evidence budget below is counted in text lines, and the header shares
        the same widget height, so it has to be added on top of those lines rather
        than taken out of them.  The evidence pages are counted the same way, and
        the correlation callout also only while shown: uncounted, either would
        arrive by clipping the report it comments on, since the evidence box is the
        one flexible thing in the card.
        """
        layout = self._card.layout()
        margins = layout.contentsMargins()
        rows = sum(label.sizeHint().height() + layout.spacing() for label in self._header)
        rows += self.pages.sizeHint().height() + layout.spacing()
        if not self.correlation_callout.isHidden():
            rows += self.correlation_callout.sizeHint().height() + layout.spacing()
        return margins.top() + margins.bottom() + rows

    def sizeHint(self) -> QSize:
        """Ask for the evidence lines actually held, floored and capped.

        An empty text view reports a fixed 192px height, which claimed a third of
        the result dock while displaying a single placeholder line.  The view now
        grows with its evidence and hands anything past the ceiling to its own
        scrollbar.
        """
        width = super().sizeHint().width()
        spacing = self.evidence.fontMetrics().lineSpacing()
        blocks = self.evidence.document().blockCount()
        lines = min(max(blocks, EVIDENCE_LINE_FLOOR), EVIDENCE_LINE_CEILING)
        text = lines * spacing + 2 * self.evidence.frameWidth()
        return QSize(width, text + self._card_chrome())

    def clear_evidence(self, message: str) -> None:
        self.evidence.setPlainText(message)
        self.correlation_callout.hide()

    def clear_result(self, message: str) -> None:
        self._warnings = ()
        self.clear_evidence(message)
        self.pages.clear_pages(message)

    def set_result(self, result: object, candidate_id: str | None) -> None:
        self._warnings = _warning_lines(result)
        self.evidence.setPlainText("\n".join(_evidence_lines(result, candidate_id)))
        self.correlation_callout.setVisible(_has_owned_strong_correlation(result, candidate_id))
        self.pages.set_result(result, candidate_id)

    def page_figures(self) -> tuple[object, ...]:
        """Each evidence page's figure, in tab order, for inspection and export."""
        return self.pages.figures()

    def text(self) -> str:
        return self.evidence.toPlainText()

    def warning_texts(self) -> tuple[str, ...]:
        return self._warnings
