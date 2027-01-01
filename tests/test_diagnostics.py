from __future__ import annotations

import numpy as np
import pytest

from ns_persistence.diagnostics import (
    ZeroEnstrophyError,
    compute_critical_efficiency_diagnostics,
    compute_g1_diagnostic_sample,
)
from ns_persistence.models import G1IntegrationConfig, G1SampleContext, SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    DivergenceDenominatorNorm,
    DivergenceNumeratorNorm,
    FourierVelocityField,
    G1RunKind,
    PhysicalVelocityField,
)

GRID_SIZE = 12
VISCOSITY = 0.05
SIDE_LENGTH = 2.0 * np.pi
ABSOLUTE_TOLERANCE = 1.0e-12
RELATIVE_TOLERANCE = 1.0e-12


def run_config() -> SpectralRunConfig:
    return SpectralRunConfig.model_validate_json(
        f"""{{
            "grid_size": {GRID_SIZE},
            "viscosity": {VISCOSITY},
            "side_length": {SIDE_LENGTH},
            "seed": 17,
            "active_bandwidth": 3,
            "absolute_tolerance": {ABSOLUTE_TOLERANCE},
            "relative_tolerance": {RELATIVE_TOLERANCE}
        }}"""
    )


def seeded_velocity_hat(operators: SpectralOperators) -> FourierVelocityField:
    random = np.random.default_rng(operators.config.seed)
    velocity = np.asarray(random.standard_normal(operators.velocity_shape), dtype=np.float64)
    return operators.project(operators.forward(velocity))


def decaying_shear_hat(operators: SpectralOperators) -> FourierVelocityField:
    axis = np.linspace(0.0, operators.config.side_length, operators.grid_size, endpoint=False)
    _, y, _ = np.meshgrid(axis, axis, axis, indexing="ij")
    zeros = np.zeros_like(y)
    velocity: PhysicalVelocityField = np.stack([np.sin(y), zeros, zeros])
    return operators.project(operators.forward(velocity))


def g1_run_config() -> G1IntegrationConfig:
    return G1IntegrationConfig(
        run_id="g1-shared-divergence-test",
        run_kind=G1RunKind.TAYLOR_GREEN,
        grid_size=GRID_SIZE,
        viscosity=VISCOSITY,
        side_length=SIDE_LENGTH,
        seed=0,
        active_bandwidth=3,
        absolute_tolerance=ABSOLUTE_TOLERANCE,
        relative_tolerance=RELATIVE_TOLERANCE,
        final_time=0.2,
        time_step=0.1,
        step_count=2,
    )


def test_enstrophy_production_identities_agree() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = seeded_velocity_hat(operators)
    diagnostics = compute_critical_efficiency_diagnostics(operators, velocity_hat)
    rhs_hat = operators.rhs_hat(velocity_hat)
    vorticity_hat = operators.curl_hat(velocity_hat)
    vorticity = operators.inverse_real(vorticity_hat)
    velocity_gradient = np.stack(
        [
            operators.inverse_real(1j * operators.wave_numbers[derivative] * velocity_hat)
            for derivative in range(3)
        ],
        axis=1,
    )
    stretching = operators.volume * np.mean(
        np.einsum("i...,j...,ij...->...", vorticity, vorticity, velocity_gradient)
    )
    palinstrophy = operators.volume * np.sum(
        operators.wave_number_squared * np.sum(np.abs(vorticity_hat) ** 2, axis=0)
    )
    vorticity_identity = stretching - operators.config.viscosity * palinstrophy
    laplacian_identity = operators.volume * np.sum(
        operators.wave_number_squared
        * np.real(np.sum(np.conjugate(velocity_hat) * rhs_hat, axis=0))
    )

    assert diagnostics.enstrophy_production == pytest.approx(
        vorticity_identity, rel=1.0e-11, abs=1.0e-11
    )
    assert diagnostics.enstrophy_production == pytest.approx(
        laplacian_identity, rel=1.0e-11, abs=1.0e-11
    )


def test_decaying_shear_has_exact_critical_efficiency_derivatives() -> None:
    operators = SpectralOperators(run_config())
    diagnostics = compute_critical_efficiency_diagnostics(
        operators,
        decaying_shear_hat(operators),
    )
    expected_first = -2.0 * VISCOSITY * diagnostics.enstrophy
    expected_second = 4.0 * VISCOSITY**2 * diagnostics.enstrophy
    expected_efficiency_derivative = -4.0 * SIDE_LENGTH * VISCOSITY**3 / diagnostics.enstrophy

    assert diagnostics.enstrophy_production == pytest.approx(expected_first, rel=1.0e-8)
    assert diagnostics.second_enstrophy_derivative == pytest.approx(expected_second, rel=1.0e-8)
    assert diagnostics.critical_efficiency_derivative == pytest.approx(
        expected_efficiency_derivative, rel=1.0e-8
    )


def test_second_enstrophy_derivative_directional_convergence() -> None:
    operators = SpectralOperators(run_config())
    velocity_hat = seeded_velocity_hat(operators)
    rhs_hat = operators.rhs_hat(velocity_hat)
    diagnostics = compute_critical_efficiency_diagnostics(operators, velocity_hat)
    step_sizes = (2.0e-3, 1.0e-3, 5.0e-4)
    errors = []

    for step_size in step_sizes:
        forward = compute_critical_efficiency_diagnostics(
            operators,
            velocity_hat + step_size * rhs_hat,
        ).enstrophy_production
        backward = compute_critical_efficiency_diagnostics(
            operators,
            velocity_hat - step_size * rhs_hat,
        ).enstrophy_production
        directional_estimate = (forward - backward) / (2.0 * step_size)
        errors.append(abs(directional_estimate - diagnostics.second_enstrophy_derivative))

    assert errors[0] / errors[1] > 3.5
    assert errors[1] / errors[2] > 3.5


def test_critical_efficiency_rejects_zero_enstrophy() -> None:
    operators = SpectralOperators(run_config())
    zero_velocity = np.zeros(operators.velocity_shape, dtype=np.complex128)

    with pytest.raises(ZeroEnstrophyError):
        compute_critical_efficiency_diagnostics(operators, zero_velocity)


def test_registered_denominator_dominates_retired_diagonal_denominator() -> None:
    operators = SpectralOperators(run_config())
    random = np.random.default_rng(311)
    field = np.asarray(
        random.standard_normal(operators.velocity_shape)
        + 1j * random.standard_normal(operators.velocity_shape),
        dtype=np.complex128,
    )
    _, registered_denominator = operators.registered_divergence_norms(field)
    diagonal_denominator = float(np.linalg.norm(operators.wave_numbers * field))

    assert diagonal_denominator <= registered_denominator


def test_real_g1_diagnostic_calls_shared_registered_divergence_norm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    operators = SpectralOperators(g1_run_config())
    field = np.zeros(operators.velocity_shape, dtype=np.complex128)
    field[0, 0, 1, 0] = 1.0
    field[0, 0, -1, 0] = 1.0
    field[1, 0, 1, 0] = 1.0e-14
    field[1, 0, -1, 0] = 1.0e-14
    expected_field = operators.project(field)
    observed: list[FourierVelocityField] = []
    shared_norm = SpectralOperators.registered_divergence_norms

    def registered_norm_spy(
        active_operators: SpectralOperators,
        velocity_hat: FourierVelocityField,
    ) -> tuple[DivergenceNumeratorNorm, DivergenceDenominatorNorm]:
        observed.append(velocity_hat.copy())
        return shared_norm(active_operators, velocity_hat)

    monkeypatch.setattr(SpectralOperators, "registered_divergence_norms", registered_norm_spy)
    sample = compute_g1_diagnostic_sample(
        operators,
        field,
        G1SampleContext(step_index=0, physical_time=0.0, maximum_stage_cfl=0.0),
    )
    expected_numerator, expected_denominator = shared_norm(operators, expected_field)

    assert len(observed) == 1
    np.testing.assert_array_equal(observed[0], expected_field)
    assert sample.divergence_relative_error == (
        expected_numerator / max(expected_denominator, 1.0e-30)
    )
