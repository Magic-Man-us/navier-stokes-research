from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
from pydantic import ConfigDict, validate_call

from ns_persistence.models import (
    AmplitudeRayCoefficients,
    CriticalEfficiencyDiagnostics,
    G1BalanceLedger,
    G1BalancePrefix,
    G1DiagnosticSample,
    G1IntegrationConfig,
    G1SampleContext,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    CflNumber,
    CumulativeCriticalEfficiency,
    DiagnosticIntegralSeries,
    DiagnosticSeries,
    Enstrophy,
    EnstrophyWeightedCriticalEfficiency,
    FourierVelocityField,
    G1RunKind,
    PositiveCriticalEfficiency,
    PositiveTime,
    RayAmplitude,
    SideLength,
    TimeStep,
    Viscosity,
)

LU_DOERING_NUMERATOR = 27.0
LU_DOERING_DENOMINATOR_FACTOR = 8.0
TAYLOR_GREEN_INITIAL_SHELL_SQUARED = 3.0
MINIMUM_NORM_DENOMINATOR = 1.0e-30


class ZeroEnstrophyError(ValueError):
    pass


class CriticalEfficiencyArithmeticError(ArithmeticError):
    pass


RAY_VALIDATION_CONFIG = ConfigDict(strict=True, arbitrary_types_allowed=True)


@validate_call(config=RAY_VALIDATION_CONFIG)
def cumulative_critical_efficiency(
    initial_enstrophy: Enstrophy,
    final_enstrophy: Enstrophy,
    side_length: SideLength,
    viscosity: Viscosity,
) -> CumulativeCriticalEfficiency:
    exact_result = (
        Fraction.from_float(side_length)
        * Fraction.from_float(viscosity)
        * (1 / Fraction.from_float(initial_enstrophy) - 1 / Fraction.from_float(final_enstrophy))
    )
    try:
        result = float(exact_result)
    except OverflowError as error:
        raise CriticalEfficiencyArithmeticError(
            "cumulative critical efficiency is not representable as a finite float"
        ) from error
    if not math.isfinite(result) or (result == 0.0 and exact_result != 0):
        raise CriticalEfficiencyArithmeticError(
            "cumulative critical efficiency is not representable as a finite float"
        )
    return result


@validate_call(config=RAY_VALIDATION_CONFIG)
def enstrophy_weighted_critical_efficiency(
    initial_enstrophy: Enstrophy,
    final_enstrophy: Enstrophy,
    side_length: SideLength,
    viscosity: Viscosity,
) -> EnstrophyWeightedCriticalEfficiency:
    if final_enstrophy >= initial_enstrophy:
        relative_change = (final_enstrophy - initial_enstrophy) / initial_enstrophy
        logarithmic_change = (
            math.log1p(relative_change)
            if math.isfinite(relative_change)
            else math.log(final_enstrophy) - math.log(initial_enstrophy)
        )
    else:
        relative_change = (initial_enstrophy - final_enstrophy) / final_enstrophy
        logarithmic_change = -(
            math.log1p(relative_change)
            if math.isfinite(relative_change)
            else math.log(initial_enstrophy) - math.log(final_enstrophy)
        )
    exact_result = (
        Fraction.from_float(side_length)
        * Fraction.from_float(viscosity)
        * Fraction.from_float(logarithmic_change)
    )
    try:
        result = float(exact_result)
    except OverflowError as error:
        raise CriticalEfficiencyArithmeticError(
            "weighted critical efficiency is not representable as a finite float"
        ) from error
    if not math.isfinite(result) or (result == 0.0 and exact_result != 0):
        raise CriticalEfficiencyArithmeticError(
            "weighted critical efficiency is not representable as a finite float"
        )
    return result


@validate_call(config=RAY_VALIDATION_CONFIG)
def monotone_efficiency_crossing_time(
    initial_enstrophy: Enstrophy,
    initial_efficiency: PositiveCriticalEfficiency,
    side_length: SideLength,
    viscosity: Viscosity,
) -> PositiveTime:
    exact_result = (
        Fraction.from_float(side_length)
        * Fraction.from_float(viscosity)
        / (Fraction.from_float(initial_efficiency) * Fraction.from_float(initial_enstrophy))
    )
    try:
        result = float(exact_result)
    except OverflowError as error:
        raise CriticalEfficiencyArithmeticError(
            "crossing time is not representable as a finite float"
        ) from error
    if not math.isfinite(result) or result <= 0.0:
        raise CriticalEfficiencyArithmeticError(
            "crossing time is not representable as a finite positive float"
        )
    return result


def composite_simpson_prefixes(
    values: DiagnosticSeries,
    time_step: TimeStep,
) -> DiagnosticIntegralSeries:
    if len(values) < 3 or len(values) % 2 == 0:
        raise ValueError("Simpson endpoint series must have odd length of at least three")
    integrals = []
    for final_index in range(2, len(values), 2):
        odd_sum = math.fsum(values[index] for index in range(1, final_index, 2))
        even_sum = math.fsum(values[index] for index in range(2, final_index, 2))
        integral = (time_step / 3.0) * (
            values[0] + values[final_index] + 4.0 * odd_sum + 2.0 * even_sum
        )
        integrals.append(integral)
    return tuple(integrals)


def compute_g1_diagnostic_sample(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    context: G1SampleContext,
) -> G1DiagnosticSample:
    if not isinstance(operators.config, G1IntegrationConfig):
        raise TypeError("G1 diagnostics require a G1 integration configuration")

    projected_velocity = operators.project(velocity_hat)
    vorticity_hat = operators.curl_hat(projected_velocity)
    rhs_hat = operators.rhs_hat(projected_velocity)
    vorticity_rhs_hat = operators.curl_hat(rhs_hat)
    vorticity = operators.inverse_real(vorticity_hat)
    velocity_gradient = np.stack(
        [
            operators.inverse_real(
                np.asarray(
                    1j * operators.wave_numbers[derivative] * projected_velocity,
                    dtype=np.complex128,
                )
            )
            for derivative in range(3)
        ],
        axis=1,
    )

    kinetic_energy = 0.5 * operators.energy_inner_product(
        projected_velocity,
        projected_velocity,
    )
    enstrophy = 0.5 * operators.energy_inner_product(vorticity_hat, vorticity_hat)
    helicity = operators.energy_inner_product(projected_velocity, vorticity_hat)
    spectral_vorticity_density = np.sum(np.abs(vorticity_hat) ** 2, axis=0)
    palinstrophy = float(
        operators.volume * np.sum(operators.wave_number_squared * spectral_vorticity_density)
    )
    vortex_stretching = float(
        operators.volume
        * np.mean(
            np.einsum(
                "i...,j...,ij...->...",
                vorticity,
                vorticity,
                velocity_gradient,
            )
        )
    )
    kinetic_energy_derivative = operators.energy_inner_product(
        projected_velocity,
        rhs_hat,
    )
    enstrophy_derivative_fourier = operators.energy_inner_product(
        vorticity_hat,
        vorticity_rhs_hat,
    )
    enstrophy_derivative_direct = vortex_stretching - operators.config.viscosity * palinstrophy

    divergence_numerator_norm, divergence_denominator_norm = operators.registered_divergence_norms(
        projected_velocity
    )
    divergence_relative_error = float(
        divergence_numerator_norm / max(divergence_denominator_norm, MINIMUM_NORM_DENOMINATOR)
    )
    outside_initial_shell_enstrophy_fraction = None
    if operators.config.run_kind is G1RunKind.TAYLOR_GREEN:
        mode_number_squared = np.sum(operators.mode_numbers**2, axis=0)
        outside_shell_enstrophy = float(
            np.sum(
                spectral_vorticity_density[
                    mode_number_squared != TAYLOR_GREEN_INITIAL_SHELL_SQUARED
                ]
            )
        )
        outside_initial_shell_enstrophy_fraction = outside_shell_enstrophy / float(
            np.sum(spectral_vorticity_density)
        )

    lu_doering_ratio = None
    if operators.config.viscosity > 0.0:
        lu_doering_denominator = (
            LU_DOERING_NUMERATOR
            / (LU_DOERING_DENOMINATOR_FACTOR * math.pi**4 * operators.config.viscosity**3)
            * enstrophy**3
        )
        lu_doering_ratio = enstrophy_derivative_fourier / lu_doering_denominator

    return G1DiagnosticSample(
        step_index=context.step_index,
        physical_time=context.physical_time,
        kinetic_energy=kinetic_energy,
        enstrophy=enstrophy,
        helicity=helicity,
        palinstrophy=palinstrophy,
        vortex_stretching=vortex_stretching,
        kinetic_energy_derivative=kinetic_energy_derivative,
        enstrophy_derivative_fourier=enstrophy_derivative_fourier,
        enstrophy_derivative_direct=enstrophy_derivative_direct,
        divergence_relative_error=divergence_relative_error,
        maximum_stage_cfl=context.maximum_stage_cfl,
        outside_initial_shell_enstrophy_fraction=(outside_initial_shell_enstrophy_fraction),
        lu_doering_ratio=lu_doering_ratio,
    )


def advective_cfl(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    time_step: TimeStep,
) -> CflNumber:
    velocity = operators.inverse_real(operators.project(velocity_hat))
    grid_spacing = operators.config.side_length / operators.grid_size
    return float(np.max(np.sqrt(np.sum(velocity**2, axis=0))) * time_step / grid_spacing)


def build_g1_balance_ledger(
    config: G1IntegrationConfig,
    samples: tuple[G1DiagnosticSample, ...],
) -> G1BalanceLedger:
    if config.run_kind is not G1RunKind.TAYLOR_GREEN:
        raise ValueError("integrated G1 balances are defined for viscous Taylor-Green runs")
    if len(samples) < 3 or len(samples) % 2 == 0:
        raise ValueError("G1 balance samples must form an odd endpoint prefix")

    integrated_enstrophy = composite_simpson_prefixes(
        tuple(sample.enstrophy for sample in samples),
        config.time_step,
    )
    integrated_stretching = composite_simpson_prefixes(
        tuple(sample.vortex_stretching for sample in samples),
        config.time_step,
    )
    integrated_palinstrophy = composite_simpson_prefixes(
        tuple(sample.palinstrophy for sample in samples),
        config.time_step,
    )
    initial = samples[0]
    kinetic_floor = 1.0e-14 * initial.kinetic_energy
    enstrophy_floor = 1.0e-14 * initial.enstrophy
    prefixes = []
    for integral_index, step_index in enumerate(range(2, len(samples), 2)):
        terminal = samples[step_index]
        enstrophy_integral = integrated_enstrophy[integral_index]
        stretching_integral = integrated_stretching[integral_index]
        palinstrophy_integral = integrated_palinstrophy[integral_index]
        kinetic_change = terminal.kinetic_energy - initial.kinetic_energy
        kinetic_dissipation = 2.0 * config.viscosity * enstrophy_integral
        kinetic_residual = abs(kinetic_change + kinetic_dissipation) / max(
            abs(kinetic_change),
            abs(kinetic_dissipation),
            kinetic_floor,
        )
        enstrophy_change = terminal.enstrophy - initial.enstrophy
        palinstrophy_dissipation = config.viscosity * palinstrophy_integral
        enstrophy_residual = abs(
            enstrophy_change - stretching_integral + palinstrophy_dissipation
        ) / max(
            abs(enstrophy_change),
            abs(stretching_integral),
            abs(palinstrophy_dissipation),
            enstrophy_floor,
        )
        prefixes.append(
            G1BalancePrefix(
                step_index=step_index,
                physical_time=terminal.physical_time,
                integrated_enstrophy=enstrophy_integral,
                integrated_vortex_stretching=stretching_integral,
                integrated_palinstrophy=palinstrophy_integral,
                kinetic_energy_residual=kinetic_residual,
                enstrophy_residual=enstrophy_residual,
            )
        )
    return G1BalanceLedger(run_id=config.run_id, prefixes=tuple(prefixes))


def derive_amplitude_ray_coefficients(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
) -> AmplitudeRayCoefficients:
    shape_hat = operators.project(shape_hat)
    vorticity_hat = operators.curl_hat(shape_hat)
    kinetic_energy_quadratic = 0.5 * operators.energy_inner_product(shape_hat, shape_hat)
    enstrophy_quadratic = 0.5 * operators.energy_inner_product(
        vorticity_hat,
        vorticity_hat,
    )
    if enstrophy_quadratic <= 0.0:
        raise ZeroEnstrophyError("amplitude-ray coefficients require positive enstrophy")

    nonlinear_hat = operators.nonlinear_hat(shape_hat)
    viscous_shape_hat = np.asarray(
        operators.wave_number_squared * shape_hat,
        dtype=np.complex128,
    )
    nonlinear_vorticity_hat = operators.curl_hat(nonlinear_hat)
    viscous_vorticity_hat = operators.curl_hat(viscous_shape_hat)
    enstrophy_production_cubic = operators.energy_inner_product(
        vorticity_hat,
        nonlinear_vorticity_hat,
    )
    enstrophy_production_viscous_quadratic = operators.energy_inner_product(
        vorticity_hat,
        viscous_vorticity_hat,
    )

    nonlinear_linearization_hat = operators.linearized_nonlinear_hat(
        shape_hat,
        nonlinear_hat,
    )
    viscous_linearization_hat = operators.linearized_nonlinear_hat(
        shape_hat,
        viscous_shape_hat,
    )
    viscous_nonlinear_hat = np.asarray(
        operators.wave_number_squared * nonlinear_hat,
        dtype=np.complex128,
    )
    twice_viscous_shape_hat = np.asarray(
        operators.wave_number_squared * viscous_shape_hat,
        dtype=np.complex128,
    )
    second_enstrophy_derivative_quartic = operators.energy_inner_product(
        nonlinear_vorticity_hat,
        nonlinear_vorticity_hat,
    ) + operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(nonlinear_linearization_hat),
    )
    second_enstrophy_derivative_cubic = -2.0 * operators.energy_inner_product(
        nonlinear_vorticity_hat,
        viscous_vorticity_hat,
    ) - operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(viscous_linearization_hat + viscous_nonlinear_hat),
    )
    second_enstrophy_derivative_quadratic = operators.energy_inner_product(
        viscous_vorticity_hat,
        viscous_vorticity_hat,
    ) + operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(twice_viscous_shape_hat),
    )

    critical_efficiency_derivative_constant = (
        enstrophy_quadratic * second_enstrophy_derivative_quartic
        - 2.0 * enstrophy_production_cubic**2
    )
    critical_efficiency_derivative_linear = (
        enstrophy_quadratic * second_enstrophy_derivative_cubic
        + 4.0 * enstrophy_production_cubic * enstrophy_production_viscous_quadratic
    )
    critical_efficiency_derivative_quadratic = (
        enstrophy_quadratic * second_enstrophy_derivative_quadratic
        - 2.0 * enstrophy_production_viscous_quadratic**2
    )
    return AmplitudeRayCoefficients(
        kinetic_energy_quadratic=kinetic_energy_quadratic,
        enstrophy_quadratic=enstrophy_quadratic,
        enstrophy_production_cubic=enstrophy_production_cubic,
        enstrophy_production_viscous_quadratic=(enstrophy_production_viscous_quadratic),
        second_enstrophy_derivative_quartic=second_enstrophy_derivative_quartic,
        second_enstrophy_derivative_cubic=second_enstrophy_derivative_cubic,
        second_enstrophy_derivative_quadratic=second_enstrophy_derivative_quadratic,
        critical_efficiency_derivative_constant=(critical_efficiency_derivative_constant),
        critical_efficiency_derivative_linear=critical_efficiency_derivative_linear,
        critical_efficiency_derivative_quadratic=(critical_efficiency_derivative_quadratic),
    )


@validate_call(config=RAY_VALIDATION_CONFIG)
def evaluate_amplitude_ray_diagnostics(
    operators: SpectralOperators,
    coefficients: AmplitudeRayCoefficients,
    amplitude: RayAmplitude,
) -> CriticalEfficiencyDiagnostics:
    viscosity = operators.config.viscosity
    inverse_amplitude = 1.0 / amplitude
    kinetic_energy = coefficients.kinetic_energy_quadratic * amplitude**2
    enstrophy = coefficients.enstrophy_quadratic * amplitude**2
    enstrophy_production = (
        coefficients.enstrophy_production_cubic * amplitude**3
        - viscosity * coefficients.enstrophy_production_viscous_quadratic * amplitude**2
    )
    second_enstrophy_derivative = (
        coefficients.second_enstrophy_derivative_quartic * amplitude**4
        + viscosity * coefficients.second_enstrophy_derivative_cubic * amplitude**3
        + viscosity**2 * coefficients.second_enstrophy_derivative_quadratic * amplitude**2
    )
    critical_efficiency_prefactor = (
        operators.config.side_length * viscosity / coefficients.enstrophy_quadratic**2
    )
    critical_efficiency = critical_efficiency_prefactor * (
        coefficients.enstrophy_production_cubic * inverse_amplitude
        - viscosity * coefficients.enstrophy_production_viscous_quadratic * inverse_amplitude**2
    )
    derivative_prefactor = (
        operators.config.side_length * viscosity / coefficients.enstrophy_quadratic**3
    )
    critical_efficiency_derivative = derivative_prefactor * (
        coefficients.critical_efficiency_derivative_constant
        + viscosity * coefficients.critical_efficiency_derivative_linear * inverse_amplitude
        + viscosity**2
        * coefficients.critical_efficiency_derivative_quadratic
        * inverse_amplitude**2
    )
    return CriticalEfficiencyDiagnostics(
        kinetic_energy=kinetic_energy,
        enstrophy=enstrophy,
        enstrophy_production=enstrophy_production,
        second_enstrophy_derivative=second_enstrophy_derivative,
        critical_efficiency=critical_efficiency,
        critical_efficiency_derivative=critical_efficiency_derivative,
    )


def compute_critical_efficiency_diagnostics(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
) -> CriticalEfficiencyDiagnostics:
    projected_velocity = operators.project(velocity_hat)
    vorticity_hat = operators.curl_hat(projected_velocity)
    kinetic_energy = 0.5 * operators.energy_inner_product(
        projected_velocity,
        projected_velocity,
    )
    enstrophy = 0.5 * operators.energy_inner_product(vorticity_hat, vorticity_hat)
    if enstrophy <= 0.0:
        raise ZeroEnstrophyError("critical-efficiency diagnostics require positive enstrophy")

    rhs_hat = operators.rhs_hat(projected_velocity)
    vorticity_rhs_hat = operators.curl_hat(rhs_hat)
    enstrophy_production = operators.energy_inner_product(
        vorticity_hat,
        vorticity_rhs_hat,
    )
    linearized_rhs_hat = operators.linearized_rhs_hat(
        projected_velocity,
        rhs_hat,
    )
    second_enstrophy_derivative = operators.energy_inner_product(
        vorticity_rhs_hat,
        vorticity_rhs_hat,
    ) + operators.energy_inner_product(
        vorticity_hat,
        operators.curl_hat(linearized_rhs_hat),
    )
    critical_efficiency = (
        operators.config.side_length
        * operators.config.viscosity
        * enstrophy_production
        / enstrophy**2
    )
    critical_efficiency_derivative = (
        operators.config.side_length
        * operators.config.viscosity
        * (enstrophy * second_enstrophy_derivative - 2.0 * enstrophy_production**2)
        / enstrophy**3
    )
    return CriticalEfficiencyDiagnostics(
        kinetic_energy=kinetic_energy,
        enstrophy=enstrophy,
        enstrophy_production=enstrophy_production,
        second_enstrophy_derivative=second_enstrophy_derivative,
        critical_efficiency=critical_efficiency,
        critical_efficiency_derivative=critical_efficiency_derivative,
    )
