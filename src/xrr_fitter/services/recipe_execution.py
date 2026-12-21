"""One history snapshot per new transaction, after validation and before solving."""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import partial
from uuid import uuid4

from xrr_fitter.evaluation import EvaluationConstraintError, encode_physical_vector, evaluate_model
from xrr_fitter.io.fit_history import PublicationKey
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus
from xrr_fitter.model.fit_history import FitHistoryRecord
from xrr_fitter.model.fit_intent import FIT_INTENTS
from xrr_fitter.model.operations import ProjectFitResult
from xrr_fitter.model.parameters import PhysicalValueError
from xrr_fitter.model.structure import ExpandedSlabLimitError
from xrr_fitter.services.fit_execution import ExecutionLog
from xrr_fitter.services.fit_history import publish, qualified
from xrr_fitter.services.fitting_phases.common import AutomaticPreparedResult
from xrr_fitter.services.joint_recipe import JointHistory
from xrr_fitter.services.recipe_snapshot import (
    _candidate_layout,
    _record_signature,
    candidate_values_with_rejections,
    make_record,
)
from xrr_fitter.services.refinement_restart import restore_start, stopped_project, validate_restart


@dataclass(frozen=True, slots=True)
class PendingFit:
    result: ProjectFitResult
    records: tuple[tuple[str, FitHistoryRecord], ...]

    def publish(self, store, *, publications: list[tuple[str, PublicationKey]] | None = None):
        warnings = []
        for dataset_id, record in self.records:
            try:
                if publish(store, record) and publications is not None:
                    publications.append((record.record_id, record.idempotency_key))
            except (OSError, TypeError, ValueError) as error:
                warnings.append(f"{dataset_id}: 拟合完成，历史保存失败：{_error_text(store, error)}")
        return replace(self.result, warnings=(*self.result.warnings, *warnings)) if warnings else self.result


def _error_text(store, error):
    return str(error).replace(str(store.root), "<history>")


def _objective(problem, values):
    """Evaluate one complete, already mapped start against the current problem."""
    unit = encode_physical_vector(problem, values)
    evaluation = evaluate_model(problem, unit, fit_only=True)
    return evaluation.objective if evaluation.valid else float("inf")


def _better_starts(problem, candidates, baseline, declared):
    ranked, rejected = [], []
    for identifier, values in candidates:
        initials = tuple((key, value) for key, value in values.items() if value != declared[key])
        if not initials:
            rejected.append(f"{identifier}: 与声明起点相同")
            continue
        try:
            score = _objective(problem, values)
        except (EvaluationConstraintError, PhysicalValueError, ExpandedSlabLimitError) as error:
            rejected.append(f"{identifier}: {error}")
            continue
        if score < baseline:
            ranked.append((score, identifier, initials))
    return sorted(ranked), rejected


def select_start(prepared, records):
    candidates, rejected_counts = candidate_values_with_rejections(prepared, records)
    rejection_message = _rejection_message(rejected_counts)
    if not candidates:
        return prepared, "; ".join(filter(None, ("历史未命中", rejection_message)))
    problem = prepared.problem
    baseline = _objective(problem, {})
    declared = {d.name: d.initial for d in problem.parameter_definitions}
    ranked, rejected = _better_starts(problem, candidates, baseline, declared)
    counts = f"命中 {len(candidates)}，精评 {len(candidates) - len(rejected)}，改善 {len(ranked)}"
    details = tuple(filter(None, (rejection_message, *rejected)))
    if not ranked:
        return prepared, "; ".join((f"历史候选未改善本次目标值，使用声明初值（{counts}）", *details))
    best, identifier, initials = ranked[0]
    # Leave room for the declaration after the first historical solve.
    limit = min(2, max(0, problem.config.final_seed_count - 2))
    alternatives = tuple((key, values) for _, key, values in ranked[1 : 1 + limit])
    changes = ", ".join(f"{name}: {declared[name]:.9g} -> {value:.9g}" for name, value in initials)
    message = f"采用历史 {identifier}（{counts}），本次目标值 {baseline:.9g} -> {best:.9g}，{changes}"
    chosen = replace(prepared, initials=initials, history_id=identifier, history_alternatives=alternatives)
    return chosen, "; ".join((message, *details))


def _rejection_message(counts):
    if not counts:
        return ""
    reasons = ", ".join(f"{name}={count}" for name, count in counts.items())
    return f"历史候选淘汰：{reasons}"


def _read(store, warnings):
    try:
        return qualified(store)
    except (OSError, TypeError, ValueError) as error:
        warnings.append(f"历史读取失败，使用声明初值：{_error_text(store, error)}")
        return None


class FirstPiece:
    """Choose donors in input order, then score the in-memory recipe on each recipient."""

    def __init__(self, rows, assess, run_id, warnings):
        self.rows = rows
        self.assess = assess
        self.run_id = run_id
        self.warnings = warnings

    def waves(self, runnable):
        groups = {}
        for index, row in enumerate(runnable):
            item = row.prepared
            if item.history_id is None and _candidate_layout(item)[0]:
                groups.setdefault(_record_signature(item)[0], []).append(index)
        return {group[0]: group[1:] for group in groups.values() if len(group) > 1}

    def donate(self, item, outcome, recipients):
        if outcome is None:
            return
        if isinstance(outcome, AutomaticPreparedResult):
            if not outcome.passed:
                return
            item, outcome = outcome.prepared, outcome.fit_result
        decision = self.assess(item.problem, outcome)
        record = make_record(item, outcome, run_id=self.run_id, passed=decision.passed)
        if record is None:
            return
        for recipient in recipients:
            chosen, message = select_start(recipient, (record,))
            self.rows[recipient.dataset_id] = chosen
            self.warnings.append(f"{recipient.dataset_id}: 首片 {item.dataset_id}，{message}")


def _accepted(result, row, prepared):
    if prepared is None or row.fit_result.best_candidate is None:
        return False
    dataset = result.updated_project.datasets[prepared.dataset_index]
    if dataset.last_valid_result is not row.fit_result:
        return False
    state = dataset.automation
    return result.mode == "independent" or (
        state.role is AutomaticRole.SINGLE and state.status is AutomaticStatus.PASSED
    )


def _archive(result, prepared_rows, assess, joint, run_id):
    yield from joint.archive(result, run_id, assess)
    for row in result.datasets:
        prepared = prepared_rows.get(row.dataset_id)
        if not _accepted(result, row, prepared):
            continue
        decision = assess(prepared.problem, row.fit_result)
        record = make_record(prepared, row.fit_result, run_id=run_id, passed=decision.passed)
        if record is not None:
            yield row.dataset_id, record


def _finish(result, prepared_rows, store, assess, warnings, pending, joint, run_id):
    if warnings:
        result = replace(result, warnings=(*result.warnings, *warnings))
    if not store.write_enabled or result.updated_project.fit_config.skip_profiles or result.cancelled:
        return result
    archive = tuple(_archive(result, prepared_rows, assess, joint, run_id))
    if pending is not None:
        pending.extend(archive)
        return result
    return PendingFit(result, archive).publish(store)


def _record_execution(
    project, *args, transaction, automatic, prepare_dataset, joint=None, multistart_once=False, **options
):
    if not any(getattr(project.fit_config, key) is not None for key in FIT_INTENTS):
        return transaction(project, *args, prepare_dataset=prepare_dataset, **options)
    # Automatic transactions take an import batch id before the progress callback.
    *scope, progress, checkpoint, cancelled = args
    log = ExecutionLog(project, automatic, progress, joint.prepared if joint else None)

    def prepare(*values):
        prepared = prepare_dataset(*values)
        log.record_start(prepared)
        return prepared

    def publish(value):
        checkpoint(log.freeze(value))

    callback = publish if checkpoint is not None else None
    result = log.attach(transaction(project, *scope, log, callback, cancelled, prepare_dataset=prepare, **options))
    if result.cancelled and joint is not None:
        stopped = stopped_project(result.updated_project, log, joint, scope[0] if scope else None, multistart_once)
        if stopped.refinement_restart is not None:
            if checkpoint is not None:
                checkpoint(stopped)
            return replace(result, updated_project=stopped)
    return result


def _configure_starts(project, automatic, store, assess, warnings, options, run_id):
    config = project.fit_config
    strategy = config.effective_strategy(automatic)
    read = project.refinement_restart is None and store is not None and store.read_enabled
    records = _read(store, warnings) if read and strategy != "global" else None
    archive = _archive_enabled(project, store)
    joint = JointHistory({}, records, warnings, project.refinement_restart, archive_enabled=archive)
    options["fit_joint"] = partial(options["fit_joint"], joint_history=joint)
    if (
        records is not None
        and config.batch_fit_mode == "independent"
        and not config.skip_profiles
        and strategy == "smart"
    ):
        options["first_piece"] = FirstPiece(joint.prepared, assess, run_id, warnings)
    return joint


def _prepare_start(prepare_dataset, joint, restart, single):
    frozen = {row.dataset_id: row for row in restart.starts} if restart else {}

    def prepare(*values):
        prepared = prepare_dataset(*values)
        if restart is not None:
            prepared = restore_start(prepared, frozen[prepared.dataset_id])
        elif joint.records is not None and single:
            prepared, message = select_start(prepared, joint.records)
            joint.warnings.append(f"{prepared.dataset_id}: {message}")
        joint.prepared[prepared.dataset_id] = prepared
        return prepared

    return prepare


def _configure_multistart(restart, requested, options):
    once = requested or (restart is not None and restart.multistart_once)
    if once:
        for name in ("fit_dataset", "fit_joint"):
            options[name] = partial(options[name], multistart_once=True)
    return once


def _run(project, *args, transaction, store, automatic, assess, prepare_dataset, pending, multistart_once, **options):
    restart = project.refinement_restart
    validate_restart(project, automatic, args[0] if automatic else None, multistart_once)
    once = _configure_multistart(restart, multistart_once, options)
    resume_only = restart is None and any(d.checkpoint is not None for d in project.datasets)
    if resume_only or _untracked_global(project, automatic, store):
        return transaction(project, *args, prepare_dataset=prepare_dataset, **options)
    warnings = []
    run_id = uuid4().hex
    joint = _configure_starts(project, automatic, store, assess, warnings, options, run_id)
    prepare = _prepare_start(prepare_dataset, joint, restart, automatic or project.batch_mode != "joint")
    if restart is not None:
        project = replace(project, refinement_restart=None)
    result = transaction(project, *args, prepare_dataset=prepare, joint=joint, multistart_once=once, **options)
    if restart is not None or store is None:
        return result
    return _finish(result, joint.prepared, store, assess, warnings, pending, joint, run_id)


def _untracked_global(project, automatic, store):
    return project.fit_config.effective_strategy(automatic) == "global" and not _archive_enabled(project, store)


def _archive_enabled(project, store):
    return (
        store is not None
        and store.write_enabled
        and not project.fit_config.skip_profiles
        and project.refinement_restart is None
    )


def with_history(transaction, *, automatic, store, assess, pending=None, multistart_once=False):
    transaction = partial(_record_execution, transaction=transaction, automatic=automatic)
    return partial(
        _run,
        transaction=transaction,
        store=store,
        automatic=automatic,
        assess=assess,
        pending=pending,
        multistart_once=multistart_once,
    )
