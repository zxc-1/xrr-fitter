"""GUI labels and effective choices for one fitting run."""

from dataclasses import dataclass

STRATEGY_SPECS = (
    ("local", "手动精修", "只跑局部精修；不自动扩大搜索"),
    ("smart", "智能分级", "失败时按证据逐级尝试多个初值和全局搜索"),
    ("global", "深度全局", "直接运行完整全局搜索"),
)
BATCH_FIT_MODE_SPECS = (
    ("independent", "独立", "每个数据集单独拟合"),
    ("auto-joint", "自动联合", "按自动分组联合同批数据集"),
    ("custom-joint", "自定义联合", "按显式共享规则联合至少两个数据集"),
)


@dataclass(frozen=True, slots=True)
class GuiFitIntent:
    strategy: str
    batch_fit_mode: str


def checkpoint_routes(project) -> set[bool]:
    return {
        row.checkpoint.execution.automatic
        for row in project.datasets
        if row.checkpoint is not None and row.checkpoint.execution is not None
    }


def intent_impact(project) -> list[str]:
    details = []
    for dataset in project.datasets:
        if dataset.checkpoint is None and dataset.last_valid_result is None:
            continue
        group = dataset.automation.fit_group_id or project.batch_mode
        state = "结果" if dataset.last_valid_result is not None else ""
        if dataset.checkpoint is not None:
            state += f" 检查点 {dataset.checkpoint.stage}"
        details.append(f"{dataset.dataset_id} ({group}): {state}")
    return details


def visible_batch_mode(config: object, *, automatic: bool, batch_mode: str) -> str:
    """Project the legacy route without turning its display into a saved override."""
    explicit = getattr(config, "batch_fit_mode", None)
    if explicit is not None:
        return explicit
    if batch_mode == "joint":
        return "custom-joint"
    return "auto-joint" if automatic else "independent"


def effective_gui_intent(config: object, *, automatic: bool, batch_mode: str = "independent") -> GuiFitIntent:
    """Resolve visible GUI choices while preserving legacy project behavior."""
    strategy = getattr(config, "automatic_strategy" if automatic else "manual_strategy")
    if strategy is None:
        if getattr(config, "strategy_defaults", None) == "v1":
            strategy = "smart" if automatic else "local"
        else:
            strategy = "global"
    batch_fit_mode = visible_batch_mode(config, automatic=automatic, batch_mode=batch_mode)
    return GuiFitIntent(strategy, batch_fit_mode)


def api_intent_kwargs(config: object, *, automatic: bool, batch_mode: str) -> dict[str, str]:
    """Return new API arguments only when this project opted into the new intent model."""
    kwargs: dict[str, str] = {}
    strategy_field = "automatic_strategy" if automatic else "manual_strategy"
    strategy = getattr(config, strategy_field, None)
    if strategy is not None:
        kwargs["strategy"] = strategy
    batch_fit_mode = getattr(config, "batch_fit_mode", None)
    if batch_fit_mode is not None:
        kwargs["batch_fit_mode"] = batch_fit_mode
    return kwargs
