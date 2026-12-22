"""Offline installed wheel probe. Run replay.py using CPython 3.12 -IB."""

import argparse
from collections import Counter
from dataclasses import asdict, replace
import hashlib
from importlib.machinery import ExtensionFileLoader
import importlib.metadata
import json
import multiprocessing as mp
from multiprocessing.util import Finalize
import ntpath
import os
from pathlib import Path, PureWindowsPath
import platform
import runpy
import struct
import subprocess
import sys
import sysconfig
import threading
from time import monotonic
from zipfile import ZipFile

SCRIPT = Path(__file__).resolve()
WORK = Path.cwd().resolve()
KERNEL = "xrr_fitter.physics._kernel"
SITE = Path(sysconfig.get_path("platlib")).resolve()
N = 128
INPUTS = {
    "bounded.xrrproj.json": "fbb881071b7edb99fcd37360e0cacb2b77befe19bec1cad1c28560036420ae6e",
    "bounded.xy": "ed289a1d34cd9d5a5f7017f972283c90d7010dda7c67b3cf3692aa40f122be87",
}
LIMITS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
)


def host_check(system, machine, tag, mac):
    if mac:
        if system != "darwin" or machine != "arm64" or not tag.startswith("macosx"):
            raise ValueError("--mac-smoke requires macOS arm64")
    elif (system, machine.upper(), tag) != ("win32", "AMD64", "win-amd64"):
        raise ValueError(
            "Native Windows AMD64 only. Use --mac-smoke for a separate Mac check."
        )


def kernel_key(names, system):
    keys = [
        n
        for n in names
        if n.startswith("xrr_fitter/physics/_kernel.") and n.endswith((".so", ".pyd"))
    ]
    ext = "cp312-win_amd64.pyd" if system == "win32" else "cpython-312-darwin.so"
    if keys != ["xrr_fitter/physics/_kernel." + ext]:
        raise ValueError(
            f"Expected exactly one matching CPython 3.12 extension, got {keys}"
        )
    return keys[0]


def isolated_env(root, original, windows=os.name == "nt"):
    env = {
        k.upper(): v
        for k, v in original.items()
        if k.upper()
        in (
            "SYSTEMROOT",
            "WINDIR",
            "COMSPEC",
            "PATHEXT",
            "PROCESSOR_ARCHITECTURE",
            "NUMBER_OF_PROCESSORS",
            "PROCESSOR_IDENTIFIER",
            "SYSTEMDRIVE",
            "OS",
            "LANG",
            "LC_CTYPE",
        )
    }
    if windows:
        system = PureWindowsPath(env["SYSTEMROOT"])
        env["PATH"] = ";".join(
            map(str, (Path(sys.executable).parent, system / "System32", system))
        )
    else:
        env["PATH"] = "/usr/bin:/bin"
    for key in (
        "HOME",
        "APPDATA",
        "LOCALAPPDATA",
        "TEMP",
        "XDG_CACHE_HOME",
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "MPLCONFIGDIR",
    ):
        path = root / key
        path.mkdir()
        env[key] = str(path)
    env.update(
        USERPROFILE=env["HOME"],
        CFFIXED_USER_HOME=env["HOME"],
        TMP=env["TEMP"],
        TMPDIR=env["TEMP"],
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONNOUSERSITE="1",
        PIP_NO_INDEX="1",
        QT_QPA_PLATFORM="offscreen",
        MPLBACKEND="Agg",
        **{key: "1" for key in LIMITS},
    )
    if windows:
        env["HOMEDRIVE"], env["HOMEPATH"] = ntpath.splitdrive(env["HOME"])
    return env


def check_inputs(folder, expected=INPUTS):
    for name, sha256 in expected.items():
        if sha((folder / name).read_bytes()) != sha256:
            raise ValueError(f"Input changed: {name}")


def bounded(folder):
    src = SCRIPT.parents[1] / "bounded"
    check_inputs(src)
    for name in INPUTS:
        with (folder / name).open("xb") as file:
            file.write((src / name).read_bytes())
    check_inputs(folder)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data):
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(data, f, allow_nan=False, ensure_ascii=False, indent=2)


def digest(data):
    def encode(item):
        if hasattr(item, "dtype"):
            return [item.dtype.str, item.shape, sha(item.tobytes())]
        return asdict(item)

    return sha(
        json.dumps(data, default=encode, sort_keys=True, separators=(",", ":")).encode()
    )


def inspect_wheel(wheel):
    # The operator supplies the exact installed wheel, never a source tree.
    with ZipFile(wheel) as archive:
        names = [
            n
            for n in archive.namelist()
            if n.startswith("xrr_fitter/") and not n.endswith("/")
        ]
        binary = kernel_key(names, sys.platform)
        assert len(names) == len(set(names))
        members = {n: sha(archive.read(n)) for n in names}
    return dict(
        wheel=str(wheel),
        wheel_sha256=sha(wheel.read_bytes()),
        kernel=binary,
        members=members,
    )


def verify_install(site, build, system):
    site = site.resolve(strict=True)
    directory = site / "xrr_fitter" / "physics"
    kernels = [
        p.relative_to(site).as_posix()
        for p in directory.glob("_kernel.*")
        if p.is_file()
    ]
    assert kernel_key(kernels, system) == build["kernel"]
    for name, expected in build["members"].items():
        path = site / name
        assert (
            path.resolve().is_relative_to(site / "xrr_fitter")
            and sha(path.read_bytes()) == expected
        ), name


def check_environment():
    assert sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize
    assert Path(sys.prefix).resolve() != Path(sys.base_prefix).resolve()
    assert SITE.is_relative_to(Path(sys.prefix).resolve())
    assert Path.home().resolve() == WORK / "HOME"
    assert all(
        Path(os.environ[k]).resolve().is_relative_to(WORK)
        for k in (
            "TEMP",
            "TMP",
            "TMPDIR",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA",
            "MPLCONFIGDIR",
        )
    )
    assert not any(k.startswith("XRR_") or k == "PYTHONPATH" for k in os.environ)
    assert all(os.environ[k] == "1" for k in LIMITS)
    assert os.environ["QT_QPA_PLATFORM"] == "offscreen"


def origins():
    from xrr_fitter import api

    check_environment()
    assert not api.fit_history_configured()
    build = read(WORK / "wheel.json")
    for name in ("xrr_fitter", "xrr_fitter.physics"):
        assert [Path(x).resolve() for x in sys.modules[name].__path__] == [
            SITE.joinpath(*name.split("."))
        ]
    count = 0
    for name, mod in list(sys.modules.items()):
        if mod and (name == "xrr_fitter" or name.startswith("xrr_fitter.")):
            path = Path(mod.__file__).resolve()
            key = path.relative_to(SITE).as_posix()
            assert sha(path.read_bytes()) == build["members"][key], key
            count += 1
    mod = sys.modules[KERNEL]
    assert isinstance(mod.__loader__, ExtensionFileLoader)
    kernel = Path(mod.__file__).resolve()
    assert kernel == SITE / build["kernel"]
    assert sha(kernel.read_bytes()) == build["members"][build["kernel"]]
    return dict(
        pid=os.getpid(),
        ppid=os.getppid(),
        executable=sys.executable,
        kernel=str(kernel),
        sha256=build["members"][build["kernel"]],
        loader=type(mod.__loader__).__name__,
        wheel_sha256=build["wheel_sha256"],
        start_method=mp.get_start_method(allow_none=True),
        history=False,
        verified_modules=count,
    )


def verify_child(parent, child, pid):
    assert child["pid"] == pid != parent["pid"]
    assert child["ppid"] == parent["pid"] and child["start_method"] == "spawn"
    for key in ("kernel", "sha256", "wheel_sha256", "executable"):
        assert child[key] == parent[key], key


def check_trace(kind, stages, progress, count):
    expected = {"full": (list("BCDE"), 567, 704), "resume": (list("CDE"), 53, 576)}
    assert (stages, progress, count) == expected[kind], (kind, stages, progress, count)


def check_resume_de(full, resumed):
    assert [row["nfev"] for row in full] == [64, 64, 144, 144, 144, 144]
    assert full[2:] == resumed, "resume changed the post-B DE trace"


class Watch:
    """Profile real C entry/return pairs and DE commits; never replace a solver or the kernel."""

    def __init__(self):
        self.active = set()
        self.peak = self.errors = 0
        self.calls = Counter()
        self.trace = []
        self.lock = threading.Lock()
        self.threads = {}
        self.de_calls = Counter()
        self.scores = set()
        self.score_peak = 0

    def profile(self, frame, event, arg):
        if event[0] == "c" and event != "call":
            if getattr(arg, "__name__", "") not in (
                "parratt_reflectivity",
                "parratt_jacobian",
                "smear_parratt",
                "smear_parratt_jacobian",
            ):
                return
            if arg.__self__ is not sys.modules[KERNEL]:
                return
            tid = threading.get_native_id()
            with self.lock:
                if event == "c_call":
                    self.calls[arg.__name__] += 1
                    self.threads[tid] = threading.current_thread().name
                    self.active.add(tid)
                    self.peak = max(self.peak, len(self.active))
                    if tid in self.scores:
                        self.de_calls[tid] += 1
                        self.score_peak = max(
                            self.score_peak, len(self.active & self.scores)
                        )
                else:
                    self.errors += event == "c_exception"
                    self.active.remove(tid)
            return
        if frame.f_globals.get("__name__") != "xrr_fitter.fit.global_search":
            return
        name = frame.f_code.co_qualname
        if name == "solve_global.<locals>.score":
            with self.lock:
                if event == "call":
                    self.scores.add(threading.get_native_id())
                else:
                    self.scores.remove(threading.get_native_id())
        elif name == "solve_global" and event == "call":
            d = frame.f_locals
            self.trace.append(
                dict(
                    seed=int(d["seed"]),
                    start=digest(d["start"]),
                    population=digest(d["population"]),
                    shape=list(d["population"].shape),
                    maxiter=d["maxiter"],
                    rows=[],
                )
            )
        elif name == "solve_global.<locals>.commit" and event == "call":
            d = frame.f_locals
            self.trace[-1]["rows"].append([digest(d["value"]), float(d["cost"]).hex()])
        elif name == "solve_global" and event == "return" and arg is not None:
            self.trace[-1].update(
                nfev=arg.nfev,
                stopped_at=frame.f_locals["generation"][0],
                stop_reason=arg.stop_reason,
                final_population=digest(arg.population),
                trace_matches=[v.hex() for v in arg.trace]
                == [r[1] for r in self.trace[-1]["rows"]],
            )

    def start(self):
        threading.setprofile(self.profile)
        sys.setprofile(self.profile)

    def finish(self):
        sys.setprofile(None)
        threading.setprofile(None)
        return dict(
            origins=origins(),
            calls=self.calls,
            threads=self.threads,
            peak=self.peak,
            de_calls=self.de_calls,
            de_peak=self.score_peak,
            active=list(self.active),
            errors=self.errors,
            running=[
                t.name for t in threading.enumerate() if t.name.startswith("xrr-fit")
            ],
            de=self.trace,
        )


def validate_watch(data, workers):
    assert not data["active"] and not data["errors"] and not data["running"]
    assert data["de"] and all(
        a["trace_matches"] and a["nfev"] == len(a["rows"]) for a in data["de"]
    )
    assert 1 <= data["de_peak"] <= len(data["de_calls"]) <= workers, data["de_calls"]
    assert workers == 1 or data["de_peak"] > 1, data["de_peak"]
    assert data["de_peak"] <= data["peak"] <= workers
    assert min(data["de_calls"].values()) > 0 and sum(data["calls"].values()) >= sum(
        data["de_calls"].values()
    )


def result(fit):
    import numpy as np

    w = fit.best_candidate
    assert w and w.valid and not fit.skipped_stages
    assert len(w.model_normalized) == N and np.isfinite(w.model_normalized).all()
    ex = fit.execution
    assert (
        ex.strategy == "global"
        and not ex.automatic
        and ex.preview is True
        and ex.history_id is None
    )
    assert set("ABCDE") <= set(ex.executed_stages), ex.executed_stages
    return dict(
        winner=w.candidate_id,
        objective=w.objective,
        unit_vector=w.unit_vector.tolist(),
        parameters={p.name: p.value for p in w.parameters},
        model_sha=digest(w.model_normalized),
        residuals_sha=digest(w.residuals),
        samples=len(w.model_normalized),
        nfev=w.nfev,
        stop=w.stop_reason,
        stages=list(ex.executed_stages),
        strategy=ex.strategy,
        preview=ex.preview,
        stage_nfev={s.stage: s.total_nfev for s in fit.stage_summaries},
        stage_sha=digest(fit.stage_summaries),
        candidates_sha=digest(fit.candidates),
        seeds=list(fit.child_seeds),
        confidence=fit.confidence.value,
    )


def matrix(folder):
    from xrr_fitter import api

    p = api.load_project(folder / "bounded.xrrproj.json")
    assert api.inspect_sources(p).valid and not api.fit_history_configured()
    assert (
        p.fit_config.master_seed == 1201
        and p.fit_config.skip_profiles
        and p.fit_config.local_workers == 4
    )
    print("prepared", p.fit_config.budget, flush=True)
    settings = dict(
        master_seed=p.fit_config.master_seed,
        budget=asdict(p.fit_config.budget),
        samples=N,
        sha=p.datasets[0].source_sha256,
        skip_profiles=p.fit_config.skip_profiles,
    )
    write(folder / "config.json", settings)
    ref = None
    for workers in (1, 4, 8):
        project = replace(p, fit_config=replace(p.fit_config, local_workers=workers))
        for kind in ("full", "resume"):
            progress, checkpoints = [], []
            watch = Watch()
            start = monotonic()
            watch.start()
            try:
                outcome = api.fit_project(
                    project,
                    strategy="global",
                    batch_fit_mode="independent",
                    history_read=False,
                    history_write=False,
                    progress_callback=progress.append,
                    checkpoint_callback=checkpoints.append,
                )
            finally:
                observed = watch.finish()
            elapsed = monotonic() - start
            assert (
                not outcome.cancelled
                and outcome.mode == "independent"
                and len(outcome.datasets) == 1
            )
            stats = result(outcome.datasets[0].fit_result)
            check_stages = [
                v.datasets[0].checkpoint.stage
                for v in checkpoints
                if v.datasets[0].checkpoint
            ]
            signature = dict(
                result=stats,
                progress_count=len(progress),
                progress_sha=digest(progress),
                checkpoints=check_stages,
                de_sha=digest(observed["de"]),
            )
            row = dict(
                workers=workers,
                kind=kind,
                seconds=elapsed,
                signature=signature,
                observed=observed,
            )
            write(folder / f"{kind}-{workers}.json", row)
            print(
                workers,
                kind,
                round(elapsed, 3),
                stats["winner"],
                stats["objective"],
                check_stages,
                len(progress),
                observed["calls"],
                observed["de_peak"],
                observed["de_calls"],
                flush=True,
            )
            validate_watch(observed, workers)
            check_trace(
                kind,
                check_stages,
                len(progress),
                sum(d["nfev"] for d in observed["de"]),
            )
            if kind == "full":
                assert ref is None or signature == ref, [
                    k for k in ref if signature[k] != ref[k]
                ]
                ref = signature
                full_de = observed["de"]
                path = folder / f"checkpoint-{workers}.xrrproj.json"
                snap = next(
                    s
                    for s in checkpoints
                    if s.datasets[0].checkpoint
                    and s.datasets[0].checkpoint.stage == "B"
                )
                api.save_project(snap, path)
                project = api.load_project(path)
                assert project.datasets[0].checkpoint.stage == "B"
                assert (
                    api.inspect_sources(project).valid
                    and project.fit_config.local_workers == workers
                )
            else:
                assert stats == ref["result"], [
                    k for k in stats if stats[k] != ref["result"][k]
                ]
                check_resume_de(full_de, observed["de"])
                assert "B" not in check_stages and len(progress) < ref["progress_count"]
                if workers == 1:
                    resume_ref = signature
                assert signature == resume_ref
    print("1/4/8 full, checkpoint roundtrip and replay matched exactly", flush=True)


def compact(observed):
    return dict(
        de_peak=observed["de_peak"],
        peak=observed["peak"],
        de_threads=len(observed["de_calls"]),
        native_calls=sum(observed["calls"].values()),
        de_count=sum(t["nfev"] for t in observed["de"]),
        errors=observed["errors"],
        remaining=observed["running"],
        origins=observed["origins"],
    )


def report(root, build):
    records = []
    for workers in (1, 4, 8):
        for kind in ("full", "resume"):
            row = read(root / "matrix" / f"{kind}-{workers}.json")
            sig = row["signature"]
            records.append(
                dict(
                    workers=workers,
                    kind=kind,
                    seconds=row["seconds"],
                    progress=sig["progress_count"],
                    checkpoints=sig["checkpoints"],
                    de_sha=sig["de_sha"],
                    signature_sha=digest(sig),
                    **compact(row["observed"]),
                )
            )
    gui = read(root / "gui" / "gui.json")
    child = read(root / f"child-{gui['worker_pid']}.json")
    restart = read(root / "restart" / "gui.json")
    assert (
        restart["main_pid"] != gui["main_pid"] and restart["reopened"] == gui["result"]
    )
    assert len({r["signature_sha"] for r in records if r["kind"] == "full"}) == 1
    assert len({r["signature_sha"] for r in records if r["kind"] == "resume"}) == 1
    assert (
        restart["origins"]["sha256"]
        == child["origins"]["sha256"]
        == build["members"][build["kernel"]]
    )
    return dict(
        platform=sys.platform,
        system=platform.platform(),
        machine=platform.machine(),
        cpu=platform.processor(),
        logical=os.cpu_count(),
        python=sys.version,
        version=importlib.metadata.version("xrr-fitter"),
        wheel=Path(build["wheel"]).name,
        wheel_sha256=build["wheel_sha256"],
        input_sha256=INPUTS,
        samples=N,
        seed=1201,
        resume_matches_post_b=True,
        matrix=records,
        gui={
            k: gui[k]
            for k in (
                "main_pid",
                "origins",
                "worker_pid",
                "workers",
                "history",
                "platform",
                "same_de",
                "same_progress",
                "same_result",
                "counts",
                "checkpoints",
                "active_children",
                "total_s",
                "reopened_s",
                "exit",
                "worker_de_sha",
            )
        },
        worker=compact(child),
        restart=dict(
            pid=restart["main_pid"],
            exit=restart["exit"],
            reopened_s=restart["reopened_s"],
            origins=restart["origins"],
            same_result=True,
        ),
        result=gui["result"],
        result_sha=digest(gui["result"]),
    )


def run(args):
    host_check(
        sys.platform, platform.machine(), sysconfig.get_platform(), args.mac_smoke
    )
    root = args.out.resolve()
    wheel = args.wheel.resolve(strict=True)
    if (
        not root.parent.is_dir()
        or root.is_relative_to(SCRIPT.parents[1])
        or root.is_relative_to(Path(sys.prefix).resolve())
        or wheel.suffix != ".whl"
    ):
        raise ValueError(
            "Choose an existing wheel and a fresh external output directory"
        )
    build = inspect_wheel(wheel)
    if build["wheel_sha256"] != args.sha256.lower():
        raise ValueError("Wrong wheel SHA-256")
    root.mkdir()
    env = isolated_env(root, os.environ)
    write(root / "wheel.json", build)
    for mode in ("matrix", "gui", "restart"):
        folder = root / mode
        folder.mkdir()
        if mode == "matrix":
            bounded(folder)
        print("starting", mode, flush=True)
        with (root / (mode + ".log")).open("xb") as log:
            job = subprocess.run(
                [sys.executable, "-IB", "-X", "utf8", str(SCRIPT), "--stage", mode],
                cwd=root,
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=300,
            )
        if job.returncode:
            raise RuntimeError(
                f"{mode} exit {job.returncode}. See {root / (mode + '.log')}"
            )
    check_inputs(root / "matrix")
    check_inputs(SCRIPT.parents[1] / "bounded")
    assert build["wheel_sha256"] == sha(wheel.read_bytes())
    out = report(root, build)
    write(root / "report.json", out)
    print(
        "OK",
        out["platform"],
        [r["de_peak"] for r in out["matrix"]],
        "worker PID",
        out["gui"]["worker_pid"],
        "restart PID",
        out["restart"]["pid"],
        flush=True,
    )


def stage(mode):
    check_environment()
    build = read(WORK / "wheel.json")
    assert inspect_wheel(Path(build["wheel"])) == build
    verify_install(SITE, build, sys.platform)
    if mode == "matrix":
        matrix(WORK / "matrix")
    elif mode in ("gui", "restart"):
        driver = runpy.run_path(str(SCRIPT.with_name("gui.py")))
        driver["main"](
            WORK / mode,
            WORK / "matrix",
            origins,
            result,
            validate_watch,
            digest,
            write,
            verify_child,
            check_trace,
            mode == "restart",
        )
    else:
        raise ValueError(mode)


if __name__ == "__mp_main__":
    check_environment()
    watch = Watch()

    def flush():
        write(WORK / f"child-{os.getpid()}.json", watch.finish())

    finalizer = Finalize(None, flush, exitpriority=1)
    watch.start()


if __name__ == "__main__":
    mp.freeze_support()
    if not (
        sys.implementation.name == "cpython"
        and sys.version_info[:2] == (3, 12)
        and struct.calcsize("P") == 8
        and sys.flags.isolated
        and sys.dont_write_bytecode
        and not sys.flags.optimize
        and sys.prefix != sys.base_prefix
    ):
        raise SystemExit("Use a dedicated CPython 3.12 64-bit venv with -IB and no -O")
    if sys.argv[1:2] == ["--stage"]:
        stage(sys.argv[2])
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--wheel", type=Path, required=True)
        parser.add_argument("--sha256", required=True)
        parser.add_argument("--out", type=Path, required=True)
        parser.add_argument("--mac-smoke", action="store_true")
        run(parser.parse_args())
