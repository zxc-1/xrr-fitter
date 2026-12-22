from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import dataset_project, prepared_data

from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.joint_candidates import consensus_joint_vector
from xrr_fitter.fit.joint_pipeline import JointFitRequest
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.local_search import SearchCancelled
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.analysis import ConfidenceClass, FitResult, ResidualEvidence, UncertaintyReport
from xrr_fitter.model.automation import (
    AutomaticRole,
    AutomaticStatus,
    DatasetAutomation,
)
from xrr_fitter.model.fitting import FitConfig, FitSearchResult
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterReference, ParameterSetting
from xrr_fitter.model.structure import LayerSpec, MaterialSpec, PeriodicBlock, StructureSpec
from xrr_fitter.services import fitting
from xrr_fitter.services.fitting_phases import joint_execution, joint_selection, sharing
from xrr_fitter.services.materials import automatic_structure

FIT_GROUP_ID = "fit-group-17"
LAYERS = ("Zr", "Zr", "custom-alloy", "custom-alloy")
DIRECT_INDICES = (2, 3)
IMAGINARY_NAMES = ("component.2.sld_imag_a2", "component.3.sld_imag_a2")


def _prepared(
    dataset_id: str,
    dataset_index: int,
    *,
    free_imag: tuple[int, ...] = (),
) -> fitting.PreparedDatasetFit:
    structure, automatic_settings = automatic_structure(LAYERS, "sapphire")
    settings = (
        *automatic_settings,
        ParameterSetting("backing.sld_imag_a2", 0.0, 0.0, 20e-6, freedom=ParameterFreedom.FIXED),
        *tuple(
            ParameterSetting(
                f"component.{index}.sld_imag_a2",
                1e-6,
                0.0,
                20e-6,
                freedom=ParameterFreedom.from_locked(index not in free_imag),
            )
            for index in DIRECT_INDICES
        ),
    )
    config = replace(
        FitConfig.fast(1701),
        local_workers=1,
        scale_prior_enabled=False,
    )
    problem = compile_fit_problem(
        prepared_data(),
        structure,
        InstrumentSpec(footprint_mode="none", instrument_id="automatic-lab"),
        config,
        settings,
    )
    automation = DatasetAutomation(
        import_batch_id="batch-1",
        fit_group_id=FIT_GROUP_ID,
        role=AutomaticRole.JOINT,
        status=AutomaticStatus.REFINING,
    )
    dataset = replace(
        dataset_project(dataset_id),
        structure=structure,
        instrument=problem.instrument,
        parameter_settings=settings,
        automation=automation,
    )
    return fitting.PreparedDatasetFit(
        dataset_id,
        dataset_index,
        dataset,
        problem,
    )


def _rule_with_suffix(rules, suffix: str):
    return next(rule for rule in rules if any(member.parameter_name.endswith(suffix) for member in rule.members))


def _clean_quality_report(dataset_id=None):
    return UncertaintyReport(
        (),
        np.empty((0, 0)),
        (),
        (),
        0.0,
        (),
        (),
        False,
        (),
        False,
        member_residuals=(ResidualEvidence(dataset_id, True, False, False, 80),),
    )


def _fit_result(
    prepared: fitting.PreparedDatasetFit,
    objective: float,
    *,
    density_scale: float | None = None,
) -> FitResult:
    physical = {}
    if density_scale is not None:
        physical.update(
            {
                "component.0.density_scale": density_scale,
                "component.1.density_scale": density_scale,
            }
        )
    unit = encode_physical_vector(prepared.problem, physical)
    evaluation = evaluate_vector(prepared.problem, unit)
    assert evaluation.valid
    candidate = candidate_from_evaluation(
        prepared.problem,
        unit,
        evaluation,
        candidate_id=f"{prepared.dataset_id}-candidate",
        seed_index=0,
        stop_reason="converged",
        nfev=1,
    )
    candidate = replace(
        candidate,
        objective=objective,
        ranking_objective=objective,
    )
    search = FitSearchResult(
        prepared.problem.parameter_definitions,
        (candidate,),
        0,
        (),
        (),
        (),
        prepared.problem.region_labels,
        prepared.problem.weights,
    )
    return FitResult.from_search(
        search,
        confidence=ConfidenceClass.TRUSTED,
        uncertainty=_clean_quality_report(prepared.dataset_id),
    )


def _prefit(
    prepared: fitting.PreparedDatasetFit,
    objective: float,
    *,
    passed: bool = True,
    reason: str | None = None,
) -> fitting.AutomaticPreparedResult:
    return fitting.AutomaticPreparedResult(
        prepared,
        _fit_result(prepared, objective),
        passed,
        reason,
    )


def _passing_quality(*_args):
    return SimpleNamespace(passed=True, reasons=(), search_upgrade=False, profile_names=())


def _unexpected_capability(*_args, **_kwargs):
    raise AssertionError("unexpected fitting capability call")


def _stub_joint_searches(request, **_kwargs):
    return tuple(
        SimpleNamespace(stage_summaries=(SimpleNamespace(stage="E"),)) for _item in request.problem.dataset_ids
    )


def _constant_joint_analysis(results):
    owned = _joint_results_with_members(results)
    return lambda _problem, _searches, _priors, **_options: owned


def _joint_results_with_members(results, systematic_ids=()):
    # Skipped or failed joint members have no uncertainty report; production
    # publishes them unchanged, so the stub must not invent joint evidence.
    owned = tuple(result for result in results if result.uncertainty is not None)
    if not owned:
        return tuple(results)
    members = tuple(result.uncertainty.member_residuals[0] for result in owned)
    members = tuple(replace(member, systematic=member.dataset_id in systematic_ids) for member in members)
    report = replace(
        owned[0].uncertainty,
        member_residuals=members,
        systematic_residual=any(member.systematic for member in members),
        parameter_members=(),
    )
    return tuple(result if result.uncertainty is None else replace(result, uncertainty=report) for result in results)


class _JointProjectionHarness:
    def __init__(self, global_results, systematic_ids=()):
        self.global_results = tuple(_joint_results_with_members(results, systematic_ids) for results in global_results)
        self.requests = []

    def run_joint(self, request, **_kwargs):
        self.requests.append(request)
        return _stub_joint_searches(request)

    def analyze_joint(self, _problem, _searches, _priors, **_options):
        return self.global_results[len(self.requests) - 1]


def _raising_retry(error: Exception):
    def retry(*_args, **_kwargs):
        raise error

    return retry


def _fit_joint_group(
    prepared,
    prefits,
    *,
    run_joint_fit=_unexpected_capability,
    assess_automatic_quality=_passing_quality,
    analyze_joint_searches=_unexpected_capability,
    fit_automatic_prepared_dataset=_unexpected_capability,
    checkpoint=None,
):
    return joint_execution.fit_automatic_joint_group(
        prepared,
        prefits,
        FIT_GROUP_ID,
        checkpoint=checkpoint,
        compile_fit_problem=compile_fit_problem,
        compile_joint_problem=compile_joint_problem,
        consensus_joint_vector=consensus_joint_vector,
        joint_fit_request=JointFitRequest,
        run_joint_fit=run_joint_fit,
        continue_joint_search=_unexpected_capability,
        assess_automatic_quality=assess_automatic_quality,
        analyze_joint_searches=analyze_joint_searches,
        fit_automatic_prepared_dataset=fit_automatic_prepared_dataset,
        cancellation_exceptions=(SearchCancelled, InterruptedError),
    )


def _quality_isolated_group():
    # The third prefit fails its own blocking quality decision, the only isolation rule.
    prepared = tuple(_prepared(dataset_id, index) for index, dataset_id in enumerate(("left", "middle", "isolated")))
    prefits = (
        _prefit(prepared[0], 1.0),
        _prefit(prepared[1], 1.1),
        _prefit(prepared[2], 1.2, passed=False, reason="systematic residual"),
    )
    joint_results = (
        _fit_result(prepared[0], 0.8, density_scale=0.77),
        _fit_result(prepared[1], 0.9, density_scale=0.77),
    )
    return prepared, prefits, joint_results


def test_periodic_material_paths() -> None:
    mo = LayerSpec("Mo", MaterialSpec("Mo", "Mo", 10.28), 28.0)
    si = LayerSpec("Si", MaterialSpec("Si", "Si", 2.329), 42.0)
    structure = StructureSpec(MaterialSpec("Air", None, None, 0j), (PeriodicBlock("Mo/Si", (mo, si), 20),), si.material)
    prepared = SimpleNamespace(problem=SimpleNamespace(structure=structure))

    assert tuple(sharing._automatic_material_occurrences(prepared)) == (
        ("component.0.layer.0", mo.material),
        ("component.0.layer.1", si.material),
        ("backing", si.material),
    )


def test_automatic_sharing_groups_material_occurrences_and_selected_roughness() -> None:
    prepared = (_prepared("left", 0), _prepared("right", 1))

    rules = sharing.automatic_sharing_rules(
        prepared,
        FIT_GROUP_ID,
        share_roughness=True,
    )

    density = next(rule for rule in rules if "density_scale:Zr" in rule.sharing_key)
    real_sld = next(rule for rule in rules if "sld_real_a2:custom-alloy" in rule.sharing_key)
    first_roughness = next(rule for rule in rules if "roughness_a:component.0" in rule.sharing_key)
    assert (
        density.members,
        real_sld.members,
        first_roughness.members,
        all(FIT_GROUP_ID in rule.sharing_key for rule in rules),
        not any(
            member.parameter_name.endswith("thickness_a") or member.parameter_name.startswith("instrument.")
            for rule in rules
            for member in rule.members
        ),
    ) == (
        (
            ParameterReference("left", "component.0.density_scale"),
            ParameterReference("left", "component.1.density_scale"),
            ParameterReference("right", "component.0.density_scale"),
            ParameterReference("right", "component.1.density_scale"),
        ),
        (
            ParameterReference("left", "component.2.sld_real_a2"),
            ParameterReference("left", "component.3.sld_real_a2"),
            ParameterReference("right", "component.2.sld_real_a2"),
            ParameterReference("right", "component.3.sld_real_a2"),
        ),
        (
            ParameterReference("left", "component.0.roughness_a"),
            ParameterReference("right", "component.0.roughness_a"),
        ),
        True,
        True,
    )

    material_only = sharing.automatic_sharing_rules(
        prepared,
        FIT_GROUP_ID,
        share_roughness=False,
    )
    assert not any(member.parameter_name.endswith("roughness_a") for rule in material_only for member in rule.members)


def test_absorption_sharing_requires_free_absorption_for_every_occurrence() -> None:
    complete = (
        _prepared("left", 0, free_imag=DIRECT_INDICES),
        _prepared("right", 1, free_imag=DIRECT_INDICES),
    )
    incomplete = (
        _prepared("left", 0, free_imag=DIRECT_INDICES),
        _prepared("right", 1, free_imag=(2,)),
    )

    complete_rules = sharing.automatic_sharing_rules(
        complete,
        FIT_GROUP_ID,
        share_roughness=False,
    )
    incomplete_rules = sharing.automatic_sharing_rules(
        incomplete,
        FIT_GROUP_ID,
        share_roughness=False,
    )

    imag_sld = _rule_with_suffix(complete_rules, "sld_imag_a2")
    assert imag_sld.members == (
        ParameterReference("left", "component.2.sld_imag_a2"),
        ParameterReference("left", "component.3.sld_imag_a2"),
        ParameterReference("right", "component.2.sld_imag_a2"),
        ParameterReference("right", "component.3.sld_imag_a2"),
    )
    joint = compile_joint_problem(
        tuple(item.dataset_id for item in complete),
        tuple(item.problem for item in complete),
        complete_rules,
    )
    assert joint.global_variables
    assert not any(
        member.parameter_name.endswith("sld_imag_a2") for rule in incomplete_rules for member in rule.members
    )


def test_absorption_sharing_preserves_free_coordinates_for_joint_fit() -> None:
    prepared = tuple(
        _prepared(dataset_id, index, free_imag=DIRECT_INDICES) for index, dataset_id in enumerate(("left", "right"))
    )

    rules = sharing.automatic_sharing_rules(
        prepared,
        FIT_GROUP_ID,
        share_roughness=False,
    )

    imag_sld = _rule_with_suffix(rules, "sld_imag_a2")
    prefits = tuple(_prefit(item, 1.0) for item in prepared)
    unlocked = joint_execution._unlocked_joint_prepared(
        prepared,
        prefits,
        rules,
        compile_fit_problem=compile_fit_problem,
    )
    joint = compile_joint_problem(
        tuple(item.dataset_id for item in unlocked),
        tuple(item.problem for item in unlocked),
        rules,
    )

    assert imag_sld.members == (
        ParameterReference("left", "component.2.sld_imag_a2"),
        ParameterReference("left", "component.3.sld_imag_a2"),
        ParameterReference("right", "component.2.sld_imag_a2"),
        ParameterReference("right", "component.3.sld_imag_a2"),
    )
    assert joint.global_variables


def test_fixed_absorption_settings_do_not_authorize_sharing() -> None:
    left = _prepared("left", 0, free_imag=DIRECT_INDICES)
    prepared = (left, _prepared("right", 1))

    rules = sharing.automatic_sharing_rules(prepared, FIT_GROUP_ID, share_roughness=False)

    assert all("sld_imag_a2" not in rule.sharing_key for rule in rules)


def test_joint_conflict_releases_roughness_once_and_restarts_from_projection() -> None:
    prepared = (
        _prepared("left", 0),
        _prepared("right", 1),
    )
    prefits = (
        _prefit(prepared[0], 1.0),
        _prefit(prepared[1], 1.0),
    )
    first_joint = _joint_results_with_members(
        (
            _fit_result(prepared[0], 2.0, density_scale=0.72),
            _fit_result(prepared[1], 0.9, density_scale=0.72),
        )
    )
    second_joint = _joint_results_with_members(
        (
            _fit_result(prepared[0], 0.8, density_scale=0.68),
            _fit_result(prepared[1], 0.8, density_scale=0.68),
        )
    )
    requests = []

    def run_joint(request, **_kwargs):
        requests.append(request)
        return _stub_joint_searches(request)

    def analyze(_problem, _searches, _priors, **_options):
        return first_joint if len(requests) == 1 else second_joint

    results = _fit_joint_group(
        prepared,
        prefits,
        run_joint_fit=run_joint,
        analyze_joint_searches=analyze,
    )

    assert len(requests) == 2
    assert any(
        member.parameter_name.endswith("roughness_a")
        for rule in requests[0].problem.sharing_rules
        for member in rule.members
    )
    assert not any(
        member.parameter_name.endswith("roughness_a")
        for rule in requests[1].problem.sharing_rules
        for member in rule.members
    )
    projected = {
        dataset_id: result.best_candidate
        for dataset_id, result in zip(
            requests[1].problem.dataset_ids,
            first_joint,
            strict=True,
        )
    }
    expected = consensus_joint_vector(requests[1].problem, projected)
    np.testing.assert_allclose(requests[1].initial_unit_vector, expected)
    assert tuple(item.fit_result for item in results) == second_joint
    assert all(item.passed for item in results)


def test_joint_projection_uses_owned_member_residuals_for_release_and_status() -> None:
    prepared = (
        _prepared("left", 0),
        _prepared("right", 1),
    )
    prefits = (
        _prefit(prepared[0], 1.0),
        _prefit(prepared[1], 1.0),
    )
    harness = _JointProjectionHarness(
        (
            (_fit_result(prepared[0], 0.8), _fit_result(prepared[1], 0.9)),
            (_fit_result(prepared[0], 0.7), _fit_result(prepared[1], 0.8)),
        ),
        systematic_ids=("right",),
    )

    decisions = iter(
        (
            _passing_quality(),
            _passing_quality(),
            SimpleNamespace(
                passed=True,
                search_upgrade=False,
                reasons=(),
                profile_names=(),
                systematic_residual=False,
            ),
            SimpleNamespace(
                passed=False,
                search_upgrade=False,
                reasons=("systematic residual",),
                profile_names=(),
                systematic_residual=True,
            ),
            SimpleNamespace(
                passed=True,
                search_upgrade=False,
                reasons=(),
                profile_names=(),
                systematic_residual=False,
            ),
            SimpleNamespace(
                passed=False,
                search_upgrade=False,
                reasons=("systematic residual",),
                profile_names=(),
                systematic_residual=True,
            ),
        )
    )
    results = _fit_joint_group(
        prepared,
        prefits,
        run_joint_fit=harness.run_joint,
        assess_automatic_quality=lambda *_args: next(decisions),
        analyze_joint_searches=harness.analyze_joint,
    )

    assert len(harness.requests) == 2
    assert results[0].fit_result.uncertainty is harness.global_results[-1][0].uncertainty
    assert tuple(member.dataset_id for member in results[0].fit_result.uncertainty.member_residuals) == (
        "left",
        "right",
    )
    assert results[0].passed is True
    assert results[1].passed is False
    assert results[1].reason == "systematic residual"


def test_passed_prefits_join_the_refinement_whatever_their_objective_spread() -> None:
    """隔离只用阻断判定；预拟合目标值之间的差别不是阻断理由。

    第一份提示词 R6：只有提示项的结果判 PASSED、进入联合精修，隔离用同一套阻断判定。
    不同曲线的噪声和条纹不同，正确拟合的目标值本来就不一样：留出集 H2 seed11 的四条
    预拟合都通过质量门，目标值 0.5452/0.5790/0.5568/0.6657，旧规则按 median+3·MAD
    把 W4 隔离出去，而 W4 的真值处目标 0.6777 本身就高于那条 0.6108 的上限。
    """
    prepared = tuple(_prepared(f"W{index + 1}pt", index) for index in range(4))
    prefits = tuple(
        _prefit(item, objective) for item, objective in zip(prepared, (0.5452, 0.5790, 0.5568, 0.6657), strict=True)
    )

    assert joint_selection._automatic_isolation_reasons(prefits, _passing_quality) == (None, None, None, None)


def test_joint_refinement_profiles_the_roughness_its_quality_decisions_request() -> None:
    """联合精修的质量门要粗糙度 profile 时，必须在联合目标上算出来再判。

    以前联合报告固定 ``profiles=()``：贴近零或上限的共享粗糙度永远"剖面尚未解决"。
    留出集 H2 seed11 和短程两组批量里，正确的联合精修因此全部需复核。只请求成员
    判定点名的粗糙度，并映射到联合坐标；判定通过的成员不触发 profile。
    """
    prepared = (_prepared("left", 0), _prepared("right", 1))
    rules = sharing.automatic_sharing_rules(prepared, FIT_GROUP_ID, share_roughness=True)
    problem = compile_joint_problem(("left", "right"), tuple(item.problem for item in prepared), rules)
    shared = next(
        variable.name
        for variable in problem.global_variables
        if ParameterReference("left", "component.0.roughness_a") in variable.members
    )
    results = _joint_results_with_members(tuple(_fit_result(item, 1.0) for item in prepared))
    requests = []

    def analyze(_problem, _searches, _priors, **options):
        requests.append(options.get("profile_names", ()))
        return results

    def quality(item_problem, _result):
        first = len(requests) == 1
        if first and item_problem is prepared[0].problem:
            return SimpleNamespace(
                passed=False,
                reasons=("unresolved roughness profile: component.0.roughness_a",),
                search_upgrade=False,
                profile_names=("component.0.thickness_a", "component.0.roughness_a"),
            )
        return SimpleNamespace(passed=True, reasons=(), search_upgrade=False, profile_names=())

    _joint_results, _local, decisions = joint_selection._assess_automatic_joint_refinement(
        prepared,
        problem,
        (),
        cancelled=None,
        progress=None,
        assess_automatic_quality=quality,
        analyze_joint_searches=analyze,
    )

    assert requests == [(), (shared,)]
    assert all(decision.passed for decision in decisions)


def test_passed_joint_decisions_request_no_joint_profile() -> None:
    prepared = (_prepared("left", 0), _prepared("right", 1))
    problem = compile_joint_problem(("left", "right"), tuple(item.problem for item in prepared), ())
    results = _joint_results_with_members(tuple(_fit_result(item, 1.0) for item in prepared))
    requests = []

    def analyze(_problem, _searches, _priors, **options):
        requests.append(options.get("profile_names", ()))
        return results

    joint_selection._assess_automatic_joint_refinement(
        prepared,
        problem,
        (),
        cancelled=None,
        progress=None,
        assess_automatic_quality=lambda *_args: SimpleNamespace(
            passed=True, reasons=(), search_upgrade=False, profile_names=("component.0.roughness_a",)
        ),
        analyze_joint_searches=analyze,
    )

    assert requests == [()]


def test_quality_isolated_point_retries_with_joint_material_values_locked() -> None:
    prepared, prefits, joint_results = _quality_isolated_group()
    retried = []

    def retry(item, **_kwargs):
        retried.append(item)
        return fitting.AutomaticPreparedResult(
            item,
            _fit_result(item, 0.7),
            True,
            None,
        )

    results = _fit_joint_group(
        prepared,
        prefits,
        run_joint_fit=_stub_joint_searches,
        analyze_joint_searches=_constant_joint_analysis(joint_results),
        fit_automatic_prepared_dataset=retry,
    )

    assert tuple(item.dataset_id for item in retried) == ("isolated",)
    retry_settings = {setting.name: setting for setting in retried[0].updated_dataset.parameter_settings}
    assert tuple(
        (retry_settings[name].initial, retry_settings[name].locked)
        for name in (
            "component.0.density_scale",
            "component.1.density_scale",
        )
    ) == ((0.77, True), (0.77, True))
    automation = retried[0].updated_dataset.automation
    assert (
        automation.role,
        automation.status,
        automation.statistics_member,
        automation.reason,
        tuple(item.prepared.dataset_id for item in results),
        results[2].passed,
    ) == (
        AutomaticRole.ISOLATED_RETRY,
        AutomaticStatus.REFINING,
        False,
        "prefit quality failed: systematic residual",
        ("left", "middle", "isolated"),
        True,
    )


def test_isolated_group_expands_qualified_joint_checkpoints_to_input_order() -> None:
    prepared, prefits, joint_results = _quality_isolated_group()
    published = []

    def run_joint(request, *, checkpoint, **_kwargs):
        checkpoint(("left-checkpoint", "middle-checkpoint"))
        return _stub_joint_searches(request)

    def retry(item, **_kwargs):
        return fitting.AutomaticPreparedResult(
            item,
            _fit_result(item, 0.7),
            True,
            None,
        )

    _fit_joint_group(
        prepared,
        prefits,
        run_joint_fit=run_joint,
        analyze_joint_searches=_constant_joint_analysis(joint_results),
        fit_automatic_prepared_dataset=retry,
        checkpoint=published.append,
    )

    assert published == [
        ("left-checkpoint", "middle-checkpoint", None),
    ]


@pytest.mark.parametrize(
    "reason, confidence",
    (
        (
            "analysis_failed:count_weighting:FloatingPointError: bounded count sensitivity did not converge",
            ConfidenceClass.UNTRUSTED,
        ),
        ("distinct_equivalent_clusters", ConfidenceClass.MULTIPLE),
        ("profile_path_merge_failed", ConfidenceClass.MULTIPLE),
        ("primary_profile_open", ConfidenceClass.MULTIPLE),
        ("parameter boundary hit; distinct_equivalent_clusters", ConfidenceClass.MULTIPLE),
    ),
)
def test_locked_retry_cannot_clear_a_failed_free_diagnostic_or_multiple_solutions(reason, confidence) -> None:
    prepared, prefits, joint_results = _quality_isolated_group()
    fit = replace(prefits[2].fit_result, confidence=confidence, classification_evidence=(reason.split("; ")[-1],))
    prefits = (*prefits[:2], replace(prefits[2], reason=reason, fit_result=fit))

    def retry(item, **_kwargs):
        return fitting.AutomaticPreparedResult(item, _fit_result(item, 0.7), True, None)

    results = _fit_joint_group(
        prepared,
        prefits,
        run_joint_fit=_stub_joint_searches,
        analyze_joint_searches=_constant_joint_analysis(joint_results),
        fit_automatic_prepared_dataset=retry,
    )
    assert not results[2].passed
    assert reason in results[2].reason
    assert all(item.passed for item in results[:2])


def test_isolated_retry_review_combines_isolation_and_quality_reasons() -> None:
    prepared, prefits, joint_results = _quality_isolated_group()

    def retry(item, **_kwargs):
        return fitting.AutomaticPreparedResult(
            item,
            _fit_result(item, 0.7),
            False,
            "unresolved roughness profile: backing.roughness_a",
        )

    results = _fit_joint_group(
        prepared,
        prefits,
        run_joint_fit=_stub_joint_searches,
        analyze_joint_searches=_constant_joint_analysis(joint_results),
        fit_automatic_prepared_dataset=retry,
    )

    assert results[2].passed is False
    assert results[2].reason == (
        "prefit quality failed: systematic residual; unresolved roughness profile: backing.roughness_a"
    )


def test_isolated_retry_exception_returns_an_unpublishable_failure() -> None:
    prepared, prefits, joint_results = _quality_isolated_group()

    results = _fit_joint_group(
        prepared,
        prefits,
        run_joint_fit=_stub_joint_searches,
        analyze_joint_searches=_constant_joint_analysis(joint_results),
        fit_automatic_prepared_dataset=_raising_retry(RuntimeError("isolated solver failed")),
    )

    assert results[2].fit_result.best_candidate is None
    assert results[2].passed is False
    assert "isolated solver failed" in results[2].reason


@pytest.mark.parametrize(
    "error",
    (
        InterruptedError("cancelled"),
        SearchCancelled("cancelled"),
        type("WrappedInterrupted", (InterruptedError,), {})("cancelled"),
        type("WrappedSearchCancelled", (SearchCancelled,), {})("cancelled"),
    ),
    ids=(
        "interrupted",
        "search-cancelled",
        "interrupted-subclass",
        "search-cancelled-subclass",
    ),
)
def test_isolated_retry_propagates_cancellation(
    error: Exception,
) -> None:
    prepared, prefits, joint_results = _quality_isolated_group()

    with pytest.raises(type(error), match="cancelled"):
        _fit_joint_group(
            prepared,
            prefits,
            run_joint_fit=_stub_joint_searches,
            analyze_joint_searches=_constant_joint_analysis(joint_results),
            fit_automatic_prepared_dataset=_raising_retry(error),
        )


def test_insufficient_joint_members_preserve_qualified_independent_statistics() -> None:
    prepared = (
        _prepared("qualified", 0),
        _prepared("quality-failure", 1),
    )
    prefits = (
        _prefit(prepared[0], 1.0),
        _prefit(
            prepared[1],
            1.1,
            passed=False,
            reason="systematic residual",
        ),
    )
    results = _fit_joint_group(
        prepared,
        prefits,
    )

    assert results[0].passed and not results[1].passed
    assert "insufficient qualified points for joint refinement" in results[0].fit_result.warnings
    assert results[0].prepared.updated_dataset.automation.role is AutomaticRole.SINGLE
    assert results[1].prepared.updated_dataset.automation.role is (AutomaticRole.ISOLATED_RETRY)
    assert "systematic residual" in (results[1].prepared.updated_dataset.automation.reason)


def test_joint_beam_support_uses_requested_owners_even_when_layers_pass():
    angle = "instrument.footprint_spill_angle_deg"
    axes = (
        SimpleNamespace(name="other", members=(ParameterReference("right", angle),)),
        SimpleNamespace(name="beam", members=(ParameterReference("left", angle),)),
    )
    problem = SimpleNamespace(dataset_ids=("left", "right"), global_variables=axes)
    passed = SimpleNamespace(passed=True, profile_names=(angle,))
    empty = SimpleNamespace(passed=True, profile_names=())
    assert joint_selection._requested_joint_profiles(problem, (passed, empty)) == ("beam",)
    shared = SimpleNamespace(name="both", members=axes[0].members + axes[1].members)
    problem.global_variables = (shared,)
    assert joint_selection._requested_joint_profiles(problem, (passed, passed)) == ("both",)
