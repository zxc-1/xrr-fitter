"""Offline Windows x64 q-axis experiment on the 076afd0 synthetic fixtures."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import contextmanager
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import runpy
from statistics import median
import subprocess
import sys
import sysconfig
import threading
from time import perf_counter

COMMIT = "076afd0b91774a4976a89d365050740d496c85e6"
MANIFEST = "de8c73abc948ff083e51fad0dfe3c255fb2d7f027bc12e3b54804eb58ba31cb9"
EXTRA = ("tools/benchmark_kernel_hotspots.py", "tools/benchmark_exact_kernel.py",
         "tools/c_extension_build.py", "tests/__init__.py", "tests/support/__init__.py",
         "tests/support/automatic_recovery.py", "requirements-windows-x64-py312.lock")
LIMITS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
          "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")
PRIMAL, JAC = "smear_parratt", "smear_parratt_jacobian"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root):
    pkg = root / "src/xrr_fitter"
    require(pkg.is_dir(), "missing 076afd0 snapshot")
    paths = [*pkg.rglob("*.py"), *pkg.rglob("*.c"), *(root / p for p in EXTRA)]
    files = {p.relative_to(root).as_posix(): sha(p) for p in paths}
    payload = "".join(f"{files[k]}  {k}\n" for k in sorted(files))
    digest = hashlib.sha256(payload.encode()).hexdigest()
    require(digest == MANIFEST and not any(pkg.rglob("*.pyd")), "wrong or contaminated snapshot")
    return dict(commit_basis=COMMIT, files=len(files), manifest_sha256=digest,
                kernel_c=files["src/xrr_fitter/physics/_kernel.c"],
                helpers={k: files[k] for k in EXTRA})


def check_output(source, out):
    require(not out.is_relative_to(source) and not out.exists() and out.parent.is_dir(),
            "use a new output directory outside the source, with an existing parent")
    require(not any((p / ".git").exists() for p in out.parents), "output inside a repository")
    profile = os.getenv("USERPROFILE")
    require(not profile or not out.is_relative_to(Path(profile).resolve()), "output inside user profile")


def isolated_imports():
    for name in ("numpy", "scipy", "xrr_fitter"):
        require(name not in sys.modules, f"{name} already imported before isolation")


def configure(out):
    for key in ("CL", "_CL_", "LINK", "_LINK_", "CC", "CXX", "CFLAGS", "CPPFLAGS",
                "CXXFLAGS", "LDFLAGS", "LDSHARED", "DISTUTILS_USE_SDK", "MSSdk"):
        require(not os.environ.get(key), f"unexpected compiler override {key}")
    for key in ("PYTHONPATH", "PYTHONHOME", "PYTHONOPTIMIZE", "PYTHONPYCACHEPREFIX"):
        os.environ.pop(key, None)
    os.environ.update({name: "1" for name in LIMITS})
    os.environ.update({key: str(out / "tmp") for key in ("TMP", "TEMP", "TMPDIR")})
    os.environ.update({key: str(out / "home") for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA")})
    os.environ.update(XRR_HISTORY_DIR=str(out / "history-off"), XRR_KERNEL_STAGE=str(out / "stage"),
                      MPLCONFIGDIR=str(out / "mpl"), XDG_CACHE_HOME=str(out / "cache"),
                      PIP_NO_INDEX="1", PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
                      QT_QPA_PLATFORM="offscreen")


def thread_limits():
    limits = {key: os.environ.get(key) for key in LIMITS}
    require(set(limits.values()) == {"1"}, f"thread limits changed: {limits}")
    return limits


def check_binary(actual, expected, digest):
    require(actual == expected and actual.suffix.lower() == ".pyd" and sha(actual) == digest,
            f"unexpected kernel path or SHA-256: {actual}")


def load1():
    getload = getattr(os, "getloadavg", None)
    return getload()[0] if getload is not None else None


def orders():
    forward = [(1, 2, 4, 8), (8, 4, 2, 1), (2, 1, 8, 4),
               (4, 8, 1, 2), (1, 2, 4, 8), (8, 4, 2, 1)]
    return forward, [row[::-1] for row in forward]


def compare(expected, actual):
    diff = [k for k in expected.keys() | actual.keys()
            if k not in expected or k not in actual or expected[k] != actual[k]]
    require(not diff, f"mismatch: {sorted(diff)}")


@contextmanager
def chunked(kernel, workers):
    """Only slice row inputs. Consume failures in input order and drain before returning."""
    import numpy as np

    owner = threading.current_thread()
    originals = {name: getattr(kernel, name) for name in (PRIMAL, JAC)}
    stats = dict(calls=Counter(), worker_ids=set())
    if workers == 1:
        yield stats
        return

    def wrap(name, columns):
        def invoke(*args):
            require(threading.current_thread() is owner, "unexpected outer worker")
            size = len(args[0])
            if size < workers:
                return originals[name](*args)
            stats["calls"][name] += 1

            def call(i):
                lo, hi = i * size // workers, (i + 1) * size // workers
                stats["worker_ids"].add(threading.get_native_id())
                return lo, originals[name](*(x[lo:hi] for x in args[:columns]), *args[columns:])

            futures = [pool.submit(call, i) for i in range(workers)]
            try:
                rows = [f.result() for f in futures]
            finally:
                wait(futures)
            first = np.concatenate([a for _, (a, _) in rows])
            if columns == 2:
                return first, tuple(lo + idx for lo, (_, indices) in rows for idx in indices)
            return first, np.concatenate([a for _, (_, a) in rows])

        return invoke

    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="qcheck") as pool:
        try:
            kernel.smear_parratt = wrap(PRIMAL, 2)
            kernel.smear_parratt_jacobian = wrap(JAC, 4)
            yield stats
        finally:
            for name, original in originals.items():
                setattr(kernel, name, original)


def import_tools(source, stage):
    sys.path[:0] = [str(source / "src"), str(stage), str(source)]
    from tools import benchmark_kernel_hotspots as hot
    from xrr_fitter.physics import _kernel

    for module, path in ((hot, EXTRA[0]), (hot.recovery, EXTRA[5]), (hot.api, "src/xrr_fitter/api.py"),
                         (sys.modules[hot.sample_stacks.__module__], EXTRA[1])):
        require(Path(module.__file__).resolve() == source / path, f"wrong source for {path}")
    return hot, _kernel


def probes(hot, points):
    import numpy as np

    q = np.linspace(0.005, 0.5, points)
    stack = hot.sample_stacks(20)[0]
    dq, dt, ds, dr = hot._tangents(q, stack)
    widths = 0.012 * q
    widths[::4] = 0
    dw = np.zeros_like(dq)
    dw[:, 0] = widths
    theta = np.rad2deg(np.arcsin(q * 1.5406 / (4 * np.pi)))
    angular_width = widths * theta / q
    invalid = np.array([0.01, 0.02, 181., 0.05, 189.])
    long = np.tile(invalid, 4)

    def error(x):
        return hot._failure(lambda: hot._smear(x, np.zeros_like(x), 1.5406, stack))

    arrays = dict(q=q, widths=widths, theta=theta, angular_width=angular_width, dq=dq, dt=dt,
                  ds=ds, dr=dr, dw=dw, thickness=stack.thickness_a, sld=stack.sld_a2,
                  roughness=stack.roughness_a, invalid=invalid, invalid_long=long)
    tasks = {
        "q": lambda: hot._stamp(hot._smear(q, widths, 0., stack)),
        "theta": lambda: hot._stamp(hot._smear(theta, angular_width, 1.5406, stack)),
        "jacobian": lambda: hot._stamp(hot.smear_parratt_jacobian(q, dq, widths, dw, stack, dt, ds, dr)),
        "invalid": lambda: error(invalid),
        "invalid_long": lambda: error(long),
    }
    return {key: hot.signature(value) for key, value in arrays.items()}, tasks


def check_project(project, out):
    config = project.fit_config
    require(config.local_workers == 1, "expected local_workers=1")
    dataset, = project.datasets
    require(config.master_seed == 1701 and config.skip_profiles and len(dataset.fit_mask) == 160
            and dataset.instrument.relative_sigma == 0.004
            and dataset.source_sha256 == sha(out / "B1 Mo.xy"), "unexpected synthetic fit inputs")
    return dict(local_workers=config.local_workers, seed=config.master_seed, points=len(dataset.fit_mask),
                relative_sigma=dataset.instrument.relative_sigma, sha256=dataset.source_sha256)


def worker_evidence(n, stats):
    ids, calls = sorted(stats["worker_ids"]), stats["calls"]
    require(not any(t.name.startswith("qcheck") for t in threading.enumerate()), "worker leaked")
    if n > 1:
        require(len(ids) == n and calls.get(PRIMAL) and calls.get(JAC),
                f"worker coverage insufficient: requested={n}, observed={ids}, calls={calls}")
    return dict(workers=n, pool_thread_ids=ids, calls=dict(calls))


def summary(rows):
    result = {}
    for n in (1, 2, 4, 8):
        cells = [r for r in rows if r["workers"] == n and not r["warmup"]]
        require(len(cells) == 5, "missing or extra samples")
        result[str(n)] = {}
        for key in ("primal", "jacobian", "fit"):
            seconds = [r[key] for r in cells]
            result[str(n)][key] = [median(seconds), min(seconds), max(seconds)]
    return result


def validate_baseline(ref):
    require(ref["q"][1] and ref["theta"][1], "missing unconverged diagnostics")
    require(ref["invalid"] == ref["invalid_long"] ==
            ["ValueError", "qz_a_inv must be finite and nonnegative"], "unexpected invalid angle result")


def cell(hot, kernel, project, tasks, baseline, n):
    seconds, actual = {}, {}
    with chunked(kernel, n) as stats:
        for key, timer in (("q", "primal"), ("jacobian", "jacobian")):
            started = perf_counter()
            actual[key] = tasks[key]()
            seconds[timer] = perf_counter() - started
        before = stats["calls"].copy()
        seconds["fit"], actual["fit"] = hot.fit_once(project)
        fit_calls = stats["calls"] - before
    evidence = worker_evidence(n, stats)
    require(n == 1 or (fit_calls[PRIMAL] and fit_calls[JAC]), "fit skipped q workers")
    compare({k: baseline[k] for k in actual}, actual)
    delta = abs(actual["fit"]["objective"] - baseline["fit"]["objective"])
    return dict(**evidence, **seconds, fit_calls=dict(fit_calls), differences=[], objective_abs_error=delta)


def experiment(hot, kernel, root):
    project = hot.synthetic_project(root)
    fit_input = check_project(project, root)
    inputs, tasks = probes(hot, 1800)
    baseline = {k: f() for k, f in tasks.items()}
    validate_baseline(baseline)
    baseline["fit"] = hot.fit_once(project)[1]
    checks = []
    for n in (2, 4, 8):
        with chunked(kernel, n) as stats:
            actual = {k: f() for k, f in tasks.items()}
            actual["fit"] = hot.fit_once(project)[1]
        compare(baseline, actual)
        checks.append(dict(**worker_evidence(n, stats), differences=[], invalid=actual["invalid"],
                           invalid_long=actual["invalid_long"]))

    rounds = {}
    for label, schedule in zip(("forward", "reverse"), orders(), strict=True):
        rows = []
        for i, order in enumerate(schedule):
            for n in order:
                load = load1()
                row = cell(hot, kernel, project, tasks, baseline, n)
                rows.append(dict(repeat=i, warmup=i == 0, load1=load, **row))
        rounds[label] = dict(schedule=schedule, runs=rows, median_min_max_seconds=summary(rows))
    compare(fit_input, check_project(project, root))
    return dict(input_arrays=inputs, fit_input=fit_input, baseline=baseline, validation=checks,
                rounds=rounds, error_cases=hot.error_cases())


def build_command(source, out):
    return [sys.executable, "-I", "-B", str(source / "tools/c_extension_build.py"),
            "--repo-root", str(source), "--output-dir", str(out / "stage")]


def host_cpu(cpu, identifier, count):
    require(cpu and identifier.upper().startswith(("INTEL64 ", "AMD64 ")) and count, "unknown x64 CPU")
    return dict(cpu=cpu, cpu_identifier=identifier, logical_cpus=count)


def environment():
    import winreg

    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
        cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        identifier = winreg.QueryValueEx(key, "Identifier")[0]
    machine = host_cpu(cpu, identifier, os.cpu_count())
    deps = {name: version(name) for name in ("numpy", "scipy", "setuptools", "wheel", "periodictable")}
    return dict(**machine, platform=platform.platform(),
                python=sys.version, executable=sys.executable, versions=deps, thread_limits=thread_limits(),
                observed_blas_threads=None, owner_thread_id=threading.get_native_id())


def run(source, out):
    isolated_imports()
    manifest = snapshot(source)
    check_output(source, out)
    configure(out)
    host = environment()
    lock = (source / EXTRA[-1]).read_text(encoding="utf-8").splitlines()
    for name, value in host["versions"].items():
        require(f"{name}=={value}" in lock, f"wrong locked version: {name}=={value}")
    out.mkdir()
    os.chdir(out)
    (out / "tmp").mkdir()
    (out / "home").mkdir()
    cmd = build_command(source, out)
    flags = runpy.run_path(cmd[3])["compiler_flags"]("msvc")
    stage = out / "stage"
    suffix = sysconfig.get_config_var("EXT_SUFFIX")
    require(suffix and suffix.endswith(".pyd"), "unexpected ABI suffix")
    expected = stage / "xrr_fitter/physics" / ("_kernel" + suffix)
    subprocess.run(cmd, check=True)
    require(expected.resolve(strict=True) == expected, "unexpected stage redirection")
    digest = sha(expected)
    hot, kernel = import_tools(source, stage)
    binary = Path(kernel.__file__).resolve(strict=True)
    check_binary(binary, expected, digest)
    report = experiment(hot, kernel, out)
    check_binary(Path(kernel.__file__).resolve(strict=True), expected, digest)
    compare(manifest, snapshot(source))
    compare(host["thread_limits"], thread_limits())
    require(not (out / "history-off").exists(), "unexpected history output")
    report.update(host=host, source=manifest, driver_sha256=sha(Path(__file__)), build_command=cmd,
                  requested_msvc_compile=flags[0], requested_msvc_link=flags[1], effective_flags=None,
                  simd_ab=None, binary=str(binary), sha256=digest, stage=str(stage))
    payload = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    with (out / "report.json").open("x", encoding="utf-8") as stream:
        stream.write(payload + "\n")
    print(out / "report.json", digest)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    require(sys.platform == "win32" and os.name == "nt" and sys.maxsize == 2**63 - 1
            and sysconfig.get_platform() == "win-amd64" and platform.machine().upper() == "AMD64"
            and os.getenv("PROCESSOR_ARCHITECTURE", "").upper() == "AMD64"
            and not os.getenv("PROCESSOR_ARCHITEW6432"), "native Windows x64 required")
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize,
            "use CPython 3.12 -I -B without -O")
    run(args.source.resolve(strict=True), args.out.resolve())


if __name__ == "__main__":
    main()
