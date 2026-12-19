"""TDD contract tests for FitConfig.skip_profiles across codec, services, CLI, and GUI."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

import xrr_fitter.api as api
from xrr_fitter.cli.main import build_parser
from xrr_fitter.cli.main import main as cli_main
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure

ROOT = Path(__file__).resolve().parents[3]


def _tiny_config(seed: int, *, skip_profiles: bool = False) -> api.FitConfig:
    base = api.FitConfig.fast(seed)
    budget = replace(
        base.budget,
        short_de_maxiter=2,
        full_de_maxiter=3,
        local_min_nfev=50,
        local_nfev_per_parameter=12,
        bootstrap_samples=3,
        diagnostic_samples=19,
    )
    return replace(base, budget=budget, skip_profiles=skip_profiles)


def _compact_structure() -> api.StructureSpec:
    return api.StructureSpec(
        api.MaterialSpec("Air", None, None, 0j),
        (api.LayerSpec("SiO2", api.MaterialSpec("SiO2", "SiO2", 2.2), 85.0, roughness_a=3.0),),
        api.MaterialSpec("Si", "Si", 2.329),
    )


def _write_compact_xy(path: Path) -> Path:
    theta_deg = np.linspace(0.15, 2.5, 64)
    beam = api.BeamSpec(kind="monochromatic", wavelength_a=1.5406)
    refl = instrument_reflectivity(theta_deg, expand_structure(_compact_structure(), 1.5406), beam, background=1e-7)
    lines = [f"{2.0 * th:.6f} {val:.10e}" for th, val in zip(theta_deg, refl, strict=True)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _fast_single_project(tmp_path: Path, *, skip_profiles: bool = False) -> api.XrrProject:
    xy_path = _write_compact_xy(tmp_path / "curve.xy")
    project = api.new_project()
    project = api.add_dataset(project, xy_path, api.InstrumentSpec(footprint_mode="none"))
    project = api.set_structure(project, "curve", _compact_structure())
    return api.set_fit_config(project, _tiny_config(project.master_seed, skip_profiles=skip_profiles))


def _assert_skipped_uncertainty(fit_result: api.FitResult) -> None:
    assert fit_result.uncertainty is not None
    assert fit_result.uncertainty.profiles == ()
    assert fit_result.uncertainty.parameter_sigma is not None
    assert "profiles_skipped" in fit_result.classification_evidence
    assert fit_result.confidence is not api.ConfidenceClass.TRUSTED


def test_fit_config_skip_profiles_defaults_false_and_rejects_non_bool() -> None:
    assert api.FitConfig.standard(101).skip_profiles is False
    assert api.FitConfig.fast(101).skip_profiles is False
    with pytest.raises(TypeError, match="skip_profiles must be bool"):
        replace(api.FitConfig.fast(101), skip_profiles=1)  # type: ignore[arg-type]


def test_project_codec_omits_default_skip_profiles_and_roundtrips_true(tmp_path: Path) -> None:
    project = _fast_single_project(tmp_path)

    default_path = tmp_path / "default.xrrproj.json"
    api.save_project(project, default_path)
    default_payload = json.loads(default_path.read_text(encoding="utf-8"))
    assert "skip_profiles" not in default_payload["fit_config"]
    assert api.load_project(default_path).fit_config.skip_profiles is False

    enabled = api.set_fit_config(project, replace(project.fit_config, skip_profiles=True))
    enabled_path = tmp_path / "skip.xrrproj.json"
    api.save_project(enabled, enabled_path)
    enabled_payload = json.loads(enabled_path.read_text(encoding="utf-8"))
    assert enabled_payload["fit_config"]["skip_profiles"] is True
    assert api.load_project(enabled_path).fit_config.skip_profiles is True


def test_manual_fit_with_skip_profiles_skips_basin_and_profile_scans(tmp_path: Path) -> None:
    enabled = _fast_single_project(tmp_path, skip_profiles=True)
    stages: list[str] = []
    outcome = api.fit_project(enabled, progress_callback=lambda ev: stages.append(ev.stage))
    assert "basin-recovery" not in stages
    assert "profile" not in stages
    _assert_skipped_uncertainty(outcome.datasets[0].fit_result)


def test_automatic_fit_with_skip_profiles_requires_review_and_skips_profiles(tmp_path: Path) -> None:
    xy_copy = _write_compact_xy(tmp_path / "P1 SiO2.xy")
    preset = api.MeasurementPreset(
        "lab",
        api.BeamSpec(kind="monochromatic", wavelength_a=1.5406),
        api.InstrumentSpec(footprint_mode="none"),
    )
    preview = api.preview_import_batch((xy_copy,), preset, import_batch_id="batch-skip")
    project = api.import_dataset_batch(api.new_project(), preview).updated_project
    project = api.set_fit_config(project, _tiny_config(project.master_seed, skip_profiles=True))

    stages: list[str] = []
    outcome = api.fit_automatically(project, progress_callback=lambda ev: stages.append(ev.stage))
    dataset = outcome.updated_project.datasets[0]
    assert "basin-recovery" not in stages
    assert "profile" not in stages
    assert dataset.automation.status is not api.AutomaticStatus.PASSED
    assert dataset.last_valid_result is not None
    assert "profiles_skipped" in dataset.last_valid_result.classification_evidence


def test_cli_fit_parser_and_runner_accept_skip_profiles(tmp_path: Path) -> None:
    args = build_parser().parse_args(["fit", "demo.xrrproj.json", "--skip-profiles"])
    assert args.skip_profiles is True

    project = _fast_single_project(tmp_path)
    in_path = tmp_path / "in.xrrproj.json"
    out_path = tmp_path / "out.xrrproj.json"
    api.save_project(project, in_path)

    code = cli_main(["fit", str(in_path), "--skip-profiles", "--output", str(out_path)])
    assert code == 0
    reloaded = api.load_project(out_path)
    assert reloaded.fit_config.skip_profiles is True
    assert reloaded.datasets[0].last_valid_result is not None
    _assert_skipped_uncertainty(reloaded.datasets[0].last_valid_result)


def _joint_skip_project(tmp_path: Path) -> api.XrrProject:
    xy1 = _write_compact_xy(tmp_path / "c1.xy")
    xy2 = _write_compact_xy(tmp_path / "c2.xy")
    structure = _compact_structure()

    project = api.new_project()
    project = api.add_dataset(project, xy1, api.InstrumentSpec(footprint_mode="none"))
    project = api.add_dataset(project, xy2, api.InstrumentSpec(footprint_mode="none"))
    project = api.set_structure(project, "c1", structure)
    project = api.set_structure(project, "c2", structure)
    project = api.set_batch_mode(project, "joint")
    rule = api.SharingRule(
        "shared_thickness",
        (
            api.ParameterReference("c1", "component.0.thickness_a"),
            api.ParameterReference("c2", "component.0.thickness_a"),
        ),
    )
    project = api.set_sharing_rules(project, (rule,))
    return api.set_fit_config(project, _tiny_config(project.master_seed, skip_profiles=True))


def test_joint_fit_with_skip_profiles_records_profiles_skipped_evidence(tmp_path: Path) -> None:
    project = _joint_skip_project(tmp_path)
    stages: list[str] = []
    outcome = api.fit_project(project, progress_callback=lambda ev: stages.append(ev.stage))
    assert "profile" not in stages
    assert len(outcome.datasets) == 2
    _assert_skipped_uncertainty(outcome.datasets[0].fit_result)
    _assert_skipped_uncertainty(outcome.datasets[1].fit_result)
