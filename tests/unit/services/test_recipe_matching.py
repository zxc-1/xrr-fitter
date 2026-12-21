from dataclasses import replace
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from tests.integration.test_automatic_publication_roundtrip import SINGLE_THICKNESS, _synthetic_project
from tests.unit.services.test_joint_recipe_execution import _seed

import xrr_fitter.api as api
from xrr_fitter.services.fitting import prepare_dataset_fit, service_seed_branches
from xrr_fitter.services.recipe_execution import select_start
from xrr_fitter.services.recipe_joint_matching import _same_winner
from xrr_fitter.services.recipe_matching import fill_defaults, physical_signature, rank_current
from xrr_fitter.services.recipe_snapshot import candidate_values, make_record


def test_rank_uses_new_curve_and_stable_ties():
    assert rank_current([("old", 1.2), ("b", 0.2), ("a", 0.2), ("bad", float("inf"))]) == ("a", "b", "old")


def test_fill_defaults_preserves_user_thickness_and_lock():
    current = {"mo": 28.0, "si": 42.0, "density": 1.0, "roughness": 4.0}
    record = {"mo": 28.3, "si": 41.8, "density": 0.97, "roughness": 3.2}
    result = fill_defaults(current, record, allowed={"density"})
    assert result == {"mo": 28.0, "si": 42.0, "density": 0.97, "roughness": 4.0}
    assert current["density"] == 1.0


def test_fill_defaults_only_uses_default_sourced_values():
    current = {"density": 1.0, "roughness": 4.0}
    sources = {"density": "default", "roughness": "user"}
    assert fill_defaults(current, {"density": 0.97, "roughness": 3.2}, allowed=set(current), sources=sources) == {
        "density": 0.97,
        "roughness": 4.0,
    }


def test_physical_signature_ignores_batch_and_free_thickness():
    value = {"import_batch_id": "a", "parameters": {"t": 28.0}, "free_parameters": ["t"], "periods": 20}
    assert physical_signature(value) == physical_signature(dict(value, import_batch_id="b", parameters={"t": 41.0}))
    assert physical_signature(value) != physical_signature(dict(value, periods=21))


def prepared_single(project):
    name = project.datasets[0].dataset_id
    return prepare_dataset_fit(project, name, service_seed_branches(project)[0][name])


@pytest.fixture(scope="module")
def fitted(tmp_path_factory):
    project = _synthetic_project(tmp_path_factory.mktemp("recipe"), False)
    dataset = project.datasets[0]
    settings = tuple(replace(s, initial_source="default") for s in dataset.parameter_settings)
    project = replace(project, datasets=(replace(dataset, parameter_settings=settings),))
    outcome = api.fit_project(project, strategy="smart")
    return prepared_single(outcome.updated_project), outcome.datasets[0].fit_result


def test_single_result_with_owned_residuals_is_reusable_only_for_other_measurements(fitted):
    prepared, result = fitted
    record = make_record(prepared, result, run_id="trial", passed=True)
    assert record is not None and record.trusted and record.evidence_complete
    assert record.quality_version == "quality-gate-v3"
    assert {"measurement_id", "source_id", "schema_version", "recorded_at"} <= set(record.source_summary)
    assert record.parameter_metadata[SINGLE_THICKNESS]["unit"] == prepared.problem.parameter_definitions[0].unit
    assert candidate_values(replace(prepared, dataset_id="renamed"), (record,)) == ()
    other = replace(record, source_summary={"measurement_id": "other"})
    assert candidate_values(prepared, (other,)) == (
        (record.record_id, {SINGLE_THICKNESS: pytest.approx(73.5, abs=0.1)}),
    )


def test_record_has_versioned_curve_summary_anonymous_source_and_utc_time(fitted):
    prepared, result = fitted
    record = make_record(prepared, result, run_id="trial", passed=True)

    assert record.matching_features["feature_version"] == 1
    assert record.matching_features["q_min"] < record.matching_features["q_max"]
    assert "fringe_scale" in record.matching_features
    assert "period_candidates" in record.matching_features
    assert record.source_summary["schema_version"] == 1
    assert record.source_summary["source_id"] == record.source_summary["measurement_id"]
    recorded_at = datetime.fromisoformat(record.source_summary["recorded_at"])
    assert recorded_at.tzinfo == UTC
    assert len(record.source_summary["source_id"].removeprefix("measurement-")) == 64


def test_candidate_range_filter_keeps_legacy_records_without_curve_features(fitted, historical):
    prepared, _ = fitted
    old_schema = replace(historical, matching_features={"noise_model": prepared.problem.config.noise_model})
    disjoint = replace(
        historical,
        record_id="disjoint",
        matching_features={
            **historical.matching_features,
            "q_min": 100.0,
            "q_max": 101.0,
        },
    )

    assert candidate_values(prepared, (disjoint, old_schema)) == (
        (old_schema.record_id, {SINGLE_THICKNESS: pytest.approx(73.5, abs=0.001)}),
    )


@pytest.mark.parametrize("count", [1_000, 10_000])
def test_candidate_deduplication_is_order_independent_for_large_history(fitted, historical, count):
    prepared, _ = fitted
    duplicate = replace(historical, record_id="duplicate", parameters=dict(historical.parameters))
    records = tuple(replace(duplicate, record_id=f"r-{index:05d}") for index in range(count))

    forward = candidate_values(prepared, records)
    backward = candidate_values(prepared, reversed(records))

    assert forward == backward
    assert len(forward) == 1


@pytest.mark.parametrize("count", [1_000, 10_000])
def test_large_history_caps_exact_objective_evaluations(fitted, historical, count, monkeypatch):
    import xrr_fitter.services.recipe_execution as execution

    prepared, _ = fitted
    definition = next(d for d in prepared.problem.parameter_definitions if d.name == SINGLE_THICKNESS)
    span = definition.upper - definition.lower
    records = tuple(
        replace(
            historical,
            record_id=f"r-{index:05d}",
            parameters={SINGLE_THICKNESS: definition.lower + span * (index + 1) / (count + 1)},
        )
        for index in range(count)
    )
    calls = []

    def objective(problem, values):
        calls.append(values)
        return float(values.get(SINGLE_THICKNESS, definition.initial))

    monkeypatch.setattr(execution, "_objective", objective)
    select_start(prepared, records)

    assert len(calls) <= 1 + 8


def test_joint_history_rejects_malformed_quality_even_with_one_matching_winner():
    record = SimpleNamespace(
        members=("a", "b"),
        quality_summary={
            "a": {"passed": True, "winner": "winner"},
            "b": {"passed": True, "winner": "winner"},
        },
    )

    assert _same_winner(record)
    record.quality_summary["b"] = {"passed": False, "winner": "winner"}

    assert not _same_winner(record)


def test_joint_record_has_versioned_anonymous_source_and_utc_time(tmp_path, monkeypatch):
    from xrr_fitter.io.fit_history import HistoryStore

    root = tmp_path / "history"
    monkeypatch.setenv("XRR_HISTORY_DIR", str(root))
    record = _seed(tmp_path, HistoryStore(root))

    assert record.quality_version == "quality-gate-v3"
    assert record.source_summary["schema_version"] == 1
    assert len(record.source_summary["source_id"]) == 64
    assert record.source_summary["measurements"]
    recorded_at = datetime.fromisoformat(record.source_summary["recorded_at"])
    assert recorded_at.utcoffset().total_seconds() == 0


def test_rejects_incomplete_unowned_and_joint_evidence(fitted):
    prepared, result = fitted
    report = result.uncertainty
    (member,) = report.member_residuals
    assert make_record(prepared, result, run_id="trial", passed=False) is None
    assert (
        make_record(prepared, replace(result, confidence=api.ConfidenceClass.UNTRUSTED), run_id="trial", passed=True)
        is None
    )
    for invalid in (
        replace(report, member_residuals=()),
        replace(report, candidate_id="other"),
        replace(report, member_residuals=(replace(member, owner_sha256="a" * 64),)),
        replace(
            report,
            bootstrap_performed=False,
            bootstrap_evidence=None,
            bootstrap_intervals=(),
            parameter_members=((api.ParameterReference("P1", SINGLE_THICKNESS),),),
        ),
    ):
        assert make_record(prepared, replace(result, uncertainty=invalid), run_id="trial", passed=True) is None
    preview = replace(prepared.problem, config=replace(prepared.problem.config, skip_profiles=True))
    assert make_record(replace(prepared, problem=preview), result, run_id="trial", passed=True) is None


def test_frozen_preview_is_never_a_formal_history_source(fitted):
    prepared, result = fitted
    preview = replace(result, execution=replace(result.execution, preview=True))
    assert make_record(prepared, preview, run_id="trial", passed=True) is None


@pytest.fixture(scope="module")
def historical(fitted):
    record = make_record(*fitted, run_id="trial", passed=True)
    return replace(record, source_summary={"measurement_id": "other"})


@pytest.mark.parametrize("source", [None, "user", "result"])
def test_does_not_replace_unknown_or_explicit_values(fitted, historical, source):
    prepared, _ = fitted
    dataset = prepared.updated_dataset
    settings = tuple(replace(s, initial_source=source) for s in dataset.parameter_settings)
    assert (
        candidate_values(
            replace(prepared, updated_dataset=replace(dataset, parameter_settings=settings)), (historical,)
        )
        == ()
    )


def test_matching_rejects_ineligible_wrong_units_and_out_of_range(fitted, historical):
    prepared, _ = fitted
    for invalid in (
        replace(historical, quality="review"),
        replace(historical, excluded=True),
        replace(historical, parameters={SINGLE_THICKNESS: 1e8}),
        replace(historical, algorithm_version="old"),
        replace(historical, quality_version="quality-gate-v1"),
        replace(historical, quality_version="quality-gate-v2"),
        replace(historical, parameter_metadata={SINGLE_THICKNESS: {"unit": "nm"}}),
    ):
        assert candidate_values(prepared, (invalid,)) == ()


def test_matching_preserves_free_thickness_but_checks_beam_material_and_locks(fitted, historical):
    prepared, _ = fitted
    dataset = prepared.updated_dataset
    changed = replace(dataset, beam=replace(dataset.beam, wavelength_a=1.2))
    assert candidate_values(replace(prepared, updated_dataset=changed), (historical,)) == ()
    structure = prepared.problem.structure
    (layer,) = structure.components
    material = api.MaterialSpec(layer.material.name, None, None, 22e-6 + 0j)
    changed = replace(structure, components=(replace(layer, material=material),))
    other = replace(prepared.problem, structure=changed)
    assert candidate_values(replace(prepared, problem=other), (historical,)) == ()
    settings = dataset.parameter_settings
    changed = replace(
        dataset, parameter_settings=(*settings[:-1], replace(settings[-1], freedom=api.ParameterFreedom.FIXED))
    )
    assert candidate_values(replace(prepared, updated_dataset=changed), (historical,)) == ()
    changed = replace(structure, components=(replace(layer, thickness_a=72.0),))
    other = replace(prepared.problem, structure=changed)
    assert candidate_values(replace(prepared, problem=other), (historical,))
