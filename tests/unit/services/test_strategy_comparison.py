from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
import pytest
from tests.unit.fit.test_local_solver import _problem

from xrr_fitter.services.fit_strategy import RefinementAssessment

RETRY = RefinementAssessment("retryable", ("systematic residual",))
EXHAUSTED = RefinementAssessment("budget_exhausted", ("optimizer evaluation budget exhausted",))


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


def _run_strategy(*, first, deep, compare_results=None):
    from xrr_fitter.services import fit_strategy

    request = _request(_problem())
    runs = []

    def run(stage_request, **options):
        runs.append(stage_request.strategy)
        return first if stage_request.strategy == "local" else deep

    result = fit_strategy.search_with_strategy(
        request,
        run=run,
        extend=lambda _request, _search, **_options: first,
        assess=lambda *_args, **_options: RETRY,
        compare_results=compare_results,
    )
    return result, runs, request.problem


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
    )

    assert result is first
    assert observed == [(problem, first, deep)]
