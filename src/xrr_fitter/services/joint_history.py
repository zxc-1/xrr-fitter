"""Joint-history admission and starting-value construction."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


def group_eligible(members, qualified, *, complete: bool) -> bool:
    members = tuple(members)
    qualified = set(qualified)
    return complete is True and len(members) >= 2 and len(set(members)) == len(members) and set(members) == qualified


@dataclass(frozen=True, slots=True)
class SharedConflict:
    parameter: str
    values: tuple[tuple[str, float], ...]


@dataclass(frozen=True, slots=True)
class JointStart:
    values: dict[str, dict[str, float]]
    conflicts: tuple[SharedConflict, ...] = ()

    def conflict_message(self) -> str:
        return "; ".join(
            f"{item.parameter}: " + ", ".join(f"{member}={value:g}" for member, value in item.values)
            for item in self.conflicts
        )


def _explicit_values(values, sources, members):
    return tuple(
        (display, values[dataset_id][parameter])
        for dataset_id, parameter, display in members
        if sources.get(dataset_id, {}).get(parameter) == "user" and parameter in values.get(dataset_id, {})
    )


def _shared_value(explicit, historical):
    distinct = {value for _, value in explicit}
    if len(distinct) > 1:
        return None, True
    if explicit:
        return explicit[0][1], False
    if type(historical) not in (int, float) or not isfinite(historical):
        return None, False
    return float(historical), False


def _resolve_shared(current, sources, variables, history):
    values = {member: dict(parameters) for member, parameters in current.items()}
    conflicts: list[SharedConflict] = []
    for label, members in variables:
        explicit = _explicit_values(values, sources, members)
        defaults = all(sources.get(key, {}).get(name) == "default" for key, name, _ in members)
        selected, conflict = _shared_value(explicit, history.get(label) if defaults else None)
        if conflict:
            conflicts.append(SharedConflict(label, explicit))
        if selected is None:
            continue
        for member, parameter, _ in members:
            if parameter in values.get(member, {}):
                values[member][parameter] = float(selected)
    return JointStart(values, tuple(conflicts))


def build_joint_start(current, sources, *, shared, history):
    variables = ((name, tuple((key, name, key) for key in members)) for name, members in shared.items())
    return _resolve_shared(current, sources, variables, history)


def custom_joint_vector(current, sources, variables, *, encode):
    """Resolve explicit shared physical values, then encode the exact joint start."""
    named = ((label, tuple((key, name, f"{key}/{name}") for key, name in members)) for label, members in variables)
    start = _resolve_shared(current, sources, named, {})
    if start.conflicts:
        raise ValueError("conflicting custom joint initial values: " + start.conflict_message())
    return encode(start.values)
