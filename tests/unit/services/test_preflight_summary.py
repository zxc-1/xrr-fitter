"""Preflight previews use the compiled inputs without launching a fit."""

from dataclasses import replace

from tests.unit.services.test_joint_recipe_execution import DENSITY, _custom, _project

import xrr_fitter.api as api


def _preview(project, **intent):
    readiness = api.preflight_fit(project, **intent)
    assert readiness.ready, readiness.message
    return readiness.message


def _contains(message, *parts):
    for part in parts:
        assert part in message, message


def test_legacy_ready_and_single_locked_point_budget(tmp_path):
    project = _project(tmp_path / "single")
    left = project.datasets[0]
    locked = tuple(replace(s, freedom=api.ParameterFreedom.FIXED) for s in left.parameter_settings)
    project = replace(project, datasets=(replace(left, parameter_settings=locked),))

    assert api.preflight_fit(project) == api.FitReadiness(True, "ready")
    message = _preview(project, strategy="local")

    _contains(message, "本次范围：当前测点", "left", "排除：无", "预计分组：1 组")
    _contains(message, "独立参数：无", "共享参数：无", "无自由参数", "求值 1 次", "手动精修", "不扩搜")


def test_custom_joint_counts_one_shared_axis_and_preserves_declared_starts(tmp_path, monkeypatch):
    project = _custom(_project(tmp_path / "custom", source="user"))
    config = project.fit_config
    budget = replace(config.budget, local_min_nfev=5, local_nfev_per_parameter=13)
    project = replace(project, fit_config=replace(config, budget=budget))
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))

    message = _preview(project, strategy="smart", batch_fit_mode="custom-joint")

    _contains(message, "本次范围：项目全部", "预计分组：1 组", "自定义联合", "共享参数：another-label")
    _contains(message, f"left/{DENSITY}", f"right/{DENSITY}", "独立参数：无", "起点", "0.94（手填）")
    _contains(message, "求值预算", "每起点最多 26 次", "智能分级", "复验最多 3", "计数重算", "重试")
    _contains(message, "不按耗时截断", "正式分析另计")
    assert message == _preview(project, strategy="smart", batch_fit_mode="custom-joint")
    assert project.fit_config.manual_strategy is None and project.fit_config.batch_fit_mode is None
    assert not (tmp_path / "history").exists()


def test_custom_joint_shows_the_validated_shared_start_not_just_the_first_declaration(tmp_path):
    project = _project(tmp_path / "custom")
    left, right = project.datasets
    settings = tuple(
        replace(s, initial=0.91, initial_source="user") if s.name == DENSITY else s for s in right.parameter_settings
    )
    project = _custom(replace(project, datasets=(left, replace(right, parameter_settings=settings))))

    message = _preview(project, strategy="local", batch_fit_mode="custom-joint")

    _contains(message, "0.94（默认）", "0.91（手填）", "共享起点：another-label=0.91")


def _mixed_batch(root):
    project = _project(root)
    left, right = project.datasets
    manual = replace(left, dataset_id="manual", display_name="手动文件", automation=api.DatasetAutomation())
    other = replace(left, dataset_id="outside", automation=replace(left.automation, import_batch_id="other"))
    passed = replace(left, dataset_id="done", automation=replace(left.automation, status=api.AutomaticStatus.PASSED))
    return replace(project, datasets=(left, right, manual, other, passed))


def test_automatic_batch_only_previews_runnable_files_and_reasons(tmp_path):
    project = _mixed_batch(tmp_path / "batch-a")
    result = api.preflight_automatic_fit(project, "batch-a", strategy="smart", batch_fit_mode="auto-joint")

    assert result.ready, result.message
    message = result.message
    _contains(
        message, "本次范围：本批 batch-a", "可运行（2）", "手动文件", "手动测点", "outside", "其他批次", "done", "通过"
    )
    _contains(message, "预计分组：1 组", "自动联合", "单点预拟合", "每起点最多 70 次")
    _contains(message, f"left/{DENSITY}", f"right/{DENSITY}", "独立参数：无", "0.94（默认）")
    assert all(f"{name}/" not in message for name in ("outside", "manual", "done"))
    assert str(tmp_path) not in message


def test_empty_selected_batch_keeps_exclusions_and_does_not_expand_to_entire_project(tmp_path):
    project = _mixed_batch(tmp_path / "batch-a")
    result = api.preflight_automatic_fit(project, "absent", batch_fit_mode="auto-joint")

    assert not result.ready
    _contains(
        result.message, "没有待运行", "本次范围：本批 absent", "可运行（0）", "其他批次", "手动测点", "预计分组：0 组"
    )
    assert "组内求值预算" not in result.message


def test_automatic_legacy_batch_scope_is_not_lost_to_project_defaults(tmp_path):
    project = _mixed_batch(tmp_path / "batch-a")
    assert api.preflight_automatic_fit(project) == api.FitReadiness(True, "ready")
    result = api.preflight_automatic_fit(project, "other")

    assert result.ready
    _contains(result.message, "本次范围：本批 other", "可运行（1）", f"outside/{DENSITY}")
    assert f"left/{DENSITY}" not in result.message


def test_auto_joint_recomputes_groups_on_conflicting_initials_and_different_instrument(tmp_path):
    project = _project(tmp_path / "same", source="user")
    left, right = project.datasets
    settings = tuple(replace(s, initial=0.91) if s.name == DENSITY else s for s in right.parameter_settings)
    project = replace(project, datasets=(left, replace(right, parameter_settings=settings)))

    message = _preview(project, strategy="smart", batch_fit_mode="auto-joint")
    assert "预计分组：2 组" in message and "手填值冲突" in message
    assert message.count("共享参数：无") == 2 and f"独立参数：right/{DENSITY}" in message

    different = replace(right, instrument=replace(right.instrument, instrument_id="second"))
    split = _preview(replace(project, datasets=(left, different)), batch_fit_mode="auto-joint")
    assert "预计分组：2 组" in split and "手填值冲突" not in split
    assert "同批相容测点只有一个" in split


def test_independent_global_preview_separates_de_iterations_from_evaluations(tmp_path):
    project = _mixed_batch(tmp_path / "full")
    config = project.fit_config
    budget = replace(config.budget, short_de_maxiter=7, full_de_maxiter=14, bootstrap_samples=17, diagnostic_samples=27)
    project = replace(project, fit_config=replace(config, budget=budget, strategy_defaults="v1"))

    result = api.preflight_automatic_fit(project, strategy="global", batch_fit_mode="independent")
    assert result.ready
    _contains(result.message, "项目全部可运行", "预计分组：3 组", "深度全局", "短程 7", "完整 14", "迭代")
    _contains(result.message, "bootstrap 17", "诊断 27", "每轮 DE", "B 最多 256 次", "E 最多 960 次")
    assert "手动精修" in _preview(project)
