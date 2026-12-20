"""Unit tests for C extension wheel member accounting in distribution_archive."""

from __future__ import annotations

import sys
import sysconfig
import zipfile
from pathlib import Path, PurePosixPath


def test_wheel_members_account_for_declared_c_extensions(
    tmp_path: Path,
    load_tool_module,
) -> None:
    """Declared [[tool.setuptools.ext-modules]] map to compiled wheel binaries."""
    load_tool_module("verify_distribution")
    module = sys.modules["distribution_archive"]
    suffix = sysconfig.get_config_var("EXT_SUFFIX") or ".so"
    (tmp_path / "pyproject.toml").write_text(
        """[project]
name = "xrr-fitter"
version = "0.2.0"

[[tool.setuptools.ext-modules]]
name = "xrr_fitter.physics._kernel"
sources = ["src/xrr_fitter/physics/_kernel.c"]
""",
        encoding="utf-8",
    )
    wheel = tmp_path / "xrr_fitter-0.2.0-cp312-cp312-macosx_14_0_arm64.whl"
    root = "xrr_fitter-0.2.0.dist-info"
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr("xrr_fitter/__init__.py", "")
        archive.writestr("xrr_fitter/physics/_kernel.c", "")
        archive.writestr(f"xrr_fitter/physics/_kernel{suffix}", b"\xcf\xfa\xed\xfe")
        for name in ("METADATA", "RECORD", "WHEEL", "top_level.txt"):
            archive.writestr(f"{root}/{name}", "")
    inputs = (
        PurePosixPath("src/xrr_fitter/__init__.py"),
        PurePosixPath("src/xrr_fitter/physics/_kernel.c"),
    )
    module._verify_wheel_members(tmp_path, wheel, inputs, {"wheel_content_policy": {"forbidden_roots": []}})


def test_c_extension_compiler_flags_separate_msvc_and_unix(load_tool_module) -> None:
    """MSVC receives /std:c11 /O2 /fp:precise /Brepro + /BREPRO without GCC -g0 flags."""
    module = load_tool_module("c_extension_build")

    assert module.compiler_flags("msvc") == (["/std:c11", "/O2", "/fp:precise", "/Brepro"], ["/BREPRO"])
    assert module.compiler_flags("unix") == (["-std=c11", "-O3", "-g0"], [])


def test_deterministic_build_ext_attaches_msvc_flags(load_tool_module, monkeypatch) -> None:
    """DeterministicBuildExt appends toolchain flags before delegating to setuptools."""
    from types import SimpleNamespace

    module = load_tool_module("c_extension_build")
    fake_ext = SimpleNamespace(extra_compile_args=[], extra_link_args=[])
    cmd = module.DeterministicBuildExt.__new__(module.DeterministicBuildExt)
    cmd.compiler = SimpleNamespace(compiler_type="msvc")
    cmd.extensions = [fake_ext]
    called: list[bool] = []
    monkeypatch.setattr(module.build_ext, "build_extensions", lambda _self: called.append(True))
    cmd.build_extensions()
    assert (called, fake_ext.extra_compile_args, fake_ext.extra_link_args) == (
        [True],
        ["/std:c11", "/O2", "/fp:precise", "/Brepro"],
        ["/BREPRO"],
    )


def test_package_downloads_prepare_report_succeeds_without_setuptools(
    tmp_path: Path,
    load_tool_module,
    monkeypatch,
) -> None:
    """Bootstrap package steps run before setuptools exists and must not stage _kernel."""
    root = Path(__file__).resolve().parents[3]
    downloads = load_tool_module("package_downloads")
    monkeypatch.setitem(sys.modules, "setuptools", None)
    monkeypatch.setitem(sys.modules, "setuptools.command", None)
    monkeypatch.setitem(sys.modules, "setuptools.command.build_ext", None)
    monkeypatch.delitem(sys.modules, "c_extension_build", raising=False)

    report, guard, environment = downloads.prepare_report(root, tmp_path / "bootstrap-report")
    guard()

    assert set(environment) >= {"XDG_CACHE_HOME", "MPLCONFIGDIR"}
    assert not (report / "ext").exists()
