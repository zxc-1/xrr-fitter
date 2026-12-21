"""Compare completed searches without merging their ownership graphs."""

from dataclasses import replace

import pytest
from tests.unit.fit.test_joint_problem import _compile
from tests.unit.fit.test_local_solver import _problem

from xrr_fitter.fit.joint_candidates import joint_candidate_vectors
from xrr_fitter.fit.joint_evaluation import evaluate_joint_vector
from xrr_fitter.fit.joint_pipeline import JointFitRequest, run_joint_fit
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.pipeline import FitSearchRequest, run_fit_search
from xrr_fitter.services import fitting
from xrr_fitter.services.fit_strategy import RefinementAssessment

RETRY = RefinementAssessment("retryable", ("systematic residual",))


def _local(problem):
    return run_fit_search(FitSearchRequest("sample", problem, strategy="local"))


@pytest.mark.parametrize("joint", [False, True])
def test_smart_skip_retains_incomplete_global_checkpoint(monkeypatch, joint):
    from tests.unit.fit.test_resume import _problem as resumable
    from tests.unit.fit.test_stage_skip import _joint_problem, _SkipAfterCheckpoint

    probe = _SkipAfterCheckpoint(("E",), joint=joint)
    options = {"cancelled": probe, "checkpoint": probe.checkpoints.append}
    if joint:
        problem = _joint_problem()
        members = tuple(replace(p, config=replace(p.config, manual_strategy="smart")) for p in problem.problems)
        monkeypatch.setattr(fitting, "_assess_joint_refinement", lambda *_a, **_kw: (RETRY,) * 2)
        monkeypatch.setattr(fitting, "joint_scores", lambda *_a: (0.0, 1.0))
        searches = fitting._run_joint_search(JointFitRequest(replace(problem, problems=members)), **options)
        checkpoints = probe.checkpoints[-1]
    else:
        monkeypatch.setattr(fitting, "_assess_refinement", lambda *_a, **_kw: RETRY)
        monkeypatch.setattr(fitting, "single_scores", lambda *_a: (0.0, 1.0))
        request = FitSearchRequest("sample", resumable(seed=811), strategy="smart")
        searches = (fitting._run_single_search(request, **options),)
        checkpoints = (probe.checkpoints[-1],)
    assert probe.skipped == ["E"]
    for search, checkpoint in zip(searches, checkpoints, strict=True):
        assert search.skipped_stages == ("E",)
        assert checkpoint.skipped_stages == search.skipped_stages


def _joint_score(problem, group):
    rows = tuple((member.best_candidate,) for member in group)
    (vector,) = joint_candidate_vectors(problem, rows, (rows[0][0].candidate_id,))
    assert vector.size > rows[0][0].unit_vector.size
    return evaluate_joint_vector(problem, vector, fit_only=True).objective


def test_smart_selects_by_current_objective_when_previous_scores_rank_backwards(monkeypatch):
    problem = _problem()
    first = _local(problem)
    later = _local(replace(problem, weights=problem.weights * 0.01))
    assert later.best_candidate.objective < first.best_candidate.objective
    assert (
        evaluate_vector(problem, later.best_candidate.unit_vector, fit_only=True).objective
        > first.best_candidate.objective
    )
    monkeypatch.setattr(fitting, "_assess_refinement", lambda *_args, **_kwargs: RETRY)
    monkeypatch.setattr(fitting, "extend_refinement", lambda *_args, **_kwargs: first)
    monkeypatch.setattr(fitting, "run_fit_search", lambda req, **_kw: first if req.strategy == "local" else later)
    saved = []
    result = fitting._run_single_search(FitSearchRequest("sample", problem, strategy="smart"), checkpoint=saved.append)
    assert result is first
    assert saved == [None]


def test_joint_comparison_rebuilds_global_vector_when_only_second_member_changed(monkeypatch):
    joint = _compile()
    members = tuple(replace(p, config=replace(p.config, manual_strategy="smart")) for p in joint.problems)
    joint = replace(joint, problems=members)
    request = JointFitRequest(joint)
    altered = replace(joint, problems=(members[0], replace(members[1], weights=members[1].weights * 0.01)))
    first = run_joint_fit(request, strategy="multistart")
    later = run_joint_fit(JointFitRequest(altered), strategy="local")
    assert first[0].best_candidate.ranking_objective > later[0].best_candidate.ranking_objective
    expected = first if _joint_score(joint, first) <= _joint_score(joint, later) else later
    monkeypatch.setattr(fitting, "joint_refinements", lambda *a, **kw: (first,))
    monkeypatch.setattr(fitting, "_run_global_joint", lambda *a, **kw: later)
    monkeypatch.setattr(fitting, "_assess_joint_refinement", lambda *a, **kw: (RETRY,) * 2)
    assert fitting._run_joint_search(request) is expected


def test_common_weights_reuse_joint_ranking_and_single_scores_without_forward_calls(monkeypatch):
    from xrr_fitter.fit import stage_comparison

    problem = _problem()
    joint = _compile()
    single = _local(problem)
    group = run_joint_fit(JointFitRequest(joint), strategy="local")
    monkeypatch.setattr(stage_comparison, "evaluate_vector", lambda *_a, **_kw: pytest.fail("same weights"))
    monkeypatch.setattr(stage_comparison, "evaluate_joint_vector", lambda *_a, **_kw: pytest.fail("same weights"))
    assert stage_comparison.single_scores(problem, single, single) == (single.best_candidate.objective,) * 2
    assert group[0].best_candidate.ranking_objective != group[0].best_candidate.objective
    assert stage_comparison.joint_scores(joint, group, group) == (group[0].best_candidate.ranking_objective,) * 2


def test_changed_joint_weights_apply_to_both_scores_and_leave_original_graph_intact():
    from xrr_fitter.fit.stage_comparison import joint_scores

    problem = _compile()
    left, right = problem.problems
    changed = replace(problem, problems=(left, replace(right, weights=right.weights * 5.0)))
    local = run_joint_fit(JointFitRequest(problem), strategy="local")
    other = run_joint_fit(JointFitRequest(changed), strategy="multistart")
    assert joint_scores(problem, local, other) == (_joint_score(problem, local), _joint_score(problem, other))
    assert joint_scores(changed, local, other) == (_joint_score(changed, local), _joint_score(changed, other))
