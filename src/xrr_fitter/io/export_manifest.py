"""Encode the ordered inventory of a completed run, before atomic publication.

File records are sorted by path, while dataset rows keep project order. Older
results have no execution record; their inventory rows keep the v2 shape.
"""

import json

from xrr_fitter.model.export import DatasetExportManifest, ExportFileRecord

PROJECT_SNAPSHOT_PATH = "project_snapshot.xrrproj.json"
EXPORT_MANIFEST_SCHEMA = "xrr-fitter-export-manifest-v2"
EXPORT_SCHEMA_VERSION = 2


def record_value(record: ExportFileRecord) -> dict[str, object]:
    return {"path": record.path, "size": record.size, "sha256": record.sha256}


def _dataset_row(dataset: DatasetExportManifest, execution: dict[str, object] | None) -> dict[str, object]:
    row: dict[str, object] = {"dataset_id": dataset.dataset_id, "directory": dataset.directory}
    if execution is not None:
        row["fit_execution"] = execution
    return row


def manifest_bytes(
    datasets: tuple[DatasetExportManifest, ...],
    root_files: tuple[ExportFileRecord, ...],
    executions: dict[str, dict[str, object] | None],
) -> bytes:
    files = (*root_files, *(record for dataset in datasets for record in dataset.files))
    snapshot = next(item for item in root_files if item.path == PROJECT_SNAPSHOT_PATH)
    payload = {
        "schema": EXPORT_MANIFEST_SCHEMA,
        "export_schema_version": EXPORT_SCHEMA_VERSION,
        "project_snapshot": record_value(snapshot),
        "datasets": [_dataset_row(item, executions[item.dataset_id]) for item in datasets],
        "files": [record_value(item) for item in sorted(files, key=lambda item: item.path)],
    }
    encoded = json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return (encoded + "\n").encode("utf-8")
