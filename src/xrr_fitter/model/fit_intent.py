"""Optional saved choices; absence retains the legacy entry-point semantics."""

from dataclasses import dataclass
from math import isfinite
from re import fullmatch

from xrr_fitter.model.search import RefinementDecision

STRATEGIES = ("local", "smart", "global")
BATCH_FIT_MODES = ("independent", "auto-joint", "custom-joint")
SEARCH_STAGES = ("local", "multistart", "A", "B", "C", "D", "E")
HistoryAlternatives = tuple[tuple[str, tuple[tuple[str, float], ...]], ...]
GRID_GH = "grid-gh-v1"
FIT_INTENTS = {
    "manual_strategy": STRATEGIES,
    "automatic_strategy": STRATEGIES,
    "batch_fit_mode": BATCH_FIT_MODES,
    "strategy_defaults": ("v1",),
    "resolution_screen": (GRID_GH,),
}


def effective_strategy(config, automatic: bool) -> str:
    choice = config.automatic_strategy if automatic else config.manual_strategy
    if choice is not None:
        return choice
    if config.strategy_defaults == "v1":
        return "smart" if automatic else "local"
    return "global"


def validate_fit_intents(config: object) -> None:
    for key, choices in FIT_INTENTS.items():
        value = getattr(config, key)
        if value is not None and (not isinstance(value, str) or value not in choices):
            raise ValueError(f"{key} must be one of {choices}")


def _check_record(history_id, initials):
    if bool(initials) != (history_id is not None):
        raise ValueError("history id and initial values must appear together")
    if history_id is not None and not fullmatch(r"[0-9a-f]{32}", history_id):
        raise ValueError("invalid anonymous history id")


def _check_inputs(sources, initials):
    if not set(dict(sources).values()) <= {"default", "user", "result"}:
        raise ValueError("invalid execution initial source")
    declarations = dict(sources)
    for name, value in initials:
        if declarations.get(name) != "default" or not _finite_number(value):
            raise ValueError("history requires finite default initial values")


def _check_alternative_scope(execution, alternatives):
    if execution.strategy != "smart" or "multistart" not in execution.executed_stages:
        raise ValueError("history alternatives require a smart multistart")
    if not execution.history_id or len(alternatives) > 2:
        raise ValueError("invalid history alternatives for fit execution")


def _checked_alternatives(execution) -> HistoryAlternatives:
    alternatives = tuple((key, _pairs(values)) for key, values in execution.history_alternatives)
    if not alternatives:
        return ()
    _check_alternative_scope(execution, alternatives)
    identifiers = {execution.history_id}
    vectors = {tuple(sorted(execution.history_initials))}
    for identifier, initials in alternatives:
        _check_record(identifier, initials)
        _check_inputs(execution.declared_sources, initials)
        vector = tuple(sorted(initials))
        if not initials or identifier in identifiers or vector in vectors:
            raise ValueError("history alternatives must be distinct")
        identifiers.add(identifier)
        vectors.add(vector)
    return alternatives


def _finite_number(value):
    return type(value) in (int, float) and isfinite(value)


def _pairs(items):
    pairs = tuple((name, value) for name, value in items)
    if any(not isinstance(name, str) or not name for name, _ in pairs) or len(dict(pairs)) != len(pairs):
        raise ValueError("execution parameters require distinct names")
    return pairs


def _execution_digest(digest):
    if not isinstance(digest, str) or not fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("invalid execution digest")


def _execution_seed(seed):
    if type(seed) is not int or seed < 0:
        raise ValueError("invalid execution seed")


def _stages(items):
    stages = tuple(items)
    if not set(stages).issubset(SEARCH_STAGES):
        raise ValueError("invalid executed search stage")
    return stages


def _names(items, *, unique=True):
    values = tuple(items)
    if not all(isinstance(v, str) and v.strip() for v in values):
        raise ValueError("invalid execution name")
    if unique and len(set(values)) != len(values):
        raise ValueError("duplicate execution name")
    return values


def _checked_decisions(execution):
    values = tuple(execution.decisions)
    for value in values:
        if not isinstance(value, RefinementDecision) or execution.strategy != "smart":
            raise ValueError("invalid fit execution decision")
        if value.stage not in execution.executed_stages:
            raise ValueError("missing fit execution decision stage")
    return values


@dataclass(frozen=True, slots=True)
class FitReplay:
    """Frozen run membership and identity of an ordered set of candidates."""

    seed: int
    members: tuple[str, ...]
    roles: tuple[str, ...]
    candidate_ids: tuple[str, ...]
    sharing_sha256: str
    owner_sha256: str

    def __post_init__(self):
        _execution_seed(self.seed)
        object.__setattr__(self, "members", _names(self.members))
        object.__setattr__(self, "roles", _names(self.roles, unique=False))
        object.__setattr__(self, "candidate_ids", _names(self.candidate_ids))
        if not self.members or len(self.roles) != len(self.members):
            raise ValueError("invalid execution members")
        _execution_digest(self.sharing_sha256)
        _execution_digest(self.owner_sha256)


@dataclass(frozen=True, slots=True)
class FitExecution:
    """Run-owned facts, independent of later project settings or history changes."""

    strategy: str
    batch_fit_mode: str
    automatic: bool
    executed_stages: tuple[str, ...]
    declared_sources: tuple[tuple[str, str], ...]
    history_id: str | None = None
    history_initials: tuple[tuple[str, float], ...] = ()
    replay: FitReplay | None = None
    preview: bool | None = None
    history_alternatives: HistoryAlternatives = ()
    decisions: tuple[RefinementDecision, ...] = ()

    def __post_init__(self):
        if self.preview is not None and not isinstance(self.preview, bool):
            raise ValueError("invalid fit execution preview flag")
        if self.replay is not None and not isinstance(self.replay, FitReplay):
            raise ValueError("invalid execution replay")
        if self.strategy not in STRATEGIES or not isinstance(self.automatic, bool):
            raise ValueError("invalid execution strategy or entry point")
        if self.batch_fit_mode not in (*BATCH_FIT_MODES, "legacy-auto", "legacy-joint"):
            raise ValueError("invalid execution batch mode")
        object.__setattr__(self, "executed_stages", _stages(self.executed_stages))
        object.__setattr__(self, "declared_sources", _pairs(self.declared_sources))
        object.__setattr__(self, "history_initials", _pairs(self.history_initials))
        _check_record(self.history_id, self.history_initials)
        _check_inputs(self.declared_sources, self.history_initials)
        object.__setattr__(self, "history_alternatives", _checked_alternatives(self))
        object.__setattr__(self, "decisions", _checked_decisions(self))
