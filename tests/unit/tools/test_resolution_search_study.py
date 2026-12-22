from __future__ import annotations

import numpy as np
import pytest


@pytest.fixture
def study(load_tool_module):
    return load_tool_module("resolution_search_study")


def test_eligible_approximate_score_never_reads_exact_array(study, monkeypatch):
    scan = study._scan(600, 1701, 0.02)

    reasons = []
    kernels = []
    monkeypatch.setattr(study.grid, "eligibility_reason", lambda *args, **kwargs: reasons.append(args) or None)

    def integrate(q, ideal, width, refinement):
        kernels.append((q, ideal, width, refinement))
        return scan.observed, {"kernel_seconds": 0.0}

    monkeypatch.setattr(study.grid, "_integrate", integrate)
    monkeypatch.setattr(study, "_exact_score", lambda *_: (_ for _ in ()).throw(AssertionError("exact score called")))
    stats = study._new_approximate_stats()
    score = study._approximate_score(scan, np.array([1.0, 0.02]), stats)

    assert score == pytest.approx(0.0)
    assert len(reasons) == len(kernels) == 1
    assert stats["eligible_evaluations"] == 1
    assert stats["exact_fallback_evaluations"] == 0
    assert stats["exact_fallback_calls"] == 0


def test_ineligible_approximate_score_uses_explicit_exact_fallback(study, monkeypatch):
    scan = study._scan(600, 1701, 0.02)

    calls = []
    monkeypatch.setattr(study.grid, "eligibility_reason", lambda *args, **kwargs: "width_undersampled")
    monkeypatch.setattr(study.grid, "_integrate", lambda *_: (_ for _ in ()).throw(AssertionError("kernel called")))
    monkeypatch.setattr(study, "_exact_score", lambda _scan, _vector: calls.append(1) or 7.0)
    stats = study._new_approximate_stats()
    score = study._approximate_score(scan, np.array([1.0, 0.001]), stats)

    assert score == 7.0
    assert calls == [1]
    assert stats["exact_fallback_evaluations"] == 1
    assert stats["eligible_evaluations"] == 0
    assert stats["exact_fallback_calls"] == 1


@pytest.fixture
def experiment(study, monkeypatch):
    from scipy.optimize import differential_evolution as real_de

    calls = []
    exact_score_calls = []
    original_exact_score = study._exact_score

    def capture_exact_score(scan, vector):
        exact_score_calls.append(np.array(vector, copy=True))
        return original_exact_score(scan, vector)

    def capture_de(objective, bounds, **options):
        calls.append({key: np.array(value, copy=True) if key == "init" else value for key, value in options.items()})
        return real_de(objective, bounds, **options)

    monkeypatch.setattr(study, "_exact_score", capture_exact_score)
    monkeypatch.setattr(study, "differential_evolution", capture_de)
    report = study.run_study(
        points=600,
        development_seed=1701,
        holdout_seed=1702,
        truth=0.02,
        search_seed=73,
        population_size=8,
        maxiter=2,
        finalist_count=4,
        local_maxiter=8,
    )
    return report, calls, exact_score_calls


def _assert_paired_search(split, exact_call, approximate_call):
    exact = split["exact_search"]
    approximate = split["approximate_search"]
    assert exact["optimizer"] == approximate["optimizer"] == "scipy_differential_evolution"
    assert exact["seed"] == approximate["seed"] == exact_call["seed"] == approximate_call["seed"]
    assert exact["initial_population_sha256"] == approximate["initial_population_sha256"]
    assert exact["nfev"] > 0 and approximate["nfev"] > 0
    assert exact["approximate_kernel_evaluations"] == 0
    assert approximate["approximate_kernel_evaluations"] == approximate["eligible_kernel_evaluations"]
    assert approximate["objective_calls"] == approximate["nfev"]
    assert approximate["exact_fallback_calls"] == approximate["exact_fallback_evaluations"]
    np.testing.assert_array_equal(exact_call["init"], approximate_call["init"])
    np.testing.assert_array_equal(exact_call["x0"], approximate_call["x0"])


def test_each_split_runs_paired_independent_de(experiment):
    report, calls, _ = experiment
    assert len(calls) == 4 and report["production_search_enabled"] is False
    _assert_paired_search(report["splits"]["development"], *calls[:2])
    _assert_paired_search(report["splits"]["holdout"], *calls[2:])


def _split_score_calls(split, finalist_count):
    approximate = split["approximate_search"]
    exact = split["exact_search"]
    assert approximate["exact_finalist_rescore_calls"] == finalist_count
    assert len(approximate["exact_reranked_finalists"]) == finalist_count
    assert approximate["local_exact_rescore_calls"] > 0
    assert exact["local_exact_rescore_calls"] > 0
    assert "reference_champion_vector_retained" in approximate
    assert "reference_score_within_tolerance" in approximate
    assert "reference_champion_recovered" in approximate
    assert approximate["recovered_parameters"]["relative_sigma_abs_error"] >= 0
    return sum(
        (
            exact["objective_calls"],
            approximate["exact_fallback_calls"],
            finalist_count,
            approximate["local_exact_rescore_calls"],
            exact["local_exact_rescore_calls"],
        )
    )


def test_finalists_receive_real_exact_rescores_and_local_verification(experiment):
    report, _, exact_score_calls = experiment
    expected_calls = sum(
        _split_score_calls(split, report["controls"]["finalist_count"]) for split in report["splits"].values()
    )
    assert len(exact_score_calls) == expected_calls


def _assert_split_timing(exact, approximate):
    assert exact["local_exact_seconds"] >= 0
    assert exact["total_elapsed_seconds"] >= exact["elapsed_seconds"]
    assert approximate["finalist_review_seconds"] >= approximate["exact_rerank_seconds"]
    assert (
        approximate["total_elapsed_seconds"] >= approximate["elapsed_seconds"] + approximate["finalist_review_seconds"]
    )
    assert "champion_vector_retained" in approximate["finalist_review"]
    assert "best_score_within_tolerance" in approximate["finalist_review"]


def test_reported_time_includes_all_search_and_review_costs(experiment):
    report, _, _ = experiment
    timing = report["timing_seconds"]
    assert timing["exact_reference_total"] == pytest.approx(
        sum(report["splits"][name]["exact_search"]["total_elapsed_seconds"] for name in ("development", "holdout"))
    )
    assert timing["approximate_total_including_exact_work"] == pytest.approx(
        sum(
            report["splits"][name]["approximate_search"]["total_elapsed_seconds"] for name in ("development", "holdout")
        )
    )
    assert timing["speedup_claim"] is None
    assert "compare_relative" not in timing["note"]
    assert "ineligible evaluations use exact fallback" in timing["note"]
    for split in report["splits"].values():
        _assert_split_timing(split["exact_search"], split["approximate_search"])


def test_grid_comparison_keeps_exact_first_validation_contract(study, monkeypatch):
    calls = []
    q = np.geomspace(0.01, 0.1, 20)
    monkeypatch.setattr(
        study.grid,
        "_eligibility",
        lambda *_args, **_kwargs: (None, 4.0),
    )
    pair = study.grid.compare_relative(
        q,
        lambda values: np.ones_like(values),
        0.02,
        exact_evaluator=lambda: calls.append("exact") or np.ones_like(q),
    )

    assert calls == ["exact"]
    assert pair.reason == "eligible"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"points": 599}, "points"),
        ({"population_size": 4}, "population_size"),
        ({"maxiter": -1}, "maxiter"),
        ({"finalist_count": 9, "population_size": 8}, "finalist_count"),
        ({"local_maxiter": 0}, "local_maxiter"),
        ({"holdout_seed": 1701}, "different"),
    ],
)
def test_study_rejects_invalid_or_unbounded_controls(study, changes, message):
    options = {
        "points": 600,
        "development_seed": 1701,
        "holdout_seed": 1702,
        "truth": 0.02,
        "search_seed": 73,
        "population_size": 8,
        "maxiter": 2,
        "finalist_count": 4,
        "local_maxiter": 8,
    }
    options.update(changes)
    with pytest.raises(ValueError, match=message):
        study.run_study(**options)
