"""Freeze observed work on the results that the transaction actually published."""

from dataclasses import replace

from xrr_fitter.model.fit_intent import SEARCH_STAGES, FitExecution


def _batch_intent(project, automatic):
    if choice := project.fit_config.batch_fit_mode:
        return choice
    if automatic:
        return "legacy-auto"
    return "legacy-joint" if project.batch_mode == "joint" else "independent"


class ExecutionLog:
    def __init__(self, project, automatic, progress):
        self.strategy = project.fit_config.effective_strategy(automatic)
        self.batch = _batch_intent(project, automatic)
        self.automatic = automatic
        self.progress = progress
        self.stages = {}
        self.starts = {}

    def __call__(self, event):
        if self.progress is not None:
            self.progress(event)
        if event.completed and event.stage in SEARCH_STAGES:
            owners = {name for name, _ in event.dataset_objectives or ()}
            if event.dataset_id is not None:
                owners.add(event.dataset_id)
            for owner in owners:
                self.stages.setdefault(owner, {})[event.stage] = None

    def record_start(self, prepared):
        sources = tuple(
            (s.name, s.initial_source)
            for s in prepared.updated_dataset.parameter_settings
            if s.initial_source is not None
        )
        self.starts[prepared.dataset_id] = sources, prepared.history_id, prepared.initials

    def _evidence(self, key):
        sources, history_id, initials = self.starts[key]
        return FitExecution(
            strategy=self.strategy,
            batch_fit_mode=self.batch,
            automatic=self.automatic,
            executed_stages=tuple(self.stages.get(key, ())),
            declared_sources=sources,
            history_id=history_id,
            history_initials=initials,
        )

    def attach(self, result):
        project = result.updated_project
        datasets = {d.dataset_id: d for d in project.datasets}
        rows = []
        for row in result.datasets:
            key = row.dataset_id
            dataset = datasets[key]
            if key in self.starts and dataset.last_valid_result is row.fit_result:
                fitted = replace(row.fit_result, execution=self._evidence(key))
                datasets[key] = replace(dataset, last_valid_result=fitted)
                row = replace(row, fit_result=fitted)
            rows.append(row)
        return replace(
            result, datasets=tuple(rows), updated_project=replace(project, datasets=tuple(datasets.values()))
        )
