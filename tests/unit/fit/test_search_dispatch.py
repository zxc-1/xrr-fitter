import pytest
from tests.unit.fit.test_joint_pipeline import _fully_locked_joint_problem, _joint_problem
from tests.unit.fit.test_local_solver import _problem

from xrr_fitter.fit import joint_pipeline, pipeline
from xrr_fitter.services.parallel import OrderedTaskRunner


@pytest.mark.parametrize("factory", [_joint_problem, _fully_locked_joint_problem])
def test_local_joint_avoids_de(monkeypatch, factory):
    problem = factory()
    monkeypatch.setattr(joint_pipeline, "_solve_joint_global", lambda *a, **k: pytest.fail("unexpected DE"))
    events = []
    results = joint_pipeline.run_joint_fit(
        joint_pipeline.JointFitRequest(problem),
        strategy="local",
        progress=events.append,
        checkpoint=lambda _: pytest.fail("unexpected checkpoint"),
    )
    assert len(results) == 2
    assert [r.best_candidate.candidate_id for r in results] == ["local-0", "local-0"]
    assert results[0].stage_summaries == results[1].stage_summaries
    assert results[0].stage_summaries[0].stage == "local"
    assert results[0].best_candidate.ranking_objective == results[1].best_candidate.ranking_objective
    assert events[-1].dataset_objectives is not None


def test_global_joint_passes_the_same_runner_to_short_and_full_de(monkeypatch):
    seen = []
    original = joint_pipeline._solve_joint_global

    def capture(*args, **kwargs):
        seen.append(kwargs.get("task_runner"))
        return original(*args, **kwargs)

    monkeypatch.setattr(joint_pipeline, "_solve_joint_global", capture)
    with OrderedTaskRunner(2) as pool:
        joint_pipeline.run_joint_fit(joint_pipeline.JointFitRequest(_joint_problem()), task_runner=pool.run)
        assert seen == [pool.run] * 5


def test_global_single_passes_runner_to_stage_a_and_b(monkeypatch):
    seen = []

    def record(original):
        def capture(*args, **kwargs):
            seen.append(kwargs.get("task_runner"))
            return original(*args, **kwargs)

        return capture

    monkeypatch.setattr(pipeline, "run_stage_a", record(pipeline.run_stage_a))
    monkeypatch.setattr(pipeline, "run_stage_b", record(pipeline.run_stage_b))
    with OrderedTaskRunner(2) as pool:
        pipeline.run_fit_search(pipeline.FitSearchRequest("sample", _problem()), task_runner=pool.run)
        assert seen == [pool.run, pool.run]
