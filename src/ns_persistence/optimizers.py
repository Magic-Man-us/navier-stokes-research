from __future__ import annotations

import numpy as np
from pydantic import ConfigDict, validate_call

from ns_persistence.diagnostics import (
    compute_critical_efficiency_diagnostics,
    derive_amplitude_ray_coefficients,
)
from ns_persistence.models import (
    AmplitudeRayOptimum,
    FixedBandwidthFrontierRow,
    IncreasingBandwidthFrontierRow,
    SpectralRunConfig,
    ViabilityCandidate,
    ViabilityExperimentConfig,
    ViabilityExperimentResult,
    ViabilitySearchConfig,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    AbsoluteTolerance,
    ActiveBandwidth,
    CandidateIndex,
    EnergyCap,
    EvidenceTier,
    FourierMode,
    FourierVelocityField,
    GridSize,
    RayPolynomialCoefficient,
)

FLOAT_ROUNDING_MARGIN = 32.0 * np.finfo(np.float64).eps
RAY_VALIDATION_CONFIG = ConfigDict(strict=True, arbitrary_types_allowed=True)


def _real_polynomial_roots(
    quadratic: RayPolynomialCoefficient,
    linear: RayPolynomialCoefficient,
    constant: RayPolynomialCoefficient,
) -> tuple[RayPolynomialCoefficient, ...]:
    coefficient_scale = max(abs(quadratic), abs(linear), abs(constant))
    if coefficient_scale == 0.0:
        return ()
    zero_threshold = FLOAT_ROUNDING_MARGIN * coefficient_scale
    if abs(quadratic) <= zero_threshold:
        if abs(linear) <= zero_threshold:
            return ()
        return (-constant / linear,)

    discriminant = linear**2 - 4.0 * quadratic * constant
    discriminant_scale = linear**2 + abs(4.0 * quadratic * constant)
    discriminant_threshold = FLOAT_ROUNDING_MARGIN * discriminant_scale
    if discriminant < -discriminant_threshold:
        return ()
    square_root = np.sqrt(max(discriminant, 0.0))
    stable_numerator = -0.5 * (linear + np.copysign(square_root, linear))
    if stable_numerator == 0.0:
        return (-linear / (2.0 * quadratic),)
    first_root = stable_numerator / quadratic
    second_root = constant / stable_numerator
    if first_root == second_root:
        return (first_root,)
    return (first_root, second_root)


@validate_call(config=RAY_VALIDATION_CONFIG)
def optimize_amplitude_ray(
    operators: SpectralOperators,
    shape_hat: FourierVelocityField,
    energy_cap: EnergyCap,
    absolute_tolerance: AbsoluteTolerance,
) -> AmplitudeRayOptimum | None:
    coefficients = derive_amplitude_ray_coefficients(operators, shape_hat)
    viscosity = operators.config.viscosity
    derivative_prefactor = (
        operators.config.side_length
        * viscosity
        / coefficients.enstrophy_quadratic**3
    )
    minimum_inverse_amplitude = np.sqrt(
        coefficients.kinetic_energy_quadratic / energy_cap
    )
    feasibility_quadratic = (
        derivative_prefactor
        * viscosity**2
        * coefficients.critical_efficiency_derivative_quadratic
    )
    feasibility_linear = (
        derivative_prefactor
        * viscosity
        * coefficients.critical_efficiency_derivative_linear
    )
    feasibility_constant = (
        derivative_prefactor
        * coefficients.critical_efficiency_derivative_constant
        + absolute_tolerance
    )
    candidate_inverse_amplitudes = {
        float(minimum_inverse_amplitude),
        float(np.nextafter(minimum_inverse_amplitude, np.inf)),
    }
    efficiency_vertex = (
        coefficients.enstrophy_production_cubic
        / (
            2.0
            * viscosity
            * coefficients.enstrophy_production_viscous_quadratic
        )
    )
    if efficiency_vertex > 0.0:
        candidate_inverse_amplitudes.add(float(efficiency_vertex))
    for root in _real_polynomial_roots(
        feasibility_quadratic,
        feasibility_linear,
        feasibility_constant,
    ):
        candidate_inverse_amplitudes.update(
            {
                root,
                float(np.nextafter(root, -np.inf)),
                float(np.nextafter(root, np.inf)),
            }
        )

    best: AmplitudeRayOptimum | None = None
    projected_shape_hat = operators.project(shape_hat)
    for inverse_amplitude in candidate_inverse_amplitudes:
        if inverse_amplitude < minimum_inverse_amplitude or inverse_amplitude <= 0.0:
            continue
        amplitude = 1.0 / inverse_amplitude
        diagnostics = compute_critical_efficiency_diagnostics(
            operators,
            amplitude * projected_shape_hat,
        )
        if diagnostics.kinetic_energy > energy_cap:
            continue
        if diagnostics.critical_efficiency_derivative < -absolute_tolerance:
            continue
        optimum = AmplitudeRayOptimum(
            amplitude=float(amplitude),
            coefficients=coefficients,
            diagnostics=diagnostics,
        )
        if (
            best is None
            or optimum.diagnostics.critical_efficiency
            > best.diagnostics.critical_efficiency
        ):
            best = optimum
    return best


def _canonical_modes(active_bandwidth: ActiveBandwidth) -> tuple[FourierMode, ...]:
    modes: list[FourierMode] = []
    mode_axis = range(-active_bandwidth, active_bandwidth + 1)
    for first in mode_axis:
        for second in mode_axis:
            for third in mode_axis:
                mode = (first, second, third)
                first_nonzero = next((component for component in mode if component != 0), 0)
                if first_nonzero > 0:
                    modes.append(mode)
    return tuple(modes)


def _mode_index(mode: FourierMode, grid_size: GridSize) -> FourierMode:
    return (
        mode[0] % grid_size,
        mode[1] % grid_size,
        mode[2] % grid_size,
    )


@validate_call(config=RAY_VALIDATION_CONFIG)
def generate_candidate_velocity_hat(
    config: ViabilitySearchConfig,
    candidate_index: CandidateIndex,
) -> FourierVelocityField:
    if candidate_index >= config.candidate_count:
        raise ValueError("candidate index must be smaller than the configured candidate count")
    active_bandwidth = config.run.active_bandwidth
    if active_bandwidth is None:
        raise ValueError("viability candidate generation requires an active bandwidth")

    operators = SpectralOperators(config.run)
    velocity_hat = np.zeros(operators.velocity_shape, dtype=np.complex128)
    random = np.random.default_rng(
        np.random.SeedSequence((config.run.seed, candidate_index))
    )
    for mode in _canonical_modes(active_bandwidth):
        coefficient = random.standard_normal(3) + 1j * random.standard_normal(3)
        index = _mode_index(mode, config.run.grid_size)
        negative_mode = (-mode[0], -mode[1], -mode[2])
        negative_index = _mode_index(negative_mode, config.run.grid_size)
        velocity_hat[:, index[0], index[1], index[2]] = coefficient
        velocity_hat[:, negative_index[0], negative_index[1], negative_index[2]] = (
            np.conjugate(coefficient)
        )

    projected = operators.project(velocity_hat)
    kinetic_energy = 0.5 * operators.energy_inner_product(projected, projected)
    if kinetic_energy <= 0.0:
        raise ValueError("candidate basis produced zero kinetic energy")
    target_energy = config.energy_cap * (1.0 - FLOAT_ROUNDING_MARGIN)
    energy_scale = np.sqrt(target_energy / kinetic_energy)
    return np.asarray(energy_scale * projected, dtype=np.complex128)


@validate_call(config=RAY_VALIDATION_CONFIG)
def optimize_candidate_on_ray(
    config: ViabilitySearchConfig,
    candidate_index: CandidateIndex,
) -> ViabilityCandidate | None:
    operators = SpectralOperators(config.run)
    shape_hat = generate_candidate_velocity_hat(config, candidate_index)
    optimum = optimize_amplitude_ray(
        operators,
        shape_hat,
        config.energy_cap,
        config.run.absolute_tolerance,
    )
    if optimum is None:
        return None
    return ViabilityCandidate(
        candidate_index=candidate_index,
        ray_amplitude=optimum.amplitude,
        diagnostics=optimum.diagnostics,
    )


def _best_feasible_candidate(config: ViabilitySearchConfig) -> ViabilityCandidate | None:
    best: ViabilityCandidate | None = None
    for candidate_index in range(config.candidate_count):
        candidate = optimize_candidate_on_ray(config, candidate_index)
        if candidate is None:
            continue
        if (
            best is None
            or candidate.diagnostics.critical_efficiency
            > best.diagnostics.critical_efficiency
        ):
            best = candidate
    return best


def _fixed_bandwidth_row(config: ViabilitySearchConfig) -> FixedBandwidthFrontierRow:
    active_bandwidth = config.run.active_bandwidth
    if active_bandwidth is None:
        raise ValueError("fixed-bandwidth search requires an active bandwidth")
    best = _best_feasible_candidate(config)
    if best is None:
        return FixedBandwidthFrontierRow(
            grid_size=config.run.grid_size,
            active_bandwidth=active_bandwidth,
            seed=config.run.seed,
            viscosity=config.run.viscosity,
            energy_cap=config.energy_cap,
            absolute_tolerance=config.run.absolute_tolerance,
            relative_tolerance=config.run.relative_tolerance,
            feasible=False,
            evidence_tier=EvidenceTier.NULL_RESULT,
        )
    return FixedBandwidthFrontierRow(
        grid_size=config.run.grid_size,
        active_bandwidth=active_bandwidth,
        seed=config.run.seed,
        viscosity=config.run.viscosity,
        energy_cap=config.energy_cap,
        absolute_tolerance=config.run.absolute_tolerance,
        relative_tolerance=config.run.relative_tolerance,
        feasible=True,
        evidence_tier=EvidenceTier.LEAD,
        candidate_index=best.candidate_index,
        ray_amplitude=best.ray_amplitude,
        kinetic_energy=best.diagnostics.kinetic_energy,
        critical_efficiency=best.diagnostics.critical_efficiency,
        critical_efficiency_derivative=best.diagnostics.critical_efficiency_derivative,
    )


def _increasing_bandwidth_row(
    config: ViabilitySearchConfig,
) -> IncreasingBandwidthFrontierRow:
    active_bandwidth = config.run.active_bandwidth
    if active_bandwidth is None:
        raise ValueError("increasing-bandwidth search requires an active bandwidth")
    best = _best_feasible_candidate(config)
    if best is None:
        return IncreasingBandwidthFrontierRow(
            grid_size=config.run.grid_size,
            active_bandwidth=active_bandwidth,
            seed=config.run.seed,
            viscosity=config.run.viscosity,
            energy_cap=config.energy_cap,
            absolute_tolerance=config.run.absolute_tolerance,
            relative_tolerance=config.run.relative_tolerance,
            feasible=False,
            evidence_tier=EvidenceTier.NULL_RESULT,
        )
    return IncreasingBandwidthFrontierRow(
        grid_size=config.run.grid_size,
        active_bandwidth=active_bandwidth,
        seed=config.run.seed,
        viscosity=config.run.viscosity,
        energy_cap=config.energy_cap,
        absolute_tolerance=config.run.absolute_tolerance,
        relative_tolerance=config.run.relative_tolerance,
        feasible=True,
        evidence_tier=EvidenceTier.LEAD,
        candidate_index=best.candidate_index,
        ray_amplitude=best.ray_amplitude,
        kinetic_energy=best.diagnostics.kinetic_energy,
        critical_efficiency=best.diagnostics.critical_efficiency,
        critical_efficiency_derivative=best.diagnostics.critical_efficiency_derivative,
    )


def _search_config(
    experiment: ViabilityExperimentConfig,
    grid_size: GridSize,
    active_bandwidth: ActiveBandwidth,
) -> ViabilitySearchConfig:
    run = SpectralRunConfig(
        grid_size=grid_size,
        viscosity=experiment.viscosity,
        side_length=experiment.side_length,
        seed=experiment.seed,
        active_bandwidth=active_bandwidth,
        absolute_tolerance=experiment.absolute_tolerance,
        relative_tolerance=experiment.relative_tolerance,
    )
    return ViabilitySearchConfig(
        run=run,
        energy_cap=experiment.energy_cap,
        candidate_count=experiment.candidate_count,
    )


def run_viability_experiment(
    config: ViabilityExperimentConfig,
) -> ViabilityExperimentResult:
    fixed_rows = tuple(
        _fixed_bandwidth_row(
            _search_config(
                config,
                grid_size,
                config.fixed_bandwidth.active_bandwidth,
            )
        )
        for grid_size in config.fixed_bandwidth.grid_sizes
    )
    increasing_rows = tuple(
        _increasing_bandwidth_row(_search_config(config, grid_size, active_bandwidth))
        for grid_size, active_bandwidth in zip(
            config.increasing_bandwidth.grid_sizes,
            config.increasing_bandwidth.active_bandwidths,
            strict=True,
        )
    )
    return ViabilityExperimentResult(config=config, rows=fixed_rows + increasing_rows)
