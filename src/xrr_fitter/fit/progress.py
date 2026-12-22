"""Progress publication helpers for fitting stages."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from xrr_fitter.fit.candidates import best_candidate_index
from xrr_fitter.model.fitting import FitCandidate, FitProgress
from xrr_fitter.model.progress import downsampled_preview


def emit_progress(
    callback: Callable[[FitProgress], None] | None,
    dataset_id: str | None,
    stage: str,
    completed: int,
    total: int,
    best: float,
    message: str,
    preview: FitCandidate | None = None,
    *,
    iteration: int | None = None,
    nfev: int | None = None,
    acceptance_rate: float | None = None,
    step_size: float | None = None,
) -> None:
    """Publish progress with a bounded curve when an incumbent changes.

    The solver telemetry keywords are forwarded verbatim: a stage passes only the
    counters it actually holds, and whatever it omits stays ``None`` rather than
    being inferred from the ones it did pass.
    """
    if callback is None:
        return
    axes = (None, None) if preview is None else downsampled_preview(preview.qz_a_inv, preview.model_normalized)
    callback(
        FitProgress(
            dataset_id,
            stage,
            completed,
            total,
            best,
            message,
            preview_qz_a_inv=axes[0],
            preview_model_normalized=axes[1],
            iteration=iteration,
            nfev=nfev,
            acceptance_rate=acceptance_rate,
            step_size=step_size,
        )
    )


def best_preview_candidate(
    candidates: tuple[FitCandidate, ...],
) -> FitCandidate | None:
    """Return the current incumbent used by live progress only."""
    winner = best_candidate_index(candidates)
    return None if winner is None else candidates[winner]


def preview_tracker(screened: bool) -> Callable[[FitCandidate], FitCandidate]:
    """Keep score and curve together when successive screen leaders reverse exact rank."""
    incumbent: FitCandidate | None = None

    def observe(candidate: FitCandidate) -> FitCandidate:
        nonlocal incumbent
        if not screened or incumbent is None or candidate.objective < incumbent.objective:
            incumbent = candidate
        return incumbent

    return observe


def generation_progress(
    progress: Callable[[FitProgress], None] | None,
    dataset_id: str | None,
    stage: str,
    index: int,
    total: int,
    publish: Callable[[np.ndarray], FitCandidate],
    *,
    screened: bool,
) -> Callable[[np.ndarray, float, int, int], None] | None:
    """Bind tracking to one DE launch. Never expose its trial energies as full scores."""
    if progress is None:
        return None
    preview_for = preview_tracker(screened)
    label = "launch" if stage == "B" else "seed"

    def report(unit: np.ndarray, cost: float, generation: int, nfev: int) -> None:
        preview = preview_for(publish(unit))
        emit_progress(
            progress,
            dataset_id,
            stage,
            index + 1,
            total,
            preview.objective if screened else cost,
            f"DE generation ({label} {index + 1})",
            preview,
            iteration=generation,
            nfev=nfev,
        )

    return report
