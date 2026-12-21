from dataclasses import replace
from types import SimpleNamespace

import pytest
from tests.unit.services.test_skip_profiles import _fast_single_project, _tiny_config, _write_compact_xy

from xrr_fitter import api
from xrr_fitter.services.fit_strategy import RefinementAssessment


@pytest.mark.parametrize(
    "intent,stage,reason,expected",
    [
        ("local", "local", "needs_support", "ask"),
        ("smart", "local", "needs_support", "multistart"),
        ("smart", "multistart", "retryable", "global"),
        ("smart", "global", "retryable", "review"),
        ("smart", "local", "preview_only", "review"),
        ("smart", "local", "invalid_input", "fail"),
        ("smart", "local", "cancelled", "cancelled"),
        ("smart", "multistart", "accepted", "finish"),
    ],
)
def test_escalation_requires_a_search_reason(intent, stage, reason, expected):
    from xrr_fitter.services.fit_strategy import next_action

    assert next_action(intent, stage, reason) == expected


def test_new_defaults_are_not_explicit_or_applied_to_old_projects():
    from xrr_fitter.services.fit_strategy import effective_strategy

    old = api.new_project().fit_config
    new = replace(old, strategy_defaults="v1")
    assert effective_strategy(old, False) == effective_strategy(old, True) == "global"
    assert effective_strategy(new, False) == "local"
    assert effective_strategy(new, True) == "smart"
    assert effective_strategy(replace(new, manual_strategy="global"), False) == "global"


def test_worse_global_never_leaves_a_checkpoint_for_a_different_winner():
    from tests.unit.fit.test_local_solver import _problem

    from xrr_fitter.fit.pipeline import FitSearchRequest
    from xrr_fitter.services.fit_strategy import search_with_strategy

    request = FitSearchRequest("a", _problem(), strategy="smart")
    saved = []

    def run(request, checkpoint=None):
        if checkpoint:
            checkpoint("global")
        return SimpleNamespace(best_candidate=SimpleNamespace(objective=2.0), skipped_stages=())

    first = SimpleNamespace(best_candidate=SimpleNamespace(objective=1.0))
    result = search_with_strategy(
        request,
        run=run,
        extend=lambda *a: first,
        assess=lambda *a: RefinementAssessment("retryable", ("systematic residual",)),
        checkpoint=saved.append,
    )
    assert result is first
    assert saved == ["global", None]


def test_one_shot_local_multistart_never_assesses_or_starts_global(monkeypatch):
    from tests.unit.fit.test_local_solver import _problem

    from xrr_fitter.fit.pipeline import FitSearchRequest
    from xrr_fitter.services.fit_strategy import run_local_multistart_once

    request = FitSearchRequest("a", _problem(), strategy="global")
    local = SimpleNamespace(stage="local")
    checked = SimpleNamespace(stage="multistart")
    calls = []

    def run(stage_request, **options):
        calls.append(("run", stage_request.strategy, options))
        return local

    def extend(stage_request, result, **options):
        calls.append(("extend", stage_request.strategy, result, options))
        return checked

    from xrr_fitter.fit import pipeline

    monkeypatch.setattr(pipeline, "run_fit_search", run)
    monkeypatch.setattr(pipeline, "extend_refinement", extend)

    def cancel():
        return False

    result = run_local_multistart_once(
        request, run=pipeline.run_fit_search, extend=pipeline.extend_refinement, cancelled=cancel
    )

    assert result is checked
    assert calls == [
        ("run", "local", {"cancelled": cancel, "progress": None, "task_runner": None}),
        ("extend", "local", local, {"cancelled": cancel, "progress": None, "task_runner": None}),
    ]


def test_manual_strategy_override_runs_only_local(tmp_path):
    project = _fast_single_project(tmp_path, skip_profiles=True)
    fitted = api.fit_project(project, strategy="local")
    assert [s.stage for s in fitted.datasets[0].fit_result.stage_summaries] == ["local", "uncertainty"]
    assert project.fit_config.manual_strategy is None


@pytest.mark.parametrize("joint", [False, True])
def test_manual_worker_multistart_is_one_off(tmp_path, monkeypatch, joint):
    from queue import Queue
    from threading import Event

    from tests.unit.services.test_skip_profiles import _joint_skip_project

    from xrr_fitter.services import workers

    project = _joint_skip_project(tmp_path) if joint else _fast_single_project(tmp_path, skip_profiles=True)
    monkeypatch.setattr(workers, "_start", lambda worker, request: (worker, request))
    worker, request = api.start_fit_job(project, strategy="local", multistart_once=True)
    events = Queue()
    worker(request, events, Event())
    messages = list(events.queue)
    assert [kind for kind, _ in messages if kind != "progress"] == ["fit_result", "stopped"], messages[-2:]
    outcome = messages[-2][1].result
    assert len(outcome.datasets) == len(project.datasets), outcome.warnings
    assert outcome.updated_project.fit_config.manual_strategy == "local"
    for item in outcome.datasets:
        assert item.fit_result.execution.executed_stages[:2] == ("local", "multistart")
        assert not set("ABCDE").intersection(item.fit_result.execution.executed_stages)


@pytest.mark.parametrize("intent", [{"strategy": "global"}, {"strategy": "smart"}, {"batch_fit_mode": "auto-joint"}])
def test_manual_worker_multistart_rejects_incompatible_intent(tmp_path, intent):
    project = _fast_single_project(tmp_path, skip_profiles=True)
    with pytest.raises(ValueError, match="multistart_once"):
        api.start_fit_job(project, multistart_once=True, **intent)


def test_automatic_local_keeps_preview_for_review(tmp_path):
    path = _write_compact_xy(tmp_path / "P1 SiO2.xy")
    preset = api.MeasurementPreset(
        "lab", api.BeamSpec(kind="monochromatic", wavelength_a=1.5406), api.InstrumentSpec(footprint_mode="none")
    )
    preview = api.preview_import_batch((path,), preset, import_batch_id="strategy")
    project = api.import_dataset_batch(api.new_project(), preview).updated_project
    project = api.set_fit_config(project, _tiny_config(project.master_seed, skip_profiles=True))
    fitted = api.fit_automatically(project, strategy="local")
    dataset = fitted.updated_project.datasets[0]
    assert dataset.automation.status == api.AutomaticStatus.REVIEW
    assert dataset.last_valid_result.best_candidate.candidate_id == "local-0"
    assert dataset.checkpoint is None


def test_smart_preview_only_missing_support_stops_after_local(tmp_path, monkeypatch):
    from xrr_fitter.analysis.automatic import AutomaticQualityDecision
    from xrr_fitter.services import fitting

    project = _fast_single_project(tmp_path, skip_profiles=True)
    decision = AutomaticQualityDecision(False, True, (), ("insufficient_cluster_support", "profiles_skipped"))
    monkeypatch.setattr(fitting, "assess_automatic_quality", lambda *a: decision)
    fitted = api.fit_project(project, strategy="smart")
    result = fitted.datasets[0].fit_result
    assert [s.stage for s in result.stage_summaries] == ["local", "uncertainty"], result.warnings
    assert result.confidence != api.ConfidenceClass.TRUSTED
    (assessment,) = result.execution.decisions
    assert assessment.reasons == ("preview_only",)
    assert assessment.raw_reasons == (decision.reasons,)


@pytest.mark.parametrize(
    "reason,expected",
    [
        ("insufficient_cluster_support", ["local"]),
        ("systematic residual", ["local", "multistart"]),
    ],
)
def test_joint_smart_preview_responds_to_member_quality(tmp_path, monkeypatch, reason, expected):
    from tests.unit.services.test_skip_profiles import _joint_skip_project

    from xrr_fitter.analysis.automatic import AutomaticQualityDecision
    from xrr_fitter.services import fitting

    def assess(problem, result):
        reasons = (reason,) if len(result.candidates) == 1 else ()
        return AutomaticQualityDecision(not reasons, bool(reasons), (), reasons)

    monkeypatch.setattr(fitting, "assess_automatic_quality", assess)
    project = _joint_skip_project(tmp_path)
    events = []
    outcome = api.fit_project(project, strategy="smart", progress_callback=events.append)
    assert len(outcome.datasets) == 2, outcome.warnings
    assert sum(event.stage == "local" for event in events) == 1
    for item in outcome.datasets:
        stages = [s.stage for s in item.fit_result.stage_summaries if s.stage != "uncertainty"]
        assert stages == expected
        decisions = item.fit_result.execution.decisions
        assert decisions[0].raw_reasons == ((reason,), (reason,))
        if len(expected) > 1:
            assert decisions[1].raw_reasons == ((), ())


def test_smart_multistart_compares_distinct_starts_without_repeating_first(tmp_path, monkeypatch):
    from xrr_fitter.analysis.automatic import AutomaticQualityDecision
    from xrr_fitter.fit import direct_refinement
    from xrr_fitter.services import fitting

    project = _fast_single_project(tmp_path)
    calls = []
    original = direct_refinement.solve_local

    def capture(problem, start, **kwargs):
        calls.append(tuple(start))
        return original(problem, start, **kwargs)

    def assess(problem, result):
        if len(result.candidates) == 1:
            return AutomaticQualityDecision(False, True, (), ("insufficient_cluster_support",))
        return AutomaticQualityDecision(True, False, (), ())

    monkeypatch.setattr(direct_refinement, "solve_local", capture)
    monkeypatch.setattr(fitting, "assess_automatic_quality", assess)
    result = api.fit_project(project, strategy="smart").datasets[0].fit_result
    assert [s.stage for s in result.stage_summaries] == ["local", "multistart", "uncertainty"], result.warnings
    assert len(set(calls)) == len(calls) == len(result.candidates) == 4
    assert result.best_candidate.objective <= result.candidates[0].objective
    assert sum(s.total_nfev for s in result.stage_summaries) == sum(c.nfev for c in result.candidates)
