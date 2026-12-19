"""Lab scans from 2θ = 0 with and without the direct-beam spike.

The specular part rises with the footprint to a total-reflection plateau (spill
angle 0.3° in θ) and falls at a critical edge; counts above 1e5 are recorded
through a ×100 attenuator. The optional beam is a Gaussian at the detector zero
with σ = 0.02° in 2θ, half as high as the plateau.
"""

from __future__ import annotations

import numpy as np


def zero_start_scan(direct_beam: bool, seed: int = 7) -> tuple[np.ndarray, np.ndarray]:
    angles = np.linspace(0.0, 6.0, 601)
    rate = 3e6 * np.minimum(angles / 0.6, 1.0) / (1.0 + (angles / 0.64) ** 8) + 0.3
    if direct_beam:
        rate += 1.5e6 * np.exp(-0.5 * (angles / 0.02) ** 2)
    rng = np.random.default_rng(seed)
    counts = np.where(rate > 1e5, rng.poisson(rate / 100.0) * 100.0, rng.poisson(rate)).astype(float)
    return angles, counts
