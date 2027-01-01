from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.experiments import genuine_3d_accumulated_action_search as b185
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators


def fast_config() -> b185.B185PilotConfig:
    return b185.B185PilotConfig(
        candidates=2,
        grid_size=14,
        refinement_grid_size=20,
        refinement_candidates=1,
        steps=4,
        step_size=1.0e-3,
    )


def test_ladder_has_connected_rank_three_triads() -> None:
    parameters = b185.deterministic_parameters(fast_config(), 0)
    network = b185.ladder_network(parameters)

    assert network.representative_support == tuple(sorted(b185.LADDER_SUPPORT))
    assert network.triads == b185.LADDER_TRIADS
    assert network.support_rank == 3
    assert network.connected
    assert network.active_bandwidth == 2


def test_ladder_field_is_hermitian_transverse_mean_zero_and_strictly_dealiased() -> None:
    config = fast_config()
    parameters = b185.deterministic_parameters(config, 0)
    operators = SpectralOperators(
        SpectralRunConfig(
            grid_size=config.grid_size,
            viscosity=config.viscosity,
            side_length=config.side_length,
            seed=config.seed,
            active_bandwidth=2,
            absolute_tolerance=config.absolute_tolerance,
            relative_tolerance=config.relative_tolerance,
        )
    )
    audit = b185._field_audit(operators, b185.construct_ladder_field(operators, parameters))
    diagnostics = compute_critical_efficiency_diagnostics(
        operators, b185.construct_ladder_field(operators, parameters)
    )

    assert audit.support_rank == 3
    assert audit.triads_connected
    assert audit.hermitian_error < 1.0e-14
    assert audit.divergence_error < 1.0e-14
    assert audit.zero_mode_error == 0.0
    assert audit.strict_mask_error == 0.0
    assert diagnostics.enstrophy / config.viscosity**2 == pytest.approx(
        parameters.reference_enstrophy_over_nu_squared,
        rel=2.0e-15,
    )


def test_deterministic_pilot_replays_in_candidate_order() -> None:
    first = b185.run_b185_pilot(fast_config())
    second = b185.run_b185_pilot(fast_config())

    assert first == second
    assert tuple(candidate.parameters.candidate_index for candidate in first.candidates) == (0, 1)
    assert tuple(candidate.parameters.random_seed for candidate in first.candidates) == (
        185000,
        185001,
    )
    assert all(
        candidate.initial_enstrophy_over_nu_squared
        == pytest.approx(candidate.parameters.reference_enstrophy_over_nu_squared)
        for candidate in first.candidates
    )
    assert all(
        candidate.initial_enstrophy_over_nu_squared <= b185.B182_REFERENCE_ENSTROPHY_RATIO_UPPER
        for candidate in first.candidates
    )
    assert first.candidates[0].initial_enstrophy_over_nu_squared == pytest.approx(
        b185.REFERENCE_ENSTROPHY_RATIO_LOWER
    )
    assert first.candidates[-1].initial_enstrophy_over_nu_squared == pytest.approx(
        b185.REFERENCE_ENSTROPHY_RATIO_STRICT_UPPER
    )
    assert first.ranking_metric == "maximum_global_gap_over_c0_including_launch"
    assert all(
        candidate.maximum_global_gap_over_c0 >= candidate.initial_gap_over_c0
        for candidate in first.candidates
    )
    assert all(
        candidate.maximum_nonnegative_sigma_gap_over_c0 == candidate.initial_gap_over_c0
        for candidate in first.candidates
    )
    assert all(
        candidate.maximum_post_launch_global_gap_gain is not None for candidate in first.candidates
    )
    assert all(
        candidate.maximum_post_launch_gap_gain_on_nonnegative_excursion is None
        for candidate in first.candidates
    )
    assert all(candidate.final_log_enstrophy < 0.0 for candidate in first.candidates)
    assert len(first.refinements) == 1
    refinement = first.refinements[0]
    assert (
        refinement.candidate_index
        == max(
            first.candidates,
            key=lambda candidate: candidate.maximum_global_gap_over_c0,
        ).parameters.candidate_index
    )
    assert refinement.refined_grid_size > refinement.baseline_grid_size
    assert refinement.refined_step_size == refinement.baseline_step_size / 2.0
    assert refinement.sampled_global_contact_flags_agree
    assert refinement.sampled_nonnegative_sigma_contact_flags_agree
    assert refinement.all_runs_completed_horizon
    assert refinement.baseline_final_log_enstrophy < 0.0
    assert refinement.spatial_final_log_enstrophy < 0.0
    assert refinement.temporal_final_log_enstrophy < 0.0
    assert refinement.temporal_final_log_enstrophy_absolute_difference < 1.0e-10
    assert refinement.spatial_final_log_enstrophy_absolute_difference < 1.0e-10


def test_ratio_endpoint_is_the_greatest_binary64_strictly_below_exact_u() -> None:
    greatest_float_below_u = b185.B182_REFERENCE_ENSTROPHY_RATIO_UPPER

    assert (
        Fraction.from_float(greatest_float_below_u)
        < b185.B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER
    )
    assert (
        Fraction.from_float(math.nextafter(greatest_float_below_u, math.inf))
        >= b185.B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER
    )
    assert b185.REFERENCE_ENSTROPHY_RATIO_STRICT_UPPER == math.nextafter(
        greatest_float_below_u, 0.0
    )


def test_upward_contact_bracket_detects_only_negative_to_nonnegative_crossing() -> None:
    bracket = b185.first_upward_crossing_bracket((0.0, 0.1, 0.2), (-2.0, -1.0, 0.5))

    assert bracket == (0.1, 0.2)
    assert b185.first_upward_crossing_bracket((0.0, 0.1), (-2.0, -1.0)) is None
    assert b185.first_upward_crossing_bracket((0.0, 0.1), (0.0, -1.0)) == (0.0, 0.0)


def test_b184_fuel_coordinates_and_etdrk2_step_are_finite() -> None:
    config = fast_config()
    parameters = b185.deterministic_parameters(config, 0)
    operators = b185._operators(config)
    state = b185.construct_ladder_field(operators, parameters)
    updated = b185.etdrk2_step(operators, state, config.step_size)

    sigma = 0.25
    speed = b185.fuel_speed(0.5, 0.25, 2.0, 3.0, 7.0, sigma)
    gap = b185.gap_over_c0(0.5, 0.25, 2.0, 3.0, 7.0, sigma)
    negative_sigma_gap = b185.gap_over_c0(0.5, 0.25, 2.0, 1.0, -3.0, -2.0)
    fuel = b185.spent_kinetic_fuel(0.5, 0.25, 2.0, 5.0, 4.0)
    assert gap == pytest.approx((1.0 + sigma) * (speed - 1.0))
    assert math.isfinite(negative_sigma_gap)
    assert fuel == 4.0
    assert b185.fuel_identity_error(2.5, 2.5) == 0.0
    assert math.isfinite(float(np.max(np.abs(updated))))
    assert np.max(np.abs(updated * np.logical_not(operators.dealias_mask))) == 0.0


def test_negative_production_does_not_terminate_the_horizon() -> None:
    config = fast_config()
    candidate = next(
        result
        for result in b185.run_b185_pilot(config).candidates
        if result.minimum_enstrophy_production < 0.0
    )

    assert candidate.rejection_reason is b185.RejectionReason.HORIZON_COMPLETED
    assert candidate.sampled_state_count == config.steps + 1
    assert candidate.maximum_legacy_positive_arc_zeta is None
    assert candidate.maximum_height_minus_spent_fuel == 0.0


def test_truth_boundary_cannot_promote_reconnaissance_to_a_theorem() -> None:
    truth = b185.run_b185_pilot(fast_config()).truth

    assert truth.b184_kinetic_fuel_coordinate_evaluated
    assert truth.negative_production_detours_retained
    assert truth.numerical_reconnaissance_only
    assert not truth.trajectory_enclosure_proved
    assert not truth.first_contact_proved
    assert not truth.continuous_event_ordering_proved
    assert not truth.fuel_quadrature_remainder_bound_proved
    assert truth.resolution_timestep_refinement_completed
    assert not truth.continuation_proved
    assert not truth.global_regularity_proved
    assert not truth.clay_problem_solved
    with pytest.raises(ValidationError):
        truth.model_validate({**truth.model_dump(), "clay_problem_solved": True})
