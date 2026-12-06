from dataclasses import replace
from pathlib import Path

import numpy as np
from tests.support.model_cases import dataset_project, final_fit_result, fit_candidate, project

from xrr_fitter.io.xy import xy_bytes
from xrr_fitter.model.automation import (
    AutomaticRole,
    AutomaticStatus,
    MeasurementPreset,
)
from xrr_fitter.model.data import BeamSpec, DataColumnMapping
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.services.datasets import import_dataset_batch, preview_import_batch
from xrr_fitter.services.projects import new_project


def _curve(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        xy_bytes(
            np.linspace(0.1, 3.0, 32),
            np.geomspace(1.0, 1e-5, 32),
        )
    )
    return path


def _unnamed_curve(path: Path) -> Path:
    # Without a header the angle column has no declared meaning, so the preset decides it.
    _curve(path)
    path.write_bytes(path.read_bytes().split(b"\n", 1)[1])
    return path


def _preset() -> MeasurementPreset:
    return MeasurementPreset(
        "cu-kalpha",
        BeamSpec(kind="monochromatic", wavelength_a=1.5406),
        InstrumentSpec(instrument_id="lab"),
    )


def test_preview_accepts_single_layer_and_reverses_multilayer_once(
    tmp_path: Path,
) -> None:
    paths = (
        _curve(tmp_path / "P1 Zr.xy"),
        _curve(tmp_path / "P2 Si3N4+Si+Zr.xy"),
    )

    preview = preview_import_batch(paths, _preset(), import_batch_id="batch-1")

    assert preview.files[0].layers_backing_to_surface == ("Zr",)
    assert preview.files[1].layers_backing_to_surface == ("Si3N4", "Si", "Zr")
    original = new_project()
    result = import_dataset_batch(original, preview)
    assert tuple(layer.name for layer in result.updated_project.datasets[1].structure.components[:3]) == (
        "Zr",
        "Si",
        "Si3N4",
    )
    assert original.datasets == ()
    assert original.measurement_preset is None
    assert result.updated_project.measurement_preset is preview.preset
    assert result.updated_project.ui_state.active_dataset_id == "P1"
    assert all(
        dataset.automation.import_batch_id == "batch-1"
        and dataset.automation.role is AutomaticRole.UNROUTED
        and dataset.automation.status is AutomaticStatus.PENDING
        and dataset.parameter_settings
        for dataset in result.updated_project.datasets
    )


def test_preview_uses_parent_folder_stack_for_exported_point_files(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "S300-1-260424-2 CrSiC+SiCMo+TaN"
    paths = (
        _curve(folder / "S300-1-260424-2 W2_exported.xy"),
        _curve(folder / "S300-1-260424-2 W02_exported.xy"),
    )

    preview = preview_import_batch(paths, _preset(), import_batch_id="batch-folder")

    assert tuple(
        (
            row.dataset_id_stem,
            row.layers_backing_to_surface,
            row.requires_substrate_choice,
        )
        for row in preview.files
    ) == (
        (
            "S300-1-260424-2 W2",
            ("CrSiC", "SiCMo", "TaN"),
            False,
        ),
        (
            "S300-1-260424-2 W02",
            ("CrSiC", "SiCMo", "TaN"),
            False,
        ),
    )

    result = import_dataset_batch(new_project(), preview)

    assert result.imported_dataset_ids == (
        "S300-1-260424-2 W2",
        "S300-1-260424-2 W02",
    )
    assert (
        tuple(
            tuple(layer.name for layer in dataset.structure.components[:3])
            for dataset in result.updated_project.datasets
        )
        == (("TaN", "SiCMo", "CrSiC"),) * 2
    )


def test_leftmost_si_requests_one_substrate_choice_per_structure_group(
    tmp_path: Path,
) -> None:
    paths = (
        _curve(tmp_path / "P1 Si+Zr.xy"),
        _curve(tmp_path / "P2 Si+Zr.xy"),
    )

    preview = preview_import_batch(paths, _preset(), import_batch_id="batch-2")

    groups = {item.substrate_group_id for item in preview.files}
    assert len(groups) == 1
    assert all(item.requires_substrate_choice for item in preview.files)
    group_id = next(iter(groups))
    result = import_dataset_batch(new_project(), preview, {group_id: "Al2O3"})
    assert all(dataset.structure.backing.name == "Al2O3" for dataset in result.updated_project.datasets)


def test_bad_filename_and_bad_data_do_not_block_valid_files(tmp_path: Path) -> None:
    valid = _curve(tmp_path / "good Zr.xy")
    missing_stack = _curve(tmp_path / "missing-stack.xy")
    unreadable = tmp_path / "bad Zr.xy"
    unreadable.write_text("not numeric\n", encoding="utf-8")

    preview = preview_import_batch(
        (missing_stack, valid, unreadable),
        _preset(),
        import_batch_id="batch-3",
    )
    result = import_dataset_batch(new_project(), preview)

    assert result.imported_dataset_ids == ("missing-stack", "good")
    assert len(result.failures) == 1
    assert {Path(item.source_path).name for item in result.failures} == {
        "bad Zr.xy",
    }


def test_all_failures_leave_project_and_measurement_preset_unchanged(
    tmp_path: Path,
) -> None:
    invalid = tmp_path / "missing-stack.xy"
    invalid.parent.mkdir(parents=True, exist_ok=True)
    invalid.write_text("not numeric\n", encoding="utf-8")
    project = new_project()
    preview = preview_import_batch((invalid,), _preset(), import_batch_id="batch-4")

    result = import_dataset_batch(project, preview)

    assert result.updated_project is project
    assert result.imported_dataset_ids == ()
    assert result.updated_project.measurement_preset is None
    assert "retry" in result.failures[0].recovery_action


def test_batch_allocates_duplicate_ids_and_uses_each_files_column_mapping(
    tmp_path: Path,
) -> None:
    paths = tuple(_curve(tmp_path / directory / "sample Zr.xy") for directory in ("a", "b"))
    mapping = DataColumnMapping(1, 0)
    preview = preview_import_batch(paths, _preset(), import_batch_id="batch-5")

    result = import_dataset_batch(
        new_project(),
        preview,
        column_mappings={str(paths[1]): mapping},
    )

    assert result.imported_dataset_ids == ("sample", "sample-2")
    assert tuple(dataset.column_mapping for dataset in result.updated_project.datasets) == (
        DataColumnMapping(),
        mapping,
    )
    assert result.updated_project.ui_state.active_dataset_id == "sample"


def test_unexpected_file_error_does_not_block_later_files(
    tmp_path: Path,
    monkeypatch,
) -> None:
    paths = (
        _curve(tmp_path / "first Zr.xy"),
        _curve(tmp_path / "second Zr.xy"),
    )
    preview = preview_import_batch(paths, _preset(), import_batch_id="batch-6")
    from xrr_fitter.services import datasets

    original = datasets._automatic_dataset

    def fail_first(project, row, batch_preview, backing_token, column_mapping):
        if row.source_path == str(paths[0]):
            raise RuntimeError("file-specific failure")
        return original(
            project,
            row,
            batch_preview,
            backing_token,
            column_mapping,
        )

    monkeypatch.setattr(datasets, "_automatic_dataset", fail_first)

    result = import_dataset_batch(new_project(), preview)

    assert result.imported_dataset_ids == ("second",)
    assert result.failures[0].message == "RuntimeError: file-specific failure"


def test_import_into_completed_joint_project_invalidates_previous_joint_results(
    tmp_path: Path,
) -> None:
    prior = final_fit_result(replace(fit_candidate(), ranking_objective=1.0))
    original = replace(
        project(
            dataset_project("first", result=prior),
            dataset_project("second", result=prior),
        ),
        batch_mode="joint",
    )
    preview = preview_import_batch(
        (_curve(tmp_path / "third Zr.xy"),),
        _preset(),
        import_batch_id="batch-7",
    )

    result = import_dataset_batch(original, preview)

    assert result.imported_dataset_ids == ("third",)
    assert result.failures == ()
    assert all(
        dataset.last_valid_result is None and dataset.checkpoint is None for dataset in result.updated_project.datasets
    )
    assert original.datasets[0].last_valid_result is prior


def test_batch_import_reads_the_angle_column_the_way_the_preset_declares(
    tmp_path: Path,
) -> None:
    """约定跟着 ``MeasurementPreset`` 走，两条导入分支都得照它读。

    ``import_angle_offset_deg`` 已经在 preset 里了——两者是同一类「这台仪器输出的角度列
    该怎么解释」的声明，分开放会让批量导入只认得其中一半。掠射角源文件走一遍导入，得到
    的散射角必须整段翻倍；同一份文件按 ``"two_theta"`` 读则原样。

    两个文件覆盖 ``_import_preview_row`` 的两条分支：文件名带材料栈的走
    ``_automatic_dataset``，不带的走无结构直读。
    """
    paths = (_unnamed_curve(tmp_path / "P1 Zr.xy"), _unnamed_curve(tmp_path / "bare_run.xy"))
    incident = replace(_preset(), angle_convention="theta")

    theta = import_dataset_batch(
        new_project(),
        preview_import_batch(paths, incident, import_batch_id="batch-theta"),
    ).updated_project
    plain = import_dataset_batch(
        new_project(),
        preview_import_batch(paths, _preset(), import_batch_id="batch-plain"),
    ).updated_project

    assert theta.measurement_preset.angle_convention == "theta"
    assert [dataset.angle_convention for dataset in theta.datasets] == ["theta", "theta"]
    assert [dataset.angle_convention for dataset in plain.datasets] == ["two_theta", "two_theta"]
    for incident_dataset, plain_dataset in zip(theta.datasets, plain.datasets, strict=True):
        assert incident_dataset.fit_range_two_theta_deg == tuple(
            2.0 * value for value in plain_dataset.fit_range_two_theta_deg
        )


def test_batch_import_rejects_a_preset_convention_that_contradicts_the_named_axis(
    tmp_path: Path,
) -> None:
    """``xy_bytes`` 的表头写明角度列是 2θ；按入射角预设读它是矛盾。

    两条导入分支都必须把它报成导入失败，而不是把已声明的 2θ 再翻倍。
    """
    paths = (_curve(tmp_path / "P1 Zr.xy"), _curve(tmp_path / "bare_run.xy"))
    incident = replace(_preset(), angle_convention="theta")

    result = import_dataset_batch(
        new_project(),
        preview_import_batch(paths, incident, import_batch_id="batch-theta"),
    )

    assert result.imported_dataset_ids == ()
    assert result.updated_project.datasets == ()
    assert [failure.source_path for failure in result.failures] == [str(path) for path in paths]
    assert all("angle_convention=theta" in failure.message for failure in result.failures)


def test_the_default_preset_convention_stays_two_theta() -> None:
    assert _preset().angle_convention == "two_theta"


def test_parent_stack_applies_to_point_files_without_sample_prefix(tmp_path) -> None:
    folder = tmp_path / "S300 CrSiC+SiCMo+TaN"
    paths = (_curve(folder / "W2_exported.xy"), _curve(folder / "W02.xy"))
    preview = preview_import_batch(paths, _preset())

    assert [row.layers_backing_to_surface for row in preview.files] == [("CrSiC", "SiCMo", "TaN")] * 2
    assert [row.dataset_id_stem for row in preview.files] == ["S300 W2", "S300 W02"]
    result = import_dataset_batch(new_project(), preview)
    assert not result.failures
    assert [layer.name for layer in result.updated_project.datasets[0].structure.components[:3]] == [
        "TaN",
        "SiCMo",
        "CrSiC",
    ]


def test_stack_only_folder_applies_to_exported_point_files(tmp_path) -> None:
    path = _curve(tmp_path / "CrSiC+SiCMo+TaN" / "W02_exported.xy")

    row = preview_import_batch((path,), _preset()).files[0]

    assert row.dataset_id_stem == "W02"
    assert row.layers_backing_to_surface == ("CrSiC", "SiCMo", "TaN")


def test_nested_data_folder_inherits_nearest_declared_stack_folder(tmp_path) -> None:
    paths = (
        _curve(tmp_path / "S300 CrSiC+SiCMo+TaN" / "exports" / "W02_exported.xy"),
        _curve(tmp_path / "Si3N4+Si+Zr" / "raw" / "S300-2.xy"),
    )

    preview = preview_import_batch(paths, _preset())

    assert (
        (preview.files[0].dataset_id_stem, preview.files[0].layers_backing_to_surface),
        (preview.files[1].dataset_id_stem, preview.files[1].layers_backing_to_surface),
    ) == (
        ("S300 W02", ("CrSiC", "SiCMo", "TaN")),
        ("S300-2", ("Si3N4", "Si", "Zr")),
    )


def test_explicit_file_stack_takes_priority_over_folder_default(tmp_path) -> None:
    path = _curve(tmp_path / "P1 Si3N4+Si+Zr" / "P1 TaN+Zr.xy")
    row = preview_import_batch((path,), _preset()).files[0]
    assert row.dataset_id_stem == "P1"
    assert row.layers_backing_to_surface == ("TaN", "Zr")


def test_whitespace_around_stack_separators_does_not_discard_layers(tmp_path) -> None:
    row = preview_import_batch((tmp_path / "sample Si3N4 + Si + Zr.xy",), _preset()).files[0]
    assert row.layers_backing_to_surface == ("Si3N4", "Si", "Zr")
    assert row.dataset_id_stem == "sample"


def test_point_suffix_is_not_misidentified_as_a_material(tmp_path) -> None:
    paths = (tmp_path / "sample W2_exported.xy", tmp_path / "scan 20260916.xy")
    preview = preview_import_batch(paths, _preset())
    assert all(not row.layers_backing_to_surface for row in preview.files)


def test_scan_date_stem_inherits_folder_stack_without_becoming_a_material(tmp_path) -> None:
    path = _curve(tmp_path / "CrSiC+SiCMo+TaN" / "scan 20260916.xy")

    row = preview_import_batch((path,), _preset()).files[0]

    assert row.dataset_id_stem == "scan 20260916"
    assert row.layers_backing_to_surface == ("CrSiC", "SiCMo", "TaN")
