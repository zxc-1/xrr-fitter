from dataclasses import replace
from types import SimpleNamespace

import pytest
from tests.support.model_cases import project
from tests.unit.services.test_automatic_batch import RecordingAutomaticFits, _automatic_dataset, _preset

from xrr_fitter import api
from xrr_fitter.services import batch, batch_routing, workers


def _batch():
    members = tuple(_automatic_dataset(f"point-{i}", ("Zr",)) for i in range(12))
    return replace(project(*members), measurement_preset=_preset())


def test_independent_automatic_transaction_never_calls_joint(monkeypatch):
    value = _batch()
    value = replace(value, fit_config=replace(value.fit_config, batch_fit_mode="independent"))
    records = tuple(
        SimpleNamespace(dataset_id=d.dataset_id, status=SimpleNamespace(value="ok")) for d in value.datasets
    )
    monkeypatch.setattr(batch, "inspect_sources", lambda _: SimpleNamespace(valid=True, issues=(), datasets=records))
    calls = RecordingAutomaticFits()
    result = batch.fit_automatic_transaction(
        value,
        None,
        None,
        calls.checkpoint,
        None,
        seed_branches=calls.seeds,
        prepare_dataset=calls.prepare,
        fit_dataset=calls.fit_dataset,
        fit_joint=calls.fit_joint,
    )
    assert calls.joint_groups == []
    assert tuple(d.dataset_id for d in result.datasets) == tuple(d.dataset_id for d in value.datasets)
    states = [d.automation for d in result.updated_project.datasets]
    assert len({s.fit_group_id for s in states}) == 12
    assert all(s.role is api.AutomaticRole.SINGLE for s in states)


def test_route_freezes_automatic_override_separately_from_manual_intent(monkeypatch):
    value = _batch()
    config = replace(value.fit_config, batch_fit_mode="independent", manual_strategy="local")
    value = replace(value, fit_config=config)
    monkeypatch.setattr(workers, "_start", lambda target, request: request)
    job = api.start_fit_job(value, batch_fit_mode="auto-joint", strategy="global")
    assert isinstance(job, workers._AutomaticFitJobRequest)
    assert job.project.batch_mode == "independent"
    assert job.project.fit_config.batch_fit_mode == "auto-joint"
    assert job.project.fit_config.manual_strategy == "local"
    assert job.project.fit_config.automatic_strategy == "global"
    assert value.fit_config == config


def test_custom_joint_requires_explicit_rules_and_manual_entry():
    with pytest.raises(ValueError, match="sharing"):
        batch_routing.resolve_fit(_batch(), batch_fit_mode="custom-joint")
    with pytest.raises(ValueError, match="--auto"):
        batch_routing.resolve_fit(_batch(), automatic=True, batch_fit_mode="custom-joint")


def test_custom_joint_requires_a_rule_that_links_distinct_datasets():
    local = api.SharingRule(
        "local",
        (api.ParameterReference("point-0", "a"), api.ParameterReference("point-0", "b")),
    )
    value = replace(_batch(), sharing_rules=(local,))
    with pytest.raises(ValueError, match="sharing"):
        batch_routing.resolve_fit(value, batch_fit_mode="custom-joint")


def test_old_independent_does_not_override_legacy_automatic_grouping():
    value = _batch()
    original, automatic = batch_routing.resolve_fit(value, automatic=True)
    assert automatic and original is value
    _, routes, _ = batch._automatic_routes(original, tuple(range(12)))
    assert {size for _, size in routes.values()} == {12}
