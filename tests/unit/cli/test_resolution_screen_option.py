"""The fit CLI inherits the saved resolution screen unless explicitly overridden."""

import json
from dataclasses import replace

import pytest
from tests.integration.test_automatic_publication_roundtrip import _synthetic_project

import xrr_fitter.api as api
from xrr_fitter.cli.main import build_parser, main

ENABLE = "--experimental-resolution-screen"
DISABLE = "--no-experimental-resolution-screen"
NO_HISTORY = ("--no-history-read", "--no-history-write")


@pytest.mark.parametrize("flags,choice", [((), None), ((ENABLE,), True), ((DISABLE,), False)])
def test_fit_parser_keeps_screen_choice_separate_from_history(flags, choice):
    args = build_parser().parse_args(["fit", "project.json", *flags, *NO_HISTORY])
    assert args.experimental_resolution_screen is choice
    assert args.no_history_read and args.no_history_write


def _run_fit(project, tmp_path, capsys, *flags):
    source, output = tmp_path / "source.json", tmp_path / "result.json"
    api.save_project(project, source)
    original = source.read_bytes()
    code = main(["fit", str(source), *flags, *NO_HISTORY, "--json-progress", "--output", str(output)])
    streams = capsys.readouterr()
    assert code in {0, 1}, streams.err
    assert source.read_bytes() == original
    records = list(map(json.loads, streams.out.splitlines()))
    assert records[-1]["type"] == "fit_summary"
    return output, streams.err


def test_legacy_fit_keeps_the_saved_config_and_does_not_announce_screening(tmp_path, capsys):
    project = _synthetic_project(tmp_path, periodic=False)
    output, stderr = _run_fit(project, tmp_path, capsys)
    before = json.loads((tmp_path / "source.json").read_bytes())["fit_config"]
    assert "resolution_screen" not in before
    assert json.loads(output.read_bytes())["fit_config"] == before
    assert "实验" not in stderr


@pytest.mark.parametrize("entry", [(), ("--auto",)], ids=["manual", "automatic"])
@pytest.mark.parametrize(
    "saved,flags,expected",
    [
        (None, (ENABLE,), "grid-gh-v1"),
        ("grid-gh-v1", (), "grid-gh-v1"),
        ("grid-gh-v1", (DISABLE,), None),
    ],
    ids=["enable", "inherit", "disable"],
)
def test_fit_reports_and_saves_the_effective_screen(tmp_path, capsys, entry, saved, flags, expected):
    project = _synthetic_project(tmp_path, periodic=False)
    config = replace(project.fit_config, resolution_screen=saved)
    project = api.set_fit_config(project, config)
    output, stderr = _run_fit(project, tmp_path, capsys, *entry, "--strategy", "local", "--skip-profiles", *flags)
    reopened = api.load_project(output)
    assert reopened.fit_config.resolution_screen == expected
    assert reopened.fit_config.skip_profiles
    assert reopened.datasets[0].last_valid_result is not None
    if expected is None:
        assert "resolution_screen" not in json.loads(output.read_bytes())["fit_config"]
        assert "实验" not in stderr
    else:
        assert all(text in stderr for text in ("实验", "单片", "全局", "A/B/E", "最终", "精确复评"))
