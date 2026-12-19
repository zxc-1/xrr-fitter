"""A roughness at its physical zero must not erase the uncertainty of the other parameters."""

from __future__ import annotations

import numpy as np
import pytest
from tests.support.default_import_metrics import reported_problem, truth_evaluation
from tests.support.default_import_recovery import DEVELOPMENT_CASES, Acquisition, default_count_project

from xrr_fitter.analysis.covariance import covariance_from_matrices, problem_covariance
from xrr_fitter.analysis.derivatives import physical_parameter_jacobian
from xrr_fitter.evaluation import encode_physical_vector, statistical_information
from xrr_fitter.model.inference import ResidualEvidence

ROUGHNESS = "backing.roughness_a"
OXIDE = "component.1.thickness_a"


def _point(problem, truth, roughness):
    return encode_physical_vector(problem, truth["parameters"] | {ROUGHNESS: roughness})


def _residuals(problem):
    return (ResidualEvidence(None, True, False, False, int(np.count_nonzero(problem.data.fit_mask))),)


def _sigma(evidence, name):
    return float(np.sqrt(evidence.matrix[evidence.names.index(name), evidence.names.index(name)]))


@pytest.fixture(scope="module")
def zr_problem(tmp_path_factory):
    case, acquisition = DEVELOPMENT_CASES[0], Acquisition()
    project = default_count_project(tmp_path_factory.mktemp("zero-roughness"), (case,), acquisition)
    problem = reported_problem(project, project.datasets[0])
    return problem, truth_evaluation(problem, case, acquisition)


def test_zero_roughness_is_listed_separately_and_the_other_axes_keep_their_covariance(zr_problem):
    """sigma enters through exp(-2 kz kz' sigma^2), so its first-order information vanishes at 0.

    Withholding the whole matrix there left a published oxide thickness with no uncertainty.
    The other axes keep the covariance taken with the roughness free in sigma^2.
    """
    problem, truth = zr_problem
    evidence = problem_covariance(problem, _point(problem, truth, 0.0), _residuals(problem))

    assert evidence.unavailable_reason is None
    assert evidence.matrix is not None
    assert ROUGHNESS in evidence.unidentifiable_names
    assert np.isnan(evidence.matrix[evidence.names.index(ROUGHNESS)]).all()
    assert np.isfinite(_sigma(evidence, OXIDE)) and _sigma(evidence, OXIDE) > 0.0


def test_zero_roughness_covariance_is_the_limit_of_the_interior_covariance(zr_problem):
    """Rescaling one coordinate leaves the other marginals unchanged, so the zero is a limit."""
    problem, truth = zr_problem
    names = tuple(variable.name for variable in problem.variables)
    near = _point(problem, truth, 1e-3)
    data, prior, meat = statistical_information(problem, near)
    interior = covariance_from_matrices(
        names, data, prior, meat, physical_parameter_jacobian(problem, near), method="robust_sandwich_iid"
    )
    zero = problem_covariance(problem, _point(problem, truth, 0.0), _residuals(problem))

    for name in names:
        if name != ROUGHNESS and not name.startswith("instrument."):
            assert _sigma(zero, name) == pytest.approx(_sigma(interior, name), rel=1e-4)


@pytest.mark.parametrize("roughness", [0.0, 1e-4])
def test_shared_roughness_limit_preserves_the_other_joint_marginals(zr_problem, roughness):
    from xrr_fitter.analysis.covariance import joint_covariance

    problem, truth = zr_problem
    names = tuple(v.name for v in problem.variables)
    local = _point(problem, truth, roughness)
    reference = problem_covariance(problem, local, _residuals(problem))
    global_names = tuple(f"shared:{name}" for name in names)
    derivative = physical_parameter_jacobian(problem, local)
    layout = ((local, local), (np.eye(len(names)),) * 2, derivative, (1.0, 1.0))
    axis = f"shared:{ROUGHNESS}"
    mapping = (tuple(range(len(names))),) * 2
    covariance = joint_covariance(
        global_names, (axis,), (problem, problem), layout, _residuals(problem) * 2, scatter_maps=mapping
    )
    assert covariance.unavailable_reason is None
    assert np.isnan(covariance.matrix[global_names.index(axis)]).all()
    assert _sigma(covariance, f"shared:{OXIDE}") == pytest.approx(_sigma(reference, OXIDE) / np.sqrt(2))
    constrained = joint_covariance(
        global_names,
        (axis,),
        (problem, problem),
        layout,
        _residuals(problem) * 2,
        scatter_maps=mapping,
        derived_hits=(axis,),
    )
    assert constrained.matrix is None


def test_a_structural_boundary_other_than_the_physical_zero_still_withholds_the_covariance(zr_problem):
    problem, truth = zr_problem
    upper = next(item.upper for item in problem.parameter_definitions if item.name == OXIDE)
    unit = encode_physical_vector(problem, truth["parameters"] | {OXIDE: upper})

    assert problem_covariance(problem, unit, _residuals(problem)).unavailable_reason == "boundary_solution"
