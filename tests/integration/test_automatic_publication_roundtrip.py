from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

import xrr_fitter.api as api
from xrr_fitter.io.xy import xy_bytes
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure

SINGLE_THICKNESS = "component.0.thickness_a"
PERIODIC_THICKNESS = "component.0.layer.0.thickness_a"
PERIODIC_DRIFT = "component.0.drift_scale"
DERIVED_THICKNESS = "component.0.repeat.2.layer.0.thickness_a"
BACKGROUND = 2e-7


def _synthetic_project(directory: Path, periodic: bool, *, angles=None, thickness=73.5, seed=24) -> api.XrrProject:
    beam = api.BeamSpec("monochromatic", wavelength_a=1.5406)
    instrument = api.InstrumentSpec(footprint_mode="none")
    film = api.LayerSpec("Mo", api.MaterialSpec("Mo", "Mo", 10.28), 70.0, roughness_a=2.0)
    silica = api.LayerSpec("SiO2", api.MaterialSpec("SiO2", "SiO2", 2.20), 50.0, roughness_a=2.0)
    if periodic:
        block = api.PeriodicBlock("Mo-silica", (film, silica), 3, drift=api.DriftSpec("linear", "thickness", 0.05))
        nominal = (block,)
        truth = tuple(
            replace(layer, thickness_a=layer.thickness_a * (1 + repeat * 0.05))
            for repeat in range(3)
            for layer in (film, silica)
        )
    else:
        nominal = (film,)
        truth = (replace(film, thickness_a=thickness),)
    structure = api.StructureSpec(
        api.MaterialSpec("Air", None, None, 0j),
        nominal,
        api.MaterialSpec("Si", "Si", 2.329),
        backing_roughness_a=2.0,
    )
    if angles is None:
        angles = np.linspace(0.05, 3.20, 160)
    stack = expand_structure(replace(structure, components=truth), beam.wavelength_a)
    intensity = instrument_reflectivity(angles, stack, beam, background=BACKGROUND)
    intensity *= 10 ** np.random.default_rng(seed).normal(0.0, 0.004, angles.size)
    source = directory / "P1 Mo.xy"
    source.write_bytes(xy_bytes(2 * angles, intensity))
    preset = api.MeasurementPreset("publication-test", beam, instrument)
    preview = api.preview_import_batch((source,), preset, "publication-test")
    imported = api.import_dataset_batch(api.new_project(), preview)
    assert not imported.failures
    dataset_id = imported.updated_project.datasets[0].dataset_id
    project = api.set_structure(imported.updated_project, dataset_id, structure)
    config = api.FitConfig.fast(118)
    budget = replace(
        config.budget,
        short_de_maxiter=0,
        full_de_maxiter=0,
        local_min_nfev=35,
        local_nfev_per_parameter=2,
        bootstrap_samples=1,
    )
    project = api.set_fit_config(
        project, replace(config, budget=budget, local_workers=1, profile_steps=5, scale_prior_enabled=False)
    )
    normalizer = api.import_data(source, beam).normalization
    return _declare_test_parameters(project, dataset_id, normalizer, periodic)


def _declare_test_parameters(
    project: api.XrrProject, dataset_id: str, normalizer: float, periodic: bool
) -> api.XrrProject:
    free = {PERIODIC_THICKNESS, PERIODIC_DRIFT} if periodic else {SINGLE_THICKNESS}
    normalized = {
        "instrument.background": BACKGROUND / normalizer,
        "instrument.scale": 1 / normalizer,
        "instrument.angle_offset_deg": 0.0,
        "instrument.relative_sigma": 0.0,
    }
    settings = tuple(
        api.ParameterSetting(
            definition.name,
            normalized.get(definition.name, definition.initial),
            definition.lower,
            definition.upper,
            freedom=api.ParameterFreedom.FIXED,
        )
        for definition in api.describe_parameters(project, dataset_id)
        if not definition.constrained and definition.name not in free
    )
    if not periodic:
        settings += (api.ParameterSetting(SINGLE_THICKNESS, 70, 60, 100, api.ParameterFreedom.RANGE_ONLY),)
    return api.set_parameter_settings(project, dataset_id, settings)


@pytest.fixture(scope="module", params=[False, True], ids=["single-range-only", "periodic-default"])
def automatic_roundtrip(tmp_path_factory, request):
    directory = tmp_path_factory.mktemp("automatic-publication")
    before = _synthetic_project(directory, request.param)
    assert api.preflight_automatic_fit(before).ready
    fitted = api.fit_automatically(before).updated_project
    dataset = fitted.datasets[0]
    assert dataset.automation.status is api.AutomaticStatus.PASSED, dataset.automation.reason
    assert dataset.last_valid_result.best_candidate.valid
    assert dataset.last_valid_result.best_candidate.objective < 0.01
    path = directory / "fitted.xrrproj.json"
    api.save_project(fitted, path)
    loaded = api.load_project(path)
    assert api.inspect_sources(loaded).valid
    return before, fitted, loaded


def test_automatic_publication_preserves_declared_settings(automatic_roundtrip) -> None:
    before, fitted, loaded = automatic_roundtrip
    dataset_id = before.datasets[0].dataset_id
    initial_definitions = api.describe_parameters(before, dataset_id)
    for project in (fitted, loaded):
        dataset = project.datasets[0]
        assert dataset.parameter_settings == before.datasets[0].parameter_settings
        assert dataset.parameter_priors == before.datasets[0].parameter_priors
        assert api.describe_parameters(project, dataset_id) == initial_definitions
        assert api.set_parameter_settings(project, dataset_id, dataset.parameter_settings) is project


def test_automatic_publication_roundtrips_fitted_curve(automatic_roundtrip) -> None:
    _, fitted, loaded = automatic_roundtrip
    np.testing.assert_array_equal(
        fitted.datasets[0].last_valid_result.best_candidate.model_normalized,
        loaded.datasets[0].last_valid_result.best_candidate.model_normalized,
    )


def test_automatic_publication_preserves_resumable_search(automatic_roundtrip) -> None:
    _, fitted, loaded = automatic_roundtrip
    checkpoint = loaded.datasets[0].checkpoint
    assert checkpoint is not None
    assert checkpoint.stage == "E"
    resumed = api.fit_project(loaded).updated_project.datasets[0].last_valid_result
    assert resumed.best_candidate.objective == fitted.datasets[0].last_valid_result.best_candidate.objective


@pytest.mark.parametrize(
    "limit, status, retried", [(1, api.AutomaticStatus.REVIEW, True), (3, api.AutomaticStatus.PASSED, False)]
)
def test_automatic_budget_retry_checkpoint_resumes(tmp_path, limit, status, retried) -> None:
    project = _synthetic_project(tmp_path, False)
    config = project.fit_config
    budget = replace(config.budget, local_min_nfev=limit, local_nfev_per_parameter=1)
    project = api.set_fit_config(project, replace(config, budget=budget))
    fitted = api.fit_automatically(project).updated_project
    dataset = fitted.datasets[0]
    assert dataset.automation.status is status
    # Feature starts can converge within three evaluations; only exhausted runs retry.
    assert dataset.last_valid_result.best_candidate.stop_reason.startswith("budget_retry:") is retried
    path = tmp_path / "retry.xrrproj.json"
    api.save_project(fitted, path)
    reopened = api.load_project(path)
    checkpoint = reopened.datasets[0].checkpoint
    assert checkpoint is not None
    assert checkpoint.stage == "E"
    resumed = api.fit_project(reopened).updated_project.datasets[0].last_valid_result
    assert resumed.best_candidate.objective == dataset.last_valid_result.best_candidate.objective
    assert resumed.best_candidate.search_evidence == dataset.last_valid_result.best_candidate.search_evidence


def _mcmc_axes(structure: api.StructureSpec) -> tuple[set[str], set[str]]:
    if isinstance(structure.components[0], api.PeriodicBlock):
        return {PERIODIC_THICKNESS, PERIODIC_DRIFT}, {DERIVED_THICKNESS}
    return {SINGLE_THICKNESS}, set()


@pytest.mark.parametrize("reopened", [False, True], ids=["as-published", "reopened"])
def test_automatic_publication_keeps_candidate_usable_for_mcmc(automatic_roundtrip, reopened) -> None:
    before, fitted, loaded = automatic_roundtrip
    project = loaded if reopened else fitted
    dataset = project.datasets[0]
    best = dataset.last_valid_result.best_candidate
    free, derived = _mcmc_axes(before.datasets[0].structure)
    sampled = api.run_mcmc(project, dataset.dataset_id, best.candidate_id, api.McmcConfig(8, 1, 4))
    report = sampled.datasets[0].last_valid_result.uncertainty.mcmc
    assert report.candidate_id == best.candidate_id
    assert set(report.parameter_names) == free
    assert derived.issubset(report.derived_parameter_names)
    assert report.samples_physical.shape == (32, len(report.parameter_names))
