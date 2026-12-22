"""Project-codec declarations for fit results, uncertainty, and checkpoints."""

from __future__ import annotations

from typing import Any

from xrr_fitter.io.codec_candidates import (
    _candidate_from_dict,
    _candidate_to_dict,
    _diagnostic_from_dict,
    _diagnostic_to_dict,
    _parameter_definition_from_dict,
    _parameter_definition_to_dict,
    _stages_from_list,
    _stages_to_list,
)
from xrr_fitter.io.codec_common import (
    ProjectSchemaError,
    _mapping,
    _real_array_from_list,
    _real_array_to_list,
    _sequence,
    _square_array_from_list,
)
from xrr_fitter.io.codec_inference import (
    bootstrap_from_dict,
    bootstrap_to_dict,
    covariance_from_dict,
    covariance_to_dict,
    parameter_members_from_list,
    parameter_members_to_list,
    residual_from_dict,
    residual_to_dict,
)
from xrr_fitter.io.codec_search import search_evidence_from_list, search_evidence_to_list
from xrr_fitter.model.analysis import (
    ConfidenceClass,
    FitResult,
    McmcConfig,
    McmcReport,
    ParameterProfile,
    SldUncertaintyBands,
    UncertaintyReport,
)
from xrr_fitter.model.fit_intent import FitExecution, FitReplay
from xrr_fitter.model.fitting import FitCheckpoint
from xrr_fitter.model.search import RefinementDecision


def _profile_to_dict(value: ParameterProfile) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": value.name,
        "values": _real_array_to_list(value.values),
        "objectives": _real_array_to_list(value.objectives),
        "lower_closed": value.lower_closed,
        "upper_closed": value.upper_closed,
        "interval_kind": value.interval_kind,
        "confidence_level": value.confidence_level,
        "method": value.method,
        "unavailable_reason": value.unavailable_reason,
        "delta_total": value.delta_total,
        "objective_point_count": value.objective_point_count,
        "objective_threshold": value.objective_threshold,
    }
    return payload


def _profile_from_dict(value: object) -> ParameterProfile:
    payload = _mapping(
        value,
        set(ParameterProfile.__dataclass_fields__),
        "parameter profile",
    )
    return ParameterProfile(
        name=payload["name"],
        values=_real_array_from_list(payload["values"]),
        objectives=_real_array_from_list(payload["objectives"]),
        lower_closed=payload["lower_closed"],
        upper_closed=payload["upper_closed"],
        interval_kind=payload["interval_kind"],
        confidence_level=payload["confidence_level"],
        method=payload["method"],
        unavailable_reason=payload["unavailable_reason"],
        delta_total=payload["delta_total"],
        objective_point_count=payload["objective_point_count"],
        objective_threshold=payload["objective_threshold"],
    )


def _fixed_parameters_from_list(value: object) -> tuple[tuple[str, object], ...]:
    result = []
    for item in _sequence(value, "MCMC fixed parameter values"):
        payload = _mapping(item, {"name", "value"}, "MCMC fixed parameter value")
        result.append((payload["name"], payload["value"]))
    return tuple(result)


def _gradient_slab_counts_from_list(value: object) -> tuple[tuple[str, object], ...]:
    result = []
    for item in _sequence(value, "MCMC gradient slab counts"):
        payload = _mapping(
            item,
            {"prefix", "count"},
            "MCMC gradient slab count",
        )
        result.append((payload["prefix"], payload["count"]))
    return tuple(result)


def _mcmc_to_dict(value: McmcReport | None) -> dict[str, object] | None:
    if value is None:
        return None
    payload: dict[str, object] = {
        "config": {field: getattr(value.config, field) for field in value.config.__dataclass_fields__},
        "child_seed": value.child_seed,
        "parameter_names": list(value.parameter_names),
        "samples_physical": _real_array_to_list(value.samples_physical),
        "log_probability": _real_array_to_list(value.log_probability),
        "acceptance_fraction": _real_array_to_list(value.acceptance_fraction),
        "split_rhat": _real_array_to_list(value.split_rhat),
        "effective_sample_size": _real_array_to_list(value.effective_sample_size),
        "boundary_hits": list(value.boundary_hits),
        "label": value.label,
        "warnings": list(value.warnings),
        "candidate_id": value.candidate_id,
    }
    # Emitted only when nonempty so reports written before prior conflicts
    # existed re-encode byte-identically and older readers keep loading them.
    if value.prior_conflicts:
        payload["prior_conflicts"] = list(value.prior_conflicts)
    if value.derived_parameter_names:
        payload["derived_parameter_names"] = list(value.derived_parameter_names)
        payload["derived_samples_physical"] = _real_array_to_list(value.derived_samples_physical)
    if value.fixed_parameter_values:
        payload["fixed_parameter_values"] = [
            {"name": name, "value": fixed_value} for name, fixed_value in value.fixed_parameter_values
        ]
    if value.gradient_slab_counts:
        payload["gradient_slab_counts"] = [
            {"prefix": prefix, "count": count} for prefix, count in value.gradient_slab_counts
        ]
    return payload


def _mcmc_from_dict(value: object) -> McmcReport | None:
    if value is None:
        return None
    required = {
        "config",
        "child_seed",
        "parameter_names",
        "samples_physical",
        "log_probability",
        "acceptance_fraction",
        "split_rhat",
        "effective_sample_size",
        "boundary_hits",
        "label",
        "warnings",
    }
    payload = _mapping(
        value,
        required,
        "MCMC report",
        {
            "candidate_id",
            "prior_conflicts",
            "derived_parameter_names",
            "derived_samples_physical",
            "fixed_parameter_values",
            "gradient_slab_counts",
        },
    )
    config = McmcConfig(
        **_mapping(
            payload["config"],
            set(McmcConfig.__dataclass_fields__),
            "MCMC config",
        )
    )
    return McmcReport(
        config=config,
        child_seed=payload["child_seed"],
        parameter_names=tuple(_sequence(payload["parameter_names"], "MCMC parameter names")),
        samples_physical=_real_array_from_list(payload["samples_physical"]),
        log_probability=_real_array_from_list(payload["log_probability"]),
        acceptance_fraction=_real_array_from_list(payload["acceptance_fraction"]),
        split_rhat=_real_array_from_list(payload["split_rhat"]),
        effective_sample_size=_real_array_from_list(payload["effective_sample_size"]),
        boundary_hits=tuple(_sequence(payload["boundary_hits"], "MCMC boundary hits")),
        label=payload["label"],
        warnings=tuple(_sequence(payload["warnings"], "MCMC warnings")),
        candidate_id=payload.get("candidate_id"),
        prior_conflicts=tuple(_sequence(payload.get("prior_conflicts", []), "MCMC prior conflicts")),
        derived_parameter_names=tuple(
            _sequence(payload.get("derived_parameter_names", []), "MCMC derived parameter names")
        ),
        derived_samples_physical=(
            None
            if "derived_samples_physical" not in payload
            else _real_array_from_list(payload["derived_samples_physical"])
        ),
        fixed_parameter_values=_fixed_parameters_from_list(payload.get("fixed_parameter_values", [])),
        gradient_slab_counts=_gradient_slab_counts_from_list(payload.get("gradient_slab_counts", [])),
    )


def _sld_bands_to_dict(
    value: SldUncertaintyBands | None,
) -> dict[str, object] | None:
    if value is None:
        return None
    return {
        "depth_a": _real_array_to_list(value.depth_a),
        "quantiles": list(value.quantiles),
        "real": _real_array_to_list(value.real),
        "imaginary": _real_array_to_list(value.imaginary),
        "align_label": value.align_label,
        "sample_count": value.sample_count,
        "total_samples": value.total_samples,
        "failure_rate": value.failure_rate,
    }


def _sld_bands_from_dict(value: object) -> SldUncertaintyBands | None:
    if value is None:
        return None
    required = {
        "depth_a",
        "quantiles",
        "real",
        "imaginary",
        "align_label",
        "sample_count",
        "total_samples",
        "failure_rate",
    }
    payload = _mapping(value, required, "SLD uncertainty bands")
    return SldUncertaintyBands(
        depth_a=_real_array_from_list(payload["depth_a"]),
        quantiles=tuple(_sequence(payload["quantiles"], "SLD band quantiles")),
        real=_real_array_from_list(payload["real"]),
        imaginary=_real_array_from_list(payload["imaginary"]),
        align_label=payload["align_label"],
        sample_count=payload["sample_count"],
        total_samples=payload["total_samples"],
        failure_rate=payload["failure_rate"],
    )


def _uncertainty_to_dict(
    value: UncertaintyReport | None,
) -> dict[str, object] | None:
    if value is None:
        return None
    payload: dict[str, object] = {
        "correlation_names": list(value.correlation_names),
        "parameter_members": parameter_members_to_list(value.parameter_members),
        "correlation_matrix": _real_array_to_list(value.correlation_matrix),
        "profiles": [_profile_to_dict(item) for item in value.profiles],
        "bootstrap_intervals": [list(item) for item in value.bootstrap_intervals],
        "bootstrap_failure_rate": value.bootstrap_failure_rate,
        "boundary_hits": list(value.boundary_hits),
        "strong_correlations": [list(item) for item in value.strong_correlations],
        "systematic_residual": value.systematic_residual,
        "diagnostics": [_diagnostic_to_dict(item) for item in value.diagnostics],
        "residual_autocorrelation": value.residual_autocorrelation,
        "mcmc": _mcmc_to_dict(value.mcmc),
        "candidate_id": value.candidate_id,
        "bootstrap_performed": value.bootstrap_performed,
        "bootstrap_evidence": bootstrap_to_dict(value.bootstrap_evidence),
        "sld_bands": _sld_bands_to_dict(value.sld_bands),
        "covariance_evidence": covariance_to_dict(value.covariance_evidence),
        "member_residuals": [residual_to_dict(item) for item in value.member_residuals],
        "search_parameter_spread": None
        if value.search_parameter_spread is None
        else _real_array_to_list(value.search_parameter_spread),
        "parameter_sigma": None if value.parameter_sigma is None else _real_array_to_list(value.parameter_sigma),
    }
    if value.prior_conflicts:
        payload["prior_conflicts"] = list(value.prior_conflicts)
    return payload


def _rows(value: object, label: str) -> tuple[tuple[Any, ...], ...]:
    return tuple(tuple(_sequence(item, label)) for item in _sequence(value, label))


def _uncertainty_from_dict(value: object) -> UncertaintyReport | None:
    if value is None:
        return None
    required = {
        "correlation_names",
        "parameter_members",
        "correlation_matrix",
        "profiles",
        "bootstrap_intervals",
        "bootstrap_failure_rate",
        "boundary_hits",
        "strong_correlations",
        "systematic_residual",
        "diagnostics",
        "residual_autocorrelation",
        "mcmc",
        "covariance_evidence",
        "member_residuals",
        "search_parameter_spread",
        "parameter_sigma",
        "bootstrap_evidence",
    }
    payload = _mapping(
        value,
        required | {"bootstrap_performed"},
        "uncertainty report",
        {"candidate_id", "sld_bands", "prior_conflicts"},
    )
    return UncertaintyReport(
        correlation_names=tuple(_sequence(payload["correlation_names"], "correlation names")),
        parameter_members=parameter_members_from_list(payload["parameter_members"]),
        correlation_matrix=_square_array_from_list(payload["correlation_matrix"]),
        profiles=tuple(_profile_from_dict(item) for item in _sequence(payload["profiles"], "parameter profiles")),
        bootstrap_intervals=_rows(payload["bootstrap_intervals"], "bootstrap intervals"),
        bootstrap_failure_rate=payload["bootstrap_failure_rate"],
        boundary_hits=tuple(_sequence(payload["boundary_hits"], "boundary hits")),
        strong_correlations=_rows(payload["strong_correlations"], "strong correlations"),
        systematic_residual=payload["systematic_residual"],
        diagnostics=tuple(
            _diagnostic_from_dict(item)
            for item in _sequence(
                payload["diagnostics"],
                "uncertainty diagnostics",
            )
        ),
        residual_autocorrelation=payload["residual_autocorrelation"],
        mcmc=_mcmc_from_dict(payload["mcmc"]),
        candidate_id=payload.get("candidate_id"),
        bootstrap_performed=payload["bootstrap_performed"],
        bootstrap_evidence=bootstrap_from_dict(payload["bootstrap_evidence"]),
        sld_bands=_sld_bands_from_dict(payload.get("sld_bands")),
        prior_conflicts=tuple(_sequence(payload.get("prior_conflicts", []), "uncertainty prior conflicts")),
        parameter_sigma=(
            None if payload["parameter_sigma"] is None else _real_array_from_list(payload["parameter_sigma"])
        ),
        covariance_evidence=covariance_from_dict(payload["covariance_evidence"]),
        member_residuals=tuple(
            residual_from_dict(item) for item in _sequence(payload["member_residuals"], "member residuals")
        ),
        search_parameter_spread=None
        if payload["search_parameter_spread"] is None
        else _real_array_from_list(payload["search_parameter_spread"]),
    )


def execution_to_dict(value: FitExecution) -> dict[str, object]:
    payload = {
        "version": 1,
        "strategy": value.strategy,
        "batch_fit_mode": value.batch_fit_mode,
        "automatic": value.automatic,
        "executed_stages": list(value.executed_stages),
        "declared_sources": dict(value.declared_sources),
    }
    if value.history_id is not None:
        payload.update(history_id=value.history_id, history_initials=dict(value.history_initials))
    if value.history_alternatives:
        payload["history_alternatives"] = [
            {"history_id": key, "initials": dict(values)} for key, values in value.history_alternatives
        ]
    if value.preview is not None:
        payload["preview"] = value.preview
    if value.decisions:
        payload["decisions"] = [
            {**d.summary(), "search_evidence": search_evidence_to_list(d.search_evidence)} for d in value.decisions
        ]
    if replay := value.replay:
        payload.update(
            version=2,
            replay={
                "seed": replay.seed,
                "members": list(replay.members),
                "roles": list(replay.roles),
                "candidate_ids": list(replay.candidate_ids),
                "sharing_sha256": replay.sharing_sha256,
                "owner_sha256": replay.owner_sha256,
            },
        )
    return payload


def _replay_from_dict(item):
    version = item["version"]
    if type(version) is not int or version not in (1, 2) or ("replay" in item) != (version == 2):
        raise ProjectSchemaError("unsupported fit execution version")
    if version == 1:
        return None
    required = {"seed", "members", "roles", "candidate_ids", "sharing_sha256", "owner_sha256"}
    values = dict(_mapping(item["replay"], required, "execution replay"))
    for name in ("members", "roles", "candidate_ids"):
        values[name] = tuple(_sequence(values[name], f"execution {name}"))
    return FitReplay(**values)


def _history_alternatives(item):
    for value in _sequence(item.get("history_alternatives", []), "history alternatives"):
        row = _mapping(value, {"history_id", "initials"}, "history alternative")
        if not isinstance(row["initials"], dict) or not isinstance(row["history_id"], str):
            raise ProjectSchemaError("invalid history alternative")
        yield row["history_id"], tuple(row["initials"].items())


def _execution_decision(raw):
    totals = {"optimizer_nfev", "optimizer_nfev_limit", "remaining_nfev"}
    fields = {"stage", "members", "reasons", "raw_reasons", "action", "search_evidence"} | totals
    row = _mapping(raw, fields, "execution decision")
    value = RefinementDecision(
        row["stage"],
        tuple(_sequence(row["members"], "decision members")),
        tuple(_sequence(row["reasons"], "decision reasons")),
        search_evidence_from_list(row["search_evidence"]),
        tuple(tuple(_sequence(r, "member reasons")) for r in _sequence(row["raw_reasons"], "decision raw reasons")),
    )
    if any(type(row[k]) is not int for k in totals) or any(row[k] != v for k, v in value.summary().items()):
        raise ProjectSchemaError("inconsistent fit execution decision")
    return value


def _execution_from_dict(raw) -> FitExecution:
    required = {"version", "strategy", "batch_fit_mode", "automatic", "executed_stages", "declared_sources"}
    optional = {"history_id", "history_initials", "history_alternatives", "replay", "preview", "decisions"}
    item = _mapping(raw, required, "fit execution", optional)
    if "preview" in item and not isinstance(item["preview"], bool):
        raise ProjectSchemaError("fit execution preview must be boolean")
    sources, initials = item["declared_sources"], item.get("history_initials", {})
    if not isinstance(sources, dict) or not isinstance(initials, dict):
        raise ProjectSchemaError("execution parameter mappings must be JSON objects")
    if ("history_id" in item) != bool(initials) or ("history_initials" in item) != bool(initials):
        raise ProjectSchemaError("execution history is incomplete")
    return FitExecution(
        item["strategy"],
        item["batch_fit_mode"],
        item["automatic"],
        tuple(_sequence(item["executed_stages"], "executed stages")),
        tuple(sources.items()),
        item.get("history_id"),
        tuple(initials.items()),
        _replay_from_dict(item),
        preview=item.get("preview"),
        history_alternatives=tuple(_history_alternatives(item)),
        decisions=tuple(_execution_decision(d) for d in _sequence(item.get("decisions", []), "execution decisions")),
    )


def fit_result_to_dict(value: FitResult | None) -> dict[str, object] | None:
    """Encode one complete final fit graph using R22 field names."""
    if value is None:
        return None
    return {
        "parameter_definitions": [_parameter_definition_to_dict(item) for item in value.parameter_definitions],
        "candidates": [_candidate_to_dict(item) for item in value.candidates],
        "best_index": value.best_index,
        "confidence": value.confidence.value,
        "warnings": list(value.warnings),
        "child_seeds": list(value.child_seeds),
        "stage_summaries": _stages_to_list(
            value.stage_summaries,
            value.candidates,
        ),
        "region_labels": _real_array_to_list(value.region_labels),
        "region_weights": _real_array_to_list(value.region_weights),
        "uncertainty": _uncertainty_to_dict(value.uncertainty),
        "classification_evidence": list(value.classification_evidence),
        **({"execution": execution_to_dict(value.execution)} if value.execution is not None else {}),
        **({"skipped_stages": list(value.skipped_stages)} if value.skipped_stages else {}),
    }


def _classification_evidence(payload: dict[str, Any]) -> tuple[str, ...]:
    raw = payload.get("classification_evidence", [])
    if not isinstance(raw, list) or not all(isinstance(reason, str) and bool(reason) for reason in raw):
        raise ProjectSchemaError("classification_evidence must contain strings")
    return tuple(raw)


def fit_result_from_dict(value: object) -> FitResult | None:
    """Decode one complete final fit graph through immutable model validation."""
    if value is None:
        return None
    required = {
        "parameter_definitions",
        "candidates",
        "best_index",
        "confidence",
        "warnings",
        "child_seeds",
        "stage_summaries",
        "region_labels",
        "region_weights",
        "uncertainty",
    }
    payload = _mapping(value, required, "fit result", {"classification_evidence", "skipped_stages", "execution"})
    candidates = tuple(_candidate_from_dict(item) for item in _sequence(payload["candidates"], "fit candidates"))
    return FitResult(
        parameter_definitions=tuple(
            _parameter_definition_from_dict(item)
            for item in _sequence(
                payload["parameter_definitions"],
                "parameter definitions",
            )
        ),
        candidates=candidates,
        best_index=payload["best_index"],
        confidence=ConfidenceClass(payload["confidence"]),
        warnings=tuple(_sequence(payload["warnings"], "fit warnings")),
        child_seeds=tuple(_sequence(payload["child_seeds"], "fit child seeds")),
        stage_summaries=_stages_from_list(payload["stage_summaries"], candidates),
        region_labels=_real_array_from_list(payload["region_labels"], int),
        region_weights=_real_array_from_list(payload["region_weights"]),
        uncertainty=_uncertainty_from_dict(payload["uncertainty"]),
        classification_evidence=_classification_evidence(payload),
        execution=_execution_from_dict(payload["execution"]) if "execution" in payload else None,
        skipped_stages=tuple(_sequence(payload.get("skipped_stages", []), "skipped stages")),
    )


def _checkpoint_to_dict(value: FitCheckpoint | None) -> dict[str, object] | None:
    if value is None:
        return None
    return {
        "data_sha256": value.data_sha256,
        "structure_fingerprint": value.structure_fingerprint,
        "config_fingerprint": value.config_fingerprint,
        "stage": value.stage,
        "candidates": [_candidate_to_dict(item) for item in value.candidates],
        "child_seeds": list(value.child_seeds),
        "instrument_fingerprint": value.instrument_fingerprint,
        "parameter_settings_fingerprint": value.parameter_settings_fingerprint,
        "runtime_warnings": list(value.runtime_warnings),
        "stage_summaries": _stages_to_list(
            value.stage_summaries,
            value.candidates,
        ),
        "joint_layout_fingerprint": value.joint_layout_fingerprint,
        **({"execution": execution_to_dict(value.execution)} if value.execution is not None else {}),
        **({"skipped_stages": list(value.skipped_stages)} if value.skipped_stages else {}),
    }


def _checkpoint_from_dict(value: object) -> FitCheckpoint | None:
    if value is None:
        return None
    required = {
        "data_sha256",
        "structure_fingerprint",
        "config_fingerprint",
        "stage",
        "candidates",
        "child_seeds",
        "instrument_fingerprint",
        "parameter_settings_fingerprint",
        "runtime_warnings",
        "stage_summaries",
    }
    payload = _mapping(
        value,
        required,
        "fit checkpoint",
        {"joint_layout_fingerprint", "skipped_stages", "execution"},
    )
    candidates = tuple(_candidate_from_dict(item) for item in _sequence(payload["candidates"], "checkpoint candidates"))
    return FitCheckpoint(
        data_sha256=payload["data_sha256"],
        structure_fingerprint=payload["structure_fingerprint"],
        config_fingerprint=payload["config_fingerprint"],
        stage=payload["stage"],
        candidates=candidates,
        child_seeds=tuple(_sequence(payload["child_seeds"], "checkpoint child seeds")),
        instrument_fingerprint=payload["instrument_fingerprint"],
        parameter_settings_fingerprint=payload["parameter_settings_fingerprint"],
        runtime_warnings=tuple(_sequence(payload["runtime_warnings"], "runtime warnings")),
        stage_summaries=_stages_from_list(payload["stage_summaries"], candidates),
        joint_layout_fingerprint=payload.get("joint_layout_fingerprint", ""),
        execution=_execution_from_dict(payload["execution"]) if "execution" in payload else None,
        skipped_stages=tuple(_sequence(payload.get("skipped_stages", []), "skipped stages")),
    )
