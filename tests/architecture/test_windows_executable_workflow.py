from __future__ import annotations

import re
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "windows-executable.yml"


def _workflow() -> dict[str, object]:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _step(name: str) -> dict[str, object]:
    steps = _workflow()["jobs"]["build"]["steps"]
    matches = tuple(step for step in steps if step.get("name") == name)
    assert len(matches) == 1
    return matches[0]


def test_release_version_module_declares_semver() -> None:
    payload = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = payload["project"]
    version_module = (ROOT / "src" / "xrr_fitter" / "version.py").read_text(encoding="utf-8")

    assert "version" not in project
    assert project["dynamic"] == ["version"]
    assert payload["tool"]["setuptools"]["dynamic"]["version"] == {
        "attr": "xrr_fitter.version.__version__",
    }
    match = re.search(r'^__version__ = "([0-9]+\.[0-9]+\.[0-9]+)"$', version_module, re.MULTILINE)
    assert match is not None


def test_windows_spec_collects_orsopy_schema_files() -> None:
    spec_text = (ROOT / "packaging" / "windows" / "xrr-fitter.spec").read_text(encoding="utf-8")

    assert 'collect_data_files("orsopy", subdir="fileio/schema")' in spec_text
    assert 'collect_data_files("xrr_fitter", subdir="gui/fonts")' in spec_text
    assert 'excludes=["orsopy.slddb"]' in spec_text
    assert 'binaries=[(str(kernel_binaries[0]), "xrr_fitter/physics")]' in spec_text
    assert '"xrr_fitter.physics._kernel"' in spec_text


def test_audit_windows_stages_compiled_kernel_for_cli_and_pyinstaller() -> None:
    audit_text = (ROOT / ".github" / "workflows" / "audit-windows.yml").read_text(encoding="utf-8")

    assert (
        'tools/c_extension_build.py --repo-root "$env:GITHUB_WORKSPACE" --output-dir "$env:AUDIT_ROOT/ext"'
        in audit_text
    )
    assert '--add-binary "$env:KERNEL_BINARY;xrr_fitter/physics"' in audit_text
    assert "--hidden-import xrr_fitter.physics._kernel" in audit_text


def test_windows_workflow_supports_release_calls_and_manual_retries() -> None:
    triggers = _workflow()["on"]
    for trigger in ("workflow_call", "workflow_dispatch"):
        inputs = triggers[trigger]["inputs"]
        assert inputs["source_ref"]["required"] is True
        assert inputs["expected_commit"]["required"] is True
        assert "default" not in inputs["source_ref"]
        assert "default" not in inputs["expected_commit"]


def test_windows_workflow_derives_asset_names_from_installed_version() -> None:
    workflow_text = WORKFLOW.read_text(encoding="utf-8")
    install = _step("Install locked build environment")["run"]
    build = _step("Build standalone executable")["run"]
    verify = _step("Verify executable and smoke-test GUI startup")["run"]
    manifest = _step("Write executable manifest")["run"]

    assert ("python -c \"import importlib.metadata; print(importlib.metadata.version('xrr-fitter'))\"") in install
    assert "XRR_PACKAGE_VERSION=$packageVersion" in install
    assert '"$release/xrr-fitter-$env:XRR_PACKAGE_VERSION-windows-x86_64.exe"' in build
    assert ('"$env:RUNNER_TEMP/windows-release/xrr-fitter-$env:XRR_PACKAGE_VERSION-windows-x86_64.exe"') in verify
    assert '$filename = "xrr-fitter-$env:XRR_PACKAGE_VERSION-windows-x86_64.exe"' in manifest
    assert '"$release/xrr-fitter-$env:XRR_PACKAGE_VERSION-windows-x86_64.json"' in manifest
    assert "xrr-fitter-0.2.0-windows-x86_64" not in workflow_text


def test_windows_artifact_name_is_not_hardcoded_to_r23() -> None:
    upload = _step("Upload Windows release assets")
    assert upload["with"]["name"] == "xrr-windows-executable-${{ inputs.expected_commit }}"
