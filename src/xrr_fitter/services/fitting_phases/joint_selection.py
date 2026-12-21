"""Automatic joint qualification and retry preparation.

There are three different decisions here. An independent point may supply a
start to a joint trial, the joint analysis decides which projections pass,
and only a shared material supported by all its owners may be used in a retry.
The first decision never edits the other two or the saved prefit evidence.

For a direct refinement the final ensemble can include earlier work. Check
the optimizer record against its originating stage, but use the terminal
ensemble to check selection and the report to check residual ownership.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from xrr_fitter.model.analysis import ConfidenceClass, FitResult
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus
from xrr_fitter.model.data import has_count_observations
from xrr_fitter.model.fitting import FitCandidate, FitCheckpoint, FitSearchResult, final_summary
from xrr_fitter.model.parameters import ParameterDefinition, ParameterFreedom, ParameterSetting, SharingRule
from xrr_fitter.model.progress import search_terminated_early
from xrr_fitter.model.provenance import residual_owner_sha256

from .base import _scale_prior
from .common import (
    AutomaticPreparedResult,
    CancellationProbe,
    PreparedDatasetFit,
    ProgressCallback,
)
from .sharing import MaterialKey, _material_keys, _validate_periodic_group

PREVIEW_GAPS = frozenset({"profiles_skipped", "insufficient_cluster_support"})
DIRECT_STAGES = {"local", "multistart"}
CONVERGED_STOPS = {
    "`ftol` termination condition is satisfied.",
    "`xtol` termination condition is satisfied.",
    "`gtol` termination condition is satisfied.",
    "Both `ftol` and `xtol` termination conditions are satisfied.",
}


def _only_preview_gaps(prefit: AutomaticPreparedResult, reasons: tuple[str, ...]) -> bool:
    # Both the original decision and the recheck must describe the same review.
    # Two starts in one cluster are supporting evidence, not another blocker.
    evidence = set(prefit.fit_result.classification_evidence) - {"two_seed_cluster_support"}
    return (
        not prefit.passed
        and prefit.reason == "; ".join(reasons)
        and set(reasons) == evidence
        and bool(evidence)
        and evidence <= PREVIEW_GAPS
    )


def _preview_solver_record(result: FitResult, best: FitCandidate) -> bool:
    if not best.search_evidence:
        return False
    record = best.search_evidence[-1]
    # Multistart retains the first winner but charges its work to local only.
    stages = (s for s in result.stage_summaries if s.stage in DIRECT_STAGES)
    return (
        record.candidate_origin == best.candidate_id
        and record.stop_reason == best.stop_reason
        and record.optimizer_nfev == best.nfev > 0
        and any(record in s.search_evidence for s in stages)
    )


def _preview_layout(result: FitResult, best: FitCandidate) -> bool:
    expected = tuple(d.name for d in result.parameter_definitions)
    return tuple(p.name for p in best.parameters) == expected


def _preview_converged(best: FitCandidate) -> bool:
    if not best.unit_vector.size:
        return best.stop_reason == "no_free_parameters"
    return best.stop_reason in CONVERGED_STOPS


def _direct_preview_winner(result: FitResult) -> bool:
    stage = final_summary(result.stage_summaries)
    best = result.best_candidate
    if stage is None or stage.stage not in DIRECT_STAGES or result.skipped_stages:
        return False
    if best is None or not best.valid or len(stage.candidate_ids) != len(stage.stop_reasons):
        return False
    stops = dict(zip(stage.candidate_ids, stage.stop_reasons, strict=True))
    return (
        stops.get(best.candidate_id) == best.stop_reason
        and _preview_converged(best)
        and _preview_layout(result, best)
        and _preview_solver_record(result, best)
    )


def _owned_preview_report(prefit: AutomaticPreparedResult) -> bool:
    result = prefit.fit_result
    report = result.uncertainty
    best = result.best_candidate
    prepared = prefit.prepared
    if report.parameter_members is not None or len(report.member_residuals) != 1:
        return False
    member = report.member_residuals[0]
    return (
        report.candidate_id == best.candidate_id
        and member.dataset_id == prepared.dataset_id
        and member.owner_sha256 == residual_owner_sha256(prepared.problem, best, prepared.dataset_id)
    )


def _preview_eligible(prefit: AutomaticPreparedResult, reasons: tuple[str, ...]) -> bool:
    result = prefit.fit_result
    return (
        _only_preview_gaps(prefit, reasons)
        and result.confidence is not ConfidenceClass.MULTIPLE
        and result.parameter_definitions == prefit.prepared.problem.parameter_definitions
        and _direct_preview_winner(result)
        and _owned_preview_report(prefit)
    )


def _preview_count_concerns(prefit: AutomaticPreparedResult, assess_quality: Callable) -> tuple[str, ...]:
    problem = prefit.prepared.problem
    if problem.config.noise_model != "robust_log" or not has_count_observations(problem.data):
        return ()
    # Count sensitivity runs only after other blockers clear. Suppress the two
    # gaps for this diagnostic alone, never for publication or donor selection.
    result = prefit.fit_result
    evidence = tuple(code for code in result.classification_evidence if code not in PREVIEW_GAPS)
    decision = assess_quality(problem, replace(result, classification_evidence=evidence))
    if decision.passed:
        return decision.reasons
    return decision.reasons or ("automatic quality review required",)


def _prefit_isolation_reason(prefit: AutomaticPreparedResult, assess_quality: Callable) -> str | None:
    if _residual_report_unavailable(prefit.fit_result.uncertainty):
        return "prefit residual diagnostics unavailable"
    decision = assess_quality(prefit.prepared.problem, prefit.fit_result)
    if not decision.passed:
        reasons = decision.reasons
        if _preview_eligible(prefit, reasons):
            concerns = _preview_count_concerns(prefit, assess_quality)
            if not concerns:
                return None
            reasons = (*reasons, *concerns)
        return "prefit quality failed: " + "; ".join(reasons)
    if not prefit.passed:
        return f"prefit quality failed: {prefit.reason}"
    return None


def _automatic_isolation_reasons(
    prefits: tuple[AutomaticPreparedResult, ...],
    assess_quality: Callable,
) -> tuple[str | None, ...]:
    """Select joint trial inputs without upgrading a preview's publication status.

    Objectives of different curves are not comparable: their noise draws, count
    levels and fringe content differ, so correct fits in one batch spread far more
    than a median-absolute-deviation band of three or four members suggests. A
    wrong basin is rejected by its own residual and multi-solution evidence.
    """
    return tuple(_prefit_isolation_reason(prefit, assess_quality) for prefit in prefits)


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
    values = []
    for item, prefit in zip(prepared, prefits, strict=True):
        best = prefit.fit_result.best_candidate
        if best is None or not best.valid:
            raise ValueError(f"joint prefit candidate is invalid: {item.dataset_id}")
        unlocked = _recompiled_automatic_prepared(
            _automatic_role_prepared(item, AutomaticRole.JOINT, None),
            item.updated_dataset.parameter_settings,
            compile_fit_problem=compile_fit_problem,
        )
        # The conflict check compares each member with its prefit on the same objective.
        problem = replace(unlocked.problem, weights=prefit.prepared.problem.weights)
        values.append(replace(unlocked, problem=problem))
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


def _local_quality_results(prepared, joint_results):
    """Keep global classification and covariance ownership for every noise model."""
    results = []
    for item, joint_result in zip(prepared, joint_results, strict=True):
        best = joint_result.best_candidate
        if best is None or not best.valid or joint_result.uncertainty is None:
            results.append(joint_result)
        else:
            results.append(_joint_member_quality_result(joint_result, item.dataset_id))
    return tuple(results)


def _run_automatic_joint_refinement(
    prepared: tuple[PreparedDatasetFit, ...],
    rules: tuple[SharingRule, ...],
    candidates_by_dataset: dict[str, object],
    *,
    resume=None,
    progress: ProgressCallback | None,
    cancelled: CancellationProbe | None,
    checkpoint: Callable[[tuple[FitCheckpoint, ...]], None] | None,
    compile_joint_problem: Callable,
    consensus_joint_vector: Callable,
    joint_fit_request: Callable,
    run_joint_fit: Callable,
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
    if resume is not None:
        if problem.layout_fingerprint != resume[0].joint_layout_fingerprint:
            problem = compile_joint_problem(problem.dataset_ids, problem.problems, _material_only_rules(rules))
        request = joint_fit_request(problem, resume_checkpoints=resume)
    else:
        request = joint_fit_request(problem, initial_unit_vector=consensus_joint_vector(problem, candidates_by_dataset))
    searches = run_joint_fit(
        request,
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
            assess_automatic_quality=assess_automatic_quality,
            analyze_joint_searches=analyze_joint_searches,
        ),
    )


def _decision_profile_requests(problem, decisions) -> set[tuple[str, str]]:
    return {
        (dataset_id, name)
        for dataset_id, decision in zip(problem.dataset_ids, decisions, strict=True)
        for name in decision.profile_names
        if name == "instrument.footprint_spill_angle_deg" or (not decision.passed and name.endswith("roughness_a"))
    }


def _requested_joint_profiles(problem, decisions) -> tuple[str, ...]:
    """Map blocking roughness checks and advisory footprint requests to their actual joint owners."""
    requested = _decision_profile_requests(problem, decisions)
    return tuple(
        variable.name
        for variable in problem.global_variables
        if any((member.dataset_id, member.parameter_name) in requested for member in variable.members)
    )


def _assess_automatic_joint_refinement(
    prepared,
    problem,
    searches,
    *,
    cancelled,
    progress,
    assess_automatic_quality,
    analyze_joint_searches,
):
    priors = tuple(item.updated_dataset.parameter_priors for item in prepared)
    analysis_options = {"cancelled": cancelled, "progress": progress}
    joint_results = analyze_joint_searches(problem, searches, priors, **analysis_options)
    local_results = _local_quality_results(prepared, joint_results)
    decisions = tuple(
        assess_automatic_quality(item.problem, result) for item, result in zip(prepared, local_results, strict=True)
    )
    names = _requested_joint_profiles(problem, decisions)
    if not names or any(member.config.skip_profiles for member in problem.problems):
        return joint_results, local_results, decisions
    joint_results = analyze_joint_searches(problem, searches, priors, profile_names=names, **analysis_options)
    local_results = _local_quality_results(prepared, joint_results)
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


def _accepted_material_values(
    results: tuple[AutomaticPreparedResult, ...],
    material_rules: tuple[SharingRule, ...],
) -> dict[MaterialKey, float]:
    donors = {result.prepared.dataset_id: result for result in results if _qualified_material_donor(result)}
    keys = {dataset_id: _material_keys(donor.prepared) for dataset_id, donor in donors.items()}
    values = {}
    for rule in material_rules:
        if any(member.dataset_id not in donors for member in rule.members):
            continue
        member = rule.members[0]
        donor = donors[member.dataset_id]
        parameter = next(
            value for value in donor.fit_result.best_candidate.parameters if value.name == member.parameter_name
        )
        values[keys[member.dataset_id][member.parameter_name]] = parameter.value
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
    prepared: PreparedDatasetFit, material_values: dict[MaterialKey, float]
) -> dict[str, ParameterSetting]:
    definitions = {definition.name: definition for definition in prepared.problem.parameter_definitions}
    declared = {setting.name: setting for setting in prepared.updated_dataset.parameter_settings}
    replacements = {}
    for name, key in _material_keys(prepared).items():
        value = material_values.get(key)
        if value is None or name not in definitions:
            continue
        lock = _compatible_material_lock(definitions[name], declared.get(name), value)
        if lock is not None:
            replacements[name] = lock
    return replacements


def _locked_material_prepared(
    prepared: PreparedDatasetFit,
    material_values: dict[MaterialKey, float],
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
        role = AutomaticRole.ISOLATED_RETRY if isolation_reason is not None else AutomaticRole.SINGLE
        updated = _automatic_role_prepared(item, role, isolation_reason)
        passed = prefit.passed and isolation_reason is None
        result = replace(prefit.fit_result, warnings=(*prefit.fit_result.warnings, reason))
        values.append(AutomaticPreparedResult(updated, result, passed, None if passed else reason))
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
    _validate_periodic_group(values)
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
