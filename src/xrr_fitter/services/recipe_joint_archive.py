"""Build and qualify anonymous joint recipe history records."""

from datetime import UTC, datetime

from xrr_fitter.model.fit_history import QUALITY_VERSION, FitHistoryRecord
from xrr_fitter.model.project import ALGORITHM_VERSION
from xrr_fitter.model.provenance import _identity_sha256
from xrr_fitter.services.recipe_joint_quality import consistent_members, eligible_member
from xrr_fitter.services.recipe_snapshot import _record_metadata


def archive_joint(graph, outcome, run_id, assess):
    datasets = {dataset.dataset_id: dataset for dataset in outcome.updated_project.datasets}
    rows = {row.dataset_id: row.fit_result for row in outcome.datasets}
    automatic = outcome.mode == "automatic"
    if not graph.shared or not _members_eligible(graph, datasets, rows, automatic):
        return None
    results = tuple(rows[key] for key in graph.rows)
    if not _same_winner(results):
        return None
    if not consistent_members(graph.problem, results, graph._owner(results), assess):
        return None
    return make_joint_record(graph, rows, run_id)


def _members_eligible(graph, datasets, rows, automatic):
    return all(eligible_member(datasets[key], rows.get(key), automatic) for key in graph.rows)


def _same_winner(results):
    return len({result.best_candidate.candidate_id for result in results}) == 1


def make_joint_record(graph, rows, run_id):
    aliases = _aliases(graph.rows, run_id)
    parameters, metadata, quality = _member_records(rows, aliases)
    local = tuple(parameters)
    _shared_records(graph, aliases, parameters, metadata)
    return FitHistoryRecord(
        record_id=_identity_sha256((run_id, tuple(aliases)))[:32],
        run_id=run_id,
        kind="joint",
        members=tuple(aliases.values()),
        shared_parameters=tuple(graph.shared),
        local_parameters=local,
        model_signature={"key": graph.signature, "payload": graph.payload, "models": graph.models},
        parameters=parameters,
        parameter_metadata=metadata,
        constraints=graph.constraints,
        matching_features={"noise_model": graph.problem.problems[0].config.noise_model},
        quality_summary=quality,
        source_summary=_source_summary(graph, aliases),
        status="complete",
        quality="passed",
        trusted=True,
        evidence_complete=True,
        algorithm_version=ALGORITHM_VERSION,
        quality_version=QUALITY_VERSION,
    )


def _aliases(rows, run_id):
    return {key: _identity_sha256((run_id, key))[:32] for key in rows}


def _member_records(rows, aliases):
    parameters, metadata, quality = {}, {}, {}
    for key, alias in aliases.items():
        winner = rows[key].best_candidate
        quality[alias] = {"objective": float(winner.objective), "winner": winner.candidate_id, "passed": True}
        values = {item.name: float(item.value) for item in winner.parameters}
        parameters.update({f"{alias}:{name}": value for name, value in values.items()})
        metadata.update({f"{alias}:{name}": item for name, item in _record_metadata(rows[key], values).items()})
    return parameters, metadata, quality


def _shared_records(graph, aliases, parameters, metadata):
    for role, variable in graph.shared.items():
        members = [f"{aliases[member.dataset_id]}:{member.parameter_name}" for member in variable.members]
        parameters[role] = parameters[members[0]]
        metadata[role] = {**metadata[members[0]], "transform": variable.transform, "members": members}


def _source_summary(graph, aliases):
    measurements = {alias: graph.measurements[key] for key, alias in aliases.items()}
    source_id = _identity_sha256(tuple(sorted(graph.measurements.values())))
    return {
        "schema_version": 1,
        "source_id": source_id,
        "recorded_at": datetime.now(UTC).isoformat(),
        "measurements": measurements,
    }
