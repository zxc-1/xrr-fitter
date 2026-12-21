"""Button labels for checkpoint resume and frozen-start recalculation."""

from typing import NamedTuple


class RestartStartLabels(NamedTuple):
    manual_text: str
    manual_tooltip: str
    automatic_text: str
    automatic_tooltip: str


def restart_start_labels(
    has_checkpoint: bool,
    automatic_restart: bool | None,
    import_batch_id: str | None,
) -> RestartStartLabels:
    """Return start-button labels for the project's next fitting action."""
    automatic_text = "自动拟合"
    automatic_tooltip = "运行项目中所有待拟合的自动数据集"
    if has_checkpoint:
        return RestartStartLabels(
            "继续拟合",
            "检测到检查点，将从上次进度继续拟合",
            automatic_text,
            automatic_tooltip,
        )
    if automatic_restart is True:
        scope = f"批次 {import_batch_id}" if import_batch_id else "全部待运行数据"
        return RestartStartLabels(
            "开始拟合",
            "",
            "从冻结起点重算",
            f"从冻结起点重算（{scope}）；不会继续局部迭代",
        )
    if automatic_restart is False:
        return RestartStartLabels(
            "从冻结起点重算",
            "从冻结起点重算：下次运行将从该起点重新计算，不会继续局部迭代",
            automatic_text,
            automatic_tooltip,
        )
    return RestartStartLabels("开始拟合", "", automatic_text, automatic_tooltip)
