"""Build anonymous fit-history snapshots and compatible starting values."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import UTC, datetime
from hashlib import sha256
from math import isfinite
from typing import Any

from xrr_fitter.model.analysis import ConfidenceClass, FitResult
from xrr_fitter.model.fit_history import QUALITY_VERSION, FitHistoryRecord
from xrr_fitter.model.fitting import final_summary
from xrr_fitter.model.project import ALGORITHM_VERSION
from xrr_fitter.model.provenance import _identity_sha256, residual_owner_sha256
from xrr_fitter.services.fitting_phases.common import PreparedDatasetFit
from xrr_fitter.services.recipe_curve_features import feature_rank, range_is_disjoint, summarize_curve
from xrr_fitter.services.recipe_matching import physical_signature
from xrr_fitter.services.recipe_signature import _signature_payload

MAX_CANDIDATES = 8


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
    mask = prepared.problem.data.fit_mask
    qz = candidate.qz_a_inv[mask]
    intensity = prepared.problem.data.intensity_raw[mask]
    free_count = len(prepared.problem.variables)
    return {
        "feature_version": 1,
        **summarize_curve(qz, intensity),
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
        and not (result.execution is not None and result.execution.preview)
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
        source_summary={
            "schema_version": 1,
            "measurement_id": measurement_id,
            "source_id": measurement_id,
            "recorded_at": datetime.now(UTC).isoformat(),
        },
        status="complete",
        quality="passed",
        trusted=True,
        evidence_complete=True,
        algorithm_version=ALGORITHM_VERSION,
        quality_version=QUALITY_VERSION,
    )
    return record


def candidate_values(
    prepared: PreparedDatasetFit,
    records: Iterable[FitHistoryRecord],
) -> tuple[tuple[str, dict[str, float]], ...]:
    """Return bounded, compatible values that may replace default initials."""
    return candidate_values_with_rejections(prepared, records)[0]


def candidate_values_with_rejections(
    prepared: PreparedDatasetFit,
    records: Iterable[FitHistoryRecord],
) -> tuple[tuple[tuple[str, dict[str, float]], ...], dict[str, int]]:
    """Shortlist candidates and count why otherwise relevant records were dropped."""
    if not isinstance(prepared, PreparedDatasetFit):
        return (), {"invalid_prepared": 1}
    current_signature = _record_signature(prepared)[0]
    current_measurement = _measurement_id(prepared)
    allowed, bounds = _candidate_layout(prepared)
    current_features = _current_features(prepared)
    by_values = {}
    rejected: dict[str, int] = {}
    for record in records:
        reason = _record_rejection(record, current_signature, current_measurement, prepared, current_features)
        if reason is not None:
            rejected[reason] = rejected.get(reason, 0) + 1
            continue
        values = _record_values(record, allowed, bounds)
        if not values:
            rejected["unmappable_parameters"] = rejected.get("unmappable_parameters", 0) + 1
            continue
        key = tuple(sorted(values.items()))
        rank = (*feature_rank(record.matching_features, current_features), record.record_id)
        previous = by_values.get(key)
        if previous is None or rank < previous[0]:
            by_values[key] = (rank, record.record_id, values)
    ranked = sorted(by_values.values(), key=lambda item: item[0])
    if len(ranked) > MAX_CANDIDATES:
        rejected["candidate_limit"] = len(ranked) - MAX_CANDIDATES
        ranked = _diversify_cutoff(prepared, ranked)
    candidates = tuple((identifier, values) for _, identifier, values in ranked[:MAX_CANDIDATES])
    return candidates, dict(sorted(rejected.items()))


def _diversify_cutoff(prepared, ranked):
    """Split the last equal-coverage bucket between dispersion and fringe ranks."""
    evidence = prepared.updated_dataset.structure_evidence
    if prepared.film_hint is None or evidence is None:
        return ranked
    hint = prepared.film_hint(prepared.problem, evidence.peak_positions_a)
    if hint is None:
        return ranked
    return _interleave_film_matches(ranked, *hint)


def _interleave_film_matches(ranked, name, mode):
    cutoff = ranked[MAX_CANDIDATES - 1][0][0]
    higher = [row for row in ranked[:MAX_CANDIDATES] if row[0][0] < cutoff]
    tied = [row for row in ranked if row[0][0] == cutoff]
    # No extra model calls: a peak can only nominate existing admissible vectors.
    slots = (MAX_CANDIDATES - len(higher)) // 2
    closest = sorted(tied, key=lambda row: abs(row[2][name] - mode))[:slots]
    chosen = {row[2][name] for row in closest}
    return [*higher, *closest, *(row for row in tied if row[2][name] not in chosen)]


def _record_rejection(record, signature, measurement_id, prepared, current_features):
    checks = (
        (_reject_signature, (record, signature)),
        (_reject_eligibility, (record,)),
        (_reject_kind_and_version, (record,)),
        (_reject_measurement, (record, measurement_id)),
        (_reject_curve, (record, prepared, current_features)),
    )
    for check, arguments in checks:
        reason = check(*arguments)
        if reason is not None:
            return reason
    return None


def _reject_signature(record, signature):
    return "physical_signature" if record.model_signature.get("key") != signature else None


def _reject_eligibility(record):
    if record.preview or record.excluded:
        return "preview_or_excluded"
    if record.status != "complete" or record.quality != "passed" or not record.trusted or not record.evidence_complete:
        return "quality_or_evidence"
    return None


def _reject_kind_and_version(record):
    if record.kind != "single":
        return "joint_record"
    if record.algorithm_version != ALGORITHM_VERSION or record.quality_version != QUALITY_VERSION:
        return "version"
    return None


def _reject_measurement(record, measurement_id):
    return (
        "same_or_unknown_measurement" if record.source_summary.get("measurement_id") in (None, measurement_id) else None
    )


def _reject_curve(record, prepared, current_features):
    if record.matching_features.get("noise_model") != prepared.problem.config.noise_model:
        return "noise_model"
    return "q_range" if range_is_disjoint(record.matching_features, current_features) else None


def _current_features(prepared: PreparedDatasetFit) -> dict[str, Any]:
    data = prepared.problem.data
    mask = data.fit_mask
    return summarize_curve(data.qz_a_inv[mask], data.intensity_raw[mask])


def _default_structural(setting) -> bool:
    return setting.initial_source == "default" and not setting.locked and not setting.name.startswith("instrument.")


def _candidate_layout(prepared: PreparedDatasetFit):
    settings = prepared.updated_dataset.parameter_settings
    constrained = {rule.target.parameter_name for rule in prepared.problem.constraint_rules}
    allowed = {setting.name for setting in settings if _default_structural(setting)} - constrained
    definitions = prepared.problem.parameter_definitions
    bounds = {d.name: d for d in definitions}
    return allowed & {v.name for v in prepared.problem.variables}, bounds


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
