import xrr_fitter.api as api
from xrr_fitter.services.materials import automatic_structure, material_from_token


def test_unknown_compound_tokens_are_direct_sld_not_fake_formulas() -> None:
    for token in ("custom-4element", "sapphire"):
        material = material_from_token(token)
        assert material.name == token
        assert material.formula is None
        assert material.bulk_density_g_cm3 is None
        assert material.sld_override_a2 == 20e-6 + 0j


def test_known_material_retains_formula_and_nominal_density() -> None:
    material = material_from_token("Si3N4")
    assert (material.formula, material.bulk_density_g_cm3) == ("Si3N4", 3.17)


def test_filename_import_keeps_molybdenum_as_an_absorbing_formula_material(tmp_path) -> None:
    source = tmp_path / "P1 Mo.xy"
    source.write_text("\n".join(f"{0.1 * index} {index**-4}" for index in range(1, 65)))
    preset = api.MeasurementPreset("lab", api.BeamSpec("monochromatic"), api.InstrumentSpec())
    preview = api.preview_import_batch((source,), preset, "molybdenum-import")

    imported = api.import_dataset_batch(api.new_project(), preview)

    assert imported.failures == ()
    dataset = imported.updated_project.datasets[0]
    material = dataset.structure.components[0].material
    assert material == api.MaterialSpec("Mo", "Mo", api.INITIAL_DENSITIES_G_CM3["Mo"])
    definitions = api.describe_parameters(imported.updated_project, dataset.dataset_id)
    assert not next(item for item in definitions if item.name == "component.0.density_scale").locked
    assert not any(item.name.startswith("component.0.sld_") for item in definitions)


def test_si_backing_inserts_one_locked_native_oxide() -> None:
    structure, settings = automatic_structure(("Zr", "Si3N4"), "Si")
    assert tuple(layer.name for layer in structure.components) == (
        "Zr",
        "Si3N4",
        "SiO2 native oxide",
    )
    assert structure.components[-1].material.bulk_density_g_cm3 == 2.20
    by_name = {setting.name: setting for setting in settings}
    assert by_name["component.2.thickness_a"].initial == 10.0
    assert (
        by_name["component.2.thickness_a"].lower,
        by_name["component.2.thickness_a"].upper,
    ) == (2.0, 50.0)
    assert by_name["component.2.density_scale"].locked is True


def test_existing_backing_adjacent_exact_sio2_is_not_duplicated() -> None:
    structure, _settings = automatic_structure(("Zr", "SiO2"), "Si")
    assert tuple(layer.name for layer in structure.components) == ("Zr", "SiO2")


def test_unknown_direct_sld_density_scale_is_locked_to_one() -> None:
    _structure, settings = automatic_structure(("custom-4element",), "sapphire")
    density = next(value for value in settings if value.name == "component.0.density_scale")
    assert (density.initial, density.lower, density.upper, density.locked) == (
        1.0,
        1.0,
        1.0,
        True,
    )


def test_filename_import_uses_the_measurement_resolution_calibration(tmp_path):
    source = tmp_path / "N1 Si3N4.xy"
    source.write_text("\n".join(f"{0.1 * index} {index**-4}" for index in range(1, 65)))
    instrument = api.InstrumentSpec(relative_sigma=0.004, relative_sigma_bounds=(0.002, 0.008))
    preset = api.MeasurementPreset("measured", api.BeamSpec("monochromatic"), instrument)
    preview = api.preview_import_batch((source,), preset, "resolution-import")
    imported = api.import_dataset_batch(api.new_project(), preview)
    assert imported.failures == ()
    project = imported.updated_project
    dataset = project.datasets[0]
    definition = next(
        item
        for item in api.describe_parameters(project, dataset.dataset_id)
        if item.name == "instrument.relative_sigma"
    )
    assert (definition.initial, definition.lower, definition.upper, definition.locked) == (0.004, 0.002, 0.008, False)
    target = tmp_path / "calibrated.xrrproj.json"
    api.save_project(project, target)
    assert api.load_project(target).measurement_preset == preset
