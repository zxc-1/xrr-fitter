"""Run both nested dataset allocations at capacity, including uneven splits."""

from __future__ import annotations

from dataclasses import replace
from threading import Barrier, current_thread

import pytest
from tests.support.model_cases import final_fit_result, fit_result
from tests.unit.services.test_independent_batch import _fit_independently, _project

from xrr_fitter.fit.population_map import population_objective
from xrr_fitter.fit.tasking import run_local_tasks
from xrr_fitter.services import fitting


@pytest.mark.parametrize("workers,allocation", [(1, (1, 1)), (2, (1, 1)), (3, (2, 1)), (4, (2, 2)), (8, (4, 4))])
def test_two_datasets_reuse_their_share_of_one_job_for_de_and_local_starts(monkeypatch, tmp_path, workers, allocation):
    project = _project(tmp_path)
    project = replace(project, fit_config=replace(project.fit_config, local_workers=workers, skip_profiles=True))
    gate = Barrier(workers, timeout=5)
    pools, scores, starts = {}, {}, {}
    completed = final_fit_result()

    def identify(index, threads):
        threads.add(current_thread())
        gate.wait()
        return float(index)

    def search(request, *, task_runner, **_options):
        key = request.dataset_id
        pools[key] = task_runner.__self__
        scores[key], starts[key] = set(), set()
        count = pools[key].max_workers
        objective, mapper = population_objective(
            lambda row: identify(row[0], scores[key]), lambda *_: None, lambda: None, task_runner
        )
        rows = [[i] for i in range(count)]
        values = list(map(objective, rows)) if mapper == 1 else mapper(objective, rows)
        local = run_local_tasks(range(count), lambda i, *_: identify(i, starts[key]), task_runner, None, None)
        assert values == list(local) == list(range(count))
        return fit_result()

    def analyze(key, *, task_runner, **_options):
        assert task_runner.__self__ is pools[key]
        return completed

    monkeypatch.setattr(fitting, "_run_single_search", search)
    monkeypatch.setattr(fitting, "AnalysisRequest", lambda key, *_args, **_options: key)
    monkeypatch.setattr(fitting, "run_analysis", analyze)
    result = _fit_independently(project, fitting.prepare_dataset_fit, fitting.fit_prepared_dataset)
    assert all(dataset.last_valid_result is completed for dataset in result.updated_project.datasets), result.datasets
    assert tuple(pools[key].max_workers for key in ("zeta", "alpha")) == allocation
    assert scores == starts
    threads = set.union(*scores.values())
    assert len(threads) == workers
    assert not any(thread.is_alive() for thread in threads - {current_thread()})


def test_oversized_dataset_allocation_is_rejected_before_search(tmp_path):
    project = _project(tmp_path)
    prepared = fitting.prepare_dataset_fit(project, "alpha", 123)
    with pytest.raises(ValueError, match="configured worker budget"):
        fitting.fit_prepared_dataset(prepared, local_workers=project.fit_config.local_workers + 1)
