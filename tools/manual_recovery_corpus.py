#!/usr/bin/env python3
"""Run documented manual recovery sequentially, with explicit checkpoint resume."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.support.manual_recovery import (  # noqa: E402
    MANUAL_CASE_IDS,
    manual_case_project,
    manual_case_record,
    run_documented_manual,
)
from tools.default_import_corpus import source_identity  # noqa: E402

import xrr_fitter.api as api  # noqa: E402


def starting_project(identifier, target, *, resume):
    checkpoint = target / "checkpoint.xrrproj.json"
    if resume:
        if not checkpoint.is_file():
            raise FileNotFoundError(f"requested checkpoint is missing: {checkpoint}")
        return api.load_project(checkpoint)
    source = target / "input.xrrproj.json"
    if source.exists() or checkpoint.exists():
        raise FileExistsError(f"existing run at {target}; use --resume or a new output directory")
    project = manual_case_project(identifier, target)
    api.save_project(project, source)
    return project


def run_case(identifier, target, resume):
    target.mkdir(parents=True, exist_ok=True)
    project = starting_project(identifier, target, resume=resume)
    if project.fit_config.local_workers > 8:
        raise ValueError("manual verification permits at most eight local workers")
    identity = source_identity()
    updated, timing = run_documented_manual(project, target)
    record = manual_case_record(updated, identifier) | timing | identity
    record["checkpoint_continuation"] = bool(resume)
    (target / "manual-metrics.json").write_text(json.dumps(record, ensure_ascii=False, indent=2, default=str))
    return record


def write_summary(output):
    lines = [
        "| Case | Confidence | Acceptance | Thickness Å (fit/truth) | Best/truth objective | Seconds | Load | Commit |",
        "|---|---|---|---|---|---:|---|---|",
    ]
    for line in (output / "results.jsonl").read_text().splitlines():
        row = json.loads(line)
        thickness = ", ".join(
            f"{item['value']:.2f}/{item['truth']:g}"
            for item in row["measurements"]
            if item["name"].endswith("thickness_a")
        )
        truth = row.get("truth_objective", (row.get("truth") or {}).get("objective"))
        if truth is None:
            truth = row.get("negative_control", {}).get("complete_truth_objective")
        passed = "PASS" if row["acceptance_passed"] else "FAIL"
        lines.append(
            f"| {row['case']} | {row['confidence']} | {passed} | {thickness} | {row['objective']} / {truth} | "
            f"{row['elapsed_s']:.2f} | {row['load_before'][0]:.1f}–{row['load_after'][0]:.1f} | {row['source_commit'][:12]} |"
        )
    (output / "results.md").write_text("\n".join(lines) + "\n")


def run_matrix(output, selected, *, resume):
    if not selected:
        raise ValueError("manual recovery requires at least one selected case")
    output.mkdir(parents=True, exist_ok=True)
    passed = True
    for identifier in selected:
        print(f"START {identifier}", flush=True)
        record = run_case(identifier, output / identifier, resume)
        with (output / "results.jsonl").open("a") as stream:
            stream.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
        write_summary(output)
        passed = record["acceptance_passed"] and passed
        print(
            json.dumps(
                {name: record[name] for name in ("case", "confidence", "acceptance_passed", "elapsed_s")},
                ensure_ascii=False,
            ),
            flush=True,
        )
    return 0 if passed else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cases", nargs="+", choices=MANUAL_CASE_IDS, default=MANUAL_CASE_IDS)
    parser.add_argument("--resume", action="store_true", help="load an existing checkpoint for every selected case")
    options = parser.parse_args(argv)
    return run_matrix(options.output, options.cases, resume=options.resume)


if __name__ == "__main__":
    raise SystemExit(main())
