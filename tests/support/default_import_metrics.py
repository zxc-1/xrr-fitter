"""Truth-domain and recovery checks independent of automatic quality classification."""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from tests.support.default_import_recovery import Acquisition, ImportCase, generating_structure
from xrr_fitter.analysis.covariance import covariance_from_matrices
from xrr_fitter.analysis.derivatives import physical_parameter_jacobian
from xrr_fitter.analysis.profile_paths import profile_support_interval
from xrr_fitter.evaluation import encode_physical_vector, statistical_information, values_by_name
from xrr_fitter.fit.objective import evaluate_vector
from xrr_fitter.fit.problem import compile_fit_problem
from xrr_fitter.model.parameters import ParameterCoordinate
from xrr_fitter.physics.materials import material_sld
from xrr_fitter.physics.stack import expand_structure
from xrr_fitter.services.fitting import prepare_dataset_fit


def reported_problem(project, dataset):
    """Reconstruct the published numerical problem and verify it against its winner."""
    problem = prepare_dataset_fit(project, dataset.dataset_id, project.fit_config.master_seed).problem
    result = dataset.last_valid_result
    if result is None:
        return problem
    definitions = result.parameter_definitions
    variables = tuple(
        ParameterCoordinate(index, item.name, item.transform)
        for index, item in enumerate(definitions)
        if not (item.locked or item.constrained)
    )
    problem = replace(
        problem,
        parameter_definitions=definitions,
        variables=variables,
        region_labels=result.region_labels,
        weights=result.region_weights,
        config=replace(problem.config, noise_model=result.best_candidate.noise_model),
    )
    best = result.best_candidate
    values = {item.name: item.value for item in best.parameters}
    evaluated = evaluate_vector(problem, encode_physical_vector(problem, values))
    np.testing.assert_allclose(evaluated.objective, best.objective, rtol=1e-9, atol=1e-10)
    np.testing.assert_allclose(evaluated.model_normalized, best.model_normalized, rtol=1e-9, atol=1e-12)
    return problem


def truth_values(problem, case: ImportCase, acquisition: Acquisition) -> dict[str, float]:
    truth = generating_structure(case)
    values = {item.name: item.initial for item in problem.parameter_definitions}
    for index, layer in enumerate(truth.components):
        prefix = f"component.{index}"
        values.update({f"{prefix}.thickness_a": layer.thickness_a, f"{prefix}.roughness_a": layer.roughness_a})
        declared = problem.structure.components[index].material
        if declared.sld_override_a2 is None:
            density = layer.material.bulk_density_g_cm3 * layer.density_scale
            values[f"{prefix}.density_scale"] = density / declared.bulk_density_g_cm3
        else:
            sld = material_sld(layer.material, layer.density_scale, problem.data.beam.wavelength_a)
            values.update(
                {f"{prefix}.density_scale": 1.0, f"{prefix}.sld_real_a2": sld.real, f"{prefix}.sld_imag_a2": sld.imag}
            )
    normalization_scale = acquisition.incident_counts / problem.data.normalization
    values.update(
        {
            "backing.roughness_a": 3.0,
            "instrument.scale": normalization_scale,
            "instrument.background": acquisition.background * normalization_scale,
            "instrument.relative_sigma": 0.004,
            "instrument.angle_offset_deg": case.offset_deg,
            "instrument.footprint_spill_angle_deg": case.footprint_deg,
        }
    )
    return values


def _truth_domain_errors(problem, values) -> list[str]:
    errors = []
    for definition in problem.parameter_definitions:
        value = values[definition.name]
        if not definition.lower <= value <= definition.upper:
            errors.append(f"{definition.name}: truth outside [{definition.lower}, {definition.upper}]")
        elif definition.locked and not np.isclose(definition.initial, value, rtol=1e-9, atol=1e-15):
            errors.append(f"{definition.name}: locked at {definition.initial}, truth {value}")
    return errors


def _truth_model_errors(problem, case, evaluation) -> list[str]:
    if not evaluation.valid:
        return [f"truth evaluation invalid: {evaluation.reason}"]
    expected = expand_structure(generating_structure(case), problem.data.beam.wavelength_a)
    if not np.allclose(evaluation.expanded_stack.sld_a2, expected.sld_a2, rtol=1e-9, atol=1e-15):
        return ["compiled material model cannot express generating complex SLD"]
    return []


def truth_evaluation(problem, case: ImportCase, acquisition: Acquisition) -> dict:
    values = truth_values(problem, case, acquisition)
    errors = _truth_domain_errors(problem, values)
    if errors:
        return {"objective": None, "errors": errors, "parameters": values}
    unit = encode_physical_vector(problem, values)
    decoded = values_by_name(problem, unit)
    for name, value in values.items():
        if not np.isclose(decoded[name], value, rtol=1e-9, atol=1e-15):
            errors.append(f"{name}: truth does not survive encoding")
    evaluation = evaluate_vector(problem, unit)
    errors.extend(_truth_model_errors(problem, case, evaluation))
    return {"objective": None if errors else evaluation.objective, "errors": errors, "parameters": values}


def _measurement(name, value, truth, tolerance):
    return {
        "name": name,
        "value": float(value),
        "truth": float(truth),
        "tolerance": float(tolerance),
        "passed": bool(abs(value - truth) <= tolerance),
    }


def recovery_measurements(problem, candidate, case: ImportCase, acquisition: Acquisition) -> list[dict]:
    expected = generating_structure(case)
    expected_stack = expand_structure(expected, problem.data.beam.wavelength_a)
    stack = candidate.expanded_stack
    fitted = {value.name: value.value for value in candidate.parameters}
    rows = []
    for index, layer in enumerate(expected.components):
        prefix = f"component.{index}"
        thickness_tolerance = 3.0 if index == len(case.films) else max(1.0, 0.02 * layer.thickness_a)
        rows.append(
            _measurement(f"{prefix}.thickness_a", stack.thickness_a[index + 1], layer.thickness_a, thickness_tolerance)
        )
        rows.append(_measurement(f"{prefix}.roughness_a", fitted[f"{prefix}.roughness_a"], layer.roughness_a, 1.5))
        material = problem.structure.components[index].material
        true_density = layer.material.bulk_density_g_cm3 * layer.density_scale
        if material.bulk_density_g_cm3 is not None:
            density = material.bulk_density_g_cm3 * fitted[f"{prefix}.density_scale"]
            rows.append(_measurement(f"{prefix}.density_g_cm3", density, true_density, 0.03 * true_density))
        else:
            true_real = expected_stack.sld_a2[index + 1].real
            rows.append(
                _measurement(f"{prefix}.sld_real_a2", stack.sld_a2[index + 1].real, true_real, 0.05 * true_real)
            )
        true_imag = expected_stack.sld_a2[index + 1].imag
        rows.append(_measurement(f"{prefix}.sld_imag_a2", stack.sld_a2[index + 1].imag, true_imag, 0.30 * true_imag))
    rows.append(_measurement("backing.roughness_a", fitted["backing.roughness_a"], 3.0, 1.5))
    truth = truth_values(problem, case, acquisition)
    rows.append(
        _measurement(
            "instrument.scale", fitted["instrument.scale"], truth["instrument.scale"], 0.05 * truth["instrument.scale"]
        )
    )
    rows.append(
        _measurement("instrument.angle_offset_deg", fitted["instrument.angle_offset_deg"], case.offset_deg, 0.003)
    )
    if case.footprint_deg:
        rows.append(
            _measurement(
                "instrument.footprint_spill_angle_deg",
                fitted["instrument.footprint_spill_angle_deg"],
                case.footprint_deg,
                0.05,
            )
        )
    return rows


def _result_evidence(result) -> dict:
    best = result.best_candidate
    record = {
        "objective": best.objective,
        "parameters": {p.name: p.value for p in best.parameters},
        "confidence": str(result.confidence),
        "evidence": list(result.classification_evidence),
        "warnings": list(result.warnings),
        "stop_reason": best.stop_reason,
        "physics_diagnostics": [str(item) for item in best.diagnostics],
    }
    report = result.uncertainty
    if report is not None:
        record["uncertainty"] = {
            "boundary_hits": report.boundary_hits,
            "strong_correlations": report.strong_correlations,
            "covariance": str(report.covariance_evidence),
            "profiles": [str(profile) for profile in report.profiles],
            "systematic_residual": report.systematic_residual,
            "profile_intervals": [
                {
                    "name": item.name,
                    "bounds": profile_support_interval(item),
                    "kind": item.interval_kind,
                    "confidence_level": item.confidence_level,
                }
                for item in report.profiles
            ],
        }
    return record


def _acceptance(record, problem, result, case, acquisition):
    best = result.best_candidate
    rows = recovery_measurements(problem, best, case, acquisition)
    sigmas = _truth_sigmas(problem, record["truth"])
    profiles = () if result.uncertainty is None else result.uncertainty.profiles
    rows = [weak_interval_measurement(row, sigmas.get(row["name"]), profiles) for row in rows]
    record["truth_parameter_sigma"] = sigmas
    objective = record["truth"]["objective"]
    objective_ok = objective is not None and best.objective <= objective + max(0.01, 0.005 * objective)
    correct = objective_ok and all(row["passed"] for row in rows)
    record.update(
        {
            "measurements": rows,
            "objective_passed": objective_ok,
            "numerically_correct": correct,
            "acceptance_passed": correct and record["status"] == "passed",
        }
    )


def dataset_record(project, case: ImportCase, acquisition: Acquisition) -> dict:
    dataset = next(item for item in project.datasets if item.dataset_id.startswith(case.identifier))
    result = dataset.last_valid_result
    record = {
        "case": case.identifier,
        "acquisition": acquisition.name,
        "status": str(dataset.automation.status),
        "reason": dataset.automation.reason,
        "statistics_member": dataset.automation.statistics_member,
        "role": str(dataset.automation.role),
        "truth": None,
        "measurements": [],
        "objective": None,
        "numerically_correct": False,
        "acceptance_passed": False,
    }
    problem = reported_problem(project, dataset)
    if case.negative_of is None:
        record["truth"] = truth_evaluation(problem, case, acquisition)
    if result is None or result.best_candidate is None:
        return record
    record.update(_result_evidence(result))
    if case.negative_of is not None:
        comparison = negative_control_comparison(problem, case, acquisition, result.best_candidate.objective)
        record["negative_control"] = comparison
        record["acceptance_passed"] = record["status"] != "passed" and comparison["separation_passed"]
    else:
        _acceptance(record, problem, result, case, acquisition)
    return record


def negative_control_comparison(problem, case, acquisition, objective):
    """Evaluate the omitted-layer truth, using the reduced fit's data and weights."""
    full = compile_fit_problem(problem.data, generating_structure(case), problem.instrument, problem.config)
    full = replace(full, weights=problem.weights, region_labels=problem.region_labels)
    truth = truth_evaluation(full, case, acquisition)
    value = truth["objective"]
    separated = value is not None and objective > value + max(0.01, 0.005 * value)
    return {
        "complete_truth_objective": value,
        "complete_truth_errors": truth["errors"],
        "reduced_model_objective": objective,
        "separation_passed": separated,
    }


def _truth_sigmas(problem, truth):
    if truth["objective"] is None:
        return {}
    unit = encode_physical_vector(problem, truth["parameters"])
    names = tuple(item.name for item in problem.variables)
    data, prior, meat = statistical_information(problem, unit)
    evidence = covariance_from_matrices(
        names, data, prior, meat, physical_parameter_jacobian(problem, unit), method="truth_model_score_information"
    )
    return _finite_sigmas(evidence)


def _finite_sigmas(evidence):
    if evidence.matrix is None:
        return {}
    return {
        name: float(sigma) if np.isfinite(sigma) else None
        for name, sigma in zip(evidence.names, np.sqrt(np.diag(evidence.matrix)), strict=True)
    }


def weak_interval_measurement(row, truth_sigma, profiles):
    """Only demonstrated weak interface roughness may replace point accuracy by support coverage."""
    if row["passed"] or not row["name"].endswith("roughness_a"):
        return row
    if truth_sigma is None or truth_sigma <= row["tolerance"]:
        return row
    profile, bounds = _reported_support(row["name"], profiles)
    if bounds is None:
        return row
    return row | {
        "passed": bounds[0] <= row["truth"] <= bounds[1],
        "criterion": "reported_support_interval",
        "truth_sigma": truth_sigma,
        "reported_interval": bounds,
        "interval_kind": profile.interval_kind,
        "confidence_level": profile.confidence_level,
    }


def _reported_support(name, profiles):
    profile = next((item for item in profiles if item.name == name), None)
    return profile, None if profile is None else profile_support_interval(profile)
