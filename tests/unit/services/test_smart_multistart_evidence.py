"""Two independently fitted Mo films can agree at the measured angles."""

from dataclasses import replace

import numpy as np
import pytest
from tests.integration.test_automatic_publication_roundtrip import BACKGROUND, SINGLE_THICKNESS, _synthetic_project

import xrr_fitter.api as api
from xrr_fitter.evaluation import evaluate_model
from xrr_fitter.model.fitting import final_summary
from xrr_fitter.model.provenance import residual_owner_sha256
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure
from xrr_fitter.services.batch_routing import resolve_fit
from xrr_fitter.services.fitting import prepare_dataset_fit, service_seed_branches

THIN, THICK = 73.5, 90.0
SMART = {"strategy": "smart", "batch_fit_mode": "independent"}


def _project(directory, thickness, initial, **sample):
    directory.mkdir()
    project = _synthetic_project(directory, False, thickness=thickness, **sample)
    dataset = project.datasets[0]
    settings = tuple(
        replace(s, initial=initial, initial_source="default", freedom=api.ParameterFreedom.FREE)
        if s.name == SINGLE_THICKNESS
        else s
        for s in dataset.parameter_settings
    )
    return api.set_parameter_settings(project, dataset.dataset_id, settings)


def _crossing_angles(dataset):
    def stack(thickness):
        film = replace(dataset.structure.components[0], thickness_a=thickness)
        return expand_structure(replace(dataset.structure, components=(film,)), dataset.beam.wavelength_a)

    thin, thick = stack(THIN), stack(THICK)

    def difference(theta):
        first = instrument_reflectivity(theta, thin, dataset.beam, background=BACKGROUND)
        return first - instrument_reflectivity(theta, thick, dataset.beam, background=BACKGROUND)

    grid = np.linspace(0.5, 3.2, 3001)
    delta = difference(grid)
    indices = np.flatnonzero(delta[:-1] * delta[1:] < 0)
    low, high = grid[indices], grid[indices + 1]
    for _ in range(32):
        mid = (low + high) / 2
        left = delta[indices] * difference(mid) <= 0
        low, high = np.where(left, low, mid), np.where(left, mid, high)
    crossings = (low + high) / 2
    return np.r_[np.linspace(0.01, 0.06, 12), (crossings[:, None] + [-0.00008, 0.00008]).ravel()]


def _problem(project):
    prepared, _ = resolve_fit(project, automatic=True, **SMART)
    key = prepared.datasets[0].dataset_id
    return prepare_dataset_fit(prepared, key, service_seed_branches(prepared)[0][key]).problem


def _assert_owned_solutions(project, result):
    problem = _problem(project)
    key = project.datasets[0].dataset_id
    owner = residual_owner_sha256(problem, result.best_candidate, key)
    assert result.uncertainty.member_residuals[0].owner_sha256 == owner
    summary = final_summary(result.stage_summaries)
    assert summary.stage == "multistart"
    candidates = [c for c in result.candidates if c.candidate_id in summary.candidate_ids]
    assert sum(d.optimizer_nfev for d in result.execution.decisions) == sum(c.nfev for c in candidates)
    _assert_distinct_solutions(problem, candidates)


def _assert_distinct_solutions(problem, candidates):
    scores = [evaluate_model(problem, c.unit_vector, fit_only=True).objective for c in candidates]
    assert scores == pytest.approx([c.objective for c in candidates], abs=1e-12)
    assert max(scores) - min(scores) <= problem.config.confidence.equivalent_cost_floor
    assert np.ptp([c.unit_vector[0] for c in candidates]) >= problem.config.confidence.distinct_cluster_distance


def _seed_history(tmp_path):
    for truth, initial in ((THIN, 70.0), (THICK, 88.0)):
        donor = _project(tmp_path / str(truth), truth, initial)
        source = api.fit_project(donor, history_read=False, **SMART)
        assert source.datasets[0].fit_result.confidence is api.ConfidenceClass.TRUSTED
    assert len(api.list_fit_history()) == 2
    return donor.datasets[0]


def _assert_global_upgrade(execution):
    assert execution.history_id and len(execution.history_alternatives) == 1
    assert execution.executed_stages == ("local", "multistart", *"ABCDE")
    assert "distinct_equivalent_clusters" in execution.decisions[-1].raw_reasons[0]


def _assert_review(dataset, result):
    assert result.confidence is api.ConfidenceClass.MULTIPLE
    assert "distinct_equivalent_clusters" in result.classification_evidence
    assert dataset.automation.status is api.AutomaticStatus.REVIEW
    assert not dataset.automation.statistics_member
    assert dataset.checkpoint is None


@pytest.mark.parametrize("seed", [3105, 3104])
def test_smart_global_refinement_keeps_unresolved_history_solutions(tmp_path, monkeypatch, seed):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))
    donor = _seed_history(tmp_path)
    before = api.list_fit_history()
    project = _project(tmp_path / "target", THICK, 70.0, angles=_crossing_angles(donor), seed=seed)
    outcome = api.fit_automatically(project, history_read=True, history_write=True, **SMART)
    result = outcome.datasets[0].fit_result
    _assert_global_upgrade(result.execution)
    _assert_review(outcome.updated_project.datasets[0], result)
    assert api.list_fit_history() == before
    _assert_owned_solutions(project, result)
