"""Direct refinements do not claim credit for A-E unless global search ran."""

import pytest

from xrr_fitter import api
from xrr_fitter.gui.fitting.progress import ProgressView
from xrr_fitter.gui.fitting.studio_timeline import StudioStageTimeline


def _view(qtbot, strategy, route):
    view = ProgressView(studio_mode=True)
    qtbot.addWidget(view)
    view.set_weighting(route)
    view.set_intent("independent", strategy)
    return view


@pytest.mark.parametrize("route", ["manual", "joint", "automatic"])
def test_smart_progress_moves_through_real_stages_before_publication(qtbot, route):
    view = _view(qtbot, "smart", route)
    readings = []
    for stage, label in (("local", "局部精修"), ("multistart", "多起点复核"), ("A", "初筛候选"), ("E", "最终种子搜索")):
        view.set_progress(api.FitProgress("sample", stage, 1, 1, 0.2, stage))
        assert label in view.stage_label.text() and label in view.studio_hero.stage_title.text()
        readings.append(view.bar.value())
    assert 0 < readings[0] < readings[1] < readings[2] < readings[3] < view.bar.maximum()
    view.mark_completed()
    assert view.overall_percent() == 100


@pytest.mark.parametrize("final_frame", [True, False])
def test_local_only_progress_does_not_mark_global_search_done(qtbot, final_frame):
    view = _view(qtbot, "local", "manual")
    timeline = StudioStageTimeline()
    qtbot.addWidget(timeline)
    view.timeline_changed.connect(lambda live, done, paused: timeline.sync_stages(live, done, paused=paused))
    view.set_progress(api.FitProgress("sample", "local", 1, 1, 0.2, "complete"))
    assert 0 < view.overall_percent() < 100
    assert "局部精修" in view.status_summary().stage
    if final_frame:
        view.set_progress(api.FitProgress("sample", "finalizing", 1, 1, 0.2, "complete"))
    view.mark_completed()
    assert timeline._rows["A"].isHidden() and timeline._rows["local"]._state == "done"
    view.reset()
    assert not timeline._rows["A"].isHidden() and timeline._rows["local"].isHidden()
