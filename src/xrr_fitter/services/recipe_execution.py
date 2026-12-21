"""One history snapshot per new transaction, after validation and before solving."""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import partial
from uuid import uuid4

from xrr_fitter.evaluation import EvaluationConstraintError, encode_physical_vector, evaluate_model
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


@dataclass(frozen=True, slots=True)
class PendingFit:
    result: ProjectFitResult
    records: tuple[tuple[str, FitHistoryRecord], ...]

    def publish(self, store):
        warnings = []
        for dataset_id, record in self.records:
            try:
                publish(store, record)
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


def _record_execution(project, *args, transaction, automatic, prepare_dataset, observed=None, **options):
    if not any(getattr(project.fit_config, key) is not None for key in FIT_INTENTS):
        return transaction(project, *args, prepare_dataset=prepare_dataset, **options)
    # Automatic transactions take an import batch id before the progress callback.
    *scope, progress, checkpoint, cancelled = args
    log = ExecutionLog(project, automatic, progress, observed)

    def prepare(*values):
        prepared = prepare_dataset(*values)
        log.record_start(prepared)
        return prepared

    def publish(value):
        checkpoint(log.freeze(value))

    callback = publish if checkpoint is not None else None
    result = transaction(project, *scope, log, callback, cancelled, prepare_dataset=prepare, **options)
    return log.attach(result)


def _run(project, *args, transaction, store, automatic, assess, prepare_dataset, pending, **options):
    if any(d.checkpoint is not None for d in project.datasets):
        return transaction(project, *args, prepare_dataset=prepare_dataset, **options)
    warnings = []
    prepared_rows = {}
    read = store.read_enabled and project.fit_config.effective_strategy(automatic) != "global"
    records = _read(store, warnings) if read else None
    joint = JointHistory(prepared_rows, records, warnings)
    options["fit_joint"] = partial(options["fit_joint"], joint_history=joint)
    run_id = uuid4().hex
    config = project.fit_config
    if (
        records is not None
        and config.batch_fit_mode == "independent"
        and not config.skip_profiles
        and config.effective_strategy(automatic) == "smart"
    ):
        options["first_piece"] = FirstPiece(prepared_rows, assess, run_id, warnings)

    def prepare(*values):
        prepared = prepare_dataset(*values)
        if records is not None and (automatic or project.batch_mode != "joint"):
            prepared, message = select_start(prepared, records)
            warnings.append(f"{prepared.dataset_id}: {message}")
        prepared_rows[prepared.dataset_id] = prepared
        return prepared

    result = transaction(project, *args, prepare_dataset=prepare, observed=prepared_rows, **options)
    return _finish(result, prepared_rows, store, assess, warnings, pending, joint, run_id)


def with_history(transaction, *, automatic, store, assess, pending=None):
    transaction = partial(_record_execution, transaction=transaction, automatic=automatic)
    if store is None or not (store.read_enabled or store.write_enabled):
        return transaction
    return partial(_run, transaction=transaction, store=store, automatic=automatic, assess=assess, pending=pending)
