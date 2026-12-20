"""Automatic per-layer projections and batch uniformity summaries."""

from __future__ import annotations

from math import sqrt

from xrr_fitter.model.automation import (
    AutomaticDatasetSummary,
    AutomaticLayerResult,
    AutomaticResultSummary,
    AutomaticRole,
    AutomaticStatus,
    LayerUniformitySummary,
    layer_parameter_path,
)
from xrr_fitter.model.project import DatasetProject, XrrProject
from xrr_fitter.model.structure import LayerSpec, PeriodicBlock
from xrr_fitter.physics.materials import (
    CLASSICAL_ELECTRON_RADIUS_A,
    material_sld,
)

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


def _parameter_map(dataset: DatasetProject) -> dict[str, float] | None:
    result = dataset.last_valid_result
    candidate = None if result is None else result.best_candidate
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


def _layer_rows(dataset: DatasetProject) -> tuple[AutomaticLayerResult, ...]:
    structure = dataset.structure
    parameters = _parameter_map(dataset)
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


def _dataset_summary(dataset: DatasetProject) -> AutomaticDatasetSummary:
    return AutomaticDatasetSummary(
        dataset_id=dataset.dataset_id,
        status=dataset.automation.status,
        statistics_member=dataset.automation.statistics_member,
        reason=dataset.automation.reason,
        layers=() if dataset.automation.status is AutomaticStatus.PENDING else _layer_rows(dataset),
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


def _uniformity(
    datasets: tuple[DatasetProject, ...],
    summaries: tuple[AutomaticDatasetSummary, ...],
) -> tuple[LayerUniformitySummary, ...]:
    grouped: dict[tuple[str, str, str, int | None, str | None], list[AutomaticLayerResult]] = {}
    for dataset, summary in zip(datasets, summaries, strict=True):
        group_id = dataset.automation.fit_group_id
        if summary.status is not AutomaticStatus.PASSED or not summary.statistics_member or group_id is None:
            continue
        for layer in summary.layers:
            key = (group_id, layer.layer_path, layer.material_name, layer.repeats, layer.drift_target)
            grouped.setdefault(key, []).append(layer)
    return tuple(_uniformity_row(key[0], layers) for key, layers in grouped.items())


def summarize_automatic_results(
    project: XrrProject,
    import_batch_id: str | None = None,
) -> AutomaticResultSummary:
    """Project automatic results into per-layer values and batch statistics."""
    datasets = _automatic_datasets(project, import_batch_id)
    summaries = tuple(_dataset_summary(dataset) for dataset in datasets)
    return AutomaticResultSummary(
        import_batch_id=import_batch_id,
        datasets=summaries,
        uniformity=_uniformity(datasets, summaries),
    )
