#!/usr/bin/env python3
"""Paired synthetic truth checks for the provisional refinement search gate.

Run --split development first; pass its protocol.lock to --split holdout.
The separate reference split replays the documented synthetic XY examples,
including their nuisance parameters. Generated scans free only thickness.

Each row is one start, even when the strategy requests a second probe. The
local and last tallies are separate views of those same rows. A support-only
retry is missing evidence, not a false escalation. A finish ends search only:
this benchmark never runs global search, final inference or history storage.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from functools import partial
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import xrr_fitter.api as api
from xrr_fitter.analysis.automatic import assess_automatic_quality
from xrr_fitter.analysis.refinement_quality import search_reason
from xrr_fitter.analysis.report import AnalysisRequest
from xrr_fitter.evaluation import encode_physical_vector, values_by_name
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.pipeline import FitSearchRequest
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.io import examples
from xrr_fitter.model.fit_history import QUALITY_VERSION
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.stack import expand_structure
from xrr_fitter.services.datasets import service_seed_branches
from xrr_fitter.services.fit_strategy import next_action
from xrr_fitter.services.fitting import prepare_dataset_fit, run_analysis

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tests.support import manual_recovery as manual  # noqa: E402

SEEDS = {"development": (3701, 3702, 3703), "holdout": (3711, 3712, 3713)}
MODELS = ("robust_log", "gaussian")
POINTS = (160, 320)
CASES = {"single": ("single-truth", "single-150"), "periodic": ("periodic-truth", "periodic-26-46")}
# Last 2-theta, raw scale, raw background and relative resolution from io.examples.
SCANS = {"single": (8.0, 0.86, 2e-7, 0.004), "periodic": (12.0, 0.91, 1e-8, 0.003)}
BOUNDS = {"single": ((110, 230),), "periodic": ((18, 38), (32, 54))}
VERDICTS = ("correct_pass", "correct_block", "false_pass", "false_upgrade", "insufficient_evidence")


@dataclass(frozen=True)
class Pair:
    shape: str
    seed: int
    problems: tuple
    protected_initial_names: tuple[tuple[str, ...], ...] = ()

    @property
    def cases(self):
        return CASES[self.shape]


def protocol():
    """Bind the split and oracle to the actual checked-out gate, including local edits."""
    sources = (
        "analysis/automatic",
        "analysis/classification",
        "analysis/refinement_quality",
        "analysis/report",
        "analysis/budget_quality",
        "analysis/roughness_quality",
        "analysis/boundaries",
        "services/fit_strategy",
        "services/strategy_comparison",
        "fit/stage_comparison",
        "analysis/diagnostics",
        "analysis/residual_calibration",
        "analysis/residual_statistics",
        "analysis/covariance",
        "model/fitting",
        "model/search",
        "model/diagnostic_calibration",
        "model/fit_history",
        "evaluation_statistics",
        "io/examples",
        "fit/direct_refinement",
        "fit/pipeline",
        "fit/smart_starts",
        "fit/feature_starts",
        "fit/thickness_features",
        "fit/initialization",
        "fit/global_search",
        "services/fitting",
        "services/fitting_phases/smart_starts",
    )
    files = [Path(__file__).resolve(), Path(manual.__file__), *(ROOT / f"src/xrr_fitter/{s}.py" for s in sources)]
    settings = {
        "quality_version": QUALITY_VERSION,
        "confidence": asdict(api.FitConfig.fast(0).confidence),
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        "numpy": np.__version__,
        "seeds": {k: list(v) for k, v in SEEDS.items()},
        "point_counts": list(POINTS),
        "noise_models": list(MODELS),
        "noise": "independent lognormal sigma_ln=0.01 or Gaussian with supplied sigma=0.01*mean",
        "generated_bounds_a": BOUNDS,
        "truth_rule": "manual_recovery._example_tolerance plus objective <= truth + max(0.01, 0.005*truth)",
        "verdict_rule": "accepted wrong fit = false_pass; retryable good fit = false_upgrade; support or review = insufficient_evidence",
        "scope": "local and conditional multistart; smart decision only, no final qualification",
    }
    lock = hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()
    return settings | {"lock": lock}


def verdict(is_good, reason, action):
    if reason == "accepted" and action == "finish":
        return "correct_pass" if is_good else "false_pass"
    if reason == "retryable" and action in {"multistart", "global"}:
        return "false_upgrade" if is_good else "correct_block"
    if reason in {"needs_support", "preview_only", "review_only", "budget_exhausted"}:
        return "insufficient_evidence"
    raise ValueError(f"unscorable decision: {reason} -> {action}")


def recovered(truth, fitted, truth_objective, objective):
    """The documented manual oracle is offline only; it never drives next_action."""
    return all(
        abs(fitted[name] - value) <= tolerance
        for name, value in truth.items()
        if (tolerance := manual._example_tolerance(name, value)) is not None
    ) and objective <= truth_objective + max(0.01, 0.005 * truth_objective)


def _truth(shape, problem):
    _, scale, background, resolution = SCANS[shape]
    norm = problem.data.normalization
    return {item.name: item.initial for item in problem.parameter_definitions} | {
        "instrument.scale": scale / norm,
        "instrument.background": background / norm,
        "instrument.relative_sigma": resolution,
    }


def _data(root, shape, structure, model, points, seed):
    end, scale, background, resolution = SCANS[shape]
    angles = np.linspace(0.08, end, points)
    stack = expand_structure(structure, examples.BEAM.effective_wavelength_a)
    mean = instrument_reflectivity(
        angles / 2, stack, examples.BEAM, scale=scale, background=background, relative_sigma=resolution
    )
    rng = np.random.default_rng([seed, points, tuple(CASES).index(shape), MODELS.index(model)])
    if model == "gaussian":
        sigma = 0.01 * mean
        columns = (angles, rng.normal(mean, sigma), sigma)
    else:
        columns = (angles, mean * rng.lognormal(0, 0.01, points))
    source = root / f"{shape}-{model}-{points}-{seed}.xy"
    np.savetxt(source, np.column_stack(columns), fmt="%.17g")
    mapping = api.DataColumnMapping(intensity_sigma=2 if model == "gaussian" else None)
    return api.import_data(source, examples.BEAM, column_mapping=mapping, noise_model=model)


def generated_pair(root, shape, model, points, seed):
    structure = examples._single_layer_structure() if shape == "single" else examples._mo_si_periodic_structure()
    data = _data(root, shape, structure, model, points, seed)
    config = replace(api.FitConfig.fast(seed), local_workers=1, noise_model=model)
    base = compile_fit_problem(data, structure, examples.INSTRUMENT, config)
    truth = _truth(shape, base)
    names = [name for name in truth if name.endswith(".thickness_a")]
    fixed = tuple(
        api.ParameterSetting(k, v, v, v, freedom=api.ParameterFreedom.FIXED) for k, v in truth.items() if k not in names
    )
    problems = []
    for case in CASES[shape]:
        free = tuple(
            api.ParameterSetting(name, start, *bounds)
            for name, start, bounds in zip(names, manual.EXAMPLE_CASES[case][1], BOUNDS[shape], strict=True)
        )
        problems.append(compile_fit_problem(data, structure, examples.INSTRUMENT, config, free + fixed))
    return Pair(shape, seed, tuple(problems))


def reference_pair(shape):
    """Read only the two shipped synthetic example cases, without a project transaction."""
    problems = []
    protected_names = []
    for case in CASES[shape]:
        project = manual.example_project(*manual.EXAMPLE_CASES[case])
        key = project.datasets[0].dataset_id
        seed = service_seed_branches(project)[0][key]
        prepared = prepare_dataset_fit(project, key, seed)
        problems.append(prepared.problem)
        protected_names.append(
            tuple(
                setting.name
                for setting in prepared.updated_dataset.parameter_settings
                if setting.initial_source == "user"
            )
        )
    return Pair(shape, {"single": 1101, "periodic": 2201}[shape], tuple(problems), tuple(protected_names))


def _probe(request, search, truth, baseline):
    problem = request.problem
    stage = search.stage_summaries[-1]
    if search.best_candidate is None:
        raise ValueError(f"no valid winner for {request.dataset_id}/{stage.stage}")
    # Use the same pre-finalization request as services.fitting._assess_refinement.
    result = run_analysis(
        AnalysisRequest(request.dataset_id, problem, search, profile_names=(), bootstrap_enabled=False)
    )
    decision = assess_automatic_quality(problem, result)
    reason = search_reason(decision, preview=problem.config.skip_profiles)
    action = next_action("smart", stage.stage, reason)
    report = result.uncertainty
    if report is None:
        raise ValueError(f"{reason}: {decision.reasons}")
    winner = result.best_candidate
    fitted = {p.name: p.value for p in winner.parameters}
    good = recovered(truth, fitted, baseline, winner.objective)
    return {
        "stage": stage.stage,
        "candidate_ids": list(stage.candidate_ids),
        "winner": winner.candidate_id,
        "nfev": stage.total_nfev,
        "stop_reason": winner.stop_reason,
        "objective": winner.objective,
        "fitted": fitted,
        "confidence": result.confidence.value,
        "classification_evidence": list(result.classification_evidence),
        "systematic_residual": report.systematic_residual,
        "residual_autocorrelation": report.residual_autocorrelation,
        "bootstrap_samples": report.bootstrap_sample_count,
        "profiles": len(report.profiles),
        "reasons": list(decision.reasons),
        "reason": reason,
        "action": action,
        "manual_action": next_action("local", stage.stage, reason),
        "recovered": good,
        "verdict": verdict(good, reason, action),
    }


def _paired_truth(pair):
    first, second = pair.problems
    if first.data.source_sha256 != second.data.source_sha256 or first.config != second.config:
        raise ValueError("paired starts must share data and config")
    if first.config.confidence != api.FitConfig.fast(0).confidence or first.config.noise_model not in MODELS:
        raise ValueError("unexpected noise model or quality thresholds")
    return _truth(pair.shape, first)


class _GlobalSearchReached(Exception):
    """Stop the benchmark after the real multistart assessment."""


def _production_smart_probes(request, protected_initial_names=()):
    from xrr_fitter.services import fitting
    from xrr_fitter.services.fitting_phases import smart_starts

    assessed = []
    actual_search = fitting.run_fit_search

    def run_without_global(stage, **kwargs):
        if stage.strategy == "global":
            raise _GlobalSearchReached
        return actual_search(stage, **kwargs)

    def assess(stage, search, **kwargs):
        reason = fitting._assess_refinement(stage, search, **kwargs)
        assessed.append((stage, search))
        return reason

    try:
        smart_starts.run_single_search(
            request,
            protected_initial_names=protected_initial_names,
            run_skippable_search=fitting._run_skippable_search,
            run_fit_search=run_without_global,
            extend_refinement=fitting.extend_refinement,
            smart_physical_starts=fitting.smart_physical_starts,
            run_local_multistart_once=fitting.run_local_multistart_once,
            search_with_strategy=partial(fitting.search_with_strategy, compare_results=fitting.single_scores),
            assess_refinement=assess,
            values_by_name=values_by_name,
        )
    except _GlobalSearchReached:
        pass
    return tuple(assessed)


def measure_pair(pair):
    truth = _paired_truth(pair)
    rows = []
    protected_names = pair.protected_initial_names or ((),) * len(pair.problems)
    for case, problem, protected in zip(pair.cases, pair.problems, protected_names, strict=True):
        exact = evaluate_vector(problem, encode_physical_vector(problem, truth))
        if not exact.valid:
            raise ValueError(f"invalid truth for {case}: {exact.reason}")
        request = FitSearchRequest(pair.shape, problem, strategy="smart")
        assessed = _production_smart_probes(request, protected)
        stages = [_probe(request, search, truth, exact.objective) for _, search in assessed]
        rows.append(
            {
                "case": case,
                "seed": pair.seed,
                "solver_seed": problem.config.master_seed,
                "noise_model": problem.config.noise_model,
                "points": int(problem.data.fit_mask.sum()),
                "source_sha256": problem.data.source_sha256,
                "free_parameters": [v.name for v in problem.variables],
                "free_bounds": {p.name: [p.lower, p.upper] for p in problem.parameter_definitions if not p.locked},
                "initial_thickness": [
                    p.initial for p in problem.parameter_definitions if p.name.endswith(".thickness_a")
                ],
                "truth": truth,
                "truth_objective": exact.objective,
                "stages": stages,
            }
        )
    return rows


def counts(rows, index=-1):
    tally = Counter(row["stages"][index]["verdict"] for row in rows)
    return {"total": len(rows), **{key: tally[key] for key in VERDICTS}}


def _summary(rows):
    return {"local": counts(rows, 0), "last": counts(rows)}


def grouped(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["noise_model"], row["points"]].append(row)
    return [
        {"noise_model": model, "points": points, **_summary(items)} for (model, points), items in sorted(groups.items())
    ]


def _report(split, spec, rows):
    cases = defaultdict(list)
    for row in rows:
        cases[row["case"]].append(row)
    return {
        "split": split,
        "layout": "documented synthetic examples" if split == "reference" else "thickness only",
        "protocol": spec,
        **_summary(rows),
        "groups": grouped(rows),
        "by_case": {case: _summary(items) for case, items in cases.items()},
        "rows": rows,
    }


def _pairs(split, root):
    if split == "reference":
        for shape in CASES:
            yield reference_pair(shape)
        return
    for values in product(CASES, MODELS, POINTS, SEEDS[split]):
        yield generated_pair(root, *values)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=(*SEEDS, "reference"), required=True)
    parser.add_argument("--lock", help="protocol.lock from the development report (required for holdout)")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    spec = protocol()
    if (args.split == "holdout" or args.lock is not None) and args.lock != spec["lock"]:
        raise ValueError("missing or mismatched protocol lock")
    if args.output.exists():
        raise FileExistsError(args.output)
    with TemporaryDirectory(dir=args.output.parent, prefix="refinement-") as root:
        rows = [row for pair in _pairs(args.split, Path(root)) for row in measure_pair(pair)]
    if protocol() != spec:
        raise RuntimeError("protocol changed during run")
    report = _report(args.split, spec, rows)
    content = json.dumps(report, indent=2, allow_nan=False)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(content + "\n")
    print(args.split, spec["lock"], report["last"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
