from __future__ import annotations

from dataclasses import replace
from importlib import import_module
from pathlib import Path

import numpy as np
from tests.support.drift_cases import make_layer
from tests.support.model_cases import prepared_data, simple_structure

from xrr_fitter.fit.candidates import candidate_from_evaluation
from xrr_fitter.fit.checkpoint import _canonical
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.fitting import FitConfig, FitStageSummary, SearchBudget
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    ParameterFreedom,
    ParameterReference,
    ParameterSetting,
    PriorSpec,
)
from xrr_fitter.model.structure import DriftSpec, InterfaceTransition, PeriodicBlock, TransitionBranch


def _api():
    return import_module("xrr_fitter.fit.checkpoint")


def _problem(*, seed: int = 751, source_path: str = "synthetic.xy"):
    config = replace(
        FitConfig.fast(seed),
        final_seed_count=4,
        budget=SearchBudget(0, 0, 5, 1, 1),
        local_workers=1,
        scale_prior_enabled=False,
    )
    data = replace(prepared_data(size=40), source_path=Path(source_path))
    return compile_fit_problem(
        data,
        simple_structure(),
        InstrumentSpec(footprint_mode="none", instrument_id="lab"),
        config,
    )


def _candidate(problem, candidate_id: str, seed_index: int):
    unit = np.full(len(problem.variables), 0.5)
    evaluation = evaluate_vector(problem, unit)
    return candidate_from_evaluation(
        problem,
        unit,
        evaluation,
        candidate_id,
        seed_index,
        "converged",
        4,
    )


def test_checkpoint_identity_is_canonical_and_ignores_source_location() -> None:
    api = _api()
    first = api.checkpoint_identity(_problem(source_path="one/synthetic.xy"))
    second = api.checkpoint_identity(_problem(source_path="moved/synthetic.xy"))

    assert first == second
    assert first.data_sha256 == "a" * 64
    for value in (
        first.structure_fingerprint,
        first.instrument_fingerprint,
        first.config_fingerprint,
        first.parameter_settings_fingerprint,
    ):
        assert len(value) == 64
        assert set(value) <= set("0123456789abcdef")


def test_checkpoint_identity_changes_on_each_resume_relevant_axis() -> None:
    api = _api()
    problem = _problem()
    baseline = api.checkpoint_identity(problem)
    layer = problem.structure.components[0]
    changed_structure = replace(
        problem,
        structure=replace(
            problem.structure,
            components=(replace(layer, thickness_a=layer.thickness_a + 1.0),),
        ),
    )
    changed_instrument = replace(
        problem,
        instrument=replace(problem.instrument, instrument_id="other-lab"),
    )
    changed_config = replace(problem, config=replace(problem.config, master_seed=752))
    definition = problem.parameter_definitions[0]
    changed_parameters = replace(
        problem,
        parameter_definitions=(
            replace(definition, upper=definition.upper + 1.0),
            *problem.parameter_definitions[1:],
        ),
    )

    assert api.checkpoint_identity(changed_structure).structure_fingerprint != baseline.structure_fingerprint
    assert api.checkpoint_identity(changed_instrument).instrument_fingerprint != baseline.instrument_fingerprint
    assert api.checkpoint_identity(changed_config).config_fingerprint != baseline.config_fingerprint
    assert (
        api.checkpoint_identity(changed_parameters).parameter_settings_fingerprint
        != baseline.parameter_settings_fingerprint
    )


def test_build_checkpoint_preserves_candidate_seed_warning_and_history_order() -> None:
    api = _api()
    problem = _problem(seed=757)
    first = _candidate(problem, "B-0", 0)
    second = _candidate(problem, "B-1", 1)
    summary = FitStageSummary(
        "B",
        ("B-0", "B-1"),
        min(first.objective, second.objective),
        first.nfev + second.nfev,
        (first.stop_reason, second.stop_reason),
    )

    checkpoint = api.build_checkpoint(
        problem,
        stage="B",
        candidates=(first, second),
        child_seeds=(101, 102),
        runtime_warnings=("first warning", "second warning"),
        stage_summaries=(summary,),
    )

    assert checkpoint.stage == "B"
    assert checkpoint.candidates == (first, second)
    assert checkpoint.child_seeds == (101, 102)
    assert checkpoint.runtime_warnings == ("first warning", "second warning")
    assert checkpoint.stage_summaries == (summary,)
    assert checkpoint.joint_layout_fingerprint == ""


def test_checkpoint_parameter_fingerprint_binds_lock_and_bounds() -> None:
    api = _api()
    problem = _problem(seed=761)
    target = problem.parameter_definitions[0]
    settings = tuple(
        ParameterSetting(
            definition.name,
            definition.initial,
            definition.initial if definition.name == target.name else definition.lower,
            definition.initial if definition.name == target.name else definition.upper,
            freedom=ParameterFreedom.from_locked(definition.name == target.name or definition.locked),
        )
        for definition in problem.parameter_definitions
    )
    locked = compile_fit_problem(
        problem.data,
        problem.structure,
        problem.instrument,
        problem.config,
        settings,
    )

    assert (
        api.checkpoint_identity(locked).parameter_settings_fingerprint
        != api.checkpoint_identity(problem).parameter_settings_fingerprint
    )


def test_v2_identity_is_stable_and_invalidates_v1_checkpoints() -> None:
    api = _api()
    identity = api.checkpoint_identity(_problem())

    assert identity == api.checkpoint_identity(_problem())
    # The v4 diagnostic identity participates; the numerical refit policy remains v3.
    assert identity.config_fingerprint == "490ba8c14efecafc3f395747a4247963bf7ea2e6f606baeceb60da1143d960f1"
    assert identity.config_fingerprint != "a46179c096592c165806ffa83cf48c6fb06385abbba4e3f8643ef846358d6a51"
    assert identity.config_fingerprint != "c01c649a4142356a1908180a212d96e933db9a87863abeb2df1abd7175bf4bee"
    # The data-derived positive-angle domain intentionally invalidates old parameter identities.
    assert identity.parameter_settings_fingerprint == "c6c414da103e3402ebf11ea259f33e25142564eead5f6c35666e72f5c2fa8b79"
    assert identity.parameter_settings_fingerprint != "ccfa57dcff3aa2ea9c07d35aba1b94f941f47fb0fd29cf44b618d7fabf3bf751"


def test_configuring_priors_yields_a_distinct_identity() -> None:
    api = _api()
    problem = _problem()
    baseline = api.checkpoint_identity(problem)

    definition = problem.parameter_definitions[0]
    center = 0.5 * (definition.lower + definition.upper)
    std = 0.1 * (definition.upper - definition.lower)
    with_prior = replace(
        problem,
        parameter_definitions=(
            replace(definition, prior=PriorSpec("normal", (center, std))),
            *problem.parameter_definitions[1:],
        ),
    )
    with_sigmas = replace(
        problem,
        config=replace(
            problem.config,
            confidence=replace(problem.config.confidence, prior_conflict_sigmas=2.5),
        ),
    )

    assert api.checkpoint_identity(with_prior).parameter_settings_fingerprint != baseline.parameter_settings_fingerprint
    assert api.checkpoint_identity(with_sigmas).config_fingerprint != baseline.config_fingerprint


def test_configuring_a_layer_transition_yields_a_distinct_identity() -> None:
    api = _api()
    problem = _problem()
    baseline = api.checkpoint_identity(problem)

    # transition 默认值被省略以复原冻结指纹（见 test_frozen_stage_search 的 1f0681cf），
    # 但省略必须仅限默认值：真正声明了界面过渡的结构必须换取不同的 resume 身份，
    # 否则两个物理上不同的结构会共用同一 checkpoint。
    layer = problem.structure.components[0]
    transition = InterfaceTransition((TransitionBranch("erf", 1.0, 5.0),))
    configured = replace(
        problem,
        structure=replace(
            problem.structure,
            components=(
                replace(layer, roughness_a=0.0, transition=transition),
                *problem.structure.components[1:],
            ),
        ),
    )

    assert api.checkpoint_identity(configured).structure_fingerprint != baseline.structure_fingerprint


def test_constraining_a_parameter_yields_a_distinct_identity() -> None:
    api = _api()
    problem = _problem()
    baseline = api.checkpoint_identity(problem)

    # constrained=False 是 POST_FREEZE 省略默认,不得扰动冻结指纹;但某参数一旦真正
    # 被表达式约束驱动,其自由度已改变,必须换取不同的 resume 身份,否则两个物理上
    # 不同(自由 vs 被驱动)的问题会共用同一 checkpoint。
    definition = problem.parameter_definitions[0]
    constrained = replace(
        problem,
        parameter_definitions=(
            replace(definition, constrained=True),
            *problem.parameter_definitions[1:],
        ),
    )

    assert (
        api.checkpoint_identity(constrained).parameter_settings_fingerprint != baseline.parameter_settings_fingerprint
    )


def test_checkpoint_identity_binds_the_complete_constraint_expression() -> None:
    problem = _problem()
    target = "component.0.density_scale"

    def constrained(value: float):
        rule = ConstraintRule(
            ParameterReference("curve", target),
            ConstraintNode("const", value=value),
        )
        return compile_fit_problem(
            problem.data,
            problem.structure,
            problem.instrument,
            problem.config,
            constraint_rules=(rule,),
        )

    first = constrained(0.8)
    second = constrained(0.9)

    assert first.parameter_definitions == second.parameter_definitions
    assert (
        _api().checkpoint_identity(first).parameter_settings_fingerprint
        != _api().checkpoint_identity(second).parameter_settings_fingerprint
    )


def test_no_drift_block_omits_drift_key() -> None:
    block = PeriodicBlock(name="p", layers=(make_layer(),), repeats=2)
    assert "drift" not in _canonical(block)


def test_drifted_block_includes_drift_key() -> None:
    block = PeriodicBlock(
        name="p",
        layers=(make_layer(),),
        repeats=2,
        drift=DriftSpec(kind="linear", target="thickness", amount=0.1),
    )
    assert "drift" in _canonical(block)
