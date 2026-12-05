"""A domain barrier is evidence against merging, never an analysis crash."""

import numpy as np
import pytest

from xrr_fitter.analysis.profile_paths import default_profile_path_merge
from xrr_fitter.evaluation import EvaluationConstraintError


def test_profile_path_treats_infeasible_probes_as_recorded_barriers():
    def objective(unit):
        if 0.4 < unit[0] < 0.6:
            raise EvaluationConstraintError("test_disconnected_domain")
        return 0.0

    reasons = []
    merged = default_profile_path_merge(objective, np.array([0.2]), np.array([0.8]), 1.0, infeasible_reasons=reasons)
    assert merged is False
    assert "test_disconnected_domain" in reasons


def test_profile_path_does_not_convert_programming_errors_into_barriers():
    def objective(_unit):
        raise RuntimeError("implementation defect")

    with pytest.raises(RuntimeError, match="implementation defect"):
        default_profile_path_merge(objective, np.array([0.2]), np.array([0.8]), 1.0)


def test_already_feasible_straight_path_needs_no_nuisance_optimization(monkeypatch):
    import xrr_fitter.analysis.profile_paths as paths

    calls = []
    original = paths.minimize

    def counted(*args, **kwargs):
        calls.append(args[1])
        return original(*args, **kwargs)

    monkeypatch.setattr(paths, "minimize", counted)

    def objective(unit):
        return float(np.sum((unit - 0.5) ** 2))

    assert paths.default_profile_path_merge(objective, np.array([0.2, 0.3]), np.array([0.8, 0.7]), 0.2)
    assert calls == []


def test_reported_support_interval_does_not_join_disconnected_islands():
    from xrr_fitter.analysis import profile_paths
    from xrr_fitter.model.analysis import ParameterProfile

    profile = ParameterProfile(
        "roughness",
        np.arange(5.0),
        np.array([0.0, 0.1, 3.0, 0.05, 0.3]),
        False,
        True,
        delta_total=0.2,
        objective_threshold=0.2,
    )
    bounds = profile_paths.profile_support_interval(profile)
    assert bounds[0] == 0.0
    assert 1.0 < bounds[1] < 2.0
