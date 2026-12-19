"""Documented manual calls and shared truth checks for opt-in slow acceptance."""

from __future__ import annotations

import json
import os
import subprocess
import time
from dataclasses import replace
from pathlib import Path

import xrr_fitter.api as api
from tests.support.default_import_metrics import dataset_record, reported_problem
from tests.support.default_import_recovery import DEVELOPMENT_CASES, NEGATIVE_CASES, Acquisition, default_count_project
from xrr_fitter.evaluation import encode_physical_vector
from xrr_fitter.fit.objective import evaluate_vector

ROOT = Path(__file__).resolve().parents[2]
QUALIFIED = (api.ConfidenceClass.TRUSTED, api.ConfidenceClass.CORRELATED)
RESIDUAL_REASONS = frozenset({"systematic_residual", "residual_autocorrelation"})

EXAMPLE_CASES = {
    "single-truth": ("single-layer", (173.0,)),
    "single-150": ("single-layer", (150.0,)),
    "periodic-truth": ("mo-si-periodic", (28.0, 42.0)),
    "periodic-26-46": ("mo-si-periodic", (26.0, 46.0)),
}
COUNT_CASES = {
    "N1-fixed": ("N1", (550.0,), True),
    "A1": ("A1", (280.0,), False),
    "C1": ("C1", (180.0, 35.0), False),
    "N1-free": ("N1", (550.0,), False),
}
MANUAL_CASE_IDS = (*EXAMPLE_CASES, *COUNT_CASES, *(case.identifier for case in NEGATIVE_CASES))


def negative_control_downgraded(result) -> bool:
    """A fit that lacks a declared layer is never 可信; 可用但相关 only because of its residual.

    The second prompt (S1) asks that NC1 and NC2 through ``fit_project`` are not 可信.
    docs/user-guide.md section 9 lists a resolved systematic residual or residual ACF
    among the 可用但相关 reasons, and the statistical gate keeps recovery fits whose
    model leaves such a pattern above 不可信, so a negative control may be 可用但相关,
    but only when its own evidence names that residual.
    """
    if result.confidence is api.ConfidenceClass.TRUSTED:
        return False
    if result.confidence is api.ConfidenceClass.CORRELATED:
        return bool(RESIDUAL_REASONS & set(result.classification_evidence))
    return True


def documented_settings(project, *, fixed_resolution=False):
    """Execute the current user-guide parameter loop without narrowing bounds."""
    for dataset in project.datasets:
        definitions = api.describe_parameters(project, dataset.dataset_id)
        settings = tuple(
            api.ParameterSetting(
                item.name,
                0.004 if fixed_resolution and item.name == "instrument.relative_sigma" else item.initial,
                item.lower,
                item.upper,
                freedom=api.ParameterFreedom.from_locked(
                    item.locked or (fixed_resolution and item.name == "instrument.relative_sigma")
                ),
            )
            for item in definitions
        )
        settings = api.validate_parameter_settings(definitions, settings)
        project = api.set_parameter_settings(project, dataset.dataset_id, settings)
    return project


def example_project(stem, thicknesses):
    project = api.load_project(ROOT / "examples" / f"{stem}.xrrproj.json")
    assert api.inspect_sources(project).valid
    dataset = project.datasets[0]
    structure = dataset.structure
    if stem == "single-layer":
        components = (replace(structure.components[0], thickness_a=thicknesses[0]),)
    else:
        block = structure.components[0]
        layers = tuple(
            replace(layer, thickness_a=value) for layer, value in zip(block.layers, thicknesses, strict=True)
        )
        components = (replace(block, layers=layers),)
    project = api.set_structure(project, dataset.dataset_id, replace(structure, components=components))
    return documented_settings(project)


def manual_count_project(directory, case, thicknesses, *, fixed_resolution=False):
    project = default_count_project(directory, (case,))
    dataset = project.datasets[0]
    layers = list(dataset.structure.components)
    for index, thickness in enumerate(thicknesses):
        formula, _truth, density, _scale, _roughness = case.films[index]
        material = api.MaterialSpec(formula, formula, density)
        layers[index] = replace(layers[index], material=material, thickness_a=thickness)
    structure = replace(dataset.structure, components=tuple(layers))
    project = api.set_structure(project, dataset.dataset_id, structure)
    return documented_settings(project, fixed_resolution=fixed_resolution)


def run_documented_manual(project, directory):
    """Persist checkpoints while fitting, so interrupted acceptance is resumable."""
    ready = api.preflight_fit(project)
    assert ready.ready, ready.message
    original_budget = project.fit_config.budget
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    started = time.perf_counter()
    stages = []
    last_stage = [None]
    before = os.getloadavg()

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
        if last_stage[0] != event.stage:
            last_stage[0] = event.stage
            stages.append((time.perf_counter() - started, event.stage, event.message))
            (directory / "stages.json").write_text(json.dumps(stages, indent=2))

    def checkpoint(updated):
        api.save_project(updated, directory / "checkpoint.xrrproj.json")

    output = api.fit_project(project, progress_callback=progress, checkpoint_callback=checkpoint)
    assert not output.cancelled, output.warnings
    assert output.updated_project.fit_config.budget == original_budget
    updated = output.updated_project
    dataset = updated.datasets[0]
    result = dataset.last_valid_result
    assert result is not None and result.best_candidate is not None, output.warnings
    candidate = result.best_candidate
    updated = api.select_candidate(updated, dataset.dataset_id, candidate.candidate_id)
    target = directory / "fitted.xrrproj.json"
    api.save_project(updated, target)
    loaded = api.load_project(target)
    assert api.inspect_sources(loaded).valid
    assert loaded.datasets[0].last_valid_result.best_candidate.objective == candidate.objective
    metadata = {
        "source_commit": commit,
        "elapsed_s": time.perf_counter() - started,
        "load_before": before,
        "load_after": os.getloadavg(),
        "confidence": result.confidence.value,
        "classification_evidence": result.classification_evidence,
        "objective": candidate.objective,
        "nfev": candidate.nfev,
        "bootstrap_failure_rate": result.uncertainty.bootstrap_failure_rate,
        "bootstrap_attempts": result.uncertainty.bootstrap_sample_count,
        "parameters": {item.name: item.value for item in candidate.parameters},
    }
    (directory / "manual-metrics.json").write_text(json.dumps(metadata, indent=2))
    return updated, metadata


def example_truth_metrics(project, stem):
    dataset = project.datasets[0]
    problem = reported_problem(project, dataset)
    canonical = api.load_project(ROOT / "examples" / f"{stem}.xrrproj.json")
    values = {item.name: item.initial for item in api.describe_parameters(canonical, dataset.dataset_id)}
    scale, background, resolution = (0.86, 2e-7, 0.004) if stem == "single-layer" else (0.91, 1e-8, 0.003)
    values.update(
        {
            "instrument.scale": scale / problem.data.normalization,
            "instrument.background": background / problem.data.normalization,
            "instrument.relative_sigma": resolution,
        }
    )
    truth = evaluate_vector(problem, encode_physical_vector(problem, values))
    fitted = {item.name: item.value for item in dataset.last_valid_result.best_candidate.parameters}
    rows = []
    for name, expected in values.items():
        tolerance = _example_tolerance(name, expected)
        if tolerance is not None:
            rows.append(
                {
                    "name": name,
                    "value": fitted[name],
                    "truth": expected,
                    "tolerance": tolerance,
                    "passed": abs(fitted[name] - expected) <= tolerance,
                }
            )
    return {"truth_objective": truth.objective, "truth_parameters": values, "measurements": rows}


def _example_tolerance(name, value):
    if name.endswith("thickness_a"):
        return max(1.0, 0.02 * value)
    if name.endswith("density_scale"):
        return 0.03 * value
    if name.endswith("roughness_a"):
        return 1.5
    if name == "instrument.scale":
        return 0.05 * value
    return 0.003 if name == "instrument.angle_offset_deg" else None


def manual_case_project(identifier, directory):
    if identifier in EXAMPLE_CASES:
        return example_project(*EXAMPLE_CASES[identifier])
    if identifier in COUNT_CASES:
        name, thicknesses, fixed = COUNT_CASES[identifier]
        case = next(item for item in DEVELOPMENT_CASES if item.identifier == name)
        return manual_count_project(directory, case, thicknesses, fixed_resolution=fixed)
    case = next((item for item in NEGATIVE_CASES if item.identifier == identifier), None)
    if case is None:
        raise ValueError(f"unknown manual recovery case: {identifier}")
    return documented_settings(default_count_project(directory, (case,)))


def _example_record(project, stem, qualified):
    record = example_truth_metrics(project, stem)
    objective = project.datasets[0].last_valid_result.best_candidate.objective
    truth = record["truth_objective"]
    objective_ok = objective <= truth + max(0.01, 0.005 * truth)
    correct = objective_ok and all(row["passed"] for row in record["measurements"])
    return record | {"numerically_correct": correct, "acceptance_passed": correct and qualified}


def _count_acceptance(record, identifier, negative, result):
    if negative:
        return record["negative_control"]["separation_passed"] and negative_control_downgraded(result)
    qualified = result.confidence in QUALIFIED
    if identifier == "N1-free":
        return record["numerically_correct"] or not qualified
    return record["numerically_correct"] and qualified


def manual_case_record(project, identifier):
    result = project.datasets[0].last_valid_result
    if identifier in EXAMPLE_CASES:
        qualified = result.confidence in QUALIFIED
        return _example_record(project, EXAMPLE_CASES[identifier][0], qualified) | {"case": identifier}
    name = COUNT_CASES[identifier][0] if identifier in COUNT_CASES else identifier
    case = next(item for item in DEVELOPMENT_CASES + NEGATIVE_CASES if item.identifier == name)
    record = dataset_record(project, case, Acquisition())
    passed = _count_acceptance(record, identifier, case.negative_of is not None, result)
    return record | {"case": identifier, "acceptance_passed": passed}
