"""PyInstaller recipe for the Windows x86-64 standalone executable."""

from __future__ import annotations

import os
import sysconfig
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files


source_root = Path(os.environ["XRR_SOURCE_ROOT"]).resolve()
entrypoint = source_root / "src/xrr_fitter/__main__.py"
if not entrypoint.is_file():
    raise ValueError(f"XRR source entry point is missing: {entrypoint}")

platlib = Path(sysconfig.get_paths()["platlib"])
kernel_candidates = sorted((platlib / "xrr_fitter" / "physics").glob("_kernel*"))
kernel_binaries = [
    path for path in kernel_candidates if path.is_file() and path.suffix.lower() in {".pyd", ".so", ".dll"}
]
if len(kernel_binaries) != 1:
    raise FileNotFoundError(f"expected installed xrr_fitter.physics._kernel binary in {platlib}, got {kernel_binaries}")

analysis = Analysis(
    [str(entrypoint)],
    pathex=[str(source_root / "src")],
    binaries=[(str(kernel_binaries[0]), "xrr_fitter/physics")],
    # orsopy reads refl_header.schema.json from its own package directory at
    # validation time, so the schema has to ship at orsopy/fileio/schema.
    datas=[
        *collect_data_files("periodictable"),
        *collect_data_files("orsopy", subdir="fileio/schema"),
        *collect_data_files("xrr_fitter", subdir="gui/fonts"),
    ],
    hiddenimports=["xlsxwriter", "xrr_fitter.physics._kernel"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # slddb is orsopy's SLD lookup database (~1.2 MB frozen, plus sqlite3).
    # Only Material.generate_density() and Layer.resolve_names() reach it, and
    # only for materials given without density; our export path writes headers
    # and never calls either, so excluding it trades that lookup for size.
    excludes=["orsopy.slddb"],
    noarchive=False,
    optimize=0,
)
archive = PYZ(analysis.pure)

executable = EXE(
    archive,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    [],
    name="xrr-fitter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch="x86_64",
    codesign_identity=None,
    entitlements_file=None,
)
