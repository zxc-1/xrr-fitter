"""Pure projections of saved inference; no fitting or statistical recomputation.

The result codecs own the evidence field semantics. Export summaries omit the
large sample/trace/covariance arrays that already live in the complete result
JSON and dedicated table or ORSO fields. Unexecuted diagnostics remain unknown, and
sampling counts never acquire an export-specific confidence interpretation.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from math import isfinite

from xrr_fitter.io.codec_inference import (
    bootstrap_to_dict,
    covariance_to_dict,
    parameter_members_to_list,
    residual_to_dict,
)
from xrr_fitter.io.codec_results import _profile_to_dict, execution_to_dict
from xrr_fitter.model.analysis import (
    BootstrapResult,
    CovarianceEvidence,
    ParameterProfile,
    ResidualEvidence,
    UncertaintyReport,
)
from xrr_fitter.model.fit_intent import SEARCH_STAGES
from xrr_fitter.model.fitting import FitCandidate
from xrr_fitter.model.parameters import ParameterReference

COVARIANCE_ABSENT_REASON = "covariance not estimated for this fit result"
PARAMETER_UNCERTAINTY_FIELDS = (
    "sigma",
    "sigma_unavailable_reason",
    "covariance_method",
    "covariance_rank",
    "covariance_unavailable_reason",
)
RESIDUAL_METADATA_FIELDS = ("noise_model", "residual_name", "residual_unit")


@dataclass(frozen=True, slots=True)
class ExportStatistics:
    """Batch totals and this point's group and thickness axes, in project order."""

    selected_count: int
    actual_joint_count: int
    isolated_retry_count: int
    passed_count: int
    statistics_member: bool
    joint_members: tuple[str, ...]
    layer_statistics_counts: tuple[tuple[str, int], ...]
    independent_thickness_count: int
    shared_thickness: tuple[tuple[str, str], ...]

    def fields(self) -> dict[str, object]:
        return {
            "selected_count": self.selected_count,
            "actual_joint_count": self.actual_joint_count,
            "isolated_retry_count": self.isolated_retry_count,
            "passed_count": self.passed_count,
            "statistics_member": self.statistics_member,
            "joint_members": list(self.joint_members),
            "layer_statistics_counts": dict(self.layer_statistics_counts),
            "independent_thickness_count": self.independent_thickness_count,
            "shared_thickness": dict(self.shared_thickness),
        }


def statistics_fields(context) -> dict[str, object]:
    statistics = context.statistics
    if statistics is None:
        execution = context.result.execution
        return {
            "statistics_member": execution.automatic
            and not execution.preview
            and context.dataset.automation.statistics_member
            and context.selected is context.result.best_candidate,
            "joint_member": False,
        }
    return {
        **statistics.fields(),
        "joint_member": context.dataset.dataset_id in statistics.joint_members,
    }


def publication_evidence(context) -> dict[str, object]:
    state = context.dataset.automation if context.result.execution.automatic else None
    return {
        **statistics_fields(context),
        "import_batch_id": state.import_batch_id if state else None,
        "automatic_status": state.status.value if state else None,
        "automatic_reason": state.reason if state else None,
        "fit_group_id": state.fit_group_id if state else None,
        "role": state.role.value if state else "manual",
    }


def execution_metadata(context) -> dict[str, object]:
    execution = context.result.execution
    if execution is None:
        return {}
    best = context.result.best_candidate
    weights = context.result.region_weights.astype("<f8", copy=False)
    return {
        "fit_execution": {
            **execution_to_dict(execution),
            "dataset_id": context.dataset.dataset_id,
            "selected_candidate_id": context.selected.candidate_id,
            "best_candidate_id": None if best is None else best.candidate_id,
            "declared_initials": {item.name: item.initial for item in context.result.parameter_definitions},
            "fit_point_count": sum(context.dataset.fit_mask),
            "fit_mask_sha256": sha256(bytes(context.dataset.fit_mask)).hexdigest(),
            "region_weights_sha256": sha256(weights.tobytes()).hexdigest(),
            "retained_search_stages": [s.stage for s in context.result.stage_summaries if s.stage in SEARCH_STAGES],
            **publication_evidence(context),
        }
    }


def execution_cells(context, encode) -> dict[str, str]:
    return {key: encode(value) for key, value in execution_metadata(context).items()}


def execution_columns(contexts) -> tuple[str, ...]:
    return ("fit_execution",) if any(context.result.execution is not None for context in contexts) else ()


def residual_metadata(candidate: FitCandidate) -> dict[str, str]:
    """Use the executed candidate mode, not a guessed transform of its curve."""
    return {field: getattr(candidate, field) for field in RESIDUAL_METADATA_FIELDS}


def profile_metadata(profile: ParameterProfile) -> dict[str, object]:
    payload = _profile_to_dict(profile)
    bounds = profile.support_interval
    payload["support_lower"] = None if bounds is None else bounds[0]
    payload["support_upper"] = None if bounds is None else bounds[1]
    return {key: value for key, value in payload.items() if key not in {"values", "objectives"}}


def bootstrap_metadata(evidence: BootstrapResult | None) -> dict[str, object] | None:
    payload = bootstrap_to_dict(evidence)
    if payload is None:
        return None
    return {key: value for key, value in payload.items() if key not in {"samples", "failure_reasons"}}


def covariance_metadata(evidence: CovarianceEvidence | None) -> dict[str, object] | None:
    payload = covariance_to_dict(evidence)
    if payload is None:
        return None
    return {key: value for key, value in payload.items() if key != "matrix"}


def inference_metadata(report: UncertaintyReport | None, absent_reason: str | None) -> dict[str, object]:
    """Share one candidate-owned inference projection across all serializers."""
    return {
        "candidate_id": None if report is None else report.candidate_id,
        "parameter_members": parameter_members_to_list(None if report is None else report.parameter_members),
        "unavailable_reason": absent_reason,
        "covariance_evidence": covariance_metadata(None if report is None else report.covariance_evidence),
        "profiles": [] if report is None else [profile_metadata(profile) for profile in report.profiles],
        "bootstrap_evidence": bootstrap_metadata(None if report is None else report.bootstrap_evidence),
        "bootstrap_performed": None if report is None else report.bootstrap_performed,
        **_residual_report_metadata(report),
    }


def _residual_report_metadata(report: UncertaintyReport | None) -> dict[str, object]:
    return {
        "systematic_residual": None if report is None else report.systematic_residual,
        "residual_autocorrelation": None if report is None else report.residual_autocorrelation,
        "member_residuals": [] if report is None else [_member_metadata(item) for item in report.member_residuals],
    }


def _member_metadata(evidence: ResidualEvidence) -> dict[str, object]:
    payload = residual_to_dict(evidence)
    return {
        **{key: value for key, value in payload.items() if key not in {"diagnostics", "advisories"}},
        "diagnostic_count": len(evidence.diagnostics),
        "advisories": [
            {"code": item.code, "message": item.message, "point_count": len(item.point_indices)}
            for item in evidence.advisories
        ],
    }


def covariance_absent_reason(report: UncertaintyReport | None, absent_reason: str | None) -> str | None:
    if report is None or report.covariance_evidence is None:
        return absent_reason or COVARIANCE_ABSENT_REASON
    return report.covariance_evidence.unavailable_reason


def _parameter_axis_index(report: UncertaintyReport, name: str, dataset_id: str) -> int | None:
    if report.parameter_members is None:
        return report.correlation_names.index(name) if name in report.correlation_names else None
    reference = ParameterReference(dataset_id, name)
    return next((index for index, members in enumerate(report.parameter_members) if reference in members), None)


def _parameter_sigma(
    report: UncertaintyReport | None,
    name: str,
    absent_reason: str | None,
    dataset_id: str,
) -> tuple[float | None, str | None]:
    reason = covariance_absent_reason(report, absent_reason)
    if reason is not None:
        return None, reason
    index = _parameter_axis_index(report, name, dataset_id)
    if index is None:
        return None, "parameter not in covariance axis"
    sigma = float(report.parameter_sigma[index])
    if not isfinite(sigma):
        return None, "parameter unidentifiable in covariance subspace"
    return sigma, None


def parameter_uncertainty(
    report: UncertaintyReport | None,
    name: str,
    absent_reason: str | None,
    *,
    dataset_id: str,
) -> dict[str, object]:
    """Project saved physical sigma; search spread and parameter bounds are not errors."""
    evidence = None if report is None else report.covariance_evidence
    sigma, reason = _parameter_sigma(report, name, absent_reason, dataset_id)
    return {
        "sigma": sigma,
        "sigma_unavailable_reason": reason,
        "covariance_method": None if evidence is None else evidence.method,
        "covariance_rank": None if evidence is None else evidence.rank,
        "covariance_unavailable_reason": covariance_absent_reason(report, absent_reason),
    }
