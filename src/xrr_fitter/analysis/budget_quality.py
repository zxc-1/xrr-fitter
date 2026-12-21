"""Require independent, budget-owned evidence for a solver that stopped at its limit."""

from xrr_fitter.analysis.classification import converged_numerical_witness
from xrr_fitter.model.fitting import candidate_selection_objective, final_summary
from xrr_fitter.model.search import evaluation_budget_exhausted


def unstable_budget_limit(result):
    best = result.best_candidate
    if not evaluation_budget_exhausted(best.stop_reason):
        return False
    if result.uncertainty.parameter_members is not None:
        # A matching local projection cannot certify the other joint dimensions.
        return "optimizer_budget_exhausted_stable" not in result.classification_evidence
    candidates = _final_candidates(result)
    winner = next((i for i, item in enumerate(candidates) if item.candidate_id == best.candidate_id), None)
    return winner is None or not _converged_witness(candidates, winner)


def _final_candidates(result):
    summary = final_summary(result.stage_summaries)
    final_ids = summary.candidate_ids if summary else ()
    return tuple(item for item in result.candidates if item.candidate_id in final_ids)


def _owned_converged_evidence(candidate):
    return any(
        evidence.stop_reason == candidate.stop_reason
        and any(
            allocation.candidate_id == candidate.candidate_id and allocation.nfev > 0
            for allocation in evidence.budget_allocations
        )
        for evidence in getattr(candidate, "search_evidence", ())
    )


def _optimizer_seeds(candidate):
    return {evidence.seed for evidence in candidate.search_evidence if evidence.budget_allocations}


def _independent_witness(best, candidate):
    return (
        candidate.candidate_id != best.candidate_id
        and _owned_converged_evidence(candidate)
        and _optimizer_seeds(candidate).isdisjoint(_optimizer_seeds(best))
    )


def _converged_witness(candidates, winner):
    best = candidates[winner]
    if not _owned_converged_evidence(best):
        return False
    eligible = (
        best,
        *(
            candidate
            for index, candidate in enumerate(candidates)
            if index != winner and _independent_witness(best, candidate)
        ),
    )
    return converged_numerical_witness(
        tuple(item.unit_vector for item in eligible),
        tuple(candidate_selection_objective(item) for item in eligible),
        tuple(item.valid for item in eligible),
        tuple(item.stop_reason for item in eligible),
        0,
    )
