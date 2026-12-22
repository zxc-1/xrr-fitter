from dataclasses import replace

import pytest

from xrr_fitter.io.project_codec import _setting_from_dict, _setting_to_dict
from xrr_fitter.model.parameters import ParameterSetting


@pytest.mark.parametrize("source", ["default", "user", "result"])
def test_explicit_initial_source_survives_wire_round_trip_and_range_change(source):
    setting = ParameterSetting("layer.thickness_a", 100.0, 20.0, 140.0, initial_source=source)
    revised = replace(setting, upper=150.0)
    assert _setting_from_dict(_setting_to_dict(revised)).initial_source == source


def test_unknown_source_keeps_the_legacy_wire_representation():
    setting = ParameterSetting("layer.thickness_a", 100.0, 20.0, 140.0)
    payload = _setting_to_dict(setting)
    assert "initial_source" not in payload
    assert _setting_from_dict(payload).initial_source is None
    for invalid in ("", "locked", None):
        with pytest.raises(ValueError, match="initial_source"):
            _setting_from_dict(dict(payload, initial_source=invalid))
