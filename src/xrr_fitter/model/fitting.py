"""Immutable fitting configuration, evaluation, candidate, and result values.

This module owns search-only state. Confidence and uncertainty remain in the
higher-level analysis model so fitting never imports analysis. Every published
array is copied and made read-only at construction; callers may therefore pass
temporary optimizer buffers without leaking later mutation into checkpoints or
project results. Configuration records preserve the named algorithm versions
and deterministic seed lineage needed to replay a search.

The values here deliberately do not run optimizers or evaluate reflectivity.
They define the stable handoff between compilation, search, persistence, and
analysis while keeping those higher layers independent of one another.

``FitEvaluationContext`` is the complete numerical input contract. It retains
the prepared data and declarations needed to decode a candidate, plus the exact
compiled coordinate layout and residual weights. Its validation is repeated
after unpickling so process boundaries cannot make nested NumPy buffers writable.

Candidates own both physical parameter values and every reporting array derived
from one evaluation. A candidate ID identifies publication lineage; seed index
identifies deterministic stream position. Objective and ranking objective remain
separate because archived evidence may be visible without remaining eligible for
continuation.

Stage summaries preserve publication order, work counts, and stop evidence.
Search results retain the full candidate graph while choosing a best index only
from eligible evidence. Checkpoints add input fingerprints and completed-stage
identity without introducing filesystem or resume behavior into these values.

All tuple members are normalized at construction. String identities reject
empty placeholders, finite scalar contracts reject NaN, and array axes are
checked before buffers become read-only. These rules make invalid serialized
state fail at the value boundary rather than later inside a solver.

Selection is a persisted contract rather than an incidental ``min`` call.
Archived invalid and early-eliminated candidates remain addressable, while only
the final published full-grid ensemble may own ``best_index``. Joint fitting can use
``ranking_objective`` for its shared objective without rewriting each dataset's
local physical objective.

For the global route the terminal ensemble is still Stage E. Direct refinement
instead owns a local or multistart ensemble. A multistart can retain its first
candidate from the local stage without charging that solve twice. The last
ensemble, not the last diagnostic stage, determines the selectable IDs.

An execution record freezes the starting values used by the worker. A replay
binds those values to the ordered member list, shared variables and candidates
of the same run. This is distinct from a resume boundary: a local stage may
publish its evidence but does not create a resumable global search prefix.

Candidate arrays retain the full data axis and the expanded SLD reporting axis.
Invalid physical evaluations use explicit reason and objective conventions but
remain valid graph evidence. Stage summaries reference stable candidate IDs, so
resume and later analysis can verify lineage without replaying optimization.

Search results may carry a deterministic provenance seal supplied by their
producer. The value validates seal syntax only; domain boundaries recompute the
seal against their exact evaluation context before accepting or continuing the
graph. This keeps construction pure and makes pickle validation inexpensive.
"""

from __future__ import annotations

from dataclasses import dataclass, fields, replace
from math import isfinite

import numpy as np

from xrr_fitter.model.data import PreparedData, ResidualMetadata, validate_noise_model
from xrr_fitter.model.fit_intent import FitExecution, effective_strategy, validate_fit_intents
from xrr_fitter.model.instrument import InstrumentSpec, PhysicsDiagnostic
from xrr_fitter.model.parameters import (
    ConstraintRule,
    ParameterCoordinate,
    ParameterDefinition,
    ParameterValue,
)
from xrr_fitter.model.progress import (
    FitProgress,  # noqa: F401 -- re-exported via xrr_fitter.api
    normalize_skipped_stages,
    search_terminated_early,
)
from xrr_fitter.model.search import GridReview as GridReview
from xrr_fitter.model.search import SearchAllocation as SearchAllocation
from xrr_fitter.model.search import SearchEvidence, search_evidence_tuple
from xrr_fitter.model.slab_stack import SlabStack
from xrr_fitter.model.structure import StructureSpec


def _positive_integer(value: int, field: str, *, allow_zero: bool = False) -> None:
    minimum = 0 if allow_zero else 1
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        qualifier = "nonnegative" if allow_zero else "positive"
        raise ValueError(f"{field} must be a {qualifier} integer")


def _nonempty(value: str, field: str) -> None:
    if not value.strip():
        raise ValueError(f"{field} must not be empty")


def _readonly(value: object, dtype: type, field: str, *, ndim: int = 1) -> np.ndarray:
    array = np.array(value, dtype=dtype, copy=True)
    if array.ndim != ndim:
        raise ValueError(f"{field} must be {ndim}-dimensional")
    array.setflags(write=False)
    return array


def _pickle_values(value: object) -> tuple[object, ...]:
    return tuple(getattr(value, item.name) for item in fields(value))


def _sha256(value: str, field: str) -> None:
    valid = isinstance(value, str) and len(value) == 64 and all(character in "0123456789abcdef" for character in value)
    if not valid:
        raise ValueError(f"{field} must be a lowercase SHA-256")


def _checkpoint_candidates(values: object) -> tuple[FitCandidate, ...]:
    candidates = tuple(values)
    if any(not isinstance(value, FitCandidate) for value in candidates):
        raise TypeError("checkpoint candidates must be FitCandidate values")
    return candidates


def _checkpoint_seeds(values: object) -> tuple[int, ...]:
    seeds = tuple(values)
    invalid = any(not isinstance(value, int) or isinstance(value, bool) or value < 0 for value in seeds)
    if invalid:
        raise ValueError("checkpoint child_seeds must be nonnegative integers")
    return seeds


def _validate_candidate_objective(candidate: FitCandidate) -> None:
    # Invalid evaluations use positive infinity as the only nonfinite sentinel.
    # Keeping NaN and negative infinity out makes persisted ordering decidable.
    if candidate.valid and not isfinite(candidate.objective):
        raise ValueError("valid candidate objective must be finite")
    if not candidate.valid and not (isfinite(candidate.objective) or candidate.objective == float("inf")):
        raise ValueError("invalid candidate objective must be finite or positive infinity")
    ranking = candidate.ranking_objective
    if ranking is not None and not isfinite(ranking):
        raise ValueError("ranking_objective must be finite or None")


def _archived_seed(value: int) -> None:
    # Stage-B archives deliberately replace their original seed with -1.
    valid = isinstance(value, int) and not isinstance(value, bool) and value >= -1
    if not valid:
        raise ValueError("seed_index must be an integer greater than or equal to -1")


def _candidate_members(
    parameters: object,
    diagnostics: object,
) -> tuple[tuple[ParameterValue, ...], tuple[PhysicsDiagnostic, ...]]:
    parameter_values = tuple(parameters)
    diagnostic_values = tuple(diagnostics)
    if any(not isinstance(value, ParameterValue) for value in parameter_values):
        raise TypeError("candidate parameters must be ParameterValue values")
    if any(not isinstance(value, PhysicsDiagnostic) for value in diagnostic_values):
        raise TypeError("candidate diagnostics must be PhysicsDiagnostic values")
    return parameter_values, diagnostic_values


@dataclass(frozen=True, slots=True)
class SearchBudget:
    """Separate versioned work limits for search, bootstrap, and diagnostics."""

    short_de_maxiter: int
    full_de_maxiter: int
    local_min_nfev: int
    local_nfev_per_parameter: int
    bootstrap_samples: int
    diagnostic_samples: int = 999

    def __post_init__(self) -> None:
        for field in self.__dataclass_fields__:
            allow_zero = field in {"short_de_maxiter", "full_de_maxiter"}
            _positive_integer(getattr(self, field), field, allow_zero=allow_zero)

    def __reduce__(self) -> tuple[object, tuple[object, ...]]:
        return type(self), _pickle_values(self)


@dataclass(frozen=True, slots=True)
class ConfidenceThresholds:
    """Distance, cost, boundary, and correlation classification thresholds."""

    cluster_join_distance: float = 0.05
    distinct_cluster_distance: float = 0.10
    equivalent_cost_fraction: float = 0.02
    # V2 dimensionless units, calibrated at the default robust scale of 0.05.
    equivalent_cost_floor: float = 0.004
    boundary_fraction: float = 0.005
    strong_correlation: float = 0.95
    prior_conflict_sigmas: float = 3.0

    def __post_init__(self) -> None:
        values = tuple(getattr(self, field) for field in self.__dataclass_fields__)
        if any(not isfinite(value) or value < 0.0 for value in values):
            raise ValueError("confidence thresholds must be finite and nonnegative")
        if not 0.0 <= self.strong_correlation <= 1.0:
            raise ValueError("strong_correlation must be in [0, 1]")
        # A zero sigma band would flag every prior-bearing parameter as in
        # conflict, so the threshold must be strictly positive, unlike the
        # nonnegative fractions above where zero is a meaningful setting.
        if self.prior_conflict_sigmas <= 0.0:
            raise ValueError("prior_conflict_sigmas must be positive")


def _diagnostic_version(value: str) -> None:
    if value != "poisson-refit-null-v4":
        raise ValueError("diagnostic_version must be poisson-refit-null-v4")


def _validate_fit_config_types(config: FitConfig) -> None:
    validate_fit_intents(config)
    if not isinstance(config.scale_prior_enabled, bool):
        raise TypeError("scale_prior_enabled must be bool")
    if not isinstance(config.skip_profiles, bool):
        raise TypeError("skip_profiles must be bool")
    if not isinstance(config.budget, SearchBudget):
        raise TypeError("budget must be a SearchBudget")
    if not isinstance(config.confidence, ConfidenceThresholds):
        raise TypeError("confidence must be ConfidenceThresholds")


@dataclass(frozen=True, slots=True)
class FitConfig:
    """Complete deterministic fitting configuration persisted by projects."""

    master_seed: int
    objective_name: str
    objective_version: str
    c_decades: float
    final_seed_count: int
    budget: SearchBudget
    local_workers: int = 4
    scale_prior_enabled: bool = True
    scale_prior_tau_decades: float = 0.1
    confidence: ConfidenceThresholds = ConfidenceThresholds()
    fringe_screen_threshold_version: str = "fringe-count-v1"
    budget_reclaim_threshold_version: str = "stage-b-reclaim-v1"
    downsample_rule_version: str = "feature-grid-v1"
    jacobian_version: str = "analytic-v1"
    noise_model: str = "robust_log"
    profile_steps: int = 41
    diagnostic_version: str = "poisson-refit-null-v4"
    skip_profiles: bool = False
    manual_strategy: str | None = None
    automatic_strategy: str | None = None
    batch_fit_mode: str | None = None
    strategy_defaults: str | None = None
    resolution_screen: str | None = None

    def effective_strategy(self, automatic: bool) -> str:
        return effective_strategy(self, automatic)

    def __post_init__(self) -> None:
        validate_noise_model(self.noise_model)
        _positive_integer(self.master_seed, "master_seed", allow_zero=True)
        _positive_integer(self.final_seed_count, "final_seed_count")
        _positive_integer(self.local_workers, "local_workers")
        _positive_integer(self.profile_steps, "profile_steps")
        if self.profile_steps < 5:
            raise ValueError("profile_steps must be at least five")
        _diagnostic_version(self.diagnostic_version)
        for field in (
            "objective_name",
            "objective_version",
            "fringe_screen_threshold_version",
            "budget_reclaim_threshold_version",
            "downsample_rule_version",
            "jacobian_version",
        ):
            _nonempty(getattr(self, field), field)
        if not isfinite(self.c_decades) or self.c_decades <= 0.0:
            raise ValueError("c_decades must be positive and finite")
        if not isfinite(self.scale_prior_tau_decades) or self.scale_prior_tau_decades <= 0.0:
            raise ValueError("scale_prior_tau_decades must be positive and finite")
        _validate_fit_config_types(self)

    def __reduce__(self) -> tuple[object, tuple[object, ...]]:
        return type(self), _pickle_values(self)

    @classmethod
    def standard(cls, master_seed: int) -> FitConfig:
        return cls(
            master_seed=master_seed,
            objective_name="xrr_noise_model",
            objective_version="2",
            c_decades=0.05,
            final_seed_count=4,
            budget=SearchBudget(60, 200, 2000, 300, 200),
        )

    @classmethod
    def fast(cls, master_seed: int) -> FitConfig:
        return cls(
            master_seed=master_seed,
            objective_name="xrr_noise_model",
            objective_version="2",
            c_decades=0.05,
            final_seed_count=4,
            budget=SearchBudget(4, 8, 200, 30, 8),
            profile_steps=11,
        )


def _validate_context_components(context: FitEvaluationContext) -> None:
    """Require the four compiled value roots before inspecting nested state.

    Keeping these ownership checks together makes the context boundary reject
    lookalike objects before array or coordinate validation can observe them.
    """
    expected = (
        (context.data, PreparedData, "data must be PreparedData"),
        (context.structure, StructureSpec, "structure must be StructureSpec"),
        (context.instrument, InstrumentSpec, "instrument must be InstrumentSpec"),
        (context.config, FitConfig, "config must be FitConfig"),
    )
    for value, kind, message in expected:
        if not isinstance(value, kind):
            raise TypeError(message)


def _context_layout(
    definitions: object,
    variables: object,
) -> tuple[tuple[ParameterDefinition, ...], tuple[ParameterCoordinate, ...]]:
    """Freeze and cross-check the compiled coordinate-to-definition mapping.

    Coordinates retain their compiler order. Each index and persisted name must
    identify the same definition so evaluation cannot silently decode a value
    through another parameter's bounds or transform.
    """
    definition_values = tuple(definitions)
    variable_values = tuple(variables)
    if any(not isinstance(value, ParameterDefinition) for value in definition_values):
        raise TypeError("parameter_definitions must contain ParameterDefinition values")
    if any(not isinstance(value, ParameterCoordinate) for value in variable_values):
        raise TypeError("variables must contain ParameterCoordinate values")
    mismatched = any(
        coordinate.parameter_index >= len(definition_values)
        or definition_values[coordinate.parameter_index].name != coordinate.name
        for coordinate in variable_values
    )
    if mismatched:
        raise ValueError("variables must reference matching parameter definitions")
    return definition_values, variable_values


def _context_arrays(
    context: FitEvaluationContext,
) -> tuple[np.ndarray, np.ndarray]:
    """Own immutable region arrays aligned to every prepared observation.

    All observations carry a label and weight, including points outside the fit
    mask. Fitted rows additionally require strictly positive weights because
    they participate in residual and likelihood calculations.
    """
    labels = _readonly(context.region_labels, int, "region_labels")
    weights = _readonly(context.weights, float, "weights")
    expected = context.data.qz_a_inv.shape
    if labels.shape != expected or weights.shape != expected:
        raise ValueError("region arrays must match prepared data")
    if np.any(~np.isfinite(weights)) or np.any(weights < 0.0):
        raise ValueError("weights must be finite and nonnegative")
    if np.any(weights[context.data.fit_mask] <= 0.0):
        raise ValueError("fitted weights must be positive")
    return labels, weights


def _validate_context_prior(context: FitEvaluationContext) -> None:
    """Validate the optional plateau prior as one coherent declaration.

    The center may be absent, while its scale remains positive for deterministic
    serialization and for contexts that enable the prior after compilation.
    """
    center = context.scale_prior_center
    if center is not None and (not isfinite(center) or center <= 0.0):
        raise ValueError("scale_prior_center must be positive and finite or None")
    tau = context.scale_prior_tau_decades
    if not isfinite(tau) or tau <= 0.0:
        raise ValueError("scale_prior_tau_decades must be positive and finite")
    if context.scale_prior_reason is not None and not context.scale_prior_reason:
        raise ValueError("scale_prior_reason must be nonempty or None")


def _context_sampling(context: FitEvaluationContext) -> tuple[int, np.ndarray]:
    """Freeze the full-data denominator and the grid's positive integration mass."""
    count = context.objective_point_count
    fitted = int(np.count_nonzero(context.data.fit_mask))
    count = fitted if count is None else count
    _positive_integer(count, "objective_point_count")
    if count < fitted:
        raise ValueError("objective_point_count cannot be smaller than the fitted grid")
    values = context.sampling_multipliers
    if values is None:
        values = np.ones(context.data.fit_mask.shape, dtype=float)
    sampling = _readonly(values, float, "sampling_multipliers")
    valid = sampling.shape == context.data.fit_mask.shape and np.all(np.isfinite(sampling) & (sampling > 0))
    if not valid:
        raise ValueError("sampling_multipliers must be positive finite and match prepared data")
    return count, sampling


def _context_warnings(values: object) -> tuple[str, ...]:
    """Normalize warning evidence without accepting empty placeholders."""
    warnings = tuple(values)
    if any(not isinstance(value, str) or not value for value in warnings):
        raise ValueError("warnings must contain nonempty strings")
    return warnings


def _context_constraint_rules(values: object) -> tuple[ConstraintRule, ...]:
    """Freeze the compiled expression constraints carried by the context.

    The default empty tuple keeps unconstrained contexts byte-identical: the
    field is never persisted and never hashed into the checkpoint fingerprint.
    Each member must already be a validated ``ConstraintRule`` so evaluation can
    substitute derived parameters without re-checking node topology per call.
    """
    rules = tuple(values)
    if any(not isinstance(rule, ConstraintRule) for rule in rules):
        raise TypeError("constraint_rules must contain ConstraintRule values")
    return rules


@dataclass(frozen=True, slots=True)
class FitEvaluationContext:
    """Compiled immutable handoff shared by fitting and analysis.

    The context is the typed numerical contract that both domains may consume
    without importing one another. It binds prepared observations, physical
    declarations, compiled coordinates, regional weighting, and the optional
    scale prior into a single pickle-safe value.

    Construction owns all mutable array inputs. A nested ``PreparedData`` copy
    is also reconstructed because NumPy write flags are not preserved by an
    ordinary pickle round trip. Re-running this constructor during unpickling
    restores the read-only contract at the process boundary.

    ``objective_point_count`` is the fitted count on the complete observation
    grid, not necessarily the number of rows in ``data``. Coarse and fixed-
    parameter compilations retain this denominator so J=Q/N and the scale prior
    keep their meaning throughout search and analysis.

    ``sampling_multipliers`` describes how much full-grid data each retained
    row represents. It is separate from empirical region weights and never
    rescales prior rows. A complete grid starts with unit mass; downsampling
    owns the selection and mass redistribution, not this value constructor.
    Both defaults are resolved during construction, so numerical consumers
    always observe a concrete integer and an owned read-only array.

    Resampled observations are a new statistical problem rather than a coarse
    view of the old observations. Their compiler must recompute data-derived
    prior evidence instead of copying the original sample's plateau estimate.
    """

    data: PreparedData
    structure: StructureSpec
    instrument: InstrumentSpec
    config: FitConfig
    parameter_definitions: tuple[ParameterDefinition, ...]
    variables: tuple[ParameterCoordinate, ...]
    region_labels: np.ndarray
    weights: np.ndarray
    scale_prior_center: float | None
    scale_prior_tau_decades: float = 0.1
    scale_prior_reason: str | None = None
    warnings: tuple[str, ...] = ()
    constraint_rules: tuple[ConstraintRule, ...] = ()
    objective_point_count: int | None = None
    sampling_multipliers: np.ndarray | None = None

    def __post_init__(self) -> None:
        _validate_context_components(self)
        definitions, variables = _context_layout(
            self.parameter_definitions,
            self.variables,
        )
        labels, weights = _context_arrays(self)
        _validate_context_prior(self)
        point_count, sampling = _context_sampling(self)
        object.__setattr__(self, "objective_point_count", point_count)
        object.__setattr__(self, "sampling_multipliers", sampling)
        warnings = _context_warnings(self.warnings)
        constraint_rules = _context_constraint_rules(self.constraint_rules)
        # Reconstruct nested prepared data so a pickle round-trip cannot expose
        # writable NumPy buffers through the shared context.
        object.__setattr__(self, "data", replace(self.data))
        object.__setattr__(self, "parameter_definitions", definitions)
        object.__setattr__(self, "variables", variables)
        object.__setattr__(self, "region_labels", labels)
        object.__setattr__(self, "weights", weights)
        object.__setattr__(self, "warnings", warnings)
        object.__setattr__(self, "constraint_rules", constraint_rules)

    def __reduce__(self) -> tuple[object, tuple[object, ...]]:
        values = tuple(getattr(self, field) for field in self.__dataclass_fields__)
        return type(self), values


@dataclass(frozen=True, slots=True)
class FitCandidate(ResidualMetadata):
    """Published candidate with physical values and owned reporting arrays."""

    candidate_id: str
    seed_index: int
    unit_vector: np.ndarray
    parameters: tuple[ParameterValue, ...]
    objective: float
    valid: bool
    stop_reason: str
    nfev: int
    qz_a_inv: np.ndarray
    model_normalized: np.ndarray
    log_residuals_decades: np.ndarray
    residuals: np.ndarray
    weighted_residuals: np.ndarray
    expanded_stack: SlabStack | None
    sld_depth_a: np.ndarray
    sld_profile_a2: np.ndarray
    diagnostics: tuple[PhysicsDiagnostic, ...]
    ranking_objective: float | None = None
    noise_model: str = "robust_log"
    search_evidence: tuple[SearchEvidence, ...] = ()

    def __post_init__(self) -> None:
        validate_noise_model(self.noise_model)
        _nonempty(self.candidate_id, "candidate_id")
        _archived_seed(self.seed_index)
        _positive_integer(self.nfev, "nfev", allow_zero=True)
        if not isinstance(self.valid, bool):
            raise TypeError("valid must be bool")
        _nonempty(self.stop_reason, "stop_reason")
        _validate_candidate_objective(self)
        parameters, diagnostics = _candidate_members(self.parameters, self.diagnostics)
        object.__setattr__(self, "parameters", parameters)
        object.__setattr__(self, "diagnostics", diagnostics)
        object.__setattr__(self, "search_evidence", search_evidence_tuple(self.search_evidence))
        self._freeze_arrays()

    def _freeze_arrays(self) -> None:
        arrays = {
            "unit_vector": _readonly(self.unit_vector, float, "unit_vector"),
            "qz_a_inv": _readonly(self.qz_a_inv, float, "qz_a_inv"),
            "model_normalized": _readonly(self.model_normalized, float, "model_normalized"),
            "log_residuals_decades": _readonly(
                self.log_residuals_decades,
                float,
                "log_residuals_decades",
            ),
            "weighted_residuals": _readonly(self.weighted_residuals, float, "weighted_residuals"),
            "residuals": _readonly(self.residuals, float, "residuals"),
            "sld_depth_a": _readonly(self.sld_depth_a, float, "sld_depth_a"),
            "sld_profile_a2": _readonly(self.sld_profile_a2, complex, "sld_profile_a2"),
        }
        q_size = arrays["qz_a_inv"].size
        q_fields = ("model_normalized", "log_residuals_decades", "residuals", "weighted_residuals")
        if any(arrays[field].size != q_size for field in q_fields):
            raise ValueError("candidate q-grid arrays must have equal length")
        if arrays["sld_depth_a"].shape != arrays["sld_profile_a2"].shape:
            raise ValueError("candidate SLD arrays must have equal length")
        for field, value in arrays.items():
            object.__setattr__(self, field, value)

    def __reduce__(self) -> tuple[object, tuple[object, ...]]:
        return type(self), _pickle_values(self)


@dataclass(frozen=True, slots=True)
class FitStageSummary:
    """Stable candidate IDs, objective, work, and stop reasons for one stage."""

    stage: str
    candidate_ids: tuple[str, ...]
    best_objective: float
    total_nfev: int
    stop_reasons: tuple[str, ...]
    search_evidence: tuple[SearchEvidence, ...] = ()

    def __post_init__(self) -> None:
        _nonempty(self.stage, "stage")
        candidates = tuple(self.candidate_ids)
        reasons = tuple(self.stop_reasons)
        if any(not value.strip() for value in candidates):
            raise ValueError("stage candidate_ids must not contain empty values")
        if len(candidates) != len(set(candidates)):
            raise ValueError("stage candidate_ids must be unique")
        # A stage with no selectable candidate records +inf, later encoded as null.
        # Negative infinity cannot describe either a completed or empty stage.
        valid_objective = isfinite(self.best_objective) or self.best_objective == float("inf")
        if not valid_objective:
            raise ValueError("stage best_objective must be finite or positive infinity")
        _positive_integer(self.total_nfev, "total_nfev", allow_zero=True)
        object.__setattr__(self, "candidate_ids", candidates)
        object.__setattr__(self, "stop_reasons", reasons)
        object.__setattr__(self, "search_evidence", search_evidence_tuple(self.search_evidence))


@dataclass(frozen=True, slots=True)
class FitCheckpoint:
    """Identity-bound state after the last handled stage, including explicit skips."""

    data_sha256: str
    structure_fingerprint: str
    config_fingerprint: str
    stage: str
    candidates: tuple[FitCandidate, ...]
    child_seeds: tuple[int, ...]
    instrument_fingerprint: str = ""
    parameter_settings_fingerprint: str = ""
    runtime_warnings: tuple[str, ...] = ()
    stage_summaries: tuple[FitStageSummary, ...] = ()
    joint_layout_fingerprint: str = ""
    skipped_stages: tuple[str, ...] = ()
    execution: FitExecution | None = None

    def __post_init__(self) -> None:
        if self.execution is not None and not isinstance(self.execution, FitExecution):
            raise ValueError("invalid checkpoint execution")
        for field in ("data_sha256", "structure_fingerprint", "config_fingerprint"):
            _sha256(getattr(self, field), field)
        for field in ("instrument_fingerprint", "parameter_settings_fingerprint", "joint_layout_fingerprint"):
            value = getattr(self, field)
            if not isinstance(value, str) or value != "":
                _sha256(value, field)
        _nonempty(self.stage, "stage")
        candidates = _checkpoint_candidates(self.candidates)
        seeds = _checkpoint_seeds(self.child_seeds)
        summaries = tuple(self.stage_summaries)
        object.__setattr__(self, "candidates", candidates)
        object.__setattr__(self, "child_seeds", seeds)
        object.__setattr__(self, "runtime_warnings", tuple(self.runtime_warnings))
        object.__setattr__(self, "stage_summaries", summaries)
        object.__setattr__(self, "skipped_stages", normalize_skipped_stages(self.skipped_stages))


def candidate_selection_objective(candidate: FitCandidate) -> float:
    """Return the persisted objective that owns candidate selection."""
    ranking = getattr(candidate, "ranking_objective", None)
    return candidate.objective if ranking is None else ranking


def final_summary(summaries: tuple[FitStageSummary, ...]) -> FitStageSummary | None:
    """Only a completed full-grid search can own a final ensemble."""
    return next((s for s in reversed(summaries) if s.stage in {"E", "stage-e", "local", "multistart"}), None)


def _final_candidate_ids(summaries: tuple[FitStageSummary, ...]) -> frozenset[str] | None:
    final = final_summary(summaries)
    return frozenset(final.candidate_ids) if final and final.candidate_ids else None


def _selectable_indices(
    candidates: tuple[FitCandidate, ...],
    summaries: tuple[FitStageSummary, ...],
) -> tuple[int, ...]:
    # Invalid and explicitly eliminated rows stay addressable while being
    # excluded from winner selection and minimum-objective comparison.
    final_ids = _final_candidate_ids(summaries)
    return tuple(
        index
        for index, candidate in enumerate(candidates)
        if (final_ids is None or candidate.candidate_id in final_ids)
        and candidate.valid
        and candidate.stop_reason != "early_eliminated"
        and isfinite(candidate_selection_objective(candidate))
    )


def _validate_stage_references(
    candidates: tuple[FitCandidate, ...],
    summaries: tuple[FitStageSummary, ...],
) -> None:
    # Stage A stores feature keys rather than published candidate IDs. Every
    # later stage must resolve its graph edges against the retained candidates.
    candidate_ids = {candidate.candidate_id for candidate in candidates}
    for summary in summaries:
        if summary.stage in {"A", "stage-a"}:
            continue
        missing = next((value for value in summary.candidate_ids if value not in candidate_ids), None)
        if missing is not None:
            raise ValueError(f"stage references missing candidate: {missing}")


def _validate_best_index(
    candidates: tuple[FitCandidate, ...],
    summaries: tuple[FitStageSummary, ...],
    best_index: int | None,
) -> None:
    # None is meaningful only for an entirely unselectable graph. Otherwise the
    # persisted index must choose a selectable global minimum; exact ties remain
    # valid because the stored index is the deterministic tie breaker.
    selectable = _selectable_indices(candidates, summaries)
    if best_index is None:
        if selectable:
            raise ValueError("best_index is required for selectable candidates")
        return
    valid_index = isinstance(best_index, int) and not isinstance(best_index, bool) and 0 <= best_index < len(candidates)
    if not valid_index:
        raise ValueError("best_index must identify a candidate")
    if best_index not in selectable:
        raise ValueError("best_index must identify a selectable candidate")
    minimum = min(candidate_selection_objective(candidates[index]) for index in selectable)
    if candidate_selection_objective(candidates[best_index]) != minimum:
        raise ValueError("best_index must identify a minimum-objective candidate")


@dataclass(frozen=True, slots=True)
class FitSearchResult:
    """Fitting-only candidate graph, best index, stage history, and region mass."""

    parameter_definitions: tuple[ParameterDefinition, ...]
    candidates: tuple[FitCandidate, ...]
    best_index: int | None
    warnings: tuple[str, ...]
    child_seeds: tuple[int, ...]
    stage_summaries: tuple[FitStageSummary, ...]
    region_labels: np.ndarray
    region_weights: np.ndarray
    provenance_sha256: str | None = None
    skipped_stages: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        # Normalize every owned sequence before validating cross-record edges.
        definitions = tuple(self.parameter_definitions)
        candidates = tuple(self.candidates)
        seeds = _checkpoint_seeds(self.child_seeds)
        summaries = tuple(self.stage_summaries)
        if any(not isinstance(value, FitCandidate) for value in candidates):
            raise TypeError("candidates must contain FitCandidate values")
        if any(not isinstance(value, FitStageSummary) for value in summaries):
            raise TypeError("stage_summaries must contain FitStageSummary values")
        candidate_ids = tuple(candidate.candidate_id for candidate in candidates)
        if len(candidate_ids) != len(set(candidate_ids)):
            raise ValueError("candidate_id values must be unique")
        _validate_stage_references(candidates, summaries)
        _validate_best_index(candidates, summaries, self.best_index)
        labels = _readonly(self.region_labels, int, "region_labels")
        weights = _readonly(self.region_weights, float, "region_weights")
        if labels.shape != weights.shape:
            raise ValueError("region arrays must have equal length")
        if self.provenance_sha256 is not None:
            _sha256(self.provenance_sha256, "provenance_sha256")
        object.__setattr__(self, "parameter_definitions", definitions)
        object.__setattr__(self, "candidates", candidates)
        object.__setattr__(self, "warnings", tuple(self.warnings))
        object.__setattr__(self, "child_seeds", seeds)
        object.__setattr__(self, "stage_summaries", summaries)
        object.__setattr__(self, "skipped_stages", normalize_skipped_stages(self.skipped_stages))
        object.__setattr__(self, "region_labels", labels)
        object.__setattr__(self, "region_weights", weights)

    def __reduce__(self) -> tuple[object, tuple[object, ...]]:
        return type(self), _pickle_values(self)

    @property
    def terminated_early(self) -> bool:
        """Whether a skip ended the search without a complete final ensemble."""
        return search_terminated_early(self.skipped_stages)

    @property
    def best_candidate(self) -> FitCandidate | None:
        return None if self.best_index is None else self.candidates[self.best_index]
