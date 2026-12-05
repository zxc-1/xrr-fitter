"""Automatic joint qualification and retry preparation."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from math import isfinite
from statistics import median

from xrr_fitter.model.analysis import FitResult
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus
from xrr_fitter.model.diagnostic_calibration import RESIDUAL_ADVISORY_CODES
from xrr_fitter.model.fitting import FitCheckpoint, FitSearchResult
from xrr_fitter.model.parameters import ParameterDefinition, ParameterFreedom, ParameterSetting, SharingRule
from xrr_fitter.model.progress import search_terminated_early

from .base import _scale_prior
from .common import (
    AutomaticPreparedResult,
    CancellationProbe,
    PreparedDatasetFit,
    ProgressCallback,
)
from .sharing import _automatic_material_occurrences


def _prefit_report_reason(report) -> str | None:
    if _residual_report_unavailable(report):
        return "prefit residual diagnostics unavailable"
    if report.diagnostics:
        return f"prefit effective diagnostic: {report.diagnostics[0].code}"
    if report.systematic_residual or report.residual_autocorrelation:
        return "prefit systematic residual"
    return None


def _prefit_isolation_reason(
    prefit: AutomaticPreparedResult,
) -> str | None:
    best = prefit.fit_result.best_candidate
    if best is None:
        return "prefit has no valid candidate"
    if not best.valid or not isfinite(best.objective):
        return "prefit candidate is invalid"
    physical = tuple(item for item in best.diagnostics if item.code not in RESIDUAL_ADVISORY_CODES)
    if physical:
        return f"prefit physical diagnostic: {physical[0].code}"
    reason = _prefit_report_reason(prefit.fit_result.uncertainty)
    if reason is not None:
        return reason
    if not prefit.passed:
        return f"prefit quality failed: {prefit.reason}"
    return None


def _mark_objective_outliers(
    prefits: tuple[AutomaticPreparedResult, ...],
    reasons: list[str | None],
) -> None:
    qualified = tuple(index for index, reason in enumerate(reasons) if reason is None)
    if len(qualified) < 3:
        return
    objectives = tuple(prefits[index].fit_result.best_candidate.objective for index in qualified)
    center = float(median(objectives))
    deviation = float(median(abs(value - center) for value in objectives))
    floor = prefits[qualified[0]].prepared.problem.config.confidence.equivalent_cost_floor
    limit = center + 3.0 * max(deviation, floor)
    for index, objective in zip(qualified, objectives, strict=True):
        if objective > limit:
            reasons[index] = f"prefit objective outlier: {objective:.17g} > {limit:.17g}"


def _automatic_isolation_reasons(
    prefits: tuple[AutomaticPreparedResult, ...],
) -> tuple[str | None, ...]:
    reasons = [_prefit_isolation_reason(prefit) for prefit in prefits]
    _mark_objective_outliers(prefits, reasons)
    return tuple(reasons)


def _automatic_role_prepared(
    prepared: PreparedDatasetFit,
    role: AutomaticRole,
    reason: str | None,
) -> PreparedDatasetFit:
    automation = replace(
        prepared.updated_dataset.automation,
        role=role,
        status=AutomaticStatus.REFINING,
        statistics_member=False,
        reason=reason,
    )
    return replace(
        prepared,
        updated_dataset=replace(
            prepared.updated_dataset,
            automation=automation,
        ),
    )


def _merged_settings(
    prepared: PreparedDatasetFit,
    replacements: dict[str, ParameterSetting],
) -> tuple[ParameterSetting, ...]:
    existing = {setting.name: setting for setting in prepared.updated_dataset.parameter_settings}
    existing.update(replacements)
    ordered_names = tuple(
        definition.name for definition in prepared.problem.parameter_definitions if definition.name in existing
    )
    return tuple(existing[name] for name in ordered_names)


def _recompiled_automatic_prepared(
    prepared: PreparedDatasetFit,
    settings: tuple[ParameterSetting, ...],
    *,
    compile_fit_problem: Callable,
) -> PreparedDatasetFit:
    problem = compile_fit_problem(
        prepared.problem.data,
        prepared.problem.structure,
        prepared.problem.instrument,
        prepared.problem.config,
        settings,
        prepared.problem.constraint_rules,
    )
    updated = replace(
        prepared.updated_dataset,
        parameter_settings=settings,
        scale_prior=_scale_prior(problem),
        last_valid_result=None,
        checkpoint=None,
    )
    return replace(prepared, updated_dataset=updated, problem=problem)


def _unlocked_joint_prepared(
    prepared: tuple[PreparedDatasetFit, ...],
    prefits: tuple[AutomaticPreparedResult, ...],
    rules: tuple[SharingRule, ...],
    *,
    compile_fit_problem: Callable,
) -> tuple[PreparedDatasetFit, ...]:
    names_by_dataset: dict[str, set[str]] = {}
    for rule in rules:
        for member in rule.members:
            names_by_dataset.setdefault(member.dataset_id, set()).add(member.parameter_name)
    values = []
    for item, prefit in zip(prepared, prefits, strict=True):
        best = prefit.fit_result.best_candidate
        if best is None or not best.valid:
            raise ValueError(f"joint prefit candidate is invalid: {item.dataset_id}")
        shared = frozenset(names_by_dataset.get(item.dataset_id, ()))
        accepted_shared = shared.intersection(item.accepted_absorption_names)
        # A joint consensus supplies the numerical start separately. The only
        # declaration update is releasing fixed absorption into its shared fit.
        replacements = {
            setting.name: replace(setting, freedom=ParameterFreedom.FREE)
            for setting in item.updated_dataset.parameter_settings
            if setting.name in accepted_shared and setting.locked
        }
        values.append(
            _recompiled_automatic_prepared(
                _automatic_role_prepared(item, AutomaticRole.JOINT, None),
                _merged_settings(item, replacements),
                compile_fit_problem=compile_fit_problem,
            )
        )
    return tuple(values)


def _residual_report_unavailable(report) -> bool:
    return report is None or report.systematic_residual is None or report.residual_autocorrelation is None


def _member_parameter_names(report, dataset_id):
    return {
        name
        for name, references in zip(report.correlation_names, report.parameter_members, strict=True)
        if any(reference.dataset_id == dataset_id for reference in references)
    }


def _member_quality_report(report, member, names):
    return replace(
        report,
        member_residuals=(member,),
        systematic_residual=member.systematic,
        residual_autocorrelation=member.autocorrelation,
        diagnostics=member.diagnostics,
        boundary_hits=tuple(name for name in report.boundary_hits if name in names),
        strong_correlations=tuple(row for row in report.strong_correlations if row[0] in names or row[1] in names),
        prior_conflicts=tuple(name for name in report.prior_conflicts if name in names),
    )


def _joint_member_quality_result(result: FitResult, dataset_id: str) -> FitResult:
    """Project only the member's quality flags; preserve the joint evidence owner.

    This operation-local view is not an independent-fit analysis request. Its
    covariance and numerical axes remain joint, without pretending to estimate
    a new local optimum or running a different null family.
    """
    report = result.uncertainty
    if report is None:
        return result
    members = tuple(member for member in report.member_residuals if member.dataset_id == dataset_id)
    if len(members) != 1 or report.parameter_members is None:
        raise ValueError("joint quality projection requires one owned member and a parameter-member axis")
    names = _member_parameter_names(report, dataset_id)
    return replace(result, uncertainty=_member_quality_report(report, members[0], names))


def _local_quality_results(prepared, searches, joint_results, analysis_request, run_analysis, cancelled, progress):
    results = []
    for item, search, joint_result in zip(prepared, searches, joint_results, strict=True):
        if item.problem.config.noise_model == "poisson":
            results.append(_joint_member_quality_result(joint_result, item.dataset_id))
        else:
            results.append(
                run_analysis(
                    analysis_request(
                        item.dataset_id,
                        item.problem,
                        search,
                        profile_names=(),
                        bootstrap_enabled=False,
                        parameter_priors=item.updated_dataset.parameter_priors,
                    ),
                    cancelled=cancelled,
                    progress=progress,
                )
            )
    return tuple(results)


def _run_automatic_joint_refinement(
    prepared: tuple[PreparedDatasetFit, ...],
    rules: tuple[SharingRule, ...],
    candidates_by_dataset: dict[str, object],
    *,
    progress: ProgressCallback | None,
    cancelled: CancellationProbe | None,
    checkpoint: Callable[[tuple[FitCheckpoint, ...]], None] | None,
    compile_joint_problem: Callable,
    consensus_joint_vector: Callable,
    joint_fit_request: Callable,
    run_joint_fit: Callable,
    analysis_request: Callable,
    run_analysis: Callable,
    assess_automatic_quality: Callable,
    analyze_joint_searches: Callable,
) -> tuple[
    object,
    tuple[FitSearchResult, ...],
    tuple[FitResult, ...],
    tuple[FitResult, ...],
    tuple[object, ...],
]:
    problem = compile_joint_problem(
        tuple(item.dataset_id for item in prepared),
        tuple(item.problem for item in prepared),
        rules,
    )
    initial = consensus_joint_vector(problem, candidates_by_dataset)
    searches = run_joint_fit(
        joint_fit_request(problem, initial_unit_vector=initial),
        cancelled=cancelled,
        progress=progress,
        checkpoint=checkpoint,
    )
    return (
        problem,
        searches,
        *_assess_automatic_joint_refinement(
            prepared,
            problem,
            searches,
            cancelled=cancelled,
            progress=progress,
            analysis_request=analysis_request,
            run_analysis=run_analysis,
            assess_automatic_quality=assess_automatic_quality,
            analyze_joint_searches=analyze_joint_searches,
        ),
    )


def _assess_automatic_joint_refinement(
    prepared,
    problem,
    searches,
    *,
    cancelled,
    progress,
    analysis_request,
    run_analysis,
    assess_automatic_quality,
    analyze_joint_searches,
):
    joint_results = analyze_joint_searches(
        problem,
        searches,
        tuple(item.updated_dataset.parameter_priors for item in prepared),
        cancelled=cancelled,
        progress=progress,
    )
    local_results = _local_quality_results(
        prepared,
        searches,
        joint_results,
        analysis_request,
        run_analysis,
        cancelled,
        progress,
    )
    decisions = tuple(
        assess_automatic_quality(item.problem, result) for item, result in zip(prepared, local_results, strict=True)
    )
    return joint_results, local_results, decisions


def _joint_result_conflicts(
    prepared: tuple[PreparedDatasetFit, ...],
    prefits: tuple[AutomaticPreparedResult, ...],
    joint_results: tuple[FitResult, ...],
    local_results: tuple[FitResult, ...],
) -> bool:
    for item, prefit, result, local_result in zip(
        prepared,
        prefits,
        joint_results,
        local_results,
        strict=True,
    ):
        prefit_best = prefit.fit_result.best_candidate
        joint_best = result.best_candidate
        if prefit_best is None or joint_best is None or not joint_best.valid:
            return True
        thresholds = item.problem.config.confidence
        allowed = max(
            abs(prefit_best.objective) * thresholds.equivalent_cost_fraction,
            thresholds.equivalent_cost_floor,
        )
        report = local_result.uncertainty
        residual_failed = (
            _residual_report_unavailable(report) or report.systematic_residual or report.residual_autocorrelation
        )
        if joint_best.objective > prefit_best.objective + allowed or residual_failed:
            return True
    return False


def _automatic_joint_result(
    prepared: PreparedDatasetFit,
    result: FitResult,
    decision: object,
) -> AutomaticPreparedResult:
    if search_terminated_early(result.skipped_stages):
        reason = f"incomplete search: skipped stages {', '.join(result.skipped_stages)}"
        return AutomaticPreparedResult(prepared, result, False, reason)
    reason = None if decision.passed else "; ".join(decision.reasons)
    if not decision.passed and not reason:
        reason = "automatic quality review required"
    return AutomaticPreparedResult(prepared, result, decision.passed, reason)


def _material_name_by_path(
    prepared: PreparedDatasetFit,
) -> dict[str, str]:
    return {path: material.name for path, material in _automatic_material_occurrences(prepared)}


def _accepted_material_values(
    results: tuple[AutomaticPreparedResult, ...],
    material_rules: tuple[SharingRule, ...],
) -> dict[tuple[str, str], float]:
    donors = {result.prepared.dataset_id: result for result in results if _qualified_material_donor(result)}
    values = {}
    for rule in material_rules:
        if any(member.dataset_id not in donors for member in rule.members):
            continue
        member = rule.members[0]
        donor = donors[member.dataset_id]
        parameter = next(
            value for value in donor.fit_result.best_candidate.parameters if value.name == member.parameter_name
        )
        path, family = member.parameter_name.rsplit(".", 1)
        material_name = _material_name_by_path(donor.prepared)[path]
        values[(material_name, family)] = parameter.value
    return values


def _qualified_material_donor(donor: AutomaticPreparedResult) -> bool:
    result = donor.fit_result
    best = result.best_candidate
    return donor.passed and best is not None and best.valid and not search_terminated_early(result.skipped_stages)


def _compatible_material_lock(
    definition: ParameterDefinition, setting: ParameterSetting | None, value: float
) -> ParameterSetting | None:
    if definition.constrained or not definition.lower <= value <= definition.upper:
        return None
    if setting is None:
        return ParameterSetting(definition.name, value, definition.lower, definition.upper, ParameterFreedom.FIXED)
    if setting.freedom is not ParameterFreedom.FREE or not setting.lower <= value <= setting.upper:
        return None
    return replace(setting, initial=value, freedom=ParameterFreedom.FIXED)


def _isolated_material_locks(
    prepared: PreparedDatasetFit, material_values: dict[tuple[str, str], float]
) -> dict[str, ParameterSetting]:
    definitions = {definition.name: definition for definition in prepared.problem.parameter_definitions}
    declared = {setting.name: setting for setting in prepared.updated_dataset.parameter_settings}
    replacements = {}
    for path, material in _automatic_material_occurrences(prepared):
        for family in ("density_scale", "sld_real_a2", "sld_imag_a2"):
            value = material_values.get((material.name, family))
            name = f"{path}.{family}"
            if value is None or name not in definitions:
                continue
            lock = _compatible_material_lock(definitions[name], declared.get(name), value)
            if lock is not None:
                replacements[name] = lock
    return replacements


def _locked_material_prepared(
    prepared: PreparedDatasetFit,
    material_values: dict[tuple[str, str], float],
    reason: str,
    *,
    compile_fit_problem: Callable,
) -> PreparedDatasetFit:
    isolated = _automatic_role_prepared(
        prepared,
        AutomaticRole.ISOLATED_RETRY,
        reason,
    )
    replacements = _isolated_material_locks(isolated, material_values)
    if not replacements:
        return replace(isolated, updated_dataset=replace(isolated.updated_dataset, checkpoint=None))
    return _recompiled_automatic_prepared(
        isolated,
        _merged_settings(isolated, replacements),
        compile_fit_problem=compile_fit_problem,
    )


def _insufficient_joint_results(
    prepared: tuple[PreparedDatasetFit, ...],
    prefits: tuple[AutomaticPreparedResult, ...],
    isolation_reasons: tuple[str | None, ...],
) -> tuple[AutomaticPreparedResult, ...]:
    reason = "insufficient qualified points for joint refinement"
    values = []
    for item, prefit, isolation_reason in zip(
        prepared,
        prefits,
        isolation_reasons,
        strict=True,
    ):
        role = AutomaticRole.ISOLATED_RETRY if isolation_reason is not None else AutomaticRole.JOINT
        updated = _automatic_role_prepared(item, role, isolation_reason)
        values.append(AutomaticPreparedResult(updated, prefit.fit_result, False, reason))
    return tuple(values)


def _validated_automatic_joint_inputs(
    prepared: tuple[PreparedDatasetFit, ...],
    prefits: tuple[AutomaticPreparedResult, ...],
    fit_group_id: str,
) -> tuple[
    tuple[PreparedDatasetFit, ...],
    tuple[AutomaticPreparedResult, ...],
]:
    values = tuple(prepared)
    prefit_values = tuple(prefits)
    if not fit_group_id.strip():
        raise ValueError("fit_group_id must not be empty")
    if len(values) != len(prefit_values) or not values:
        raise ValueError("automatic joint inputs must be nonempty and aligned")
    if any(item.dataset_id != prefit.prepared.dataset_id for item, prefit in zip(values, prefit_values, strict=True)):
        raise ValueError("automatic joint dataset order mismatch")
    return values, prefit_values


def _material_only_rules(
    rules: tuple[SharingRule, ...],
) -> tuple[SharingRule, ...]:
    return tuple(
        rule for rule in rules if not any(member.parameter_name.endswith("roughness_a") for member in rule.members)
    )


def _best_candidates_by_dataset(
    prepared: tuple[PreparedDatasetFit, ...],
    results: tuple[FitResult, ...],
) -> dict[str, object]:
    return {item.dataset_id: result.best_candidate for item, result in zip(prepared, results, strict=True)}
