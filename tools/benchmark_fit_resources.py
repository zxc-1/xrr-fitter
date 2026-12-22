"""Grade formal observations only. Never truncate the optimizer or re-rank solutions."""


def _remaining(limit, observed, exceeded, violations):
    if limit is None:
        return None
    if observed is None:
        violations.append("process_rss_unavailable")
        return None
    if observed > limit:
        violations.append(exceeded)
    return max(0, limit - observed)


def _check_resources(run, wall_limit, rss_limit):
    violations = []
    seconds = _remaining(wall_limit, run["elapsed_seconds"], "wall_timeout", violations)
    rss = _remaining(rss_limit, run["process_peak_rss_bytes"], "process_rss_exceeded", violations)
    return {
        "status": "incomplete" if violations else "within_budget",
        "violations": violations,
        "remaining_seconds": seconds,
        "remaining_rss_bytes": rss,
    }


def assess_resources(report, wall_seconds, rss_mib):
    if wall_seconds is None and rss_mib is None:
        return
    rss_limit = rss_mib * 1024**2 if rss_mib is not None else None
    for run in report["runs"]:
        run["resources"] = _check_resources(run, wall_seconds, rss_limit)
    report["resource_budget"] = {
        "wall_seconds": wall_seconds,
        "process_peak_rss_bytes": rss_limit,
        "failed_samples": sum(bool(run["resources"]["violations"]) for run in report["runs"]),
    }
