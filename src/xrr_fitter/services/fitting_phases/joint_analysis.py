"""Joint candidate alignment and uncertainty projection."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from functools import partial

from xrr_fitter.model.analysis import FitResult
from xrr_fitter.model.fitting import FitCheckpoint, FitProgress, final_summary

from .common import PreparedDatasetFit


def _joint_diagnostic_progress(progress, objective):
    def publish(completed, total):
        if progress is not None:
            progress(
                FitProgress(
                    None,
                    "diagnostics",
                    completed,
                    total,
                    objective,
                    f"Poisson diagnostic calibration {completed}/{total}",
                )
            )

    return publish


def _joint_winner_candidates(searches, candidate_id):
    return tuple(
        next(candidate for candidate in search.candidates if candidate.candidate_id == candidate_id)
        for search in searches
    )


def _joint_profile_options(problem):
    """Use the loss-support band: the joint objective has no likelihood-ratio calibration."""
    robust = all(member.config.noise_model == "robust_log" for member in problem.problems)
    reason = "robust_objective_is_not_a_likelihood" if robust else "joint_profile_not_likelihood_calibrated"
    metadata = {
        "interval_kind": "loss_support",
        "confidence_level": None,
        "method": "objective_tolerance",
        "unavailable_reason": reason,
        "objective_point_count": sum(member.objective_point_count for member in problem.problems),
    }
    return {"objective_delta": None, "interval_options": metadata}


def _joint_checkpoints(
    prepared: tuple[PreparedDatasetFit, ...],
) -> tuple[FitCheckpoint, ...] | None:
    values = tuple(item.updated_dataset.checkpoint for item in prepared)
    if all(value is None for value in values):
        return None
    if any(value is None for value in values):
        raise ValueError("joint resume requires checkpoints for all datasets")
    return tuple(value for value in values if value is not None)


def _joint_final_summary(searches: tuple[object, ...]):
    summaries = tuple(final_summary(search.stage_summaries) for search in searches)
    if not summaries or summaries[0] is None:
        raise ValueError("joint final candidate history is missing")
    if any(summary != summaries[0] for summary in summaries[1:]):
        raise ValueError("joint Stage-E history is not aligned")
    return summaries[0]


def _joint_candidate_maps(searches: tuple[object, ...]) -> tuple[dict[str, object], ...]:
    return tuple({candidate.candidate_id: candidate for candidate in search.candidates} for search in searches)


def _joint_candidate_rows(
    candidate_maps: tuple[dict[str, object], ...],
    candidate_ids: tuple[str, ...],
) -> tuple[tuple[object, ...], ...]:
    return tuple(
        tuple(candidate_map[candidate_id] for candidate_map in candidate_maps) for candidate_id in candidate_ids
    )


def _joint_objectives(rows: tuple[tuple[object, ...], ...]) -> tuple[float, ...]:
    return tuple(_aligned_objective(candidates) for candidates in rows)


def _aligned_objective(candidates):
    if not all(candidate.valid for candidate in candidates):
        return float("inf")
    ranking = candidates[0].ranking_objective
    if ranking is None:
        raise ValueError("valid joint candidate requires a ranking objective")
    return float(ranking)


def _joint_validity(rows: tuple[tuple[object, ...], ...]) -> tuple[bool, ...]:
    return tuple(all(candidate.valid for candidate in candidates) for candidates in rows)


def _joint_stop_reasons(summary, rows: tuple[tuple[object, ...], ...]) -> tuple[str, ...]:
    for reason, candidates in zip(summary.stop_reasons, rows, strict=True):
        if any(candidate.stop_reason != reason for candidate in candidates):
            raise ValueError("joint Stage-E stop reasons are not aligned")
    return summary.stop_reasons


def _joint_diagnostics(
    rows: tuple[tuple[object, ...], ...],
) -> tuple[tuple[object, ...], ...]:
    return tuple(
        tuple(diagnostic for candidate in candidates for diagnostic in candidate.diagnostics) for candidates in rows
    )


def _joint_physical_values(
    problem: object,
    candidate_maps: tuple[dict[str, object], ...],
    candidate_ids: tuple[str, ...],
) -> tuple[tuple[float, ...], ...]:
    dataset_indices = {dataset_id: index for index, dataset_id in enumerate(problem.dataset_ids)}
    rows = []
    for candidate_id in candidate_ids:
        values = []
        for variable in problem.global_variables:
            member = variable.members[0]
            candidate = candidate_maps[dataset_indices[member.dataset_id]][candidate_id]
            parameter = next(value for value in candidate.parameters if value.name == member.parameter_name)
            values.append(parameter.value)
        rows.append(tuple(values))
    return tuple(rows)


def _joint_prior_conflicts(
    problem: object,
    candidate_maps: tuple[dict[str, object], ...],
    candidate_id: str | None,
    priors: tuple[tuple[object, ...], ...],
    *,
    with_parameter_priors: Callable,
    prior_conflicts: Callable,
) -> tuple[str, ...]:
    """Map the winning local prior conflicts onto ordered global variables."""
    if candidate_id is None:
        return ()
    if len(priors) != len(problem.dataset_ids):
        raise ValueError("joint prior batch size mismatch")
    global_by_member = {
        (member.dataset_id, member.parameter_name): variable.name
        for variable in problem.global_variables
        for member in variable.members
    }
    conflicts = set()
    for dataset_id, local_problem, candidate_map, local_priors in zip(
        problem.dataset_ids,
        problem.problems,
        candidate_maps,
        priors,
        strict=True,
    ):
        analysis_problem = with_parameter_priors(local_problem, local_priors)
        local = prior_conflicts(
            analysis_problem,
            candidate_map[candidate_id].unit_vector,
        )
        conflicts.update(global_by_member[(dataset_id, name)] for name in local)
    return tuple(variable.name for variable in problem.global_variables if variable.name in conflicts)


def _require_aligned_skips(searches: tuple[object, ...]) -> None:
    if any(search.skipped_stages != searches[0].skipped_stages for search in searches[1:]):
        raise ValueError("joint skipped stages are not aligned")


def _incomplete_joint_results(searches: tuple[object, ...]) -> tuple[FitResult, ...] | None:
    _require_aligned_skips(searches)
    if searches and searches[0].terminated_early:
        return tuple(FitResult.from_incomplete_search(search) for search in searches)
    return None


def _analyze_joint_searches(
    problem: object,
    searches: tuple[object, ...],
    priors: tuple[tuple[object, ...], ...],
    *,
    joint_candidate_vectors: Callable,
    analyze_joint_ensemble: Callable,
    joint_point_evidence: Callable,
    with_parameter_priors: Callable,
    prior_conflicts: Callable,
    bootstrap: Callable | None = None,
    bootstrap_owner: Callable | None = None,
    profiles: Callable | None = None,
) -> tuple[FitResult, ...]:
    incomplete = _incomplete_joint_results(searches)
    if incomplete is not None:
        return incomplete
    final = _joint_final_summary(searches)
    candidate_ids = final.candidate_ids
    candidate_maps = _joint_candidate_maps(searches)
    vectors = joint_candidate_vectors(
        problem,
        tuple(search.candidates for search in searches),
        candidate_ids,
    )
    aligned = _joint_candidate_rows(candidate_maps, candidate_ids)
    report, confidence, evidence = analyze_joint_ensemble(
        variable_names=tuple(variable.name for variable in problem.global_variables),
        candidate_ids=candidate_ids,
        unit_vectors=vectors,
        physical_values=_joint_physical_values(problem, candidate_maps, candidate_ids),
        objectives=_joint_objectives(aligned),
        valid=_joint_validity(aligned),
        diagnostics=_joint_diagnostics(aligned),
        stop_reasons=_joint_stop_reasons(final, aligned),
        thresholds=problem.problems[0].config.confidence,
        point_evidence=lambda vector: joint_point_evidence(problem, vector),
        bootstrap=bootstrap,
        bootstrap_owner=bootstrap_owner,
        profiles=None if profiles is None else partial(profiles, problem),
        profiles_skipped=any(member.config.skip_profiles for member in problem.problems),
    )
    report = replace(
        report,
        parameter_members=tuple(variable.members for variable in problem.global_variables),
        prior_conflicts=_joint_prior_conflicts(
            problem,
            candidate_maps,
            report.candidate_id,
            tuple(tuple(values) for values in priors),
            with_parameter_priors=with_parameter_priors,
            prior_conflicts=prior_conflicts,
        ),
    )
    return tuple(
        FitResult.from_search(
            search,
            confidence=confidence,
            uncertainty=report,
            classification_evidence=evidence,
        )
        for search in searches
    )
