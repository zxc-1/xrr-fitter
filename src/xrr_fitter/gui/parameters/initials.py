"""Keep initial-value intent separate from bounds, participation and display units."""

from __future__ import annotations

from dataclasses import replace

import xrr_fitter.api as api
from xrr_fitter.gui.parameters.table import VALUE_COLUMNS, ParameterTable
from xrr_fitter.gui.results.candidate_row import candidate_is_selectable
from xrr_fitter.gui.results.candidates import persisted_candidate_id


def current_setting(dataset: api.DatasetProject, definition: api.ParameterDefinition) -> api.ParameterSetting:
    for setting in dataset.parameter_settings:
        if setting.name == definition.name:
            return setting
    return api.ParameterSetting(
        definition.name,
        definition.initial,
        definition.lower,
        definition.upper,
        api.ParameterFreedom.from_locked(definition.locked),
    )


def edited_setting(
    table: ParameterTable,
    previous: api.ParameterSetting,
    values: tuple[float, float, float],
    freedom: api.ParameterFreedom,
    column: int,
) -> api.ParameterSetting:
    # Read the entire row: a previously out-of-bounds initial can become valid
    # when the next edit widens the interval. Do not round-trip untouched cells.
    displayed = table.display_values(previous.name)
    converted = table.to_persisted_values(previous.name, *values)
    initial_edited = column == VALUE_COLUMNS[0] or values[0] != displayed[0]
    return replace(
        previous,
        initial=previous.initial if values[0] == displayed[0] else converted[0],
        lower=previous.lower if values[1] == displayed[1] else converted[1],
        upper=previous.upper if values[2] == displayed[2] else converted[2],
        freedom=freedom,
        initial_source="user" if initial_edited else previous.initial_source,
    )


def _without_name[T: (api.ParameterSetting, api.ParameterPrior)](items: tuple[T, ...], name: str) -> tuple[T, ...]:
    return tuple(item for item in items if item.name != name)


def declared_initial(project: api.XrrProject, dataset: api.DatasetProject, name: str) -> float:
    """Compile without the override, leaving the actual project's bounds, priors and undo stack intact."""
    original = replace(
        dataset,
        parameter_settings=_without_name(dataset.parameter_settings, name),
        parameter_priors=_without_name(dataset.parameter_priors, name),
    )
    snapshot = replace(project, datasets=tuple(original if item is dataset else item for item in project.datasets))
    declarations = api.describe_parameters(snapshot, dataset.dataset_id)
    return {item.name: item.initial for item in declarations}[name]


def _adopted_candidate(project: api.XrrProject, dataset: api.DatasetProject):
    result = dataset.last_valid_result
    if result is None:
        return None
    selected = persisted_candidate_id(project, dataset.dataset_id)
    if selected is None:
        return result.best_candidate
    return next((item for item in result.candidates if item.candidate_id == selected), None)


def result_initial(
    project: api.XrrProject, dataset: api.DatasetProject, definition: api.ParameterDefinition
) -> float | None:
    """Use the adopted candidate's stored physical units, never its rounded display or a preview."""
    if definition.locked or definition.constrained:
        return None
    candidate = _adopted_candidate(project, dataset)
    if not candidate_is_selectable(candidate):
        return None
    setting = current_setting(dataset, definition)
    # RANGE_ONLY preferences can extend outside the compiled physical bounds.
    lower = max(definition.lower, setting.lower)
    upper = min(definition.upper, setting.upper)
    for item in candidate.parameters:
        if item.name == definition.name and lower <= item.value <= upper:
            return item.value
    return None
