"""Immutable command registry for repository verification modes."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

PYTHON = "{python}"
REPORT = "{report}"
ROOT = "{root}"
ARTIFACT = "{artifact}"
ARTIFACT_MANIFEST = "{artifact_manifest}"


@dataclass(frozen=True)
class Mode:
    commands: tuple[tuple[str, ...], ...]


PYTEST_PREFIX = (
    PYTHON,
    "-m",
    "pytest",
    "-o",
    "addopts=",
    "--import-mode=importlib",
    "--strict-config",
    "--strict-markers",
    "-p",
    "no:cacheprovider",
    "-p",
    "tests.outcome_gate",
    "--basetemp",
    f"{REPORT}/pytest-tmp",
)

MODE_REGISTRY: Mapping[str, Mode] = {
    "quality": Mode(
        (
            (PYTHON, "tools/check_radon.py", "--output", f"{REPORT}/radon.json"),
            (
                PYTHON,
                "tools/lock_windows_environment.py",
                "--check",
                "requirements-windows-x64-py312.lock",
            ),
            PYTEST_PREFIX
            + (
                "tests/architecture/test_dependency_rules.py",
                "tests/architecture/test_model_dependency_rules.py",
                "tests/architecture/test_evaluation_boundary.py",
                "tests/architecture/test_naming_rules.py",
                "tests/architecture/test_public_api.py",
                "tests/architecture/test_distribution.py",
                "tests/architecture/test_pr_verify_workflow.py",
                "tests/architecture/test_windows_executable_workflow.py",
                "tests/architecture/test_quality_gate.py",
                "tests/architecture/test_macos_setup_action.py",
                "tests/architecture/test_release_workflow.py",
                "tests/architecture/test_removed_legacy_modules.py",
                "-q",
            ),
        )
    ),
    "tools": Mode((PYTEST_PREFIX + ("tests/unit/tools", "-q"),)),
    "unit": Mode(
        (
            PYTEST_PREFIX
            + (
                "tests/unit/model",
                "tests/unit/io",
                "tests/unit/physics",
                "tests/unit/test_constraint_evaluation.py",
                "tests/unit/test_constraint_roughness_matrix.py",
                "tests/unit/test_core_type_contracts.py",
                "tests/unit/test_evaluation.py",
                "tests/unit/test_evaluation_dynamic_roughness.py",
                "tests/unit/test_evaluation_gradients.py",
                "tests/unit/test_evaluation_instrument_jacobian.py",
                "tests/unit/test_evaluation_prior_extremes.py",
                "tests/unit/test_evaluation_prior_mapping.py",
                "tests/unit/test_evaluation_priors.py",
                "tests/unit/test_evaluation_resolution_qz.py",
                "tests/unit/test_evaluation_solver_loss.py",
                "tests/unit/test_evaluation_solver_system.py",
                "tests/unit/test_evaluation_transitions.py",
                "tests/unit/fit",
                "tests/unit/analysis",
                "tests/unit/services",
                "tests/unit/cli",
                "-q",
            ),
        )
    ),
    "gui": Mode(
        (
            PYTEST_PREFIX
            + (
                "tests/gui",
                "tests/integration/test_gui_project_workflow.py",
                "tests/integration/test_gui_automatic_workflow.py",
                "tests/integration/test_gui_synthetic_xy_workflow.py",
                "tests/integration/test_gui_filename_batch_workflow.py",
                "-q",
            ),
        )
    ),
    "integration": Mode(
        (
            PYTEST_PREFIX
            + (
                "tests/integration/test_entrypoints.py",
                "tests/integration/test_project_roundtrip.py",
                "tests/integration/test_automatic_publication_roundtrip.py",
                "tests/integration/test_single_fit_workflow.py",
                "tests/integration/test_joint_fit_workflow.py",
                "tests/integration/test_batch_resume.py",
                "tests/integration/test_export_workflow.py",
                "tests/integration/test_export_parameter_members.py",
                "tests/integration/test_locked_fit_workflow.py",
                "tests/integration/test_cli_workflow.py",
                "tests/integration/test_cli_fit_strategy.py",
                "tests/integration/test_cli_fit_evidence.py",
                "tests/integration/test_fit_rollback.py",
                "tests/integration/test_preview_to_formal.py",
                "tests/integration/test_documented_example_workflow.py",
                "-q",
            ),
        )
    ),
    "spawn": Mode((PYTEST_PREFIX + ("tests/integration/test_process_workers.py", "-q"),)),
    "regression": Mode(
        (
            PYTEST_PREFIX
            + (
                "tests/regression/test_numerical_reference.py",
                "tests/regression/test_orso_validation.py",
                "tests/regression/test_recovery_metrics.py",
                "tests/regression/test_profile_basin_regressions.py",
                "tests/regression/test_poisson_local_precision.py",
                "tests/regression/test_poisson_two_stage_refit.py",
                "tests/regression/test_automatic_recovery.py",
                "tests/acceptance/test_stack_drift.py",
                "-q",
            ),
        )
    ),
    "default-import": Mode((PYTEST_PREFIX + ("tests/acceptance/test_default_import_recovery.py", "-q"),)),
    "manual-recovery": Mode((PYTEST_PREFIX + ("tests/acceptance/test_documented_manual_recovery.py", "-q"),)),
    "statistical": Mode((PYTEST_PREFIX + ("tests/acceptance/test_synthetic_recovery_corpus.py", "-q"),)),
    "approved-data": Mode(
        (
            PYTEST_PREFIX + ("tests/acceptance/test_real_data_workflows.py", "-q"),
            PYTEST_PREFIX + ("tests/acceptance/test_gui_real_data_workflows.py", "-q"),
        )
    ),
    "distribution": Mode(
        (
            (
                PYTHON,
                "tools/locked_closure.py",
                "--repo-root",
                ROOT,
            ),
            (
                PYTHON,
                "tools/verify_distribution.py",
                "--repo-root",
                ROOT,
                "--report-dir",
                REPORT,
                "--artifact-dir",
                ARTIFACT,
            ),
        )
    ),
    "identity": Mode(
        (
            (
                PYTHON,
                "tools/release_identity.py",
                "build",
                "--repo-root",
                ROOT,
                "--report-dir",
                REPORT,
                "--artifact-dir",
                ARTIFACT,
                "--artifact-manifest",
                ARTIFACT_MANIFEST,
            ),
            (
                PYTHON,
                "tools/release_identity.py",
                "validate",
                "--repo-root",
                ROOT,
                "--release-identity",
                f"{REPORT}/release-identity.json",
                "--artifact-dir",
                ARTIFACT,
                "--artifact-manifest",
                ARTIFACT_MANIFEST,
            ),
        )
    ),
    "coverage": Mode(
        ((PYTHON, "tools/audit_reports.py", "coverage", "--repo-root", ROOT, "--report-dir", f"{REPORT}/audit"),)
    ),
    "typing": Mode(
        ((PYTHON, "tools/audit_reports.py", "typing", "--repo-root", ROOT, "--report-dir", f"{REPORT}/audit"),)
    ),
    "advisories": Mode(
        ((PYTHON, "tools/audit_reports.py", "advisories", "--repo-root", ROOT, "--report-dir", f"{REPORT}/audit"),)
    ),
    "release": Mode(()),
    "preflight": Mode(()),
}

RELEASE_ORDER = (
    "quality",
    "tools",
    "unit",
    "integration",
    "gui",
    "spawn",
    "regression",
    "statistical",
    "distribution",
    "identity",
)
