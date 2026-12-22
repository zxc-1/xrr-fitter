"""Replay single and joint DE across serial and concurrent evaluation paths.

Real SciPy calls exercise both the initial map and successive trial maps.
Trial energy order matters to stagnation, but it is *not* the ordering of the
final population: selection can keep an older member and promote the winner.
The returned energies are checked against fresh per-row forward calculations.

The flat-population rendezvous requires four simultaneous worker calls. Its
timeout is a deadlock guard, not a performance assertion about the host.
"""

from __future__ import annotations

import pickle
from dataclasses import replace
from importlib import import_module
from threading import Barrier, get_ident
from types import SimpleNamespace

import numpy as np
import pytest
from tests.support.model_cases import prepared_data, simple_structure
from tests.unit.fit.test_adaptive_joint_search import _joint_problem

from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit import joint_solvers
from xrr_fitter.fit.feature_grid import feature_grid_indices
from xrr_fitter.fit.local_search import SearchCancelled, StageSkipped
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.fitting import FitConfig, SearchBudget
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import ParameterFreedom, ParameterSetting
from xrr_fitter.services.parallel import OrderedTaskRunner


def _api():
    return import_module("xrr_fitter.fit.global_search")


def _problem(*, seed: int = 709):
    config = replace(
        FitConfig.fast(seed),
        budget=SearchBudget(1, 1, 8, 1, 1),
        local_workers=1,
        scale_prior_enabled=False,
    )
    base = compile_fit_problem(
        prepared_data(size=44),
        simple_structure(),
        InstrumentSpec(footprint_mode="none"),
        config,
    )
    target = "component.0.thickness_a"
    settings = tuple(
        ParameterSetting(
            definition.name,
            definition.initial,
            definition.lower if definition.name == target else definition.initial,
            definition.upper if definition.name == target else definition.initial,
            freedom=ParameterFreedom.from_locked(definition.name != target),
        )
        for definition in base.parameter_definitions
    )
    return compile_fit_problem(
        base.data,
        base.structure,
        base.instrument,
        base.config,
        settings,
    )


def _population() -> np.ndarray:
    return np.asarray([[0.05], [0.25], [0.45], [0.65], [0.85]], dtype=float)


def test_global_solver_counts_its_generations_and_evaluations_for_the_callback() -> None:
    """DE 的代数与函数评估数必须由求解器自己报，不能让上层从进度条反推。

    上层唯一知道的是"第几个 launch 完成了"，那是任务计数，不是求解器的迭代计数。要在界面
    上写"迭代次数 / 函数评估"，只有这里数得准：代数 = DE 回调次数，运行中评估数 = 目标函数
    被调用的次数。
    """
    api = _api()
    observed: list[tuple[int, int]] = []

    api.solve_global(
        _problem(),
        np.asarray([0.5]),
        population=_population(),
        seed=911,
        maxiter=3,
        generation_callback=lambda _xk, _best, generation, nfev: observed.append((generation, nfev)),
    )

    assert observed, "DE ran without ever reporting a generation"
    assert [generation for generation, _ in observed] == list(range(1, len(observed) + 1))
    evaluations = [nfev for _, nfev in observed]
    assert evaluations == sorted(evaluations)
    assert evaluations[0] >= len(_population())


def test_global_solver_replays_seed_population_and_trace_deterministically() -> None:
    api = _api()
    problem = _problem()
    population = _population()

    first = api.solve_global(
        problem,
        np.asarray([0.5]),
        population=population,
        seed=911,
        maxiter=1,
    )
    second = api.solve_global(
        problem,
        np.asarray([0.5]),
        population=population,
        seed=911,
        maxiter=1,
    )

    np.testing.assert_array_equal(first.unit_vector, second.unit_vector)
    np.testing.assert_array_equal(first.population, second.population)
    np.testing.assert_array_equal(first.population_energies, second.population_energies)
    assert first.trace == second.trace
    assert first.evaluation.objective == second.evaluation.objective
    assert not first.unit_vector.flags.writeable
    assert not first.population.flags.writeable
    assert not first.population_energies.flags.writeable


def test_global_solver_passes_explicit_population_and_fixed_scipy_options(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    population = _population()
    observed: dict[str, object] = {}

    def fake_differential_evolution(function, bounds, **kwargs):
        observed.update(kwargs)
        assert tuple(bounds) == ((0.0, 1.0),)
        objectives = np.asarray([function(row) for row in population])
        best = int(np.argmin(objectives))
        return SimpleNamespace(
            x=population[best],
            fun=float(objectives[best]),
            message="captured differential evolution",
            nfev=len(population),
            success=True,
            population=population,
            population_energies=objectives,
        )

    monkeypatch.setattr(api, "differential_evolution", fake_differential_evolution)

    result = api.solve_global(
        _problem(),
        np.asarray([0.5]),
        population=population,
        seed=919,
        maxiter=3,
    )

    np.testing.assert_array_equal(observed["init"], population)
    assert observed["updating"] == "deferred"
    assert observed["polish"] is False
    assert observed["workers"] == 1
    assert observed["seed"] == 919
    assert result.nfev == len(population)
    np.testing.assert_array_equal(
        result.population_energies,
        np.asarray(result.trace[: len(population)]),
    )


def test_global_solver_polls_cancellation_inside_scipy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    polls = 0

    def cancelled() -> bool:
        nonlocal polls
        polls += 1
        return polls >= 4

    def exercising_solver(function, bounds, **kwargs):
        del bounds, kwargs
        for row in _population():
            function(row)
        pytest.fail("global solver returned after cancellation")

    monkeypatch.setattr(api, "differential_evolution", exercising_solver)

    with pytest.raises(api.SearchCancelled, match="cancel"):
        api.solve_global(
            _problem(),
            np.asarray([0.5]),
            population=_population(),
            seed=929,
            maxiter=10,
            cancelled=cancelled,
        )

    assert polls == 4


@pytest.mark.parametrize(
    ("start", "population"),
    [
        pytest.param(np.asarray(0.5), _population(), id="scalar-start"),
        pytest.param(np.asarray([[0.5]]), _population(), id="matrix-start"),
        pytest.param(np.asarray([np.nan]), _population(), id="nonfinite-start"),
        pytest.param(np.asarray([-0.1]), _population(), id="start-below-unit-bounds"),
        pytest.param(np.asarray([0.5]), np.zeros(5), id="population-not-matrix"),
        pytest.param(np.asarray([0.5]), np.zeros((5, 2)), id="population-wrong-width"),
        pytest.param(np.asarray([0.5]), np.zeros((4, 1)), id="population-too-small"),
        pytest.param(
            np.asarray([0.5]),
            np.asarray([[0.1], [0.3], [np.nan], [0.7], [0.9]]),
            id="population-nonfinite",
        ),
        pytest.param(
            np.asarray([0.5]),
            np.asarray([[0.1], [0.3], [0.5], [0.7], [1.1]]),
            id="population-outside-unit-bounds",
        ),
    ],
)
def test_global_solver_rejects_invalid_unit_layouts(
    start: np.ndarray,
    population: np.ndarray,
) -> None:
    api = _api()

    with pytest.raises(ValueError, match="start|population|unit|shape|finite|bounds"):
        api.solve_global(
            _problem(),
            start,
            population=population,
            seed=937,
            maxiter=0,
        )


def test_global_solver_propagates_unexpected_objective_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    api = _api()
    sentinel = RuntimeError("unexpected objective failure")

    def fail(*_args, **_kwargs):
        raise sentinel

    monkeypatch.setattr(api, "evaluate_vector", fail)

    with pytest.raises(RuntimeError, match="unexpected objective failure") as captured:
        api.solve_global(
            _problem(),
            np.asarray([0.5]),
            population=_population(),
            seed=941,
            maxiter=0,
        )

    assert captured.value is sentinel


def _de_case(joint):
    if joint:
        return _joint_problem(), joint_solvers, "evaluate_joint_vector", joint_solvers.solve_joint_global
    return _problem(), _api(), "evaluate_vector", _api().solve_global


def _de_replay(solve, problem, runner=None):
    progress = []
    caller = get_ident()

    def callback(unit, best, generation, nfev):
        assert get_ident() == caller
        progress.append((tuple(unit), best, generation, nfev))

    options = {} if solve is joint_solvers.solve_joint_global else {"generation_callback": callback}
    if runner is not None:
        options["task_runner"] = runner
    solved = solve(problem, np.array([0.5]), population=_population(), seed=911, maxiter=4, cancelled=None, **options)
    return solved, progress


def _assert_same_de(first, second):
    assert first.nfev == second.nfev
    assert first.stop_reason == second.stop_reason
    assert first.evaluation.objective == second.evaluation.objective
    np.testing.assert_array_equal(first.unit_vector, second.unit_vector)
    np.testing.assert_array_equal(first.population, second.population)
    np.testing.assert_array_equal(first.population_energies, second.population_energies)


@pytest.mark.parametrize("joint", (False, True))
def test_final_population_energies_have_an_ephemeral_exact_source(joint):
    problem, module, name, solve = _de_case(joint)
    solved, _progress = _de_replay(solve, problem)
    assert solved.evaluated_problem is problem
    assert not solved.population.flags.writeable
    assert not solved.population_energies.flags.writeable
    expected = [getattr(module, name)(problem, row, fit_only=True).objective for row in solved.population]
    np.testing.assert_array_equal(solved.population_energies, expected)
    if not joint:
        assert tuple(expected) != solved.trace[-len(expected) :]
    restored = pickle.loads(pickle.dumps(solved))
    assert restored.evaluated_problem is None
    _assert_same_de(solved, restored)


@pytest.mark.parametrize("joint", (False, True))
@pytest.mark.parametrize("workers", (1, 2, 4, 8))
def test_real_de_replays_exactly_and_uses_the_allocated_scipy_workers(monkeypatch, joint, workers):
    problem, module, _name, solve = _de_case(joint)
    reference, expected_progress = _de_replay(solve, problem)
    scipy_de = module.differential_evolution
    observed = []

    def capture(function, bounds, **options):
        np.testing.assert_array_equal(options["init"], _population())
        assert options["updating"] == "deferred"
        assert options["polish"] is False
        observed.append(options["workers"])
        return scipy_de(function, bounds, **options)

    monkeypatch.setattr(module, "differential_evolution", capture)
    with OrderedTaskRunner(workers) as runner:
        solved, progress = _de_replay(solve, problem, runner.run)
    assert len(observed) == 1
    if workers == 1:
        assert observed[0] == 1
    else:
        assert callable(observed[0])
    assert solved.evaluated_problem is problem
    assert progress == expected_progress
    _assert_same_de(reference, solved)
    if not joint:
        assert solved.trace == reference.trace
        assert len(solved.trace) == solved.nfev


@pytest.mark.parametrize("joint", (False, True))
def test_real_flat_de_scores_concurrently_and_stops_after_three_generations(monkeypatch, joint):
    problem, module, name, solve = _de_case(joint)
    evaluate = getattr(module, name)
    caller = get_ident()
    barrier = Barrier(4, timeout=3)
    scored = []

    def observed(context, row, *, fit_only=False):
        if fit_only:
            scored.append(get_ident())
            barrier.wait()
        else:
            assert get_ident() == caller
        return evaluate(context, row, fit_only=fit_only)

    monkeypatch.setattr(module, name, observed)
    with OrderedTaskRunner(4) as runner:
        solved = solve(
            problem,
            np.array([0.5]),
            population=np.full((8, 1), 0.5),
            seed=71,
            maxiter=8,
            cancelled=None,
            task_runner=runner.run,
        )
    assert len(set(scored)) == 4
    assert caller not in scored
    assert solved.nfev == len(scored) == 32
    assert solved.stop_reason == "three_generation_stagnation"


@pytest.mark.parametrize("joint", (False, True))
@pytest.mark.parametrize("kind", (TypeError, ValueError))
def test_scipy_map_error_preserves_the_failed_index_and_first_cause(monkeypatch, joint, kind):
    problem, module, name, solve = _de_case(joint)
    evaluate = getattr(module, name)
    cause = kind("bad candidate")

    def fail(context, row, **kwargs):
        if row[0] == 0.25:
            raise cause
        return evaluate(context, row, **kwargs)

    monkeypatch.setattr(module, name, fail)
    with OrderedTaskRunner(2) as runner:
        with pytest.raises(RuntimeError, match="candidate 1") as captured:
            _de_replay(solve, problem, runner.run)
        assert captured.value.__cause__ is cause


@pytest.mark.parametrize("joint", (False, True))
@pytest.mark.parametrize("kind", (SearchCancelled, StageSkipped))
def test_scipy_interrupted_generation_has_no_progress_or_final_evaluation(monkeypatch, joint, kind):
    problem, module, name, solve = _de_case(joint)
    evaluate = getattr(module, name)
    caller = get_ident()
    scored, progress = [], []

    def observed(context, row, *, fit_only=False):
        assert fit_only
        scored.append(tuple(row))
        return evaluate(context, row, fit_only=True)

    def cancelled():
        assert get_ident() == caller
        if len(scored) <= len(_population()):
            return False
        if kind is StageSkipped:
            raise StageSkipped("skip")
        return True

    monkeypatch.setattr(module, name, observed)
    options = {} if joint else {"generation_callback": lambda *args: progress.append(args)}
    with OrderedTaskRunner(2) as runner:
        with pytest.raises(kind):
            solve(
                problem,
                np.array([0.5]),
                population=_population(),
                seed=999,
                maxiter=4,
                cancelled=cancelled,
                task_runner=runner.run,
                **options,
            )
    assert len(_population()) < len(scored) <= len(_population()) + 2
    assert not progress


def test_de_population_preserves_the_start_and_local_search_bias() -> None:
    api = _api()
    start = np.asarray([0.2, 0.5, 0.8])

    first = api.build_de_population(start, seed=1234, population_size=17)
    second = api.build_de_population(start, seed=1234, population_size=17)

    np.testing.assert_array_equal(first, second)
    np.testing.assert_array_equal(first[0], start)
    assert first.shape == (17, 3)
    assert not first.flags.writeable
    assert np.all((first >= 0.0) & (first <= 1.0))
    gaussian_count = round(0.75 * (first.shape[0] - 1))
    gaussian = first[1 : 1 + gaussian_count]
    latin_hypercube = first[1 + gaussian_count :]
    assert gaussian.size and latin_hypercube.size
    assert np.mean(np.abs(gaussian - start)) < np.mean(np.abs(latin_hypercube - start))


def test_stage_e_population_contains_centers_perturbations_and_lhs() -> None:
    api = _api()
    centers = (
        np.asarray([0.1, 0.2, 0.3]),
        np.asarray([0.7, 0.8, 0.9]),
    )

    first = api.build_stage_e_population(
        centers,
        seed=12345,
        population_size=10,
        perturbations_per_center=2,
    )
    second = api.build_stage_e_population(
        centers,
        seed=12345,
        population_size=10,
        perturbations_per_center=2,
    )

    np.testing.assert_array_equal(first, second)
    assert first.shape == (10, 3)
    assert not first.flags.writeable
    assert np.all((first >= 0.0) & (first <= 1.0))
    assert all(any(np.array_equal(row, center) for row in first) for center in centers)
    assert first.shape[0] - (1 + 2) * len(centers) == 4


def _stage_e_footprint_population(monkeypatch, center_count=1):
    stages = import_module("xrr_fitter.fit.stages")
    data = prepared_data(size=601, two_theta_deg=np.linspace(0.01, 6.0, 601))
    settings = (ParameterSetting("instrument.footprint_spill_angle_deg", 0.2, 0.0, 90.0),)
    problem = compile_fit_problem(data, simple_structure(), InstrumentSpec(), FitConfig.fast(1234), settings)
    coarse_data = _api().downsample_prepared_data(data, np.linspace(0, 600, 31, dtype=int))
    coarse = compile_fit_problem(coarse_data, problem.structure, problem.instrument, problem.config, settings)
    center = encode_physical_vector(coarse, {})
    index = next(
        i for i, variable in enumerate(coarse.variables) if variable.name.endswith("footprint_spill_angle_deg")
    )
    centers = tuple(center.copy() for _ in range(center_count))
    for position, value in enumerate(centers[1:], 1):
        value[index] = position / center_count
    setup = SimpleNamespace(coarse_problem=coarse, centers=centers, population_size=80)
    captured = []

    def capture(_problem, _start, **kwargs):
        captured.append(kwargs["population"])
        raise InterruptedError("population captured before any fit")

    monkeypatch.setattr(stages, "solve_global", capture)
    with pytest.raises(InterruptedError, match="population captured"):
        stages._stage_e_seed(problem, setup, 0, 1234, None, None, None)
    return captured[0], centers, index, data


@pytest.mark.parametrize("center_count", (1, 3))
def test_stage_e_footprint_proposals_cover_resolved_angles_without_narrowing_the_domain(monkeypatch, center_count):
    population, centers, index, data = _stage_e_footprint_population(monkeypatch, center_count)
    for position, center in enumerate(centers):
        np.testing.assert_array_equal(population[3 * position], center)
    spill = 90.0 * population[3 * center_count :, index]
    scan_max = float(np.max(data.two_theta_deg) / 2.0)
    assert np.count_nonzero(spill <= scan_max) > spill.size / 2
    assert np.count_nonzero(spill > scan_max) > 0
    spacing = float(np.median(np.diff(data.two_theta_deg)) / 2.0)
    natural = np.log1p(spill / spacing) / np.log1p(90.0 / spacing)
    np.testing.assert_array_equal(np.sort(np.floor(natural * spill.size)), np.arange(spill.size))


def test_footprint_population_replays_other_axes_without_changing_their_draws(monkeypatch):
    first, centers, index, _data = _stage_e_footprint_population(monkeypatch)
    second, *_ = _stage_e_footprint_population(monkeypatch)
    raw = _api().build_stage_e_population(centers, seed=1234, population_size=80)
    np.testing.assert_array_equal(first, second)
    np.testing.assert_array_equal(np.delete(first, index, axis=1), np.delete(raw, index, axis=1))
    assert not first.flags.writeable


def test_feature_grid_preserves_a_narrow_reflectivity_peak() -> None:
    data = prepared_data(size=512)
    intensity = np.geomspace(1.0, 1e-8, data.qz_a_inv.size)
    peak_index = 137
    intensity[peak_index] = 100.0 * max(
        intensity[peak_index - 1],
        intensity[peak_index + 1],
    )
    peaked = replace(
        data,
        intensity_raw=intensity,
        intensity_normalized=intensity,
    )

    first = feature_grid_indices(peaked, max_points=32)
    second = feature_grid_indices(peaked, max_points=32)

    np.testing.assert_array_equal(first, second)
    assert first.size <= 32
    assert first[0] == 0
    assert first[-1] == data.qz_a_inv.size - 1
    assert peak_index in first


def test_downsampled_search_data_keeps_every_row_field_aligned() -> None:
    api = _api()
    data = prepared_data(size=160)
    row_values = np.arange(data.qz_a_inv.size, dtype=float)
    enriched = replace(
        data,
        intensity_sigma_raw=row_values + 1.0,
        resolution_raw=row_values + 2.0,
        intensity_sigma_normalized=row_values + 3.0,
        sigma_q_a_inv=row_values + 4.0,
    )
    selected = feature_grid_indices(enriched, max_points=32)

    coarse = api.downsample_prepared_data(enriched, selected)

    assert coarse.source_row_groups == tuple(enriched.source_row_groups[index] for index in selected)
    for field in (
        "two_theta_deg",
        "intensity_raw",
        "intensity_sigma_raw",
        "resolution_raw",
        "qz_a_inv",
        "intensity_normalized",
        "intensity_sigma_normalized",
        "sigma_q_a_inv",
        "validation_mask",
        "fit_mask",
    ):
        np.testing.assert_array_equal(getattr(coarse, field), getattr(enriched, field)[selected])
    assert coarse.fit_ready
