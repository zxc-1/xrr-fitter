"""Independent measurements of a single synthetic Mo layer for warm-start comparisons."""

import sys
from dataclasses import replace
from pathlib import Path

import xrr_fitter.api as api

ROOT = Path(__file__).resolve().parents[1]


def build_history_fixture(root: Path, measurement_seed: int, count: int = 1):
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from tests.support import automatic_recovery

    root.mkdir(parents=True, exist_ok=True)
    paths = tuple(
        automatic_recovery._write_curve(
            root / f"D{i + 1} Mo.xy",
            automatic_recovery._structure(automatic_recovery.MOLYBDENUM, 73.5),
            seed=measurement_seed + i,
            noise_decades=0.004,
            point_count=160,
        )
        for i in range(count)
    )
    batch_id = f"benchmark-history-mo-{measurement_seed}"
    project = automatic_recovery._configure(
        automatic_recovery._import_project(paths, batch_id),
        {
            "component.0.thickness_a": (70.0, 60.0, 100.0),
        },
        workers=1,
    )
    targets = []
    for dataset, path in zip(project.datasets, paths, strict=True):
        scale = 1.0 / api.import_data(path, dataset.beam).normalization
        fixed = {"instrument.scale": scale, "instrument.relative_sigma": 0.0, "instrument.background": 0.0}
        settings = tuple(
            replace(s, initial=fixed.get(s.name, s.initial), initial_source="default")
            for s in dataset.parameter_settings
        )
        project = api.set_parameter_settings(project, dataset.dataset_id, settings)
        targets.append(automatic_recovery.RecoveryTarget(dataset.dataset_id, (("component.0.thickness_a", 73.5),)))
    return automatic_recovery.RecoveryFixture(
        "history-mo",
        project,
        batch_id,
        tuple(targets),
    )
