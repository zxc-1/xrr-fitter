"""Identify actual inputs independently of fixture location and run identity."""

import hashlib
import os
import platform
import sys
from dataclasses import asdict
from functools import cache
from importlib.metadata import version
from pathlib import Path


def _digest(values):
    # The immutable model values have ordered fields; retain type, float and complex precision.
    return hashlib.sha256(repr(values).encode("utf-8")).hexdigest()


@cache
def build_identity():
    native = Path(sys.modules["xrr_fitter.physics._kernel"].__file__)
    source = Path(__file__).resolve().parents[1] / "src" / "xrr_fitter"
    code = tuple(
        (str(path.relative_to(source)), hashlib.sha256(path.read_bytes()).hexdigest())
        for path in sorted(source.rglob("*.py"))
    )
    return {
        "source_sha256": _digest(code),
        "kernel_sha256": hashlib.sha256(native.read_bytes()).hexdigest(),
        "python": platform.python_version(),
        "numpy": version("numpy"),
        "scipy": version("scipy"),
    }


def _resolution(dataset):
    mode = dataset.instrument
    return (
        mode.resolution_domain,
        mode.relative_sigma,
        mode.relative_sigma_bounds,
        tuple(s for s in dataset.parameter_settings if "sigma" in s.name),
    )


def _layout(result):
    run = getattr(result, "execution", None)
    replay = getattr(run, "replay", None)
    return (replay.members, replay.sharing_sha256) if replay else None


def workload(project, result):
    datasets = project.datasets
    config = project.fit_config
    initials = tuple(
        (d.structure, tuple((s.name, s.initial, s.initial_source) for s in d.parameter_settings)) for d in datasets
    )
    bounds = tuple(tuple((s.name, s.lower, s.upper, s.freedom) for s in d.parameter_settings) for d in datasets)
    sharing = tuple(_layout(d.last_valid_result) for d in result.updated_project.datasets)
    return {
        "device": {
            "os": platform.platform(),
            "machine": platform.machine(),
            "cores": os.cpu_count(),
            "host_sha256": _digest(platform.node()),
        },
        "build": build_identity(),
        "data_digest": _digest(tuple((d.source_sha256, d.fit_mask) for d in datasets)),
        "initial_digest": _digest(initials),
        "bounds_digest": _digest((bounds, project.constraint_rules)),
        "budget": asdict(config.budget) | {"final_seed_count": config.final_seed_count},
        "instrument": _digest(tuple((d.instrument, d.beam, d.import_angle_offset_deg) for d in datasets)),
        "noise": config.noise_model,
        "resolution": _digest(tuple(_resolution(d) for d in datasets)),
        "analysis": _digest(
            (
                config.skip_profiles,
                config.profile_steps,
                config.diagnostic_version,
                config.confidence,
                config.scale_prior_enabled,
                config.scale_prior_tau_decades,
                config.objective_version,
                config.c_decades,
            )
        ),
        "members": [d.dataset_id for d in datasets],
        "shared_layout": _digest((project.sharing_rules, sharing)),
    }


def physical_results(result):
    rows = []
    for dataset in result.updated_project.datasets:
        fitted = dataset.last_valid_result
        best = fitted.best_candidate if fitted else None
        if best is None:
            continue
        report = fitted.uncertainty
        execution = fitted.execution
        rows.append(
            {
                "dataset": dataset.dataset_id,
                "candidate": best.candidate_id,
                "history_id": execution.history_id if execution else None,
                "history_initials": dict(execution.history_initials) if execution else {},
                "statistics_member": dataset.automation.statistics_member,
                "automatic_status": dataset.automation.status.value,
                "confidence": fitted.confidence.value,
                "parameters": {p.name: float(p.value) for p in best.parameters},
                "log_residuals_sha256": hashlib.sha256(best.log_residuals_decades.tobytes()).hexdigest(),
                "boundary_hits": list(getattr(report, "boundary_hits", ())),
                "evidence": list(fitted.classification_evidence),
                "warnings": list(fitted.warnings),
                "stop_reason": best.stop_reason,
                "seeds": list(fitted.child_seeds),
            }
        )
    return tuple(rows)
