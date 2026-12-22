"""Each global launch keeps the best exact curve when coarse leaders change."""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.fit.test_global_solver import _problem
from tests.unit.fit.test_resolution_screen_search import _enabled

from xrr_fitter.fit import stages
from xrr_fitter.fit.candidates import CandidateStart
from xrr_fitter.fit.objective import evaluate_vector


def test_stage_a_keeps_the_best_exact_preview_when_screen_leaders_change(monkeypatch):
    from tests.unit.fit.test_stage_search import _candidate

    problem = _enabled(_problem())
    rows = [_candidate(problem, f"A-{i}", np.array([u])) for i, u in enumerate((0.1, 0.8))]
    rows.sort(key=lambda r: r.objective)
    assert rows[0].objective < rows[1].objective

    def score(problem, start, index):
        return replace(rows[index], objective=2.0 - index, stop_reason="grid-gh-v1")

    monkeypatch.setattr(stages, "_stage_a_candidate", score)
    progress = []
    pool = (CandidateStart((), "a"), CandidateStart((), "b"))
    stages._evaluate_stage_a_pool(problem, "curve", pool, progress.append, None)
    assert [p.best_objective for p in progress] == [rows[0].objective] * 2
    np.testing.assert_array_equal(progress[0].preview_model_normalized, progress[1].preview_model_normalized)


@pytest.mark.parametrize("stage", ["B", "E"])
def test_one_de_launch_publishes_its_best_exact_preview(monkeypatch, stage):
    from tests.unit.fit.test_stage_search import _candidate

    from xrr_fitter.fit.local_search import SearchCancelled

    p = _enabled(_problem())
    start = CandidateStart((), "declared-baseline")
    parent = _candidate(p, "D-0", np.array([0.5]))
    progress = []

    def solve(problem, initial, **kwargs):
        publish = kwargs["generation_callback"]
        units = [np.full_like(initial, u) for u in (0.1, 0.8)]
        units.sort(key=lambda unit: evaluate_vector(problem, unit).objective)
        for i, unit in enumerate(units):
            publish(unit, 0.2 - 0.1 * i, i + 1, (i + 1) * 32)
        raise SearchCancelled("end of preview")

    monkeypatch.setattr(stages, "solve_global", solve)
    with pytest.raises(SearchCancelled, match="end of preview"):
        if stage == "B":
            stages._stage_b_candidate(p, start, 0, 10, None, progress.append)
        else:
            stages._stage_e_seed(p, stages._stage_e_setup(p, (parent,)), 0, 10, None, None, None, progress.append)
    assert [x.iteration for x in progress] == [1, 2]
    assert progress[0].best_objective == progress[1].best_objective
    np.testing.assert_array_equal(progress[0].preview_model_normalized, progress[1].preview_model_normalized)
