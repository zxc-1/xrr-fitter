"""Single-dataset smart refinement orchestration."""

from __future__ import annotations

from xrr_fitter.evaluation import encode_physical_vector


def user_initial_names(prepared):
    return tuple(
        setting.name for setting in prepared.updated_dataset.parameter_settings if setting.initial_source == "user"
    )


def run_single_search(
    request,
    *,
    initials=(),
    protected_initial_names=(),
    history_hit=False,
    history_alternatives=(),
    multistart_once=False,
    checkpoint=None,
    run_skippable_search,
    run_fit_search,
    extend_refinement,
    smart_physical_starts,
    run_local_multistart_once,
    search_with_strategy,
    assess_refinement,
    values_by_name,
    **options,
):
    automatic_local = request.strategy == "smart" and not multistart_once

    def run(stage, **kwargs):
        if initials and stage.strategy == "local":
            kwargs["initials"] = initials
        return run_skippable_search(run_fit_search, stage, **kwargs)

    def extend(stage, search, **kwargs):
        if not automatic_local or not stage.problem.variables:
            return extend_refinement(stage, search, **kwargs)
        capacity = stage.problem.config.final_seed_count - 1
        if capacity < 1:
            return extend_refinement(stage, search, **kwargs)
        baseline = values_by_name(stage.problem, search.candidates[0].unit_vector)
        declared = (encode_physical_vector(stage.problem, {}),) if history_hit else ()
        historical = tuple(
            encode_physical_vector(stage.problem, dict(values))
            for _, values in history_alternatives[: capacity - len(declared)]
        )
        physical_capacity = capacity - len(declared) - len(historical)
        physical = (
            smart_physical_starts(
                stage.problem,
                baseline,
                protected_names=tuple(protected_initial_names) + tuple(name for name, _ in initials),
                limit=min(3, physical_capacity),
            )
            if physical_capacity
            else ()
        )
        original_start = encode_physical_vector(stage.problem, dict(initials))
        return extend_refinement(
            stage,
            search,
            additional_starts=(*declared, *historical, *physical),
            tried_starts=(original_start,),
            **kwargs,
        )

    if multistart_once:
        return run_local_multistart_once(request, run=run, extend=extend_refinement, **options)
    return search_with_strategy(
        request, run=run, extend=extend, assess=assess_refinement, checkpoint=checkpoint, **options
    )
