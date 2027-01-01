from __future__ import annotations

import numpy as np
import pytest

from ns_persistence.diagnostics import derive_amplitude_ray_coefficients
from ns_persistence.models import SpectralRunConfig
from ns_persistence.optimizers import optimize_amplitude_ray
from ns_persistence.spectral import SpectralOperators
from ns_persistence.triads import normalized_heterochiral_triad_hat
from ns_persistence.types import (
    CriticalEfficiency,
    CriticalEfficiencyDerivative,
    FourierMode,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
    KineticEnergy,
    PositiveRayPolynomialCoefficient,
    RayAmplitude,
    RayPolynomialCoefficient,
    TriadDilation,
)

SIDE_LENGTH = 2.0 * np.pi
VISCOSITY = 0.01
ENERGY_CAP = 1_000.0
ABSOLUTE_TOLERANCE = 1.0e-12
RELATIVE_TOLERANCE = 1.0e-12
MODAL_RATIO = (np.sqrt(17.0) - 1.0) / 8.0
OPTIMUM_DERIVATIVE_LOWER_BOUND = 0.00016214


def run_config(
    grid_size: GridSize,
    dilation: TriadDilation = 1,
) -> SpectralRunConfig:
    return SpectralRunConfig(
        grid_size=grid_size,
        viscosity=VISCOSITY,
        side_length=SIDE_LENGTH,
        seed=0,
        active_bandwidth=dilation,
        absolute_tolerance=ABSOLUTE_TOLERANCE,
        relative_tolerance=RELATIVE_TOLERANCE,
    )


def coefficient_at_mode(
    velocity_hat: FourierVelocityField,
    mode: FourierMode,
) -> FourierVelocityCoefficient:
    grid_size = velocity_hat.shape[1]
    index = tuple(component % grid_size for component in mode)
    return velocity_hat[:, index[0], index[1], index[2]]


def closed_coefficients() -> tuple[
    PositiveRayPolynomialCoefficient,
    RayPolynomialCoefficient,
    PositiveRayPolynomialCoefficient,
    RayPolynomialCoefficient,
    RayPolynomialCoefficient,
    RayPolynomialCoefficient,
]:
    volume = SIDE_LENGTH**3
    enstrophy_quadratic = 2.0 * (1.0 + MODAL_RATIO) / (2.0 + MODAL_RATIO)
    viscous_quadratic = 4.0 * (1.0 + 2.0 * MODAL_RATIO) / (2.0 + MODAL_RATIO)
    cubic = np.sqrt(2.0 * MODAL_RATIO) / (
        np.sqrt(volume) * (2.0 + MODAL_RATIO) ** 1.5
    )
    second_quartic = 4.0 * (1.0 + MODAL_RATIO) / (
        volume * (2.0 + MODAL_RATIO) ** 2
    )
    second_cubic = -10.0 * cubic
    second_quadratic = 8.0 * (1.0 + 4.0 * MODAL_RATIO) / (
        2.0 + MODAL_RATIO
    )
    return (
        enstrophy_quadratic,
        cubic,
        viscous_quadratic,
        second_quartic,
        second_cubic,
        second_quadratic,
    )


def closed_optimum() -> tuple[
    RayAmplitude,
    KineticEnergy,
    CriticalEfficiency,
    CriticalEfficiencyDerivative,
]:
    enstrophy_quadratic, cubic, viscous_quadratic, _, _, _ = closed_coefficients()
    amplitude = 2.0 * VISCOSITY * viscous_quadratic / cubic
    kinetic_energy = amplitude**2
    critical_efficiency = MODAL_RATIO / (
        32.0
        * SIDE_LENGTH**2
        * (1.0 + 2.0 * MODAL_RATIO)
        * (1.0 + MODAL_RATIO) ** 2
    )
    critical_efficiency_derivative = (
        VISCOSITY
        * (109.0 + 27.0 * np.sqrt(17.0))
        / (np.pi**2 * (7.0 + np.sqrt(17.0)) ** 3)
    )
    assert enstrophy_quadratic > 0.0
    return (
        amplitude,
        kinetic_energy,
        critical_efficiency,
        critical_efficiency_derivative,
    )


def test_normalized_heterochiral_triad_invariants() -> None:
    config = run_config(14)
    operators = SpectralOperators(config)
    velocity_hat = normalized_heterochiral_triad_hat(config)
    normalization = 1.0 / np.sqrt(operators.volume * (2.0 + MODAL_RATIO))
    modal_root = np.sqrt(MODAL_RATIO)
    expected_coefficients = (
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

    kinetic_energy = 0.5 * operators.energy_inner_product(velocity_hat, velocity_hat)
    hermitian_error = np.max(
        np.abs(
            velocity_hat
            - np.conjugate(
                velocity_hat[
                    :,
                    (-np.arange(config.grid_size)) % config.grid_size,
                ][:, :, (-np.arange(config.grid_size)) % config.grid_size][
                    :, :, :, (-np.arange(config.grid_size)) % config.grid_size
                ]
            )
        )
    )
    divergence = np.sum(operators.wave_numbers * velocity_hat, axis=0)
    active_mode_count = np.count_nonzero(np.linalg.norm(velocity_hat, axis=0))

    assert kinetic_energy == pytest.approx(1.0, rel=1.0e-14, abs=1.0e-14)
    assert hermitian_error == 0.0
    assert np.max(np.abs(velocity_hat[:, 0, 0, 0])) == 0.0
    assert np.max(np.abs(divergence)) < ABSOLUTE_TOLERANCE
    assert active_mode_count == 6
    for mode, expected in expected_coefficients:
        actual = coefficient_at_mode(velocity_hat, mode)
        assert actual == pytest.approx(expected, rel=1.0e-14, abs=1.0e-14)
        negative_mode = (-mode[0], -mode[1], -mode[2])
        assert coefficient_at_mode(velocity_hat, negative_mode) == pytest.approx(
            np.conjugate(actual),
            rel=1.0e-14,
            abs=1.0e-14,
        )


def test_operator_coefficients_match_closed_heterochiral_formulas() -> None:
    config = run_config(14)
    operators = SpectralOperators(config)
    velocity_hat = normalized_heterochiral_triad_hat(config)
    coefficients = derive_amplitude_ray_coefficients(operators, velocity_hat)
    expected = closed_coefficients()

    assert coefficients.kinetic_energy_quadratic == pytest.approx(1.0, rel=1.0e-12)
    assert coefficients.enstrophy_quadratic == pytest.approx(expected[0], rel=1.0e-12)
    assert coefficients.enstrophy_production_cubic == pytest.approx(
        expected[1], rel=1.0e-12
    )
    assert coefficients.enstrophy_production_viscous_quadratic == pytest.approx(
        expected[2], rel=1.0e-12
    )
    assert coefficients.second_enstrophy_derivative_quartic == pytest.approx(
        expected[3], rel=1.0e-12
    )
    assert coefficients.second_enstrophy_derivative_cubic == pytest.approx(
        expected[4], rel=1.0e-12
    )
    assert coefficients.second_enstrophy_derivative_quadratic == pytest.approx(
        expected[5], rel=1.0e-12
    )
    expected_constant = expected[0] * expected[3] - 2.0 * expected[1] ** 2
    expected_linear = expected[0] * expected[4] + 4.0 * expected[1] * expected[2]
    expected_quadratic = expected[0] * expected[5] - 2.0 * expected[2] ** 2
    assert coefficients.critical_efficiency_derivative_constant == pytest.approx(
        expected_constant, rel=1.0e-12
    )
    assert coefficients.critical_efficiency_derivative_linear == pytest.approx(
        expected_linear, rel=1.0e-12
    )
    assert coefficients.critical_efficiency_derivative_quadratic == pytest.approx(
        expected_quadratic, rel=1.0e-12
    )


@pytest.mark.parametrize("grid_size", (14, 26, 38))
def test_exact_triad_optimum_is_positive_and_resolution_invariant(
    grid_size: GridSize,
) -> None:
    config = run_config(grid_size)
    operators = SpectralOperators(config)
    velocity_hat = normalized_heterochiral_triad_hat(config)
    optimum = optimize_amplitude_ray(
        operators,
        velocity_hat,
        ENERGY_CAP,
        config.absolute_tolerance,
    )
    expected_amplitude, expected_energy, expected_efficiency, expected_derivative = (
        closed_optimum()
    )

    assert optimum is not None
    assert optimum.amplitude == pytest.approx(expected_amplitude, rel=1.0e-12)
    assert optimum.diagnostics.kinetic_energy == pytest.approx(expected_energy, rel=1.0e-12)
    assert optimum.diagnostics.critical_efficiency == pytest.approx(
        expected_efficiency, rel=1.0e-12
    )
    assert optimum.diagnostics.critical_efficiency > 0.0
    assert optimum.diagnostics.critical_efficiency_derivative == pytest.approx(
        expected_derivative, rel=1.0e-12
    )
    assert (
        optimum.diagnostics.critical_efficiency_derivative
        > OPTIMUM_DERIVATIVE_LOWER_BOUND
    )


@pytest.mark.parametrize(("dilation", "grid_size"), ((2, 26), (3, 38)))
def test_integer_dilation_laws(
    dilation: TriadDilation,
    grid_size: GridSize,
) -> None:
    base_config = run_config(grid_size)
    dilated_config = run_config(grid_size, dilation)
    operators = SpectralOperators(dilated_config)
    base_hat = normalized_heterochiral_triad_hat(base_config)
    dilated_hat = normalized_heterochiral_triad_hat(dilated_config, dilation)
    base_coefficients = derive_amplitude_ray_coefficients(operators, base_hat)
    dilated_coefficients = derive_amplitude_ray_coefficients(operators, dilated_hat)
    base_optimum = optimize_amplitude_ray(
        operators,
        base_hat,
        ENERGY_CAP,
        dilated_config.absolute_tolerance,
    )
    dilated_optimum = optimize_amplitude_ray(
        operators,
        dilated_hat,
        ENERGY_CAP,
        dilated_config.absolute_tolerance,
    )

    assert base_optimum is not None
    assert dilated_optimum is not None
    assert dilated_coefficients.kinetic_energy_quadratic == pytest.approx(1.0, rel=1.0e-12)
    assert dilated_coefficients.enstrophy_quadratic == pytest.approx(
        dilation**2 * base_coefficients.enstrophy_quadratic, rel=1.0e-12
    )
    assert dilated_coefficients.enstrophy_production_cubic == pytest.approx(
        dilation**3 * base_coefficients.enstrophy_production_cubic, rel=1.0e-12
    )
    assert dilated_coefficients.enstrophy_production_viscous_quadratic == pytest.approx(
        dilation**4 * base_coefficients.enstrophy_production_viscous_quadratic,
        rel=1.0e-12,
    )
    assert dilated_coefficients.second_enstrophy_derivative_quartic == pytest.approx(
        dilation**4 * base_coefficients.second_enstrophy_derivative_quartic,
        rel=1.0e-12,
    )
    assert dilated_coefficients.second_enstrophy_derivative_cubic == pytest.approx(
        dilation**5 * base_coefficients.second_enstrophy_derivative_cubic,
        rel=1.0e-12,
    )
    assert dilated_coefficients.second_enstrophy_derivative_quadratic == pytest.approx(
        dilation**6 * base_coefficients.second_enstrophy_derivative_quadratic,
        rel=1.0e-12,
    )
    assert dilated_coefficients.critical_efficiency_derivative_constant == pytest.approx(
        dilation**6 * base_coefficients.critical_efficiency_derivative_constant,
        rel=1.0e-12,
    )
    assert dilated_coefficients.critical_efficiency_derivative_linear == pytest.approx(
        dilation**7 * base_coefficients.critical_efficiency_derivative_linear,
        rel=1.0e-12,
    )
    assert dilated_coefficients.critical_efficiency_derivative_quadratic == pytest.approx(
        dilation**8 * base_coefficients.critical_efficiency_derivative_quadratic,
        rel=1.0e-12,
    )
    assert dilated_optimum.amplitude == pytest.approx(
        dilation * base_optimum.amplitude, rel=1.0e-12
    )
    assert dilated_optimum.diagnostics.kinetic_energy == pytest.approx(
        dilation**2 * base_optimum.diagnostics.kinetic_energy, rel=1.0e-12
    )
    assert dilated_optimum.diagnostics.critical_efficiency == pytest.approx(
        base_optimum.diagnostics.critical_efficiency / dilation**2, rel=1.0e-12
    )
    assert dilated_optimum.diagnostics.critical_efficiency_derivative == pytest.approx(
        base_optimum.diagnostics.critical_efficiency_derivative, rel=1.0e-12
    )


def test_integer_dilation_rejects_unsafe_resolution() -> None:
    config = run_config(12, dilation=2)

    with pytest.raises(ValueError, match="grid size must satisfy N > 6 \\* dilation"):
        normalized_heterochiral_triad_hat(config, dilation=2)
