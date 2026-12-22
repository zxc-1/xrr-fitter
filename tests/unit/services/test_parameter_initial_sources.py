from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from tests.unit.services.test_parameters import _source, _structured_project

from xrr_fitter.model.automation import MeasurementPreset
from xrr_fitter.model.data import BeamSpec
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    ParameterFreedom,
    ParameterReference,
    ParameterSetting,
)
from xrr_fitter.services.datasets import import_dataset_batch, preview_import_batch
from xrr_fitter.services.parameters import describe_parameters, set_constraint_rules, set_parameter_settings
from xrr_fitter.services.projects import load_project, new_project, save_project
from xrr_fitter.services.structures import set_structure


def _automatic_project(tmp_path: Path):
    preset = MeasurementPreset("lab", BeamSpec("monochromatic"), InstrumentSpec())
    preview = preview_import_batch((_source(tmp_path / "curve Mo.xy"),), preset, "batch")
    imported = import_dataset_batch(new_project(), preview)
    assert imported.failures == ()
    return imported.updated_project


def test_automatic_initial_sources_do_not_change_compiled_declarations(tmp_path: Path) -> None:
    value = _automatic_project(tmp_path)
    dataset = value.datasets[0]
    settings = {item.name: item for item in dataset.parameter_settings}
    assert {"component.0.density_scale", "component.0.roughness_a", "component.1.thickness_a"} <= settings.keys()
    assert all(item.initial_source == "default" for item in settings.values() if not item.locked)
    assert not any(name.startswith("instrument.") for name in settings)
    original = (
        ParameterSetting("component.1.thickness_a", 10.0, 2.0, 50.0),
        ParameterSetting("component.1.density_scale", 1.0, 1.0, 1.0, ParameterFreedom.FIXED),
    )
    legacy = replace(value, datasets=(replace(dataset, parameter_settings=original),))
    assert describe_parameters(value, "curve") == describe_parameters(legacy, "curve")
    assert set_parameter_settings(legacy, "curve", original) is legacy
    target = tmp_path / "sources.xrrproj.json"
    save_project(value, target)
    assert load_project(target).datasets[0].parameter_settings == dataset.parameter_settings


def test_batch_initial_sources_distinguish_edits_from_bounds_and_legacy_replay(tmp_path: Path) -> None:
    value = _structured_project(tmp_path)
    thickness = ParameterSetting("component.0.thickness_a", 20.0, 10.0, 40.0, initial_source="default")
    density = ParameterSetting("component.0.density_scale", 1.0, 0.5, 1.1, initial_source="default")
    roughness = ParameterSetting("component.0.roughness_a", 2.0, 0.0, 50.0)
    previous = (thickness, density, roughness)
    value = replace(value, datasets=(replace(value.datasets[0], parameter_settings=previous),))
    assert set_parameter_settings(value, "curve", previous) is value

    changed = (replace(thickness, initial=28.0), replace(density, lower=0.8), replace(roughness, upper=20.0))
    updated = set_parameter_settings(value, "curve", changed)
    assert updated.datasets[0].parameter_settings == (replace(changed[0], initial_source="user"), *changed[1:])
    explicit = replace(density, initial_source="user")
    result = replace(thickness, initial=28.0, initial_source="result")
    confirmed = set_parameter_settings(updated, "curve", (result, explicit, changed[2]))
    assert confirmed.datasets[0].parameter_settings == (result, explicit, changed[2])


def test_batch_explicit_same_initial_overrides_generated_source_but_bound_edit_keeps_it(tmp_path: Path) -> None:
    value = _structured_project(tmp_path)
    name = "component.0.density_scale"
    generated = ParameterSetting(name, 1.0, 0.5, 1.1, initial_source="default")
    value = set_parameter_settings(value, "curve", (generated,))
    explicit = ParameterSetting(name, 1.0, 0.5, 1.1)
    edited = set_parameter_settings(value, "curve", (explicit,))
    assert edited.datasets[0].parameter_settings == (replace(generated, initial_source="user"),)
    bounded = set_parameter_settings(value, "curve", (replace(explicit, lower=0.6),))
    assert bounded.datasets[0].parameter_settings == (replace(generated, lower=0.6),)


def test_unchanged_constrained_default_does_not_block_edits_to_other_rows(tmp_path: Path) -> None:
    value = _structured_project(tmp_path)
    density = ParameterSetting("component.0.density_scale", 1.0, 0.5, 1.1, initial_source="default")
    value = set_parameter_settings(value, "curve", (density,))
    rule = ConstraintRule(ParameterReference("curve", density.name), ConstraintNode("const", value=0.9))
    value = set_constraint_rules(value, (rule,))
    other = ParameterSetting("component.0.roughness_a", 2.5, 0.0, 50.0, initial_source="user")
    edited = set_parameter_settings(value, "curve", (density, other))
    assert edited.datasets[0].parameter_settings == (density, other)
    with pytest.raises(ValueError, match="constrained parameter"):
        set_parameter_settings(value, "curve", (replace(density, initial=0.8),))


def test_structure_edits_protect_automatic_density_and_roughness_initials(tmp_path: Path) -> None:
    value = _automatic_project(tmp_path)
    structure = value.datasets[0].structure
    layer, oxide = structure.components
    material = replace(layer.material, bulk_density_g_cm3=9.75)
    edited = replace(layer, roughness_a=4.0, material=material)
    updated = set_structure(value, "curve", replace(structure, components=(edited, oxide)))
    settings = {item.name: item for item in updated.datasets[0].parameter_settings}
    assert {"component.0.roughness_a", "component.0.density_scale"} <= settings.keys()
    assert settings["component.0.roughness_a"].initial == 4.0
    assert settings["component.0.roughness_a"].initial_source == "user"
    assert settings["component.0.density_scale"].initial == 1.0
    assert settings["component.0.density_scale"].initial_source == "user"
    assert settings["component.1.thickness_a"].initial_source == "default"


def test_automatic_roughness_bounds_track_thickness_until_customized(tmp_path: Path) -> None:
    value = _automatic_project(tmp_path)
    structure = value.datasets[0].structure
    layer, oxide = structure.components
    thicker = replace(structure, components=(replace(layer, thickness_a=200.0), oxide))
    updated = set_structure(value, "curve", thicker)
    settings = {item.name: item for item in updated.datasets[0].parameter_settings}
    name = "component.0.roughness_a"
    assert name in settings
    assert settings[name] == ParameterSetting(name, 3.0, 0.0, 98.0, initial_source="default")
    assert settings["component.0.thickness_a"].initial_source == "user"

    settings[name] = replace(settings[name], upper=17.0)
    revised = set_parameter_settings(updated, "curve", tuple(settings.values()))
    reverted = set_structure(revised, "curve", structure)
    assert settings[name] in reverted.datasets[0].parameter_settings


def test_editing_imported_thickness_does_not_require_a_roughness_setting(tmp_path: Path) -> None:
    value = _automatic_project(tmp_path)
    structure = value.datasets[0].structure
    layer, oxide = structure.components
    retained = tuple(s for s in value.datasets[0].parameter_settings if s.name != "component.0.roughness_a")
    value = set_parameter_settings(value, "curve", retained)
    updated = set_structure(value, "curve", replace(structure, components=(replace(layer, thickness_a=80.0), oxide)))
    settings = {s.name: s for s in updated.datasets[0].parameter_settings}
    assert settings["component.0.thickness_a"].initial_source == "user"
    assert settings["component.0.thickness_a"].initial == 80.0


def test_reordering_imported_layers_does_not_reuse_initial_sources_by_index(tmp_path: Path) -> None:
    value = _automatic_project(tmp_path)
    structure = value.datasets[0].structure
    layer, oxide = structure.components
    swapped = set_structure(value, "curve", replace(structure, components=(oxide, layer)))
    assert [s.name for s in swapped.datasets[0].parameter_settings] == ["backing.roughness_a"]
    copied = set_structure(value, "curve", replace(structure, components=(layer, layer, oxide)))
    assert [s.name for s in copied.datasets[0].parameter_settings] == ["backing.roughness_a"]


def test_roughness_range_only_keeps_its_preference_when_structure_changes(tmp_path: Path) -> None:
    value = _automatic_project(tmp_path)
    structure = value.datasets[0].structure
    layer, oxide = structure.components
    name = "component.0.roughness_a"
    ranged = ParameterSetting(name, 3.0, 1.0, 5.0, ParameterFreedom.RANGE_ONLY, initial_source="default")
    value = set_parameter_settings(value, "curve", (ranged,))
    updated = set_structure(value, "curve", replace(structure, components=(replace(layer, thickness_a=200.0), oxide)))
    assert ranged in updated.datasets[0].parameter_settings
    assert value.datasets[0].parameter_priors == updated.datasets[0].parameter_priors
    compiled = next(item for item in describe_parameters(updated, "curve") if item.name == name)
    assert (compiled.lower, compiled.upper) == (0.0, 98.0)
