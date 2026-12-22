"""Global previews may participate in a trial without becoming certified."""

from dataclasses import replace

from tests.unit.services.test_automatic_periodic_sharing import _preview_point

from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.services import fitting
from xrr_fitter.services.fitting_phases import joint_selection


def _global_trial():
    point = _preview_point()
    config = replace(point.problem.config, automatic_strategy="global", batch_fit_mode="auto-joint")
    point = replace(point, problem=replace(point.problem, config=config))
    return fitting.fit_automatic_prepared_dataset(point)


def test_explicit_global_trial_requires_a_complete_owned_e_stage_not_just_a_label():
    prefit = _global_trial()
    assert prefit.reason == "profiles_skipped"
    assert joint_selection._prefit_isolation_reason(prefit, assess_automatic_quality) is None
    assert not prefit.passed
    for bad in _damaged_results(prefit.fit_result):
        damaged = replace(prefit, fit_result=bad)
        assert joint_selection._prefit_isolation_reason(damaged, assess_automatic_quality) is not None


def _damaged_results(result):
    return (
        replace(result, stage_summaries=result.stage_summaries[1:]),
        replace(result, skipped_stages=("C",)),
        replace(
            result,
            stage_summaries=tuple(
                replace(s, search_evidence=()) if s.stage == "E" else s for s in result.stage_summaries
            ),
        ),
    )
