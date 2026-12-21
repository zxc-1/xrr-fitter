from dataclasses import replace

import pytest
from tests.unit.services.test_history_execution import SINGLE_THICKNESS, _project
from tests.unit.services.test_joint_recipe_execution import _custom
from tests.unit.services.test_joint_recipe_execution import _project as joint_project

import xrr_fitter.api as api
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.io.project_codec import project_from_dict, project_to_dict
from xrr_fitter.services import fitting
from xrr_fitter.services.fit_strategy import RefinementAssessment


@pytest.fixture
def snapshot(tmp_path, monkeypatch):
    root = tmp_path / "records"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(root))
    api.fit_project(_project(tmp_path / "seed"), strategy="smart", history_read=False)
    (record,) = HistoryStore(root).read()
    project = _project(tmp_path / "target", shift=True)
    checkpoints = []
    assessment = RefinementAssessment("retryable", ("systematic residual", "parameter boundary hit"))
    monkeypatch.setattr(fitting, "_assess_refinement", lambda *args, **kwargs: assessment)
    api.fit_project(project, strategy="smart", checkpoint_callback=checkpoints.append, history_write=False)
    task = next(item for item in checkpoints if item.datasets[0].checkpoint is not None)
    path = tmp_path / "stopped.xrrproj.json"
    api.save_project(task, path)
    assert HistoryStore(root).delete(record.record_id, confirmed=True)
    monkeypatch.setattr(HistoryStore, "read", lambda *args, **kwargs: pytest.fail("resume queried history"))
    return api.load_project(path), record


def _check_start(checkpoint, record):
    evidence = checkpoint.execution
    assert evidence.history_id == record.record_id
    assert dict(evidence.history_initials) == {SINGLE_THICKNESS: record.parameters[SINGLE_THICKNESS]}
    assert evidence.replay.candidate_ids == tuple(row.candidate_id for row in checkpoint.candidates)
    assert evidence.executed_stages[-1] == checkpoint.stage


def test_resume_owns_the_start_even_after_history_is_deleted(snapshot):
    task, record = snapshot
    _check_start(task.datasets[0].checkpoint, record)
    result = api.fit_project(task)
    fitted = result.datasets[0].fit_result
    assert fitted.execution.history_id == record.record_id
    assert fitted.execution.executed_stages[:2] == ("local", "multistart")
    assert fitted.execution.executed_stages[-1] == "E"
    assert result.updated_project.datasets[0].checkpoint.execution.history_id == record.record_id


def test_smart_resume_preserves_each_assessment_and_its_own_optimizer_work(snapshot):
    task, _ = snapshot
    dataset = task.datasets[0]
    decisions = dataset.checkpoint.execution.decisions
    assert [(d.stage, d.action) for d in decisions] == [("local", "multistart"), ("multistart", "global")]
    assert [len(d.search_evidence) for d in decisions] == [1, 3]
    for decision in decisions:
        assert decision.members == (dataset.dataset_id,)
        assert decision.reasons == ("retryable",)
        assert decision.raw_reasons == (("systematic residual", "parameter boundary hit"),)
        assert decision.remaining_nfev == sum(
            a.max_nfev - a.nfev for e in decision.search_evidence for a in e.budget_allocations
        )
    assert api.fit_project(task).datasets[0].fit_result.execution.decisions == decisions


def test_resume_refuses_an_edited_upgrade_reason(snapshot):
    task, _ = snapshot
    payload = project_to_dict(task)
    execution = payload["datasets"][0]["checkpoint"]["execution"]
    execution["decisions"][0]["reasons"] = ["needs_support"]
    with pytest.raises(ValueError, match="checkpoint execution"):
        api.fit_project(project_from_dict(payload))


@pytest.mark.parametrize(
    "field,value",
    [
        ("remaining_nfev", False),
        ("action", "finish"),
        ("members", []),
        ("raw_reasons", []),
        ("raw_reasons", ["invalid"]),
        ("raw_reasons", [[""]]),
    ],
)
def test_decision_readback_checks_members_action_and_budget(snapshot, field, value):
    payload = project_to_dict(snapshot[0])
    row = payload["datasets"][0]["checkpoint"]["execution"]["decisions"][0]
    row[field] = value
    with pytest.raises(ValueError):
        project_from_dict(payload)


def test_blocking_reason_does_not_hide_unknown_member_reason():
    from xrr_fitter.model.search import RefinementDecision

    with pytest.raises(ValueError, match="unclassified"):
        RefinementDecision("local", ("a", "b"), ("budget_exhausted", "unknown"), (), ((), ()))


def test_joint_smart_budget_stop_binds_all_reasons_and_counts_one_group(tmp_path, monkeypatch):
    project = _custom(joint_project(tmp_path / "joint"))
    reasons = iter(
        (
            (
                RefinementAssessment("needs_support", ("insufficient_cluster_support",)),
                RefinementAssessment("accepted", ()),
            ),
            (
                RefinementAssessment("retryable", ("systematic residual",)),
                RefinementAssessment("budget_exhausted", ("optimizer evaluation budget exhausted",)),
            ),
        )
    )
    monkeypatch.setattr(fitting, "_assess_joint_refinement", lambda *a, **kw: next(reasons))
    run = api.fit_project(
        project, strategy="smart", batch_fit_mode="custom-joint", history_read=False, history_write=False
    )
    left, right = run.datasets
    decisions = left.fit_result.execution.decisions
    assert decisions == right.fit_result.execution.decisions
    assert decisions[0].raw_reasons == (("insufficient_cluster_support",), ())
    assert [(d.reasons, d.action) for d in decisions] == [
        (("needs_support", "accepted"), "multistart"),
        (("retryable", "budget_exhausted"), "review"),
    ]
    for d, stage in zip(decisions, left.fit_result.stage_summaries[:2], strict=True):
        assert d.members == (left.dataset_id, right.dataset_id)
        assert d.search_evidence == stage.search_evidence
        assert d.optimizer_nfev == stage.total_nfev
    saved = project_from_dict(project_to_dict(run.updated_project))
    assert saved.datasets[0].last_valid_result.execution.decisions == decisions


def _objectives(run):
    return [d.fit_result.best_candidate.objective for d in run.datasets]


def test_resume_refuses_relabelled_preview(snapshot):
    task, _ = snapshot
    payload = project_to_dict(task)
    evidence = payload["datasets"][0]["checkpoint"]["execution"]
    assert evidence["preview"] is False
    evidence["preview"] = True
    with pytest.raises(ValueError, match="checkpoint execution"):
        api.fit_project(project_from_dict(payload))


@pytest.mark.parametrize("cause", ["local_only", "same_vector", "bad_id", "same_id"])
def test_history_cross_checks_require_distinct_smart_multistart_evidence(cause):
    from xrr_fitter.model.fit_intent import FitExecution

    initial = (("t", 42.0),)
    alternate = initial if cause == "same_vector" else (("t", 43.0),)
    key = {"bad_id": "bogus", "same_id": "a" * 32}.get(cause, "b" * 32)
    stages = ("local",) if cause == "local_only" else ("local", "multistart")
    with pytest.raises(ValueError, match="history"):
        FitExecution(
            "smart",
            "independent",
            False,
            stages,
            (("t", "default"),),
            "a" * 32,
            initial,
            history_alternatives=((key, alternate),),
        )


@pytest.mark.parametrize("cause", ["missing", "history", "source", "version", "extra_start"])
def test_resume_refuses_damaged_start_or_wrong_owner(snapshot, cause):
    task, _ = snapshot
    value = project_to_dict(task)
    dataset = value["datasets"][0]
    checkpoint = dataset["checkpoint"]
    if cause == "missing":
        checkpoint.pop("execution", None)
    elif cause == "history":
        checkpoint["execution"]["history_initials"][SINGLE_THICKNESS] += 1
    elif cause == "version":
        checkpoint["execution"]["version"] = 99
    elif cause == "extra_start":
        checkpoint["execution"]["history_alternatives"] = [
            {"history_id": "a" * 32, "initials": {SINGLE_THICKNESS: 72.0}}
        ]
    else:
        next(s for s in dataset["parameter_settings"] if s["name"] == SINGLE_THICKNESS)["initial_source"] = "user"
    with pytest.raises(ValueError, match="checkpoint|execution"):
        api.fit_project(project_from_dict(value))


def test_joint_resume_binds_all_members_in_original_order(tmp_path, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "records"))
    project = _custom(joint_project(tmp_path / "joint"))
    checkpoints = []
    run = api.fit_project(
        project, strategy="global", batch_fit_mode="custom-joint", checkpoint_callback=checkpoints.append
    )
    task = checkpoints[-1]
    left, right = task.datasets
    replay = left.checkpoint.execution.replay
    assert replay.members == (left.dataset_id, right.dataset_id)
    assert replay.sharing_sha256 == right.checkpoint.execution.replay.sharing_sha256
    resumed = api.fit_project(task)
    assert _objectives(resumed) == _objectives(run)
    with pytest.raises(ValueError, match="checkpoint"):
        api.fit_project(replace(task, datasets=(right, left)))
    with pytest.raises(ValueError, match="checkpoint"):
        api.fit_project(replace(task, datasets=(left, replace(right, checkpoint=None))))


def test_auto_joint_reuses_published_prefits_and_resumes_the_joint_prefix(tmp_path, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "records"))
    checkpoints = []
    run = api.fit_project(
        joint_project(tmp_path / "group"),
        strategy="global",
        batch_fit_mode="auto-joint",
        checkpoint_callback=checkpoints.append,
    )
    task = next(
        p for p in checkpoints if all(d.checkpoint and d.checkpoint.joint_layout_fingerprint for d in p.datasets)
    )
    path = tmp_path / "joint.xrrproj.json"
    api.save_project(task, path)
    monkeypatch.setattr(fitting, "_run_single_search", lambda *a, **k: pytest.fail("repeated prefit"))
    monkeypatch.setattr(fitting, "consensus_joint_vector", lambda *a, **k: pytest.fail("reselected joint start"))
    resumed = api.fit_project(api.load_project(path))
    assert _objectives(resumed) == _objectives(run)
