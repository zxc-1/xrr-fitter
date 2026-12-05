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
