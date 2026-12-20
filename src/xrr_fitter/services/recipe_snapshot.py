"""Build anonymous fit-history snapshots and compatible starting values."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, replace
from hashlib import sha256
from math import isfinite
from typing import Any

from xrr_fitter.model.analysis import ConfidenceClass, FitResult
from xrr_fitter.model.fit_history import FitHistoryRecord
from xrr_fitter.model.fitting import final_summary
from xrr_fitter.model.project import ALGORITHM_VERSION
from xrr_fitter.model.provenance import _identity_sha256, residual_owner_sha256
from xrr_fitter.model.structure import GradientLayerSpec, PeriodicBlock
from xrr_fitter.services.fit_history import select_by_signature
from xrr_fitter.services.fitting_phases.common import PreparedDatasetFit
from xrr_fitter.services.recipe_matching import physical_signature

MAX_CANDIDATES = 8


def _material_signature(material: Any) -> dict[str, Any]:
    override = material.sld_override_a2
    return {
        "formula": material.formula,
        "density": material.bulk_density_g_cm3,
        "sld": None if override is None else [float(override.real), float(override.imag)],
    }


def _structure_signature(structure: Any) -> dict[str, Any]:
    components = []
    for component in structure.components:
        if isinstance(component, PeriodicBlock):
            layers = component.layers
            components.append(
                {
                    "kind": type(component).__name__,
                    "top_roughness": component.top_roughness_a is not None,
                    "repeats": component.repeats,
                    "drift": _identity_sha256(component.drift),
                    "layers": [_layer_signature(layer) for layer in layers],
                }
            )
        else:
            components.append(_layer_signature(component))
    return {
        "fronting": _material_signature(structure.fronting),
        "components": components,
        "backing": _material_signature(structure.backing),
    }


def _layer_signature(layer: Any) -> dict[str, Any]:
    if isinstance(layer, GradientLayerSpec):
        return {
            "kind": type(layer).__name__,
            "profile": _identity_sha256(
                (
                    layer.upper_sld_a2,
                    layer.lower_sld_a2,
                    layer.microslab_max_a,
                )
            ),
        }
    return {
        "kind": type(layer).__name__,
        "material": _material_signature(layer.material),
        "transition": _identity_sha256(layer.transition),
    }


def _signature_payload(prepared: PreparedDatasetFit) -> dict[str, Any]:
    problem = prepared.problem
    settings = prepared.updated_dataset.parameter_settings
    free = {v.name for v in problem.variables}
    return {
        "version": 1,
        "structure": _structure_signature(problem.structure),
        "beam": asdict(prepared.updated_dataset.beam),
        "angle_offset": prepared.updated_dataset.import_angle_offset_deg,
        "angle_convention": problem.data.angle_convention,
        "resolution_column": problem.data.sigma_q_a_inv is not None,
        "instrument": asdict(replace(problem.instrument, instrument_id=None)),
        "noise_model": problem.config.noise_model,
        "definitions": tuple(
            (definition.name, definition.unit, definition.lower, definition.upper, definition.transform)
            for definition in problem.parameter_definitions
            if not definition.name.startswith("instrument.")
        ),
        "fixed": sorted(s.name for s in settings if s.locked),
        "parameters": {
            d.name: float(d.initial)
            for d in problem.parameter_definitions
            if d.name not in free and not d.name.startswith("instrument.")
        },
        "free_parameters": sorted(free),
        "constraints": _identity_sha256(problem.constraint_rules),
    }


def _measurement_id(prepared: PreparedDatasetFit) -> str:
    data = prepared.problem.data
    return "measurement-" + _identity_sha256((data.two_theta_deg, data.intensity_raw))


def _owned_report(prepared, report, candidate) -> bool:
    if report is None or report.parameter_members is not None or len(report.member_residuals) != 1:
        return False
    (member,) = report.member_residuals
    return (
        report.candidate_id == candidate.candidate_id
        and member.executed
        and member.dataset_id == prepared.dataset_id
        and member.systematic is False
        and member.autocorrelation is False
        and member.owner_sha256 == residual_owner_sha256(prepared.problem, candidate, prepared.dataset_id)
    )


def _result_complete(prepared, result: FitResult) -> bool:
    candidate = result.best_candidate
    final = final_summary(result.stage_summaries)
    return (
        candidate is not None
        and candidate.valid
        and isfinite(float(candidate.objective))
        and not result.skipped_stages
        and final is not None
        and len(final.candidate_ids) > 1
        and candidate.candidate_id in final.candidate_ids
        and _owned_report(prepared, result.uncertainty, candidate)
    )


def _record_signature(prepared: PreparedDatasetFit) -> tuple[str, dict[str, Any]]:
    payload = _signature_payload(prepared)
    return physical_signature(payload), payload


def _record_metadata(result: FitResult, parameters: dict[str, float]) -> dict[str, dict[str, Any]]:
    definitions = {definition.name: definition for definition in result.parameter_definitions}
    return {
        name: {
            "unit": definition.unit,
            "lower": float(definition.lower),
            "upper": float(definition.upper),
            "transform": definition.transform,
        }
        for name, definition in definitions.items()
        if name in parameters
    }


def _record_features(prepared: PreparedDatasetFit, candidate: Any) -> dict[str, Any]:
    qz = candidate.qz_a_inv[prepared.problem.data.fit_mask]
    free_count = len(prepared.problem.variables)
    return {
        "q_min": float(qz.min()),
        "q_max": float(qz.max()),
        "noise_model": candidate.noise_model,
        "degrees_of_freedom": max(0, prepared.problem.objective_point_count - free_count),
    }


def _record_request_is_valid(
    prepared: PreparedDatasetFit,
    result: FitResult,
    run_id: str,
    passed: bool,
) -> bool:
    return (
        isinstance(prepared, PreparedDatasetFit)
        and isinstance(result, FitResult)
        and isinstance(run_id, str)
        and bool(run_id)
        and passed is True
        and not prepared.problem.config.skip_profiles
        and result.confidence is ConfidenceClass.TRUSTED
        and _result_complete(prepared, result)
    )


def make_record(
    prepared: PreparedDatasetFit,
    result: FitResult,
    *,
    run_id: str,
    passed: bool,
) -> FitHistoryRecord | None:
    """Create a new anonymous record only for a formal, trusted single fit."""
    if not _record_request_is_valid(prepared, result, run_id, passed):
        return None
    candidate = result.best_candidate
    assert candidate is not None
    parameters = {item.name: float(item.value) for item in candidate.parameters}
    metadata = _record_metadata(result, parameters)
    signature_key, signature_payload = _record_signature(prepared)
    measurement_id = _measurement_id(prepared)
    record_id = sha256(f"{run_id}:{prepared.dataset_id}:{signature_key}".encode()).hexdigest()[:32]
    record = FitHistoryRecord(
        record_id=record_id,
        run_id=run_id,
        members=(sha256(f"{run_id}:{prepared.dataset_id}".encode()).hexdigest()[:32],),
        model_signature={"key": signature_key, "payload": signature_payload},
        parameters=parameters,
        parameter_metadata=metadata,
        matching_features=_record_features(prepared, candidate),
        quality_summary={"objective": float(candidate.objective), "confidence": result.confidence.value},
        source_summary={"measurement_id": measurement_id},
        status="complete",
        quality="passed",
        trusted=True,
        evidence_complete=True,
        algorithm_version=ALGORITHM_VERSION,
        quality_version="quality-gate-v1",
    )
    return record


def candidate_values(
    prepared: PreparedDatasetFit,
    records: Iterable[FitHistoryRecord],
) -> tuple[tuple[str, dict[str, float]], ...]:
    """Return bounded, compatible values that may replace default initials."""
    if not isinstance(prepared, PreparedDatasetFit):
        return ()
    current_signature = _record_signature(prepared)[0]
    current_measurement = _measurement_id(prepared)
    allowed, bounds = _candidate_layout(prepared)
    result = []
    seen = set()
    for record in select_by_signature(records, current_signature):
        if not _compatible_record(record, current_signature, current_measurement, prepared):
            continue
        values = _record_values(record, allowed, bounds)
        if values and tuple(values.items()) not in seen:
            seen.add(tuple(values.items()))
            result.append((record.record_id, values))
        if len(result) >= MAX_CANDIDATES:
            break
    return tuple(result)


def _default_structural(setting) -> bool:
    return setting.initial_source == "default" and not setting.locked and not setting.name.startswith("instrument.")


def _candidate_layout(prepared: PreparedDatasetFit):
    settings = prepared.updated_dataset.parameter_settings
    constrained = {rule.target.parameter_name for rule in prepared.problem.constraint_rules}
    allowed = {setting.name for setting in settings if _default_structural(setting)} - constrained
    definitions = prepared.problem.parameter_definitions
    bounds = {d.name: d for d in definitions}
    return allowed & {v.name for v in prepared.problem.variables}, bounds


def _compatible_record(record: Any, signature: str | None, measurement_id: str, prepared: PreparedDatasetFit) -> bool:
    if record.kind != "single":
        return False
    if record.algorithm_version != ALGORITHM_VERSION or record.quality_version != "quality-gate-v1":
        return False
    if physical_signature(record.model_signature.get("payload", {})) != signature:
        return False
    if record.source_summary.get("measurement_id") in (None, measurement_id):
        return False
    return record.matching_features.get("noise_model") == prepared.problem.config.noise_model


def _record_values(
    record: FitHistoryRecord,
    allowed: set[str],
    bounds: dict,
) -> dict[str, float]:
    values = {}
    for name in sorted(allowed):
        value = record.parameters.get(name)
        limits = bounds[name]
        metadata = record.parameter_metadata.get(name, {})
        if (metadata.get("unit"), metadata.get("transform")) != (limits.unit, limits.transform):
            return {}
        if value is None or not isfinite(value) or not limits.lower <= value <= limits.upper:
            return {}
        values[name] = float(value)
    return values


__all__ = ("candidate_values", "make_record")
