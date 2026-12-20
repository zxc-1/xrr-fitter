from __future__ import annotations

from dataclasses import replace

import pytest
from tests.support.model_cases import (
    dataset_project,
    final_fit_result,
    fit_candidate,
    project,
)
from tests.unit.services.test_automatic_joint import FIT_GROUP_ID, _prefit
from tests.unit.services.test_automatic_periodic_sharing import BLOCK, DIRECT_BLOCK, MO, SI, _periodic

from xrr_fitter.model.automation import (
    AutomaticRole,
    AutomaticStatus,
    DatasetAutomation,
)
from xrr_fitter.model.parameters import ParameterSetting, ParameterValue
from xrr_fitter.model.structure import (
    GradientLayerSpec,
    LayerSpec,
    MaterialSpec,
    PeriodicBlock,
    StructureSpec,
)
from xrr_fitter.services.materials import automatic_structure
from xrr_fitter.services.results import summarize_automatic_results


def _parameter(name: str, value: float) -> ParameterValue:
    if name.endswith("sld_real_a2"):
        return ParameterValue(name, value, -150e-6, 150e-6)
    if name.endswith("sld_imag_a2"):
        return ParameterValue(name, value, 0.0, 20e-6)
    if name.endswith("density_scale"):
        return ParameterValue(name, value, 0.2, 1.2)
    if name.endswith("roughness_a"):
        return ParameterValue(name, value, 0.0, 100.0)
    return ParameterValue(name, value, 2.0, 2e5)


def _point(
    dataset_id: str,
    *,
    thicknesses: tuple[float, ...],
    direct_sld: float | None = None,
    passed: bool,
):
    # CrSiC is valid chemistry; unknown composition needs an unparseable token.
    tokens = ("Si3N4", "custom-alloy") if len(thicknesses) == 2 else ("Zr",)
    structure, settings = automatic_structure(tokens, "Al2O3")
    parameters = []
    for index, (layer, thickness) in enumerate(zip(structure.components, thicknesses, strict=True)):
        prefix = f"component.{index}"
        parameters.extend(
            (
                _parameter(f"{prefix}.thickness_a", thickness),
                _parameter(f"{prefix}.roughness_a", 3.0),
                _parameter(
                    f"{prefix}.density_scale",
                    1.0 if layer.material.sld_override_a2 is not None else 0.9,
                ),
            )
        )
        if layer.material.sld_override_a2 is not None:
            parameters.extend(
                (
                    _parameter(
                        f"{prefix}.sld_real_a2",
                        20e-6 if direct_sld is None else direct_sld,
                    ),
                    _parameter(f"{prefix}.sld_imag_a2", 0.0),
                )
            )
    candidate = replace(
        fit_candidate(f"{dataset_id}-candidate"),
        parameters=tuple(parameters),
    )
    status = AutomaticStatus.PASSED if passed else AutomaticStatus.REVIEW
    automation = DatasetAutomation(
        import_batch_id="batch-1",
        fit_group_id="group-1",
        role=AutomaticRole.JOINT,
        status=status,
        statistics_member=passed,
        reason=None if passed else "synthetic quality failure",
    )
    return replace(
        dataset_project(dataset_id, result=final_fit_result(candidate)),
        structure=structure,
        parameter_settings=settings,
        automation=automation,
    )


def _fitted_project(*points):
    return project(*points)


def test_periodic_structures_report_status_without_per_layer_rows() -> None:
    """A pending periodic block has no candidate to show during GUI refresh."""
    dataset = replace(
        dataset_project("periodic"),
        structure=StructureSpec(
            MaterialSpec("Air", None, None, 0.0j),
            (
                PeriodicBlock(
                    "Mo/Si",
                    (
                        LayerSpec("Mo", MaterialSpec("Mo", "Mo", 10.28), 28.0),
                        LayerSpec("Si", MaterialSpec("Si", "Si", 2.329), 42.0),
                    ),
                    repeats=20,
                ),
            ),
            MaterialSpec("Si", "Si", 2.329),
        ),
        automation=DatasetAutomation(
            import_batch_id="batch-1",
            role=AutomaticRole.UNROUTED,
            status=AutomaticStatus.PENDING,
        ),
    )

    summary = summarize_automatic_results(project(dataset), "batch-1")

    assert (
        len(summary.datasets),
        summary.datasets[0].dataset_id,
        summary.datasets[0].status,
        summary.datasets[0].layers,
        summary.uniformity,
    ) == (1, "periodic", AutomaticStatus.PENDING, (), ())


def _periodic_point(index, *, group=FIT_GROUP_ID, member=True, review=False, **options):
    prepared = _periodic(index, **options)
    dataset = prepared.updated_dataset
    automation = replace(
        dataset.automation,
        fit_group_id=group,
        status=AutomaticStatus.REVIEW if review else AutomaticStatus.PASSED,
        statistics_member=member and not review,
        reason="profiles_skipped" if review else None,
    )
    return replace(dataset, automation=automation, last_valid_result=_prefit(prepared, 1.0).fit_result)


def test_pending_automatic_group_does_not_project_a_previous_manual_candidate():
    point = _periodic_point(0)
    pending = DatasetAutomation(import_batch_id="new", role=AutomaticRole.UNROUTED, status=AutomaticStatus.PENDING)
    point = replace(point, automation=pending, last_valid_result=final_fit_result(fit_candidate("previous")))
    summary = summarize_automatic_results(project(point), "new")
    assert summary.datasets[0].layers == ()
    assert summary.uniformity == ()


def test_periodic_uniformity_counts_each_qualified_point_once_per_base_layer() -> None:
    points = tuple(
        _periodic_point(i, settings=(ParameterSetting("component.0.layer.0.thickness_a", 26.0 + i, 20.0, 50.0),))
        for i in range(5)
    )
    value = project(*points, _periodic_point(5, review=True), _periodic_point(6, member=False))

    summary = summarize_automatic_results(value, "batch")

    assert [len(dataset.layers) for dataset in summary.datasets] == [2] * 7
    assert [(item.layer_path, item.material_name, item.count) for item in summary.uniformity] == [
        ("component.0.layer.0", "Mo", 5),
        ("component.0.layer.1", "Si", 5),
    ]
    mo, si = summary.uniformity
    assert (mo.mean_thickness_a, mo.population_std_a, si.mean_thickness_a) == pytest.approx((28.0, 2**0.5, 42.0))
    assert (mo.repeats, mo.drift_target) == (20, "thickness")
    first, second = summary.datasets[0].layers
    assert (first.thickness_a, first.roughness_a, second.roughness_a) == pytest.approx((26.0, 2.0, 3.0))
    assert (first.repeats, first.drift_target) == (20, "thickness")
    assert (first.top_roughness_a, second.top_roughness_a) == (pytest.approx(1.0), None)


def test_periodic_uniformity_separates_groups_blocks_and_same_material_sublayers() -> None:
    pair = replace(BLOCK, layers=(SI, replace(SI, thickness_a=32.0)), drift=None)
    cap = (MO, DIRECT_BLOCK)
    left = _periodic_point(0, block=pair, cap=cap)
    right = _periodic_point(1, block=pair, cap=cap, group="other")

    summary = summarize_automatic_results(project(left, right))

    paths = ("component.0", "component.1.layer.0", "component.1.layer.1", "component.2.layer.0", "component.2.layer.1")
    assert [(row.fit_group_id, row.layer_path) for row in summary.uniformity] == [
        (group, path) for group in (FIT_GROUP_ID, "other") for path in paths
    ]
    cap, mo, direct, first, second = summary.datasets[0].layers
    assert (cap.repeats, mo.repeats, first.drift_target) == (None, 20, None)
    assert (direct.fitted_density_g_cm3, direct.sld_real_a2) == (None, pytest.approx(20e-6))
    assert (first.thickness_a, second.thickness_a) == pytest.approx((42.0, 32.0))


def test_periodic_tables_distinguish_base_cell_and_top_interface(qtbot) -> None:
    from xrr_fitter.gui.results.automatic import AutomaticPointLayerTable, AutomaticUniformityTable

    points = AutomaticPointLayerTable()
    uniformity = AutomaticUniformityTable()
    summary = summarize_automatic_results(project(_periodic_point(0)))
    for table in (points, uniformity):
        qtbot.addWidget(table)
        table.project_summary(summary)
        assert table.rowCount() == 2
        assert [table.item(i, table.columnCount() - 3).text() for i in range(2)] == [
            "component.0.layer.0",
            "component.0.layer.1",
        ]
        assert table.item(0, table.columnCount() - 2).text() == "20"
        assert "基准单元" in table.item(0, table.columnCount() - 1).text()
    assert points.item(0, 5).text() == "2"
    assert points.item(0, 11).text() == "1"
    assert points.item(1, 11).text() == ""

    flat = summarize_automatic_results(project(_point("p1", thicknesses=(90.0,), passed=True)))
    points.project_summary(flat)
    uniformity.project_summary(flat)
    assert (points.columnCount(), uniformity.columnCount()) == (11, 9)


def test_mixed_gradient_refresh_checks_whole_stack_before_reading_old_layer_values():
    dataset = _point("edited", thicknesses=(90.0,), passed=False)
    gradient = GradientLayerSpec("gradient", 2e-6, 4e-6, 20.0)
    edited = replace(dataset, structure=replace(dataset.structure, components=(BLOCK, gradient)))

    summary = summarize_automatic_results(project(edited))

    assert summary.datasets[0].status is AutomaticStatus.REVIEW
    assert not summary.datasets[0].layers
    assert not summary.uniformity


def test_automatic_dataset_without_structure_reports_status_without_raising() -> None:
    """An imported dataset may await structure initialization during GUI refresh."""
    dataset = replace(
        dataset_project("uninitialized"),
        structure=None,
        automation=DatasetAutomation(
            import_batch_id="batch-1",
            role=AutomaticRole.UNROUTED,
            status=AutomaticStatus.PENDING,
        ),
    )

    summary = summarize_automatic_results(project(dataset), "batch-1")

    assert (
        len(summary.datasets),
        summary.datasets[0].dataset_id,
        summary.datasets[0].status,
        summary.datasets[0].layers,
        summary.uniformity,
    ) == (1, "uninitialized", AutomaticStatus.PENDING, (), ())


def test_known_and_unknown_material_results_do_not_confuse_mass_density() -> None:
    value = _fitted_project(
        _point("p1", thicknesses=(90.0, 100.0), direct_sld=24e-6, passed=True),
    )

    summary = summarize_automatic_results(value, "batch-1")

    known, unknown = summary.datasets[0].layers
    assert unknown.material_name == "custom-alloy"
    assert unknown.sld_real_a2 == pytest.approx(24e-6)
    assert (
        known.fitted_density_g_cm3,
        unknown.nominal_density_g_cm3,
        unknown.fitted_density_g_cm3,
        unknown.density_note,
        unknown.electron_density_a3,
    ) == (
        pytest.approx(known.nominal_density_g_cm3 * known.density_scale),
        None,
        None,
        "配比未知，无法换算",
        pytest.approx(unknown.sld_real_a2 / 2.8179403262e-5),
    )


def test_uniformity_uses_only_passed_members_and_population_standard_deviation() -> None:
    value = _fitted_project(
        _point("p1", thicknesses=(90.0,), passed=True),
        _point("p2", thicknesses=(100.0,), passed=True),
        _point("p3", thicknesses=(500.0,), passed=False),
    )

    item = summarize_automatic_results(value, "batch-1").uniformity[0]

    assert (
        item.count,
        item.mean_thickness_a,
        item.population_std_a,
        item.cv_percent,
        item.relative_range_percent,
    ) == (
        2,
        95.0,
        5.0,
        pytest.approx(5.0 / 95.0 * 100.0),
        pytest.approx(10.0 / 95.0 * 100.0),
    )
