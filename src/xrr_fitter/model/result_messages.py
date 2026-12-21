"""Derived Chinese explanations; the stored scientific codes remain unchanged."""

FIT_WARNING_LABELS = {
    "fringe_count_screen_disabled": "条纹计数筛选已关闭",
    "stage_a_all_candidates_rejected": "阶段 A 的候选解全部被剔除",
    "stage_a_fringe_candidate_rejected": "部分候选解因条纹特征不符被剔除",
    "stage_a_invalid_candidate_evaluation": "部分候选解的评估结果无效",
    "stage_a_physical_candidate_rejected": "候选解因不满足物理约束被剔除",
    "stage_a_expanded_geometry_after_screen_rejection": "初始候选未通过筛选，已扩大几何假设",
}

AUTOMATIC_STATUS_LABELS = {
    "not_run": "未运行",
    "pending": "待拟合",
    "refining": "精修中",
    "passed": "通过",
    "review": "需复核",
    "failed": "失败",
}

AUTOMATIC_REASON_LABELS = {
    "parameter boundary hit": "层参数触及边界",
    "strong parameter correlation": "存在未消解的参数强相关",
    "systematic residual": "检出系统性残差",
    "gaussian_residual_excess": "标准化残差整体超出高斯测量误差范围",
    "residual_autocorrelation": "检出残差自相关",
    "physical diagnostic": "物理模型诊断未通过",
    "residual diagnostics unavailable": "残差诊断不可用",
    "bootstrap failure rate exceeds 20%": "Bootstrap 失败率超过 20%",
    "optimizer evaluation budget exhausted": "优化预算耗尽且结果尚不稳定",
    "unidentifiable nuisance constraint coupling": "仪器参数与层参数的约束耦合无法辨识",
    "no valid candidate": "没有有效候选解",
    "missing quality report": "缺少质量分析报告",
    "insufficient qualified points for joint refinement": "通过质量检查的点不足以进行联合精修",
    "distinct_equivalent_clusters": "存在相互分离的近等价候选簇",
    "insufficient_cluster_support": "最佳候选簇缺少独立起点支持",
    "insufficient_fringe_sampling": "条纹采样不足，厚度需复核",
    "two_seed_cluster_support": "最佳候选簇仅有两个种子支持",
    "primary_profile_open": "主要参数的剖面区间未闭合",
    "profile_interval_open": "参数剖面区间未闭合",
    "profile_path_merge_failed": "参数剖面路径合并失败",
    "optimizer_budget_exhausted": "优化预算耗尽且结果尚不稳定",
}

AUTOMATIC_REASON_PREFIXES = {
    "count weighting sensitive: ": "参数对计数权重敏感，需复核：",
    "analysis_failed:": "分析失败：",
    "unresolved roughness profile: ": "粗糙度剖面尚未解决：",
    "unresolved parameter uncertainty: ": "层参数缺少数据支撑的不确定度区间：",
    "unidentifiable structural parameters: ": "无法辨识的层参数：",
}


def warning_message(warning: str) -> str:
    """Translate a stage code, retaining an optional dataset owner and raw code."""
    prefix, separator, code = warning.rpartition(": ")
    code = code if separator else warning
    label = FIT_WARNING_LABELS.get(code)
    if label is None:
        return warning
    translated = f"{label}（{code}）"
    return f"{prefix}: {translated}" if separator else translated


def _automatic_reason_part(reason: str) -> str:
    if reason in AUTOMATIC_REASON_LABELS:
        return AUTOMATIC_REASON_LABELS[reason]
    for prefix, label in AUTOMATIC_REASON_PREFIXES.items():
        if reason.startswith(prefix):
            return label + reason.removeprefix(prefix)
    return reason


def automatic_reason_text(reason: str | None) -> str | None:
    """Preserve unknown evidence verbatim alongside all known explanations."""
    if reason is None:
        return None
    return "；".join(_automatic_reason_part(part.strip()) for part in reason.split(";") if part.strip())
