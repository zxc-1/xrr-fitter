"""Attach explicit periodic stacks to imported curves as one project edit."""

from __future__ import annotations

from collections.abc import Iterator, Sequence

from xrr_fitter.evaluation import EvaluationConstraintError
from xrr_fitter.io.source import dataset_by_id
from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.model.project import DatasetProject, XrrProject
from xrr_fitter.model.structure import PeriodicBlock, StructureSpec
from xrr_fitter.services import fitting
from xrr_fitter.services.batch_routing import automatic_group_id, automatic_physical_signature
from xrr_fitter.services.datasets import service_seed_branches
from xrr_fitter.services.fitting_phases.operations import _require_valid_initial
from xrr_fitter.services.fitting_phases.sharing import _component_identity
from xrr_fitter.services.parameters import validate_parameter_priors
from xrr_fitter.services.structures import set_structure


def _periodic(structure: StructureSpec | None) -> bool:
    return structure is not None and any(isinstance(c, PeriodicBlock) for c in structure.components)


def _template_structure(project: XrrProject, template: StructureSpec | str) -> StructureSpec:
    structure = dataset_by_id(project, template).structure if isinstance(template, str) else template
    if not isinstance(structure, StructureSpec) or not _periodic(structure):
        raise ValueError("a periodic template requires at least one PeriodicBlock")
    return structure


def _target_ids(project: XrrProject, dataset_ids: Sequence[str]) -> tuple[str, ...]:
    if project.batch_mode == "joint" or project.fit_config.batch_fit_mode == "custom-joint":
        raise ValueError("periodic template binding cannot replace a custom joint model")
    if project.measurement_preset is None:
        raise ValueError("automatic fit requires a measurement preset")
    if isinstance(dataset_ids, str) or not dataset_ids:
        raise ValueError("select at least one imported dataset")
    ids = tuple(dataset_ids)
    if len(ids) != len(set(ids)):
        raise ValueError("dataset_ids must be unique")
    for dataset_id in ids:
        if dataset_by_id(project, dataset_id).automation.role is AutomaticRole.MANUAL:
            raise ValueError(f"periodic binding requires an automatic import: {dataset_id}")
    return ids


def _stack_identity(stack: StructureSpec) -> tuple[object, ...]:
    return stack.fronting, tuple(_component_identity(c) for c in stack.components), stack.backing


def _bind_point(
    project: XrrProject, dataset_id: str, structure: StructureSpec, source: str | tuple[str, ...]
) -> XrrProject:
    current = dataset_by_id(project, dataset_id).structure
    if current is not None and _periodic(current):
        # A prior cell carries this point's own thicknesses and drift amplitude.
        if _stack_identity(current) == _stack_identity(structure):
            return project
        if isinstance(source, str):
            raise ValueError(f"incompatible automatic periodic members: {source}, {dataset_id}")
        raise ValueError(f"{dataset_id}: incompatible periodic template (selected: {', '.join(source)})")
    try:
        return set_structure(project, dataset_id, structure)
    except (OSError, TypeError, ValueError) as error:
        raise ValueError(f"{dataset_id}: {error}") from error


def _group_id(project: XrrProject, dataset: DatasetProject) -> str:
    batch = dataset.automation.import_batch_id
    assert batch is not None and project.measurement_preset is not None
    return automatic_group_id(batch, automatic_physical_signature(dataset, project.measurement_preset))


def _prepare(project: XrrProject, dataset_id: str, seed: int) -> fitting.PreparedDatasetFit:
    try:
        item = fitting.prepare_dataset_fit(project, dataset_id, seed)
        validate_parameter_priors(item.problem.parameter_definitions, item.updated_dataset.parameter_priors)
        _require_valid_initial(fitting.evaluate_declared_initial(item.problem))
        return item
    except (OSError, TypeError, ValueError, EvaluationConstraintError) as error:
        raise ValueError(f"{dataset_id}: {error}") from error


def _affected_groups(project: XrrProject, ids: tuple[str, ...]) -> Iterator[tuple[str, tuple[str, ...]]]:
    runnable = set(fitting._automatic_dataset_ids(project, None))
    groups: dict[str, list[str]] = {}
    for dataset_id in ids:
        key = _group_id(project, dataset_by_id(project, dataset_id))
        if project.fit_config.batch_fit_mode == "independent" or dataset_id not in runnable:
            yield key, (dataset_id,)
        else:
            groups[key] = []
    if not groups:
        return
    for dataset in project.datasets:
        if dataset.dataset_id not in runnable or not _periodic(dataset.structure):
            continue
        group = groups.get(_group_id(project, dataset))
        if group is not None:
            group.append(dataset.dataset_id)
    for key, group in groups.items():
        yield key, tuple(group)


def _validate_groups(project: XrrProject, ids: tuple[str, ...]) -> None:
    seeds, _, _ = service_seed_branches(project)
    for key, group in _affected_groups(project, ids):
        members = tuple(_prepare(project, dataset_id, seeds[dataset_id]) for dataset_id in group)
        # Dry run only: the solver owns the shared coordinates and can release roughness.
        fitting.automatic_sharing_rules(members, key, share_roughness=True)


def bind_periodic_template(
    project: XrrProject, dataset_ids: Sequence[str], template: StructureSpec | str
) -> XrrProject:
    """Bind a structure or another dataset's declaration, never its fit or instrument.

    Existing periodic targets must be compatible and keep their point-local
    values. No project is published until all affected routes have validated.
    """
    ids = _target_ids(project, dataset_ids)
    structure = _template_structure(project, template)
    source = template if isinstance(template, str) else ids
    updated = project
    for dataset_id in ids:
        updated = _bind_point(updated, dataset_id, structure, source)
    _validate_groups(updated, ids)
    return updated
