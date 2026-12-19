"""Joint profiles are computed at the joint winner and enter its classification."""

from __future__ import annotations

from importlib import import_module

import numpy as np

from xrr_fitter.model.fitting import FitConfig
from xrr_fitter.model.profile import ParameterProfile


def _ensemble(**options):
    joint = import_module("xrr_fitter.analysis.joint")
    return joint.analyze_joint_ensemble(
        variable_names=("shared",),
        candidate_ids=("E-0", "E-1"),
        unit_vectors=np.asarray(((0.5,), (0.500001,))),
        physical_values=np.asarray(((1.0,), (1.0,))),
        objectives=(1.0, 1.0),
        valid=(True, True),
        diagnostics=((), ()),
        thresholds=FitConfig.fast(1701).confidence,
        **options,
    )


def test_joint_ensemble_publishes_requested_profiles_with_their_closure_evidence() -> None:
    """联合分析在联合最优点算请求的 profile，并像单条拟合一样把未闭合记成提示证据。

    联合质量门对贴近边界的共享粗糙度要求 profile；联合报告以前固定 ``profiles=()``，
    这个要求永远满足不了，留出集 H2 的两组批量因此全部需复核。
    """
    calls = []
    profile = ParameterProfile(
        "shared",
        np.asarray((0.0, 1.0, 2.0)),
        np.asarray((1.0, 1.001, 1.5)),
        False,
        True,
        objective_threshold=1.02,
    )

    def profiles(vector):
        calls.append(np.array(vector, copy=True))
        return (profile,)

    report, _confidence, evidence = _ensemble(profiles=profiles)

    np.testing.assert_array_equal(np.asarray(calls), np.asarray(((0.5,),)))
    assert report.profiles == (profile,)
    assert "profile_interval_open" in evidence


def test_joint_ensemble_without_a_profile_request_runs_no_profile() -> None:
    report, _confidence, evidence = _ensemble()

    assert report.profiles == ()
    assert "profile_interval_open" not in evidence
