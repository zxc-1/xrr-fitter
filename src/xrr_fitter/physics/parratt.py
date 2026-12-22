"""Stable ordinary and periodic Parratt reflectivity."""

from __future__ import annotations

import hashlib
import os
import pkgutil
import sys
import sysconfig
import tempfile
from functools import cache
from pathlib import Path

import numpy as np

import xrr_fitter.physics as _physics_pkg
from xrr_fitter.model.slab_stack import SlabStack


def _kernel_filename() -> str:
    suffix = sysconfig.get_config_var("EXT_SUFFIX") or (".pyd" if os.name == "nt" else ".so")
    return f"_kernel{suffix}"


def _staged_physics_dirs() -> tuple[Path, ...]:
    dirs: list[Path] = []
    env_stage = os.environ.get("XRR_KERNEL_STAGE")
    if env_stage:
        dirs.append(Path(env_stage) / "xrr_fitter" / "physics")
    kernel_src = Path(__file__).with_name("_kernel.c")
    if kernel_src.is_file():
        payload = kernel_src.read_bytes() + sys.version.encode("utf-8") + sys.executable.encode("utf-8")
        digest = hashlib.sha256(payload).hexdigest()[:20]
        dirs.append(Path(tempfile.gettempdir()) / f"xrr-kernel-stage-{digest}" / "xrr_fitter" / "physics")
    return tuple(dirs)


def _extend_physics_path() -> None:
    root_pkg = sys.modules.get("xrr_fitter")
    if root_pkg is not None and hasattr(root_pkg, "__path__"):
        root_pkg.__path__ = pkgutil.extend_path(root_pkg.__path__, root_pkg.__name__)
    _physics_pkg.__path__ = pkgutil.extend_path(_physics_pkg.__path__, _physics_pkg.__name__)
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        frozen_dir = str(Path(meipass) / "xrr_fitter" / "physics")
        if frozen_dir not in _physics_pkg.__path__:
            _physics_pkg.__path__.append(frozen_dir)
        return
    filename = _kernel_filename()
    if any((Path(entry) / filename).is_file() for entry in _physics_pkg.__path__):
        return
    for candidate in _staged_physics_dirs():
        if (candidate / filename).is_file() and str(candidate) not in _physics_pkg.__path__:
            _physics_pkg.__path__.append(str(candidate))
            return


_extend_physics_path()
from xrr_fitter.physics import _kernel  # noqa: E402

BRANCH_EPSILON_A2 = 1e-36


def _validated_qz(qz_a_inv: np.ndarray) -> np.ndarray:
    qz = np.asarray(qz_a_inv, dtype=float)
    if np.any(~np.isfinite(qz)) or np.any(qz < 0.0):
        raise ValueError("qz_a_inv must be finite and nonnegative")
    return qz


def select_decaying_branch(wavevectors: np.ndarray) -> np.ndarray:
    """Select roots with negative imaginary part and nonnegative real ties."""
    selected = np.array(wavevectors, dtype=np.complex128, copy=True)
    flip = (selected.imag > 0.0) | ((selected.imag == 0.0) & (selected.real < 0.0))
    selected[flip] *= -1.0
    return selected


def layer_kz(qz_a_inv: np.ndarray, sld_a2: np.ndarray) -> np.ndarray:
    """Return branch-stable wave vectors relative to the fronting SLD."""
    qz = _validated_qz(qz_a_inv).ravel()
    sld = np.asarray(sld_a2, dtype=np.complex128)
    if sld.ndim != 1 or sld.size == 0 or np.any(~np.isfinite(sld.real)) or np.any(~np.isfinite(sld.imag)):
        raise ValueError("SLD must be a nonempty finite vector")
    return _layer_wavevectors(qz, sld)


def _layer_wavevectors(qz: np.ndarray, sld: np.ndarray) -> np.ndarray:
    """Calculate finite wavevectors from validated query and medium arrays."""
    relative = (sld - sld[0]).copy()
    relative.imag[relative.imag == 0.0] = BRANCH_EPSILON_A2
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        # A contiguous query axis lets each interface operate on dense vectors.
        # Keep the public (query, medium) shape as a view of that storage.
        radicand = (qz[None, :] / 2.0) ** 2 - 4.0 * np.pi * relative[:, None]
        wavevectors = select_decaying_branch(np.sqrt(radicand.astype(np.complex128)))
    if np.any(~np.isfinite(wavevectors.real)) or np.any(~np.isfinite(wavevectors.imag)):
        raise FloatingPointError("nonfinite layer wavevectors")
    return wavevectors.T


def _validated_wavevectors(kz: np.ndarray) -> np.ndarray:
    wavevectors = np.asarray(kz, dtype=np.complex128)
    if (
        wavevectors.ndim != 2
        or wavevectors.shape[1] < 2
        or np.any(~np.isfinite(wavevectors.real))
        or np.any(~np.isfinite(wavevectors.imag))
    ):
        raise ValueError("wavevectors must be a finite two-dimensional array with at least two media")
    return wavevectors


def _validated_roughness(roughness_a: np.ndarray, medium_count: int) -> np.ndarray:
    roughness = np.asarray(roughness_a, dtype=float)
    if roughness.shape != (medium_count - 1,) or np.any(~np.isfinite(roughness)) or np.any(roughness < 0.0):
        raise ValueError("roughness must be a finite nonnegative vector matching the interfaces")
    return roughness


def fresnel_interfaces(kz: np.ndarray, roughness_a: np.ndarray) -> np.ndarray:
    """Return exact Nevot-Croce corrected Fresnel amplitudes."""
    wavevectors = _validated_wavevectors(kz)
    roughness = _validated_roughness(roughness_a, wavevectors.shape[1])
    return _fresnel_amplitudes(wavevectors, roughness)


def _fresnel_amplitudes(wavevectors: np.ndarray, roughness: np.ndarray) -> np.ndarray:
    """Retain arithmetic failure checks without repeating input validation."""
    upper = wavevectors[:, :-1]
    lower = wavevectors[:, 1:]
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        denominator = upper + lower
        if np.any(denominator == 0.0):
            raise FloatingPointError("zero Fresnel denominator")
        reflection = (upper - lower) / denominator
        reflection *= np.exp(-2.0 * upper * lower * roughness[None, :] ** 2)
    if np.any(~np.isfinite(reflection.real)) or np.any(~np.isfinite(reflection.imag)):
        raise FloatingPointError("nonfinite Fresnel interfaces")
    return reflection


def mobius_inverse_scale(matrix: np.ndarray) -> np.ndarray:
    """Compute one real multiplier per 2x2 transform, shared by all its derivatives."""
    upper = np.maximum(np.abs(matrix[:, 0, 0]), np.abs(matrix[:, 0, 1]))
    lower = np.maximum(np.abs(matrix[:, 1, 0]), np.abs(matrix[:, 1, 1]))
    scale = np.maximum(upper, lower)
    if np.any(~np.isfinite(scale)) or np.any(scale == 0.0):
        raise FloatingPointError("invalid periodic Parratt transform: nonfinite matrix")
    return np.reciprocal(scale)


def normalize_mobius(matrix: np.ndarray) -> np.ndarray:
    return matrix * mobius_inverse_scale(matrix)[:, None, None]


def span_tuples(stack: SlabStack) -> tuple[tuple[int, int, int], ...]:
    """Extract compact integer span coordinates for the C11 optical kernel."""
    return tuple((span.start_medium, span.layer_count, span.repeats) for span in stack.periodic_spans)


def parratt_reflectivity(qz_a_inv: np.ndarray, stack: SlabStack) -> np.ndarray:
    """Evaluate reflectivity through ordinary recurrence or periodic Mobius powers."""
    qz = _validated_qz(qz_a_inv)
    values = _kernel.parratt_reflectivity(
        np.ascontiguousarray(qz.ravel(), dtype=np.float64),
        np.ascontiguousarray(stack.sld_a2, dtype=np.complex128),
        np.ascontiguousarray(stack.thickness_a, dtype=np.float64),
        np.ascontiguousarray(stack.roughness_a, dtype=np.float64),
        span_tuples(stack),
    )
    return values.reshape(qz.shape)


@cache
def _screen_rules() -> tuple[tuple[np.ndarray, np.ndarray], ...]:
    # resolution imports parratt. Generate the same rules lazily to keep this edge one-way.
    return tuple(np.polynomial.hermite.hermgauss(order) for order in (17, 33, 65))


def screen_grid_reflectivity(qz_a_inv: np.ndarray, stack: SlabStack, relative_sigma: float) -> np.ndarray:
    """Approximate monochromatic relative-q smearing for prequalified screening scans.

    The caller checks grid and peak sampling. This internal path returns intensities
    only, with no convergence diagnostics for fitting or final evaluation.
    """
    qz = np.require(qz_a_inv, dtype=np.float64, requirements=["C", "A"])
    values = _kernel.screen_grid_reflectivity(
        qz.ravel(),
        stack.sld_a2,
        stack.thickness_a,
        stack.roughness_a,
        span_tuples(stack),
        float(relative_sigma),
        _screen_rules(),
    )
    return values.reshape(qz.shape)
