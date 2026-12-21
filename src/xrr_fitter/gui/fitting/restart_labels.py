"""Button labels for checkpoint resume and frozen-start recalculation."""

from typing import NamedTuple

from xrr_fitter.gui.fitting.preflight_diff import FitRequest


def restart_modes(request: FitRequest) -> tuple[bool, bool]:
    """Limit resume and recalculation hints to the remaining members of this request."""
    checkpoints = {row.dataset_id for row in request.project.datasets if row.checkpoint is not None}
    members = set(request.members)
    return bool(members & checkpoints), bool(members - checkpoints)


def cancellation_hint(*, checkpoint: bool, frozen: bool, direct: bool, history: bool) -> str:
    if checkpoint:
        extra = "；未完成的局部精修将从冻结起点重算。" if frozen else ""
        return "，已保存检查点，可从中恢复" + extra
    if frozen:
        return "，已保存冻结起点；下次运行将从冻结起点重算，不会继续局部迭代。"
    if direct:
        extra = "若使用历史初值，请在重算前核对起点。" if history else ""
        return "，本次未产生检查点。不能从迭代中途恢复，需从本次起点重新计算。" + extra
    return "，本次未产生检查点"


class RestartStartLabels(NamedTuple):
    manual_text: str
    manual_tooltip: str
    automatic_text: str
    automatic_tooltip: str


def restart_start_labels(
    has_checkpoint: bool,
    automatic_restart: bool | None,
    import_batch_id: str | None,
    *,
    has_frozen_start: bool,
) -> RestartStartLabels:
    """Return start-button labels for the project's next fitting action."""
    automatic_text = "自动拟合"
    automatic_tooltip = "运行项目中所有待拟合的自动数据集"
    scope = f"批次 {import_batch_id}" if import_batch_id else "全部待运行数据"
    if has_checkpoint:
        manual_tooltip = "检测到检查点，将从上次进度继续拟合"
        detail = "有检查点的测点继续拟合，其余测点从冻结起点重算" if has_frozen_start else "从检查点继续拟合"
        if automatic_restart is True:
            automatic_text, automatic_tooltip = "继续自动拟合", f"{scope}：{detail}"
        elif automatic_restart is False:
            manual_tooltip = detail
        return RestartStartLabels("继续拟合", manual_tooltip, automatic_text, automatic_tooltip)
    if automatic_restart is True:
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
