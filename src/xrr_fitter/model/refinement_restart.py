"""Inputs and completed boundaries for recomputation, never solver state."""

from dataclasses import dataclass

from xrr_fitter.model.fit_intent import (
    HistoryAlternatives,
    _check_record,
    _execution_digest,
    _execution_seed,
    _finite_number,
    _names,
    _pairs,
)


def _recipe(key, values):
    initials = tuple(sorted(_pairs(values)))
    _check_record(key, initials)
    if not initials or not all(_finite_number(v) for _, v in initials):
        raise ValueError("invalid restart recipe initial values")
    return key, initials


def _distinct_recipes(recipes):
    _names(key for key, _ in recipes)
    if len(recipes) > 3 or len({values for _, values in recipes}) != len(recipes):
        raise ValueError("invalid restart recipe count or duplicate values")


@dataclass(frozen=True, slots=True)
class FrozenStart:
    dataset_id: str
    seed: int
    recipes: HistoryAlternatives

    def __post_init__(self):
        _names((self.dataset_id,))
        _execution_seed(self.seed)
        recipes = tuple(_recipe(key, values) for key, values in self.recipes)
        _distinct_recipes(recipes)
        object.__setattr__(self, "recipes", recipes)


def _member_ids(starts):
    if not starts:
        raise ValueError("missing refinement restart members")
    return _names(row.dataset_id for row in starts)


@dataclass(frozen=True, slots=True)
class FrozenJointStart:
    layout: str
    starts: tuple[FrozenStart, ...]
    vector: tuple[float, ...]

    def __post_init__(self):
        _execution_digest(self.layout)
        _member_ids(self.starts)
        if not all(_finite_number(v) and 0 <= v <= 1 for v in self.vector):
            raise ValueError("invalid restart joint start")


def _check_work(nfev, best):
    if type(nfev) is not int or nfev < 0:
        raise ValueError("invalid refinement restart work")
    if best is not None and not _finite_number(best):
        raise ValueError("invalid refinement restart objective")


@dataclass(frozen=True, slots=True)
class RefinementBoundary:
    members: tuple[str, ...]
    stage: str
    nfev: int
    best_objective: float | None

    def __post_init__(self):
        _names(self.members)
        if not self.members or self.stage not in ("local", "multistart"):
            raise ValueError("invalid refinement restart boundary")
        _check_work(self.nfev, self.best_objective)


def _check_scope(automatic, batch, once):
    if not isinstance(automatic, bool) or not isinstance(once, bool):
        raise ValueError("invalid refinement restart flags")
    if batch is not None:
        _names((batch,))
    invalid_scope = once if automatic else batch is not None
    if invalid_scope:
        raise ValueError("invalid refinement restart scope")


def _check_members(starts, groups, boundaries):
    members = set(_member_ids(starts))
    if any(not members.issuperset(row.members) for row in boundaries):
        raise ValueError("invalid refinement restart members")
    if any(not members.issuperset(_member_ids(group.starts)) for group in groups):
        raise ValueError("invalid refinement restart group")


@dataclass(frozen=True, slots=True)
class RefinementRestart:
    automatic: bool
    import_batch_id: str | None
    multistart_once: bool
    starts: tuple[FrozenStart, ...]
    joint_starts: tuple[FrozenJointStart, ...]
    completed: tuple[RefinementBoundary, ...]
    owner_sha256: str

    def __post_init__(self):
        _execution_digest(self.owner_sha256)
        _check_scope(self.automatic, self.import_batch_id, self.multistart_once)
        _check_members(self.starts, self.joint_starts, self.completed)
