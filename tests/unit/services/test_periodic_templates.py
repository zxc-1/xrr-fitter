"""Bind explicit periodic declarations to imported points before automatic routing."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from tests.support.drift_cases import AIR, SILICON

from xrr_fitter.io.xy import xy_bytes
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus, MeasurementPreset
from xrr_fitter.model.data import BeamSpec
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.model.structure import (
    DriftSpec,
    GradientLayerSpec,
    LayerSpec,
    MaterialSpec,
    PeriodicBlock,
    StructureSpec,
)
from xrr_fitter.services import fitting
from xrr_fitter.services.batch_routing import automatic_physical_signature
from xrr_fitter.services.datasets import (
    add_dataset,
    import_dataset_batch,
    preview_import_batch,
    set_fit_mask,
    set_instrument,
)
from xrr_fitter.services.parameters import describe_parameters, set_parameter_settings
from xrr_fitter.services.periodic_templates import bind_periodic_template
from xrr_fitter.services.projects import new_project
from xrr_fitter.services.structures import set_structure

LAB = InstrumentSpec(instrument_id="lab", footprint_mode="none")
PRESET = MeasurementPreset("lab", BeamSpec("monochromatic"), LAB)
MO = LayerSpec("Mo", MaterialSpec("Mo", "Mo", 10.28), 28.0, roughness_a=2.0)
SI = LayerSpec("Si", SILICON, 42.0, roughness_a=3.0)
CELL = PeriodicBlock("Mo/Si", (MO, SI), 20, top_roughness_a=1.0)
TEMPLATE = StructureSpec(AIR, (CELL,), SILICON, backing_roughness_a=2.0)
DENSITY = "component.0.layer.0.density_scale"


def _import(tmp_path, names, *, project=None, batch="points"):
    paths = [tmp_path / f"{name}.xy" for name in names]
    for path in paths:
        path.write_bytes(xy_bytes(np.linspace(0.1, 4.3, 90), np.geomspace(1.0, 1e-6, 90)))
    preview = preview_import_batch(paths, PRESET, batch)
    result = import_dataset_batch(new_project() if project is None else project, preview)
    assert not result.failures
    return result.updated_project


@pytest.fixture
def points(tmp_path):
    return _import(tmp_path, ("P0", "P1", "P2", "P3 Mo+Si"))


def test_import_requires_explicit_template_and_binds_only_selected_points(points):
    assert points.datasets[0].structure is None
    assert all(isinstance(layer, LayerSpec) for layer in points.datasets[3].structure.components)
    stack = replace(TEMPLATE, components=(SI, CELL))
    bound = bind_periodic_template(points, ("P3", "P0"), stack)

    assert bound.datasets[1:3] == points.datasets[1:3]
    assert bound.ui_state == points.ui_state
    assert bound.sharing_rules == ()
    for index in (0, 3):
        _assert_bound_stack(points.datasets[index], bound, index, stack)
    assert bind_periodic_template(bound, ("P3", "P0"), stack) is bound


def _assert_bound_stack(original, bound, index, stack):
    dataset = bound.datasets[index]
    assert dataset.structure == stack
    assert dataset.automation == original.automation
    assert dataset.automation.status is AutomaticStatus.PENDING
    assert dataset.source_sha256 == original.source_sha256
    definitions = {item.name: item for item in describe_parameters(bound, dataset.dataset_id)}
    assert definitions["component.1.repeats"].locked
    assert definitions["component.1.repeats"].initial == 20
    assert {name for name in definitions if name.endswith(".thickness_a")} == {
        "component.0.thickness_a",
        "component.1.layer.0.thickness_a",
        "component.1.layer.1.thickness_a",
    }


def test_model_source_does_not_copy_locks_or_shrink_another_points_hard_bounds(points):
    source = set_structure(points, "P0", TEMPLATE)
    locked = ParameterSetting(DENSITY, 0.92, 0.92, 0.92, ParameterFreedom.FIXED)
    source = set_parameter_settings(source, "P0", (locked,))
    source = set_structure(source, "P2", TEMPLATE)
    interval = ParameterSetting(DENSITY, 0.96, 0.85, 1.0)
    source = set_parameter_settings(source, "P2", (interval,))

    bound = bind_periodic_template(source, ["P1", "P2"], "P0")

    assert bound.datasets[0] is source.datasets[0]
    assert bound.datasets[1].structure == TEMPLATE
    assert bound.datasets[1].parameter_settings == ()
    assert bound.datasets[2].parameter_settings == (interval,)
    prepared = tuple(fitting.prepare_dataset_fit(bound, dataset.dataset_id, 9) for dataset in bound.datasets[:3])
    rules = fitting.automatic_sharing_rules(prepared, "points", share_roughness=True)
    shared = {rule.members[0].parameter_name for rule in rules}
    assert DENSITY not in shared
    assert "component.0.layer.1.density_scale" in shared
    assert "component.0.top_roughness_a" in shared


def test_failed_source_validation_names_member_and_leaves_entire_selection_untouched(points):
    points = set_structure(points, "P1", TEMPLATE)
    Path(points.datasets[1].source_path).write_bytes(xy_bytes(np.arange(40) * 0.05, np.ones(40)))
    with pytest.raises(ValueError, match="P1"):
        bind_periodic_template(points, ("P0", "P1"), TEMPLATE)
    assert points.datasets[0].structure is None
    assert points.datasets[1].structure == TEMPLATE


def test_each_target_must_compile_against_its_own_fit_mask(points):
    masked = set_fit_mask(points, "P1", np.arange(90) < 10)
    with pytest.raises(ValueError, match="P1.*fit mask"):
        bind_periodic_template(masked, ("P0", "P1"), TEMPLATE)
    assert masked.datasets[0].structure is masked.datasets[1].structure is None


@pytest.mark.parametrize("ids", [(), ("P0", "P0"), ("P0", "missing"), "P0"])
def test_invalid_target_selection_is_not_partially_applied(points, ids):
    with pytest.raises((ValueError, TypeError, KeyError)):
        bind_periodic_template(points, ids, TEMPLATE)


def test_manual_rows_and_expert_joint_batches_cannot_be_reassigned(points):
    mixed = add_dataset(points, points.datasets[0].source_path, LAB)
    assert mixed.datasets[-1].automation.role is AutomaticRole.MANUAL
    with pytest.raises(ValueError, match="P0-2"):
        bind_periodic_template(mixed, ("P0", "P0-2"), TEMPLATE)
    with pytest.raises(ValueError, match="joint"):
        bind_periodic_template(replace(points, batch_mode="joint"), ("P0",), TEMPLATE)


@pytest.mark.parametrize("template", ["P0", "P3", replace(TEMPLATE, components=(MO, SI))])
def test_missing_or_flat_template_is_not_a_periodic_declaration(points, template):
    with pytest.raises(ValueError, match="periodic"):
        bind_periodic_template(points, ("P1",), template)


def test_mixed_gradient_is_rejected_before_a_single_member_is_published(points):
    gradient = GradientLayerSpec("gradient", 2e-6, 4e-6, 20.0)
    with pytest.raises(ValueError, match="GradientLayerSpec"):
        bind_periodic_template(points, ("P1",), replace(TEMPLATE, components=(gradient, CELL)))


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (TEMPLATE, replace(TEMPLATE, backing=replace(SILICON, bulk_density_g_cm3=2.3))),
        (
            replace(TEMPLATE, backing=MaterialSpec("Si", None, None, 20e-6 + 1e-6j)),
            replace(TEMPLATE, backing=MaterialSpec("Si", None, None, 20e-6 + 2e-6j)),
        ),
        (TEMPLATE, replace(TEMPLATE, components=(replace(CELL, drift=DriftSpec("linear", "thickness", 0.001)),))),
    ],
    ids=("nominal-density", "explicit-sld", "drift"),
)
def test_unselected_same_route_conflict_names_both_members_without_changing_key(points, first, second):
    existing = set_structure(points, "P0", first)
    other = replace(points.datasets[1], structure=second)
    assert automatic_physical_signature(existing.datasets[0], PRESET) == automatic_physical_signature(other, PRESET)
    with pytest.raises(ValueError, match="P0.*P1|P1.*P0"):
        bind_periodic_template(existing, ("P1",), second)
    assert existing.datasets[1].structure is None


def test_binding_already_modeled_point_cannot_erase_its_conflicting_material(points):
    other_mo = replace(MO, material=replace(MO.material, bulk_density_g_cm3=9.8))
    cell = replace(CELL, layers=(other_mo, SI))
    source = set_structure(points, "P0", TEMPLATE)
    conflict = set_structure(source, "P1", replace(TEMPLATE, components=(cell,)))
    with pytest.raises(ValueError, match="P0.*P1|P1.*P0"):
        bind_periodic_template(conflict, ("P1", "P2"), "P0")
    assert conflict.datasets[1].structure.components == (cell,)
    assert conflict.datasets[2].structure is None


@pytest.mark.parametrize(
    "other",
    [
        replace(CELL, repeats=21),
        replace(CELL, layers=CELL.layers[::-1]),
        replace(CELL, top_roughness_a=None),
        replace(CELL, drift=DriftSpec("linear", "roughness", 0.001)),
        replace(CELL, layers=(replace(MO, material=replace(MO.material, bulk_density_g_cm3=10.1)), SI)),
    ],
    ids=("repeats", "order", "top-interface", "drift-target", "material"),
)
def test_explicit_template_conflict_identifies_the_existing_and_selected_points(points, other):
    project = set_structure(points, "P1", replace(TEMPLATE, components=(other,)))
    with pytest.raises(ValueError, match="P1: incompatible periodic template.*P0, P1"):
        bind_periodic_template(project, ("P0", "P1"), TEMPLATE)
    assert project.datasets[0].structure is None
    assert project.datasets[1].structure.components == (other,)


def test_different_instruments_and_batches_preserve_their_own_routes(points, tmp_path):
    first = set_structure(points, "P0", replace(TEMPLATE, backing=replace(SILICON, bulk_density_g_cm3=2.3)))
    changed = set_instrument(first, "P1", replace(LAB, instrument_id="other"))
    imported = _import(tmp_path, ("P4",), project=changed, batch="other-batch")
    bound = bind_periodic_template(imported, ("P1", "P4"), TEMPLATE)
    assert bound.datasets[1].instrument.instrument_id == "other"
    assert bound.datasets[-1].automation.import_batch_id == "other-batch"
    assert bound.datasets[0] is first.datasets[0]


def test_independent_mode_does_not_check_sharing_against_a_separate_route(points):
    project = replace(points, fit_config=replace(points.fit_config, batch_fit_mode="independent"))
    first = set_structure(project, "P0", replace(TEMPLATE, backing=replace(SILICON, bulk_density_g_cm3=2.3)))
    bound = bind_periodic_template(first, ("P1",), TEMPLATE)
    assert bound.datasets[0] is first.datasets[0]
    assert bound.datasets[1].structure == TEMPLATE


def test_failed_unselected_member_is_not_recompiled_as_a_new_joint_member(points):
    first = set_structure(points, "P0", TEMPLATE)
    original = first.datasets[0]
    failed = replace(original.automation, status=AutomaticStatus.FAILED, reason="source missing")
    project = replace(first, datasets=(replace(original, automation=failed), *first.datasets[1:]))
    Path(original.source_path).unlink()
    bound = bind_periodic_template(project, ("P1",), TEMPLATE)
    assert bound.datasets[0] is project.datasets[0]
    assert bound.datasets[1].structure == TEMPLATE
    with pytest.raises(ValueError, match="P0"):
        bind_periodic_template(project, ("P0", "P1"), TEMPLATE)


def test_existing_compatible_point_keeps_its_local_base_values_and_drift(points):
    drift = DriftSpec("linear", "thickness", 0.001)
    source = replace(TEMPLATE, components=(replace(CELL, drift=drift),))
    other = replace(CELL, layers=(replace(MO, thickness_a=29), SI), drift=replace(drift, amount=0.002))
    target = replace(TEMPLATE, components=(other,))
    project = set_structure(set_structure(points, "P0", source), "P1", target)
    bound = bind_periodic_template(project, ("P1", "P2"), "P0")
    assert bound.datasets[1] is project.datasets[1]
    assert bound.datasets[2].structure == source
