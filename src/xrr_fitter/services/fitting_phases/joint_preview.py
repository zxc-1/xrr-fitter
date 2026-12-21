"""Accept a prefit for a joint trial without certifying the result for statistics."""

from collections.abc import Callable
from dataclasses import replace

from xrr_fitter.model.analysis import ConfidenceClass, FitResult
from xrr_fitter.model.data import has_count_observations
from xrr_fitter.model.fitting import FitCandidate, final_summary
from xrr_fitter.model.provenance import residual_owner_sha256

from .common import AutomaticPreparedResult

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


def _record_matches(record, best):
    return (
        record.candidate_origin == best.candidate_id
        and record.stop_reason == best.stop_reason
        and record.optimizer_nfev == best.nfev > 0
    )


def _preview_solver_record(result: FitResult, best: FitCandidate) -> bool:
    if not best.search_evidence:
        return False
    record = best.search_evidence[-1]
    # Multistart retains the first winner but charges its work to local only.
    stages = (s for s in result.stage_summaries if s.stage in DIRECT_STAGES)
    return _record_matches(record, best) and any(record in s.search_evidence for s in stages)


def _preview_layout(result: FitResult, best: FitCandidate) -> bool:
    expected = tuple(d.name for d in result.parameter_definitions)
    return tuple(p.name for p in best.parameters) == expected


def _preview_converged(best: FitCandidate) -> bool:
    if not best.unit_vector.size:
        return best.stop_reason == "no_free_parameters"
    return best.stop_reason in CONVERGED_STOPS


def _global_preview_record(result, stage, best, config):
    if config.batch_fit_mode != "auto-joint" or not config.skip_profiles:
        return False
    prefix = tuple(s.stage for s in result.stage_summaries if s.stage != "uncertainty")
    if prefix != tuple("ABCDE"):
        return False
    ids = tuple(f"E-{index}" for index in range(config.final_seed_count))
    return _complete_ensemble(result, stage, ids) and _global_lineage(stage, best)


def _complete_ensemble(result, stage, ids):
    if stage.candidate_ids != ids:
        return False
    return tuple(c.candidate_id for c in result.candidates if c.candidate_id in ids) == ids


def _global_lineage(stage, best):
    records = tuple(e for e in stage.search_evidence if e.candidate_origin == best.candidate_id)
    if records != best.search_evidence or not records:
        return False
    # A global winner can come from any restart, not necessarily the last one.
    return _owned_allocations(records, best) and _has_converged_call(records, best.stop_reason)


def _has_converged_call(records, reason):
    return any(e.stop_reason == reason and e.optimizer_nfev > 0 for e in records)


def _owned_allocations(records, best):
    allocations = tuple(a for e in records for a in e.budget_allocations)
    if not all(a.lineage_id == best.candidate_id for a in allocations):
        return False
    # The candidate also includes full-grid review evaluations.
    return 0 < sum(a.nfev for a in allocations) <= best.nfev


def _preview_winner(result: FitResult, config) -> bool:
    stage = final_summary(result.stage_summaries)
    best = result.best_candidate
    if stage is None or result.skipped_stages:
        return False
    if best is None or not best.valid or len(stage.candidate_ids) != len(stage.stop_reasons):
        return False
    stops = dict(zip(stage.candidate_ids, stage.stop_reasons, strict=True))
    if stops.get(best.candidate_id) != best.stop_reason or not _preview_converged(best):
        return False
    return _preview_layout(result, best) and _owned_solver(result, stage, best, config)


def _owned_solver(result, stage, best, config):
    if stage.stage in DIRECT_STAGES:
        return _preview_solver_record(result, best)
    return _global_preview_record(result, stage, best, config)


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
        and _preview_winner(result, prefit.prepared.problem.config)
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
