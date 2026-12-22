"""Describe compiled inputs without reading history or running an optimizer.

Manual joint layouts have been evaluated. Automatic groups remain provisional
until member prefits and quality checks finish, so never persist preview ties.
"""

from __future__ import annotations

from functools import partial
from pathlib import Path

from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.model.fitting import FitConfig, SearchBudget
from xrr_fitter.model.parameters import ParameterReference
from xrr_fitter.model.project import DatasetProject
from xrr_fitter.services.batch_routing import automatic_group_id, automatic_physical_signature

from .common import PreparedDatasetFit
from .sharing import automatic_sharing_rules, automatic_split_reason


def _file_label(dataset: DatasetProject) -> str:
    names = (dataset.dataset_id, dataset.display_name, Path(dataset.source_path).name)
    return " · ".join(dict.fromkeys(filter(None, names)))


def _exclusion(dataset: DatasetProject, batch_id: str | None) -> str:
    state = dataset.automation
    if state.role is AutomaticRole.MANUAL:
        return "手动测点"
    if batch_id is not None and state.import_batch_id != batch_id:
        return f"其他批次 {state.import_batch_id}"
    return state.status_label


def _scope_lines(project, prepared, batch_id):
    scope = "当前测点" if len(project.datasets) == 1 else "项目全部可运行文件"
    if batch_id is not None:
        scope = f"本批 {batch_id}"
    selected = {item.dataset_id for item in prepared}
    runnable = "；".join(_file_label(item.updated_dataset) for item in prepared)
    excluded = (
        f"{_file_label(dataset)}（{_exclusion(dataset, batch_id)}）"
        for dataset in project.datasets
        if dataset.dataset_id not in selected
    )
    return (
        f"本次范围：{scope}",
        f"可运行（{len(prepared)}）：{runnable or '无'}",
        "排除：" + ("；".join(excluded) or "无"),
    )


def _strategy_lines(config: FitConfig, automatic: bool, restart=None):
    strategy = config.effective_strategy(automatic)
    starts = config.final_seed_count
    descriptions = {
        "local": "手动精修（local）：单起点局部精修，不扩搜",
        "smart": f"智能分级（smart）：局部精修，复验最多 {starts - 1} 个额外起点，按需扩搜 A 至 E",
        "global": "深度全局（global）：直接搜索 A 至 E",
    }
    if restart is not None and restart.multistart_once:
        descriptions["local"] = f"手动精修（local）：多起点复验，最多 {min(3, starts - 1)} 个额外起点，不扩搜"
    budget = config.budget
    yield "搜索策略：" + descriptions[strategy]
    yield "求值预算（配置上限，非实耗）"
    yield "搜索按求值预算运行，不按耗时截断；正式分析另计。"
    if strategy != "local":
        yield f"DE 迭代上限：短程 {budget.short_de_maxiter}，完整 {budget.full_de_maxiter}；E 阶段 {starts} 个起点"
    yield f"计数重算按需使用剩余预算，每候选最多 {budget.local_min_nfev} 次"
    if automatic:
        yield f"按需重试：单点最多 {budget.local_min_nfev} 次，联合按组内局部上限"
    else:
        yield "手动路线不安排自动质量重试"
    profile = "跳过" if config.skip_profiles else f"{config.profile_steps} 步"
    yield f"按需分析：剖面 {profile}，bootstrap {budget.bootstrap_samples} 份，诊断 {budget.diagnostic_samples} 份"


def _limits(budget: SearchBudget, dimension: int, global_search: bool) -> str:
    if not dimension:
        return "无自由参数，求值 1 次"
    limit = max(budget.local_min_nfev, budget.local_nfev_per_parameter * (dimension + 1))
    local = f"{dimension} 个自由参数，局部每起点最多 {limit} 次"
    if not global_search:
        return local
    # Include the initial population; B can search a smaller active subspace.
    short = max(32, 6 * dimension) * (budget.short_de_maxiter + 1)
    full = max(64, 8 * dimension) * (budget.full_de_maxiter + 1)
    return f"{local}；每轮 DE（按完整维度估算）：B 最多 {short} 次，E 最多 {full} 次"


def _reference(ref: ParameterReference) -> str:
    return f"{ref.dataset_id}/{ref.parameter_name}"


def _declared_starts(item: PreparedDatasetFit):
    sources = {setting.name: setting.initial_source for setting in item.updated_dataset.parameter_settings}
    labels = {"default": "默认", "user": "手填", "result": "结果", None: "来源未记录"}
    for coordinate in item.problem.variables:
        definition = item.problem.parameter_definitions[coordinate.parameter_index]
        source = labels[sources.get(coordinate.name, "default")]
        ref = ParameterReference(item.dataset_id, coordinate.name)
        yield ref, f"{_reference(ref)}={definition.initial:.9g}（{source}）{definition.unit}"


def _group_starts(members, joint):
    starts = dict(pair for item in members for pair in _declared_starts(item))
    if joint is None:
        return starts
    # Compiled joint coordinates omit dependent constraint targets.
    active = {ref for variable in joint.global_variables for ref in variable.members}
    return {ref: value for ref, value in starts.items() if ref in active}


def _shared_start_line(joint, evaluation):
    values = {
        ParameterReference(dataset_id, parameter.name): parameter.value
        for dataset_id, local in zip(joint.dataset_ids, evaluation.local_evaluations, strict=True)
        for parameter in local.parameters
    }
    return "共享起点：" + "；".join(f"{rule.sharing_key}={values[rule.members[0]]:.9g}" for rule in joint.sharing_rules)


def _parameter_lines(starts, rules):
    shared = {ref for rule in rules for ref in rule.members}
    independent = [_reference(ref) for ref in starts if ref not in shared]
    ties = [f"{rule.sharing_key}（{'、'.join(map(_reference, rule.members))}）" for rule in rules]
    return len(ties) + len(independent), (
        "共享参数：" + ("；".join(ties) or "无"),
        "独立参数：" + ("、".join(independent) or "无"),
    )


def _group_text(members, label, *, limits, rules=(), joint=None, prefit=False):
    starts = _group_starts(members, joint)
    dimension, parameters = _parameter_lines(starts, rules)
    lines = [
        f"{label}：" + "、".join(item.dataset_id for item in members),
        *parameters,
        "声明起点：" + ("；".join(starts.values()) or "无自由参数"),
        "组内求值预算：" + limits(dimension),
    ]
    if prefit:
        lines.extend(f"单点预拟合 {item.dataset_id}：{limits(len(item.problem.variables))}" for item in members)
        lines.append("联合起点由预拟合结果确定，实际分组可能因质量复核或隔离而改变。")
    return "\n".join(lines)


def _physical_groups(project, prepared):
    groups = {}
    for item in prepared:
        dataset = item.updated_dataset
        signature = automatic_physical_signature(dataset, project.measurement_preset)
        key = automatic_group_id(dataset.automation.import_batch_id, signature)
        groups.setdefault(key, []).append(item)
    return groups


def _automatic_summaries(project, prepared, describe):
    for key, members in _physical_groups(project, prepared).items():
        reason = automatic_split_reason(members, key) if project.fit_config.batch_fit_mode == "auto-joint" else None
        if reason or len(members) == 1:
            for item in members:
                yield describe((item,), reason or "独立拟合")
        else:
            rules = automatic_sharing_rules(members, key, share_roughness=True)
            yield describe(members, "自动联合", rules=rules, prefit=True)


def _group_summaries(project, prepared, automatic, joint):
    config = project.fit_config
    limits = partial(_limits, config.budget, global_search=config.effective_strategy(automatic) != "local")
    describe = partial(_group_text, limits=limits)
    if joint is not None:
        yield describe(prepared, "自定义联合", rules=joint.sharing_rules, joint=joint)
    elif not automatic or config.batch_fit_mode == "independent":
        for item in prepared:
            yield describe((item,), "独立拟合")
    else:
        yield from _automatic_summaries(project, prepared, describe)


def _legacy(config: FitConfig, automatic: bool, batch_id: str | None) -> bool:
    choice = config.automatic_strategy if automatic else config.manual_strategy
    return (choice, config.batch_fit_mode, config.strategy_defaults, batch_id) == (None, None, None, None)


def empty_automatic_message(project, batch_id):
    if _legacy(project.fit_config, True, batch_id):
        return "no runnable automatic datasets"
    return "\n".join(("没有待运行的自动拟合数据集", *_scope_lines(project, (), batch_id), "预计分组：0 组"))


def _start_summary(restart, prepared):
    if restart is None:
        return "起点为声明初值；预检不查询历史。"
    checkpoints = [p.dataset_id for p in prepared if p.updated_dataset.checkpoint is not None]
    if checkpoints:
        if len(checkpoints) == len(prepared):
            return f"{'、'.join(checkpoints)} 从检查点继续，不重新查询历史。"
        return f"{'、'.join(checkpoints)} 从检查点继续；其余测点从冻结起点重算，不重新查询历史。"
    return "从冻结起点重算，不重新查询历史。"


def preflight_message(
    project, prepared, *, automatic=False, import_batch_id=None, joint=None, evaluation=None, preview=True
):
    config = project.fit_config
    if not preview and config.batch_fit_mode != "auto-joint":
        return "ready"
    if _legacy(config, automatic, import_batch_id):
        return "ready"
    groups = tuple(_group_summaries(project, prepared, automatic, joint))
    lines = [
        *_scope_lines(project, prepared, import_batch_id),
        *_strategy_lines(config, automatic, project.refinement_restart),
        f"预计分组：{len(groups)} 组",
        _start_summary(project.refinement_restart, prepared),
    ]
    if joint is not None and joint.sharing_rules:
        lines.append(_shared_start_line(joint, evaluation))
    lines.extend(f"\n第 {index} 组 · {text}" for index, text in enumerate(groups, 1))
    return "\n".join(lines)
