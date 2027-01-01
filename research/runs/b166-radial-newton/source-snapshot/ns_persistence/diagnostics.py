from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
from pydantic import ConfigDict, validate_call

from ns_persistence.models import AmplitudeRayCoefficients, CriticalEfficiencyDiagnostics
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    CumulativeCriticalEfficiency,
    Enstrophy,
    EnstrophyWeightedCriticalEfficiency,
    FourierVelocityField,
    PhysicalVelocityField,
    PositiveCriticalEfficiency,
    PositiveTime,
    RayAmplitude,
    SideLength,
    Viscosity,
)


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
        * (
            1 / Fraction.from_float(initial_enstrophy)
            - 1 / Fraction.from_float(final_enstrophy)
        )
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
        relative_change = (
            final_enstrophy - initial_enstrophy
        ) / initial_enstrophy
        logarithmic_change = (
            math.log1p(relative_change)
            if math.isfinite(relative_change)
            else math.log(final_enstrophy) - math.log(initial_enstrophy)
        )
    else:
        relative_change = (
            initial_enstrophy - final_enstrophy
        ) / final_enstrophy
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
        / (
            Fraction.from_float(initial_efficiency)
            * Fraction.from_float(initial_enstrophy)
        )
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


def _cross(
    left: PhysicalVelocityField,
    right: PhysicalVelocityField,
) -> PhysicalVelocityField:
    return np.stack(
        [
            left[1] * right[2] - left[2] * right[1],
            left[2] * right[0] - left[0] * right[2],
            left[0] * right[1] - left[1] * right[0],
        ]
    )


def _linearized_nonlinear_hat(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_velocity = operators.project(velocity_hat)
    projected_direction = operators.project(direction_hat)
    velocity = operators.inverse_real(projected_velocity)
    vorticity = operators.inverse_real(operators.curl_hat(projected_velocity))
    direction = operators.inverse_real(projected_direction)
    direction_vorticity = operators.inverse_real(operators.curl_hat(projected_direction))
    return operators.project(
        operators.forward(
            _cross(direction, vorticity) + _cross(velocity, direction_vorticity)
        )
    )


def _linearized_rhs_hat(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    direction_hat: FourierVelocityField,
) -> FourierVelocityField:
    projected_direction = operators.project(direction_hat)
    nonlinear_direction = _linearized_nonlinear_hat(
        operators,
        velocity_hat,
        projected_direction,
    )
    viscous_direction = (
        operators.config.viscosity * operators.wave_number_squared * projected_direction
    )
    return np.asarray(nonlinear_direction - viscous_direction, dtype=np.complex128)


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

    nonlinear_linearization_hat = _linearized_nonlinear_hat(
        operators,
        shape_hat,
        nonlinear_hat,
    )
    viscous_linearization_hat = _linearized_nonlinear_hat(
        operators,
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
        + 4.0
        * enstrophy_production_cubic
        * enstrophy_production_viscous_quadratic
    )
    critical_efficiency_derivative_quadratic = (
        enstrophy_quadratic * second_enstrophy_derivative_quadratic
        - 2.0 * enstrophy_production_viscous_quadratic**2
    )
    return AmplitudeRayCoefficients(
        kinetic_energy_quadratic=kinetic_energy_quadratic,
        enstrophy_quadratic=enstrophy_quadratic,
        enstrophy_production_cubic=enstrophy_production_cubic,
        enstrophy_production_viscous_quadratic=(
            enstrophy_production_viscous_quadratic
        ),
        second_enstrophy_derivative_quartic=second_enstrophy_derivative_quartic,
        second_enstrophy_derivative_cubic=second_enstrophy_derivative_cubic,
        second_enstrophy_derivative_quadratic=second_enstrophy_derivative_quadratic,
        critical_efficiency_derivative_constant=(
            critical_efficiency_derivative_constant
        ),
        critical_efficiency_derivative_linear=critical_efficiency_derivative_linear,
        critical_efficiency_derivative_quadratic=(
            critical_efficiency_derivative_quadratic
        ),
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
        - viscosity
        * coefficients.enstrophy_production_viscous_quadratic
        * amplitude**2
    )
    second_enstrophy_derivative = (
        coefficients.second_enstrophy_derivative_quartic * amplitude**4
        + viscosity
        * coefficients.second_enstrophy_derivative_cubic
        * amplitude**3
        + viscosity**2
        * coefficients.second_enstrophy_derivative_quadratic
        * amplitude**2
    )
    critical_efficiency_prefactor = (
        operators.config.side_length
        * viscosity
        / coefficients.enstrophy_quadratic**2
    )
    critical_efficiency = critical_efficiency_prefactor * (
        coefficients.enstrophy_production_cubic * inverse_amplitude
        - viscosity
        * coefficients.enstrophy_production_viscous_quadratic
        * inverse_amplitude**2
    )
    derivative_prefactor = (
        operators.config.side_length
        * viscosity
        / coefficients.enstrophy_quadratic**3
    )
    critical_efficiency_derivative = derivative_prefactor * (
        coefficients.critical_efficiency_derivative_constant
        + viscosity
        * coefficients.critical_efficiency_derivative_linear
        * inverse_amplitude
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
    linearized_rhs_hat = _linearized_rhs_hat(
        operators,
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
        * (
            enstrophy * second_enstrophy_derivative
            - 2.0 * enstrophy_production**2
        )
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
