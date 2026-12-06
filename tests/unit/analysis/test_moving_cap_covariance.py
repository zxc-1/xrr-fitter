"""A roughness at its moving geometry cap is listed separately; the other axes keep their marginals."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from tests.support.default_import_metrics import reported_problem, truth_evaluation
from tests.support.default_import_recovery import DEVELOPMENT_CASES, Acquisition, default_count_project

from xrr_fitter.analysis.covariance import covariance_from_matrices, problem_covariance
from xrr_fitter.analysis.derivatives import physical_parameter_jacobian
from xrr_fitter.evaluation import encode_physical_vector, roughness_dynamic_uppers, statistical_information
from xrr_fitter.model.inference import ResidualEvidence

ROUGHNESS = "backing.roughness_a"


def _residuals(problem):
    return (ResidualEvidence(None, True, False, False, int(np.count_nonzero(problem.data.fit_mask))),)


def _sigma(evidence, name):
    return float(np.sqrt(evidence.matrix[evidence.names.index(name), evidence.names.index(name)]))


def _layer_sigmas(evidence):
    """Sigma of every axis other than the capped roughness and the instrument nuisances."""
    return [
        _sigma(evidence, name) for name in evidence.names if name != ROUGHNESS and not name.startswith("instrument.")
    ]


def _declared_upper(problem):
    return next(item.upper for item in problem.parameter_definitions if item.name == ROUGHNESS)


@pytest.fixture(scope="module")
def cap_problem(tmp_path_factory):
    case, acquisition = DEVELOPMENT_CASES[0], Acquisition()
    project = default_count_project(tmp_path_factory.mktemp("moving-cap"), (case,), acquisition)
    problem = reported_problem(project, project.datasets[0])
    truth = truth_evaluation(problem, case, acquisition)["parameters"]
    cap = roughness_dynamic_uppers(problem, encode_physical_vector(problem, truth))[ROUGHNESS]
    return problem, truth, cap


def test_roughness_at_its_moving_cap_is_listed_separately_and_the_other_axes_keep_their_marginals(cap_problem):
    """The cap is 49 % of the thinnest neighbour, so it moves with the fitted thicknesses.

    It couples the roughness to them rather than boxing it in, and the information
    there is regular. Withholding the matrix left every published thickness of such a
    fit without an uncertainty; the fixed-Å profile still decides the roughness itself.
    """
    problem, truth, cap = cap_problem
    unit = encode_physical_vector(problem, truth | {ROUGHNESS: cap})
    names = tuple(variable.name for variable in problem.variables)
    data, prior, meat = statistical_information(problem, unit)
    marginal = covariance_from_matrices(
        names, data, prior, meat, physical_parameter_jacobian(problem, unit), method="robust_sandwich_iid"
    )

    evidence = problem_covariance(problem, unit, _residuals(problem))

    assert cap < _declared_upper(problem)
    assert evidence.unavailable_reason is None
    assert ROUGHNESS in evidence.unidentifiable_names
    assert np.isnan(evidence.matrix[names.index(ROUGHNESS)]).all()
    assert _layer_sigmas(evidence) == pytest.approx(_layer_sigmas(marginal), rel=1e-12)


def test_roughness_at_a_declared_upper_bound_below_the_cap_still_withholds_the_covariance(cap_problem):
    """A declared upper bound is a box the data cannot cross, so it stays a boundary solution."""
    problem, truth, cap = cap_problem
    upper = 0.5 * cap
    definitions = tuple(
        replace(item, upper=upper) if item.name == ROUGHNESS else item for item in problem.parameter_definitions
    )
    boxed = replace(problem, parameter_definitions=definitions)
    unit = encode_physical_vector(boxed, truth | {ROUGHNESS: upper})

    assert problem_covariance(boxed, unit, _residuals(boxed)).unavailable_reason == "boundary_solution"
