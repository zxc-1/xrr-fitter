"""Local budget, exact locked evaluations and independent joint starts."""

from dataclasses import replace

from xrr_fitter.fit.joint_solvers import SolvedJoint, poll, solve_joint
from xrr_fitter.fit.local_budget import local_stage_seed, optimizer_evidence
from xrr_fitter.fit.perturbations import bounded_perturbations


def local_budget(problem):
    budget = problem.problems[0].config.budget
    return max(budget.local_min_nfev, budget.local_nfev_per_parameter * (len(problem.global_variables) + 1))


def local_evidence(solved, origin, seed, max_nfev, *, round_index=0):
    return optimizer_evidence(origin, seed, f"{origin}-local", max_nfev, solved, round_index)


def locked_solution(problem, unit, origin, seed, cancelled, evaluate):
    poll(cancelled)
    solved = SolvedJoint(unit, evaluate(problem, unit), "no_free_parameters", 1)
    poll(cancelled)
    evidence = optimizer_evidence(origin, seed, origin, 1, solved, 0)
    return replace(solved, search_evidence=(evidence,))


def direct_solutions(problem, initial, cancelled, evaluate):
    """Suspend after the first solve until the caller requests cross-checks."""
    local = problem.problems[0]
    if not problem.global_variables:
        yield locked_solution(problem, initial, "local-0", local_stage_seed(local, "J", 0), cancelled, evaluate)
        return
    maximum = local_budget(problem)
    center = initial
    for index in range(local.config.final_seed_count):
        poll(cancelled)
        seed = local_stage_seed(local, "J", index)
        start = initial if not index else bounded_perturbations(center, 1, seed=seed, sigma=0.025)[0]
        solved = solve_joint(problem, start, maximum, cancelled)
        poll(cancelled)
        if not index:
            center = solved.unit_vector
        record = local_evidence(solved, f"local-{index}", seed, maximum)
        yield replace(solved, search_evidence=(record,))
