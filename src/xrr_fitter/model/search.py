"""Immutable numerical review and optimizer-budget evidence."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from numbers import Real


def evaluation_budget_exhausted(stop_reason: str) -> bool:
    """Recognize local budget exhaustion, including persisted SciPy messages."""
    return stop_reason.rsplit(":", 1)[-1] in {
        "max_nfev",
        "The maximum number of function evaluations is exceeded.",
    }


def _count(value: int, name: str, minimum: int = 0) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def _identity(value: str, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be nonempty text")


def _members[T](values: object, member_type: type[T], name: str) -> tuple[T, ...]:
    result = tuple(values)
    if any(not isinstance(value, member_type) for value in result):
        raise TypeError(f"{name} contains an invalid member")
    return result


def _review_axes(value: GridReview) -> tuple[tuple[int, ...], tuple[str, ...], tuple[float, ...], tuple[float, ...]]:
    axes = tuple(value.grid_points)
    identifiers = tuple(value.candidate_ids)
    coarse = tuple(value.coarse_objectives)
    full = tuple(value.full_objectives)
    if not axes:
        raise ValueError("grid_points must contain a dataset axis")
    for count in axes:
        _count(count, "grid_points", 1)
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("review candidate IDs must be unique")
    for identifier in identifiers:
        _identity(identifier, "candidate_id")
    return axes, identifiers, coarse, full


def _review_costs(costs: tuple[float, ...], identifiers: tuple[str, ...]) -> tuple[float, ...]:
    if len(costs) != len(identifiers):
        raise ValueError("review objectives must align with candidate IDs")
    if any(isinstance(value, bool) or not isinstance(value, Real) for value in costs):
        raise ValueError("review objectives must contain real numeric scalars")
    values = tuple(float(value) for value in costs)
    if any(not (value >= 0 and (isfinite(value) or value == float("inf"))) for value in values):
        raise ValueError("review objectives must be nonnegative or positive infinity")
    return values


@dataclass(frozen=True, slots=True)
class GridReview:
    """One grid's reviewed candidates; grid_points has one axis per dataset.

    grid_evaluations counts prior or rescreening calls on this numerical grid,
    which may itself be full resolution. full_evaluations counts only additional
    full-review cache misses, not every full-resolution physical evaluation.
    full_reuses counts distinct full costs supplied by the current search, not
    duplicate rows or repeated checks across levels. Older records have no
    reuse_reason and do not claim any verified reuse.
    """

    grid_points: tuple[int, ...]
    candidate_ids: tuple[str, ...]
    coarse_objectives: tuple[float, ...]
    full_objectives: tuple[float, ...]
    promoted: bool
    grid_evaluations: int
    full_evaluations: int
    full_reuses: int = 0
    reuse_reason: str | None = None

    def __post_init__(self) -> None:
        axes, identifiers, coarse, full = _review_axes(self)
        object.__setattr__(self, "grid_points", axes)
        object.__setattr__(self, "candidate_ids", identifiers)
        object.__setattr__(self, "coarse_objectives", _review_costs(coarse, identifiers))
        object.__setattr__(self, "full_objectives", _review_costs(full, identifiers))
        if not isinstance(self.promoted, bool):
            raise TypeError("promoted must be bool")
        _count(self.grid_evaluations, "grid_evaluations")
        _count(self.full_evaluations, "full_evaluations")
        if self.full_evaluations > len(self.candidate_ids):
            raise ValueError("full_evaluations exceeds the reviewed candidate count")
        _count(self.full_reuses, "full_reuses")
        if self.full_reuses + self.full_evaluations > len(identifiers):
            raise ValueError("full_reuses exceeds the remaining reviewed candidate count")
        if self.full_reuses or self.reuse_reason is not None:
            _identity(self.reuse_reason, "reuse_reason")


@dataclass(frozen=True, slots=True)
class SearchAllocation:
    """A bounded optimizer call assigned to one lineage in a deterministic round."""

    lineage_id: str
    candidate_id: str
    round_index: int
    max_nfev: int
    nfev: int

    def __post_init__(self) -> None:
        _identity(self.lineage_id, "lineage_id")
        _identity(self.candidate_id, "candidate_id")
        _count(self.round_index, "round_index")
        _count(self.max_nfev, "max_nfev", 1)
        _count(self.nfev, "nfev")
        if self.nfev > self.max_nfev:
            raise ValueError("optimizer nfev exceeds allocated budget")


@dataclass(frozen=True, slots=True)
class SearchEvidence:
    candidate_origin: str
    seed: int
    reviews: tuple[GridReview, ...]
    budget_allocations: tuple[SearchAllocation, ...]
    stop_reason: str

    def __post_init__(self) -> None:
        _identity(self.candidate_origin, "candidate_origin")
        _identity(self.stop_reason, "stop_reason")
        _count(self.seed, "seed")
        object.__setattr__(self, "reviews", _members(self.reviews, GridReview, "reviews"))
        object.__setattr__(
            self, "budget_allocations", _members(self.budget_allocations, SearchAllocation, "budget_allocations")
        )

    @property
    def grid_points(self) -> tuple[tuple[int, ...], ...]:
        return tuple(review.grid_points for review in self.reviews)

    @property
    def full_review_evaluations(self) -> int:
        """Additional full-review cache misses, excluding other grid work."""
        return sum(review.full_evaluations for review in self.reviews)

    @property
    def full_review_reuses(self) -> int:
        """Verified full-grid costs reused from this search's initial work."""
        return sum(review.full_reuses for review in self.reviews)

    @property
    def grid_review_evaluations(self) -> int:
        """Prior or rescreening calls on each review's grid_points resolution."""
        return sum(review.grid_evaluations for review in self.reviews)

    @property
    def optimizer_nfev(self) -> int:
        return sum(allocation.nfev for allocation in self.budget_allocations)

    @property
    def optimizer_nfev_limit(self) -> int:
        return sum(allocation.max_nfev for allocation in self.budget_allocations)


def search_evidence_tuple(values: object) -> tuple[SearchEvidence, ...]:
    return _members(values, SearchEvidence, "search_evidence")


BLOCKING_REASONS = {
    "cancelled": "cancelled",
    "skipped": "skipped",
    "invalid_input": "fail",
    "analysis_error": "fail",
    "budget_exhausted": "review",
}


def refinement_action(stage: str, reasons: tuple[str, ...]) -> str:
    """Decide for a whole group before allowing any member to advance."""
    pending = set(reasons)
    if not pending or stage not in {"local", "multistart", "global"}:
        raise ValueError("invalid refinement stage or reasons")
    if pending - BLOCKING_REASONS.keys() - {"accepted", "review_only", "preview_only", "retryable", "needs_support"}:
        raise ValueError("unclassified refinement reason")
    for reason, action in BLOCKING_REASONS.items():
        if reason in pending:
            return action
    if pending & {"retryable", "needs_support"}:
        return {"local": "multistart", "multistart": "global", "global": "review"}[stage]
    return "finish" if pending == {"accepted"} else "review"


def _raw_reasons(rows, members):
    values = tuple(_members(row, str, "raw_reasons") for row in _members(rows, tuple, "raw_reasons"))
    if len(values) != len(members):
        raise ValueError("raw refinement reasons must align with members")
    for row in values:
        for text in row:
            _identity(text, "raw reason")
    return values


@dataclass(frozen=True, slots=True)
class RefinementDecision:
    """One assessment shared by the live event and the persisted execution.

    Reasons follow the joint layout order. Work belongs to the whole stage,
    not to each projection of its winner. A multistart includes only the new
    calls, never the first local solve. The unused allowance is not a credit
    for another stage or a subsequent count reweighting round.
    """

    stage: str
    members: tuple[str, ...]
    reasons: tuple[str, ...]
    search_evidence: tuple[SearchEvidence, ...]
    raw_reasons: tuple[tuple[str, ...], ...]

    def __post_init__(self):
        members = _members(self.members, str, "members")
        reasons = _members(self.reasons, str, "reasons")
        for key in members:
            _identity(key, "member")
        if len(members) != len(set(members)) or len(members) != len(reasons):
            raise ValueError("refinement reasons must align with distinct members")
        if self.stage not in {"local", "multistart"}:
            raise ValueError("invalid refinement decision stage")
        refinement_action(self.stage, reasons)
        object.__setattr__(self, "members", members)
        object.__setattr__(self, "reasons", reasons)
        object.__setattr__(self, "raw_reasons", _raw_reasons(self.raw_reasons, members))
        object.__setattr__(self, "search_evidence", search_evidence_tuple(self.search_evidence))

    @property
    def action(self):
        return refinement_action(self.stage, self.reasons)

    @property
    def optimizer_nfev(self):
        return sum(e.optimizer_nfev for e in self.search_evidence)

    @property
    def optimizer_nfev_limit(self):
        return sum(e.optimizer_nfev_limit for e in self.search_evidence)

    @property
    def remaining_nfev(self):
        return self.optimizer_nfev_limit - self.optimizer_nfev

    def summary(self):
        return {
            "stage": self.stage,
            "members": list(self.members),
            "reasons": list(self.reasons),
            "raw_reasons": [list(row) for row in self.raw_reasons],
            "action": self.action,
            "optimizer_nfev": self.optimizer_nfev,
            "optimizer_nfev_limit": self.optimizer_nfev_limit,
            "remaining_nfev": self.remaining_nfev,
        }
