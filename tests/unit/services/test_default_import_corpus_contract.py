"""The realistic recovery oracle checks model identity, not only solver cost."""

from dataclasses import replace

import numpy as np
import pytest
from tests.support.default_import_metrics import reported_problem, truth_evaluation
from tests.support.default_import_recovery import DEVELOPMENT_CASES, Acquisition, default_count_project

import xrr_fitter.api as api


def test_realistic_corpus_import_uses_fast_defaults_without_truth_start_or_bounds(tmp_path):
    acquisition = Acquisition()
    project = default_count_project(tmp_path, (DEVELOPMENT_CASES[4],), acquisition)
    assert project.fit_config == api.FitConfig.fast(1234)
    dataset = project.datasets[0]
    assert tuple(layer.thickness_a for layer in dataset.structure.components) == (100.0, 10.0)
    problem = reported_problem(project, dataset)
    thickness = problem.parameter_definitions[0]
    assert thickness.lower < 100.0 and thickness.upper > 600.0
    assert np.count_nonzero(problem.data.fit_mask) == 600
    assert np.all(problem.data.intensity_raw == np.floor(problem.data.intensity_raw))


def test_truth_oracle_rejects_a_locked_wrong_parameter_even_if_encode_ignores_it(tmp_path):
    case = DEVELOPMENT_CASES[0]
    project = default_count_project(tmp_path, (case,))
    problem = reported_problem(project, project.datasets[0])
    assert truth_evaluation(problem, case, Acquisition())["errors"] == []
    result = truth_evaluation(_lock_density(problem), case, Acquisition())
    assert result["objective"] is None
    assert any("density_scale: locked" in error for error in result["errors"])


def _lock_density(problem):
    definitions = tuple(
        replace(item, locked=True) if item.name == "component.0.density_scale" else item
        for item in problem.parameter_definitions
    )
    variables = tuple(item for item in problem.variables if item.name != "component.0.density_scale")
    return replace(problem, parameter_definitions=definitions, variables=variables)


def test_interval_oracle_requires_both_weak_truth_information_and_reported_coverage():
    from tests.support import default_import_uncertainty

    profile = _roughness_support()
    row = {"name": "backing.roughness_a", "value": 0.0, "truth": 3.0, "tolerance": 1.5, "passed": False}
    covered = default_import_uncertainty.weak_interval_measurement(row, 2.0, (profile,))
    assert covered["passed"]
    assert covered["criterion"] == "reported_support_interval"
    assert not default_import_uncertainty.weak_interval_measurement(row, 0.1, (profile,))["passed"]
    assert not default_import_uncertainty.weak_interval_measurement(row, 2.0, ())["passed"]
    outside = row | {"truth": 5.9}
    assert not default_import_uncertainty.weak_interval_measurement(outside, 2.0, (profile,))["passed"]


@pytest.mark.parametrize("truth_sigma, weak", ((1.0, True), (0.7, False)))
def test_weak_truth_information_uses_the_95_percent_level_of_the_reported_intervals(truth_sigma, weak):
    """Point accuracy within ±1.5 Å is demanded only where an exact estimator meets it 95 % of the time.

    With sigma = 1.0 Å a perfect estimator still misses ±1.5 Å in 13 % of acquisitions
    (2Φ(−1.5)), so the truth must instead lie in the reported support; sigma = 0.7 Å
    misses in 3 % and keeps the point criterion.
    """
    from tests.support import default_import_uncertainty

    row = {"name": "backing.roughness_a", "value": 0.0, "truth": 3.0, "tolerance": 1.5, "passed": False}
    measured = default_import_uncertainty.weak_interval_measurement(row, truth_sigma, (_roughness_support(),))

    assert measured["passed"] is weak
    assert ("criterion" in measured) is weak


def test_weak_thickness_is_checked_by_its_reported_interval_like_any_other_parameter():
    """Section 3.3 of the corpus brief names the SiO2/Si roughness only as an example.

    A native oxide between low-contrast neighbours can be as weakly determined: in the
    dense short-range acquisition its truth-point sigma is 23 Å against a 3 Å tolerance.
    """
    from tests.support import default_import_uncertainty

    from xrr_fitter.model.analysis import ParameterProfile

    name = "component.1.thickness_a"
    profile = ParameterProfile(
        name,
        np.array([4.0, 7.0, 10.0, 13.4, 17.0, 20.0]),
        np.array([0.2, 0.101, 0.1002, 0.1, 0.101, 0.2]),
        True,
        True,
        delta_total=0.002,
        objective_threshold=0.102,
    )
    row = {"name": name, "value": 13.4, "truth": 10.0, "tolerance": 3.0, "passed": False}

    weak = default_import_uncertainty.weak_interval_measurement(row, 23.2, (profile,))
    assert weak["passed"]
    assert weak["criterion"] == "reported_support_interval"
    strong = default_import_uncertainty.weak_interval_measurement(row, 1.0, (profile,))
    assert not strong["passed"]
    assert "criterion" not in strong
    assert not default_import_uncertainty.weak_interval_measurement(row, 23.2, ())["passed"]


def test_weak_thickness_accepts_an_interior_covariance_interval():
    from types import SimpleNamespace

    from tests.support.default_import_uncertainty import weak_covariance_measurement

    from xrr_fitter.model.inference import CovarianceEvidence

    name = "component.1.thickness_a"
    row = {"name": name, "value": 13.4, "truth": 10.0, "tolerance": 3.0, "passed": False}
    report = SimpleNamespace(
        covariance_evidence=CovarianceEvidence((name,), np.array([[2.0**2]]), "robust_sandwich_iid", 1),
        systematic_residual=False,
        residual_autocorrelation=False,
        parameter_members=None,
    )
    definitions = (SimpleNamespace(name=name, lower=2.0, upper=50.0),)

    measured = weak_covariance_measurement(row, 2.0, report, definitions, {}, "curve")
    assert measured["passed"]
    assert measured["criterion"] == "reported_covariance_interval"
    reaching = row | {"value": 5.0, "truth": 2.5}
    assert not weak_covariance_measurement(reaching, 2.0, report, definitions, {}, "curve")["passed"]


def test_joint_interval_requires_the_matching_member_and_parameter():
    from types import SimpleNamespace

    from tests.support.default_import_uncertainty import weak_interval_measurement

    from xrr_fitter.model.parameters import ParameterReference

    name = "backing.roughness_a"
    row = dict(name=name, value=0.0, truth=3.0, tolerance=1.5, passed=False)
    profile = replace(_roughness_support(), name="shared:substrate")
    report = SimpleNamespace(
        profiles=(profile,),
        correlation_names=("other", profile.name),
        parameter_members=(
            (ParameterReference("other", name),),
            (ParameterReference("a", name), ParameterReference("b", name)),
        ),
    )
    for member in ("a", "b"):
        measured = weak_interval_measurement(row, 2.0, report.profiles, report=report, dataset_id=member)
        assert measured["passed"] and measured["criterion"] == "reported_support_interval"
        assert not weak_interval_measurement(row, 0.1, report.profiles, report=report, dataset_id=member)["passed"]
    for member in ("other", "absent"):
        assert not weak_interval_measurement(row, 2.0, report.profiles, report=report, dataset_id=member)["passed"]


def _roughness_support():
    from xrr_fitter.model.analysis import ParameterProfile

    return ParameterProfile(
        "backing.roughness_a",
        np.array([0.0, 3.0, 6.0]),
        np.array([0.1, 0.101, 0.2]),
        False,
        True,
        delta_total=0.002,
        objective_threshold=0.102,
    )


def test_negative_control_oracle_compares_the_complete_truth_on_the_same_observations(tmp_path):
    from tests.support.default_import_metrics import negative_control_comparison
    from tests.support.default_import_recovery import NEGATIVE_CASES

    case = NEGATIVE_CASES[0]
    project = default_count_project(tmp_path, (case,))
    problem = reported_problem(project, project.datasets[0])
    comparison = negative_control_comparison(problem, case, Acquisition(), 3.0)
    assert comparison["complete_truth_errors"] == []
    assert comparison["complete_truth_objective"] < 0.5
    assert comparison["separation_passed"]
    assert not negative_control_comparison(problem, case, Acquisition(), 0.1)["separation_passed"]


def test_weak_interior_roughness_accepts_reported_covariance_normal_approximation():
    from types import SimpleNamespace

    from tests.support.default_import_uncertainty import weak_covariance_measurement

    from xrr_fitter.model.inference import CovarianceEvidence

    name = "backing.roughness_a"
    row = {"name": name, "value": 5.37, "truth": 3.0, "tolerance": 1.5, "passed": False}
    covariance = CovarianceEvidence((name,), np.array([[2.015**2]]), "robust_sandwich_iid", 1)
    report = SimpleNamespace(
        covariance_evidence=covariance,
        systematic_residual=False,
        residual_autocorrelation=False,
        parameter_members=None,
    )
    definitions = (SimpleNamespace(name=name, lower=0.0, upper=20.0),)
    dynamic_uppers = {name: 20.0}
    measured = weak_covariance_measurement(row, 1.78, report, definitions, dynamic_uppers, "curve")
    assert measured["passed"]
    assert measured["interval_kind"] == "asymptotic_covariance"
    assert measured["confidence_level"] is None
    assert measured["nominal_probability"] == 0.95
    assert not weak_covariance_measurement(row, 0.5, report, definitions, dynamic_uppers, "curve")["passed"]
    assert not weak_covariance_measurement(row | {"value": 1.0}, 1.78, report, definitions, dynamic_uppers, "curve")[
        "passed"
    ]
    report.systematic_residual = True
    assert not weak_covariance_measurement(row, 1.78, report, definitions, dynamic_uppers, "curve")["passed"]


def test_covariance_oracle_rejects_intervals_crossing_geometry_dependent_cap(tmp_path):
    from types import SimpleNamespace

    from tests.support.default_import_metrics import _acceptance

    from xrr_fitter.evaluation import encode_physical_vector, evaluate_model
    from xrr_fitter.fit.candidates import candidate_from_evaluation
    from xrr_fitter.model.inference import CovarianceEvidence

    case, acquisition = DEVELOPMENT_CASES[0], Acquisition()
    project = default_count_project(tmp_path, (case,))
    problem = reported_problem(project, project.datasets[0])
    truth = truth_evaluation(problem, case, acquisition)
    name = "backing.roughness_a"
    unit = encode_physical_vector(problem, truth["parameters"] | {name: 5.3, "component.1.thickness_a": 11.0})
    best = candidate_from_evaluation(
        problem, unit, evaluate_model(problem, unit), candidate_id="E-0", seed_index=0, stop_reason="converged", nfev=1
    )
    report = SimpleNamespace(
        profiles=(),
        covariance_evidence=CovarianceEvidence((name,), np.array([[4.0]]), "robust_sandwich_iid", 1),
        systematic_residual=False,
        residual_autocorrelation=False,
        parameter_members=None,
    )
    record = {"truth": truth, "status": "passed"}
    _acceptance(record, problem, SimpleNamespace(best_candidate=best, uncertainty=report), case, acquisition, "Z1")

    measured = next(row for row in record["measurements"] if row["name"] == name)
    assert record["truth_parameter_sigma"][name] > measured["tolerance"]
    assert not measured["passed"]
