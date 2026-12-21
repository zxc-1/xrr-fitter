"""Objective and per-member regression checks for joint history proposals."""


def safe_change(problem, previous, proposal):
    thresholds = problem.config.confidence
    allowance = max(
        abs(previous.objective) * thresholds.equivalent_cost_fraction,
        thresholds.equivalent_cost_floor,
    )
    return proposal.valid and proposal.objective <= previous.objective + allowance


def improved(problem, baseline, best, proposal, prefits):
    if not proposal.valid or proposal.objective >= best:
        return False
    return all(
        safe_change(member, prefits.get(key, previous), current)
        for key, member, previous, current in zip(
            problem.dataset_ids,
            problem.problems,
            baseline.local_evaluations,
            proposal.local_evaluations,
            strict=True,
        )
    )
