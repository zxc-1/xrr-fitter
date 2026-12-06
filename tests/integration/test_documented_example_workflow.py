"""The user guide's example workflow (section 10) runs exactly as it is written.

The Python block is read from ``docs/user-guide.md`` and executed verbatim in a
directory holding copies of the four example files, so a renamed keyword or a
removed call in the published code fails here instead of in a reader's session.
Only the search budget of the project the block loads is reduced; every documented
call (parameter freedom, validation, preflight, fitting, candidate selection,
saving and export) still runs for real.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import replace
from pathlib import Path

import xrr_fitter.api as api

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "user-guide.md"
EXAMPLE_FILES = ("single-layer.xy", "single-layer.xrrproj.json", "mo-si-periodic.xy", "mo-si-periodic.xrrproj.json")


def _documented_code() -> str:
    """The section's Python block, padded so tracebacks cite lines of the guide itself."""
    text = GUIDE.read_text(encoding="utf-8")
    start = text.index("\n## 10. ")
    section = text[start : text.index("\n## 11. ", start)]
    blocks = tuple(re.finditer(r"```python\n(.*?)```", section, flags=re.DOTALL))
    assert len(blocks) == 1, "section 10 must keep exactly one runnable Python block"
    preceding_lines = text[: start + blocks[0].start(1)].count("\n")
    return "\n" * preceding_lines + blocks[0].group(1)


def _quick(project: api.XrrProject) -> api.XrrProject:
    budget = replace(
        project.fit_config.budget,
        short_de_maxiter=0,
        full_de_maxiter=0,
        local_min_nfev=5,
        local_nfev_per_parameter=1,
        bootstrap_samples=1,
        diagnostic_samples=1,
    )
    config = replace(
        api.FitConfig.fast(project.master_seed),
        budget=budget,
        local_workers=1,
        profile_steps=5,
        scale_prior_enabled=False,
    )
    return replace(project, fit_config=config)


def test_the_documented_example_workflow_runs_as_written(tmp_path, monkeypatch, capsys) -> None:
    examples = tmp_path / "examples"
    examples.mkdir()
    for name in EXAMPLE_FILES:
        shutil.copy2(ROOT / "examples" / name, examples / name)
    load_project = api.load_project
    monkeypatch.setattr(api, "load_project", lambda path: _quick(load_project(path)))
    monkeypatch.chdir(tmp_path)

    exec(compile(_documented_code(), str(GUIDE), "exec"), {})

    run_directory = Path(capsys.readouterr().out.strip())
    assert run_directory.is_dir()
    assert any(run_directory.iterdir())
    fitted = load_project(examples / "single-layer-fitted.xrrproj.json")
    assert fitted.datasets[0].last_valid_result is not None
    assert fitted.ui_state.selected_candidate_ids
