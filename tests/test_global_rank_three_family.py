from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from ns_persistence.lattice import integer_lattice_rank, primitive_integer_normal
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.triads import normalized_heterochiral_triad_hat
from ns_persistence.types import (
    FourierMode,
    FourierSupport,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
    RayAmplitude,
    SideLength,
    Viscosity,
)

GRID_SIZE: GridSize = 14
VISCOSITY: Viscosity = 0.01
SIDE_LENGTH: SideLength = 2.0 * np.pi
PERTURBATION_AMPLITUDE: RayAmplitude = 1.0e-5
PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "globally-smooth-rank-three-family.md"


def _coefficient_at_mode(
    velocity_hat: FourierVelocityField,
    mode: FourierMode,
) -> FourierVelocityCoefficient:
    index = tuple(component % velocity_hat.shape[1] for component in mode)
    return velocity_hat[:, index[0], index[1], index[2]]


def _perturbed_initial_datum() -> tuple[SpectralOperators, FourierVelocityField]:
    config = SpectralRunConfig(
        grid_size=GRID_SIZE,
        viscosity=VISCOSITY,
        side_length=SIDE_LENGTH,
        seed=0,
        active_bandwidth=2,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )
    operators = SpectralOperators(config)
    modal_ratio = (np.sqrt(17.0) - 1.0) / 8.0
    optimum_amplitude = (
        8.0
        * VISCOSITY
        * (1.0 + 2.0 * modal_ratio)
        * np.sqrt(operators.volume * (2.0 + modal_ratio))
        / np.sqrt(2.0 * modal_ratio)
    )
    velocity_hat = optimum_amplitude * normalized_heterochiral_triad_hat(config)
    velocity_hat[:, 0, 0, 1] = np.array(
        [PERTURBATION_AMPLITUDE, 0.0, 0.0],
        dtype=np.complex128,
    )
    velocity_hat[:, 0, 0, -1] = np.array(
        [PERTURBATION_AMPLITUDE, 0.0, 0.0],
        dtype=np.complex128,
    )
    return operators, velocity_hat


def test_initial_support_has_exact_rank_three_and_no_common_normal() -> None:
    _, velocity_hat = _perturbed_initial_datum()
    support: FourierSupport = (
        (-1, -1, 0),
        (-1, 0, 0),
        (0, -1, 0),
        (0, 0, -1),
        (0, 0, 1),
        (0, 1, 0),
        (1, 0, 0),
        (1, 1, 0),
    )
    basis: tuple[FourierMode, FourierMode, FourierMode] = (
        (1, 0, 0),
        (0, 1, 0),
        (0, 0, 1),
    )
    determinant = (
        basis[0][0]
        * (basis[1][1] * basis[2][2] - basis[1][2] * basis[2][1])
        - basis[0][1]
        * (basis[1][0] * basis[2][2] - basis[1][2] * basis[2][0])
        + basis[0][2]
        * (basis[1][0] * basis[2][1] - basis[1][1] * basis[2][0])
    )

    assert np.count_nonzero(np.linalg.norm(velocity_hat, axis=0)) == len(support)
    assert all(np.linalg.norm(_coefficient_at_mode(velocity_hat, mode)) > 0.0 for mode in support)
    assert determinant == 1
    assert integer_lattice_rank(support) == 3
    assert primitive_integer_normal(support) is None


def test_independent_spectral_oracle_corroborates_mixed_mode_formula() -> None:
    operators, velocity_hat = _perturbed_initial_datum()
    modal_ratio = (np.sqrt(17.0) - 1.0) / 8.0
    mixed_mode: FourierMode = (1, 0, 1)
    coefficient_scale = 4.0 * VISCOSITY * (1.0 + 2.0 * modal_ratio) / np.sqrt(
        modal_ratio
    )
    expected = np.array(
        [0.0, -1j * PERTURBATION_AMPLITUDE * coefficient_scale, 0.0],
        dtype=np.complex128,
    )

    assert _coefficient_at_mode(velocity_hat, mixed_mode) == pytest.approx(0.0, abs=1.0e-15)
    actual = _coefficient_at_mode(operators.rhs_hat(velocity_hat), mixed_mode)
    assert actual == pytest.approx(expected, abs=1.0e-15, rel=1.0e-13)
    assert abs(actual[1]) > 0.0


def test_theorem_record_preserves_the_global_truth_boundary() -> None:
    proof_text = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "Iftimie",
        "Theorem 2.2",
        "Miller",
        "Theorem 5.6",
        "near-2D perturbative class",
        "rank three",
        "no nonzero common normal",
        "u_hat_t(1,0,1)|_0 = -i epsilon B e_2",
        "0 <= t <= 1e-6",
        "Q(t) > 10",
        "A(t) > 0",
        "A_dot(t) > 0",
        "either E reaches zero first or A_dot becomes negative",
        "before time 40",
        "does not prove generic three-dimensional regularity",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof_text
