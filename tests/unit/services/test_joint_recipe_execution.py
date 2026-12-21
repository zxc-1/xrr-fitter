import json
from dataclasses import replace

import numpy as np
import pytest
from tests.integration.test_joint_fit_workflow import _automatic_joint_project

import xrr_fitter.api as api
from xrr_fitter.evaluation import values_by_name
from xrr_fitter.fit import joint_refinement
from xrr_fitter.fit.joint_sharing import scatter_joint_vector
from xrr_fitter.io.fit_history import HistoryStore
from xrr_fitter.io.xy import xy_bytes
from xrr_fitter.services.fit_history import qualified

DENSITY = "component.0.density_scale"


def _project(root, *, shift=False, source="default", initial=0.94):
    root.mkdir()
    project = _automatic_joint_project(root)
    path = root / "automatic-joint.xy"
    if shift:
        angles, intensity = np.loadtxt(path, unpack=True)
        intensity[-1] *= 1.001
        path.write_bytes(xy_bytes(angles, intensity))
    datasets = []
    for d in project.datasets:
        settings = tuple(
            replace(s, initial_source=source, initial=initial) if s.name == DENSITY else s for s in d.parameter_settings
        )
        state = replace(d.automation, import_batch_id=root.name)
        digest = api.import_data(path, d.beam).source_sha256
        datasets.append(replace(d, parameter_settings=settings, automation=state, source_sha256=digest))
    config = project.fit_config
    budget = replace(config.budget, local_min_nfev=70)
    project = api.set_fit_config(project, replace(config, budget=budget, profile_steps=5))
    return replace(project, datasets=tuple(reversed(datasets)) if shift else tuple(datasets))


def _custom(project):
    refs = tuple(api.ParameterReference(d.dataset_id, DENSITY) for d in project.datasets)
    return api.set_sharing_rules(project, (api.SharingRule("another-label", refs),))


@pytest.fixture
def store(tmp_path, monkeypatch):
    root = tmp_path / "history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(root))
    return HistoryStore(root)


def _seed(tmp_path, store):
    project = _project(tmp_path / "seed")
    result = api.fit_project(project, batch_fit_mode="auto-joint", strategy="smart", history_read=False)
    assert all(d.fit_result.confidence is api.ConfidenceClass.TRUSTED for d in result.datasets)
    assert len(qualified(store)) == 1
    (record,) = qualified(store)
    assert record.kind == "joint" and len(record.members) == 2
    assert len(record.shared_parameters) == 1
    assert all(name not in json.dumps(record.to_dict()) for name in ("automatic-joint", "left", "right", str(tmp_path)))
    return record


def _starts(monkeypatch):
    starts = []
    original = joint_refinement.solve_joint

    def solve(problem, start, *args, **kwargs):
        local = scatter_joint_vector(problem, start)
        starts.append([values_by_name(p, u)[DENSITY] for p, u in zip(problem.problems, local, strict=True)])
        return original(problem, start, *args, **kwargs)

    monkeypatch.setattr(joint_refinement, "solve_joint", solve)
    return starts


def test_joint_record_is_atomic_and_rescored_after_reordering(tmp_path, store, monkeypatch):
    record = _seed(tmp_path, store)
    expected = record.parameters[record.shared_parameters[0]]
    starts = _starts(monkeypatch)
    project = _custom(_project(tmp_path / "target", shift=True, initial=0.9))
    result = api.fit_project(project, strategy="local", batch_fit_mode="custom-joint", history_write=False)
    assert starts == [pytest.approx([expected, expected])]
    assert any(record.record_id in text for text in result.warnings)
    path = tmp_path / "result.xrrproj.json"
    api.save_project(result.updated_project, path)
    for dataset, original in zip(api.load_project(path).datasets, project.datasets, strict=True):
        assert dataset.parameter_settings == original.parameter_settings
        execution = dataset.last_valid_result.execution
        assert execution.history_id == record.record_id
        assert dict(execution.history_initials) == {DENSITY: expected}


@pytest.mark.parametrize("shift, source", [(False, "default"), (True, "user"), (True, None)])
def test_joint_record_does_not_replace_explicit_or_same_measurement(tmp_path, store, monkeypatch, shift, source):
    _seed(tmp_path, store)
    starts = _starts(monkeypatch)
    project = _custom(_project(tmp_path / "target", shift=shift, source=source, initial=0.9))
    result = api.fit_project(project, strategy="local", batch_fit_mode="custom-joint", history_write=False)
    assert starts == [pytest.approx([0.9, 0.9])]
    assert not any(row.fit_result.execution.history_id for row in result.datasets)


def test_joint_preview_is_not_a_qualified_group(tmp_path, store):
    project = _project(tmp_path / "preview")
    project = api.set_fit_config(project, replace(project.fit_config, skip_profiles=True))
    api.fit_project(project, batch_fit_mode="auto-joint", strategy="smart")
    assert not qualified(store)


@pytest.mark.parametrize("cause", ["excluded", "missing_member", "broken_tie", "unit", "old_gate"])
def test_incomplete_or_withdrawn_joint_history_cannot_supply_a_shared_value(tmp_path, store, monkeypatch, cause):
    record = _seed(tmp_path, store)
    role = record.shared_parameters[0]
    if cause == "excluded":
        store.exclude(record.record_id)
    else:
        metadata = dict(record.parameter_metadata)
        if cause == "missing_member":
            record = replace(record, quality_summary={record.members[0]: record.quality_summary[record.members[0]]})
        elif cause == "broken_tie":
            metadata[role] = {**metadata[role], "members": metadata[role]["members"][:1]}
        elif cause == "old_gate":
            record = replace(record, quality_version="quality-gate-v2")
        else:
            metadata[role] = {**metadata[role], "unit": "wrong"}
        monkeypatch.setattr(
            HistoryStore, "read", lambda *args, **kwargs: (replace(record, parameter_metadata=metadata),)
        )
    starts = _starts(monkeypatch)
    project = _custom(_project(tmp_path / "target", shift=True, initial=0.9))
    api.fit_project(project, strategy="local", batch_fit_mode="custom-joint", history_write=False)
    assert starts == [pytest.approx([0.9, 0.9])]


def test_changed_member_count_projects_only_the_shared_value(tmp_path, store, monkeypatch):
    record = _seed(tmp_path, store)
    project = _project(tmp_path / "target", shift=True, initial=0.9)
    extra = replace(project.datasets[0], dataset_id="third")
    project = _custom(replace(project, datasets=(*project.datasets, extra)))
    starts = _starts(monkeypatch)
    api.fit_project(project, strategy="local", batch_fit_mode="custom-joint", history_write=False)
    assert starts == [pytest.approx([record.parameters[record.shared_parameters[0]]] * 3)]


def test_conflicting_explicit_auto_tie_keeps_members_independent(tmp_path, store, monkeypatch):
    project = _project(tmp_path / "conflict", source="user")
    left, right = project.datasets
    settings = tuple(replace(s, initial=0.91) if s.name == DENSITY else s for s in right.parameter_settings)
    project = replace(project, datasets=(left, replace(right, parameter_settings=settings)))
    starts = _starts(monkeypatch)
    result = api.fit_project(project, strategy="smart", batch_fit_mode="auto-joint", history_write=False)
    assert not starts
    assert {d.automation.role.value for d in result.updated_project.datasets} == {"single"}
    assert len({d.automation.fit_group_id for d in result.updated_project.datasets}) == 2
    assert any("手填" in message and DENSITY in message for message in result.warnings)
    readiness = api.preflight_fit(project, strategy="smart", batch_fit_mode="auto-joint")
    assert readiness.ready and "手填" in readiness.message
