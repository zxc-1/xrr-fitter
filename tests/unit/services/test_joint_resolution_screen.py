"""Only independent global searches may use the relative-q screen."""

from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import dataset_project, project

import xrr_fitter.api as api
from xrr_fitter.model.fitting import SearchBudget
from xrr_fitter.physics import parratt
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure
from xrr_fitter.services import fitting
from xrr_fitter.services.fit_strategy import RefinementAssessment

DENSITY = "component.0.density_scale"


@pytest.fixture
def batch(tmp_path):
    sample = dataset_project("left")
    instrument = api.InstrumentSpec(footprint_mode="none", relative_sigma=0.02)
    q = np.geomspace(0.012, 0.16, 600)
    angles = 2 * np.rad2deg(np.arcsin(q * sample.beam.wavelength_a / (4 * np.pi)))
    stack = expand_structure(sample.structure, sample.beam.wavelength_a)
    intensity = instrument_reflectivity(angles / 2, stack, sample.beam, relative_sigma=instrument.relative_sigma)
    intensity *= np.exp(np.random.default_rng(13).normal(0, 0.01, q.size))
    source = tmp_path / "sample.xy"
    # Preserve the log spacing through the text round trip.
    np.savetxt(source, np.column_stack((angles, intensity)))
    data = api.import_data(source, sample.beam)
    sample = replace(
        sample,
        source_path=str(source),
        source_sha256=data.source_sha256,
        fit_mask=(True,) * len(q),
        fit_range_two_theta_deg=(float(angles[0]), float(angles[-1])),
        instrument=instrument,
        automation=api.DatasetAutomation("batch", role=api.AutomaticRole.UNROUTED, status=api.AutomaticStatus.PENDING),
    )
    config = replace(
        api.FitConfig.fast(136),
        budget=SearchBudget(0, 0, 20, 1, 1),
        scale_prior_enabled=False,
        profile_steps=5,
        local_workers=1,
        skip_profiles=True,
        resolution_screen="grid-gh-v1",
        automatic_strategy="global",
        batch_fit_mode="auto-joint",
    )
    value = replace(
        project(sample),
        measurement_preset=api.MeasurementPreset("screen", sample.beam, instrument),
        fit_config=config,
    )
    settings = tuple(
        api.ParameterSetting(
            d.name,
            1 / data.normalization if d.name == "instrument.scale" else d.initial,
            d.lower,
            d.upper,
            freedom=api.ParameterFreedom.from_locked(d.name not in (DENSITY, "instrument.scale")),
        )
        for d in api.describe_parameters(value, "left")
    )
    left = replace(sample, parameter_settings=settings)
    return replace(value, datasets=(left, replace(left, dataset_id="right")))


@pytest.fixture
def screen_calls(monkeypatch):
    calls = []
    original = parratt.screen_grid_reflectivity

    def record(q, stack, r):
        calls.append(r)
        return original(q, stack, r)

    monkeypatch.setattr(parratt, "screen_grid_reflectivity", record)
    return calls


def _screen_stages(checkpoint):
    return {
        stage.stage
        for stage in checkpoint.stage_summaries
        for evidence in stage.search_evidence
        for review in evidence.reviews
        if "grid-gh-v1" in (review.reuse_reason or "")
    }


def _run(value, snapshots):
    return api.fit_project(value, checkpoint_callback=snapshots.append, history_read=False, history_write=False)


def _prefit_complete(dataset):
    cp = dataset.checkpoint
    return cp and cp.stage == "E" and not cp.joint_layout_fingerprint


def _completed_prefits(snapshots):
    for snapshot in snapshots:
        if all(map(_prefit_complete, snapshot.datasets)):
            return snapshot
    pytest.fail("missing prefit checkpoints")


def test_auto_joint_prefits_are_exact(batch, screen_calls, tmp_path):
    snapshots = []
    run = _run(batch, snapshots)
    assert all(d.fit_result.best_candidate is not None for d in run.datasets), run.warnings
    prefits = _completed_prefits(snapshots)
    assert all(d.automation.role is api.AutomaticRole.JOINT for d in prefits.datasets)
    assert [_screen_stages(d.checkpoint) for d in prefits.datasets] == [set(), set()]
    assert not screen_calls
    assert all(d.automation.role is api.AutomaticRole.JOINT for d in run.updated_project.datasets), run.warnings
    assert run.updated_project.fit_config == batch.fit_config
    _check_reopen(tmp_path, snapshots, run)
    assert not screen_calls


def _check_reopen(tmp_path, snapshots, run):
    joint = next(p for p in snapshots if p.datasets[0].checkpoint.joint_layout_fingerprint)
    partial = next(p for p in snapshots if p.datasets[1].checkpoint and p.datasets[1].checkpoint.stage == "D")
    for snapshot in (partial, joint):
        path = tmp_path / "resume.xrrproj.json"
        api.save_project(snapshot, path)
        opened = api.load_project(path)
        assert opened.fit_config == run.updated_project.fit_config
        resumed = _run(opened, [])
        assert _objectives(resumed) == _objectives(run)
        _reject_changed_intent(opened)


def _reject_changed_intent(opened):
    edited = replace(opened.fit_config, resolution_screen=None)
    with pytest.raises(ValueError, match="checkpoint execution"):
        _run(replace(opened, fit_config=edited), [])


def _objectives(run):
    return [d.fit_result.best_candidate.objective for d in run.datasets]


def test_smart_upgrade_keeps_routed_joint_prefit_exact(batch, screen_calls, monkeypatch):
    assessment = RefinementAssessment("retryable", ("systematic residual",))
    monkeypatch.setattr(fitting, "_assess_refinement", lambda *a, **kw: assessment)
    config = replace(batch.fit_config, automatic_strategy="smart")
    snapshots = []
    _run(replace(batch, fit_config=config), snapshots)
    cp = next(p.datasets[0].checkpoint for p in snapshots if _prefit_complete(p.datasets[0]))
    assert [d.action for d in cp.execution.decisions] == ["multistart", "global"]
    assert not _screen_stages(cp)
    assert not screen_calls


def test_custom_joint_skips_screen(batch, screen_calls):
    refs = tuple(api.ParameterReference(d.dataset_id, DENSITY) for d in batch.datasets)
    batch = api.set_sharing_rules(batch, (api.SharingRule("shared", refs),))
    config = replace(batch.fit_config, batch_fit_mode="custom-joint", manual_strategy="global")
    run = _run(replace(batch, fit_config=config), [])
    assert run.mode == "joint"
    assert all(d.checkpoint.joint_layout_fingerprint for d in run.updated_project.datasets), run.warnings
    assert not screen_calls
    assert run.updated_project.fit_config == config


def _split_by_conflict(batch):
    points = []
    for dataset, initial in zip(batch.datasets, (0.98, 0.94), strict=True):
        settings = tuple(
            replace(s, initial=initial, initial_source="user") if s.name == DENSITY else s
            for s in dataset.parameter_settings
        )
        points.append(replace(dataset, parameter_settings=settings))
    return replace(batch, datasets=tuple(points))


@pytest.mark.parametrize("mode", ["independent", "auto-joint"])
def test_automatic_independent_batch_still_screens(batch, screen_calls, mode):
    if mode == "auto-joint":
        batch = _split_by_conflict(batch)
    run = api.fit_automatically(batch, batch_fit_mode=mode, history_read=False, history_write=False)
    assert screen_calls
    for dataset in run.updated_project.datasets:
        assert dataset.automation.role is api.AutomaticRole.SINGLE
        assert _screen_stages(dataset.checkpoint) == {"A", "B", "E"}
