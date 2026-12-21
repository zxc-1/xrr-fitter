"""Automatic per-layer projections and batch uniformity summaries."""

from __future__ import annotations

from collections import defaultdict
from math import sqrt

from xrr_fitter.io.export_evidence import ExportStatistics
from xrr_fitter.model.automation import (
    AutomaticDatasetSummary,
    AutomaticLayerResult,
    AutomaticResultSummary,
    AutomaticRole,
    AutomaticStatus,
    LayerUniformitySummary,
    layer_parameter_path,
)
from xrr_fitter.model.fitting import FitCandidate
from xrr_fitter.model.parameters import ParameterDefinition
from xrr_fitter.model.project import DatasetProject, XrrProject
from xrr_fitter.model.structure import LayerSpec, PeriodicBlock
from xrr_fitter.physics.materials import (
    CLASSICAL_ELECTRON_RADIUS_A,
    material_sld,
)
from xrr_fitter.services.result_members import group_key, joint_projection, stale_joint_members

UNKNOWN_DENSITY_NOTE = "配比未知，无法换算"


def _automatic_datasets(
    project: XrrProject,
    import_batch_id: str | None,
) -> tuple[DatasetProject, ...]:
    return tuple(
        dataset
        for dataset in project.datasets
        if dataset.automation.role is not AutomaticRole.MANUAL
        and (import_batch_id is None or dataset.automation.import_batch_id == import_batch_id)
    )


def selected_candidate(dataset: DatasetProject, selected_id: str | None) -> FitCandidate | None:
    """Resolve the persisted UI selection without changing the numerical winner."""
    result = dataset.last_valid_result
    if result is None:
        return None
    if selected_id is None:
        return result.best_candidate
    return next((item for item in result.candidates if item.candidate_id == selected_id), None)


def _parameter_map(candidate: FitCandidate | None) -> dict[str, float] | None:
    if candidate is None or not candidate.valid:
        return None
    return {parameter.name: parameter.value for parameter in candidate.parameters}


def _layer_value(
    dataset: DatasetProject,
    parameters: dict[str, float],
    name: str,
) -> float:
    if name in parameters:
        return parameters[name]
    setting = next(
        (value for value in dataset.parameter_settings if value.name == name and value.locked),
        None,
    )
    if setting is None:
        raise ValueError(f"automatic result candidate is missing parameter: {name}")
    return setting.initial


def _direct_sld(
    dataset: DatasetProject,
    layer: LayerSpec,
    parameters: dict[str, float],
    prefix: str,
) -> complex:
    declared = layer.material.sld_override_a2
    assert declared is not None
    real_name = f"{prefix}.sld_real_a2"
    imag_name = f"{prefix}.sld_imag_a2"
    real = _layer_value(dataset, parameters, real_name)
    imag = parameters.get(imag_name)
    if imag is None:
        imag = next(
            (value.initial for value in dataset.parameter_settings if value.name == imag_name and value.locked),
            declared.imag,
        )
    return complex(real, imag)


def _layer_result(
    dataset: DatasetProject,
    layer: LayerSpec,
    layer_index: int,
    parameters: dict[str, float],
    *,
    sublayer_index: int | None = None,
    repeats: int | None = None,
    drift_target: str | None = None,
    top_roughness_a: float | None = None,
) -> AutomaticLayerResult:
    prefix = layer_parameter_path(layer_index, sublayer_index)
    thickness = _layer_value(dataset, parameters, f"{prefix}.thickness_a")
    roughness = _layer_value(dataset, parameters, f"{prefix}.roughness_a")
    material = layer.material
    if material.sld_override_a2 is None:
        density_scale = _layer_value(
            dataset,
            parameters,
            f"{prefix}.density_scale",
        )
        sld = material_sld(
            material,
            density_scale,
            dataset.beam.effective_wavelength_a,
        )
        nominal_density = material.bulk_density_g_cm3
        assert nominal_density is not None
        fitted_density = nominal_density * density_scale
        density_note = None
    else:
        density_scale = 1.0
        sld = _direct_sld(dataset, layer, parameters, prefix)
        nominal_density = None
        fitted_density = None
        density_note = UNKNOWN_DENSITY_NOTE
    return AutomaticLayerResult(
        dataset_id=dataset.dataset_id,
        layer_index=layer_index,
        material_name=material.name,
        thickness_a=thickness,
        roughness_a=roughness,
        sld_real_a2=sld.real,
        sld_imag_a2=sld.imag,
        electron_density_a3=sld.real / CLASSICAL_ELECTRON_RADIUS_A,
        nominal_density_g_cm3=nominal_density,
        density_scale=density_scale,
        fitted_density_g_cm3=fitted_density,
        density_note=density_note,
        sublayer_index=sublayer_index,
        repeats=repeats,
        drift_target=drift_target,
        top_roughness_a=top_roughness_a,
    )


def _periodic_rows(
    dataset: DatasetProject, block: PeriodicBlock, index: int, parameters: dict[str, float]
) -> tuple[AutomaticLayerResult, ...]:
    top = None
    if block.top_roughness_a is not None:
        top = _layer_value(dataset, parameters, f"component.{index}.top_roughness_a")
    # Derived repeat coordinates are not independent measurements.
    return tuple(
        _layer_result(
            dataset,
            layer,
            index,
            parameters,
            sublayer_index=subindex,
            repeats=block.repeats,
            drift_target=block.drift.target if block.drift is not None else None,
            top_roughness_a=top if subindex == 0 else None,
        )
        for subindex, layer in enumerate(block.layers)
    )


def _layer_rows(dataset: DatasetProject, candidate: FitCandidate | None) -> tuple[AutomaticLayerResult, ...]:
    structure = dataset.structure
    parameters = _parameter_map(candidate)
    if structure is None or parameters is None:
        return ()
    # A GUI refresh can still hold an earlier result while the stack is edited.
    if not all(isinstance(component, (LayerSpec, PeriodicBlock)) for component in structure.components):
        return ()
    rows = []
    for index, component in enumerate(structure.components):
        if isinstance(component, LayerSpec):
            rows.append(_layer_result(dataset, component, index, parameters))
        else:
            rows.extend(_periodic_rows(dataset, component, index, parameters))
    return tuple(rows)


def _passed(dataset: DatasetProject, candidate: FitCandidate | None) -> bool:
    result = dataset.last_valid_result
    return (
        dataset.automation.status is AutomaticStatus.PASSED
        and candidate is not None
        and candidate is result.best_candidate
        and (result.execution is None or (result.execution.automatic and not result.execution.preview))
    )


def _dataset_summary(dataset: DatasetProject, candidate: FitCandidate | None) -> AutomaticDatasetSummary:
    return AutomaticDatasetSummary(
        dataset_id=dataset.dataset_id,
        status=dataset.automation.status,
        statistics_member=dataset.automation.statistics_member and _passed(dataset, candidate),
        reason=dataset.automation.reason,
        layers=() if dataset.automation.status is AutomaticStatus.PENDING else _layer_rows(dataset, candidate),
    )


def _uniformity_row(
    fit_group_id: str,
    layers: list[AutomaticLayerResult],
) -> LayerUniformitySummary:
    layer = layers[0]
    thicknesses = tuple(item.thickness_a for item in layers)
    mean = sum(thicknesses) / len(thicknesses)
    population_std = sqrt(sum((value - mean) ** 2 for value in thicknesses) / len(thicknesses))
    cv_percent = 0.0 if mean == 0.0 else population_std / mean * 100.0
    relative_range = 0.0 if mean == 0.0 else (max(thicknesses) - min(thicknesses)) / mean * 100.0
    return LayerUniformitySummary(
        fit_group_id=fit_group_id,
        layer_index=layer.layer_index,
        material_name=layer.material_name,
        sublayer_index=layer.sublayer_index,
        repeats=layer.repeats,
        drift_target=layer.drift_target,
        count=len(thicknesses),
        mean_thickness_a=mean,
        minimum_thickness_a=min(thicknesses),
        maximum_thickness_a=max(thicknesses),
        population_std_a=population_std,
        cv_percent=cv_percent,
        relative_range_percent=relative_range,
    )


def _layer_key(dataset: DatasetProject, layer: AutomaticLayerResult):
    return group_key(dataset), layer.layer_path, layer.material_name, layer.repeats, layer.drift_target


def _qualified_layers(
    datasets: tuple[DatasetProject, ...],
    summaries: tuple[AutomaticDatasetSummary, ...],
):
    grouped = defaultdict(list)
    for dataset, summary in zip(datasets, summaries, strict=True):
        if not summary.statistics_member or dataset.automation.fit_group_id is None:
            continue
        for layer in summary.layers:
            grouped[_layer_key(dataset, layer)].append(layer)
    return grouped


def summarize_automatic_results(
    project: XrrProject,
    import_batch_id: str | None = None,
) -> AutomaticResultSummary:
    """Project automatic results into per-layer values and batch statistics."""
    datasets = _automatic_datasets(project, import_batch_id)
    selected_ids = dict(project.ui_state.selected_candidate_ids)
    stale = stale_joint_members(datasets)
    summaries = tuple(
        _dataset_summary(d, None if d.dataset_id in stale else selected_candidate(d, selected_ids.get(d.dataset_id)))
        for d in datasets
    )
    groups = _qualified_layers(datasets, summaries)
    return AutomaticResultSummary(
        import_batch_id=import_batch_id,
        datasets=summaries,
        uniformity=tuple(_uniformity_row(group[0], rows) for (group, *_), rows in groups.items()),
    )


def _joint_thickness_axes(report, dataset_id):
    for axis, references in zip(report.correlation_names, report.parameter_members, strict=True):
        for ref in references:
            if ref.dataset_id == dataset_id and ref.parameter_name.endswith(".thickness_a"):
                yield ref.parameter_name, axis if len(references) > 1 else None


def _free_thickness(definition: ParameterDefinition) -> bool:
    return definition.name.endswith(".thickness_a") and not definition.locked and not definition.constrained


def _thickness_axes(dataset: DatasetProject, selected: FitCandidate):
    result = dataset.last_valid_result
    report = result.uncertainty
    if report is not None and report.parameter_members is not None:
        if report.candidate_id == selected.candidate_id:
            yield from _joint_thickness_axes(report, dataset.dataset_id)
        return
    for definition in result.parameter_definitions:
        if _free_thickness(definition):
            yield definition.name, None


def _thickness_measurements(datasets, selected):
    axes = set()
    shared = {}
    for dataset in datasets:
        key = dataset.dataset_id
        shared[key] = {}
        for name, axis in _thickness_axes(dataset, selected[key]):
            if axis is not None:
                shared[key][name] = axis
            axes.add((key, name) if axis is None else (None, axis))
    return len(axes), shared


def _layer_counts(dataset: DatasetProject, summary: AutomaticDatasetSummary, layers) -> tuple[tuple[str, int], ...]:
    return tuple((row.layer_path, len(layers.get(_layer_key(dataset, row), ()))) for row in summary.layers)


def _publication_counts(datasets, selected):
    summaries = tuple(_dataset_summary(d, selected[d.dataset_id]) for d in datasets)
    layers = _qualified_layers(datasets, summaries)
    counts = {d.dataset_id: _layer_counts(d, summary, layers) for d, summary in zip(datasets, summaries, strict=True)}
    passed = sum(_passed(d, selected[d.dataset_id]) for d in datasets)
    return passed, counts, {summary.dataset_id for summary in summaries if summary.statistics_member}


def _joint_groups(groups, automatic):
    members = {}
    retries = 0
    for key, group in groups.items():
        members[key] = tuple(d.dataset_id for d in group if joint_projection(d))
        # Insufficient prefits may carry the isolation role without a joint solve or retry.
        if automatic and members[key]:
            retries += sum(d.automation.role is AutomaticRole.ISOLATED_RETRY for d in group)
    return members, retries


def _batch_statistics(datasets, selected, automatic):
    groups = defaultdict(list)
    for dataset in datasets:
        groups[group_key(dataset) if automatic else None].append(dataset)
    passed, counts, qualified = _publication_counts(datasets, selected) if automatic else (0, {}, set())
    members, retries = _joint_groups(groups, automatic)
    actual = sum(map(len, members.values()))
    for key, group in groups.items():
        count, shared = _thickness_measurements(group, selected)
        for dataset in group:
            name = dataset.dataset_id
            yield (
                name,
                ExportStatistics(
                    selected_count=len(datasets),
                    actual_joint_count=actual,
                    isolated_retry_count=retries,
                    passed_count=passed,
                    statistics_member=name in qualified,
                    joint_members=members[key],
                    layer_statistics_counts=counts.get(name, ()),
                    independent_thickness_count=count,
                    shared_thickness=tuple(shared[name].items()),
                ),
            )


def _execution_batches(project: XrrProject):
    batches = defaultdict(list)
    for dataset in project.datasets:
        execution = dataset.last_valid_result.execution
        if execution is not None:
            batch = dataset.automation.import_batch_id if execution.automatic else None
            batches[execution.automatic, batch, execution.batch_fit_mode].append(dataset)
    return batches


def export_statistics(project: XrrProject, selected: dict[str, FitCandidate]) -> dict[str, ExportStatistics]:
    """Project recorded work, never a request to run a particular solver."""
    if stale := stale_joint_members(project.datasets):
        raise ValueError(f"joint members or winner changed; refit required: {', '.join(sorted(stale))}")
    statistics = {}
    for (automatic, _, _), datasets in _execution_batches(project).items():
        statistics.update(_batch_statistics(datasets, selected, automatic))
    return statistics
