"""Known analysis failures retain the completed search and cannot become PASSED."""

from dataclasses import replace

import numpy as np
import pytest
from tests.unit.analysis.covariance_cases import scale_candidate, scale_problem

from xrr_fitter.analysis import report
from xrr_fitter.analysis.report import AnalysisRequest
from xrr_fitter.evaluation import EvaluationConstraintError
from xrr_fitter.model.analysis import ConfidenceClass
from xrr_fitter.model.fitting import FitSearchResult
from xrr_fitter.model.provenance import fit_search_provenance_sha256
from xrr_fitter.services import fitting


def _request():
    problem = scale_problem()
    candidate = scale_candidate(problem)
    search = FitSearchResult(
        problem.parameter_definitions, (candidate,), 0, (), (), (), problem.region_labels, problem.weights
    )
    search = replace(search, provenance_sha256=fit_search_provenance_sha256(problem, search))
    return AnalysisRequest("curve", problem, search, profile_names=(), bootstrap_enabled=False)


@pytest.mark.parametrize("error_type", (EvaluationConstraintError, FloatingPointError, np.linalg.LinAlgError))
def test_analysis_failure_preserves_winner_with_explicit_untrusted_evidence(monkeypatch, error_type):
    request = _request()

    def fail(*_args, **_kwargs):
        raise error_type("known numerical failure")

    monkeypatch.setattr(report, "analyze_search_result", fail)
    result = fitting.run_analysis(request)
    assert result.best_candidate is request.search_result.best_candidate
    assert result.confidence is ConfidenceClass.UNTRUSTED
    assert result.uncertainty is None
    assert any("analysis_failed" in item and error_type.__name__ in item for item in result.classification_evidence)
    decision = fitting.assess_automatic_quality(request.problem, result)
    assert not decision.passed
    assert not decision.search_upgrade
    assert any("analysis_failed" in reason for reason in decision.reasons)


def test_analysis_programming_error_still_propagates(monkeypatch):
    def fail(*_args, **_kwargs):
        raise RuntimeError("implementation defect")

    monkeypatch.setattr(report, "analyze_search_result", fail)
    with pytest.raises(RuntimeError, match="implementation defect"):
        fitting.run_analysis(_request())
