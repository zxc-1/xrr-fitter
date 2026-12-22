"""Offline native Windows x64 MSVC loop-vectorizer experiment on 076afd0."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path, PureWindowsPath
import platform
import re
import runpy
import shutil
from statistics import median
import struct
import subprocess
import sys
import sysconfig
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import windows_q as q  # noqa: E402

require = q.require
KERNEL = "src/xrr_fitter/physics/_kernel.c"
ORDER = ("A1", "B1", "B2", "A2")
CASES = {f"{s}/{d}" for s in ("single", "periodic", "expanded") for d in ("q", "theta")}
PROBES = set("pack ideal 17 33 65 zero mixed jacobian mixed_jacobian residual batch4".split())
KEYS = {"fit", "arithmetic", "theta", "tangent"} | {
    f"{case}/{probe}" for case in CASES for probe in PROBES | {"counts"}
}
FLAGS = ["/std:c11", "/O2", "/fp:precise", "/Brepro"]
LINK_FLAGS = ["/BREPRO"]


def variant(original):
    directive = b"#pragma loop(no_vector)\n"
    require(directive not in original and b"\r" not in original, "already modified or non-LF input")
    result, mapping = [], {}
    for i, line in enumerate(original.splitlines(keepends=True), 1):
        if line.lstrip().startswith(b"for ("):
            result.append(directive)
            mapping[i] = len(result) + 1
        result.append(line)
    changed = b"".join(result)
    require(len(mapping) == 59 and changed.replace(directive, b"") == original, "unexpected loop layout")
    return changed, mapping


def build_remarks(raw):
    # Never ignore a bad switch or an unrecognized pragma. Preserve other
    # messages byte-for-byte in compile.log even if no location can be read.
    require(not re.search(rb"\b(?:D[89]\d{3}|C4068|C5030|LNK4\d{3})\b", raw, re.I),
            "unexpected compiler or linker diagnostic, inspect raw log")
    found = {"vectorized": [], "missed": [], "unparsed": []}
    for line in raw.splitlines():
        codes = re.findall(rb"\bC500(\d)\b", line, re.I)
        if not codes or not re.search(rb'(?:^|[\\/\s"])_kernel\.c\b', line, re.I):
            continue
        positions = re.findall(rb'(?:^|[\\/\s"])_kernel\.c"?\s*\(\s*(\d+)(?:\s*[,-]\s*\d+)*\s*\)', line, re.I)
        if codes not in ([b"1"], [b"2"]) or len(positions) != 1 or not int(positions[0]):
            found["unparsed"].append(line.decode("ascii", "backslashreplace"))
            continue
        found["vectorized" if codes == [b"1"] else "missed"].append(int(positions[0]))
    return found


def remarks(raw):
    result = build_remarks(raw)
    require(not result.pop("unparsed"), "unparsed MSVC vectorization diagnostic, result UNCONFIRMED")
    return result


def text_sha256(image):
    """Compare the executable code separately from PE metadata and source paths."""
    require(image[:2] == b"MZ" and len(image) >= 64, "expected PE image")
    pe, = struct.unpack_from("<I", image, 60)
    require(image[pe:pe+4] == b"PE\0\0" and pe+24 <= len(image), "missing PE header")
    machine, count = struct.unpack_from("<HH", image, pe+4)
    opt, = struct.unpack_from("<H", image, pe+20)
    table = pe + 24 + opt
    require(machine == 0x8664 and table + count * 40 <= len(image), "invalid x64 section table")
    sections = [struct.unpack_from("<8sIIII", image, table + i*40) for i in range(count)]
    code = [row for row in sections if row[0].rstrip(b"\0") == b".text"]
    require(len(code) == 1, "expected one .text section")
    _, length, _, raw_size, start = code[0]
    require(0 < length <= raw_size and start+raw_size <= len(image), "invalid .text bounds")
    return hashlib.sha256(image[start:start+length]).hexdigest()


def check_history(out):
    # Check every configured XRR_HISTORY_DIR, without walking Windows profiles.
    for label in ("", "A", "B", *ORDER):
        require(not (out / label / "history-off").exists(), "unexpected history output")


def evidence(a, b, mapping, sha_a, sha_b):
    """Conservative. Require negative evidence at the same mapped source lines."""
    active = set(a["vectorized"])
    if (a.get("unparsed") or b.get("unparsed")
            or sha_a == sha_b or not active or not active <= mapping.keys() or b["vectorized"]
            or active.intersection(a["missed"])
            or not {mapping[i] for i in active} <= set(b["missed"])):
        return []
    return sorted(active)


def commands(cl, link, include, libs, binary):
    # Relative inputs/outputs give both invocations identical argv, including source spelling.
    return (
        [str(cl), "/c", "/TC", "/MD", "/DNDEBUG", *FLAGS, "/Qvec-report:2", "/I" + str(include),
         "/FA", "/Fa_kernel.asm", "/Fo_kernel.obj", "_kernel.c"],
        [str(link), "/DLL", "/MACHINE:X64", "/INCREMENTAL:NO", *LINK_FLAGS, "/LIBPATH:" + str(libs),
         "/OUT:" + str(Path("stage/xrr_fitter/physics") / binary), "_kernel.obj", "python312.lib"],
    )


def audit(report, baseline):
    require(set(report["checks"]) == KEYS and set(report["cases"]) == CASES, "incomplete matrix")
    require(report.get("differences", []) == [], "benchmark reported differences")
    q.compare(baseline, report["checks"])
    fit = report["checks"]["fit"]
    require(set(fit) == {"winner", "source", "nfev", "stages", "objective", "vector", "model",
                         "residual", "warnings", "confidence"} and math.isfinite(fit["objective"])
            and fit["nfev"] > 0 and fit["winner"], "invalid fit signature")
    for name, case in report["cases"].items():
        require(set(case["results"]) == set(case["seconds"]) == PROBES, "incomplete probes")
        counts = case["counts"]
        require(counts["zero"] == 450 and counts["17"] == counts["33"] == 1350,
                "unexpected point counts")
        for k, value in {**case["results"], "counts": counts}.items():
            require(value == report["checks"][f"{name}/{k}"], "case/check disagreement")
        for times in case["seconds"].values():
            require(len(times) == 3 and all(math.isfinite(t) and t > 0 for t in times), "probe times")
    times = report["fit_seconds"]
    require(len(times) == 7 and all(math.isfinite(t) and t > 0 for t in times)
            and median(times) == report["median"], "fit times")
    return [median(times), min(times), max(times)]


def platform_check():
    require(sys.platform == "win32" and os.name == "nt" and sys.maxsize == 2**63 - 1
            and sysconfig.get_platform() == "win-amd64" and platform.machine().upper() == "AMD64"
            and os.getenv("PROCESSOR_ARCHITECTURE", "").upper() == "AMD64"
            and not os.getenv("PROCESSOR_ARCHITEW6432"), "native Windows x64 required")
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize,
            "use CPython 3.12 -I -B without -O")
    q.isolated_imports()


def write(path, obj):
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


def fresh(root):
    root.mkdir()
    for name in ("home", "tmp"):
        (root / name).mkdir()
    q.configure(root)
    os.chdir(root)


def invoke(root, label, argv):
    # Persist actual argv even if spawn or compilation fails. Capture original bytes.
    write(root / (label + ".json"), dict(argv=argv, cwd=str(root)))
    log = root / (label + ".log")
    start = perf_counter()
    with log.open("xb") as f:
        result = subprocess.run(argv, cwd=root, stdout=f, stderr=subprocess.STDOUT, check=False)
    rec = dict(argv=argv, exit_code=result.returncode, elapsed_seconds=perf_counter() - start,
               log=str(log), log_sha256=q.sha(log))
    write(root / (label + "-result.json"), rec)
    require(result.returncode == 0, f"{label} exit {result.returncode}, see {log}")
    return rec


def toolchain(source, out):
    compile_flags, link_flags = runpy.run_path(str(source / q.EXTRA[2]))["compiler_flags"]("msvc")
    require((compile_flags, link_flags) == (FLAGS, LINK_FLAGS), "project MSVC flags changed")
    found = [shutil.which(name) for name in ("cl.exe", "link.exe")]
    require(all(found), "start in x64 Native Tools PowerShell with cl.exe and link.exe")
    cl, link = (Path(p).resolve(strict=True) for p in found)
    require(cl.parent == link.parent and cl.parent.name.lower() == "x64"
            and cl.parent.parent.name.lower() == "hostx64", "need MSVC Hostx64/x64 compiler and linker")
    include, libs = Path(sys.base_prefix) / "include", Path(sys.base_prefix) / "libs"
    targets = (cl, link, include / "Python.h", libs / "python312.lib")
    suffix = sysconfig.get_config_var("EXT_SUFFIX")
    require(suffix and suffix.endswith(".pyd"), "unexpected extension suffix")
    name = "_kernel" + suffix
    metadata = dict(inputs={str(p): q.sha(p) for p in targets}, compile_flags=FLAGS, link_flags=LINK_FLAGS,
                    include=os.getenv("INCLUDE"), lib=os.getenv("LIB"))
    write(out / "toolchain.json", metadata)
    return metadata, commands(cl, link, include, libs, name), name


def build(root, data, cmds, name):
    fresh(root)
    stage = root / "stage"
    pkg = stage / "xrr_fitter/physics"
    pkg.mkdir(parents=True)
    for folder in (pkg, pkg.parent):
        (folder / "__init__.py").touch(exist_ok=False)
    expected = pkg / name
    src = root / "_kernel.c"
    src.write_bytes(data)
    compile_rec = invoke(root, "compile", cmds[0])
    raw = (root / "compile.log").read_bytes()
    for line in raw.splitlines():
        if b"_kernel.c" in line.lower() and re.search(rb"\bC500\d\b", line, re.I):
            print(root.name, line.decode("ascii", "backslashreplace"), flush=True)
    diag = build_remarks(raw)
    print(root.name, "diagnostics", {k: len(v) for k, v in diag.items()}, flush=True)
    link_rec = invoke(root, "link", cmds[1])
    remarks((root / "link.log").read_bytes())
    require(src.read_bytes() == data and expected.resolve(strict=True) == expected, "build path/source changed")
    result = dict(compile=compile_rec, link=link_rec, source_sha256=q.sha(src), diagnostics=diag,
                  object_sha256=q.sha(root / "_kernel.obj"), binary=str(expected), sha256=q.sha(expected),
                  text_sha256=text_sha256(expected.read_bytes()), listing_sha256=q.sha(root / "_kernel.asm"))
    print(root.name, "pyd", result["sha256"], ".text", result["text_sha256"], flush=True)
    write(root / "build.json", result)
    return result


def worker(source, root, stage, digest, reference):
    """One fresh interpreter. Run the unmodified benchmark against a single staged .pyd."""
    platform_check()
    q.configure(root)
    q.thread_limits()
    os.environ["XRR_KERNEL_STAGE"] = str(stage)
    expected = stage / "xrr_fitter/physics" / ("_kernel" + sysconfig.get_config_var("EXT_SUFFIX"))
    q.check_binary(expected.resolve(strict=True), expected, digest)
    hot, kernel = q.import_tools(source, stage)
    q.check_binary(Path(kernel.__file__).resolve(strict=True), expected, digest)
    sys.argv = [hot.__file__, "--output", str(root / "bench"), "--points", "1800",
                "--repeat", "3", "--fits", "7"]
    if reference:
        sys.argv.extend(["--reference", reference])
    code = hot.main()
    q.check_binary(Path(kernel.__file__).resolve(strict=True), expected, digest)
    write(root / "loaded.json", dict(path=str(Path(kernel.__file__).resolve()), sha256=q.sha(expected),
                                     pid=os.getpid(), limits=q.thread_limits(), benchmark_argv=sys.argv))
    require(not (root / "history-off").exists(), "unexpected history")
    raise SystemExit(code)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def measure(source, out, builds, host):
    runs, baseline = {}, None
    for label in ORDER:
        root, build_info = out / label, builds[label[0]]
        expected, digest = Path(build_info["binary"]), build_info["sha256"]
        stage = out / label[0] / "stage"
        fresh(root)
        ref = {"B1": "A1", "A2": "B2"}.get(label)
        reference = str(out / ref / "bench/report.json") if ref else ""
        argv = [
            sys.executable, "-I", "-B", "-c",
            "import runpy,sys; from pathlib import Path; "
            "runpy.run_path(sys.argv[1])['worker'](*map(Path,sys.argv[2:5]),*sys.argv[5:])",
            str(HERE / "windows_simd.py"), str(source), str(root), str(stage), digest, reference,
        ]
        timing = invoke(root, "worker", argv)
        loaded = read(root / "loaded.json")
        path = root / "bench/report.json"
        report = read(path)
        for binary, recorded in ((loaded["path"], loaded["sha256"]), (report["binary"], report["sha256"])):
            q.check_binary(Path(binary).resolve(strict=True), expected, digest)
            require(recorded == digest, "unexpected recorded kernel SHA-256")
        require(host["python"] == report["python"] and host["versions"]["numpy"] == report["numpy"],
                "interpreter or NumPy changed")
        require(report["checks"]["fit"]["source"] == q.sha(root / "bench/B1 Mo.xy"), "curve digest")
        if ref:
            require(report["reference"] == reference and report["differences"] == [], "wrong pair")
        if baseline is None:
            baseline = report["checks"]
        stats = audit(report, baseline)
        runs[label] = dict(report=str(path), report_sha256=q.sha(path), checks=len(baseline),
                           differences_from_A1=[], median_min_max_s=stats, loaded=loaded, process=timing)
        print(label, stats, flush=True)
    return runs


def verify_files(metadata, builds, runs):
    files = dict(metadata["inputs"])
    for build_info in builds.values():
        binary = Path(build_info["binary"])
        root = binary.parents[3]
        q.check_binary(binary.resolve(strict=True), binary, build_info["sha256"])
        files[root / "_kernel.c"] = build_info["source_sha256"]
        files[root / "_kernel.obj"] = build_info["object_sha256"]
        files[root / "_kernel.asm"] = build_info["listing_sha256"]
        for rec in (build_info["compile"], build_info["link"]):
            files[rec["log"]] = rec["log_sha256"]
    for run in runs.values():
        files[run["report"]] = run["report_sha256"]
        files[run["process"]["log"]] = run["process"]["log_sha256"]
    for file, digest in files.items():
        require(q.sha(Path(file)) == digest, f"file changed during experiment: {file}")


def run(source, out):
    manifest = q.snapshot(source)
    q.check_output(source, out)
    drivers = {p.name: q.sha(p) for p in [HERE / "windows_simd.py", HERE / "windows_q.py"]}
    fresh(out)
    host = q.environment()
    lock = (source / q.EXTRA[-1]).read_text(encoding="utf-8").splitlines()
    for name, version in host["versions"].items():
        require(f"{name}=={version}" in lock, f"wrong locked version: {name}=={version}")
    metadata, cmds, name = toolchain(source, out)
    original = (source / KERNEL).read_bytes()
    modified, mapping = variant(original)
    builds = {key: build(out / key, data, cmds, name) for key, data in (("A", original), ("B", modified))}
    a, b = builds["A"], builds["B"]
    require(a["source_sha256"] == manifest["kernel_c"], "A source mismatch")
    matched = evidence(a["diagnostics"], b["diagnostics"], mapping, a["sha256"], b["sha256"])
    identical_text = a["text_sha256"] == b["text_sha256"]
    if identical_text:
        matched = []
    write(out / "loops.json", dict(original_to_B=mapping, corroborated_original_lines=matched,
                                   identical_text=identical_text))
    runs = measure(source, out, builds, host)
    verify_files(metadata, builds, runs)
    q.compare(manifest, q.snapshot(source))
    q.compare(host["thread_limits"], q.thread_limits())
    q.compare(drivers, {k: q.sha(HERE / k) for k in drivers})
    check_history(out)
    changes = {i: runs["B" + i]["median_min_max_s"][0] / runs["A" + i]["median_min_max_s"][0] - 1
               for i in ("1", "2")}
    status = "MSVC_LOOP_REPORTS_DIFFER" if matched else "UNCONFIRMED"
    report = dict(status=status, host=host, source=manifest, drivers=drivers, toolchain=metadata,
                  builds=builds, order=ORDER, runs=runs, fit_B_over_A_minus_one=changes,
                  corroborated_original_lines=matched, identical_text=identical_text,
                  all_simd_disabled=None, speedup_proven=False)
    write(out / "report.json", report)
    print(out / "report.json", status)
    return 0 if matched else 2


def local_path(value):
    path = PureWindowsPath(value)
    require(path.is_absolute() and re.fullmatch("[a-zA-Z]:", path.drive) and ".." not in path.parts,
            "use absolute local drive paths without '..'")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    platform_check()
    for path in (args.source, args.out, HERE):
        local_path(path)
    return run(args.source.resolve(strict=True), args.out.resolve())


if __name__ == "__main__":
    raise SystemExit(main())
