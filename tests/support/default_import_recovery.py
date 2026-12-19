"""Default filename import with no truth-derived starts or parameter bounds."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

import xrr_fitter.api as api
from xrr_fitter.io.xy import xy_bytes
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure


@dataclass(frozen=True)
class ImportCase:
    """A generating structure; none of these values are supplied to the fitter."""

    identifier: str
    tokens: str
    films: tuple[tuple[str, float, float, float, float], ...]
    oxide_a: float = 12.0
    offset_deg: float = 0.0
    footprint_deg: float = 0.0
    seed: int = 7
    negative_of: str | None = None


@dataclass(frozen=True)
class Acquisition:
    name: str = "development"
    data_seed: int | None = None
    master_seed: int = 1234
    incident_counts: float = 3e6
    points: int = 600
    maximum_theta_deg: float = 3.0
    background: float = 1e-7


DEVELOPMENT_ACQUISITION = Acquisition()


DEVELOPMENT_CASES = (
    ImportCase("Z1", "Zr", (("Zr", 150.0, 6.52, 0.95, 5.0),)),
    ImportCase("M1", "Mo", (("Mo", 250.0, 10.28, 0.96, 4.0),)),
    ImportCase("B1", "Mo+SiO2", (("SiO2", 40.0, 2.20, 0.96, 3.0), ("Mo", 180.0, 10.28, 0.94, 3.0)), oxide_a=10.0),
    ImportCase("T1", "Ta", (("Ta", 80.0, 16.6, 0.95, 4.0),)),
    ImportCase("N1", "Si3N4", (("Si3N4", 600.0, 3.17, 0.97, 6.0),)),
    ImportCase("H1", "HfO2", (("HfO2", 30.0, 9.68, 0.95, 3.0),), oxide_a=10.0),
    ImportCase("A1", "Al2O3", (("Al2O3", 300.0, 3.95, 0.90, 5.0),)),
    ImportCase(
        "C1",
        "Cr+Au",
        (("Au", 200.0, 19.32, 0.97, 6.0), ("Cr", 30.0, 7.19, 0.95, 4.0)),
    ),
    ImportCase("Z2", "Zr", (("Zr", 420.0, 6.52, 0.93, 6.0),), offset_deg=0.01, footprint_deg=0.25),
)
NEGATIVE_CASES = (
    replace(DEVELOPMENT_CASES[7], identifier="NC1", tokens="Au", negative_of="C1"),
    replace(DEVELOPMENT_CASES[2], identifier="NC2", tokens="Mo", negative_of="B1"),
)


def _batch_cases():
    return tuple(
        ImportCase(f"W{index}pt", "Zr", (("Zr", thickness, 6.52, 0.95, 5.0),), seed=100 + index)
        for index, thickness in enumerate((140.0, 148.0, 155.0, 162.0), 1)
    )


BATCH_CASES = _batch_cases()


def holdout_acquisitions() -> tuple[Acquisition, ...]:
    """Run only after development; cross both new seeds and cover acquisition changes."""
    seeds = tuple(
        Acquisition(f"seed{seed}-master{master}", data_seed=seed, master_seed=master)
        for seed in (8, 9)
        for master in (99, 2026)
    )
    return seeds + (
        Acquisition("low-counts", data_seed=8, master_seed=99, incident_counts=1e6),
        Acquisition("dense-short-range", data_seed=9, master_seed=2026, points=1000, maximum_theta_deg=2.0),
        Acquisition("high-background", data_seed=8, master_seed=2026, background=1e-6),
    )


def generating_structure(case: ImportCase) -> api.StructureSpec:
    films = tuple(
        api.LayerSpec(
            formula, api.MaterialSpec(formula, formula, density), thickness, density_scale=scale, roughness_a=roughness
        )
        for formula, thickness, density, scale, roughness in case.films
    )
    oxide = api.LayerSpec("SiO2 native oxide", api.MaterialSpec("SiO2", "SiO2", 2.20), case.oxide_a, roughness_a=3.0)
    return api.StructureSpec(
        api.MaterialSpec("Air", None, None, 0j),
        films + (oxide,),
        api.MaterialSpec("Si", "Si", 2.329),
        backing_roughness_a=3.0,
    )


def write_count_data(directory: Path, case: ImportCase, acquisition: Acquisition = DEVELOPMENT_ACQUISITION) -> Path:
    beam = api.BeamSpec("monochromatic", wavelength_a=1.5406)
    theta = np.linspace(0.05, acquisition.maximum_theta_deg, acquisition.points)
    signal = instrument_reflectivity(
        theta + case.offset_deg,
        expand_structure(generating_structure(case), beam.wavelength_a),
        beam,
        background=acquisition.background,
        relative_sigma=0.004,
        footprint_spill_angle_deg=case.footprint_deg,
    )
    seed = case.seed if acquisition.data_seed is None else acquisition.data_seed
    # Distinct spatial measurements must not share a noise realization, even in the holdout.
    if case.identifier.startswith("W") and acquisition.data_seed is not None:
        seed += case.seed
    counts = np.random.default_rng(seed).poisson(acquisition.incident_counts * signal).astype(float)
    directory.mkdir(parents=True, exist_ok=True)
    source = directory / f"{case.identifier} {case.tokens}.xy"
    source.write_bytes(xy_bytes(2.0 * theta, counts))
    return source


def default_count_project(
    directory: Path,
    cases: tuple[ImportCase, ...],
    acquisition: Acquisition = DEVELOPMENT_ACQUISITION,
) -> api.XrrProject:
    paths = tuple(write_count_data(directory, case, acquisition) for case in cases)
    preset = api.MeasurementPreset("lab", api.BeamSpec("monochromatic", wavelength_a=1.5406), api.InstrumentSpec())
    empty = api.new_project()
    empty = replace(empty, fit_config=replace(empty.fit_config, master_seed=acquisition.master_seed))
    preview = api.preview_import_batch(paths, preset, "default-import-corpus")
    imported = api.import_dataset_batch(empty, preview)
    assert imported.failures == (), imported.failures
    return imported.updated_project


def default_bilayer_project(directory: Path) -> api.XrrProject:
    beam = api.BeamSpec("monochromatic", wavelength_a=1.5406)
    silica = api.MaterialSpec("SiO2", "SiO2", 2.20)
    truth = api.StructureSpec(
        api.MaterialSpec("Air", None, None, 0j),
        (
            api.LayerSpec("SiO2", silica, 40.0, density_scale=0.96, roughness_a=3.0),
            api.LayerSpec("Mo", api.MaterialSpec("Mo", "Mo", 10.28), 180.0, density_scale=0.94, roughness_a=3.0),
            api.LayerSpec("SiO2 native oxide", silica, 10.0, roughness_a=3.0),
        ),
        api.MaterialSpec("Si", "Si", 2.329),
        backing_roughness_a=2.0,
    )
    theta = np.linspace(0.04, 3.2, 320)
    intensity = instrument_reflectivity(
        theta,
        expand_structure(truth, beam.wavelength_a),
        beam,
        background=2e-7,
        relative_sigma=0.003,
    )
    intensity *= np.exp(np.random.default_rng(1701).normal(0.0, 0.005, theta.size))
    directory.mkdir(parents=True, exist_ok=True)
    source = directory / "B1 Mo+SiO2.xy"
    source.write_bytes(xy_bytes(2 * theta, intensity))
    preset = api.MeasurementPreset("default-bilayer", beam, api.InstrumentSpec())
    preview = api.preview_import_batch((source,), preset, "default-bilayer")
    empty = replace(api.XrrProject.new((), master_seed=1701), fit_config=api.FitConfig.fast(1701))
    imported = api.import_dataset_batch(empty, preview)
    assert imported.failures == ()
    return imported.updated_project


def default_film_project(directory: Path, material_name: str, thickness_a: float, seed: int = 1701) -> api.XrrProject:
    beam = api.BeamSpec("monochromatic", wavelength_a=1.5406)
    silica = api.MaterialSpec("SiO2", "SiO2", 2.20)
    material = silica if material_name == "SiO2" else api.MaterialSpec("Mo", "Mo", 10.28)
    density = 0.96 if material_name == "SiO2" else 0.94
    layers = (api.LayerSpec(material_name, material, thickness_a, density_scale=density, roughness_a=3.0),)
    if material_name != "SiO2":
        layers += (api.LayerSpec("SiO2 native oxide", silica, 10.0, roughness_a=3.0),)
    truth = api.StructureSpec(
        api.MaterialSpec("Air", None, None, 0j),
        layers,
        api.MaterialSpec("Si", "Si", 2.329),
        backing_roughness_a=2.0,
    )
    theta = np.linspace(0.04, 3.2, 320)
    intensity = instrument_reflectivity(
        theta,
        expand_structure(truth, beam.wavelength_a),
        beam,
        background=2e-7,
        relative_sigma=0.003,
    )
    intensity *= np.exp(np.random.default_rng(1701).normal(0.0, 0.005, theta.size))
    directory.mkdir(parents=True, exist_ok=True)
    source = directory / f"A1 {material_name}.xy"
    source.write_bytes(xy_bytes(2 * theta, intensity))
    preset = api.MeasurementPreset("default-film", beam, api.InstrumentSpec())
    preview = api.preview_import_batch((source,), preset, "default-film")
    project = replace(api.XrrProject.new((), master_seed=seed), fit_config=api.FitConfig.fast(seed))
    imported = api.import_dataset_batch(project, preview)
    assert imported.failures == ()
    return imported.updated_project
