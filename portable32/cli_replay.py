"""Time one unmodified installed CLI on a pinned synthetic example. Uses no network."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import isfinite
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from time import perf_counter

CASES = {
    "mo-si-periodic": ("mo-si-periodic", "d27a3b67b824a040d92ce49c7fc0cd0762f8755c3c7527c8cb5eb3aa500b11b0",
                       "5bcdf3669698c4482e409b65fca794e500c41924953bc4f12dfe1aeee5d3bd70"),
    "bounded": ("single-layer", "fbb881071b7edb99fcd37360e0cacb2b77befe19bec1cad1c28560036420ae6e",
                "ed289a1d34cd9d5a5f7017f972283c90d7010dda7c67b3cf3692aa40f122be87")
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parse(rows, code, dataset):
    require(code == 0 and len(rows) > 1, "unsuccessful or empty run")
    final = [r for r in rows[:-1] if r.get("stage") == "finalizing"]
    require(final and all("stage" in r for r in rows[:-1]), "missing finalizing or duplicate summary")
    require(final[-1].get("dataset_id") == dataset and final[-1].get("completed") == final[-1].get("total") == 1,
            "incomplete or foreign finalizing event")
    objective = final[-1].get("best_objective")
    require(objective is not None and isfinite(objective), "invalid objective")
    last = rows[-1]
    require(last.get("type") == "fit_summary" and last["dataset_id"] == dataset, "unexpected dataset")
    require(last["strategy"] == "global" and last["executed_stages"] == list("ABCDE") and
            last["preview"] and last["status"] == "preview" and not last.get("history_id"), "unexpected fit")
    values = last["thickness_a"]
    require(values and all(isfinite(v) for v in values.values()), "missing thickness")
    return dict(objective=objective, thickness=values, confidence=last["confidence"], status=last["status"])


def invoke(root, name, args, env, seconds):
    with (root/(name+".stdout")).open("xb") as out, (root/(name+".stderr")).open("xb") as err:
        start = perf_counter()
        p = subprocess.run(args, cwd=root, env=env, stdout=out, stderr=err, timeout=seconds)
        elapsed = perf_counter()-start
    print(name, p.returncode, round(elapsed,4), flush=True)
    return p.returncode, elapsed


def write(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, allow_nan=False, ensure_ascii=False, indent=2)


def verify_export(folder):
    reports = list(folder.rglob("export_manifest.json"))
    require(len(reports)==1,"expected a single export")
    report = reports[0]
    manifest_sha = digest(report)
    lines = (folder.parent / "export.stdout").read_text(encoding="utf-8").splitlines()
    require([s for s in lines if s.startswith("manifest_sha256:")] == ["manifest_sha256: " + manifest_sha],
            "export manifest digest mismatch")
    rows = json.loads(report.read_text(encoding="utf-8"))["files"]
    expected = {"project_snapshot.xrrproj.json", "compatibility_summary.xlsx", "fit_result.ort",
                "fit_result.xlsx", "fit_result.json", "fit_overview.png", "sld_profile.png",
                "residuals.png", "run_log.txt"}
    require(len(rows) == len(expected) and {Path(row["path"]).name for row in rows} == expected,
            "incomplete or duplicate export files")
    for row in rows:
        path = (report.parent / row["path"]).resolve()
        require(path.is_relative_to(report.parent) and path.stat().st_size==row["size"]
                and digest(path)==row["sha256"],"export mismatch")
    return dict(files=len(rows),manifest_sha256=manifest_sha)


def check_save_drive(data, root):
    # Both pinned projects use relative XY paths. Saving rebases them with os.path.relpath.
    require(data.drive.casefold() == root.drive.casefold(), "--save requires inputs and output on the same drive")


def run(args):
    root = args.out.resolve()
    cli = Path(sys.executable).parent / ("xrr-fitter-cli.exe" if os.name=="nt" else "xrr-fitter-cli")
    require(sys.flags.isolated and sys.dont_write_bytecode and sys.version_info[:2]==(3,12),
            "use installed CPython 3.12 with -IB")
    require(cli.is_file(), "missing installed CLI")
    data = args.inputs.resolve(strict=True)
    require(not root.is_relative_to(data) and root.parent.is_dir(), "choose a new external directory")
    if args.save:
        check_save_drive(data, root)
    dataset, phash, xhash = CASES[args.case]
    proj = data/(args.case+".xrrproj.json")
    xy = data/(args.case+".xy")
    require((digest(proj),digest(xy))==(phash,xhash), "wrong project or XY")
    config = json.loads(proj.read_text(encoding="utf-8"))["fit_config"]
    root.mkdir()
    env = dict(os.environ)
    for k in tuple(env):
        if k.startswith(("XRR_", "PYTHON")):
            env.pop(k)
    for k in ("MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
        env[k] = "1"
    for k in ("HOME","TMPDIR","TMP","TEMP","XDG_CACHE_HOME","MPLCONFIGDIR","APPDATA","LOCALAPPDATA","USERPROFILE"):
        sub = root/k
        sub.mkdir(exist_ok=True)
        env[k]=str(sub)
    env.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", PIP_NO_INDEX="1",
               MPLBACKEND="Agg", QT_QPA_PLATFORM="offscreen", XRR_HISTORY_DIR=str(root/"history-off"))
    probe = ("import json, hashlib, pathlib, importlib.metadata; from xrr_fitter.physics import _kernel as k;"
             "p=pathlib.Path(k.__file__).resolve();print(json.dumps([str(p),hashlib.sha256(p.read_bytes()).hexdigest(),"
             "importlib.metadata.version('xrr-fitter')]))")
    binary, kernel, version = json.loads(subprocess.check_output([sys.executable,"-IB","-c",probe],env=env,cwd=root,timeout=60))
    ext=Path(binary)
    require(ext.is_relative_to(Path(sys.prefix).resolve()) and ext.suffix==(".pyd" if os.name=="nt" else ".so"),
            "wrong extension path")
    command=[str(cli),"fit",str(proj),"--skip-profiles","--json-progress","--strategy","global",
             "--no-history-read","--no-history-write"]
    report=dict(project=phash,xy=xhash,cli=command,version=version,binary=binary,kernel=kernel,
                cpu=args.cpu,platform=platform.platform(),logical=os.cpu_count(),workers=config["local_workers"],
                seed=config["master_seed"],budget=config["budget"],timings=[],saved=args.save)
    write(root/"inputs.json",report)
    reference=None
    for i in range(args.runs+1):
        name="warmup" if i==0 else f"run{i}"
        saved = root/(name+".xrrproj.json")
        call=command+(["--output",str(saved)] if args.save else [])
        code, seconds=invoke(root,name,call,env,1800)
        result=parse([json.loads(line) for line in (root/(name+".stdout")).read_bytes().splitlines()],code,dataset)
        require(reference is None or result==reference,"repeat drift")
        reference=result
        record=dict(label=name,exit=code,seconds=seconds,result=result)
        if args.save:
            require(saved.is_file(),"missing saved project")
            rc, wall=invoke(root,name+"-validate",[str(cli),"validate",str(saved)],env,120)
            require(rc==0,"restart validation failed")
            record.update(reopen_seconds=wall,saved_sha256=digest(saved))
        write(root/(name+".json"),record)
        report["timings"].append(record)
    if args.save:
        export=root/"export"
        rc, wall=invoke(root,"export",[str(cli),"export",str(saved),str(export),"--ort"],env,180)
        require(rc==0,"export failed")
        report.update(export_seconds=wall,export=verify_export(export))
    require((digest(proj),digest(xy),digest(ext))==(phash,xhash,kernel) and not (root/"history-off").exists(),
            "inputs changed or history written")
    values=[r["seconds"] for r in report["timings"][1:]]
    report["median_min_max"]=[median(values),min(values),max(values)]
    write(root/"report.json",report)
    print(report["median_min_max"], reference, flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--inputs",type=Path,required=True)
    p.add_argument("--case",choices=CASES,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--cpu",required=True)
    p.add_argument("--runs",type=int,choices=[1,3],default=3)
    p.add_argument("--save",action="store_true")
    run(p.parse_args())
