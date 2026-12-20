"""Periodic automatic sharing uses the declared cell, not the expanded stack."""

from dataclasses import replace

import numpy as np
import pytest
from tests.support.drift_cases import AIR, SILICON
from tests.support.model_cases import dataset_project, prepared_data
from tests.unit.services.test_automatic_joint import FIT_GROUP_ID, _fit_joint_group, _prefit

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.analysis.report import AnalysisRequest, run_analysis
from xrr_fitter.evaluation import encode_physical_vector, evaluate_model, values_by_name
from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.joint_roughness import SHARED_ROUGHNESS_TRANSFORM
from xrr_fitter.fit.joint_sharing import initial_joint_vector, scatter_joint_vector
from xrr_fitter.fit.pipeline import FitSearchRequest, extend_refinement, run_fit_search
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.analysis import ConfidenceClass
from xrr_fitter.model.automation import AutomaticRole, AutomaticStatus, DatasetAutomation
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterReference, ParameterSetting
from xrr_fitter.model.structure import (
    DriftSpec,
    GradientLayerSpec,
    LayerSpec,
    MaterialSpec,
    PeriodicBlock,
    StructureSpec,
)
from xrr_fitter.services import fitting
from xrr_fitter.services.fitting_phases import joint_selection, sharing
from xrr_fitter.services.fitting_phases.common import PreparedDatasetFit

MO = LayerSpec("Mo", MaterialSpec("Mo", "Mo", 10.28), 28.0, roughness_a=2.0)
SI = LayerSpec("Si", SILICON, 42.0, roughness_a=3.0)
DIRECT_SI = MaterialSpec("Si", None, None, 20e-6 + 1e-6j)
BLOCK = PeriodicBlock("Mo/Si", (MO, SI), 20, top_roughness_a=1.0, drift=DriftSpec("linear", "thickness", 0.001))
DIRECT_BLOCK = replace(BLOCK, layers=(MO, replace(SI, material=DIRECT_SI)))
LAB = InstrumentSpec(instrument_id="lab", footprint_mode="none")


def _periodic(index, block=BLOCK, *, cap=(), backing=SILICON, settings=(), instrument=LAB):
    dataset_id = f"P{index}"
    stack = StructureSpec(AIR, (*cap, block), backing, backing_roughness_a=2.0)
    config = replace(FitConfig.fast(17), local_workers=1, scale_prior_enabled=False)
    problem = compile_fit_problem(prepared_data(), stack, instrument, config, settings)
    dataset = replace(
        dataset_project(dataset_id),
        structure=stack,
        instrument=instrument,
        parameter_settings=settings,
        automation=DatasetAutomation("batch", FIT_GROUP_ID, AutomaticRole.JOINT, AutomaticStatus.REFINING),
    )
    return PreparedDatasetFit(dataset_id, index, dataset, problem)


def _rules(prepared, *, roughness=True):
    return sharing.automatic_sharing_rules(prepared, FIT_GROUP_ID, share_roughness=roughness)


def _shared_names(rules):
    return {rule.members[0].parameter_name for rule in rules}


@pytest.fixture
def five_points():
    return tuple(
        _periodic(i, replace(BLOCK, layers=(replace(MO, thickness_a=28.0 + i), SI)), cap=(SI,)) for i in range(5)
    )


def test_five_points_share_only_corresponding_cap_cell_and_interface_axes(five_points):
    ids = tuple(point.dataset_id for point in five_points)
    rules = _rules(five_points)
    material = {f"{path}.density_scale" for path in ("component.0", "component.1.layer.0", "component.1.layer.1")}
    interfaces = {
        "component.0.roughness_a",
        "component.1.top_roughness_a",
        "component.1.layer.0.roughness_a",
        "component.1.layer.1.roughness_a",
        "backing.roughness_a",
    }
    assert _shared_names(rules) == material | interfaces
    for rule in rules:
        name = rule.members[0].parameter_name
        assert rule.members == tuple(ParameterReference(owner, name) for owner in ids)
    assert joint_selection._material_only_rules(rules) == _rules(five_points, roughness=False)


def test_five_point_projection_keeps_thicknesses_and_dynamic_roughness_transforms(five_points):
    ids = tuple(point.dataset_id for point in five_points)
    joint = compile_joint_problem(ids, tuple(point.problem for point in five_points), _rules(five_points))
    roughness = tuple(v for v in joint.global_variables if v.transform == SHARED_ROUGHNESS_TRANSFORM)
    assert len(roughness) == 5
    projected = scatter_joint_vector(joint, initial_joint_vector(joint))
    for index, (problem, unit) in enumerate(zip(joint.problems, projected, strict=True)):
        values = values_by_name(problem, unit)
        assert (
            values["component.1.repeats"],
            values["component.1.layer.0.thickness_a"],
            values["component.1.layer.0.roughness_a"],
            values["component.1.top_roughness_a"],
        ) == pytest.approx((20, 28.0 + index, 2.0, 1.0))


def test_absorption_requires_release_at_every_point_of_that_path_only():
    name = "component.0.layer.1.sld_imag_a2"
    fixed = ParameterSetting(name, 1e-6, 0.0, 20e-6, ParameterFreedom.FIXED)
    restricted = ParameterSetting("component.0.layer.0.density_scale", 0.9, 0.8, 1.0)
    points = (
        _periodic(0, DIRECT_BLOCK, backing=DIRECT_SI),
        _periodic(1, DIRECT_BLOCK, backing=DIRECT_SI),
        _periodic(2, DIRECT_BLOCK, backing=DIRECT_SI, settings=(fixed, restricted)),
    )

    assert _shared_names(_rules(points, roughness=False)) == {
        "component.0.layer.1.sld_real_a2",
        "backing.sld_real_a2",
        "backing.sld_imag_a2",
    }


@pytest.mark.parametrize(
    "block",
    (
        replace(BLOCK, repeats=21),
        replace(BLOCK, layers=(SI, MO)),
        replace(BLOCK, top_roughness_a=None),
        replace(BLOCK, drift=DriftSpec("random", "thickness", 0.01)),
        replace(BLOCK, drift=DriftSpec("linear", "roughness", 0.001)),
        replace(BLOCK, layers=(replace(MO, material=replace(MO.material, bulk_density_g_cm3=10.0)), SI)),
        DIRECT_BLOCK,
    ),
    ids=("repeats", "order", "top", "drift-kind", "drift-target", "density", "material-mode"),
)
def test_incompatible_periodic_member_is_named_before_joint_compilation(block):
    points = (_periodic(0), _periodic(1, block))
    with pytest.raises(ValueError, match="P1"):
        _rules(points)


def test_explicit_sld_and_instrument_are_part_of_periodic_compatibility():
    first = _periodic(0, DIRECT_BLOCK, backing=DIRECT_SI)
    changed = replace(DIRECT_SI, sld_override_a2=23e-6 + 1e-6j)
    with pytest.raises(ValueError, match="P1"):
        _rules((first, _periodic(1, DIRECT_BLOCK, backing=changed)))
    with pytest.raises(ValueError, match="P2"):
        _rules((first, _periodic(2, DIRECT_BLOCK, backing=DIRECT_SI, instrument=replace(LAB, instrument_id="other"))))


def test_unsupported_gradient_in_mixed_stack_is_rejected():
    gradient = GradientLayerSpec("gradient", 2e-6, 4e-6, 20.0)
    with pytest.raises(ValueError, match="GradientLayerSpec"):
        _rules((_periodic(0, cap=(gradient,)), _periodic(1, cap=(gradient,))))


def test_isolation_cannot_bypass_group_compatibility():
    points = (_periodic(0), _periodic(1), _periodic(2, replace(BLOCK, repeats=21)))
    prefits = tuple(_prefit(point, 1.0) for point in points[:2])
    isolated = _prefit(points[2], 1.0, passed=False, reason="systematic residual")
    with pytest.raises(ValueError, match="P2"):
        joint_selection._validated_automatic_joint_inputs(points, (*prefits, isolated), FIT_GROUP_ID)


def test_retry_does_not_transfer_values_between_different_sld_declarations():
    points = tuple(_periodic(i, DIRECT_BLOCK, backing=DIRECT_SI) for i in range(2))
    donors = tuple(_prefit(point, 1.0) for point in points)
    accepted = joint_selection._accepted_material_values(donors, _rules(points, roughness=False))
    changed = replace(DIRECT_SI, sld_override_a2=23e-6 + 1e-6j)
    isolated = _periodic(2, DIRECT_BLOCK, backing=changed)
    locks = joint_selection._isolated_material_locks(isolated, accepted)
    assert "component.0.layer.1.sld_real_a2" in locks
    assert "backing.sld_real_a2" not in locks


def test_isolated_retry_keeps_silicon_cap_cell_and_backing_separate_after_roughness_release():
    paths = ("component.0", "component.1.layer.1", "backing")
    values = {f"{path}.sld_real_a2": (21 + i) * 1e-6 for i, path in enumerate(paths)}
    settings = tuple(ParameterSetting(name, value, 0.0, 150e-6) for name, value in values.items())
    cap = (replace(SI, material=DIRECT_SI),)
    points = tuple(_periodic(i, DIRECT_BLOCK, cap=cap, backing=DIRECT_SI, settings=settings) for i in range(2))
    rules = joint_selection._material_only_rules(_rules(points))
    donors = tuple(_prefit(point, 1.0) for point in points)
    accepted = joint_selection._accepted_material_values(donors, rules)
    isolated = _periodic(2, DIRECT_BLOCK, cap=cap, backing=DIRECT_SI)

    retry = joint_selection._locked_material_prepared(
        isolated, accepted, "isolated", compile_fit_problem=compile_fit_problem
    )

    locks = {setting.name: setting.initial for setting in retry.updated_dataset.parameter_settings if setting.locked}
    assert {name: locks[name] for name in values} == pytest.approx(values)
    assert not any(name.endswith("roughness_a") for name in locks)
    assert retry.updated_dataset.automation.role is AutomaticRole.ISOLATED_RETRY


def _preview_point(index=0, *, skip=True, systematic=False):
    """Fit one shared density against a noisy 20-cell curve with known truth."""
    point = _periodic(index)
    axis = "component.0.layer.0.density_scale"
    settings = tuple(
        ParameterSetting(d.name, d.initial, d.lower, d.upper, freedom=ParameterFreedom.from_locked(d.name != axis))
        for d in point.problem.parameter_definitions
        if not d.constrained
    )
    config = replace(point.problem.config, noise_model="gaussian", automatic_strategy="local", skip_profiles=skip)
    size = 120
    data = replace(
        prepared_data(size=size, two_theta_deg=np.linspace(0.15, 4.3, size)),
        intensity_sigma_normalized=np.full(size, 0.0001),
        intensity_sigma_raw=np.full(size, 0.1),
    )
    problem = compile_fit_problem(data, point.problem.structure, LAB, config, settings)
    model = evaluate_model(problem, encode_physical_vector(problem, {axis: 0.93})).model_normalized
    observed = model + np.random.default_rng(17 + index).normal(0.0, 0.0001, size)
    if systematic:
        observed += 0.001 * np.sin(data.two_theta_deg * 4)
    data = replace(data, intensity_normalized=observed, intensity_raw=observed * data.normalization)
    problem = compile_fit_problem(data, point.problem.structure, LAB, config, settings)
    return replace(point, problem=problem, updated_dataset=replace(point.updated_dataset, parameter_settings=settings))


def _multistart_preview(point):
    problem = point.problem
    request = FitSearchRequest(point.dataset_id, problem, strategy="local")
    search = extend_refinement(request, run_fit_search(request))
    result = run_analysis(AnalysisRequest(point.dataset_id, problem, search, bootstrap_enabled=False))
    decision = assess_automatic_quality(problem, result)
    return fitting.AutomaticPreparedResult(point, result, decision.passed, "; ".join(decision.reasons) or None)


@pytest.mark.parametrize("skip", [False, True], ids=["one-start", "one-start-and-skip"])
def test_local_prefits_missing_support_can_join_but_cannot_donate_material(skip):
    points = tuple(_preview_point(index, skip=skip) for index in range(2))
    prefits = tuple(fitting.fit_automatic_prepared_dataset(point) for point in points)
    rules = _rules(points, roughness=False)
    assert rules and all("insufficient_cluster_support" in item.reason for item in prefits)
    assert joint_selection._automatic_isolation_reasons(prefits, assess_automatic_quality) == (None, None)
    assert not any(item.passed for item in prefits)
    assert joint_selection._accepted_material_values(prefits, rules) == {}


def test_multistart_prefit_missing_only_profiles_can_join_as_preview():
    prefit = _multistart_preview(_preview_point())
    assert prefit.reason == "profiles_skipped"
    assert joint_selection._prefit_isolation_reason(prefit, assess_automatic_quality) is None
    assert not prefit.passed


def test_systematic_prefit_stays_isolated_and_lone_local_preview_cannot_pass():
    points = (_preview_point(), _preview_point(3, systematic=True))
    prefits = tuple(fitting.fit_automatic_prepared_dataset(point) for point in points)
    assert "systematic residual" in prefits[1].reason
    results = _fit_joint_group(points, prefits, assess_automatic_quality=assess_automatic_quality)
    assert [item.prepared.updated_dataset.automation.role for item in results] == [
        AutomaticRole.SINGLE,
        AutomaticRole.ISOLATED_RETRY,
    ]
    assert not any(item.passed for item in results)


def test_four_local_previews_reach_joint_solver_without_the_systematic_member():
    points = tuple(_preview_point(i, systematic=i == 3) for i in range(5))
    prefits = tuple(fitting.fit_automatic_prepared_dataset(point) for point in points)

    results = fitting.fit_automatic_joint_group(points, prefits, FIT_GROUP_ID)

    assert results[3].prepared.updated_dataset.automation.role is AutomaticRole.ISOLATED_RETRY
    assert "systematic residual" in results[3].reason
    assert not any(item.passed or item.prepared.updated_dataset.automation.statistics_member for item in results)
    members = ("P0", "P1", "P2", "P4")
    for index in (0, 1, 2, 4):
        _assert_joint_preview(results[index], members)


def _assert_joint_preview(item, members):
    assert item.prepared.updated_dataset.automation.role is AutomaticRole.JOINT
    assert item.fit_result.stage_summaries[0].stage == "local"
    report = item.fit_result.uncertainty
    assert tuple(member.dataset_id for member in report.member_residuals) == members
    assert report.parameter_members == (
        tuple(ParameterReference(owner, "component.0.layer.0.density_scale") for owner in members),
    )


@pytest.mark.parametrize(
    "change",
    [
        lambda r: replace(r, stage_summaries=()),
        lambda r: replace(r, stage_summaries=(replace(r.stage_summaries[0], stage="E"),)),
        lambda r: replace(r, stage_summaries=(replace(r.stage_summaries[0], search_evidence=()),)),
        lambda r: replace(r, stage_summaries=(replace(r.stage_summaries[0], stop_reasons=("max_nfev",)),)),
        lambda r: replace(r, candidates=(replace(r.best_candidate, search_evidence=()),)),
        lambda r: replace(r, candidates=(replace(r.best_candidate, stop_reason="solver failed"),)),
        lambda r: replace(r, candidates=(replace(r.best_candidate, parameters=r.best_candidate.parameters[::-1]),)),
        lambda r: replace(r, confidence=ConfidenceClass.MULTIPLE),
        lambda r: replace(r, uncertainty=replace(r.uncertainty, boundary_hits=r.uncertainty.correlation_names)),
    ],
    ids=("no-stage", "global", "no-stage-work", "wrong-stop", "no-work", "failed", "layout", "multiple", "boundary"),
)
def test_missing_support_never_excuses_inconsistent_local_evidence(change):
    prefit = fitting.fit_automatic_prepared_dataset(_preview_point())
    damaged = replace(prefit, fit_result=change(prefit.fit_result))
    assert joint_selection._prefit_isolation_reason(damaged, assess_automatic_quality) is not None


@pytest.mark.parametrize("reasons", [(), ("analysis_failed:count_weighting:FloatingPointError",)])
def test_failed_count_diagnostic_cannot_admit_a_preview(reasons):
    point = _preview_point()
    initial = point.problem
    unit = encode_physical_vector(initial, {"component.0.layer.0.density_scale": 0.93})
    model = evaluate_model(initial, unit).model_normalized
    counts = np.random.default_rng(17).poisson(model * 1e12).astype(float)
    data = replace(
        initial.data,
        intensity_raw=counts,
        intensity_normalized=counts / 1e12,
        normalization=1e12,
        intensity_sigma_normalized=None,
        intensity_sigma_raw=None,
    )
    config = replace(initial.config, noise_model="robust_log")
    problem = compile_fit_problem(data, initial.structure, LAB, config, point.updated_dataset.parameter_settings)
    prefit = fitting.fit_automatic_prepared_dataset(replace(point, problem=problem))
    assert joint_selection._prefit_isolation_reason(prefit, assess_automatic_quality) is None

    def fail_count_review(problem, result):
        decision = assess_automatic_quality(problem, result)
        return decision if decision.reasons else replace(decision, passed=False, reasons=reasons)

    assert joint_selection._prefit_isolation_reason(prefit, fail_count_review) is not None
    assert prefit.fit_result.classification_evidence == ("insufficient_cluster_support",)
