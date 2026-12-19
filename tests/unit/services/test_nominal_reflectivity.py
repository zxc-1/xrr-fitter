"""Unit tests for nominal reflectivity projection before fitting."""

from __future__ import annotations

from pathlib import Path

import numpy as np

import xrr_fitter.api as api

AIR = api.MaterialSpec("Air", None, None, 0.0j)
SI = api.MaterialSpec("Si", "Si", 2.329)
SIO2 = api.MaterialSpec("SiO2", "SiO2", 2.20)


def _write_curve(path: Path, count: int = 64) -> Path:
    rows = [f"{0.08 + idx * 0.03:.6f} {1000.0 / (idx + 1):.12g}" for idx in range(count)]
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return path


def test_nominal_reflectivity_reflects_declared_structure_and_settings(tmp_path: Path) -> None:
    path = _write_curve(tmp_path / "curve.xy")
    beam = api.BeamSpec("monochromatic", wavelength_a=1.5406)
    data = api.import_data(path, beam)
    structure = api.StructureSpec(AIR, (api.LayerSpec("film", SIO2, 80.0, roughness_a=3.0),), SI)

    base = api.nominal_reflectivity(data, structure)
    assert base.shape == data.two_theta_deg.shape
    assert np.all(np.isfinite(base))
    assert np.all(base > 0.0)

    scaled = api.nominal_reflectivity(
        data,
        structure,
        settings=(api.ParameterSetting("instrument.scale", 0.5, 0.1, 2.0),),
    )
    np.testing.assert_allclose(scaled, base * 0.5, rtol=1e-4, atol=1e-9)


def test_nominal_reflectivity_falls_back_cleanly_for_short_scans(tmp_path: Path) -> None:
    path = _write_curve(tmp_path / "short.xy", count=8)
    data = api.import_data(path, api.BeamSpec("monochromatic", wavelength_a=1.5406))
    structure = api.StructureSpec(AIR, (api.LayerSpec("film", SIO2, 40.0, roughness_a=2.0),), SI)

    curve = api.nominal_reflectivity(data, structure)
    assert curve.shape == (8,)
    assert np.all(np.isfinite(curve))
