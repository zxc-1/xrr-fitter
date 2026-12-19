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
