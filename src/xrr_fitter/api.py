"""The complete supported Python API for XRR project workflows."""

from __future__ import annotations

from functools import wraps

from xrr_fitter.model.analysis import (
    ConfidenceClass,
    FitResult,
    McmcConfig,
    McmcReport,
    ParameterProfile,
    SldUncertaintyBands,
    StructureEvidence,
    UncertaintyReport,
)
from xrr_fitter.model.automation import (
    AutomaticDatasetSummary,
    AutomaticLayerResult,
    AutomaticResultSummary,
    AutomaticRole,
    AutomaticStatus,
    DatasetAutomation,
    ImportBatchPreview,
    ImportFailure,
    ImportFilePreview,
    LayerUniformitySummary,
    MeasurementPreset,
)
from xrr_fitter.model.data import AngleConventionEvidence, BeamSpec, DataColumnMapping, PreparedData
from xrr_fitter.model.export import DEFAULT_FORMATS, ExportFormat, ExportManifest, ExportPlan
from xrr_fitter.model.fit_history import FitHistoryRecord
from xrr_fitter.model.fitting import FitConfig, FitProgress
from xrr_fitter.model.instrument import InstrumentSpec
from xrr_fitter.model.operations import (
    FitReadiness,
    OperationError,
    OperationEvent,
    ProjectFitResult,
    ProjectImportResult,
)
from xrr_fitter.model.parameters import (
    ConstraintNode,
    ConstraintRule,
    JointFitLayout,
    ParameterDefinition,
    ParameterFreedom,
    ParameterPrior,
    ParameterReference,
    ParameterSetting,
    PriorSpec,
    SharingRule,
)
from xrr_fitter.model.project import (
    DatasetProject,
    OxideDecision,
    ProjectUiState,
    ProjectValidation,
    ScalePriorState,
    SourceUpdatePreview,
    ValidationIssue,
    XrrProject,
)
from xrr_fitter.model.structure import (
    DriftSpec,
    GradientLayerSpec,
    InterfaceTransition,
    LayerSpec,
    MaterialSpec,
    OxideSuggestion,
    PeriodicBlock,
    StructureSpec,
    TransitionBranch,
)
from xrr_fitter.services.datasets import (
    add_dataset,
    detect_angle_convention,
    detect_wavelength,
    import_data,
    import_dataset_batch,
    preview_import_batch,
    preview_source_update,
    remove_dataset,
)
from xrr_fitter.services.datasets import (
    set_fit_mask as _set_fit_mask,
)
from xrr_fitter.services.datasets import (
    set_instrument as _set_instrument,
)
from xrr_fitter.services.exports import describe_export_plan, export_result
from xrr_fitter.services.fit_history import (
    delete_fit_history,
    exclude_fit_history,
    fit_history_configured,
    list_fit_history,
    rebuild_fit_history_index,
)
from xrr_fitter.services.fitting import (
    _reconcile_parameter_sidecars,
    fit_automatically,
    fit_project,
    preflight_automatic_fit,
    preflight_fit,
    run_mcmc,
    sld_uncertainty_bands,
)
from xrr_fitter.services.materials import INITIAL_DENSITIES_G_CM3
from xrr_fitter.services.parameters import (
    _reconcile_parameter_relationships,
    accept_source_update,
    describe_parameters,
    set_constraint_rules,
    set_parameter_priors,
    set_parameter_settings,
    set_sharing_rules,
    validate_constraint_rules,
    validate_parameter_priors,
    validate_parameter_settings,
    validate_sharing_rules,
)
from xrr_fitter.services.periodic_templates import bind_periodic_template
from xrr_fitter.services.projects import (
    clear_fit_results,
    describe_joint_layout,
    inspect_sources,
    load_project,
    new_project,
    save_project,
    select_active_dataset,
    select_candidate,
    set_batch_mode,
    set_dock_state,
    set_expert_mode,
    set_fit_config,
    set_workspace_state,
)
from xrr_fitter.services.results import summarize_automatic_results
from xrr_fitter.services.structures import (
    accept_oxide_suggestion,
    analyze_structure,
    nominal_reflectivity,
    record_oxide_decision,
    set_structure,
    sld_nominal_profile,
    suggest_oxide_layers,
    validate_structure,
)
from xrr_fitter.services.workers import (
    OperationJob,
    start_automatic_fit_job,
    start_fit_job,
    start_mcmc_job,
)


@wraps(_set_fit_mask)
def set_fit_mask(project, dataset_id, mask):
    """Persist a fit mask and reconcile all declaration-bound sidecars."""
    return _reconcile_parameter_relationships(
        _reconcile_parameter_sidecars(
            _set_fit_mask(project, dataset_id, mask),
            dataset_id,
        )
    )


def set_instrument(
    project: XrrProject,
    dataset_id: str,
    instrument: InstrumentSpec,
) -> XrrProject:
    """Persist an instrument and reconcile all declaration-bound sidecars."""
    return _reconcile_parameter_relationships(
        _reconcile_parameter_sidecars(
            _set_instrument(project, dataset_id, instrument),
            dataset_id,
        )
    )


__all__ = (
    "AngleConventionEvidence",
    "AutomaticDatasetSummary",
    "AutomaticLayerResult",
    "AutomaticResultSummary",
    "AutomaticRole",
    "AutomaticStatus",
    "BeamSpec",
    "ConfidenceClass",
    "ConstraintNode",
    "ConstraintRule",
    "DEFAULT_FORMATS",
    "DataColumnMapping",
    "DatasetAutomation",
    "DatasetProject",
    "DriftSpec",
    "ExportFormat",
    "ExportManifest",
    "ExportPlan",
    "FitConfig",
    "FitHistoryRecord",
    "FitProgress",
    "FitReadiness",
    "FitResult",
    "GradientLayerSpec",
    "ImportBatchPreview",
    "ImportFilePreview",
    "ImportFailure",
    "INITIAL_DENSITIES_G_CM3",
    "InstrumentSpec",
    "InterfaceTransition",
    "JointFitLayout",
    "LayerSpec",
    "LayerUniformitySummary",
    "MaterialSpec",
    "MeasurementPreset",
    "McmcConfig",
    "McmcReport",
    "OperationError",
    "OperationEvent",
    "OperationJob",
    "OxideDecision",
    "OxideSuggestion",
    "ParameterDefinition",
    "ParameterFreedom",
    "ParameterPrior",
    "ParameterProfile",
    "ParameterReference",
    "ParameterSetting",
    "PeriodicBlock",
    "PreparedData",
    "PriorSpec",
    "ProjectFitResult",
    "ProjectImportResult",
    "ProjectUiState",
    "ProjectValidation",
    "ScalePriorState",
    "SharingRule",
    "SldUncertaintyBands",
    "SourceUpdatePreview",
    "StructureEvidence",
    "StructureSpec",
    "TransitionBranch",
    "UncertaintyReport",
    "ValidationIssue",
    "XrrProject",
    "accept_oxide_suggestion",
    "accept_source_update",
    "add_dataset",
    "analyze_structure",
    "bind_periodic_template",
    "clear_fit_results",
    "delete_fit_history",
    "describe_export_plan",
    "describe_joint_layout",
    "describe_parameters",
    "detect_angle_convention",
    "detect_wavelength",
    "exclude_fit_history",
    "export_result",
    "fit_history_configured",
    "fit_project",
    "fit_automatically",
    "import_data",
    "import_dataset_batch",
    "inspect_sources",
    "list_fit_history",
    "load_project",
    "new_project",
    "nominal_reflectivity",
    "preflight_fit",
    "preflight_automatic_fit",
    "preview_import_batch",
    "preview_source_update",
    "rebuild_fit_history_index",
    "record_oxide_decision",
    "remove_dataset",
    "run_mcmc",
    "save_project",
    "select_active_dataset",
    "select_candidate",
    "set_batch_mode",
    "set_constraint_rules",
    "set_dock_state",
    "set_expert_mode",
    "set_fit_config",
    "set_fit_mask",
    "set_instrument",
    "set_parameter_priors",
    "set_parameter_settings",
    "set_sharing_rules",
    "set_structure",
    "set_workspace_state",
    "sld_nominal_profile",
    "sld_uncertainty_bands",
    "start_fit_job",
    "start_automatic_fit_job",
    "start_mcmc_job",
    "suggest_oxide_layers",
    "summarize_automatic_results",
    "validate_constraint_rules",
    "validate_parameter_priors",
    "validate_parameter_settings",
    "validate_sharing_rules",
    "validate_structure",
)
