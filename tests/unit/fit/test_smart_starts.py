from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.evaluation import encode_physical_vector, values_by_name
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.fit.smart_starts import smart_physical_starts
from xrr_fitter.model.fitting import FitConfig, SearchBudget
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.model.structure import LayerSpec, PeriodicBlock, StructureSpec


def _problem(settings=()):
    config = replace(FitConfig.fast(809), budget=SearchBudget(0, 0, 12, 2, 1), local_workers=1)
    return compile_fit_problem(
        prepared_data(size=48),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        config,
        parameter_settings=tuple(settings),
    )


def test_smart_physical_starts_are_bounded_deduplicated_and_keep_declared_axes(monkeypatch):
    from xrr_fitter.fit import smart_starts

    problem = _problem()
    declared = values_by_name(problem, encode_physical_vector(problem, {}))
    physical = dict(declared, **{"component.0.thickness_a": 45.0})
    duplicate = dict(physical)
    monkeypatch.setattr(
        smart_starts,
        "thickness_feature_starts",
        lambda _problem, _baseline: tuple(
            encode_physical_vector(problem, values)
            for values in (
                physical,
                duplicate,
                dict(declared, **{"component.0.thickness_a": 70.0}),
                dict(declared, **{"component.0.thickness_a": 95.0}),
            )
        ),
    )
    monkeypatch.setattr(smart_starts, "_has_corroborated_thickness", lambda _problem: True)

    starts = smart_physical_starts(problem, declared, limit=2)

    assert len(starts) == 2
    decoded = tuple(values_by_name(problem, start) for start in starts)
    np.testing.assert_allclose([item["component.0.thickness_a"] for item in decoded], [45.0, 70.0])
    assert all(item["instrument.scale"] == declared["instrument.scale"] for item in decoded)


def test_smart_physical_starts_do_not_replace_manual_or_fixed_thickness(monkeypatch):
    from xrr_fitter.fit import smart_starts

    manual_name = "component.0.thickness_a"
    manual = ParameterSetting(manual_name, 31.0, 2.0, 200000.0, initial_source="user")
    fixed = ParameterSetting(
        "component.0.roughness_a", 2.0, 2.0, 2.0, freedom=ParameterFreedom.FIXED, initial_source="user"
    )
    problem = _problem((manual, fixed))
    declared = values_by_name(problem, encode_physical_vector(problem, {}))
    proposal = dict(declared, **{manual_name: 73.0})
    monkeypatch.setattr(
        smart_starts,
        "thickness_feature_starts",
        lambda *_args: (encode_physical_vector(problem, proposal),),
    )

    starts = smart_physical_starts(problem, declared, protected_names=(manual_name,))

    assert starts == ()


def test_user_initial_matching_declared_value_is_protected(monkeypatch):
    from xrr_fitter.fit import smart_starts

    name = "component.0.thickness_a"
    declared = _problem().structure.components[0].thickness_a
    setting = ParameterSetting(name, declared, 2.0, 200000.0, initial_source="user")
    problem = _problem((setting,))
    baseline = values_by_name(problem, encode_physical_vector(problem, {}))
    proposal = dict(baseline, **{name: declared * 2})
    monkeypatch.setattr(
        smart_starts,
        "thickness_feature_starts",
        lambda *_args: (encode_physical_vector(problem, proposal),),
    )
    monkeypatch.setattr(smart_starts, "_has_corroborated_thickness", lambda _problem: True)

    starts = smart_physical_starts(problem, baseline, protected_names=(name,))

    assert starts == ()


def test_prepared_user_initial_names_include_values_matching_defaults():
    from types import SimpleNamespace

    from xrr_fitter.services.fitting_phases.smart_starts import user_initial_names

    settings = (
        ParameterSetting("component.0.thickness_a", 20.0, 2.0, 200000.0, initial_source="user"),
        ParameterSetting("component.0.roughness_a", 2.0, 2.0, 200000.0, initial_source="default"),
    )
    prepared = SimpleNamespace(updated_dataset=SimpleNamespace(parameter_settings=settings))

    assert user_initial_names(prepared) == ("component.0.thickness_a",)


def test_smart_physical_starts_return_empty_when_feature_support_is_absent():
    problem = _problem()
    declared = values_by_name(problem, encode_physical_vector(problem, {}))

    assert smart_physical_starts(problem, declared) == ()


def test_periodic_bragg_start_scales_the_declared_cell_ratio_within_bounds(monkeypatch):
    from xrr_fitter.fit import smart_starts

    original = simple_structure()
    cell = (
        LayerSpec("A", original.components[0].material, 20.0),
        LayerSpec("B", original.components[0].material, 30.0),
    )
    structure = StructureSpec(original.fronting, (PeriodicBlock("cell", cell, 8),), original.backing)
    config = replace(FitConfig.fast(823), budget=SearchBudget(0, 0, 12, 2, 1), local_workers=1)
    problem = compile_fit_problem(prepared_data(size=48), structure, InstrumentSpec(footprint_mode="none"), config)
    baseline = values_by_name(problem, encode_physical_vector(problem, {}))
    monkeypatch.setattr(smart_starts, "_has_corroborated_thickness", lambda _problem: True)
    monkeypatch.setattr(smart_starts, "_periodic_bragg_periods", lambda _problem: (100.0,))

    starts = smart_physical_starts(problem, baseline, limit=2)

    assert len(starts) == 1
    values = values_by_name(problem, starts[0])
    assert values["component.0.layer.0.thickness_a"] == pytest.approx(40.0)
    assert values["component.0.layer.1.thickness_a"] == pytest.approx(60.0)


def test_periodic_bragg_start_preserves_manual_layer_and_rejects_isolated_peak(monkeypatch):
    from xrr_fitter.fit import smart_starts

    original = simple_structure()
    cell = (
        LayerSpec("A", original.components[0].material, 20.0),
        LayerSpec("B", original.components[0].material, 30.0),
    )
    structure = StructureSpec(original.fronting, (PeriodicBlock("cell", cell, 8),), original.backing)
    name = "component.0.layer.0.thickness_a"
    setting = ParameterSetting(name, 20.0, 2.0, 200000.0, initial_source="user")
    config = replace(FitConfig.fast(827), budget=SearchBudget(0, 0, 12, 2, 1), local_workers=1)
    problem = compile_fit_problem(
        prepared_data(size=48),
        structure,
        InstrumentSpec(footprint_mode="none"),
        config,
        parameter_settings=(setting,),
    )
    baseline = values_by_name(problem, encode_physical_vector(problem, {}))
    monkeypatch.setattr(smart_starts, "_periodic_bragg_periods", lambda _problem: (100.0,))

    assert smart_physical_starts(problem, baseline, protected_names=(name,)) == ()
    monkeypatch.setattr(smart_starts, "_periodic_bragg_periods", lambda _problem: ())
    assert smart_physical_starts(problem, baseline) == ()


def test_periodic_bragg_start_rejects_geometry_outside_layer_bounds(monkeypatch):
    from xrr_fitter.fit import smart_starts

    original = simple_structure()
    cell = (
        LayerSpec("A", original.components[0].material, 20.0),
        LayerSpec("B", original.components[0].material, 30.0),
    )
    structure = StructureSpec(original.fronting, (PeriodicBlock("cell", cell, 8),), original.backing)
    setting = ParameterSetting("component.0.layer.0.thickness_a", 20.0, 2.0, 30.0)
    config = replace(FitConfig.fast(829), budget=SearchBudget(0, 0, 12, 2, 1), local_workers=1)
    problem = compile_fit_problem(
        prepared_data(size=48),
        structure,
        InstrumentSpec(footprint_mode="none"),
        config,
        parameter_settings=(setting,),
    )
    baseline = values_by_name(problem, encode_physical_vector(problem, {}))
    monkeypatch.setattr(smart_starts, "_periodic_bragg_periods", lambda _problem: (100.0,))

    assert smart_physical_starts(problem, baseline) == ()


def test_isolated_peak_does_not_become_a_thickness_start():
    intensity = np.linspace(1000.0, 10.0, 64)
    intensity[35] *= 5.0
    problem = compile_fit_problem(
        prepared_data(size=64, intensity_raw=intensity),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        replace(FitConfig.fast(811), budget=SearchBudget(0, 0, 12, 2, 1), local_workers=1),
    )
    declared = values_by_name(problem, encode_physical_vector(problem, {}))

    assert smart_physical_starts(problem, declared) == ()


def _assert_smart_stage_history(result, local, problem):
    assert tuple(candidate.candidate_id for candidate in local.candidates) == ("local-0",)
    assert local.stage_summaries[-1].stage == "local"
    assert local.stage_summaries[-1].candidate_ids == ("local-0",)
    assert result.candidates[0].candidate_id == "local-0"
    assert tuple(summary.stage for summary in result.stage_summaries) == ("local", "multistart")
    assert result.stage_summaries[0].candidate_ids == ("local-0",)
    assert result.stage_summaries[1].candidate_ids[0] == "local-0"
    assert len(result.stage_summaries[1].candidate_ids) <= 4


def _assert_smart_candidate_budget(result, problem):
    maximum = max(
        problem.config.budget.local_min_nfev,
        problem.config.budget.local_nfev_per_parameter * (len(problem.variables) + 1),
    )
    assert all(candidate.nfev <= maximum for candidate in result.candidates)


def test_smart_single_search_keeps_local_single_and_adds_physical_start_in_multistart(monkeypatch):
    from xrr_fitter.fit import direct_refinement
    from xrr_fitter.fit.pipeline import FitSearchRequest
    from xrr_fitter.services import fitting

    problem = _problem()
    request = FitSearchRequest("sample", problem, strategy="smart")
    local_results = []

    def run_local_then_extend(request, *, run, extend, assess, compare_results, checkpoint=None, **options):
        local_request = replace(request, strategy="local")
        local = run(local_request, **options)
        local_results.append(local)
        return extend(local_request, local, **options)

    monkeypatch.setattr(fitting, "search_with_strategy", run_local_then_extend)
    physical = encode_physical_vector(problem, {"component.0.thickness_a": 45.0})
    expected_physical = values_by_name(problem, physical)["component.0.thickness_a"]
    monkeypatch.setattr(fitting, "smart_physical_starts", lambda *_args, **_kwargs: (physical,))
    seen_starts = []
    refine = direct_refinement.refine_start

    def capture_start(problem, start, **kwargs):
        seen_starts.append(values_by_name(problem, start)["component.0.thickness_a"])
        return refine(problem, start, **kwargs)

    monkeypatch.setattr(direct_refinement, "refine_start", capture_start)

    result = fitting._run_single_search(request)

    _assert_smart_stage_history(result, local_results[0], problem)
    assert len(seen_starts) <= 4
    assert seen_starts[1] == expected_physical
    assert result.best_candidate is not None
    assert result.provenance_sha256 is not None
    _assert_smart_candidate_budget(result, problem)


@pytest.mark.parametrize("history_hit", (True, False))
def test_history_hit_reserves_second_stage_slot_for_declared_start(monkeypatch, history_hit):
    from xrr_fitter.fit.pipeline import FitSearchRequest
    from xrr_fitter.services import fitting

    problem = _problem()
    request = FitSearchRequest("sample", problem, strategy="smart")
    history_initials = (("component.0.thickness_a", 43.0),) if history_hit else ()
    physical = encode_physical_vector(problem, {"component.0.thickness_a": 55.0})
    declared = encode_physical_vector(problem, {})
    captured = []

    def run_local_then_extend(request, *, run, extend, assess, compare_results, checkpoint=None, **options):
        local_request = replace(request, strategy="local")
        local = run(local_request, **options)
        return extend(local_request, local, **options)

    def capture_extension(stage, search, *, additional_starts=(), **_options):
        captured.extend(additional_starts)
        return search

    monkeypatch.setattr(fitting, "search_with_strategy", run_local_then_extend)
    monkeypatch.setattr(fitting, "extend_refinement", capture_extension)
    monkeypatch.setattr(fitting, "smart_physical_starts", lambda *_args, **_kwargs: (physical,))

    fitting._run_single_search(request, initials=history_initials, history_hit=history_hit)

    if history_hit:
        np.testing.assert_allclose(captured[0], declared)
        assert any(np.array_equal(start, physical) for start in captured)
    else:
        assert all(not np.array_equal(start, declared) for start in captured)
        assert len(captured) == 1
        np.testing.assert_allclose(captured[0], physical)


def test_history_hit_with_two_total_seeds_skips_zero_capacity_physical_starts(monkeypatch):
    from xrr_fitter.fit.pipeline import FitSearchRequest
    from xrr_fitter.services import fitting

    problem = _problem()
    problem = replace(problem, config=replace(problem.config, final_seed_count=2))
    request = FitSearchRequest("sample", problem, strategy="smart")
    declared = encode_physical_vector(problem, {})
    captured = []

    def run_local_then_extend(request, *, run, extend, assess, compare_results, checkpoint=None, **options):
        local_request = replace(request, strategy="local")
        local = run(local_request, **options)
        return extend(local_request, local, **options)

    def capture_extension(stage, search, *, additional_starts=(), **_options):
        captured.extend(additional_starts)
        return search

    monkeypatch.setattr(fitting, "search_with_strategy", run_local_then_extend)
    monkeypatch.setattr(fitting, "extend_refinement", capture_extension)

    fitting._run_single_search(request, history_hit=True)

    assert len(captured) == 1
    np.testing.assert_allclose(captured[0], declared)


def test_full_cross_check_budget_does_not_generate_unused_random_starts(monkeypatch):
    from types import SimpleNamespace

    from xrr_fitter.fit import direct_refinement

    problem = _problem()
    first = SimpleNamespace(unit_vector=encode_physical_vector(problem, {}))
    starts = tuple(encode_physical_vector(problem, {"component.0.thickness_a": t}) for t in (35, 45, 55))

    def unused(*args):
        pytest.fail("already have three additional starts")
        yield

    monkeypatch.setattr(direct_refinement, "additional_starts", unused)
    actual = direct_refinement._unique_cross_check_starts(problem, first, starts)
    np.testing.assert_array_equal(actual, starts)


def test_cross_check_excludes_original_local_start_after_optimization(monkeypatch):
    from types import SimpleNamespace

    from xrr_fitter.fit import direct_refinement

    problem = _problem()
    original = encode_physical_vector(problem, {"component.0.thickness_a": 35.0})
    alternative = encode_physical_vector(problem, {"component.0.thickness_a": 50.0})
    optimized = encode_physical_vector(problem, {"component.0.thickness_a": 42.0})
    first = SimpleNamespace(unit_vector=optimized)
    monkeypatch.setattr(direct_refinement, "additional_starts", lambda *_args: ())

    starts = direct_refinement._unique_cross_check_starts(
        problem, first, (original, alternative), tried_starts=(original,)
    )

    assert len(starts) == 1
    np.testing.assert_allclose(starts[0], alternative)


def test_smart_hot_history_still_seeds_the_first_local_candidate(monkeypatch):
    from xrr_fitter.fit.pipeline import FitSearchRequest
    from xrr_fitter.services import fitting

    problem = _problem()
    requested = 43.0
    seen = []
    from xrr_fitter.fit import direct_refinement

    solve = direct_refinement.solve_local

    def capture_start(problem, start, **kwargs):
        seen.append(values_by_name(problem, start)["component.0.thickness_a"])
        return solve(problem, start, **kwargs)

    monkeypatch.setattr(direct_refinement, "solve_local", capture_start)
    monkeypatch.setattr(
        fitting,
        "search_with_strategy",
        lambda request, *, run, extend, assess, compare_results, checkpoint=None, **options: run(
            replace(request, strategy="local"), **options
        ),
    )

    result = fitting._run_single_search(
        FitSearchRequest("sample", problem, strategy="smart"),
        initials=(("component.0.thickness_a", requested),),
    )

    assert seen == [requested]
    assert tuple(candidate.candidate_id for candidate in result.candidates) == ("local-0",)
    assert result.stage_summaries[0].stage == "local"


def test_manual_local_and_multistart_once_do_not_enable_smart_starts(monkeypatch):
    from xrr_fitter.fit.pipeline import FitSearchRequest
    from xrr_fitter.services import fitting

    problem = _problem()
    monkeypatch.setattr(fitting, "search_with_strategy", lambda request, **kwargs: kwargs["run"](request))
    monkeypatch.setattr(
        "xrr_fitter.fit.smart_starts.thickness_feature_starts",
        lambda *_args: pytest.fail("manual local must not build smart starts"),
    )

    local = fitting._run_single_search(FitSearchRequest("local", problem, strategy="local"))
    one_off = fitting._run_single_search(FitSearchRequest("once", problem, strategy="smart"), multistart_once=True)

    assert tuple(candidate.candidate_id for candidate in local.candidates) == ("local-0",)
    assert len(one_off.candidates) == problem.config.final_seed_count
