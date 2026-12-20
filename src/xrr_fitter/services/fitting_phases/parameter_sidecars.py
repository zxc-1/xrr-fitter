"""Reconcile parameter settings, priors, and sharing rules against declarations."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import (
    ParameterCoordinate,
    ParameterDefinition,
    ParameterPrior,
    ParameterSetting,
    SharingRule,
)
from xrr_fitter.model.project import DatasetProject, XrrProject
from xrr_fitter.services.datasets import _prepared_current

from .base import _dataset_index


@dataclass(frozen=True, slots=True)
class _SharingProblemView:
    parameter_definitions: tuple[ParameterDefinition, ...]
    variables: tuple[ParameterCoordinate, ...]
    instrument: InstrumentSpec


def _validate_parameter_priors(
    definitions: tuple[ParameterDefinition, ...],
    priors: tuple[ParameterPrior, ...],
) -> None:
    """Reject stale/duplicate prior sidecars during fit preflight."""
    if len({prior.name for prior in priors}) != len(priors):
        raise ValueError("parameter prior names must be unique")
    by_name = {definition.name: definition for definition in definitions}
    for prior in priors:
        definition = by_name.get(prior.name)
        if definition is None:
            raise ValueError(f"unknown parameter name: {prior.name}")
        if definition.constrained:
            raise ValueError(f"cannot assign a prior to constrained parameter: {prior.name}")
        replace(definition, prior=prior.prior)


def _project_without_parameter_sidecars(
    project: XrrProject,
    index: int,
) -> XrrProject:
    datasets = list(project.datasets)
    datasets[index] = replace(
        datasets[index],
        parameter_settings=(),
        parameter_priors=(),
    )
    return replace(project, datasets=tuple(datasets))


def reconciled_settings(
    project: XrrProject,
    index: int,
    settings: tuple[ParameterSetting, ...],
    *,
    compiled_parameter_definitions: Callable,
) -> tuple[ParameterSetting, ...]:
    dataset = project.datasets[index]
    retained = []
    seen: set[str] = set()
    for setting in settings:
        if setting.name in seen:
            continue
        candidate = (*retained, setting)
        try:
            compiled_parameter_definitions(
                _prepared_current(project, dataset),
                dataset.structure,
                dataset.instrument,
                project.fit_config,
                candidate,
            )
        except ValueError:
            continue
        retained.append(setting)
        seen.add(setting.name)
    return tuple(retained)


def _reconciled_priors(
    definitions: tuple[ParameterDefinition, ...],
    priors: tuple[ParameterPrior, ...],
) -> tuple[ParameterPrior, ...]:
    by_name = {definition.name: definition for definition in definitions}
    retained = []
    seen: set[str] = set()
    for prior in priors:
        if prior.name in seen:
            continue
        definition = by_name.get(prior.name)
        if definition is None or definition.locked or definition.constrained:
            continue
        try:
            replace(definition, prior=prior.prior)
        except ValueError:
            continue
        retained.append(prior)
        seen.add(prior.name)
    return tuple(retained)


def reconcile_parameter_sidecars(
    project: XrrProject,
    dataset_id: str,
    *,
    compiled_parameter_definitions: Callable,
) -> XrrProject:
    """Keep only sidecars that compile against current dataset declarations."""
    index = _dataset_index(project, dataset_id)
    dataset = project.datasets[index]
    if dataset.structure is None:
        reconciled = replace(dataset, parameter_settings=(), parameter_priors=())
    elif not dataset.parameter_settings and not dataset.parameter_priors:
        return project
    else:
        clean = _project_without_parameter_sidecars(project, index)
        settings = reconciled_settings(
            clean,
            index,
            dataset.parameter_settings,
            compiled_parameter_definitions=compiled_parameter_definitions,
        )
        definitions = compiled_parameter_definitions(
            _prepared_current(clean, clean.datasets[index]),
            dataset.structure,
            dataset.instrument,
            project.fit_config,
            settings,
        )
        reconciled = replace(
            dataset,
            parameter_settings=settings,
            parameter_priors=_reconciled_priors(
                definitions,
                dataset.parameter_priors,
            ),
        )
    datasets = list(project.datasets)
    datasets[index] = reconciled
    return replace(project, datasets=tuple(datasets))


def sharing_problem_view(
    project: XrrProject,
    dataset: DatasetProject,
    *,
    compiled_parameter_definitions: Callable,
) -> _SharingProblemView:
    if dataset.structure is None:
        definitions = ()
    else:
        definitions = compiled_parameter_definitions(
            _prepared_current(project, dataset),
            dataset.structure,
            dataset.instrument,
            project.fit_config,
            dataset.parameter_settings,
        )
    variables = tuple(
        ParameterCoordinate(index, definition.name, definition.transform)
        for index, definition in enumerate(definitions)
        if not (definition.locked or definition.constrained)
    )
    return _SharingProblemView(
        parameter_definitions=definitions,
        variables=variables,
        instrument=dataset.instrument,
    )


def reconciled_sharing_rules(
    project: XrrProject,
    *,
    compiled_parameter_definitions: Callable,
    validate_compiled_sharing_rules: Callable,
) -> tuple[SharingRule, ...]:
    """Retain only sharing rules valid for the current effective declarations."""
    if not project.sharing_rules:
        return ()
    dataset_ids = tuple(dataset.dataset_id for dataset in project.datasets)
    problems = tuple(
        sharing_problem_view(
            project,
            dataset,
            compiled_parameter_definitions=compiled_parameter_definitions,
        )
        for dataset in project.datasets
    )
    retained = []
    for rule in project.sharing_rules:
        try:
            validate_compiled_sharing_rules(dataset_ids, problems, (rule,))
        except ValueError:
            continue
        retained.append(rule)
    return tuple(retained)
