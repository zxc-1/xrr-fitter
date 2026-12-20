"""Re-estimate all independent final candidates under fixed count precision weights."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from xrr_fitter.evaluation import region_weights
from xrr_fitter.fit.candidates import best_candidate_index, candidate_from_evaluation
from xrr_fitter.fit.direct_refinement import multistart_summary
from xrr_fitter.fit.local_budget import local_stage_seed, optimizer_evidence
from xrr_fitter.fit.local_search import SearchCancelled, solve_local
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.stages import _summary
from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.model.data import has_count_observations
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.model.search import evaluation_budget_exhausted

COUNT_REFIT_SUFFIX = "-count-refit"
PRECISION_REFIT_SUFFIX = "-precision-refit"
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


def _refit_kind(search):
    kinds = {
        suffix
        for item in search.candidates
        for allocation in _allocations(item)
        if allocation.lineage_id == item.candidate_id
        for suffix in (COUNT_REFIT_SUFFIX, PRECISION_REFIT_SUFFIX)
        if allocation.candidate_id == item.candidate_id + suffix
    }
    if len(kinds) > 1:
        raise ValueError("conflicting count precision records")
    return next(iter(kinds), None)


def restore_count_weights(problem, dataset):
    """Rebuild the saved objective from optimizer records or a joint projection."""
    if dataset.automation.role not in (AutomaticRole.SINGLE, AutomaticRole.JOINT):
        return problem
    source = dataset.checkpoint if dataset.checkpoint is not None else dataset.last_valid_result
    if source is None:
        return problem
    kind = _refit_kind(source)
    if kind is not None:
        return count_precision_problem(problem, propagated=kind == PRECISION_REFIT_SUFFIX)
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


def _neighbour_intensity(data):
    """Exclude the response whose residual the precision will weight."""
    observed = data.intensity_normalized[data.fit_mask]
    proxy = np.empty_like(observed)
    proxy[0], proxy[-1] = observed[1], observed[-2]
    proxy[1:-1] = 0.5 * observed[:-2] + 0.5 * observed[2:]
    return proxy


def _precision_weights(problem, propagated):
    data = problem.data
    proxy = _neighbour_intensity(data)
    signal = proxy + data.r_floor
    if not propagated:
        # Geometric mean of equal log precision and approximate count precision.
        return signal**0.25
    # Propagate count variance through log10(R + floor) only where even the
    # noisiest neighbour estimate is within the robust loss transition.
    variance = np.maximum(proxy, data.r_floor)
    limit = signal * np.log(10.0) * problem.config.c_decades
    if np.any(proxy <= 0.0) or np.any(np.sqrt(variance / data.normalization) > limit):
        return None
    return signal / np.sqrt(variance)


def _with_precision(problem, precision):
    mask = problem.data.fit_mask
    base = region_weights(problem.region_labels[mask])
    weighted = base * precision
    weights = np.zeros_like(problem.weights)
    weights[mask] = weighted * (np.linalg.norm(base) / np.linalg.norm(weighted))
    return replace(problem, weights=weights)


def count_precision_problem(problem, *, propagated=False):
    """Reconstruct a count objective, preserving the regional quadratic mass."""
    if not supports_count_refinement(problem):
        raise ValueError("count refinement requires multiple robust-log observations")
    precision = _precision_weights(problem, propagated)
    if precision is None:
        raise ValueError("insufficient counts for propagated log precision")
    return _with_precision(problem, precision)


def _unused(candidate):
    origin = candidate.candidate_id
    prefixes = (f"{origin}-local-", f"{origin}-restart-")
    return sum(
        item.max_nfev - item.nfev
        for item in dict.fromkeys(_allocations(candidate))
        if item.lineage_id == origin
        and (item.candidate_id.startswith(prefixes) or (origin.startswith("local-") and item.candidate_id == origin))
    )


def _width_probes(problem, unit):
    # Resolution and interfacial roughness enter through squared widths.
    # Both have zero first derivative at zero width. A step of
    # eps**(1/4) resolves a second-order change of order sqrt(eps) in unit space.
    step = np.finfo(float).eps ** 0.25
    for index, axis in enumerate(problem.variables):
        if axis.transform == "roughness_fraction" and unit[index] < step:
            probe = unit.copy()
            probe[index] += step
            yield probe
        elif axis.name == "instrument.relative_sigma":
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


def _count_width_indices(problem):
    return tuple(
        i
        for i, axis in enumerate(problem.variables)
        if (axis.transform == "roughness_fraction" or axis.name == "instrument.relative_sigma")
        and problem.parameter_definitions[axis.parameter_index].lower == 0.0
    )


def _at_width_cap(unit, roughness):
    return any(1.0 - unit[i] <= np.sqrt(np.finfo(float).eps) for i in roughness)


def _compare_steps(solved, retry, label):
    better = retry.evaluation.valid and (
        not solved.evaluation.valid or retry.evaluation.objective <= solved.evaluation.objective
    )
    chosen = retry if better else solved
    reason = label + (":" if better else "_rejected:")
    return replace(chosen, stop_reason=reason + chosen.stop_reason, nfev=solved.nfev + retry.nfev)


def _reflect_from_start(problem, unit, remaining, cancelled, widths):
    """Leave the active face using the original interior point and a reflective step."""
    probe = solve_local(
        problem, unit, max_nfev=max(1, remaining // 3), cancelled=cancelled, method="trf", scaled_widths=widths
    )
    if probe.nfev == remaining or not evaluation_budget_exhausted(probe.stop_reason) or not probe.evaluation.valid:
        return probe
    _poll(cancelled)
    finish = solve_local(
        problem,
        probe.unit_vector,
        max_nfev=remaining - probe.nfev,
        cancelled=cancelled,
        method="dogbox",
        scaled_widths=widths,
    )
    return _compare_steps(probe, finish, "polish")


def _solve_widths(problem, unit, maximum, cancelled, widths, started_at_cap):
    # The unit-coordinate retry needs the original start at an active face.
    first = (maximum + 1) // 2 if started_at_cap and maximum >= 4 else maximum
    solved = solve_local(problem, unit, max_nfev=first, cancelled=cancelled, method="dogbox", scaled_widths=widths)
    if first == maximum or not evaluation_budget_exhausted(solved.stop_reason):
        return solved
    _poll(cancelled)
    retry = solve_local(problem, unit, max_nfev=maximum - solved.nfev, cancelled=cancelled, method="dogbox")
    return _compare_steps(solved, retry, "unit_retry")


def _probe_widths(problem, solved, maximum, cancelled, widths, roughness):
    probes = tuple(_width_probes(problem, solved.unit_vector))
    spent = solved.nfev + len(probes)
    if not probes or spent >= maximum or not solved.evaluation.valid:
        return solved
    start, best = _improving_probe(problem, solved, probes, cancelled)
    if start is None:
        return replace(solved, nfev=spent)
    trial = _solve_widths(problem, start, maximum - spent, cancelled, widths, _at_width_cap(start, roughness))
    chosen = trial if trial.evaluation.valid and trial.evaluation.objective <= best else solved
    return replace(chosen, stop_reason="width_probe:" + chosen.stop_reason, nfev=spent + trial.nfev)


def _solve_count(problem, unit, maximum, cancelled):
    widths = _count_width_indices(problem)
    roughness = tuple(i for i in widths if problem.variables[i].transform == "roughness_fraction")
    started_at_cap = _at_width_cap(unit, roughness)
    # Reserve work for a new active face. Check zero derivatives before
    # changing solver so a real improvement at a narrow width is retained.
    reserve = bool(roughness) and not started_at_cap and maximum >= 4
    first = (maximum + 1) // 2 if reserve else maximum
    solved = _solve_widths(problem, unit, first, cancelled, widths, started_at_cap)
    solved = _probe_widths(problem, solved, first, cancelled, widths, roughness)
    if not reserve:
        return solved
    capped = _at_width_cap(solved.unit_vector, roughness)
    if not capped and not evaluation_budget_exhausted(solved.stop_reason):
        return solved
    _poll(cancelled)
    # Even without an upper hit the first solve can leave a zero width
    # with no derivative. Restart off that face, not at the stalled iterate.
    retry = _reflect_from_start(problem, unit, maximum - solved.nfev, cancelled, widths)
    chosen = _compare_steps(solved, retry, "cap_retry" if capped else "reflect_retry")
    return _finish_remaining(problem, chosen, maximum, cancelled, widths)


def _finish_remaining(problem, chosen, maximum, cancelled, widths):
    """A worse completed retry can leave work for the better, unfinished point."""
    if chosen.nfev >= maximum or not evaluation_budget_exhausted(chosen.stop_reason):
        return chosen
    _poll(cancelled)
    finish = solve_local(
        problem,
        chosen.unit_vector,
        max_nfev=maximum - chosen.nfev,
        cancelled=cancelled,
        method="dogbox",
        scaled_widths=widths,
    )
    return _compare_steps(chosen, finish, "resume_widths")


def _refine(problem, old, cancelled, suffix):
    maximum = min(_unused(old), problem.config.budget.local_min_nfev)
    solved = _solve_count(problem, old.unit_vector, maximum, cancelled)
    rounds = (item.round_index for item in _allocations(old))
    name = old.candidate_id
    evidence = optimizer_evidence(name, old.search_evidence[-1].seed, name + suffix, maximum, solved, max(rounds) + 1)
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


def _direct_lineage(problem, row, index):
    if row.candidate_id != f"local-{index}" or row.seed_index != index or len(row.search_evidence) != 1:
        return False
    evidence = row.search_evidence[0]
    if evidence.seed != local_stage_seed(problem, "L", index) or len(evidence.budget_allocations) != 1:
        return False
    allocation = evidence.budget_allocations[0]
    return (
        allocation.lineage_id == allocation.candidate_id == row.candidate_id
        and allocation.round_index == 0
        and allocation.nfev == row.nfev
    )


def _final_stage_ids(problem, search):
    if search.terminated_early or not search.stage_summaries:
        return ()
    last = search.stage_summaries[-1]
    if problem.config.final_seed_count != 4 or len(set(last.candidate_ids)) != 4:
        return ()
    if last.stage == "E":
        return last.candidate_ids
    rows = search.candidates
    if len(rows) != 4 or not all(_direct_lineage(problem, row, i) for i, row in enumerate(rows)):
        return ()
    expected = (_summary("local", rows[:1]), multistart_summary(rows))
    return last.candidate_ids if search.stage_summaries == expected else ()


def _eligible_final(problem, search):
    ids = _final_stage_ids(problem, search)
    if not ids:
        return ()
    final = tuple(item for item in search.candidates if item.candidate_id in ids)
    if len(final) != 4:
        return ()
    if any(not row.valid or _unused(row) < 1 for row in final):
        return ()
    return ids


def _rebuild_search(revised, search, candidates, ids):
    by_id = {item.candidate_id: item for item in candidates}

    def rebuild(stage):
        if stage.stage == "A":
            return stage
        rows = tuple(by_id[key] for key in stage.candidate_ids)
        return multistart_summary(rows) if stage.stage == "multistart" else _summary(stage.stage, rows)

    summaries = tuple(rebuild(stage) for stage in search.stage_summaries)
    result = replace(
        search,
        candidates=tuple(candidates),
        best_index=best_candidate_index(candidates, eligible_ids=ids),
        warnings=(*search.warnings, COUNT_REFINEMENT),
        stage_summaries=summaries,
        region_weights=revised.weights,
    )
    return revised, replace(result, provenance_sha256=fit_search_provenance_sha256(revised, result))


def refine_count_search(problem, search, *, cancelled=None, propagated=False):
    """Use only unspent local work within each final lineage, once per search."""
    if search.provenance_sha256 != fit_search_provenance_sha256(problem, search):
        raise ValueError("search_result provenance does not match context")
    if _refit_kind(search) is not None or not supports_count_refinement(problem):
        return None
    ids = _eligible_final(problem, search)
    if not ids:
        return None
    precision = _precision_weights(problem, propagated)
    if precision is None:
        return None
    revised = _with_precision(problem, precision)
    suffix = PRECISION_REFIT_SUFFIX if propagated else COUNT_REFIT_SUFFIX
    candidates = []
    for item in search.candidates:
        _poll(cancelled)
        if item.candidate_id in ids:
            candidates.append(_refine(revised, item, cancelled, suffix))
        else:
            candidates.append(_rescore(revised, item))
    return _rebuild_search(revised, search, candidates, ids)
