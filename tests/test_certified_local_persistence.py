from __future__ import annotations

import ast
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from ns_persistence.certification.local_persistence import certify_local_persistence
from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.triads import normalized_heterochiral_triad_hat
from ns_persistence.types import (
    FourierMode,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
)

ORACLE_GRID_SIZE: GridSize = 14


def coefficient_at_mode(
    velocity_hat: FourierVelocityField,
    mode: FourierMode,
) -> FourierVelocityCoefficient:
    grid_size: GridSize = velocity_hat.shape[1]
    index = tuple(component % grid_size for component in mode)
    return velocity_hat[:, index[0], index[1], index[2]]


def test_exact_local_persistence_certificate_kernel_exists() -> None:
    kernel_path = Path("src/ns_persistence/certification/local_persistence.py")

    assert kernel_path.is_file(), "the exact local-persistence certificate kernel is missing"


def test_certificate_replays_every_strict_rational_bound() -> None:
    certificate = certify_local_persistence()
    rational_evidence = (
        certificate.pi.lower,
        certificate.pi.upper,
        certificate.modal_ratio.lower,
        certificate.modal_ratio.upper,
        certificate.u1.squared_lower,
        certificate.u1.squared_upper,
        certificate.u3.squared_upper,
        certificate.u4.squared_upper,
        certificate.u5.squared_upper,
        certificate.residual_h3_squared_upper,
        certificate.epsilon3_upper,
        certificate.linear_coefficient_upper,
        certificate.control_supersolution_margin,
        certificate.h3_control_upper,
        certificate.q_initial_lower,
        certificate.q_lipschitz.q_lipschitz_upper,
        certificate.q_time_lower,
        certificate.enstrophy_time_lower,
        certificate.initial_efficiency_lower,
    )

    assert certificate == certify_local_persistence()
    assert all(type(value) is Fraction for value in rational_evidence)
    assert certificate.u1.squared_upper < Fraction(6) ** 2
    assert certificate.u3.squared_upper < Fraction(9) ** 2
    assert certificate.u4.squared_upper < Fraction(11) ** 2
    assert certificate.u5.squared_upper < Fraction(14) ** 2
    assert certificate.residual_h3_squared_upper < Fraction(18_337, 1_000)
    assert Fraction(18_337, 1_000) < Fraction(43, 10) ** 2
    assert certificate.epsilon3_upper == Fraction(43, 10)
    assert certificate.epsilon3_margin > Fraction(1, 100)
    assert certificate.linear_coefficient_upper < Fraction(8)
    assert certificate.linear_coefficient_margin > 0
    assert certificate.control_theorem_time > certificate.target_time
    assert certificate.control_supersolution_margin > 0
    assert certificate.target_time == Fraction(1, 1_000_000)
    assert certificate.h3_control_upper == Fraction(3, 500_000)
    assert certificate.h3_radius_margin > 0
    assert certificate.q_initial_lower > 12
    assert certificate.q_initial_margin > 0
    assert certificate.q_lipschitz.q_lipschitz_upper == Fraction(6_758_649, 20)
    assert certificate.q_lipschitz.q_lipschitz_upper < Fraction(338_000)
    assert certificate.q_lipschitz.q_lipschitz_margin > 0
    assert certificate.q_time_lower > 10
    assert certificate.q_time_margin > 0
    assert certificate.enstrophy_time_lower > 0
    assert certificate.initial_efficiency_lower > 0


def test_certificate_reconciles_2d3c_support_and_homogeneous_embeddings() -> None:
    certificate = certify_local_persistence()

    assert certificate.initial_support_is_2d3c
    assert all(mode[2] == 0 for mode in certificate.initial_modes)
    assert certificate.embedding_h2_squared_upper < Fraction(335, 1_000) ** 2
    assert certificate.embedding_h3_squared_upper < 1
    assert certificate.u1.squared_lower > 25


def test_proof_kernel_contains_no_floating_point_arithmetic() -> None:
    kernel_path = Path("src/ns_persistence/certification/local_persistence.py")
    syntax_tree = ast.parse(kernel_path.read_text(), filename=kernel_path.as_posix())
    imported_roots = {
        node.module.split(".")[0]
        for node in ast.walk(syntax_tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    } | {
        alias.name.split(".")[0]
        for node in ast.walk(syntax_tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    }
    float_literals = [
        node.value
        for node in ast.walk(syntax_tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, float)
    ]

    assert "numpy" not in imported_roots
    assert "math" not in imported_roots
    assert "decimal" not in imported_roots
    assert float_literals == []


def test_theorem_record_states_the_continuum_scope_and_normalization() -> None:
    proof_text = " ".join(Path("proofs/certified-local-persistence.md").read_text().split())

    required_statements = (
        "2D3C invariant reduction",
        "passive-scalar equation",
        "globally smooth",
        "does not prove generic three-dimensional regularity",
        "u_hat = fftn(u) / N^3",
        "orthonormal Fourier coefficient",
        "slightly larger open interval",
        "NumPy is an oracle",
        "Q(t) > 10",
        "A(t) > 0",
        "A_dot(t) > 0",
        "Z = 1/sqrt(V(2+s))",
        "a_star = 8 nu (1+2s) sqrt(V(2+s)) / sqrt(2s)",
        "a_star Z = 8 nu (1+2s) / sqrt(2s)",
        "H^n_{Sigma 0}",
        "P(v,w) = -L(v.grad w)",
        "upper Dini derivative",
        "Proposition 4.5",
        "Example 3.9",
        "Eq. (C.16)",
        "Example 3.8",
        "Eq. (C.8)",
        "||grad F||_L2 = ||curl F||_L2 = ||H||_L2",
        "0 <= t <= 1e-6",
        "||F(u_0)||_3 < 43/10",
        "Rbar(t)=6t",
        "Lip(Q) < 6758649/20 < 338000",
    )
    for statement in required_statements:
        assert statement in proof_text


def test_production_datum_and_diagnostics_are_independent_float_oracles() -> None:
    config = SpectralRunConfig(
        grid_size=ORACLE_GRID_SIZE,
        viscosity=0.01,
        side_length=2.0 * np.pi,
        seed=0,
        active_bandwidth=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )
    operators = SpectralOperators(config)
    shape_hat = normalized_heterochiral_triad_hat(config)
    modal_ratio = (np.sqrt(17.0) - 1.0) / 8.0
    modal_root = np.sqrt(modal_ratio)
    normalization = 1.0 / np.sqrt(operators.volume * (2.0 + modal_ratio))
    representative_coefficients = (
        ((1, 0, 0), normalization * np.array([0.0, 1.0, 1j]) / np.sqrt(2.0)),
        ((0, 1, 0), normalization * np.array([1.0, 0.0, 1j]) / np.sqrt(2.0)),
        (
            (-1, -1, 0),
            normalization
            * np.array(
                [0.5j * modal_root, -0.5j * modal_root, modal_root / np.sqrt(2.0)]
            ),
        ),
    )

    for mode, expected_coefficient in representative_coefficients:
        actual_coefficient = coefficient_at_mode(shape_hat, mode)
        assert actual_coefficient == pytest.approx(expected_coefficient, rel=1.0e-14)
        negative_mode = (-mode[0], -mode[1], -mode[2])
        assert coefficient_at_mode(shape_hat, negative_mode) == pytest.approx(
            np.conjugate(expected_coefficient),
            rel=1.0e-14,
        )

    assert np.count_nonzero(np.linalg.norm(shape_hat, axis=0)) == 6
    optimum_amplitude = (
        8.0
        * config.viscosity
        * (1.0 + 2.0 * modal_ratio)
        * np.sqrt(operators.volume * (2.0 + modal_ratio))
        / np.sqrt(2.0 * modal_ratio)
    )
    diagnostics = compute_critical_efficiency_diagnostics(
        operators,
        optimum_amplitude * shape_hat,
    )
    residual_hat = operators.rhs_hat(optimum_amplitude * shape_hat)
    oracle_residual_h3_squared = operators.volume * np.sum(
        operators.wave_number_squared**3 * np.sum(np.abs(residual_hat) ** 2, axis=0)
    )
    oracle_q_initial = (
        diagnostics.enstrophy * diagnostics.second_enstrophy_derivative
        - 2.0 * diagnostics.enstrophy_production**2
    )

    certificate = certify_local_persistence()
    assert oracle_residual_h3_squared < float(certificate.residual_h3_squared_upper)
    assert oracle_q_initial > float(certificate.q_initial_lower)
