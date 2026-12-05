"""Default offsets and feature starts stay within the measured angular domain."""

import numpy as np
import pytest
from tests.support.default_import_recovery import DEVELOPMENT_CASES, default_count_project

from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit.initialization import estimate_initial_candidates
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.services.fitting import prepare_dataset_fit


@pytest.mark.parametrize("identifier", ("Z1", "M1"))
def test_default_angle_offset_domain_keeps_every_fitted_incident_angle_positive(tmp_path, identifier):
    case = next(case for case in DEVELOPMENT_CASES if case.identifier == identifier)
    project = default_count_project(tmp_path, (case,))
    problem = prepare_dataset_fit(project, project.datasets[0].dataset_id, 1234).problem
    definition = next(item for item in problem.parameter_definitions if item.name == "instrument.angle_offset_deg")
    theta = problem.data.two_theta_deg[problem.data.fit_mask] / 2.0

    assert np.min(theta) + definition.lower > 0.0
    assert definition.lower <= definition.initial <= definition.upper
    for offset in (definition.lower, definition.upper):
        unit = encode_physical_vector(problem, {definition.name: offset})
        assert evaluate_vector(problem, unit).reason != "nonpositive_fitted_incident_angle"
    initial = estimate_initial_candidates(
        problem.data, problem.structure, problem.instrument, np.random.default_rng(1234)
    )
    assert all(definition.lower <= offset <= definition.upper for offset in initial.angle_offsets_deg)
