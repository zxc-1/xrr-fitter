from dataclasses import dataclass, replace
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.fit.test_local_solver import _problem

from xrr_fitter.services.fit_strategy import RefinementAssessment

RETRY = RefinementAssessment("retryable", ("systematic residual",))
EXHAUSTED = RefinementAssessment("budget_exhausted", ("optimizer evaluation budget exhausted",))
MULTIPLE = RefinementAssessment("retryable", ("systematic residual", "distinct_equivalent_clusters"))


@dataclass(frozen=True)
class _Candidate:
    objective: float
    unit_vector: np.ndarray
    valid: bool = True


@dataclass(frozen=True)
class _Search:
    best_candidate: _Candidate
    skipped_stages: tuple[str, ...] = ()


def _request(problem):
    from xrr_fitter.fit.pipeline import FitSearchRequest

    return FitSearchRequest("comparison", problem, strategy="smart")


def _run_strategy(*, first, deep, compare_results=None, problem=None, assessment=RETRY):
    from xrr_fitter.services import fit_strategy

    request = _request(_problem() if problem is None else problem)
    runs = []
    assessments = iter((RETRY, assessment))

    def run(stage_request, **options):
        runs.append(stage_request.strategy)
        return first if stage_request.strategy == "local" else deep

    result = fit_strategy.search_with_strategy(
        request,
        run=run,
        extend=lambda _request, _search, **_options: first,
        assess=lambda *_args, **_options: next(assessments),
        compare_results=compare_results,
    )
    return result, runs, request.problem


@pytest.fixture
def separated_starts():
    from xrr_fitter.fit.pipeline import extend_refinement, run_fit_search

    problem = _problem()
    config = replace(
        problem.config,
        confidence=replace(problem.config.confidence, distinct_cluster_distance=0.08),
        budget=replace(problem.config.budget, local_min_nfev=60),
        final_seed_count=2,
    )
    problem = replace(problem, config=config)
    request = replace(_request(problem), strategy="local")
    other = np.full(len(problem.variables), 0.8)
    first = extend_refinement(request, run_fit_search(request), additional_starts=(other,))
    return problem, first


@pytest.mark.parametrize(
    "assessment, gain, keep",
    [(MULTIPLE, 0.01, True), (MULTIPLE, 0.5, False), (RETRY, 0.01, False)],
)
def test_only_confirmed_equivalent_clusters_survive_a_better_global_score(separated_starts, assessment, gain, keep):
    problem, first = separated_starts
    best = first.best_candidate
    deep = _Search(_Candidate(best.objective - gain, best.unit_vector))
    result, _, _ = _run_strategy(first=first, deep=deep, problem=problem, assessment=assessment)
    assert result is (first if keep else deep)


@pytest.mark.parametrize("still_equivalent", [True, False])
def test_new_winner_must_still_be_close_to_the_other_cluster(separated_starts, still_equivalent):
    problem, first = separated_starts
    best, other = sorted(c.objective for c in first.candidates)
    limit = problem.config.confidence.equivalent_cost_floor
    confidence = replace(problem.config.confidence, equivalent_cost_fraction=0.0)
    problem = replace(problem, config=replace(problem.config, confidence=confidence))
    # Both winners remain equivalent. Only the competing basin leaves the band.
    later = other - limit if still_equivalent else (best + other) / 2 - limit
    assert later < best <= later + limit
    deep = _Search(_Candidate(later, first.best_candidate.unit_vector))
    result, _, _ = _run_strategy(first=first, deep=deep, problem=problem, assessment=MULTIPLE)
    assert result is (first if still_equivalent else deep)


@pytest.mark.parametrize("weight_factor, keep", [(0.5, True), (4.0, False)])
def test_competing_cluster_is_rescored_with_current_weights(separated_starts, weight_factor, keep):
    from xrr_fitter.evaluation import evaluate_model

    problem, first = separated_starts
    confidence = replace(problem.config.confidence, equivalent_cost_fraction=0.0)
    current = replace(
        problem, weights=problem.weights * weight_factor, config=replace(problem.config, confidence=confidence)
    )
    earlier, other = sorted(evaluate_model(current, c.unit_vector, fit_only=True).objective for c in first.candidates)
    later = earlier - confidence.equivalent_cost_floor / 2
    assert (other <= later + confidence.equivalent_cost_floor) == keep
    deep = _Search(_Candidate(later, first.best_candidate.unit_vector))
    result, _, _ = _run_strategy(
        first=first, deep=deep, problem=current, assessment=MULTIPLE, compare_results=lambda *_: (earlier, later)
    )
    assert result is (first if keep else deep)


@pytest.mark.parametrize("defect", ["same_seed", "missing_work", "same_solution", "eliminated"])
def test_unconfirmed_second_solution_does_not_displace_global(separated_starts, defect):
    problem, first = separated_starts
    local, other = first.candidates
    if defect == "same_seed":
        evidence = replace(other.search_evidence[0], seed=local.search_evidence[0].seed)
        other = replace(other, search_evidence=(evidence,))
    elif defect == "missing_work":
        other = replace(other, search_evidence=())
    elif defect == "same_solution":
        other = replace(other, unit_vector=local.unit_vector)
    else:
        other = replace(other, stop_reason="early_eliminated")
    summary = replace(first.stage_summaries[-1], search_evidence=other.search_evidence)
    first = replace(first, candidates=(local, other), stage_summaries=(first.stage_summaries[0], summary))
    deep = _Search(_Candidate(local.objective - 0.01, local.unit_vector))
    result, _, _ = _run_strategy(first=first, deep=deep, problem=problem, assessment=MULTIPLE)
    assert result is deep


def test_equal_recomputed_objectives_keep_earlier_candidate():
    first = _Search(_Candidate(8.0, np.array([1.0])))
    deep = _Search(_Candidate(0.1, np.array([2.0])))
    calls = []

    def compare(problem, earlier, later):
        calls.append((problem, earlier, later))
        return 1.0, 1.0

    result, runs, problem = _run_strategy(first=first, deep=deep, compare_results=compare)

    assert result is first
    assert runs == ["local", "global"]
    assert calls == [(problem, first, deep)]


def test_different_persisted_weights_are_compared_on_current_problem():
    first = _Search(_Candidate(90.0, np.array([1.0])))
    deep = _Search(_Candidate(0.01, np.array([2.0])))
    calls = []

    def compare(problem, earlier, later):
        calls.append((problem, earlier, later))
        return 2.0, 3.0

    result, _runs, problem = _run_strategy(first=first, deep=deep, compare_results=compare)

    assert result is first
    assert calls == [(problem, first, deep)]


def test_optional_skips_do_not_attach_to_earlier_result():
    first = _Search(_Candidate(1.0, np.array([1.0])))
    deep = _Search(_Candidate(2.0, np.array([2.0])), skipped_stages=("C", "D"))

    result, _runs, _problem_value = _run_strategy(
        first=first,
        deep=deep,
        compare_results=lambda *_args: (1.0, 2.0),
    )

    assert result is first
    assert result.skipped_stages == ()


@pytest.mark.parametrize("skipped", [("A",), ("B",), ("E",)])
def test_required_skip_remains_incomplete_even_when_earlier_candidate_is_better(skipped):
    first = _Search(_Candidate(1.0, np.array([1.0])))
    deep = _Search(_Candidate(2.0, np.array([2.0])), skipped_stages=skipped)
    result, _, _ = _run_strategy(first=first, deep=deep)
    assert result is deep


@pytest.mark.parametrize("missing", ["first", "deep"])
def test_no_winner_on_one_side_keeps_valid_search(missing):
    valid = _Search(_Candidate(1.0, np.array([1.0])))
    first, deep = (_Search(None), valid) if missing == "first" else (valid, _Search(None))
    result, _, _ = _run_strategy(first=first, deep=deep)
    assert result is valid


def test_budget_exhaustion_at_multistart_does_not_launch_global():
    first = _Search(_Candidate(1.0, np.array([1.0])))
    calls = []

    def run(stage_request, **_options):
        calls.append(stage_request.strategy)
        return first

    from xrr_fitter.services.fit_strategy import search_with_strategy

    result = search_with_strategy(
        _request(_problem()),
        run=run,
        extend=lambda *_args, **_options: calls.append("multistart") or first,
        assess=lambda _request, search, **_options: RETRY if len(calls) == 1 else EXHAUSTED,
    )

    assert result is first
    assert calls == ["local", "multistart"]


def test_joint_member_budget_exhaustion_blocks_upgrade_of_entire_group():
    from xrr_fitter.services.fit_strategy import joint_search_with_strategy

    request = SimpleNamespace(problem=SimpleNamespace(global_variables=(object(),)))
    stages = tuple(
        (SimpleNamespace(stage_summaries=(SimpleNamespace(stage=name),)),) * 2 for name in ("local", "multistart")
    )
    reasons = iter(((RETRY, RefinementAssessment("accepted", ())), (RETRY, EXHAUSTED)))
    result = joint_search_with_strategy(
        request,
        stages=stages,
        assess=lambda *_a, **_kw: next(reasons),
        run=lambda *_a, **_kw: pytest.fail("exhausted member launched global"),
        compare_results=lambda *_a: pytest.fail("no global comparison"),
        score_joint_starts=lambda *_a: pytest.fail("no ambiguous ensemble"),
    )
    assert result is stages[-1]


def test_joint_comparator_receives_aligned_result_groups():
    from xrr_fitter.services.fit_strategy import joint_search_with_strategy

    problem = SimpleNamespace(global_variables=(object(),))
    request = SimpleNamespace(problem=problem)
    first = tuple(
        SimpleNamespace(
            best_candidate=_Candidate(3.0, np.array([index], dtype=float)),
            stage_summaries=(SimpleNamespace(stage="local"),),
            skipped_stages=(),
        )
        for index in (1, 2)
    )
    deep = tuple(
        SimpleNamespace(
            best_candidate=_Candidate(1.0, np.array([index + 2.0])),
            stage_summaries=(SimpleNamespace(stage="global"),),
            skipped_stages=(),
        )
        for index in (1, 2)
    )
    observed = []

    result = joint_search_with_strategy(
        request,
        stages=(first,),
        assess=lambda *_args, **_options: (RETRY, RETRY),
        run=lambda *_args, **_options: deep,
        compare_results=lambda current, earlier, later: observed.append((current, earlier, later)) or (1.0, 2.0),
        score_joint_starts=lambda *_a: pytest.fail("no ambiguous ensemble"),
    )

    assert result is first
    assert observed == [(problem, first, deep)]


def test_failed_competitor_recheck_cannot_turn_multiple_solutions_into_a_pass(separated_starts, monkeypatch):
    from xrr_fitter.evaluation import EvaluationConstraintError
    from xrr_fitter.services import strategy_comparison

    problem, first = separated_starts
    current = replace(problem, weights=problem.weights * 0.5)
    best = first.best_candidate
    deep = _Search(_Candidate(best.objective - 1e-6, best.unit_vector))

    def invalid(*args, **kwargs):
        raise EvaluationConstraintError("nonfinite_model")

    monkeypatch.setattr(strategy_comparison, "evaluate_model", invalid)
    with pytest.raises(ValueError, match="nonfinite_model"):
        _run_strategy(first=first, deep=deep, problem=current, assessment=MULTIPLE)
