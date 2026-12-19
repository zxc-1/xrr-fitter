"""Free absorption uses the same stage ledger and checkpoint as all material axes."""

import pytest
from tests.unit.services.test_absorption_recovery import _coupled_problem, _limited_local_budget

from xrr_fitter.fit.pipeline import FitSearchRequest, completed_search_checkpoint, run_fit_search
from xrr_fitter.fit.resume import validate_resume_checkpoint


@pytest.mark.parametrize("absorption", [0.0, 4e-6])
def test_absorption_search_evidence_can_resume(absorption):
    problem = _limited_local_budget(_coupled_problem(absorption), 2)
    search = run_fit_search(FitSearchRequest("curve", problem))
    checkpoint = completed_search_checkpoint(problem, search)
    resumed = validate_resume_checkpoint(problem, checkpoint, reserved_child_seeds=search.child_seeds)
    assert resumed.stage_summaries == search.stage_summaries
    assert any(v.name.endswith("sld_imag_a2") for v in problem.variables)
    assert all(not d.locked for d in search.parameter_definitions if d.name.endswith("sld_imag_a2"))
