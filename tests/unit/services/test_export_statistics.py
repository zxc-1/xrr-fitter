"""The publication group, actual joint projection and layer sample are distinct."""

from dataclasses import replace

from tests.support.model_cases import project
from tests.unit.services.test_automatic_results import _point

from xrr_fitter.model.automation import AutomaticRole
from xrr_fitter.model.fit_intent import FitExecution
from xrr_fitter.services.results import export_statistics, summarize_automatic_results


def _row(key, *, role=AutomaticRole.SINGLE, mode="auto-joint", batch="batch-1", passed=True, member=True):
    row = _point(key, thicknesses=(90.0,), passed=passed)
    state = replace(row.automation, role=role, import_batch_id=batch, statistics_member=passed and member)
    execution = FitExecution("local", mode, True, ("local",), ())
    return replace(row, automation=state, last_valid_result=replace(row.last_valid_result, execution=execution))


def _statistics(*datasets):
    return export_statistics(project(*datasets), {d.dataset_id: d.last_valid_result.best_candidate for d in datasets})


def test_independent_members_never_merge_on_identical_group_ids():
    rows = tuple(_row(name, mode="independent") for name in ("P1", "P2"))
    assert [s.count for s in summarize_automatic_results(project(*rows)).uniformity] == [1, 1]
    for value in _statistics(*rows).values():
        assert value.selected_count == value.passed_count == 2
        assert value.actual_joint_count == 0
        assert dict(value.layer_statistics_counts) == {"component.0": 1}


def test_execution_preview_overrides_stale_passed_statistics():
    row = _row("P1", mode="independent")
    result = row.last_valid_result
    provisional = replace(result, execution=replace(result.execution, preview=True))
    row = replace(row, last_valid_result=provisional)
    summary = summarize_automatic_results(project(row))
    assert not summary.datasets[0].statistics_member
    assert not summary.uniformity
    counts = _statistics(row)["P1"]
    assert counts.passed_count == 0 and not counts.statistics_member
    assert dict(counts.layer_statistics_counts) == {"component.0": 0}


def test_routing_or_isolation_without_a_joint_projection_is_not_execution():
    prefit = _row("P1", role=AutomaticRole.JOINT, passed=False)
    isolated = _row("P2", role=AutomaticRole.ISOLATED_RETRY, passed=False)
    for value in _statistics(prefit, isolated).values():
        assert value.actual_joint_count == value.isolated_retry_count == value.passed_count == 0
        assert not value.joint_members
        assert dict(value.layer_statistics_counts) == {"component.0": 0}


def test_passed_count_is_not_the_number_of_statistics_members_or_other_batches():
    rows = (_row("P1"), _row("P2", member=False), _row("P3", batch="other"))
    assert [s.count for s in summarize_automatic_results(project(*rows)).uniformity] == [1, 1]
    counts = _statistics(*rows)
    assert counts["P1"].selected_count == counts["P1"].passed_count == 2
    assert counts["P3"].selected_count == counts["P3"].passed_count == 1
    assert dict(counts["P2"].layer_statistics_counts) == {"component.0": 1}


def test_selected_alternative_shows_its_own_thickness_but_never_inherits_statistics():
    row = _row("P1", mode="independent")
    result = row.last_valid_result
    winner = result.best_candidate
    other = replace(
        winner,
        candidate_id="other",
        parameters=_point("P1", thicknesses=(110.0,), passed=False).last_valid_result.best_candidate.parameters,
    )
    dataset = replace(row, last_valid_result=replace(result, candidates=(winner, other)))
    value = project(dataset)
    value = replace(value, ui_state=replace(value.ui_state, selected_candidate_ids=(("P1", "other"),)))

    summary = summarize_automatic_results(value)
    assert summary.datasets[0].layers[0].thickness_a == 110.0
    assert not summary.datasets[0].statistics_member
    assert not summary.uniformity
    counts = export_statistics(value, {"P1": other})["P1"]
    assert not counts.statistics_member
    assert counts.passed_count == 0
    assert dict(counts.layer_statistics_counts) == {"component.0": 0}
