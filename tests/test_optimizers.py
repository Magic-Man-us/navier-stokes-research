from __future__ import annotations

import numpy as np
import pytest

from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.models import (
    FixedBandwidthFrontierRow,
    FixedBandwidthRefinement,
    IncreasingBandwidthFrontierRow,
    IncreasingBandwidthRefinement,
    SpectralRunConfig,
    ViabilityExperimentConfig,
    ViabilityExperimentResult,
    ViabilitySearchConfig,
)
from ns_persistence.optimizers import (
    generate_candidate_velocity_hat,
    run_viability_experiment,
)
from ns_persistence.spectral import SpectralOperators

FIXED_BANDWIDTH = 2
GRID_SIZES = (12, 16)
INCREASING_BANDWIDTHS = (2, 4)
VISCOSITY = 0.01
SIDE_LENGTH = 2.0 * np.pi
ENERGY_CAP = 100.0
ABSOLUTE_TOLERANCE = 1.0e-10
RELATIVE_TOLERANCE = 1.0e-10
CANDIDATE_COUNT = 4
SEED = 871


def experiment_config() -> ViabilityExperimentConfig:
    return ViabilityExperimentConfig(
        viscosity=VISCOSITY,
        side_length=SIDE_LENGTH,
        seed=SEED,
        energy_cap=ENERGY_CAP,
        candidate_count=CANDIDATE_COUNT,
        absolute_tolerance=ABSOLUTE_TOLERANCE,
        relative_tolerance=RELATIVE_TOLERANCE,
        fixed_bandwidth=FixedBandwidthRefinement(
            grid_sizes=GRID_SIZES,
            active_bandwidth=FIXED_BANDWIDTH,
        ),
        increasing_bandwidth=IncreasingBandwidthRefinement(
            grid_sizes=GRID_SIZES,
            active_bandwidths=INCREASING_BANDWIDTHS,
        ),
    )


def search_config_for_row(
    experiment: ViabilityExperimentConfig,
    row: FixedBandwidthFrontierRow | IncreasingBandwidthFrontierRow,
) -> ViabilitySearchConfig:
    run = SpectralRunConfig(
        grid_size=row.grid_size,
        viscosity=row.viscosity,
        side_length=experiment.side_length,
        seed=row.seed,
        active_bandwidth=row.active_bandwidth,
        absolute_tolerance=row.absolute_tolerance,
        relative_tolerance=row.relative_tolerance,
    )
    return ViabilitySearchConfig(
        run=run,
        energy_cap=row.energy_cap,
        candidate_count=experiment.candidate_count,
    )


def coefficient_at_mode(
    velocity_hat: np.ndarray[tuple[int, ...], np.dtype[np.complex128]],
    mode: tuple[int, int, int],
) -> np.ndarray[tuple[int, ...], np.dtype[np.complex128]]:
    grid_size = velocity_hat.shape[1]
    index = tuple(component % grid_size for component in mode)
    return velocity_hat[:, index[0], index[1], index[2]]


def test_viability_search_is_seeded_and_serializable() -> None:
    config = experiment_config()

    first = run_viability_experiment(config)
    second = run_viability_experiment(config)
    first_json = first.model_dump_json()

    assert first_json == second.model_dump_json()
    assert ViabilityExperimentResult.model_validate_json(first_json) == first
    for row in first.rows:
        assert row.grid_size in GRID_SIZES
        assert row.active_bandwidth >= 1
        assert row.viscosity == VISCOSITY
        assert row.energy_cap == ENERGY_CAP
        assert isinstance(row.feasible, bool)
        assert row.absolute_tolerance == ABSOLUTE_TOLERANCE
        assert row.relative_tolerance == RELATIVE_TOLERANCE
        assert row.evidence_tier.value in {"null_result", "lead"}


def test_reported_candidates_satisfy_constraints() -> None:
    config = experiment_config()
    result = run_viability_experiment(config)
    feasible_rows = [row for row in result.rows if row.feasible]

    assert feasible_rows
    for row in feasible_rows:
        assert row.candidate_index is not None
        search = search_config_for_row(config, row)
        operators = SpectralOperators(search.run)
        candidate_shape = generate_candidate_velocity_hat(search, row.candidate_index)
        assert row.ray_amplitude is not None
        candidate = row.ray_amplitude * candidate_shape
        diagnostics = compute_critical_efficiency_diagnostics(operators, candidate)

        assert diagnostics.kinetic_energy <= row.energy_cap
        assert diagnostics.critical_efficiency_derivative >= -row.absolute_tolerance
        assert row.kinetic_energy == pytest.approx(diagnostics.kinetic_energy)
        assert row.critical_efficiency == pytest.approx(diagnostics.critical_efficiency)
        assert row.critical_efficiency_derivative == pytest.approx(
            diagnostics.critical_efficiency_derivative
        )


def test_refinement_modes_distinguish_discretization_from_new_degrees_of_freedom() -> None:
    config = experiment_config()
    result = run_viability_experiment(config)
    fixed_rows = [row for row in result.rows if isinstance(row, FixedBandwidthFrontierRow)]
    increasing_rows = [
        row for row in result.rows if isinstance(row, IncreasingBandwidthFrontierRow)
    ]

    assert [row.active_bandwidth for row in fixed_rows] == [2, 2]
    assert [row.active_bandwidth for row in increasing_rows] == [2, 4]

    fixed_candidates = [
        generate_candidate_velocity_hat(search_config_for_row(config, row), 0)
        for row in fixed_rows
    ]
    for mode in ((1, 0, 0), (1, -1, 2), (-2, 2, 1)):
        assert coefficient_at_mode(fixed_candidates[0], mode) == pytest.approx(
            coefficient_at_mode(fixed_candidates[1], mode), abs=1.0e-14
        )
    assert np.linalg.norm(coefficient_at_mode(fixed_candidates[0], (3, 0, 0))) == 0.0

    enlarged = generate_candidate_velocity_hat(search_config_for_row(config, increasing_rows[1]), 0)
    assert np.linalg.norm(coefficient_at_mode(enlarged, (3, 0, 0))) > 0.0
