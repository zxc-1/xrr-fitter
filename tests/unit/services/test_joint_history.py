from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterReference, ParameterSetting, SharingRule


def test_joint_history_requires_all_contributors():
    from xrr_fitter.services.joint_history import group_eligible

    members = ("p1", "p2")
    assert group_eligible(members, {"p1", "p2"}, complete=True)
    assert not group_eligible(members, {"p1"}, complete=True)
    assert not group_eligible(members, {"p1", "p2"}, complete=False)
    assert not group_eligible(("p1", "p1"), {"p1"}, complete=True)


def test_joint_start_preserves_explicit_shared_value_and_reports_conflict():
    from xrr_fitter.services.joint_history import build_joint_start

    current = {
        "p1": {"density": 1.0, "roughness": 3.0},
        "p2": {"density": 0.9, "roughness": 3.0},
    }
    sources = {
        "p1": {"density": "user", "roughness": "default"},
        "p2": {"density": "default", "roughness": "default"},
    }
    result = build_joint_start(
        current,
        sources,
        shared={"density": ("p1", "p2"), "roughness": ("p1", "p2")},
        history={"density": 0.95, "roughness": 2.5},
    )
    assert result.values["p1"]["density"] == 1.0
    assert result.values["p2"]["density"] == 1.0
    assert result.values["p1"]["roughness"] == 2.5
    assert result.values["p2"]["roughness"] == 2.5
    assert result.conflicts == ()


def test_joint_start_reports_conflicting_explicit_shared_values():
    from xrr_fitter.services.joint_history import build_joint_start

    result = build_joint_start(
        {"p1": {"density": 1.0}, "p2": {"density": 0.9}},
        {"p1": {"density": "user"}, "p2": {"density": "user"}},
        shared={"density": ("p1", "p2")},
        history={"density": 0.95},
    )
    assert result.values["p1"]["density"] == 1.0
    assert result.values["p2"]["density"] == 0.9
    assert result.conflicts[0].parameter == "density"
    assert result.conflicts[0].values == (("p1", 1.0), ("p2", 0.9))


def test_joint_start_does_not_treat_result_or_legacy_sources_as_manual_or_historical_defaults():
    from xrr_fitter.services.joint_history import build_joint_start

    result = build_joint_start(
        {"p1": {"density": 1.0}, "p2": {"density": 0.9}},
        {"p1": {"density": None}, "p2": {"density": "result"}},
        shared={"density": ("p1", "p2")},
        history={"density": 0.7},
    )

    assert result.values == {"p1": {"density": 1.0}, "p2": {"density": 0.9}}
    assert result.conflicts == ()


def test_joint_start_uses_one_manual_value_for_the_shared_physical_coordinate():
    from xrr_fitter.services.joint_history import build_joint_start

    result = build_joint_start(
        {"p1": {"roughness": 3.0}, "p2": {"roughness": 5.0}},
        {"p1": {"roughness": "default"}, "p2": {"roughness": "user"}},
        shared={"roughness": ("p1", "p2")},
        history={},
    )

    assert result.values["p1"]["roughness"] == 5.0
    assert result.values["p2"]["roughness"] == 5.0
    assert result.conflicts == ()


def test_custom_joint_only_encodes_consistent_manual_members():
    from xrr_fitter.services.joint_history import custom_joint_vector

    current = {"one": {"a": 1.0}, "two": {"b": 0.9}}
    variables = (("scale", (("one", "a"), ("two", "b"))),)
    sources = {"one": {"a": "default"}, "two": {"b": "user"}}
    assert custom_joint_vector(current, sources, variables, encode=dict) == {"one": {"a": 0.9}, "two": {"b": 0.9}}
    sources["one"]["a"] = "user"
    with pytest.raises(ValueError, match=r"scale: one/a=1, two/b=0.9"):
        custom_joint_vector(current, sources, variables, encode=pytest.fail)


def _sparse_shared_scale():
    config = replace(FitConfig.fast(1701), local_workers=1, scale_prior_enabled=False)
    base = compile_fit_problem(prepared_data(), simple_structure(), InstrumentSpec(footprint_mode="none"), config)
    target = "instrument.scale"
    settings = tuple(
        ParameterSetting(
            item.name,
            item.initial,
            item.lower,
            item.upper,
            freedom=ParameterFreedom.from_locked(item.name != target),
        )
        for item in base.parameter_definitions
    )
    local = compile_fit_problem(base.data, base.structure, base.instrument, config, settings)
    ids = ("left", "right")
    rule = SharingRule("shared-scale", tuple(ParameterReference(key, target) for key in ids))
    return compile_joint_problem(ids, (local, local), (rule,))


def test_custom_joint_start_uses_the_sparse_free_axis_after_locked_definitions():
    from xrr_fitter.fit.joint_sharing import (
        custom_joint_start_vector,
        initial_joint_vector,
        scatter_joint_vector,
    )
    from xrr_fitter.fit.joint_solvers import solve_joint

    problem = _sparse_shared_scale()
    (variable,) = problem.global_variables
    (coordinate,) = problem.problems[0].variables
    assert variable.name == "shared-scale"
    assert coordinate.parameter_index > 0
    initial = initial_joint_vector(problem)
    local_vectors = {key: np.array([0.23]) for key in problem.dataset_ids}

    started = custom_joint_start_vector(problem, local_vectors, initial)
    scattered = scatter_joint_vector(problem, started)
    solved = solve_joint(problem, started, 1, None)

    np.testing.assert_allclose(started, [0.23])
    np.testing.assert_allclose(scattered, [[0.23], [0.23]])
    assert solved.evaluation.valid


def test_legacy_joint_marker_uses_project_fit_config_without_joint_problem_fields(monkeypatch):
    from xrr_fitter.model.fitting import FitConfig
    from xrr_fitter.services import fitting

    config = FitConfig.fast(901)
    project = SimpleNamespace(fit_config=config)
    prepared = (
        SimpleNamespace(
            problem=SimpleNamespace(config=config),
            updated_dataset=SimpleNamespace(checkpoint=None),
        ),
    )

    assert fitting._optional_custom_joint_start(prepared, SimpleNamespace(name="joint"), project) is None
    assert fitting._optional_custom_joint_start(prepared, SimpleNamespace(name="joint")) is None

    custom = replace(config, batch_fit_mode="custom-joint", manual_strategy="local")
    project = SimpleNamespace(fit_config=custom)
    sentinel = object()
    monkeypatch.setattr(fitting, "_custom_joint_start", lambda *_args: sentinel)
    assert fitting._optional_custom_joint_start(prepared, SimpleNamespace(name="joint"), project) is sentinel
