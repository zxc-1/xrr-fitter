"""Unit and concurrency tests for the C11 nogil Parratt, Jacobian, and smearing kernel."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import xrr_fitter.api as api
from xrr_fitter.evaluation import encode_physical_vector, evaluate_model, least_squares_system
from xrr_fitter.model.data import BeamSpec
from xrr_fitter.model.slab_stack import PeriodicSpan, SlabStack
from xrr_fitter.physics import _kernel
from xrr_fitter.physics.parratt import parratt_reflectivity
from xrr_fitter.physics.reflectivity import instrument_reflectivity
from xrr_fitter.physics.resolution import RULES, gauss_hermite_values
from xrr_fitter.services.fitting import prepare_dataset_fit

ROOT = Path(__file__).resolve().parents[3]


def _periodic_pair(repeats: int = 12) -> tuple[SlabStack, SlabStack]:
    thickness = np.array([0.0] + [28.0, 42.0] * repeats + [0.0], dtype=float)
    sld = np.array([0j] + [55e-6 + 1.4e-6j, 20e-6 + 0.2e-6j] * repeats + [24e-6 + 0.3e-6j], dtype=np.complex128)
    roughness = np.array([2.5, 4.0] + [3.0, 4.0] * (repeats - 1) + [5.0], dtype=float)
    return SlabStack(thickness, sld, roughness, (PeriodicSpan(1, 2, repeats),)), SlabStack(thickness, sld, roughness)


def test_c_kernel_exports_expected_entrypoints() -> None:
    for name in ("parratt_reflectivity", "parratt_jacobian", "smear_parratt", "smear_parratt_jacobian"):
        assert callable(getattr(_kernel, name))


def test_c_kernel_smear_parratt_matches_expanded_q_and_theta_domains() -> None:
    periodic, expanded = _periodic_pair(repeats=10)
    theta = np.linspace(0.15, 3.0, 120)
    beam = BeamSpec(kind="monochromatic", wavelength_a=1.5406)
    for domain, kwargs in (
        ("q", {"relative_sigma": 0.004, "absolute_sigma_a_inv": 1e-4}),
        ("theta", {"sigma_theta_deg": 0.003}),
    ):
        per_val = instrument_reflectivity(theta, periodic, beam, resolution_domain=domain, **kwargs)
        exp_val = instrument_reflectivity(theta, expanded, beam, resolution_domain=domain, **kwargs)
        np.testing.assert_allclose(per_val, exp_val, rtol=5e-12, atol=1e-14)


def test_periodic_20_matches_full_stack() -> None:
    periodic, expanded = _periodic_pair(repeats=20)
    q = np.linspace(0.005, 0.5, 1800)

    np.testing.assert_allclose(
        parratt_reflectivity(q, periodic),
        parratt_reflectivity(q, expanded),
        rtol=5e-12,
        atol=1e-14,
    )


def test_periodic_and_expanded_smearing_match_at_each_quadrature_order() -> None:
    periodic, expanded = _periodic_pair(repeats=20)
    q = np.geomspace(0.005, 0.5, 160)
    widths = 0.012 * q

    for order in (17, 33, 65):
        periodic_values = gauss_hermite_values(q, widths, lambda values: parratt_reflectivity(values, periodic), order)
        expanded_values = gauss_hermite_values(q, widths, lambda values: parratt_reflectivity(values, expanded), order)
        np.testing.assert_allclose(periodic_values, expanded_values, rtol=5e-12, atol=1e-14)


def test_c_kernel_smear_parratt_handles_mixed_zero_widths_and_unconverged_indices() -> None:
    periodic, _ = _periodic_pair(repeats=80)
    samples = np.array([0.05, 0.09, 0.25], dtype=float)
    widths = np.array([0.0, 0.025, 0.0], dtype=float)
    n17, w17 = RULES[17]
    n33, w33 = RULES[33]
    n65, w65 = RULES[65]
    spans = ((1, 2, 80),)
    accepted, unresolved = _kernel.smear_parratt(
        samples,
        widths,
        0.0,
        periodic.sld_a2,
        periodic.thickness_a,
        periodic.roughness_a,
        spans,
        n17,
        w17,
        n33,
        w33,
        n65,
        w65,
    )
    exact = parratt_reflectivity(samples[[0, 2]], periodic)
    np.testing.assert_allclose(accepted[[0, 2]], exact, rtol=1e-14, atol=1e-16)
    assert isinstance(unresolved, tuple)
    assert 1 in unresolved


def test_c_kernel_smeared_jacobian_matches_centered_finite_differences() -> None:
    project = api.load_project(ROOT / "examples" / "mo-si-periodic.xrrproj.json")
    prepared = prepare_dataset_fit(project, project.datasets[0].dataset_id, 1701)
    init = {d.name: d.initial for d in prepared.problem.parameter_definitions}
    init["instrument.relative_sigma"] = 0.004
    unit = np.clip(encode_physical_vector(prepared.problem, init), 0.05, 0.95)
    residual, jacobian = least_squares_system(prepared.problem, unit)
    step = 1e-7
    for col in range(unit.size):
        plus = unit.copy()
        minus = unit.copy()
        plus[col] += step
        minus[col] -= step
        r_plus, _ = least_squares_system(prepared.problem, plus)
        r_minus, _ = least_squares_system(prepared.problem, minus)
        fd = (r_plus - r_minus) / (2.0 * step)
        np.testing.assert_allclose(jacobian[:, col], fd, rtol=5e-5, atol=5e-5)
    assert residual.ndim == 1 and np.all(np.isfinite(residual))


def test_c_kernel_multithreaded_jacobian_is_deterministic_without_gil_corruption() -> None:
    project = api.load_project(ROOT / "examples" / "mo-si-periodic.xrrproj.json")
    prepared = prepare_dataset_fit(project, project.datasets[0].dataset_id, 1701)
    init = {d.name: d.initial for d in prepared.problem.parameter_definitions}
    init["instrument.relative_sigma"] = 0.004
    unit = encode_physical_vector(prepared.problem, init)
    ref_eval = evaluate_model(prepared.problem, unit, fit_only=True)
    ref_res, ref_jac = least_squares_system(prepared.problem, unit)

    def _worker(_index: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        ev = evaluate_model(prepared.problem, unit, fit_only=True)
        res, jac = least_squares_system(prepared.problem, unit)
        return ev.fit_residuals, res, jac

    with ThreadPoolExecutor(max_workers=8) as pool:
        outputs = list(pool.map(_worker, range(24)))

    for fit_res, res, jac in outputs:
        np.testing.assert_array_equal(fit_res, ref_eval.fit_residuals)
        np.testing.assert_array_equal(res, ref_res)
        np.testing.assert_array_equal(jac, ref_jac)


def test_architecture_restricts_c_kernel_imports_to_physics_parratt() -> None:
    from tests.architecture.test_dependency_rules import _fixture_kinds, _module_violations

    known = {"physics.parratt", "physics.reflectivity", "fit.search"}
    assert _module_violations("physics.parratt", "from xrr_fitter.physics import _kernel", known) == ()
    assert "kernel-boundary" in _fixture_kinds(
        "physics.reflectivity",
        "from xrr_fitter.physics import _kernel",
        *known,
    )
    assert "kernel-boundary" in _fixture_kinds(
        "fit.search",
        "from xrr_fitter.physics import _kernel",
        *known,
    )
