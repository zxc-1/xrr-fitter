"""Sample geometric spill angles without restricting their physical domain."""

from __future__ import annotations

import numpy as np

from xrr_fitter.model.instrument import acquisition_angle_scale


def footprint_acquisition_candidates(data):
    """Cover the measurable angular range at no more than an octave per step."""
    spacing, maximum = acquisition_angle_scale(data.two_theta_deg, data.import_angle_offset_deg)
    count = max(2, int(np.ceil(np.log2(maximum / spacing))) + 1)
    return tuple(float(value) for value in np.geomspace(spacing, maximum, count))


def footprint_population(problem, full_data, centers, build, center_rows):
    """Construct proposals in log1p angle, then restore the compiled unit axis.

    The persisted transform and optimizer domain remain unchanged. Each seeded
    center is copied exactly; other axes retain the caller's original draws.
    """
    index = next(
        (
            index
            for index, variable in enumerate(problem.variables)
            if variable.name == "instrument.footprint_spill_angle_deg"
        ),
        None,
    )
    if index is None:
        return build(centers)
    definition = problem.parameter_definitions[problem.variables[index].parameter_index]
    if definition.transform != "linear":
        raise ValueError("footprint proposals require the compiled linear angle coordinate")
    spacing, _maximum = acquisition_angle_scale(full_data.two_theta_deg, full_data.import_angle_offset_deg)
    lower, upper = definition.lower, definition.upper
    start = np.log1p(lower / spacing)
    span = np.log1p(upper / spacing) - start
    proposed = []
    for center in centers:
        row = np.array(center, copy=True)
        row[index] = (np.log1p((lower + row[index] * (upper - lower)) / spacing) - start) / span
        proposed.append(row)
    population = np.array(build(tuple(proposed)), copy=True)
    angle = spacing * np.expm1(start + span * population[:, index])
    population[:, index] = np.clip((angle - lower) / (upper - lower), 0.0, 1.0)
    for row, center in zip(center_rows, centers, strict=True):
        population[row] = center
    population.setflags(write=False)
    return population
