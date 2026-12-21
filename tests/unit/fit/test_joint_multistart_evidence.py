"""Joint members keep the same unresolved ensemble after a full search."""

from dataclasses import replace

import pytest
from tests.unit.services.test_smart_multistart_evidence import (
    SINGLE_THICKNESS,
    THICK,
    THIN,
    _crossing_angles,
    _problem,
    _project,
)

import xrr_fitter.api as api
from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit import joint_refinement
from xrr_fitter.fit.joint_pipeline import JointFitRequest, joint_refinements, run_joint_fit
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.stage_comparison import joint_scores
from xrr_fitter.services import fitting


@pytest.fixture
def competing(tmp_path, monkeypatch):
    donor = _project(tmp_path / "source", THICK, 70.0).datasets[0]
    angles = _crossing_angles(donor)
    problem = _problem(_project(tmp_path / "target", THICK, 88.0, angles=angles, seed=3105))
    problem = replace(problem, config=replace(problem.config, manual_strategy="smart"))
    names = ("left", "right")
    refs = tuple(api.ParameterReference(name, SINGLE_THICKNESS) for name in names)
    joint = compile_joint_problem(names, (problem, problem), (api.SharingRule("shared", refs),))
    # Supply the other physical start deterministically, keeping the optimizer,
    # joint scatter, cost evaluation and both member assessments intact.
    other = encode_physical_vector(problem, {SINGLE_THICKNESS: THIN})
    monkeypatch.setattr(joint_refinement, "bounded_perturbations", lambda *_a, **_kw: (other,))
    return JointFitRequest(joint)


def test_joint_retains_the_whole_ambiguous_group_when_global_only_wins_by_roundoff(competing):
    saved = []
    result = fitting._run_joint_search(competing, checkpoint=saved.append)
    assert all(row.stage_summaries[-1].stage == "multistart" for row in result)
    assert len({row.best_candidate.candidate_id for row in result}) == 1
    assert saved[-1] == (None, None)
    assessments = fitting._assess_joint_refinement(competing.problem, result, cancelled=None)
    assert all("distinct_equivalent_clusters" in item.raw_reasons for item in assessments)


@pytest.mark.parametrize("factor, retain", [(0.5, True), (10.0, False)])
def test_joint_rechecks_the_competing_basin_after_only_second_weights_change(competing, monkeypatch, factor, retain):
    _, first = joint_refinements(competing)
    deep = run_joint_fit(competing)
    left, right = competing.problem.problems
    altered = replace(right, weights=right.weights * factor)
    current = replace(competing.problem, problems=(left, altered))
    earlier, _ = joint_scores(current, first, deep)
    monkeypatch.setattr(fitting, "joint_refinements", lambda *_a, **_kw: (first,))
    monkeypatch.setattr(fitting, "_run_global_joint", lambda *_a, **_kw: deep)
    monkeypatch.setattr(fitting, "joint_scores", lambda *_a: (earlier, earlier - 1e-8))
    result = fitting._run_joint_search(replace(competing, problem=current))
    assert result is (first if retain else deep)
