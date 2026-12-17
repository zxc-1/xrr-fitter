"""Re-estimate all independent final candidates under fixed count precision weights."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from xrr_fitter.evaluation import region_weights
from xrr_fitter.fit.candidates import best_candidate_index, candidate_from_evaluation
from xrr_fitter.fit.local_budget import optimizer_evidence
from xrr_fitter.fit.local_search import SearchCancelled, solve_local
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.stages import _summary
from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.model.data import has_count_observations
from xrr_fitter.model.provenance import fit_search_provenance_sha256

COUNT_REFIT_SUFFIX = "-count-refit"
COUNT_REFINEMENT = "计数数据复核，已按邻点计数估计精度并重新拟合全部最终候选。"


def supports_count_refinement(problem):
    data = problem.data
    return (
        problem.config.noise_model == "robust_log"
        and data.intensity_sigma_raw is None
        and data.intensity_sigma_normalized is None
        and has_count_observations(data)
    )


def _allocations(candidate):
    for evidence in candidate.search_evidence:
        yield from evidence.budget_allocations


def _already_refined(search):
    return any(
        allocation.candidate_id == item.candidate_id + COUNT_REFIT_SUFFIX
        for item in search.candidates
        for allocation in _allocations(item)
    )


def restore_count_weights(problem, dataset):
    """Rebuild the saved objective from optimizer records or a joint projection."""
    if dataset.automation.role not in (AutomaticRole.SINGLE, AutomaticRole.JOINT):
        return problem
    source = dataset.checkpoint if dataset.checkpoint is not None else dataset.last_valid_result
    if source is None:
        return problem
    if _already_refined(source):
        return count_precision_problem(problem)
    if dataset.checkpoint is not None or dataset.automation.role != AutomaticRole.JOINT:
        return problem
    # Joint projection replaces independent optimizer lineages. Only accept a
    # weighting that can be reconstructed exactly from this member's data.
    if np.array_equal(problem.weights, source.region_weights):
        return problem
    if supports_count_refinement(problem):
        revised = count_precision_problem(problem)
        if np.array_equal(revised.weights, source.region_weights):
            return revised
    raise ValueError("joint result weights do not match the reconstructed objective")


def count_precision_problem(problem):
    """Geometric mean of equal log precision and approximate counting precision.

    Neighbours exclude the response whose residual they weight. The measured
    floor keeps zero-count regions represented. Preserve total quadratic mass.
    """
    data = problem.data
    mask = data.fit_mask
    observed = data.intensity_normalized[mask]
    if not supports_count_refinement(problem):
        raise ValueError("count refinement requires multiple robust-log observations")
    proxy = np.empty_like(observed)
    proxy[0], proxy[-1] = observed[1], observed[-2]
    proxy[1:-1] = 0.5 * observed[:-2] + 0.5 * observed[2:]
    base = region_weights(problem.region_labels[mask])
    weighted = base * (proxy + data.r_floor) ** 0.25
    weights = np.zeros_like(problem.weights)
    weights[mask] = weighted * (np.linalg.norm(base) / np.linalg.norm(weighted))
    return replace(problem, weights=weights)


def _unused(candidate):
    origin = candidate.candidate_id
    prefixes = (f"{origin}-local-", f"{origin}-restart-")
    return sum(
        item.max_nfev - item.nfev
        for item in dict.fromkeys(_allocations(candidate))
        if item.lineage_id == origin and item.candidate_id.startswith(prefixes)
    )


def _resolution_probes(problem, unit):
    # Symmetric broadening has zero first derivative at zero width. A step of
    # eps**(1/4) resolves a second-order change of order sqrt(eps) in unit space.
    step = np.finfo(float).eps ** 0.25
    for index, axis in enumerate(problem.variables):
        if axis.name != "instrument.relative_sigma":
            continue
        for change in (step, -step):
            probe = unit.copy()
            probe[index] += change
            if 0.0 <= probe[index] <= 1.0:
                yield probe


def _poll(cancelled):
    if cancelled is not None and cancelled():
        raise SearchCancelled("search cancelled")


def _improving_probe(problem, solved, probes, cancelled):
    start, best = None, solved.evaluation.objective
    for probe in probes:
        _poll(cancelled)
        point = evaluate_vector(problem, probe)
        _poll(cancelled)
        if point.valid and point.objective < best:
            start, best = probe, point.objective
    return start, best


def _solve_count(problem, unit, maximum, cancelled):
    solved = solve_local(problem, unit, max_nfev=maximum, cancelled=cancelled, method="dogbox")
    probes = tuple(_resolution_probes(problem, solved.unit_vector))
    spent = solved.nfev + len(probes)
    if not probes or spent >= maximum or not solved.evaluation.valid:
        return solved
    start, best = _improving_probe(problem, solved, probes, cancelled)
    if start is None:
        return replace(solved, nfev=spent)
    trial = solve_local(problem, start, max_nfev=maximum - spent, cancelled=cancelled, method="dogbox")
    chosen = trial if trial.evaluation.valid and trial.evaluation.objective <= best else solved
    return replace(chosen, stop_reason="resolution_probe:" + chosen.stop_reason, nfev=spent + trial.nfev)


def _refine(problem, old, cancelled):
    maximum = min(_unused(old), problem.config.budget.local_min_nfev)
    solved = _solve_count(problem, old.unit_vector, maximum, cancelled)
    rounds = (item.round_index for item in _allocations(old))
    name = old.candidate_id
    evidence = optimizer_evidence(
        name, old.search_evidence[-1].seed, name + COUNT_REFIT_SUFFIX, maximum, solved, max(rounds) + 1
    )
    new = candidate_from_evaluation(
        problem,
        solved.unit_vector,
        solved.evaluation,
        name,
        old.seed_index,
        f"count_refit:{solved.stop_reason}",
        old.nfev + solved.nfev,
    )
    return replace(new, search_evidence=(*old.search_evidence, evidence))


def _rescore(problem, candidate):
    evaluation = evaluate_vector(problem, candidate.unit_vector)
    updated = candidate_from_evaluation(
        problem,
        candidate.unit_vector,
        evaluation,
        candidate.candidate_id,
        candidate.seed_index,
        candidate.stop_reason,
        candidate.nfev + 1,
    )
    return replace(updated, search_evidence=candidate.search_evidence)


def _eligible_final(problem, search):
    if search.terminated_early or not search.stage_summaries or search.stage_summaries[-1].stage != "E":
        return ()
    ids = search.stage_summaries[-1].candidate_ids
    final = tuple(item for item in search.candidates if item.candidate_id in ids)
    if not len(final) == len(ids) == problem.config.final_seed_count:
        return ()
    if any(not row.valid or _unused(row) < 1 for row in final):
        return ()
    return ids


def _rebuild_search(revised, search, candidates, ids):
    by_id = {item.candidate_id: item for item in candidates}
    summaries = tuple(
        stage if stage.stage == "A" else _summary(stage.stage, tuple(by_id[key] for key in stage.candidate_ids))
        for stage in search.stage_summaries
    )
    result = replace(
        search,
        candidates=tuple(candidates),
        best_index=best_candidate_index(candidates, eligible_ids=ids),
        warnings=(*search.warnings, COUNT_REFINEMENT),
        stage_summaries=summaries,
        region_weights=revised.weights,
    )
    return revised, replace(result, provenance_sha256=fit_search_provenance_sha256(revised, result))


def refine_count_search(problem, search, *, cancelled=None):
    """Use only unspent local work within each final lineage, once per search."""
    if search.provenance_sha256 != fit_search_provenance_sha256(problem, search):
        raise ValueError("search_result provenance does not match context")
    if _already_refined(search) or not supports_count_refinement(problem):
        return None
    ids = _eligible_final(problem, search)
    if not ids:
        return None
    revised = count_precision_problem(problem)
    candidates = []
    for item in search.candidates:
        _poll(cancelled)
        if item.candidate_id in ids:
            candidates.append(_refine(revised, item, cancelled))
        else:
            candidates.append(_rescore(revised, item))
    return _rebuild_search(revised, search, candidates, ids)
