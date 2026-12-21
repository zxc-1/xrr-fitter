"""Archive and rescore joint results on the graph that actually ran."""

from dataclasses import replace
from math import isfinite

from xrr_fitter.evaluation import EvaluationConstraintError, values_by_name
from xrr_fitter.model.analysis import ConfidenceClass
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus
from xrr_fitter.model.fit_history import FitHistoryRecord
from xrr_fitter.model.fitting import final_summary
from xrr_fitter.model.project import ALGORITHM_VERSION
from xrr_fitter.model.provenance import _identity_sha256, joint_residual_owner_sha256
from xrr_fitter.services.fit_history import select_by_signature
from xrr_fitter.services.fitting_phases.joint_selection import _joint_member_quality_result
from xrr_fitter.services.recipe_matching import physical_signature
from xrr_fitter.services.recipe_snapshot import (
    MAX_CANDIDATES,
    _candidate_layout,
    _measurement_id,
    _record_metadata,
    _record_signature,
)


def _variable_role(variable, signatures):
    roles = {(signatures[m.dataset_id], m.parameter_name) for m in variable.members}
    return _identity_sha256((variable.transform, sorted(roles)))


def _shared_layout(problem, signatures):
    # Equal roles on distinct ties are ambiguous without a point correspondence.
    groups = {}
    for variable in problem.global_variables:
        if len({m.dataset_id for m in variable.members}) > 1:
            groups.setdefault(_variable_role(variable, signatures), []).append(variable)
    return {role: items[0] for role, items in groups.items() if len(items) == 1}


def _eligible_member(dataset, result, automatic):
    if dataset.last_valid_result is not result or result is None:
        return False
    state = dataset.automation
    if automatic and (state.role is not AutomaticRole.JOINT or state.status is not AutomaticStatus.PASSED):
        return False
    return _finished(result)


def _finished(result):
    best = result.best_candidate
    stage = final_summary(result.stage_summaries)
    return (
        result.confidence is ConfidenceClass.TRUSTED
        and not result.skipped_stages
        and best is not None
        and best.valid
        and isfinite(best.objective)
        and stage is not None
        and len(stage.candidate_ids) > 1
        and best.candidate_id in stage.candidate_ids
    )


def _clean_residual(residual, owner):
    return (
        residual.executed
        and residual.owner_sha256 == owner
        and residual.systematic is False
        and residual.autocorrelation is False
    )


def _owned_report(report, problem, winner, owner):
    return (
        report is not None
        and report.candidate_id == winner
        and report.parameter_members == tuple(variable.members for variable in problem.global_variables)
        and tuple(item.dataset_id for item in report.member_residuals) == problem.dataset_ids
        and all(_clean_residual(item, owner) for item in report.member_residuals)
    )


def _consistent_members(problem, results, owner, assess):
    winner = results[0].best_candidate.candidate_id
    for key, member, result in zip(problem.dataset_ids, problem.problems, results, strict=True):
        if not _owned_report(result.uncertainty, problem, winner, owner):
            return False
        if not assess(member, _joint_member_quality_result(result, key)).passed:
            return False
    return True


def _safe_change(problem, previous, proposal):
    thresholds = problem.config.confidence
    return proposal.valid and proposal.objective <= previous.objective + max(
        abs(previous.objective) * thresholds.equivalent_cost_fraction, thresholds.equivalent_cost_floor
    )


def _improved(problem, baseline, best, proposal, prefits):
    if not proposal.valid or not proposal.objective < best:
        return False
    for key, member, previous, current in zip(
        problem.dataset_ids, problem.problems, baseline.local_evaluations, proposal.local_evaluations, strict=True
    ):
        if not _safe_change(member, prefits.get(key, previous), current):
            return False
    return True


def _eligible_roles(shared, rows):
    allowed = {key: _candidate_layout(item)[0] for key, item in rows.items()}
    return {
        role: var for role, var in shared.items() if all(m.parameter_name in allowed[m.dataset_id] for m in var.members)
    }


def _same_winner(record):
    if len(record.members) < 2 or set(record.quality_summary) != set(record.members):
        return False
    winners = set()
    for quality in record.quality_summary.values():
        if not isinstance(quality, dict) or quality.get("passed") is not True:
            return False
        winner = quality.get("winner")
        if not isinstance(winner, str) or not winner:
            return False
        winners.add(winner)
    return len(winners) == 1


def _consistent_tie(record, role, variable):
    meta = record.parameter_metadata.get(role, {})
    names = meta.get("members")
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        return False
    owners = {name.partition(":")[0] for name in names}
    if len(owners) < 2 or not owners.issubset(record.members) or meta.get("transform") != variable.transform:
        return False
    return all(_matching_value(record, name, role) for name in names)


def _matching_value(record, name, role):
    meta = record.parameter_metadata.get(name, {})
    return (
        name in record.local_parameters
        and record.parameters.get(name) == record.parameters[role]
        and meta.get("unit") == record.parameter_metadata[role].get("unit")
    )


def _compatible(record, signature, measurements):
    if (
        record.kind != "joint"
        or record.algorithm_version != ALGORITHM_VERSION
        or record.quality_version != "quality-gate-v1"
    ):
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


def _proposals(records, signature, measurements, roles):
    seen = set()
    for record in sorted(select_by_signature(records, signature), key=lambda r: r.record_id):
        if not _compatible(record, signature, measurements):
            continue
        if not roles.keys() <= set(record.shared_parameters) & record.parameters.keys():
            continue
        if not all(_consistent_tie(record, role, var) for role, var in roles.items()):
            continue
        values = tuple(record.parameters[role] for role in roles)
        if values in seen:
            continue
        seen.add(values)
        yield record
        if len(seen) >= MAX_CANDIDATES:
            break


def _projection(rows, roles, record, baseline):
    values = {
        key: values_by_name(row.problem, unit)
        for (key, row), unit in zip(rows.items(), baseline.local_unit_vectors, strict=True)
    }
    changes = {key: {} for key in rows}
    for role, variable in roles.items():
        value = record.parameters[role]
        for member in variable.members:
            key, name = member.dataset_id, member.parameter_name
            if values[key][name] != value:
                changes[key][name] = value
                values[key][name] = value
    return values, changes


class JointRecipe:
    def __init__(self, problem, prepared, *, evaluate, vectors, encode):
        self.problem = problem
        self.evaluate = evaluate
        self.vectors = vectors
        self.encode = encode
        self.rows = {
            key: replace(prepared[key], problem=local)
            for key, local in zip(problem.dataset_ids, problem.problems, strict=True)
        }
        models = {key: _record_signature(row) for key, row in self.rows.items()}
        signatures = {key: value[0] for key, value in models.items()}
        self.shared = _shared_layout(problem, signatures)
        self.models = dict(models.values())
        self.constraints = {"digest": _identity_sha256(problem.constraint_rules)}
        self.payload = {
            "joint_version": 1,
            "models": sorted(self.models),
            "shared": sorted(self.shared),
            "constraints": self.constraints,
        }
        self.signature = physical_signature(self.payload)
        self.measurements = {key: _measurement_id(row) for key, row in self.rows.items()}

    def choose(self, initial, records, prefits, warnings):
        roles = _eligible_roles(self.shared, self.rows)
        options = tuple(_proposals(records, self.signature, set(self.measurements.values()), roles)) if roles else ()
        if not options:
            warnings.append("联合历史未命中")
            return initial
        baseline = self.evaluate(self.problem, initial)
        best, selected = baseline.objective, None
        for record in options:
            values, changes = _projection(self.rows, roles, record, baseline)
            try:
                vector = self.encode(tuple(self.rows.values()), self.problem, values)
            except (ValueError, EvaluationConstraintError) as error:
                warnings.append(f"联合历史 {record.record_id} 不适用：{error}")
                continue
            proposal = self.evaluate(self.problem, vector)
            if _improved(self.problem, baseline, best, proposal, prefits):
                best, selected = proposal.objective, (record.record_id, changes, vector)
        if selected is None:
            warnings.append("联合历史候选未改善本组目标或存在逐点退化，保留当前起点")
            return initial
        identifier, changes, vector = selected
        for key, updates in changes.items():
            if updates:
                self.rows[key] = replace(self.rows[key], initials=tuple(updates.items()), history_id=identifier)
        warnings.append(f"采用联合历史 {identifier}，本次目标值 {baseline.objective:.9g} -> {best:.9g}")
        return vector

    def _owner(self, results):
        candidates = tuple((r.best_candidate,) for r in results)
        (vector,) = self.vectors(self.problem, candidates, (candidates[0][0].candidate_id,))
        evaluation = self.evaluate(self.problem, vector)
        return joint_residual_owner_sha256(
            self.problem.problems,
            self.problem.dataset_ids,
            vector,
            evaluation.local_evaluations,
            self.problem.layout_fingerprint,
        )

    def archive(self, outcome, run_id, assess):
        datasets = {d.dataset_id: d for d in outcome.updated_project.datasets}
        rows = {row.dataset_id: row.fit_result for row in outcome.datasets}
        automatic = outcome.mode == "automatic"
        if not self.shared or not all(_eligible_member(datasets[k], rows.get(k), automatic) for k in self.rows):
            return None
        results = tuple(rows[key] for key in self.rows)
        if len({r.best_candidate.candidate_id for r in results}) != 1:
            return None
        if not _consistent_members(self.problem, results, self._owner(results), assess):
            return None
        return self._record(rows, run_id)

    def _record(self, rows, run_id):
        aliases = {key: _identity_sha256((run_id, key))[:32] for key in self.rows}
        parameters = {}
        metadata = {}
        quality = {}
        for key, alias in aliases.items():
            winner = rows[key].best_candidate
            quality[alias] = {"objective": float(winner.objective), "winner": winner.candidate_id, "passed": True}
            values = {item.name: float(item.value) for item in winner.parameters}
            parameters.update({f"{alias}:{name}": value for name, value in values.items()})
            metadata.update({f"{alias}:{name}": meta for name, meta in _record_metadata(rows[key], values).items()})
        local = tuple(parameters)
        for role, variable in self.shared.items():
            members = [f"{aliases[m.dataset_id]}:{m.parameter_name}" for m in variable.members]
            parameters[role] = parameters[members[0]]
            metadata[role] = {**metadata[members[0]], "transform": variable.transform, "members": members}
        return FitHistoryRecord(
            record_id=_identity_sha256((run_id, tuple(aliases)))[:32],
            run_id=run_id,
            kind="joint",
            members=tuple(aliases.values()),
            shared_parameters=tuple(self.shared),
            local_parameters=local,
            model_signature={"key": self.signature, "payload": self.payload, "models": self.models},
            parameters=parameters,
            parameter_metadata=metadata,
            constraints=self.constraints,
            matching_features={"noise_model": self.problem.problems[0].config.noise_model},
            quality_summary=quality,
            source_summary={"measurements": {alias: self.measurements[key] for key, alias in aliases.items()}},
            status="complete",
            quality="passed",
            trusted=True,
            evidence_complete=True,
            algorithm_version=ALGORITHM_VERSION,
            quality_version="quality-gate-v1",
        )


class JointHistory:
    """One snapshot for the transaction, replacing a retried group's earlier graph."""

    def __init__(self, prepared, records, warnings):
        self.prepared = prepared
        self.records = records
        self.warnings = warnings
        self.graphs = {}
        self.original = {}

    def prepare(self, request, *, prefits, **callbacks):
        problem = request.problem
        for key in problem.dataset_ids:
            self.original.setdefault(key, self.prepared[key])
        graph = JointRecipe(problem, self.original, **callbacks)
        self.graphs[problem.dataset_ids] = graph
        if self.records is None or request.initial_unit_vector is None:
            return request
        initial = graph.choose(request.initial_unit_vector, self.records, prefits, self.warnings)
        self.prepared.update(graph.rows)
        return replace(request, initial_unit_vector=initial)

    def archive(self, outcome, run_id, assess):
        for keys, graph in self.graphs.items():
            record = graph.archive(outcome, run_id, assess)
            if record is not None:
                yield ", ".join(keys), record
