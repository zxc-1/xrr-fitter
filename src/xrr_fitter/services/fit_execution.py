"""Freeze observed work on the results that the transaction actually published."""

from dataclasses import replace
from math import isfinite

from xrr_fitter.model.fit_intent import SEARCH_STAGES, FitExecution, FitReplay
from xrr_fitter.model.provenance import _identity_sha256
from xrr_fitter.model.refinement_restart import RefinementBoundary


def _batch_intent(project, automatic):
    if choice := project.fit_config.batch_fit_mode:
        return choice
    if automatic:
        return "legacy-auto"
    return "legacy-joint" if project.batch_mode == "joint" else "independent"


def _sources(dataset):
    return tuple(sorted((s.name, s.initial_source) for s in dataset.parameter_settings if s.initial_source is not None))


def _members(project, dataset, state):
    layout = getattr(state, "joint_layout_fingerprint", "")
    if layout:
        return tuple(d for d in project.datasets if d.checkpoint and d.checkpoint.joint_layout_fingerprint == layout)
    return _report_members(project, dataset, getattr(state, "uncertainty", None))


def _report_members(project, dataset, report):
    if report is None or report.parameter_members is None:
        return (dataset,)
    keys = {item.dataset_id for item in report.member_residuals}
    return tuple(d for d in project.datasets if d.dataset_id in keys) or (dataset,)


def _optional_identity(project, evidence):
    # Preserve replay hashes for projects that predate these fields.
    if evidence.preview is not None:
        yield evidence.preview
    if evidence.history_alternatives:
        yield tuple((key, dict(values)) for key, values in evidence.history_alternatives)
    if evidence.decisions:
        yield evidence.decisions
    # Joint prefits fingerprint the exact solver config. Bind the saved opt-in
    # separately so editing it cannot silently reuse a checkpoint.
    if project.fit_config.resolution_screen is not None:
        yield ("resolution_screen", project.fit_config.resolution_screen)


def _replay_inputs(project, dataset, state, evidence):
    group = _members(project, dataset, state)
    members = tuple(d.dataset_id for d in group)
    roles = tuple(d.automation.role.value if evidence.automatic else "manual" for d in group)
    layout = getattr(state, "joint_layout_fingerprint", "")
    shared = getattr(getattr(state, "uncertainty", None), "parameter_members", None)
    sharing = _identity_sha256((project.sharing_rules, project.constraint_rules, layout, shared))
    ids = tuple(c.candidate_id for c in state.candidates)
    inputs = tuple((d.dataset_id, d.parameter_settings, d.automation.import_batch_id) for d in group)
    return members, roles, layout, sharing, ids, inputs


def _replay_owner(project, dataset, state, evidence, seed):
    members, roles, layout, sharing, ids, inputs = _replay_inputs(project, dataset, state, evidence)
    prefit = _prefit_identity(dataset, evidence, layout)
    owner = _identity_sha256(
        (
            dataset.dataset_id,
            inputs,
            project.master_seed,
            seed,
            sharing,
            roles,
            ids,
            evidence.strategy,
            evidence.batch_fit_mode,
            evidence.automatic,
            evidence.executed_stages,
            dict(evidence.declared_sources),
            evidence.history_id,
            dict(evidence.history_initials),
            getattr(state, "stage", None),
            state.child_seeds,
            prefit,
            *_optional_identity(project, evidence),
        )
    )
    return members, roles, ids, sharing, owner


def _prefit_identity(dataset, evidence, layout):
    if not (layout and evidence.automatic and dataset.last_valid_result is not None):
        return None
    result = dataset.last_valid_result
    best = result.best_candidate
    return None if best is None else (result.region_weights, best.candidate_id, best.parameters, best.objective)


def _replay(project, dataset, state, evidence, seed):
    members, roles, ids, sharing, owner = _replay_owner(project, dataset, state, evidence, seed)
    return FitReplay(seed, members, roles, ids, sharing, owner)


def _checkpoint_stages(checkpoint, stages):
    earlier = tuple(stage for stage in stages if stage in ("local", "multistart"))
    return (*earlier, *(s.stage for s in checkpoint.stage_summaries if s.stage in SEARCH_STAGES))


class ExecutionLog:
    def __init__(self, project, automatic, progress, observed=None):
        self.strategy = project.fit_config.effective_strategy(automatic)
        self.batch = _batch_intent(project, automatic)
        self.automatic = automatic
        self.progress = progress
        self.stages = {}
        self.decisions = {}
        self.completed = []
        self.work = {}
        self.starts = {}
        self.seeds = {}
        self.observed = observed
        self.resumed = {}
        for dataset in project.datasets:
            if dataset.checkpoint is not None:
                self._resume(project, dataset)

    def _resume(self, project, dataset):
        checkpoint = dataset.checkpoint
        value = checkpoint.execution
        if value is None or value.replay is None:
            raise ValueError("checkpoint execution evidence is missing")
        if (value.automatic, value.strategy, value.batch_fit_mode) != (self.automatic, self.strategy, self.batch):
            raise ValueError("checkpoint execution does not match this entry point")
        if value.preview is not None and value.preview != project.fit_config.skip_profiles:
            raise ValueError("checkpoint execution preview setting changed")
        if value.replay != _replay(project, dataset, checkpoint, value, value.replay.seed):
            raise ValueError("checkpoint execution owner, members or initial values changed")
        self.resumed[dataset.dataset_id] = value
        self.stages[dataset.dataset_id] = dict.fromkeys(value.executed_stages)
        self.decisions[dataset.dataset_id] = list(value.decisions)

    def __call__(self, event):
        if self.progress is not None:
            self.progress(event)
        if event.decision is not None:
            for owner in event.decision.members:
                self.decisions.setdefault(owner, []).append(event.decision)
        if event.completed and event.stage in SEARCH_STAGES:
            self._boundary(event)
            owners = {name for name, _ in event.dataset_objectives or ()}
            if event.dataset_id is not None:
                owners.add(event.dataset_id)
            for owner in owners:
                self.stages.setdefault(owner, {})[event.stage] = None

    def _boundary(self, event):
        if event.stage not in ("local", "multistart") or event.nfev is None:
            return
        members = (
            (event.dataset_id,) if event.dataset_id is not None else tuple(k for k, _ in event.dataset_objectives or ())
        )
        key = members, event.stage
        self.work[key] = self.work.get(key, 0) + event.nfev
        if members and event.completed == event.total:
            objective = event.best_objective if isfinite(event.best_objective) else None
            self.completed.append(RefinementBoundary(members, event.stage, self.work.pop(key), objective))

    def record_start(self, prepared):
        key = prepared.dataset_id
        self.seeds[key] = prepared.problem.config.master_seed
        if frozen := self.resumed.get(key):
            self.starts[key] = (
                frozen.declared_sources,
                frozen.history_id,
                frozen.history_initials,
                frozen.history_alternatives,
            )
        else:
            self.starts[key] = (
                _sources(prepared.updated_dataset),
                prepared.history_id,
                prepared.initials,
                prepared.history_alternatives,
            )

    def _evidence(self, project, dataset, state):
        key = dataset.dataset_id
        if self.observed and key in self.observed:
            self.record_start(self.observed[key])
        sources, history_id, initials, alternatives = self.starts[key]
        stages = tuple(self.stages.get(key, ()))
        if state is dataset.checkpoint:
            stages = _checkpoint_stages(state, stages)
        value = FitExecution(
            strategy=self.strategy,
            batch_fit_mode=self.batch,
            automatic=self.automatic,
            executed_stages=stages,
            declared_sources=sources,
            history_id=history_id,
            history_initials=initials,
            preview=project.fit_config.skip_profiles,
            history_alternatives=alternatives if self.strategy == "smart" and "multistart" in stages else (),
            decisions=tuple(self.decisions.get(key, ())),
        )
        return replace(value, replay=_replay(project, dataset, state, value, self.seeds[key]))

    def freeze(self, project):
        datasets = []
        for dataset in project.datasets:
            checkpoint = dataset.checkpoint
            if checkpoint is not None and dataset.dataset_id in self.starts:
                value = self._evidence(project, dataset, checkpoint)
                dataset = replace(dataset, checkpoint=replace(checkpoint, execution=value))
            datasets.append(dataset)
        return replace(project, datasets=tuple(datasets))

    def attach(self, result):
        project = self.freeze(result.updated_project)
        datasets = {d.dataset_id: d for d in project.datasets}
        rows = []
        for row in result.datasets:
            key = row.dataset_id
            dataset = datasets[key]
            if key in self.starts and dataset.last_valid_result is row.fit_result:
                fitted = replace(row.fit_result, execution=self._evidence(project, dataset, row.fit_result))
                datasets[key] = replace(dataset, last_valid_result=fitted)
                row = replace(row, fit_result=fitted)
            rows.append(row)
        return replace(
            result, datasets=tuple(rows), updated_project=replace(project, datasets=tuple(datasets.values()))
        )
