"""Joint roughness scans through moving, shared and locked geometry bounds."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.joint_solvers import solve_joint
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterReference, ParameterSetting, SharingRule
from xrr_fitter.services import fitting


def _shared_backing_problem():
    free = {"component.0.thickness_a", "backing.roughness_a"}
    config = replace(FitConfig.fast(1701), local_workers=1, scale_prior_enabled=False)
    initial = compile_fit_problem(prepared_data(), simple_structure(), InstrumentSpec(footprint_mode="none"), config)
    settings = tuple(
        ParameterSetting(
            item.name,
            item.initial,
            item.lower,
            item.upper,
            freedom=ParameterFreedom.from_locked(item.name not in free),
        )
        for item in initial.parameter_definitions
    )
    member = compile_fit_problem(initial.data, initial.structure, initial.instrument, config, settings)
    rule = SharingRule(
        "shared-backing-roughness",
        (ParameterReference("left", "backing.roughness_a"), ParameterReference("right", "backing.roughness_a")),
    )
    return compile_joint_problem(("left", "right"), (member, member), (rule,))


def test_joint_roughness_profile_reports_physical_angstroms_from_the_joint_objective() -> None:
    """共享粗糙度的联合 profile：横轴是物理 Å、最低点是精确的零，最小值就是联合最优目标。"""
    problem = _shared_backing_problem()
    solved = solve_joint(problem, np.full(len(problem.global_variables), 0.5), 200, None)
    progress = []

    (profile,) = fitting._joint_profiles(
        problem, solved.unit_vector, names=("shared-backing-roughness",), progress=progress.append
    )

    member = fitting.scatter_joint_vector(problem, solved.unit_vector)[0]
    physical = fitting.values_by_name(problem.problems[0], member)["backing.roughness_a"]
    assert profile.name == "shared-backing-roughness"
    assert profile.interval_kind == "loss_support"
    assert np.min(profile.values) == 0.0
    assert physical in profile.values
    assert np.isclose(np.min(profile.objectives), solved.evaluation.objective, rtol=1e-6)
    assert [(item.stage, item.completed, item.total) for item in progress] == [("profile", 0, 1), ("profile", 1, 1)]


def test_shared_profile_scans_fixed_angstrom_slices_when_the_common_cap_moves(monkeypatch):
    problem = _shared_backing_problem()
    vector = np.array([0.37, 0.4, 0.51])
    name = "shared-backing-roughness"
    original = fitting._joint_physical_value(problem, 1, vector)
    attempted, verified = [], []
    build = fitting.fixed_roughness_options

    def track(coordinate, *args):
        options = build(coordinate, *args)
        solve = options["coordinate_solver"]

        def record(point, index, fixed):
            solved = solve(point, index, fixed)
            if index is not None:
                target = coordinate.reported(point)
                attempted.append(target)
                if solved is not None:
                    local = fitting.scatter_joint_vector(problem, coordinate.decode(solved[0]))
                    for member, unit in zip(problem.problems, local, strict=True):
                        actual = fitting.values_by_name(member, unit)["backing.roughness_a"]
                        assert actual == pytest.approx(target, abs=1e-8)
                    verified.append(target)
            return solved

        return options | {"coordinate_solver": record}

    monkeypatch.setattr(fitting, "fixed_roughness_options", track)
    (profile,) = fitting._joint_profiles(problem, vector, names=(name,))

    definition = next(d for d in problem.problems[0].parameter_definitions if d.name == "backing.roughness_a")
    grid = np.linspace(definition.lower, definition.upper, problem.problems[0].config.profile_steps)
    assert np.any(np.isclose(profile.values, original))
    # Publication deliberately omits disconnected runs beyond infeasible probes.
    assert all(np.any(np.isclose(attempted, point)) for point in grid), attempted
    assert len(set(verified)) >= 3
    assert np.count_nonzero(np.isfinite(profile.objectives)) >= 3


def test_four_shared_members_reach_a_slice_above_every_initial_cap():
    local = _shared_backing_problem().problems[0]
    ids = ("a", "b", "c", "d")
    rule = SharingRule("shared", tuple(ParameterReference(key, "backing.roughness_a") for key in ids))
    problem = compile_joint_problem(ids, (local,) * len(ids), (rule,))
    vector = fitting.initial_joint_vector(problem)
    vector[[0, 2, 3, 4]] += [0, 0.01, 0.005, -0.018]
    options = fitting._joint_scan_options(problem, vector, 1, 20, None)
    trial = options["center_unit"].copy()
    trial[1] = 17.0 / 50.0
    assert np.isinf(options["objective"](trial))
    solution = options["coordinate_solver"](trial, 1, trial[1])

    assert solution is not None
    point, converged = solution
    assert converged
    assert options["value_mapper"](point) == pytest.approx(17.0)
    assert np.isfinite(options["objective"](point))
    for index in (0, 2, 3, 4):
        values = fitting.values_by_name(local, np.array([point[index], 1.0]))
        assert values["backing.roughness_a"] >= 17.0


def _two_interface_problem(*, lock_thickness=False, share_top=False):
    base = _shared_backing_problem().problems[0]
    top, backing = "component.0.roughness_a", "backing.roughness_a"
    allowed = {top, backing}
    if not lock_thickness:
        allowed.add("component.0.thickness_a")
    cap = float(np.nextafter(0.49 * base.structure.components[0].thickness_a, 0.0))
    settings = []
    for item in base.parameter_definitions:
        collapsed = lock_thickness and item.name == backing
        settings.append(
            ParameterSetting(
                item.name,
                cap if collapsed else item.initial,
                cap if collapsed else 1.0 if item.name == top else item.lower,
                item.upper,
                freedom=ParameterFreedom.from_locked(item.name not in allowed),
            )
        )
    member = compile_fit_problem(base.data, base.structure, base.instrument, base.config, tuple(settings))
    ids = ("left", "right")
    rules = tuple(
        SharingRule(name, tuple(ParameterReference(key, name) for key in ids))
        for name in ((top, backing) if share_top else (backing,))
    )
    return compile_joint_problem(ids, (member, member), rules)


@pytest.mark.parametrize("share_top", [False, True])
def test_projecting_thickness_keeps_other_roughness_in_angstroms_at_start(share_top):
    problem = _two_interface_problem(share_top=share_top)
    vector = fitting.initial_joint_vector(problem)
    index = 2
    options = fitting._joint_scan_options(problem, vector, index, 1, None)
    point = options["center_unit"].copy()
    point[index] = 17.0 / 50.0
    # A one-evaluation budget exposes the actual feasible start before any steps.
    projected, converged = options["coordinate_solver"](point, index, point[index])
    assert not converged
    for axis, variable in enumerate(problem.global_variables):
        if variable.members[0].parameter_name == "component.0.roughness_a":
            assert fitting._joint_physical_value(problem, axis, projected) == pytest.approx(2.0, abs=1e-10)


def test_locked_thickness_at_exact_roughness_floor_has_one_feasible_value():
    problem = _two_interface_problem(lock_thickness=True)
    vector = fitting.initial_joint_vector(problem)
    options = fitting._joint_scan_options(problem, vector, 1, 30, None)
    trial = options["center_unit"].copy()
    assert trial[1] == 0.0
    assert np.isfinite(options["objective"](trial))
    with np.errstate(divide="raise", invalid="raise"):
        point, _ = options["coordinate_solver"](trial, 1, 0.0)
    assert np.isfinite(options["objective"](point))
    trial[1] = 0.01
    assert np.isinf(options["objective"](trial))
    assert options["coordinate_solver"](trial, 1, trial[1]) is None


def test_cancel_during_shared_profile_bound_search_stops_before_optimization():
    problem = _shared_backing_problem()
    vector = fitting.initial_joint_vector(problem)
    calls = 0

    def cancelled():
        nonlocal calls
        calls += 1
        return calls >= 5

    options = fitting._joint_scan_options(problem, vector, 1, 20, cancelled)
    trial = options["center_unit"].copy()
    trial[1] = 17.0 / 50.0
    with pytest.raises(InterruptedError, match="cancelled"):
        options["coordinate_solver"](trial, 1, trial[1])
    assert calls == 5
