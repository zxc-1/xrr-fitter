"""Compatibility and bounded proposal selection for joint recipe history."""

from __future__ import annotations

from xrr_fitter.evaluation import values_by_name
from xrr_fitter.model.fit_history import QUALITY_VERSION
from xrr_fitter.model.project import ALGORITHM_VERSION
from xrr_fitter.model.provenance import _identity_sha256
from xrr_fitter.services.fit_history import select_by_signature
from xrr_fitter.services.recipe_matching import physical_signature
from xrr_fitter.services.recipe_snapshot import MAX_CANDIDATES, _candidate_layout


def shared_layout(problem, signatures):
    groups = {}
    for variable in problem.global_variables:
        if len({member.dataset_id for member in variable.members}) > 1:
            role = _variable_role(variable, signatures)
            groups.setdefault(role, []).append(variable)
    return {role: variables[0] for role, variables in groups.items() if len(variables) == 1}


def _variable_role(variable, signatures):
    roles = {(signatures[member.dataset_id], member.parameter_name) for member in variable.members}
    return _stable_digest(variable.transform, roles)


def _stable_digest(transform, roles):
    return _identity_sha256((transform, sorted(roles)))


def eligible_roles(shared, rows):
    allowed = {key: _candidate_layout(item)[0] for key, item in rows.items()}
    return {
        role: variable
        for role, variable in shared.items()
        if all(member.parameter_name in allowed[member.dataset_id] for member in variable.members)
    }


def proposals(records, signature, measurements, roles):
    seen = set()
    for record in sorted(select_by_signature(records, signature), key=lambda item: item.record_id):
        if not _compatible(record, signature, measurements):
            continue
        if not _has_roles(record, roles) or not _ties_match(record, roles):
            continue
        values = tuple(record.parameters[role] for role in roles)
        if values in seen:
            continue
        seen.add(values)
        yield record
        if len(seen) >= MAX_CANDIDATES:
            break


def _compatible(record, signature, measurements):
    if record.kind != "joint" or not _current_versions(record):
        return False
    previous = record.source_summary.get("measurements")
    return (
        _same_winner(record)
        and isinstance(previous, dict)
        and set(previous) == set(record.members)
        and all(isinstance(value, str) for value in previous.values())
        and not measurements.intersection(previous.values())
        and physical_signature(record.model_signature.get("payload", {})) == signature
    )


def _current_versions(record):
    return record.algorithm_version == ALGORITHM_VERSION and record.quality_version == QUALITY_VERSION


def _same_winner(record):
    if len(record.members) < 2 or set(record.quality_summary) != set(record.members):
        return False
    qualities = tuple(record.quality_summary.values())
    if any(not isinstance(quality, dict) or quality.get("passed") is not True for quality in qualities):
        return False
    winners = tuple(quality.get("winner") for quality in qualities)
    return all(isinstance(winner, str) and winner for winner in winners) and len(set(winners)) == 1


def _has_roles(record, roles):
    available = set(record.shared_parameters) & record.parameters.keys()
    return roles.keys() <= available


def _ties_match(record, roles):
    return all(_consistent_tie(record, role, variable) for role, variable in roles.items())


def _consistent_tie(record, role, variable):
    metadata = record.parameter_metadata.get(role, {})
    names = metadata.get("members")
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        return False
    owners = {name.partition(":")[0] for name in names}
    if len(owners) < 2 or not owners.issubset(record.members):
        return False
    return metadata.get("transform") == variable.transform and all(
        _matching_value(record, name, role) for name in names
    )


def _matching_value(record, name, role):
    metadata = record.parameter_metadata.get(name, {})
    role_metadata = record.parameter_metadata[role]
    return (
        name in record.local_parameters
        and record.parameters.get(name) == record.parameters[role]
        and metadata.get("unit") == role_metadata.get("unit")
    )


def project(rows, roles, record, baseline):
    values = _initial_values(rows, baseline)
    changes = {key: {} for key in rows}
    for role, variable in roles.items():
        _apply_shared_value(values, changes, variable, record.parameters[role])
    return values, changes


def _initial_values(rows, baseline):
    return {
        key: values_by_name(row.problem, unit)
        for (key, row), unit in zip(rows.items(), baseline.local_unit_vectors, strict=True)
    }


def _apply_shared_value(values, changes, variable, value):
    for member in variable.members:
        key, name = member.dataset_id, member.parameter_name
        if values[key][name] != value:
            changes[key][name] = value
            values[key][name] = value
