#!/usr/bin/env python3
"""Cross-platform deterministic build helper for the C11 physics kernel."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import zipfile
from pathlib import Path

from setuptools.command.build_ext import build_ext


def compiler_flags(compiler_type: str) -> tuple[list[str], list[str]]:
    """Return deterministic, optimized C11 compile and link flags per toolchain."""
    if compiler_type == "msvc":
        return ["/std:c11", "/O2", "/fp:precise", "/Brepro"], ["/BREPRO"]
    return ["-std=c11", "-O3", "-g0"], []


class DeterministicBuildExt(build_ext):
    """Attach toolchain-appropriate C11 optimization and reproducibility flags."""

    def build_extensions(self) -> None:
        compiler_type = getattr(self.compiler, "compiler_type", "unix")
        compile_args, link_args = compiler_flags(compiler_type)
        for ext in self.extensions:
            ext.extra_compile_args = [*(ext.extra_compile_args or ()), *compile_args]
            ext.extra_link_args = [*(ext.extra_link_args or ()), *link_args]
        super().build_extensions()


def kernel_stage_cache_dir(kernel_src: Path) -> Path:
    """Return the content-addressed temp package overlay directory for `_kernel.c`."""
    payload = kernel_src.read_bytes() + sys.version.encode("utf-8") + sys.executable.encode("utf-8")
    digest = hashlib.sha256(payload).hexdigest()[:20]
    return Path(tempfile.gettempdir()) / f"xrr-kernel-stage-{digest}"


def compile_kernel_cached(kernel_src: Path) -> Path:
    """Compile `_kernel.c` into a content-addressed temp overlay without polluting the repo."""
    suffix = sysconfig.get_config_var("EXT_SUFFIX") or (".pyd" if os.name == "nt" else ".so")
    stage_dir = kernel_stage_cache_dir(kernel_src)
    pkg_target = stage_dir / "xrr_fitter" / "physics"
    cached = pkg_target / f"_kernel{suffix}"
    if cached.is_file():
        return cached
    with tempfile.TemporaryDirectory(prefix="xrr-kernel-build-") as work:
        work_root = Path(work)
        pkg_dir = work_root / "src" / "xrr_fitter" / "physics"
        tools_dir = work_root / "tools"
        pkg_dir.mkdir(parents=True)
        tools_dir.mkdir(parents=True)
        (work_root / "src" / "xrr_fitter" / "__init__.py").write_bytes(b"")
        (pkg_dir / "__init__.py").write_bytes(b"")
        (tools_dir / "__init__.py").write_bytes(b"")
        shutil.copyfile(Path(__file__), tools_dir / "c_extension_build.py")
        shutil.copyfile(kernel_src, pkg_dir / "_kernel.c")
        (work_root / "pyproject.toml").write_text(
            '[build-system]\nrequires = ["setuptools", "wheel"]\nbuild-backend = "setuptools.build_meta"\n'
            '[project]\nname = "xrr-kernel-stage"\nversion = "0.0.0"\n'
            '[tool.setuptools.package-dir]\n"" = "src"\ntools = "tools"\n'
            '[tool.setuptools.packages.find]\nwhere = ["src"]\n'
            '[tool.setuptools.cmdclass]\nbuild_ext = "tools.c_extension_build.DeterministicBuildExt"\n'
            '[[tool.setuptools.ext-modules]]\nname = "xrr_fitter.physics._kernel"\n'
            'sources = ["src/xrr_fitter/physics/_kernel.c"]\n',
            encoding="utf-8",
        )
        build_lib = work_root / "lib"
        build_env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
        build_env["PYTHONDONTWRITEBYTECODE"] = "1"
        try:
            subprocess.run(
                (
                    sys.executable,
                    "-c",
                    "import sys; from setuptools.build_meta import build_wheel; build_wheel(sys.argv[1])",
                    str(build_lib),
                ),
                cwd=work_root,
                env=build_env,
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as error:
            raise RuntimeError(f"failed to compile _kernel.c:\n{error.stdout}\n{error.stderr}") from error
        wheel = next(build_lib.glob("*.whl"))
        member = f"xrr_fitter/physics/_kernel{suffix}"
        pkg_target.mkdir(parents=True, exist_ok=True)
        (stage_dir / "xrr_fitter" / "__init__.py").write_bytes(b"")
        (pkg_target / "__init__.py").write_bytes(b"")
        tmp_target = cached.with_suffix(cached.suffix + f".{os.getpid()}.tmp")
        with zipfile.ZipFile(wheel) as archive:
            tmp_target.write_bytes(archive.read(member))
        os.replace(tmp_target, cached)
    return cached


def stage_kernel_tree(repo_root: Path, output_dir: Path) -> Path:
    """Stage `_kernel` into an external namespace overlay and return the binary path."""
    kernel_src = repo_root / "src" / "xrr_fitter" / "physics" / "_kernel.c"
    if not kernel_src.is_file():
        raise FileNotFoundError(f"missing C kernel source: {kernel_src}")
    suffix = sysconfig.get_config_var("EXT_SUFFIX") or (".pyd" if os.name == "nt" else ".so")
    target_dir = output_dir / "xrr_fitter" / "physics"
    target_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "xrr_fitter" / "__init__.py").write_bytes(b"")
    (target_dir / "__init__.py").write_bytes(b"")
    binary = target_dir / f"_kernel{suffix}"
    shutil.copyfile(compile_kernel_cached(kernel_src), binary)
    return binary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    binary = stage_kernel_tree(args.repo_root.resolve(), args.output_dir.resolve())
    print(binary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
