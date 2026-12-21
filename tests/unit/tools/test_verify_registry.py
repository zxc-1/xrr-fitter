from __future__ import annotations

from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def _commands(module) -> tuple[tuple[str, ...], ...]:
    return tuple(command for mode in module.MODE_REGISTRY.values() for command in mode.commands)


def _registered_test_owners(module) -> dict[str, set[str]]:
    owners: defaultdict[str, set[str]] = defaultdict(set)
    for mode_name, mode in module.MODE_REGISTRY.items():
        for command in mode.commands:
            for token in command:
                path = ROOT / token
                if path.is_dir():
                    files = path.rglob("test_*.py")
                elif path.is_file() and path.match("test_*.py"):
                    files = (path,)
                else:
                    continue
                for file in files:
                    owners[file.relative_to(ROOT).as_posix()].add(mode_name)
    return dict(owners)


def _expected_registry(module) -> dict[str, tuple[tuple[str, ...], ...]]:
    pytest_prefix = module.PYTEST_PREFIX
    return {
        "quality": (
            (
                module.PYTHON,
                "tools/check_radon.py",
                "--output",
                f"{module.REPORT}/radon.json",
            ),
            (
                module.PYTHON,
                "tools/lock_windows_environment.py",
                "--check",
                "requirements-windows-x64-py312.lock",
            ),
            pytest_prefix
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
        ),
        "tools": (pytest_prefix + ("tests/unit/tools", "-q"),),
        "unit": (
            pytest_prefix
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
        ),
        "gui": (
            pytest_prefix
            + (
                "tests/gui",
                "tests/integration/test_gui_project_workflow.py",
                "tests/integration/test_gui_automatic_workflow.py",
                "tests/integration/test_gui_synthetic_xy_workflow.py",
                "tests/integration/test_gui_filename_batch_workflow.py",
                "-q",
            ),
        ),
        "integration": (
            pytest_prefix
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
        ),
        "spawn": (pytest_prefix + ("tests/integration/test_process_workers.py", "-q"),),
        "regression": (
            pytest_prefix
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
        ),
        "default-import": (pytest_prefix + ("tests/acceptance/test_default_import_recovery.py", "-q"),),
        "manual-recovery": (pytest_prefix + ("tests/acceptance/test_documented_manual_recovery.py", "-q"),),
        "statistical": (pytest_prefix + ("tests/acceptance/test_synthetic_recovery_corpus.py", "-q"),),
        "approved-data": (
            pytest_prefix + ("tests/acceptance/test_real_data_workflows.py", "-q"),
            pytest_prefix + ("tests/acceptance/test_gui_real_data_workflows.py", "-q"),
        ),
        "distribution": (
            (
                module.PYTHON,
                "tools/locked_closure.py",
                "--repo-root",
                module.ROOT,
            ),
            (
                module.PYTHON,
                "tools/verify_distribution.py",
                "--repo-root",
                module.ROOT,
                "--report-dir",
                module.REPORT,
                "--artifact-dir",
                module.ARTIFACT,
            ),
        ),
        "identity": (
            (
                module.PYTHON,
                "tools/release_identity.py",
                "build",
                "--repo-root",
                module.ROOT,
                "--report-dir",
                module.REPORT,
                "--artifact-dir",
                module.ARTIFACT,
                "--artifact-manifest",
                module.ARTIFACT_MANIFEST,
            ),
            (
                module.PYTHON,
                "tools/release_identity.py",
                "validate",
                "--repo-root",
                module.ROOT,
                "--release-identity",
                f"{module.REPORT}/release-identity.json",
                "--artifact-dir",
                module.ARTIFACT,
                "--artifact-manifest",
                module.ARTIFACT_MANIFEST,
            ),
        ),
        "coverage": (
            (
                module.PYTHON,
                "tools/audit_reports.py",
                "coverage",
                "--repo-root",
                module.ROOT,
                "--report-dir",
                f"{module.REPORT}/audit",
            ),
        ),
        "typing": (
            (
                module.PYTHON,
                "tools/audit_reports.py",
                "typing",
                "--repo-root",
                module.ROOT,
                "--report-dir",
                f"{module.REPORT}/audit",
            ),
        ),
        "advisories": (
            (
                module.PYTHON,
                "tools/audit_reports.py",
                "advisories",
                "--repo-root",
                module.ROOT,
                "--report-dir",
                f"{module.REPORT}/audit",
            ),
        ),
        "release": (),
        "preflight": (),
    }


def test_registry_is_exact_for_completed_suites(load_tool_module) -> None:
    module = load_tool_module("verify")
    observed = {name: mode.commands for name, mode in module.MODE_REGISTRY.items()}
    assert observed == _expected_registry(module)
    assert module.RELEASE_ORDER == (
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


def test_every_test_module_belongs_to_exactly_one_mode(load_tool_module) -> None:
    module = load_tool_module("verify_registry")
    expected = {path.relative_to(ROOT).as_posix() for path in (ROOT / "tests").rglob("test_*.py")}
    owners = _registered_test_owners(module)
    observed = set(owners)
    duplicates = {path: modes for path, modes in owners.items() if len(modes) != 1}

    assert (expected - observed, observed - expected, duplicates) == (set(), set(), {})


def test_registry_uses_nonempty_argument_vectors(load_tool_module) -> None:
    module = load_tool_module("verify")
    for mode in module.MODE_REGISTRY.values():
        assert all(isinstance(command, tuple) and command for command in mode.commands)
        assert all(not isinstance(command, str) for command in mode.commands)


def test_every_pytest_command_uses_outcome_plugin(load_tool_module) -> None:
    module = load_tool_module("verify")
    pytest_commands = [command for command in _commands(module) if "pytest" in command]
    assert pytest_commands
    assert all("tests.outcome_gate" in command for command in pytest_commands)


def test_every_pytest_command_uses_importlib_mode(load_tool_module) -> None:
    module = load_tool_module("verify")
    pytest_commands = [command for command in _commands(module) if "pytest" in command]
    assert pytest_commands
    assert all("--import-mode=importlib" in command for command in pytest_commands)


def test_pytest_prefix_declares_importlib_mode_once(load_tool_module) -> None:
    module = load_tool_module("verify")
    assert module.PYTEST_PREFIX.count("--import-mode=importlib") == 1
