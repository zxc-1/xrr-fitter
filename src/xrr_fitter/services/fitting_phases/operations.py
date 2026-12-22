"""Public fitting, preflight, dispatch, and worker handlers."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from xrr_fitter.evaluation import EvaluationConstraintError
from xrr_fitter.io.source import validate_sources as inspect_sources
from xrr_fitter.model.analysis import McmcConfig
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus
from xrr_fitter.model.fitting import FitProgress
from xrr_fitter.model.operations import FitReadiness, ProjectFitResult
from xrr_fitter.model.project import XrrProject
from xrr_fitter.services.datasets import mcmc_candidate_seed, service_seed_branches
from xrr_fitter.services.refinement_restart import joint_restart_vector, validate_restart

from .base import _has_cross_dataset_constraints
from .common import CancellationProbe, CheckpointCallback, ProgressCallback
from .preflight import empty_automatic_message, preflight_message


def _source_failure(validation) -> str | None:
    if validation.valid:
        return None
    if validation.issues:
        return validation.issues[0].message
    record = next((item for item in validation.datasets if item.status.value != "ok"), None)
    return "source validation failed" if record is None else record.message


def _preflight_seeds(project: XrrProject) -> dict[str, int]:
    independent, joint, _mcmc = service_seed_branches(project)
    if project.batch_mode == "independent":
        return independent
    return {dataset.dataset_id: joint for dataset in project.datasets}


def _compile_preflight_fit(
    project: XrrProject,
    *,
    prepare_dataset_fit: Callable,
    compile_joint_problem: Callable,
    validate_parameter_priors: Callable,
    evaluate_declared_initial: Callable,
    initial_joint_vector: Callable,
    evaluate_joint_vector: Callable,
    custom_joint_start: Callable | None = None,
) -> str:
    validate_restart(project, False, None)
    seeds = _preflight_seeds(project)
    prepared = tuple(
        prepare_dataset_fit(project, dataset.dataset_id, seeds[dataset.dataset_id]) for dataset in project.datasets
    )
    for item in prepared:
        validate_parameter_priors(
            item.problem.parameter_definitions,
            item.updated_dataset.parameter_priors,
        )
        if project.batch_mode == "independent":
            _require_valid_initial(evaluate_declared_initial(item.problem))
    joint = None
    evaluation = None
    if project.batch_mode == "joint":
        joint = compile_joint_problem(
            tuple(item.dataset_id for item in prepared),
            tuple(item.problem for item in prepared),
            project.sharing_rules,
            project.constraint_rules,
        )
        initial = _preflight_joint_start(project, prepared, joint, custom_joint_start)
        if initial is None:
            initial = initial_joint_vector(joint)
        evaluation = evaluate_joint_vector(joint, initial)
        _require_valid_initial(evaluation)
    return preflight_message(project, prepared, joint=joint, evaluation=evaluation)


def _preflight_joint_start(project, prepared, joint, custom_joint_start):
    restart = project.refinement_restart
    if restart is not None and restart.joint_starts:
        return joint_restart_vector(joint, restart.joint_starts[0])
    return None if custom_joint_start is None else custom_joint_start(prepared, joint, project)


def _require_valid_initial(evaluation: object) -> None:
    if evaluation.valid:
        return
    reason = getattr(evaluation, "reason", None)
    if reason is None:
        invalid = next(
            (item for item in evaluation.local_evaluations if not item.valid),
            None,
        )
        reason = None if invalid is None else invalid.reason
    raise ValueError(reason or "declared initial candidate is invalid")


def preflight_fit(
    project: XrrProject,
    *,
    prepare_dataset_fit: Callable,
    compile_joint_problem: Callable,
    validate_parameter_priors: Callable,
    evaluate_declared_initial: Callable,
    initial_joint_vector: Callable,
    evaluate_joint_vector: Callable,
    custom_joint_start: Callable | None = None,
) -> FitReadiness:
    """Load and compile the complete declared fit without mutating the project."""
    if not project.datasets:
        return FitReadiness(False, "project has no datasets")
    try:
        validation = inspect_sources(project)
        failure = _source_failure(validation)
        if failure is not None:
            return FitReadiness(False, failure)
        message = _compile_preflight_fit(
            project,
            prepare_dataset_fit=prepare_dataset_fit,
            compile_joint_problem=compile_joint_problem,
            validate_parameter_priors=validate_parameter_priors,
            evaluate_declared_initial=evaluate_declared_initial,
            initial_joint_vector=initial_joint_vector,
            evaluate_joint_vector=evaluate_joint_vector,
            custom_joint_start=custom_joint_start,
        )
    except (OSError, ValueError, TypeError, KeyError, EvaluationConstraintError) as error:
        return FitReadiness(False, str(error) or type(error).__name__)
    return FitReadiness(True, message)


AUTOMATIC_RUNNABLE = frozenset({AutomaticStatus.PENDING, AutomaticStatus.REFINING, AutomaticStatus.REVIEW})


def _restart_batch(project, requested):
    restart = project.refinement_restart
    if requested is None and restart is not None and restart.automatic:
        return restart.import_batch_id
    return requested


def _automatic_dataset_ids(
    project: XrrProject,
    import_batch_id: str | None,
) -> tuple[str, ...]:
    return tuple(
        dataset.dataset_id
        for dataset in project.datasets
        if dataset.automation.role is not AutomaticRole.MANUAL
        and dataset.automation.status in AUTOMATIC_RUNNABLE
        and (import_batch_id is None or dataset.automation.import_batch_id == import_batch_id)
    )


def preflight_automatic_fit(
    project: XrrProject,
    import_batch_id: str | None = None,
    *,
    prepare_dataset_fit: Callable,
    validate_parameter_priors: Callable,
    evaluate_declared_initial: Callable,
    preview: bool = True,
) -> FitReadiness:
    """Validate only runnable automatic datasets without mutating state."""
    if project.measurement_preset is None:
        return FitReadiness(False, "automatic fit requires a measurement preset")
    if _has_cross_dataset_constraints(project):
        return FitReadiness(
            False,
            "automatic fit does not support cross-dataset constraints",
        )
    import_batch_id = _restart_batch(project, import_batch_id)
    dataset_ids = _automatic_dataset_ids(project, import_batch_id)
    if not dataset_ids:
        return FitReadiness(False, empty_automatic_message(project, import_batch_id))
    try:
        validate_restart(project, True, import_batch_id)
        records = {record.dataset_id: record for record in inspect_sources(project).datasets}
        seeds, _joint_seed, _mcmc_seed = service_seed_branches(project)
        items = []
        for dataset_id in dataset_ids:
            record = records[dataset_id]
            if record.status.value != "ok":
                return FitReadiness(False, record.message)
            prepared = prepare_dataset_fit(project, dataset_id, seeds[dataset_id])
            validate_parameter_priors(
                prepared.problem.parameter_definitions,
                prepared.updated_dataset.parameter_priors,
            )
            _require_valid_initial(evaluate_declared_initial(prepared.problem))
            items.append(prepared)
        message = preflight_message(project, items, automatic=True, import_batch_id=import_batch_id, preview=preview)
    except (OSError, ValueError, TypeError, KeyError, EvaluationConstraintError) as error:
        return FitReadiness(False, str(error) or type(error).__name__)
    return FitReadiness(True, message)


def fit_automatically(
    project: XrrProject,
    import_batch_id: str | None = None,
    progress_callback: ProgressCallback | None = None,
    checkpoint_callback: CheckpointCallback | None = None,
    *,
    fit_automatic_transaction: Callable,
    prepare_dataset_fit: Callable,
    validate_parameter_priors: Callable,
    evaluate_declared_initial: Callable,
    fit_automatic_prepared_dataset: Callable,
    fit_automatic_joint_group: Callable,
) -> ProjectFitResult:
    """Run the persisted automatic route through the batch transaction."""
    import_batch_id = _restart_batch(project, import_batch_id)
    readiness = preflight_automatic_fit(
        project,
        import_batch_id,
        preview=False,
        prepare_dataset_fit=prepare_dataset_fit,
        validate_parameter_priors=validate_parameter_priors,
        evaluate_declared_initial=evaluate_declared_initial,
    )
    if not readiness.ready:
        raise ValueError(readiness.message)
    return fit_automatic_transaction(
        project,
        import_batch_id,
        progress_callback,
        checkpoint_callback,
        None,
        seed_branches=service_seed_branches,
        prepare_dataset=prepare_dataset_fit,
        fit_dataset=fit_automatic_prepared_dataset,
        fit_joint=fit_automatic_joint_group,
    )


def fit_project(
    project: XrrProject,
    progress_callback: ProgressCallback | None = None,
    checkpoint_callback: CheckpointCallback | None = None,
    *,
    preflight_fit: Callable,
    fit_project_transaction: Callable,
    prepare_dataset_fit: Callable,
    fit_prepared_dataset: Callable,
    fit_joint_datasets: Callable,
) -> ProjectFitResult:
    """Dispatch a synchronous fit through the batch transaction owner."""
    return _dispatch_project(
        project,
        progress_callback,
        checkpoint_callback,
        None,
        preflight_fit=preflight_fit,
        fit_project_transaction=fit_project_transaction,
        prepare_dataset_fit=prepare_dataset_fit,
        fit_prepared_dataset=fit_prepared_dataset,
        fit_joint_datasets=fit_joint_datasets,
    )


def _dispatch_project(
    project: XrrProject,
    progress_callback: ProgressCallback | None,
    checkpoint_callback: CheckpointCallback | None,
    cancelled: CancellationProbe | None,
    *,
    preflight_fit: Callable,
    fit_project_transaction: Callable,
    prepare_dataset_fit: Callable,
    fit_prepared_dataset: Callable,
    fit_joint_datasets: Callable,
) -> ProjectFitResult:
    def fit_joint_with_constraints(prepared, sharing_rules, **kwargs):
        return fit_joint_datasets(
            prepared,
            sharing_rules,
            project.constraint_rules,
            **kwargs,
        )

    readiness = preflight_fit(project)
    if not readiness.ready:
        raise ValueError(readiness.message)
    return fit_project_transaction(
        project,
        progress_callback,
        checkpoint_callback,
        cancelled,
        seed_branches=service_seed_branches,
        prepare_dataset=prepare_dataset_fit,
        fit_dataset=fit_prepared_dataset,
        fit_joint=fit_joint_with_constraints,
    )


def _mcmc_problem(
    project: XrrProject,
    dataset_id: str,
    *,
    compile_dataset: Callable,
):
    if _has_cross_dataset_constraints(project):
        raise ValueError("MCMC does not support cross-dataset constraints")
    prepared = compile_dataset(project, dataset_id, master_seed=project.master_seed)
    result = prepared.updated_dataset.last_valid_result
    if result is None or result.uncertainty is None:
        raise ValueError(f"dataset has no valid uncertainty result: {dataset_id}")
    if prepared.problem.parameter_definitions != result.parameter_definitions:
        raise ValueError(f"parameter definitions changed: {dataset_id}")
    return prepared, result


def _run_mcmc(
    project: XrrProject,
    dataset_id: str,
    candidate_id: str,
    config: McmcConfig,
    progress_callback: ProgressCallback | None,
    cancelled: CancellationProbe | None,
    *,
    compile_dataset: Callable,
    with_parameter_priors: Callable,
    run_problem_mcmc: Callable,
    sld_bands: Callable,
) -> XrrProject:
    validation = inspect_sources(project)
    failure = _source_failure(validation)
    if failure is not None:
        raise ValueError(failure)
    prepared, result = _mcmc_problem(
        project,
        dataset_id,
        compile_dataset=compile_dataset,
    )
    candidate = next(
        (item for item in result.candidates if item.candidate_id == candidate_id),
        None,
    )
    if candidate is None or not candidate.valid:
        raise ValueError(f"invalid MCMC candidate: {dataset_id}/{candidate_id}")
    seed = mcmc_candidate_seed(
        project,
        dataset_id,
        tuple(item.candidate_id for item in result.candidates),
        candidate_id,
    )

    def progress(completed: int, total: int, rate: float, scale: float) -> None:
        # ``nfev`` stays absent: one MCMC step evaluates every walker once, so there
        # is no separate function-evaluation count of the kind ``least_squares``
        # reports. The step index is the iteration.
        if progress_callback is not None:
            progress_callback(
                FitProgress(
                    dataset_id,
                    "MCMC",
                    completed,
                    total,
                    candidate.objective,
                    "MCMC sampling",
                    iteration=completed,
                    acceptance_rate=rate,
                    step_size=scale,
                )
            )

    analysis_problem = with_parameter_priors(
        prepared.problem,
        prepared.updated_dataset.parameter_priors,
    )
    report = run_problem_mcmc(
        analysis_problem,
        candidate,
        config,
        child_seed=seed,
        progress=progress,
        cancelled=cancelled,
    )
    bands, report = sld_bands(
        prepared.problem.structure,
        report,
        prepared.problem.data.beam.effective_wavelength_a,
    )
    updated_result = replace(
        result,
        uncertainty=replace(result.uncertainty, mcmc=report, sld_bands=bands),
    )
    datasets = tuple(
        replace(dataset, last_valid_result=updated_result) if dataset.dataset_id == dataset_id else dataset
        for dataset in project.datasets
    )
    return replace(project, datasets=datasets)


def run_mcmc(
    project: XrrProject,
    dataset_id: str,
    candidate_id: str,
    config: McmcConfig,
    progress_callback: ProgressCallback | None = None,
    *,
    compile_dataset: Callable,
    with_parameter_priors: Callable,
    run_problem_mcmc: Callable,
) -> XrrProject:
    return _run_mcmc(
        project,
        dataset_id,
        candidate_id,
        config,
        progress_callback,
        None,
        compile_dataset=compile_dataset,
        with_parameter_priors=with_parameter_priors,
        run_problem_mcmc=run_problem_mcmc,
    )


def fit_worker_handler(
    project: XrrProject,
    progress_callback: ProgressCallback | None,
    checkpoint_callback: CheckpointCallback | None,
    cancelled: CancellationProbe | None,
    *,
    preflight_fit: Callable,
    fit_project_transaction: Callable,
    prepare_dataset_fit: Callable,
    fit_prepared_dataset: Callable,
    fit_joint_datasets: Callable,
) -> ProjectFitResult:
    return _dispatch_project(
        project,
        progress_callback,
        checkpoint_callback,
        cancelled,
        preflight_fit=preflight_fit,
        fit_project_transaction=fit_project_transaction,
        prepare_dataset_fit=prepare_dataset_fit,
        fit_prepared_dataset=fit_prepared_dataset,
        fit_joint_datasets=fit_joint_datasets,
    )


def automatic_worker_handler(
    project: XrrProject,
    import_batch_id: str | None,
    progress_callback: ProgressCallback | None,
    checkpoint_callback: CheckpointCallback | None,
    cancelled: CancellationProbe | None,
    *,
    fit_automatic_transaction: Callable,
    prepare_dataset_fit: Callable,
    validate_parameter_priors: Callable,
    evaluate_declared_initial: Callable,
    fit_automatic_prepared_dataset: Callable,
    fit_automatic_joint_group: Callable,
) -> ProjectFitResult:
    if _has_cross_dataset_constraints(project):
        raise ValueError("automatic fit does not support cross-dataset constraints")
    import_batch_id = _restart_batch(project, import_batch_id)
    readiness = preflight_automatic_fit(
        project,
        import_batch_id,
        preview=False,
        prepare_dataset_fit=prepare_dataset_fit,
        validate_parameter_priors=validate_parameter_priors,
        evaluate_declared_initial=evaluate_declared_initial,
    )
    if not readiness.ready:
        raise ValueError(readiness.message)
    return fit_automatic_transaction(
        project,
        import_batch_id,
        progress_callback,
        checkpoint_callback,
        cancelled,
        seed_branches=service_seed_branches,
        prepare_dataset=prepare_dataset_fit,
        fit_dataset=fit_automatic_prepared_dataset,
        fit_joint=fit_automatic_joint_group,
    )


def mcmc_worker_handler(
    project: XrrProject,
    dataset_id: str,
    candidate_id: str,
    config: McmcConfig,
    progress_callback: ProgressCallback | None,
    cancelled: CancellationProbe | None,
    *,
    compile_dataset: Callable,
    with_parameter_priors: Callable,
    run_problem_mcmc: Callable,
) -> XrrProject:
    return _run_mcmc(
        project,
        dataset_id,
        candidate_id,
        config,
        progress_callback,
        cancelled,
        compile_dataset=compile_dataset,
        with_parameter_priors=with_parameter_priors,
        run_problem_mcmc=run_problem_mcmc,
    )
