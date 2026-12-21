"""Optional process-local instrumentation for the offline fitting benchmark.

One native call is one array evaluation, including any adaptive quadrature
inside the compiled function. Elapsed intervals on different threads overlap;
only their union is a wall time. Never use this probe in a live application.
"""

from collections import Counter, defaultdict
from contextlib import ExitStack, contextmanager
from dataclasses import replace
from functools import wraps
from threading import Lock
from time import monotonic
from unittest.mock import patch

from xrr_fitter.analysis import report
from xrr_fitter.fit import adaptive_review, global_search, joint_pipeline, joint_solvers, local_search, pipeline
from xrr_fitter.physics import _kernel
from xrr_fitter.services import fitting, recipe_execution
from xrr_fitter.services.fitting_phases import joint_execution

NATIVE = ("parratt_reflectivity", "parratt_jacobian", "smear_parratt", "smear_parratt_jacobian")
PHASES = (
    (recipe_execution, "_read", "history_read"),
    (recipe_execution, "_objective", "history_score"),
    (recipe_execution, "select_start", "history_select"),
    (recipe_execution, "publish", "history_write"),
    (local_search, "least_squares", "single_least_squares"),
    (joint_solvers, "least_squares", "joint_least_squares"),
    (global_search, "differential_evolution", "single_de"),
    (joint_solvers, "differential_evolution", "joint_de"),
    (adaptive_review, "review_on_grids", "review"),
    (pipeline, "run_direct_refinement", "local"),
    (pipeline, "cross_check", "multistart"),
    (pipeline, "_advance_stage_a", "A"),
    (pipeline, "_stage_outcome", "stage"),
    (joint_pipeline, "_initial_joint_run", "joint_A"),
    (joint_pipeline, "_run_joint_stage", "joint_stage"),
    (joint_pipeline, "_run_stage_e_prefix", "joint_E"),
    (fitting, "_run_single_search", "single_search"),
    (fitting, "_run_joint_search", "joint_search"),
    (fitting, "_custom_joint_start", "custom_joint_start"),
    (fitting, "consensus_joint_vector", "joint_consensus"),
    (fitting, "fit_automatic_prepared_dataset", "automatic_point"),
    (joint_execution, "_isolated_retry_result", "isolated_retry"),
    (fitting, "continue_joint_search", "joint_continuation"),
    (fitting, "continue_local_search", "single_continuation"),
    (fitting, "refine_count_search", "count_refit"),
    (fitting, "run_analysis", "analysis"),
    (fitting, "_analyze_joint_searches", "joint_analysis"),
    (fitting, "_joint_profiles", "joint_profiles"),
    (fitting, "_joint_bootstrap", "joint_bootstrap"),
    (report, "build_problem_profiles", "profiles"),
    (report, "bootstrap_problem_local", "bootstrap"),
)


def _span(intervals):
    end = wall = total = 0.0
    for start, finish in sorted(intervals):
        total += finish - start
        wall += max(0.0, finish - max(end, start))
        end = max(end, finish)
    return {"wall_seconds": wall, "summed_seconds": total, "overlap_seconds": total - wall}


def _label(key, args):
    if key == "stage":
        return args[1]
    if key == "joint_stage":
        return f"joint_{args[3]}"
    return key


class FitProbe:
    def __init__(self):
        self.native = Counter(dict.fromkeys(NATIVE, 0))
        self.reuses = 0
        self.intervals = defaultdict(list)
        self.lock = Lock()

    def native_hook(self, name):
        original = getattr(_kernel, name)

        @wraps(original)
        def evaluate(*args, **kwargs):
            with self.lock:
                self.native[name] += 1
            return original(*args, **kwargs)

        return evaluate

    def phase_hook(self, original, key):
        @wraps(original)
        def timed(*args, **kwargs):
            label = _label(key, args)
            start = monotonic()
            try:
                result = original(*args, **kwargs)
            finally:
                end = monotonic()
                with self.lock:
                    self.intervals[label].append((start, end))
            if label == "review":
                with self.lock:
                    self.reuses += sum(review.full_reuses for review in result.reviews)
            return result

        return timed

    def attach(self, sample):
        calls = {key: 0 for _, _, key in PHASES if key not in {"stage", "joint_stage"}}
        calls.update({k: len(v) for k, v in self.intervals.items()})
        spans = {k: _span(v) for k, v in self.intervals.items()}
        return replace(
            sample,
            forward_evaluations=sum(self.native.values()),
            cache_reuses=self.reuses,
            observed_work={"native_calls": dict(self.native), "calls": calls, "spans": spans},
        )


@contextmanager
def observe_work(enabled):
    if not enabled:
        yield None
        return
    probe = FitProbe()
    with ExitStack() as stack:
        for name in NATIVE:
            stack.enter_context(patch.object(_kernel, name, probe.native_hook(name)))
        for module, name, label in PHASES:
            stack.enter_context(patch.object(module, name, probe.phase_hook(getattr(module, name), label)))
        yield probe


class FitProgressLog:
    def __init__(self, started, clock):
        self.started = started
        self.clock = clock
        self.events = []
        self.observations = []
        self.first_completed_curve = None

    def __call__(self, event):
        self.events.append(event)
        stage = getattr(event, "stage", None)
        if not isinstance(stage, str) or not stage:
            return
        now = self.clock()
        self.observations.append((stage, now))
        if self.first_completed_curve is None and _completed_curve(event):
            self.first_completed_curve = now - self.started


def _completed_curve(event):
    return (
        event.stage == "local"
        and getattr(event, "preview_model_normalized", None) is not None
        and event.total > 0
        and event.completed == event.total
    )
