from __future__ import annotations

from dataclasses import replace
from importlib import import_module
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.fit.joint_problem import compile_joint_problem
from xrr_fitter.fit.joint_solvers import solve_joint
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.fitting import FitConfig, SearchBudget
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting


def _api():
    return import_module("xrr_fitter.fit.local_search")


def test_declared_start_uses_compiled_values():
    from xrr_fitter.evaluation import encode_physical_vector
    from xrr_fitter.fit.direct_refinement import declared_start

    problem = _problem()
    np.testing.assert_array_equal(declared_start(problem), encode_physical_vector(problem, {}))


@pytest.mark.parametrize("different", ["budget", "final_seed_count"])
def test_joint_requires_a_common_solve_budget_not_a_common_master_seed(different):
    left, right = _problem(seed=701), _problem(seed=702)
    keys = ("left", "right")
    compile_joint_problem(keys, (left, right), ())
    values = {"budget": replace(right.config.budget, local_min_nfev=80), "final_seed_count": 1}
    config = replace(right.config, **{different: values[different]})
    with pytest.raises(ValueError, match="joint.*budget"):
        compile_joint_problem(keys, (left, replace(right, config=config)), ())


def test_strategy_preserves_legacy_identity_but_binds_explicit_intent():
    from xrr_fitter.fit.checkpoint import checkpoint_identity
    from xrr_fitter.model.provenance import _identity_sha256

    original = _problem()
    # Recorded from 1948d8d with this fixture, before strategy fields existed.
    expected = "b08ee3a91a1a102dae75537ff83ef436df3d651bdaf81fbbf128cde9a11b887f"
    assert checkpoint_identity(original).config_fingerprint == expected
    assert _identity_sha256(original.config) == "c511f6ff52bd76e240f74137206fa55e973721dc5d98de162fa6bb84240f39b1"
    local = replace(original, config=replace(original.config, manual_strategy="local"))
    assert checkpoint_identity(local).config_fingerprint != expected
    assert _identity_sha256(local.config) != _identity_sha256(original.config)


@pytest.mark.parametrize("locked", [False, True])
def test_local_search_publishes_one_real_candidate_without_global_or_checkpoint(monkeypatch, locked):
    from xrr_fitter.fit import pipeline

    problem = _fixed_problem() if locked else _problem()
    monkeypatch.setattr(pipeline, "_advance_stage_a", lambda *a, **kw: pytest.fail("unexpected stage A"))
    progress = []
    result = pipeline.run_fit_search(
        pipeline.FitSearchRequest("sample", problem, strategy="local"),
        progress=progress.append,
        checkpoint=lambda _: pytest.fail("unexpected global checkpoint"),
    )
    assert tuple(summary.stage for summary in result.stage_summaries) == ("local",)
    assert result.skipped_stages == () and not result.terminated_early
    assert len(result.candidates) == 1
    winner = result.best_candidate
    assert winner.candidate_id == "local-0"
    assert winner.search_evidence[0].optimizer_nfev == winner.nfev
    assert progress[-1].preview_model_normalized is not None


def test_locked_direct_refinement_is_one_evaluation():
    from xrr_fitter.fit import pipeline

    request = pipeline.FitSearchRequest("fixed", _fixed_problem(), strategy="local")
    winner = pipeline.run_fit_search(request).best_candidate
    assert winner.nfev == 1
    assert winner.stop_reason == "no_free_parameters"


def test_local_search_honors_cancellation_before_solving():
    from xrr_fitter.fit import pipeline

    with pytest.raises(_api().SearchCancelled):
        pipeline.run_fit_search(
            pipeline.FitSearchRequest("sample", _problem(), strategy="local"), cancelled=lambda: True
        )


def _problem(*, seed: int = 701, scale_prior: bool = False):
    config = replace(
        FitConfig.fast(seed),
        budget=SearchBudget(0, 0, 12, 2, 1),
        local_workers=1,
        scale_prior_enabled=scale_prior,
    )
    return compile_fit_problem(
        prepared_data(size=48),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        config,
    )


def _fixed_problem(*, scale_prior: bool = False):
    problem = _problem(scale_prior=scale_prior)
    settings = tuple(
        ParameterSetting(
            definition.name,
            definition.initial,
            definition.initial,
            definition.initial,
            freedom=ParameterFreedom.FIXED,
        )
        for definition in problem.parameter_definitions
    )
    return compile_fit_problem(
        problem.data,
        problem.structure,
        problem.instrument,
        problem.config,
        settings,
    )


def _zero_background_problem():
    data = prepared_data(size=48, two_theta_deg=np.linspace(0.1, 5.2, 48))
    structure, instrument = simple_structure(), InstrumentSpec(footprint_mode="none")
    config = replace(FitConfig.fast(701), scale_prior_enabled=False)
    base = compile_fit_problem(data, structure, instrument, config)
    settings = tuple(
        ParameterSetting(item.name, 0.0, 0.0, 0.1)
        if item.name == "instrument.background"
        else ParameterSetting(item.name, item.initial, item.lower, item.upper, freedom=ParameterFreedom.FIXED)
        for item in base.parameter_definitions
    )
    problem = compile_fit_problem(data, structure, instrument, config, settings)
    # Positive background only worsens the fit to observations below the zero-background prediction.
    observed = 0.9 * _api().evaluate_vector(problem, np.zeros(1)).model_normalized
    data = replace(data, intensity_normalized=observed, intensity_raw=observed * data.normalization)
    return compile_fit_problem(data, structure, instrument, config, settings)


def test_local_solver_reports_its_iteration_evaluation_and_step_length() -> None:
    """信赖域求解器要自报迭代数、评估数和实际步长。

    ``least_squares(method="trf")`` 不暴露信赖域半径，所以"步长"只能取真正走过的那一步：
    相邻两次回调之间 ‖x_k − x_{k-1}‖。第一次回调没有上一步可比，必须留 ``None`` 而不是 0
    ——0 会在界面上读成"求解器卡住了"。迭代数取雅可比调用次数，因为 trf 每迭代算一次 J。
    """
    api = _api()
    observed: list[tuple[int, int, float | None]] = []

    api.solve_local(
        _problem(),
        np.asarray([0.4] * len(_problem().variables)),
        max_nfev=12,
        callback_interval=1,
        iteration_callback=lambda _v, iteration, nfev, step: observed.append((iteration, nfev, step)),
    )

    assert len(observed) >= 2, f"solver reported {len(observed)} iterations"
    assert observed[0][2] is None
    assert all(step is not None and step >= 0.0 for _i, _n, step in observed[1:])
    evaluations = [nfev for _i, nfev, _s in observed]
    assert evaluations == list(range(1, len(observed) + 1))
    iterations = [iteration for iteration, _n, _s in observed]
    assert iterations == sorted(iterations)


def test_local_solver_reduces_objective_deterministically() -> None:
    api = _api()
    problem = _problem()
    start = np.full(len(problem.variables), 0.72)

    first = api.solve_local(problem, start, max_nfev=24)
    second = api.solve_local(problem, start, max_nfev=24)

    assert first.evaluation.valid
    assert first.evaluation.objective <= api.evaluate_vector(problem, start).objective
    np.testing.assert_array_equal(first.unit_vector, second.unit_vector)
    assert first.evaluation.objective == second.evaluation.objective
    assert first.stop_reason == second.stop_reason
    assert first.nfev == second.nfev


def test_local_solver_reports_function_evaluation_budget_exhaustion() -> None:
    api = _api()
    problem = _problem()
    start = np.full(len(problem.variables), 0.72)

    result = api.solve_local(problem, start, max_nfev=1)

    assert result.evaluation.valid
    assert result.nfev == 1
    assert result.stop_reason == "max_nfev"


def test_local_solver_retains_budget_reason_when_restoring_boundary_start() -> None:
    api = _api()
    problem = _zero_background_problem()
    start = np.zeros(1)

    result = api.solve_local(problem, start, max_nfev=1)

    np.testing.assert_array_equal(result.unit_vector, start)
    assert result.evaluation.valid
    assert result.nfev == 1
    assert result.stop_reason == "local_objective_increased:max_nfev"


def test_joint_solver_retains_budget_reason_when_restoring_boundary_start() -> None:
    member = _zero_background_problem()
    problem = compile_joint_problem(("left", "right"), (member, member), ())
    start = np.zeros(2)

    result = solve_joint(problem, start, 1, None)

    np.testing.assert_array_equal(result.unit_vector, start)
    assert result.evaluation.valid
    assert result.nfev == 1
    assert result.objective_increased is True
    assert result.converged is False
    assert result.stop_reason == "local_objective_increased:max_nfev"


@pytest.mark.parametrize("joint", (False, True))
def test_converged_solver_projects_active_bound_without_losing_the_boundary_optimum(monkeypatch, joint):
    member = _zero_background_problem()
    problem = compile_joint_problem(("left", "right"), (member, member), ()) if joint else member
    size = 2 if joint else 1
    solver = import_module("xrr_fitter.fit.joint_solvers") if joint else _api()
    # TRF keeps its iterates strictly feasible even when the optimum is exactly zero.
    monkeypatch.setattr(
        solver,
        "least_squares",
        lambda *_args, **_kwargs: SimpleNamespace(
            x=np.full(size, 1e-10),
            active_mask=-np.ones(size, dtype=int),
            message="ftol",
            nfev=2,
            status=2,
            success=True,
        ),
    )
    start = np.zeros(size)
    result = solve_joint(problem, start, 40, None) if joint else solver.solve_local(problem, start, max_nfev=40)

    np.testing.assert_array_equal(result.unit_vector, start)
    assert result.evaluation.valid
    assert result.stop_reason == "ftol:active_bound_projection"
    if joint:
        assert result.converged and not result.objective_increased


@pytest.mark.parametrize("joint", (False, True))
def test_converged_solver_reports_an_exact_active_bound_that_evaluates_equal(monkeypatch, joint):
    member = _zero_background_problem()
    problem = compile_joint_problem(("left", "right"), (member, member), ()) if joint else member
    size = 2 if joint else 1
    solver = import_module("xrr_fitter.fit.joint_solvers") if joint else _api()
    # An interior offset far below the model's resolution leaves the objective unchanged,
    # so it carries no information and the converged point is the exact bound.
    offset = np.full(size, 1e-300)
    evaluate = solver.evaluate_joint_vector if joint else _api().evaluate_vector
    assert evaluate(problem, offset).objective == evaluate(problem, np.zeros(size)).objective
    monkeypatch.setattr(
        solver,
        "least_squares",
        lambda *_args, **_kwargs: SimpleNamespace(
            x=offset,
            active_mask=-np.ones(size, dtype=int),
            message="ftol",
            nfev=2,
            status=2,
            success=True,
        ),
    )
    start = np.zeros(size)
    result = solve_joint(problem, start, 40, None) if joint else solver.solve_local(problem, start, max_nfev=40)

    np.testing.assert_array_equal(result.unit_vector, np.zeros(size))
    assert result.stop_reason == "ftol:active_bound_projection"


def test_active_bound_projection_keeps_each_bound_that_evaluates_no_worse() -> None:
    """一个活动坐标投影后变差，不能连带否决另一个打平的精确边界。

    TRF 把容差内的坐标都标成活动，包括最优值本来就在界内几个 ulp 的坐标。留出集 H2
    短程批量 W2：基底粗糙度 backing.roughness_a 停在 4e-18、relative_sigma 停在界内
    1.4e-13，两个都标成活动。只投影粗糙度时目标值不变，relative_sigma 投影到 0 目标值
    大 7e-16。旧代码整组投影、整组拒绝，粗糙度于是以 2.7e-17 Å 发布，质量门读成
    "贴零但剖面未解决"。
    """
    api = _api()
    unit = np.array([4.4e-18, 1.4e-13, 0.5])

    def evaluate(value):
        # Only the second coordinate's interior offset changes the evaluated objective.
        return SimpleNamespace(valid=True, objective=1.0 + (7e-16 if value[1] == 0.0 else 0.0))

    result = SimpleNamespace(status=2, message="ftol", active_mask=np.array([-1, -1, 0]))
    published, evaluation, reason = api.evaluated_solver_point(result, unit, evaluate)

    np.testing.assert_array_equal(published, np.array([0.0, 1.4e-13, 0.5]))
    assert evaluation.objective == 1.0
    assert reason == "ftol:active_bound_projection"


def test_local_solver_retains_the_start_when_scipy_returns_a_worse_objective(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    problem = _problem()
    start = np.full(len(problem.variables), 0.4)
    worse = np.full(len(problem.variables), 0.9)
    start_evaluation = api.evaluate_vector(problem, start)
    worse_evaluation = api.evaluate_vector(problem, worse)
    assert start_evaluation.valid and worse_evaluation.valid
    assert worse_evaluation.objective > start_evaluation.objective

    monkeypatch.setattr(
        api,
        "least_squares",
        lambda *_args, **_kwargs: SimpleNamespace(
            x=worse,
            message="synthetic worse result",
            nfev=7,
            status=2,
            active_mask=np.zeros(worse.size, dtype=int),
        ),
    )

    result = api.solve_local(problem, start, max_nfev=8)

    np.testing.assert_array_equal(result.unit_vector, start)
    assert result.evaluation.objective == start_evaluation.objective
    assert result.stop_reason == "local_objective_increased"
    assert result.nfev == 7


def test_local_solver_passes_an_analytic_jacobian_to_scipy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    problem = _problem()
    start = np.full(len(problem.variables), 0.55)
    system_calls = 0
    original_system = api.least_squares_system

    def audited_system(problem_value, unit_value):
        nonlocal system_calls
        system_calls += 1
        return original_system(problem_value, unit_value)

    def fake_least_squares(fun, x0, *, jac, **kwargs):
        del kwargs
        x = np.asarray(x0, dtype=float)
        residual = np.asarray(fun(x), dtype=float)
        analytic = np.asarray(jac(x), dtype=float)
        step = 1e-6
        finite = np.column_stack(
            [
                (fun(x + np.eye(x.size)[index] * step) - fun(x - np.eye(x.size)[index] * step)) / (2.0 * step)
                for index in range(x.size)
            ]
        )
        np.testing.assert_allclose(analytic, finite, rtol=2e-4, atol=2e-7)
        return SimpleNamespace(
            x=x,
            fun=residual,
            message="captured analytic jacobian",
            nfev=1,
            success=True,
            status=1,
            optimality=0.0,
            active_mask=np.zeros(x.size, dtype=int),
        )

    monkeypatch.setattr(api, "least_squares_system", audited_system)
    monkeypatch.setattr(api, "least_squares", fake_least_squares)

    result = api.solve_local(problem, start, max_nfev=5)

    assert result.nfev == 1
    assert result.stop_reason == "captured analytic jacobian"
    assert system_calls > 0


def test_local_solver_scales_trust_region_steps_from_the_analytic_jacobian(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    problem = _problem()
    start = np.full(len(problem.variables), 0.55)
    captured: dict[str, object] = {}

    def fake_least_squares(_fun, x0, **kwargs):
        captured.update(kwargs)
        return SimpleNamespace(
            x=np.asarray(x0, dtype=float),
            message="captured trust-region scaling",
            nfev=1,
            status=1,
            active_mask=np.zeros(len(x0), dtype=int),
        )

    monkeypatch.setattr(api, "least_squares", fake_least_squares)

    api.solve_local(problem, start, max_nfev=5)

    assert captured["x_scale"] == "jac"


def test_local_residual_and_jacobian_append_the_analytic_scale_prior_row() -> None:
    api = _api()
    problem = replace(_problem(scale_prior=True), scale_prior_center=1.0)
    unit = np.full(len(problem.variables), 0.6)

    residual = api.local_residual(problem, unit)
    jacobian = api.local_jacobian(problem, unit)

    fitted_count = int(np.count_nonzero(problem.data.fit_mask))
    assert residual.shape == (fitted_count + 1,)
    assert jacobian.shape == (fitted_count + 1, len(problem.variables))
    scale_index = next(
        index for index, coordinate in enumerate(problem.variables) if coordinate.name == "instrument.scale"
    )
    nonzero = np.flatnonzero(np.abs(jacobian[-1]) > 1e-12)
    np.testing.assert_array_equal(nonzero, [scale_index])
    step = 1e-6
    plus = unit.copy()
    minus = unit.copy()
    plus[scale_index] += step
    minus[scale_index] -= step
    finite = (api.local_residual(problem, plus)[-1] - api.local_residual(problem, minus)[-1]) / (2.0 * step)
    assert jacobian[-1, scale_index] == pytest.approx(finite, rel=1e-5, abs=1e-8)


def test_local_solver_uses_external_soft_l1_weights_and_a_gaussian_prior(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    problem = replace(_problem(scale_prior=True), scale_prior_center=1.0)
    start = np.full(len(problem.variables), 0.55)

    def audited_solver(fun, x0, *, loss, **kwargs):
        del kwargs
        unit = np.asarray(x0, dtype=float)
        residual = np.asarray(fun(unit), dtype=float)
        rho = np.asarray(loss(residual**2), dtype=float)
        weights = problem.weights[problem.data.fit_mask]
        c_decades = problem.config.c_decades
        data_squared = residual[:-1] ** 2
        scaled = 1.0 + data_squared / c_decades**2

        np.testing.assert_allclose(
            rho[0, :-1],
            4.0 * weights**2 * (np.sqrt(scaled) - 1.0),
        )
        np.testing.assert_allclose(rho[1, :-1], 2.0 * weights**2 / c_decades**2 / np.sqrt(scaled))
        np.testing.assert_allclose(
            rho[2, :-1],
            -(weights**2 / c_decades**4) * scaled ** (-1.5),
        )
        np.testing.assert_allclose(rho[:, -1], (2.0 * residual[-1] ** 2, 2.0, 0.0))
        optimizer_objective = 0.5 * float(np.sum(rho[0])) / data_squared.size
        assert optimizer_objective == pytest.approx(
            api.evaluate_vector(problem, unit).objective,
            rel=1e-12,
            abs=1e-14,
        )
        return SimpleNamespace(
            x=unit,
            fun=residual,
            message="captured robust loss",
            nfev=1,
            success=True,
            status=1,
            optimality=0.0,
            active_mask=np.zeros(unit.size, dtype=int),
        )

    monkeypatch.setattr(api, "least_squares", audited_solver)

    result = api.solve_local(problem, start, max_nfev=5)

    assert result.nfev == 1


def test_local_solver_polls_cancellation_inside_scipy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    problem = _problem()
    start = np.full(len(problem.variables), 0.5)
    polls = 0

    def cancelled() -> bool:
        nonlocal polls
        polls += 1
        return polls >= 3

    def exercising_solver(fun, x0, **kwargs):
        del kwargs
        for _ in range(8):
            fun(np.asarray(x0, dtype=float))
        pytest.fail("solver returned after cancellation")

    monkeypatch.setattr(api, "least_squares", exercising_solver)

    with pytest.raises(api.SearchCancelled, match="cancel"):
        api.solve_local(problem, start, max_nfev=100, cancelled=cancelled)

    assert polls == 3


@pytest.mark.parametrize(
    "start",
    [
        pytest.param(np.asarray(0.5), id="scalar"),
        pytest.param(np.zeros((1, 8)), id="matrix"),
        pytest.param(np.zeros(7), id="wrong-width"),
        pytest.param(np.full(8, np.nan), id="nonfinite"),
        pytest.param(np.full(8, -0.01), id="below-unit-bounds"),
        pytest.param(np.full(8, 1.01), id="above-unit-bounds"),
    ],
)
def test_local_solver_rejects_invalid_unit_starts(start: np.ndarray) -> None:
    api = _api()

    with pytest.raises(ValueError, match="start|unit|shape|finite|bounds"):
        api.solve_local(_problem(), start, max_nfev=5)


def test_local_solver_evaluates_a_no_free_parameter_problem_once() -> None:
    api = _api()
    problem = _fixed_problem()

    result = api.solve_local(problem, np.empty(0), max_nfev=5)

    assert result.evaluation.valid
    assert result.stop_reason == "no_free_parameters"
    assert result.nfev == 1
    np.testing.assert_array_equal(result.unit_vector, np.empty(0))


def test_fit_search_preserves_fully_locked_lineage_through_stage_e() -> None:
    pipeline = import_module("xrr_fitter.fit.pipeline")

    result = pipeline.run_fit_search(pipeline.FitSearchRequest("fixed", _fixed_problem()))

    assert tuple(summary.stage for summary in result.stage_summaries) == (
        "A",
        "B",
        "C",
        "D",
        "E",
    )
    final = tuple(candidate for candidate in result.candidates if candidate.candidate_id.startswith("E-"))
    assert tuple(candidate.candidate_id for candidate in final) == (
        "E-0",
        "E-1",
        "E-2",
        "E-3",
    )
    assert all(candidate.stop_reason == "no_free_parameters" for candidate in final)
    assert all(candidate.unit_vector.size == 0 for candidate in final)
    assert result.best_candidate in final


def test_local_solver_propagates_unexpected_evaluation_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    sentinel = RuntimeError("unexpected evaluator failure")

    def fail(*_args, **_kwargs):
        raise sentinel

    monkeypatch.setattr(api, "evaluate_vector", fail)

    with pytest.raises(RuntimeError, match="unexpected evaluator failure") as captured:
        api.solve_local(
            _problem(),
            np.full(8, 0.5),
            max_nfev=5,
        )

    assert captured.value is sentinel


def test_invalid_local_residual_and_jacobian_are_finite_and_shape_compatible() -> None:
    api = _api()
    problem = _problem()
    # Default compilation excludes nonpositive angles; explicitly inject this
    # invalid domain to retain coverage of the evaluator's infeasible barrier.
    definitions = tuple(
        replace(item, lower=-0.1) if item.name == "instrument.angle_offset_deg" else item
        for item in problem.parameter_definitions
    )
    problem = replace(problem, parameter_definitions=definitions)
    invalid = np.zeros(len(problem.variables))

    residual = api.local_residual(problem, invalid)
    jacobian = api.local_jacobian(problem, invalid)

    fitted_count = int(np.count_nonzero(problem.data.fit_mask))
    assert residual.shape == (fitted_count,)
    assert jacobian.shape == (fitted_count, len(problem.variables))
    np.testing.assert_array_equal(residual, np.full(fitted_count, 1e6))
    np.testing.assert_array_equal(jacobian, np.zeros_like(jacobian))
    assert np.all(np.isfinite(residual))
    assert np.all(np.isfinite(jacobian))


def test_locked_scale_has_a_zero_local_prior_jacobian_row() -> None:
    api = _api()
    problem = replace(_fixed_problem(scale_prior=True), scale_prior_center=1.0)

    residual = api.local_residual(problem, np.empty(0))
    jacobian = api.local_jacobian(problem, np.empty(0))

    fitted_count = int(np.count_nonzero(problem.data.fit_mask))
    assert residual.shape == (fitted_count + 1,)
    assert jacobian.shape == (fitted_count + 1, 0)
    assert jacobian[-1].size == 0
