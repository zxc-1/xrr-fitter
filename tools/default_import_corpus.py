#!/usr/bin/env python3
"""Offline default-import matrix. Holdouts require an explicit --holdout switch."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import traceback
from dataclasses import asdict
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.support.default_import_metrics import dataset_record  # noqa: E402
from tests.support.default_import_recovery import (  # noqa: E402
    BATCH_CASES,
    DEVELOPMENT_CASES,
    NEGATIVE_CASES,
    Acquisition,
    default_count_project,
    holdout_acquisitions,
)

import xrr_fitter.api as api  # noqa: E402


def source_identity() -> dict:
    changed = subprocess.check_output(
        ["git", "ls-files", "--modified", "--others", "--exclude-standard", "-z"], cwd=ROOT
    )
    digest = hashlib.sha256()
    for name in sorted(set(changed.decode().split("\0")) - {""}):
        digest.update(name.encode())
        digest.update((ROOT / name).read_bytes())
    return {
        "commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip(),
        "working_tree_sha256": digest.hexdigest(),
        "modified_files": len(set(changed.decode().split("\0")) - {""}),
    }


def run_group(directory, cases, acquisition):
    if (directory / "input.xrrproj.json").exists():
        raise FileExistsError(f"existing run evidence at {directory}; choose a new output directory")
    project = default_count_project(directory / "data", cases, acquisition)
    if project.fit_config.local_workers > 8:
        raise ValueError("default-import verification permits at most eight local workers")
    api.save_project(project, directory / "input.xrrproj.json")
    load_before = os.getloadavg()
    started = time.perf_counter()
    stages = []
    last_stages = {}

    def checkpoint(updated):
        api.save_project(updated, directory / "checkpoint.xrrproj.json")

    def progress(event):
        record = {
            name: getattr(event, name)
            for name in (
                "dataset_id",
                "stage",
                "message",
                "completed",
                "total",
                "nfev",
                "best_objective",
                "iteration",
                "step_size",
            )
        }
        record["elapsed_s"] = time.perf_counter() - started
        with (directory / "progress.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, default=str) + "\n")
        key = (event.dataset_id, str(event.stage))
        if last_stages.get(event.dataset_id) != key[1]:
            last_stages[event.dataset_id] = key[1]
            stages.append((round(time.perf_counter() - started, 3), *key))
            with (directory / "stages.jsonl").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(stages[-1]) + "\n")

    result = api.fit_automatically(project, progress_callback=progress, checkpoint_callback=checkpoint)
    duration = time.perf_counter() - started
    rows = [dataset_record(result.updated_project, case, acquisition) for case in cases]
    summary = api.summarize_automatic_results(result.updated_project)
    payload = {
        "rows": rows,
        "elapsed_s": duration,
        "load_before": load_before,
        "load_after": os.getloadavg(),
        "stages": stages,
        "uniformity": [asdict(item) for item in summary.uniformity],
    }
    (directory / "metrics.json").write_text(json.dumps(payload, ensure_ascii=False, default=str))
    api.save_project(result.updated_project, directory / "output.xrrproj.json")
    return payload


def _groups(selected):
    groups = [(case.identifier, (case,)) for case in DEVELOPMENT_CASES + NEGATIVE_CASES]
    groups.append(("batch", BATCH_CASES))
    if selected:
        groups = [(name, cases) for name, cases in groups if name in selected]
    return groups


def _batch_acceptance_errors(record, count):
    rows = record["rows"]
    thicknesses = [row.get("parameters", {}).get("component.0.thickness_a", float("nan")) for row in rows]
    uniformity = record.get("uniformity", ())
    checks = (
        (all(row.get("role") == "joint" for row in rows), "batch joint refinement unavailable"),
        (all(row.get("statistics_member") is True for row in rows), "batch statistics membership incomplete"),
        (
            all(isfinite(value) for value in thicknesses) and thicknesses == sorted(thicknesses),
            "batch thickness trend incorrect",
        ),
        (bool(uniformity) and uniformity[0].get("count") == count, "batch uniformity count incomplete"),
    )
    return [reason for passed, reason in checks if not passed]


def _group_acceptance_errors(name, cases, record):
    rows = record.get("rows", ())
    if tuple(row["case"] for row in rows) != tuple(case.identifier for case in cases):
        return ["dataset rows do not match requested cases"]
    errors = [] if rows and all(row["acceptance_passed"] for row in rows) else ["dataset acceptance failed"]
    if name == "batch":
        errors.extend(_batch_acceptance_errors(record, len(cases)))
    return errors


def _failure_rows(record):
    messages = {
        "HARNESS ERROR": record.get("exception"),
        "ACCEPTANCE FAILED": "; ".join(record.get("acceptance_errors", ())),
    }
    return [
        f"| {record['acquisition']['name']} | {record['group']} | {status} | | | {message} | | |"
        for status, message in messages.items()
        if message
    ]


def write_table(output):
    lines = [
        "| Acquisition | Case | Status | Film thickness Å | Best / truth objective | Failed checks | Time s | Load |",
        "|---|---|---|---|---|---|---:|---|",
    ]
    for line in (output / "results.jsonl").read_text().splitlines():
        record = json.loads(line)
        for row in record.get("rows", []):
            thickness = ", ".join(
                f"{m['value']:.2f}/{m['truth']:g}" for m in row["measurements"] if m["name"].endswith("thickness_a")
            )
            truth = row.get("truth") or {"objective": row.get("negative_control", {}).get("complete_truth_objective")}
            failed = ", ".join(m["name"] for m in row["measurements"] if not m["passed"])
            failed = "; ".join(filter(None, (failed, *truth.get("errors", []))))
            lines.append(
                f"| {row['acquisition']} | {row['case']} | {row['status']} | {thickness} | "
                f"{row['objective']} / {truth.get('objective')} | {failed} | "
                f"{record['elapsed_s']:.1f} | {record['load_before'][0]:.1f}–{record['load_after'][0]:.1f} |"
            )
        lines.extend(_failure_rows(record))
    (output / "results.md").write_text("\n".join(lines) + "\n")


def run_matrix(output, selected, holdout):
    output.mkdir(parents=True, exist_ok=True)
    identity = source_identity()
    acquisitions = holdout_acquisitions() if holdout else (Acquisition(),)
    passed = True
    for acquisition in acquisitions:
        for name, cases in _groups(selected):
            target = output / acquisition.name / name
            record = {"group": name, "acquisition": asdict(acquisition), **identity}
            print(f"START {acquisition.name}/{name}", flush=True)
            started = time.perf_counter()
            record["load_before"] = os.getloadavg()
            try:
                record.update(run_group(target, cases, acquisition))
            except Exception as error:
                # The offline harness continues the matrix but always publishes a failed record.
                record.update(elapsed_s=time.perf_counter() - started, load_after=os.getloadavg())
                record.update({"exception": f"{type(error).__name__}: {error}", "traceback": traceback.format_exc()})
            errors = _group_acceptance_errors(name, cases, record)
            record.update(acceptance_passed=not errors, acceptance_errors=errors)
            passed = not errors and passed
            with (output / "results.jsonl").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
            write_table(output)
            print(
                json.dumps(
                    {
                        "group": name,
                        "acquisition": acquisition.name,
                        "elapsed_s": record["elapsed_s"],
                        "exception": record.get("exception"),
                        "acceptance_errors": errors,
                        "results": [
                            (row["case"], row["status"], row["acceptance_passed"]) for row in record.get("rows", [])
                        ],
                    },
                    ensure_ascii=False,
                ),
                flush=True,
            )
    return 0 if passed else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cases", nargs="+", choices=[name for name, _ in _groups(None)])
    parser.add_argument("--holdout", action="store_true")
    options = parser.parse_args(argv)
    return run_matrix(options.output, options.cases, options.holdout)


if __name__ == "__main__":
    raise SystemExit(main())
