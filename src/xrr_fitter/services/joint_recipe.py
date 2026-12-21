"""Archive and rescore joint results on the graph that actually ran."""

from dataclasses import replace

from xrr_fitter.evaluation import EvaluationConstraintError
from xrr_fitter.model.provenance import _identity_sha256, joint_residual_owner_sha256
from xrr_fitter.services.recipe_joint_archive import archive_joint, make_joint_record
from xrr_fitter.services.recipe_joint_matching import eligible_roles, project, proposals, shared_layout
from xrr_fitter.services.recipe_joint_scoring import improved
from xrr_fitter.services.recipe_matching import physical_signature
from xrr_fitter.services.recipe_snapshot import (
    _measurement_id,
    _record_signature,
)
from xrr_fitter.services.refinement_restart import capture_joint, restore_joint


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
        self.shared = shared_layout(problem, signatures)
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
        roles = eligible_roles(self.shared, self.rows)
        options = tuple(proposals(records, self.signature, set(self.measurements.values()), roles)) if roles else ()
        if not options:
            warnings.append("联合历史未命中")
            return initial
        baseline = self.evaluate(self.problem, initial)
        best, selected = baseline.objective, None
        for record in options:
            values, changes = project(self.rows, roles, record, baseline)
            try:
                vector = self.encode(tuple(self.rows.values()), self.problem, values)
            except (ValueError, EvaluationConstraintError) as error:
                warnings.append(f"联合历史 {record.record_id} 不适用：{error}")
                continue
            proposal = self.evaluate(self.problem, vector)
            if improved(self.problem, baseline, best, proposal, prefits):
                best, selected = proposal.objective, (record.record_id, changes, vector)
        if selected is None:
            warnings.append("联合历史候选未改善本组目标或存在逐点退化，保留当前起点")
            return initial
        identifier, changes, vector = selected
        for key, updates in changes.items():
            if updates:
                self.rows[key] = replace(
                    self.rows[key], initials=tuple(updates.items()), history_id=identifier, history_alternatives=()
                )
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
        return archive_joint(self, outcome, run_id, assess)

    def _record(self, rows, run_id):
        return make_joint_record(self, rows, run_id)


class JointHistory:
    """One snapshot for the transaction, replacing a retried group's earlier graph."""

    def __init__(self, prepared, records, warnings, restart=None, *, archive_enabled=False):
        self.prepared = prepared
        self.records = records
        self.warnings = warnings
        self.graphs = {}
        self.archive_enabled = archive_enabled
        self.original = {}
        self.captured = []
        self.frozen = list(restart.joint_starts) if restart is not None else []

    def prepare(self, request, *, prefits, **callbacks):
        if request.resume_checkpoints is not None:
            return request
        problem = request.problem
        for key in problem.dataset_ids:
            self.original.setdefault(key, self.prepared[key])
        if self.frozen:
            request = restore_joint(request, self.frozen.pop(0), self.prepared)
        elif self.records is not None or self.archive_enabled:
            request = self._select(request, prefits, callbacks)
        if request.initial_unit_vector is not None:
            self.captured.append(capture_joint(request, self.prepared))
        return request

    def _select(self, request, prefits, callbacks):
        problem = request.problem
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
