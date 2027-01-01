from __future__ import annotations

import numpy as np
import pytest

from ns_persistence.diagnostics import (
    compute_critical_efficiency_diagnostics,
    derive_amplitude_ray_coefficients,
    evaluate_amplitude_ray_diagnostics,
)
from ns_persistence.models import (
    FixedBandwidthFrontierRow,
    FixedBandwidthRefinement,
    IncreasingBandwidthRefinement,
    SpectralRunConfig,
    ViabilityExperimentConfig,
    ViabilitySearchConfig,
)
from ns_persistence.optimizers import (
    generate_candidate_velocity_hat,
    optimize_amplitude_ray,
    run_viability_experiment,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    CandidateCount,
    EnergyCap,
    FourierMode,
    FourierVelocityField,
    GridSize,
)

ACTIVE_BANDWIDTH = 2
VISCOSITY = 0.01
SIDE_LENGTH = 2.0 * np.pi
ENERGY_CAP = 1.0e6
ABSOLUTE_TOLERANCE = 1.0e-10
RELATIVE_TOLERANCE = 1.0e-10
SEED = 1


def search_config(
    grid_size: GridSize = 14,
    *,
    energy_cap: EnergyCap = ENERGY_CAP,
    candidate_count: CandidateCount = 1,
) -> ViabilitySearchConfig:
    return ViabilitySearchConfig(
        run=SpectralRunConfig(
            grid_size=grid_size,
            viscosity=VISCOSITY,
            side_length=SIDE_LENGTH,
            seed=SEED,
            active_bandwidth=ACTIVE_BANDWIDTH,
            absolute_tolerance=ABSOLUTE_TOLERANCE,
            relative_tolerance=RELATIVE_TOLERANCE,
        ),
        energy_cap=energy_cap,
        candidate_count=candidate_count,
    )


def coefficient_at_mode(
    velocity_hat: FourierVelocityField,
    mode: FourierMode,
) -> np.ndarray[tuple[int, ...], np.dtype[np.complex128]]:
    grid_size = velocity_hat.shape[1]
    index = tuple(component % grid_size for component in mode)
    return velocity_hat[:, index[0], index[1], index[2]]


def test_ray_polynomials_match_direct_diagnostics() -> None:
    config = search_config()
    operators = SpectralOperators(config.run)
    shape_hat = generate_candidate_velocity_hat(config, 0)
    coefficients = derive_amplitude_ray_coefficients(operators, shape_hat)

    for amplitude in (0.0017, 0.007, 0.031, 0.13, 0.73):
        direct = compute_critical_efficiency_diagnostics(
            operators,
            amplitude * shape_hat,
        )
        polynomial = evaluate_amplitude_ray_diagnostics(
            operators,
            coefficients,
            amplitude,
        )

        assert polynomial.enstrophy == pytest.approx(direct.enstrophy, rel=1.0e-9)
        assert polynomial.enstrophy_production == pytest.approx(
            direct.enstrophy_production,
            rel=1.0e-9,
            abs=1.0e-9,
        )
        assert polynomial.second_enstrophy_derivative == pytest.approx(
            direct.second_enstrophy_derivative,
            rel=1.0e-9,
            abs=1.0e-9,
        )
        assert polynomial.critical_efficiency == pytest.approx(
            direct.critical_efficiency,
            rel=1.0e-9,
            abs=1.0e-12,
        )
        assert polynomial.critical_efficiency_derivative == pytest.approx(
            direct.critical_efficiency_derivative,
            rel=1.0e-9,
            abs=1.0e-12,
        )


def test_closed_form_ray_optimum_matches_dense_independent_search() -> None:
    config = search_config()
    operators = SpectralOperators(config.run)
    shape_hat = generate_candidate_velocity_hat(config, 0)
    optimum = optimize_amplitude_ray(
        operators,
        shape_hat,
        config.energy_cap,
        config.run.absolute_tolerance,
    )

    assert optimum is not None
    maximum_amplitude = np.sqrt(
        config.energy_cap / optimum.coefficients.kinetic_energy_quadratic
    )
    dense_amplitudes = np.linspace(0.001 * maximum_amplitude, maximum_amplitude, 4_001)
    dense_diagnostics = [
        compute_critical_efficiency_diagnostics(operators, amplitude * shape_hat)
        for amplitude in dense_amplitudes
    ]
    dense_feasible = [
        diagnostics
        for diagnostics in dense_diagnostics
        if diagnostics.critical_efficiency_derivative >= -config.run.absolute_tolerance
    ]

    direct_optimum = compute_critical_efficiency_diagnostics(
        operators,
        optimum.amplitude * shape_hat,
    )
    assert dense_feasible
    assert direct_optimum.kinetic_energy <= config.energy_cap
    assert (
        direct_optimum.critical_efficiency_derivative
        >= -config.run.absolute_tolerance
    )
    assert direct_optimum.critical_efficiency >= max(
        diagnostics.critical_efficiency for diagnostics in dense_feasible
    )


def test_ray_frontier_dominates_feasible_cap_point() -> None:
    grid_sizes = (14, 26)
    experiment = ViabilityExperimentConfig(
        viscosity=VISCOSITY,
        side_length=SIDE_LENGTH,
        seed=SEED,
        energy_cap=ENERGY_CAP,
        candidate_count=3,
        absolute_tolerance=ABSOLUTE_TOLERANCE,
        relative_tolerance=RELATIVE_TOLERANCE,
        fixed_bandwidth=FixedBandwidthRefinement(
            grid_sizes=grid_sizes,
            active_bandwidth=ACTIVE_BANDWIDTH,
        ),
        increasing_bandwidth=IncreasingBandwidthRefinement(
            grid_sizes=grid_sizes,
            active_bandwidths=(2, 2),
        ),
    )

    fixed_rows = [
        row
        for row in run_viability_experiment(experiment).rows
        if isinstance(row, FixedBandwidthFrontierRow)
    ]
    for row in fixed_rows:
        row_search = search_config(
            row.grid_size,
            energy_cap=row.energy_cap,
            candidate_count=experiment.candidate_count,
        )
        operators = SpectralOperators(row_search.run)
        cap_diagnostics = [
            compute_critical_efficiency_diagnostics(
                operators,
                generate_candidate_velocity_hat(row_search, candidate_index),
            )
            for candidate_index in range(row_search.candidate_count)
        ]
        feasible_cap_diagnostics = [
            diagnostics
            for diagnostics in cap_diagnostics
            if diagnostics.critical_efficiency_derivative >= -row.absolute_tolerance
        ]

        assert row.feasible
        assert row.critical_efficiency is not None
        assert feasible_cap_diagnostics
        assert row.critical_efficiency >= max(
            diagnostics.critical_efficiency for diagnostics in feasible_cap_diagnostics
        )


def test_ray_optimum_is_resolution_invariant_above_quadratic_bandwidth_threshold() -> None:
    configs = (search_config(14), search_config(26))
    operators = tuple(SpectralOperators(config.run) for config in configs)
    shapes = tuple(
        generate_candidate_velocity_hat(config, 0) for config in configs
    )
    coefficients = tuple(
        derive_amplitude_ray_coefficients(operator, shape)
        for operator, shape in zip(operators, shapes, strict=True)
    )
    optima = tuple(
        optimize_amplitude_ray(
            operator,
            shape,
            config.energy_cap,
            config.run.absolute_tolerance,
        )
        for config, operator, shape in zip(configs, operators, shapes, strict=True)
    )

    assert optima[0] is not None
    assert optima[1] is not None
    for field_name, first_value in coefficients[0]:
        assert first_value == pytest.approx(
            coefficients[1].model_dump()[field_name],
            rel=1.0e-11,
            abs=1.0e-11,
        )
    assert optima[0].amplitude == pytest.approx(
        optima[1].amplitude,
        rel=1.0e-11,
        abs=1.0e-11,
    )
    assert optima[0].diagnostics.critical_efficiency == pytest.approx(
        optima[1].diagnostics.critical_efficiency,
        rel=1.0e-11,
        abs=1.0e-11,
    )
    for mode in ((1, 0, 0), (1, -1, 2), (-2, 2, 1)):
        assert coefficient_at_mode(shapes[0], mode) == pytest.approx(
            coefficient_at_mode(shapes[1], mode),
            abs=1.0e-14,
        )
