"""Bind local recomputation to its original inputs, not the live recipe store."""

from dataclasses import replace

from xrr_fitter.model.provenance import _dataclass_payload, _identity_sha256
from xrr_fitter.model.refinement_restart import FrozenJointStart, FrozenStart, RefinementRestart
from xrr_fitter.services.batch import AUTOMATIC_RUNNABLE_STATUSES

NON_INPUTS = frozenset({"source_path", "display_name", "last_valid_result", "checkpoint", "structure_evidence"})


def _restart_input(dataset):
    values = _dataclass_payload(dataset, NON_INPUTS)
    checkpoint = dataset.checkpoint
    if checkpoint is not None:
        # A sibling's resumable prefix must not silently become a fresh local solve.
        values["checkpoint"] = (checkpoint.stage, checkpoint.joint_layout_fingerprint, checkpoint.execution)
    return values


def _owner(project, restart, *, whole_project=False):
    batch = restart.import_batch_id
    inputs = tuple(
        _restart_input(d)
        for d in project.datasets
        if whole_project or batch is None or d.automation.import_batch_id == batch
    )
    return _identity_sha256(
        (
            "refinement-restart-v1",
            project.algorithm_version,
            project.fit_config,
            project.batch_mode,
            project.sharing_rules,
            project.constraint_rules,
            project.measurement_preset,
            inputs,
            _dataclass_payload(restart, frozenset({"owner_sha256"})),
        )
    )


def rebind_original_restart(project):
    """Migrate the original all-input v1 seal only after verifying its entire snapshot."""
    restart = project.refinement_restart
    if restart is None or restart.import_batch_id is None or any(d.checkpoint for d in project.datasets):
        return project
    scoped = _owner(project, restart)
    if restart.owner_sha256 == scoped or restart.owner_sha256 != _owner(project, restart, whole_project=True):
        return project
    return replace(project, refinement_restart=replace(restart, owner_sha256=scoped))


def validate_restart(project, automatic, import_batch_id, multistart_once=None):
    restart = project.refinement_restart
    if restart is None:
        return
    if (automatic, import_batch_id) != (restart.automatic, restart.import_batch_id):
        raise ValueError("refinement restart entry point or scope changed")
    if multistart_once and not restart.multistart_once:
        raise ValueError("refinement restart multistart setting changed")
    if restart.owner_sha256 != _owner(project, restart):
        raise ValueError("refinement restart inputs, settings or evidence changed; clear results before rerunning")


def freeze_start(prepared):
    recipes = ()
    if prepared.history_id is not None:
        recipes = ((prepared.history_id, prepared.initials), *prepared.history_alternatives)
    return FrozenStart(prepared.dataset_id, prepared.problem.config.master_seed, recipes)


def restore_start(prepared, start):
    if start.seed != prepared.problem.config.master_seed or start.dataset_id != prepared.dataset_id:
        raise ValueError("refinement restart seed or member changed")
    identifier, initials = start.recipes[0] if start.recipes else (None, ())
    return replace(prepared, history_id=identifier, initials=initials, history_alternatives=start.recipes[1:])


def capture_joint(request, rows):
    problem = request.problem
    starts = tuple(freeze_start(rows[key]) for key in problem.dataset_ids)
    return FrozenJointStart(problem.layout_fingerprint, starts, tuple(map(float, request.initial_unit_vector)))


def joint_restart_vector(problem, group):
    keys = tuple(row.dataset_id for row in group.starts)
    if keys != problem.dataset_ids or group.layout != problem.layout_fingerprint:
        raise ValueError("refinement restart joint layout or members changed")
    return group.vector


def restore_joint(request, group, rows):
    vector = joint_restart_vector(request.problem, group)
    for row in group.starts:
        rows[row.dataset_id] = restore_start(rows[row.dataset_id], row)
    return replace(request, initial_unit_vector=vector)


def _pending_groups(project, joint, automatic):
    groups = (*joint.captured, *joint.frozen)
    if not automatic:
        return groups
    # Automatic publication is incremental. Already accepted groups will not be scheduled again.
    pending = {
        d.dataset_id
        for d in project.datasets
        if d.automation.status in AUTOMATIC_RUNNABLE_STATUSES
        and not (d.checkpoint and d.checkpoint.joint_layout_fingerprint)
    }
    return tuple(g for g in groups if all(row.dataset_id in pending for row in g.starts))


def stopped_project(project, log, joint, import_batch_id, once):
    if log.strategy == "global":
        return project
    # Joint history can replace member evidence. Preserve the actual prefit separately.
    rows = {**joint.prepared, **joint.original}
    # A checkpoint identifies a solver prefix, not the selected automatic batch.
    if not rows or (import_batch_id is None and all(d.checkpoint for d in project.datasets if d.dataset_id in rows)):
        return project
    starts = tuple(freeze_start(rows[d.dataset_id]) for d in project.datasets if d.dataset_id in rows)
    groups = _pending_groups(project, joint, log.automatic)
    restart = RefinementRestart(log.automatic, import_batch_id, once, starts, groups, tuple(log.completed), "0" * 64)
    return replace(project, refinement_restart=replace(restart, owner_sha256=_owner(project, restart)))
