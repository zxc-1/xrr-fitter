"""Local checks for the manually dispatched x64 build. No application imports."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def gui_files(names):
    rows = [name.strip().replace("\\", "/") for name in names]
    expected = [
        "xrr_fitter/physics/_kernel.cp312-win_amd64.pyd",
        "orsopy/fileio/schema/refl_header.schema.json",
        "periodictable/f0_WaasKirf.dat",
        *("xrr_fitter/gui/fonts/" + name + ".ttf" for name in (
            "Inter-VF", "NotoSansSC-VF", "PlusJakartaSans-VF", "MesloLGS-Bold", "MesloLGS-Regular"
        )),
    ]
    if any(rows.count(name) != 1 for name in expected):
        raise ValueError(f"missing or duplicate resources: {[(name, rows.count(name)) for name in expected if rows.count(name) != 1]}")
    if len([s for s in rows if s.startswith("xrr_fitter/physics/_kernel.") and s.endswith(".pyd")]) != 1:
        raise ValueError("expected exactly one compiled kernel")
    return sorted(expected)


def msvc(log):
    compile_lines = [s.strip() for s in log.splitlines() if "cl.exe" in s.lower() and "_kernel.c" in s]
    link_lines = [s.strip() for s in log.splitlines() if "link.exe" in s.lower() and "_kernel" in s and ".pyd" in s]
    flags = {"/std:c11", "/O2", "/fp:precise", "/Brepro"}
    if not compile_lines or any(not flags <= set(line.split()) or re.search(r"/fp:fast\b", line, re.I)
                                for line in compile_lines):
        raise ValueError(f"unexpected compiler commands {compile_lines}")
    if not link_lines or any("/BREPRO" not in line.split() for line in link_lines):
        raise ValueError(f"unexpected linker commands {link_lines}")
    return {"compile": compile_lines, "link": link_lines}


def artifact(path):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"size": path.stat().st_size, "sha256": digest, "name": path.name}


def gui(exe, out):
    viewer = Path(sys.executable).with_name("pyi-archive_viewer.exe")
    listing = subprocess.check_output([str(viewer), "-l", "-b", str(exe)])
    (out / "contents.txt").write_bytes(listing)
    resources = gui_files(listing.decode("utf-8", "replace").splitlines())
    with exe.open("rb") as stream:
        if stream.read(2) != b"MZ" or exe.stat().st_size < 1048576:
            raise ValueError("invalid executable")
    process = subprocess.Popen([str(exe)], cwd=out)
    try:
        code = process.wait(timeout=25)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], check=True)
        process.wait(timeout=20)
    else:
        raise ValueError(f"GUI stopped prematurely with {code}")
    return {"exe": artifact(exe), "expected_resources": resources, "alive_seconds": 25}


def record(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
    print(path, flush=True)


if __name__ == "__main__":
    action, file, folder = sys.argv[1:]
    path, out = Path(file), Path(folder)
    if action == "gui":
        record(out / "production.json", gui(path, out))
    elif action == "msvc":
        record(out / "msvc.json", msvc(path.read_text(encoding="utf-8-sig")))
    elif action == "cli":
        from cli_replay import verify_export
        record(out / "console.json", {"exe": artifact(path), "export": verify_export(out / "export")})
    else:
        raise ValueError(action)
