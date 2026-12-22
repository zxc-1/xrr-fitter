"""Candidate changes must not reassign a saved report or its nested samples."""

import json
from dataclasses import replace

from tests.unit.io.test_export_plots import _zero_width_bands
from tests.unit.io.test_export_tables import _context_with_mismatched_uncertainty
from tests.unit.io.test_export_v2_evidence import _metadata, _orso, evidence_context

from xrr_fitter.io.export_log import run_log_bytes
from xrr_fitter.io.export_tables import dataset_json_bytes


def _with_report(base, report):
    dataset = replace(base.dataset, last_valid_result=replace(base.result, uncertainty=report))
    return replace(base, dataset=dataset, project=replace(base.project, datasets=(dataset,)))


def test_selected_json_drops_foreign_report_without_mutating_the_original():
    context = _context_with_mismatched_uncertainty()
    payload = json.loads(dataset_json_bytes(context))
    assert payload["fit_result"]["uncertainty"] is None
    assert context.result.uncertainty.mcmc.child_seed == 30303


def test_nested_mcmc_and_sld_bands_do_not_follow_a_different_report_owner():
    base = _context_with_mismatched_uncertainty()
    report = replace(base.result.uncertainty, candidate_id=base.selected.candidate_id, sld_bands=_zero_width_bands())
    context = _with_report(base, report)
    payload = json.loads(dataset_json_bytes(context))
    exported = payload["fit_result"]["uncertainty"]
    assert exported["mcmc"] is exported["sld_bands"] is None
    assert exported["profiles"]
    assert payload["run_info"]["mcmc_child_seed"] is None
    assert "mcmc candidate mismatch" in run_log_bytes(context).decode()
    assert context.selected_uncertainty.sld_bands is None
    assert context.result.uncertainty.mcmc is not None


def test_foreign_bootstrap_intervals_do_not_follow_the_selected_report():
    base = evidence_context(available=True, formal=True)
    report = base.result.uncertainty
    sampling = replace(report.bootstrap_evidence, candidate_id="another-winner", provenance_sha256="a" * 64)
    context = _with_report(base, replace(report, bootstrap_evidence=sampling))
    assert report.bootstrap_intervals
    assert "bootstrap candidate mismatch" in run_log_bytes(context).decode()
    assert _orso(context).info.user_data["xrr_fitter.confidence"]["error_bars"] == []
    assert json.loads(dataset_json_bytes(context))["fit_result"]["uncertainty"] is None
    assert _metadata(context, "csv")["bootstrap_evidence"] is None
