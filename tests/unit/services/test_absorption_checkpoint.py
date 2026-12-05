from __future__ import annotations

import pytest
from tests.unit.services.test_absorption_recovery import _coupled_problem, _limited_local_budget, _recover
from tests.unit.services.test_fitting import _automatic_prepared

from xrr_fitter.fit.pipeline import FitSearchRequest, completed_search_checkpoint, run_fit_search
from xrr_fitter.fit.resume import validate_resume_checkpoint


@pytest.mark.parametrize("absorption", [0.0, 4e-6], ids=["rejected", "accepted"])
def test_absorption_search_evidence_can_resume(absorption) -> None:
    problem = _limited_local_budget(_coupled_problem(absorption), 2)
    search = run_fit_search(FitSearchRequest("curve", problem))
    prepared, recovered = _recover(_automatic_prepared(problem), search)
    assert (prepared.problem is not problem) == bool(absorption)
    assert recovered.stage_summaries[-1].total_nfev > search.stage_summaries[-1].total_nfev
    checkpoint = completed_search_checkpoint(prepared.problem, recovered)

    resumed = validate_resume_checkpoint(prepared.problem, checkpoint, reserved_child_seeds=search.child_seeds)

    assert resumed.stage_summaries == recovered.stage_summaries
