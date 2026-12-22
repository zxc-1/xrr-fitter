"""Generate an isolated GUI test spec or exercise the resulting executable twice."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
INPUTS = {
    "bounded.xrrproj.json": "fbb881071b7edb99fcd37360e0cacb2b77befe19bec1cad1c28560036420ae6e",
    "bounded.xy": "ed289a1d34cd9d5a5f7017f972283c90d7010dda7c67b3cf3692aa40f122be87",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render(text):
    for before, after in (
        ('pathex=[str(source_root / "src")]', f'pathex=[str(source_root / "src"), {str(HERE)!r}]'),
        ('runtime_hooks=[]', f'runtime_hooks=[{str(HERE / "rth_frozen.py")!r}]'),
        ('hiddenimports=["xlsxwriter", "xrr_fitter.physics._kernel"]',
         'hiddenimports=["xlsxwriter", "xrr_fitter.physics._kernel", "frozen_observer", "PySide6.QtTest"]'),
        ('name="xrr-fitter"', 'name="xrr-fitter-probe"'),
    ):
        if text.count(before) != 1:
            raise ValueError("unexpected production spec: " + before)
        text = text.replace(before, after)
    return text


def copy_inputs(folder, root):
    for name, expected in INPUTS.items():
        data = (folder / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("wrong synthetic input: " + name)
        with (root / name).open("xb") as f:
            f.write(data)


def verify(first, child, restart, qt):
    if not (first["closed"] and restart["closed"] and first["qt"] == restart["qt"] == qt
            and first["pid"] != restart["pid"] and child["pid"] == first["worker_pid"] != first["pid"]
            and child["ppid"] == first["pid"] and child["start_method"] == "spawn"
            and child["phase"] == "fit" and "worker_pid" not in restart and child["native_calls"] > 0):
        raise ValueError("process, Qt or kernel call mismatch")
    if not (first["kernel_sha256"] == child["kernel_sha256"] == restart["kernel_sha256"]
            and first["result"] == child["result"] == restart["result"]
            and first["saved_sha256"] == restart["saved_sha256"]):
        raise ValueError("kernel, fit or saved bytes changed")


def run(args):
    smoke = args.action == "mac-smoke"
    if smoke:
        if sys.platform != "darwin":
            raise ValueError("mac-smoke requires macOS")
        cmd = [sys.executable, "-IB", str(HERE / "test_frozen.py")]
    else:
        if sys.platform != "win32" or platform.machine().upper() != "AMD64" or sys.maxsize != 2**63-1:
            raise ValueError("native Windows x64 required")
        exe = args.exe.resolve(strict=True)
        if exe.name != "xrr-fitter-probe.exe":
            raise ValueError("use only the instrumented executable")
        cmd = [str(exe)]
    root = args.out.resolve()
    root.mkdir()
    copy_inputs(args.inputs, root)
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "PROCESSOR_ARCHITECTURE",
        "NUMBER_OF_PROCESSORS", "SYSTEMDRIVE", "OS", "LANG", "PROCESSOR_IDENTIFIER"}}
    for key in ("HOME", "TEMP", "APPDATA", "LOCALAPPDATA", "MPLCONFIGDIR", "XDG_CACHE_HOME", "XDG_CONFIG_HOME"):
        (root / key).mkdir()
        env[key] = str(root / key)
    env.update(TMP=env["TEMP"], TMPDIR=env["TEMP"], USERPROFILE=env["HOME"], CFFIXED_USER_HOME=env["HOME"],
               PYTHONDONTWRITEBYTECODE="1", QT_QPA_PLATFORM=args.qt, PROBE_ROOT=str(root), MPLBACKEND="Agg")
    for key in ("OMP", "OPENBLAS", "MKL", "BLIS", "NUMEXPR"):
        env[key + "_NUM_THREADS"] = "1"
    env["VECLIB_MAXIMUM_THREADS"] = "1"
    if smoke:
        env["PROBE_SMOKE_SOURCE"] = str(args.source.resolve(strict=True))
    else:
        env["HOMEDRIVE"], env["HOMEPATH"] = os.path.splitdrive(env["HOME"])
    binary = sha(Path(cmd[-1]))
    records = []
    for phase in ("fit", "restart"):
        with (root / (phase + ".log")).open("xb") as log:
            proc = subprocess.Popen(cmd, env=dict(env, PROBE_PHASE=phase), cwd=root,
                                    stdout=log, stderr=subprocess.STDOUT)
            try:
                rc = proc.wait(timeout=300)
            except subprocess.TimeoutExpired:
                if smoke:
                    proc.kill()
                else:
                    subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], check=True)
                proc.wait(timeout=10)
                raise
        if rc or list(root.glob("error-*.json")):
            raise RuntimeError(f"{phase} failed, exit {rc}. Inspect phase logs and error records.")
        rec = json.loads((root / (phase + ".json")).read_bytes())
        if rec["phase"] != phase or rec["frozen"] != (not smoke) or sha(root / "saved.xrrproj.json") != rec["saved_sha256"]:
            raise ValueError("wrong phase, host or saved artifact")
        records.append(dict(rec, launcher_pid=proc.pid, exit=rc))
    first, restart = records
    child_file, = root.glob("child-*.json")
    child = json.loads(child_file.read_bytes())
    verify(first, child, restart, args.qt)
    if child["frozen"] != (not smoke) or sha(Path(cmd[-1])) != binary or any(
            sha(root / n) != h for n, h in INPUTS.items()):
        raise ValueError("wrong worker, binary or input")
    report = dict(mode="mac-source-smoke" if smoke else "windows-instrumented", qt=args.qt,
                  input_sha256=INPUTS, launcher_sha256=binary, fit=first, child=child, restart=restart)
    with (root / "report.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, allow_nan=False, indent=2)
    print(report["mode"], args.qt, "fit/worker/restart", first["pid"], child["pid"], restart["pid"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("spec", "run", "mac-smoke"):
        p = sub.add_parser(action)
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--exe" if action == "run" else "--source", type=Path, required=True)
        if action != "spec":
            p.add_argument("--inputs", type=Path, required=True)
            p.add_argument("--qt", choices=["offscreen"] if action == "mac-smoke" else ["windows", "offscreen"],
                           default="offscreen" if action == "mac-smoke" else "windows")
    args = parser.parse_args()
    if args.action == "spec":
        spec = args.source / "packaging/windows/xrr-fitter.spec"
        content = render(spec.read_text(encoding="utf-8"))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as f:
            f.write(content)
    else:
        run(args)
