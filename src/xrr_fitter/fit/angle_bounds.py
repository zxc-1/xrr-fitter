"""The common offset domain for compilation and data-derived starts."""

from __future__ import annotations

import numpy as np

from xrr_fitter.model.data import PreparedData


def angle_offset_bounds(data: PreparedData) -> tuple[float, float]:
    """Keep every fitted incident angle strictly positive, including the endpoint."""
    minimum_theta = float(np.min(data.two_theta_deg[data.fit_mask] / 2.0))
    positive_limit = float(np.nextafter(-minimum_theta, np.inf))
    return max(-0.1, positive_limit), 0.1
