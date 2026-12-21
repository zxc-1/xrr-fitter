"""Real forward curves with angle coverage deliberately concentrated at crossings."""

from dataclasses import replace

import numpy as np
import pytest
from tests.integration.test_automatic_publication_roundtrip import SINGLE_THICKNESS, _synthetic_project

import xrr_fitter.api as api
from xrr_fitter.analysis.classification import insufficient_fringe_sampling
from xrr_fitter.services.fitting import prepare_dataset_fit, service_seed_branches


def _sparse_angles():
    # Intersections of the Mo 73.5 and 90 Å forward curves on this beam.
    roots = np.array(
        [
            0.50053495,
            0.69418976,
            0.91933080,
            1.16563271,
            1.41916495,
            1.67895931,
            1.94061025,
            2.20549203,
            2.47035970,
            3.00355992,
        ]
    )
    return np.r_[np.linspace(0.01, 0.06, 12), (roots[:, None] + [-0.00008, 0.00008]).ravel()]


def _specimen(path, **options):
    path.mkdir()
    project = _synthetic_project(path, False, **options)
    (dataset,) = project.datasets
    settings = tuple(
        replace(s, freedom=api.ParameterFreedom.FREE, initial_source="default") if s.name == SINGLE_THICKNESS else s
        for s in dataset.parameter_settings
    )
    return api.set_parameter_settings(project, dataset.dataset_id, settings)


def _verify_wrong_solution(result, history_id):
    best = result.best_candidate
    assert result.execution.history_id == history_id
    assert "multistart" in result.execution.executed_stages
    assert np.sqrt(np.mean(best.log_residuals_decades**2)) < 0.01
    fitted = next(p.value for p in best.parameters if p.name == SINGLE_THICKNESS)
    assert abs(fitted - 90.0) > 10


@pytest.mark.parametrize("read", [False, True])
def test_low_residual_same_basin_cannot_certify_sparse_thickness(tmp_path, monkeypatch, read):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))
    donor = _specimen(tmp_path / "donor")
    api.fit_project(donor, strategy="smart", history_read=False)
    (record,) = api.list_fit_history()
    source = _specimen(tmp_path / "target", thickness=90, seed=3104, angles=_sparse_angles())
    output = api.fit_automatically(source, strategy="smart", batch_fit_mode="independent", history_read=read)
    path = tmp_path / "fitted.xrrproj.json"
    api.save_project(output.updated_project, path)
    (dataset,) = api.load_project(path).datasets
    result = dataset.last_valid_result
    _verify_wrong_solution(result, record.record_id if read else None)
    assert "insufficient_fringe_sampling" in result.classification_evidence
    assert result.confidence is api.ConfidenceClass.CORRELATED
    assert dataset.automation.status is api.AutomaticStatus.REVIEW
    assert not dataset.automation.statistics_member
    assert "条纹采样不足" in dataset.automation.reason_text
    assert api.list_fit_history() == (record,)


def test_isolated_gaps_leave_enough_coverage_for_thickness(tmp_path, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))
    project = _specimen(tmp_path / "gaps")
    mask = np.ones(160, dtype=bool)
    mask[38:48] = mask[94:102] = False
    project = api.set_fit_mask(project, project.datasets[0].dataset_id, mask)
    output = api.fit_automatically(project, strategy="smart", batch_fit_mode="independent")
    (dataset,) = output.updated_project.datasets
    assert dataset.automation.status is api.AutomaticStatus.PASSED, dataset.automation.reason
    assert dataset.automation.statistics_member
    assert len(api.list_fit_history()) == 1


def test_shared_thickness_with_only_sparse_members_keeps_group_out_of_history(tmp_path, monkeypatch):
    monkeypatch.setenv("XRR_HISTORY_DIR", str(tmp_path / "history"))
    project = _specimen(tmp_path / "target", thickness=90, seed=3104, angles=_sparse_angles())
    (first,) = project.datasets
    project = replace(project, datasets=(first, replace(first, dataset_id="P2")))
    refs = tuple(api.ParameterReference(d.dataset_id, SINGLE_THICKNESS) for d in project.datasets)
    shared = api.set_sharing_rules(project, (api.SharingRule("common", refs),))
    result = api.fit_project(shared, strategy="smart", batch_fit_mode="custom-joint")
    for row in result.datasets:
        assert row.fit_result.best_candidate is not None, result.warnings
        assert "insufficient_fringe_sampling" in row.fit_result.classification_evidence
        assert row.fit_result.confidence is api.ConfidenceClass.CORRELATED
    assert not api.list_fit_history()


def _observation(project):
    key = project.datasets[0].dataset_id
    problem = prepare_dataset_fit(project, key, service_seed_branches(project)[0][key]).problem
    fit = api.fit_project(project, strategy="local", history_read=False, history_write=False)
    return problem, fit.datasets[0].fit_result.best_candidate


def test_only_an_owner_of_the_same_thickness_can_supply_missing_resolution(tmp_path):
    dense = _observation(_specimen(tmp_path / "dense"))
    sparse = _observation(_specimen(tmp_path / "sparse", angles=_sparse_angles()))
    problems, winners = zip(sparse, dense, strict=True)
    assert not insufficient_fringe_sampling(problems, winners, ((0,), (0,)))
    assert insufficient_fringe_sampling(problems, winners, ((0,), (1,)))
    assert not insufficient_fringe_sampling(problems, winners, ((-1,), (0,)))


def test_ignored_angles_cannot_supply_missing_coverage(tmp_path):
    sparse = _sparse_angles()
    angles = np.sort(np.r_[sparse, np.linspace(0.05, 3.2, 160)])
    project = _specimen(tmp_path / "masked", angles=angles)
    project = api.set_fit_mask(project, project.datasets[0].dataset_id, np.isin(angles, sparse))
    problem, winner = _observation(project)
    assert insufficient_fringe_sampling((problem,), (winner,), ((0,),))
