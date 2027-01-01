from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from enum import StrEnum
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.lattice import integer_lattice_rank
from ns_persistence.models import ConnectedModeNetwork, HelicalModeSpec, SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    ActiveBandwidth,
    CandidateCount,
    CandidateIndex,
    FourierMode,
    FourierSupport,
    FourierTriad,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
    HelicitySign,
    InvariantError,
    RandomSeed,
)

type RealArray = npt.NDArray[np.float64]
type ParameterPayload = tuple[B185PilotConfig, CandidateIndex]

B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER = Fraction(
    6_141_946_279_742_773_657_600_000_000_000,
    1_531_093_146_204_250_943_738_539_293_717,
)
B182_REFERENCE_ENSTROPHY_RATIO_UPPER = float(B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER)
REFERENCE_ENSTROPHY_RATIO_LOWER = 0.1
REFERENCE_ENSTROPHY_RATIO_STRICT_UPPER = math.nextafter(B182_REFERENCE_ENSTROPHY_RATIO_UPPER, 0.0)

FiniteScalar = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite B185 reconnaissance scalar"),
]
PositiveScalar = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Positive B185 reconnaissance scalar"),
]
ReferenceEnstrophyRatio = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        le=B182_REFERENCE_ENSTROPHY_RATIO_UPPER,
        allow_inf_nan=False,
        description="B182-branch launch ratio E0/nu^2",
    ),
]
NonnegativeScalar = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Non-negative B185 reconnaissance scalar"),
]
NonnegativeInteger = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Non-negative B185 event count"),
]
ObservedFlag = Annotated[bool, Strict()]
PhaseSchedule = Annotated[
    tuple[FiniteScalar, FiniteScalar, FiniteScalar, FiniteScalar, FiniteScalar],
    Field(description="Five translation-gauge-fixed Fourier phases"),
]
EnergySchedule = Annotated[
    tuple[
        PositiveScalar,
        PositiveScalar,
        PositiveScalar,
        PositiveScalar,
        PositiveScalar,
        PositiveScalar,
        PositiveScalar,
        PositiveScalar,
    ],
    Field(description="Positive representative energy shares summing to one"),
]
HelicitySchedule = tuple[
    HelicitySign,
    HelicitySign,
    HelicitySign,
    HelicitySign,
    HelicitySign,
    HelicitySign,
    HelicitySign,
    HelicitySign,
]
EventBracket = tuple[FiniteScalar, FiniteScalar]

LADDER_SUPPORT: FourierSupport = (
    (1, 0, 0),
    (0, 1, 0),
    (0, 0, 1),
    (1, 1, 0),
    (1, 0, 1),
    (1, 1, 1),
    (2, 1, 0),
    (2, 1, 1),
)
LADDER_TRIADS: tuple[FourierTriad, FourierTriad, FourierTriad, FourierTriad, FourierTriad] = (
    ((1, 0, 0), (0, 1, 0), (-1, -1, 0)),
    ((1, 0, 0), (0, 0, 1), (-1, 0, -1)),
    ((1, 1, 0), (0, 0, 1), (-1, -1, -1)),
    ((1, 0, 0), (1, 1, 0), (-2, -1, 0)),
    ((2, 1, 0), (0, 0, 1), (-2, -1, -1)),
)
ACTIVE_BANDWIDTH: ActiveBandwidth = 2
DEFAULT_VISCOSITY = 0.01
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_GAMMA = 27.0 / (8.0 * math.pi**4)
DEFAULT_SEED: RandomSeed = 185_000
DEFAULT_GRID_SIZE: GridSize = 20
DEFAULT_REFINEMENT_GRID_SIZE: GridSize = 26
DEFAULT_CANDIDATES: CandidateCount = 64
DEFAULT_REFINEMENT_CANDIDATES: CandidateCount = 4
DEFAULT_STEPS: CandidateCount = 40
DEFAULT_STEP_SIZE = 5.0e-4
DEFAULT_WORKERS: CandidateCount = 1
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-11
DEFAULT_RELATIVE_TOLERANCE = 1.0e-11


class RejectionReason(StrEnum):
    HORIZON_COMPLETED = "horizon_completed"
    NONFINITE_DIAGNOSTIC = "nonfinite_diagnostic"


class _B185Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B185PilotConfig(_B185Model):
    seed: RandomSeed = DEFAULT_SEED
    candidates: CandidateCount = DEFAULT_CANDIDATES
    grid_size: GridSize = DEFAULT_GRID_SIZE
    refinement_grid_size: GridSize = DEFAULT_REFINEMENT_GRID_SIZE
    steps: CandidateCount = DEFAULT_STEPS
    step_size: PositiveScalar = DEFAULT_STEP_SIZE
    workers: CandidateCount = DEFAULT_WORKERS
    refinement_candidates: CandidateCount = DEFAULT_REFINEMENT_CANDIDATES
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    gamma: PositiveScalar = DEFAULT_GAMMA
    absolute_tolerance: PositiveScalar = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: PositiveScalar = DEFAULT_RELATIVE_TOLERANCE

    @model_validator(mode="after")
    def strict_mask_contains_ladder(self) -> Self:
        if 3 * ACTIVE_BANDWIDTH >= self.grid_size:
            raise ValueError("the strict dealiasing mask must contain the full B185 ladder")
        if self.refinement_grid_size <= self.grid_size:
            raise ValueError("the B185 refinement grid must be strictly larger")
        if self.refinement_candidates > self.candidates:
            raise ValueError("B185 cannot refine more candidates than it evaluates")
        return self


class B185Parameters(_B185Model):
    candidate_index: CandidateIndex
    random_seed: RandomSeed
    helicities: HelicitySchedule
    energy_shares: EnergySchedule
    phases: PhaseSchedule
    reference_enstrophy_over_nu_squared: ReferenceEnstrophyRatio

    @model_validator(mode="after")
    def energy_and_phase_contract(self) -> Self:
        if not math.isclose(sum(self.energy_shares), 1.0, rel_tol=0.0, abs_tol=1.0e-12):
            raise ValueError("B185 representative energy shares must sum to one")
        if not 0.15 <= sum(self.energy_shares[-2:]) <= 0.60:
            raise ValueError("the B185 high-shell energy share left its declared range")
        if any(not 0.0 <= phase < 2.0 * math.pi for phase in self.phases):
            raise ValueError("B185 phases must lie in [0, 2*pi)")
        return self


class FieldAudit(_B185Model):
    support_rank: Literal[3]
    triads_connected: Literal[True]
    hermitian_error: InvariantError
    divergence_error: InvariantError
    zero_mode_error: InvariantError
    strict_mask_error: InvariantError

    @model_validator(mode="after")
    def finite_audit(self) -> Self:
        return self


class B185CandidateResult(_B185Model):
    parameters: B185Parameters
    audit: FieldAudit
    sampled_state_count: NonnegativeInteger
    rejection_reason: RejectionReason
    first_sampled_global_contact_bracket: EventBracket | None
    first_sampled_nonnegative_sigma_contact_bracket: EventBracket | None
    enstrophy_return_count: NonnegativeInteger
    initial_enstrophy_over_nu_squared: ReferenceEnstrophyRatio
    initial_gap_over_c0: FiniteScalar
    maximum_global_gap_over_c0: FiniteScalar
    maximum_nonnegative_sigma_gap_over_c0: FiniteScalar
    maximum_post_launch_global_gap_gain: FiniteScalar | None
    maximum_post_launch_gap_gain_on_nonnegative_excursion: FiniteScalar | None
    maximum_fuel_speed: FiniteScalar
    maximum_logarithmic_height: NonnegativeScalar
    maximum_spent_kinetic_fuel: NonnegativeScalar
    maximum_height_minus_spent_fuel: FiniteScalar
    minimum_fuel_slack_before_sampled_contact: FiniteScalar
    fuel_identity_quadrature_max_error: NonnegativeScalar
    maximum_legacy_positive_arc_zeta: FiniteScalar | None
    minimum_log_enstrophy: FiniteScalar
    final_log_enstrophy: FiniteScalar
    maximum_kinetic_energy_step_increase: NonnegativeScalar
    shape_change_total_variation: NonnegativeScalar
    maximum_edge_enstrophy_fraction: NonnegativeScalar
    minimum_enstrophy_production: FiniteScalar
    sampled_global_gap_crossing: ObservedFlag
    sampled_nonnegative_sigma_gap_crossing: ObservedFlag
    observational_only: Literal[True]


class B185TruthBoundary(_B185Model):
    strict_dealiased_genuinely_three_dimensional_pilot: Literal[True]
    b184_kinetic_fuel_coordinate_evaluated: Literal[True]
    negative_production_detours_retained: Literal[True]
    numerical_reconnaissance_only: Literal[True]
    trajectory_enclosure_proved: Literal[False]
    first_contact_proved: Literal[False]
    continuous_event_ordering_proved: Literal[False]
    fuel_quadrature_remainder_bound_proved: Literal[False]
    resolution_timestep_refinement_completed: Literal[True]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B185RefinementResult(_B185Model):
    candidate_index: CandidateIndex
    baseline_grid_size: GridSize
    refined_grid_size: GridSize
    baseline_step_size: PositiveScalar
    refined_step_size: PositiveScalar
    horizon: PositiveScalar
    baseline_maximum_global_gap_over_c0: FiniteScalar
    spatial_maximum_global_gap_over_c0: FiniteScalar
    temporal_maximum_global_gap_over_c0: FiniteScalar
    spatial_gap_absolute_difference: NonnegativeScalar
    temporal_gap_absolute_difference: NonnegativeScalar
    baseline_maximum_height_minus_spent_fuel: FiniteScalar
    spatial_maximum_height_minus_spent_fuel: FiniteScalar
    temporal_maximum_height_minus_spent_fuel: FiniteScalar
    spatial_fuel_excess_absolute_difference: NonnegativeScalar
    temporal_fuel_excess_absolute_difference: NonnegativeScalar
    baseline_final_log_enstrophy: FiniteScalar
    spatial_final_log_enstrophy: FiniteScalar
    temporal_final_log_enstrophy: FiniteScalar
    spatial_final_log_enstrophy_absolute_difference: NonnegativeScalar
    temporal_final_log_enstrophy_absolute_difference: NonnegativeScalar
    maximum_refined_edge_enstrophy_fraction: NonnegativeScalar
    maximum_refined_kinetic_energy_step_increase: NonnegativeScalar
    sampled_global_contact_flags_agree: ObservedFlag
    sampled_nonnegative_sigma_contact_flags_agree: ObservedFlag
    all_runs_completed_horizon: ObservedFlag
    observational_only: Literal[True]


class B185PilotReport(_B185Model):
    schema_version: Literal["b185-genuine-3d-kinetic-fuel-contact-search-v1"]
    config: B185PilotConfig
    ranking_metric: Literal["maximum_global_gap_over_c0_including_launch"]
    candidates: tuple[B185CandidateResult, ...]
    refinements: tuple[B185RefinementResult, ...]
    truth: B185TruthBoundary

    @model_validator(mode="after")
    def candidate_schedule_is_complete(self) -> Self:
        if len(self.candidates) != self.config.candidates:
            raise ValueError("the B185 report must retain every configured candidate")
        indices = tuple(candidate.parameters.candidate_index for candidate in self.candidates)
        if indices != tuple(range(self.config.candidates)):
            raise ValueError("the B185 report candidate order must be deterministic and complete")
        if len(self.refinements) != self.config.refinement_candidates:
            raise ValueError("the B185 report must retain every configured refinement")
        expected_refinements = tuple(
            candidate.parameters.candidate_index
            for candidate in sorted(
                self.candidates,
                key=lambda candidate: (
                    -candidate.maximum_global_gap_over_c0,
                    candidate.parameters.candidate_index,
                ),
            )[: self.config.refinement_candidates]
        )
        observed_refinements = tuple(refinement.candidate_index for refinement in self.refinements)
        if observed_refinements != expected_refinements:
            raise ValueError("the B185 refinement ranking or order drifted")
        return self


def _helical_basis(mode: FourierMode, helicity: HelicitySign) -> FourierVelocityCoefficient:
    unit_mode = np.asarray(mode, dtype=np.float64)
    unit_mode /= np.linalg.norm(unit_mode)
    reference_axis = np.zeros(3, dtype=np.float64)
    reference_axis[int(np.argmin(np.abs(unit_mode)))] = 1.0
    tangent = np.cross(reference_axis, unit_mode)
    tangent /= np.linalg.norm(tangent)
    binormal = np.cross(unit_mode, tangent)
    eigenvalue = 1.0 if helicity is HelicitySign.POSITIVE else -1.0
    return np.asarray((tangent + 1j * eigenvalue * binormal) / math.sqrt(2.0), dtype=np.complex128)


def _mode_index(mode: FourierMode, grid_size: GridSize) -> FourierMode:
    return mode[0] % grid_size, mode[1] % grid_size, mode[2] % grid_size


def ladder_network(parameters: B185Parameters) -> ConnectedModeNetwork:
    phases = (0.0, 0.0, 0.0, *parameters.phases)
    modes = tuple(
        HelicalModeSpec(
            mode=mode,
            helicity=helicity,
            phase_radians=phase,
            energy_share=energy_share,
        )
        for mode, helicity, phase, energy_share in zip(
            LADDER_SUPPORT,
            parameters.helicities,
            phases,
            parameters.energy_shares,
            strict=True,
        )
    )
    return ConnectedModeNetwork(
        modes=modes,
        triads=LADDER_TRIADS,
        active_bandwidth=ACTIVE_BANDWIDTH,
    )


def deterministic_parameters(
    config: B185PilotConfig, candidate_index: CandidateIndex
) -> B185Parameters:
    random_seed = config.seed + candidate_index
    generator = np.random.default_rng(random_seed)
    high_share = 0.15 + 0.45 * float(generator.random())
    low_weights = generator.dirichlet(np.ones(6, dtype=np.float64)) * (1.0 - high_share)
    high_weights = generator.dirichlet(np.ones(2, dtype=np.float64)) * high_share
    helicity_values = generator.integers(0, 2, size=len(LADDER_SUPPORT), endpoint=False)
    helicities: HelicitySchedule = (
        HelicitySign.POSITIVE if helicity_values[0] else HelicitySign.NEGATIVE,
        HelicitySign.POSITIVE if helicity_values[1] else HelicitySign.NEGATIVE,
        HelicitySign.POSITIVE if helicity_values[2] else HelicitySign.NEGATIVE,
        HelicitySign.POSITIVE if helicity_values[3] else HelicitySign.NEGATIVE,
        HelicitySign.POSITIVE if helicity_values[4] else HelicitySign.NEGATIVE,
        HelicitySign.POSITIVE if helicity_values[5] else HelicitySign.NEGATIVE,
        HelicitySign.POSITIVE if helicity_values[6] else HelicitySign.NEGATIVE,
        HelicitySign.POSITIVE if helicity_values[7] else HelicitySign.NEGATIVE,
    )
    phase_values = generator.uniform(0.0, 2.0 * math.pi, size=5)
    phases: PhaseSchedule = (
        float(phase_values[0]),
        float(phase_values[1]),
        float(phase_values[2]),
        float(phase_values[3]),
        float(phase_values[4]),
    )
    energy_shares: EnergySchedule = (
        float(low_weights[0]),
        float(low_weights[1]),
        float(low_weights[2]),
        float(low_weights[3]),
        float(low_weights[4]),
        float(low_weights[5]),
        float(high_weights[0]),
        float(high_weights[1]),
    )
    ratio_fraction = candidate_index / (config.candidates - 1) if config.candidates > 1 else 1.0
    reference_ratio = min(
        REFERENCE_ENSTROPHY_RATIO_STRICT_UPPER,
        math.exp(
            math.log(REFERENCE_ENSTROPHY_RATIO_LOWER)
            + ratio_fraction
            * math.log(REFERENCE_ENSTROPHY_RATIO_STRICT_UPPER / REFERENCE_ENSTROPHY_RATIO_LOWER)
        ),
    )
    return B185Parameters(
        candidate_index=candidate_index,
        random_seed=random_seed,
        helicities=helicities,
        energy_shares=energy_shares,
        phases=phases,
        reference_enstrophy_over_nu_squared=reference_ratio,
    )


def _operators(config: B185PilotConfig) -> SpectralOperators:
    return SpectralOperators(
        SpectralRunConfig(
            grid_size=config.grid_size,
            viscosity=config.viscosity,
            side_length=config.side_length,
            seed=config.seed,
            active_bandwidth=ACTIVE_BANDWIDTH,
            absolute_tolerance=config.absolute_tolerance,
            relative_tolerance=config.relative_tolerance,
        )
    )


def construct_ladder_field(
    operators: SpectralOperators,
    parameters: B185Parameters,
) -> FourierVelocityField:
    network = ladder_network(parameters)
    state = np.zeros(operators.velocity_shape, dtype=np.complex128)
    for mode_spec in network.modes:
        coefficient = (
            math.sqrt(mode_spec.energy_share / operators.volume)
            * np.exp(1j * mode_spec.phase_radians)
            * _helical_basis(mode_spec.mode, mode_spec.helicity)
        )
        positive_index = _mode_index(mode_spec.mode, operators.grid_size)
        negative_mode = (-mode_spec.mode[0], -mode_spec.mode[1], -mode_spec.mode[2])
        negative_index = _mode_index(negative_mode, operators.grid_size)
        state[:, positive_index[0], positive_index[1], positive_index[2]] = coefficient
        state[:, negative_index[0], negative_index[1], negative_index[2]] = np.conjugate(
            coefficient
        )
    unit_state = operators.project(state)
    unit_vorticity = operators.curl_hat(unit_state)
    unit_enstrophy = 0.5 * operators.energy_inner_product(unit_vorticity, unit_vorticity)
    target_enstrophy = (
        parameters.reference_enstrophy_over_nu_squared * operators.config.viscosity**2
    )
    amplitude = math.sqrt(target_enstrophy / unit_enstrophy)
    return operators.project(amplitude * unit_state)


def _field_audit(operators: SpectralOperators, state: FourierVelocityField) -> FieldAudit:
    axis = np.arange(operators.grid_size)
    opposite = state[:, (-axis) % operators.grid_size, :, :]
    opposite = opposite[:, :, (-axis) % operators.grid_size, :]
    opposite = opposite[:, :, :, (-axis) % operators.grid_size]
    divergence = np.sum(operators.wave_numbers * state, axis=0)
    masked = state * np.logical_not(operators.dealias_mask)
    support_rank = integer_lattice_rank(LADDER_SUPPORT)
    network_connected = ladder_network(deterministic_parameters(B185PilotConfig(), 0)).connected
    if support_rank != 3 or not network_connected:
        raise ValueError("the B185 ladder must remain connected and genuinely rank three")
    return FieldAudit(
        support_rank=3,
        triads_connected=True,
        hermitian_error=float(np.max(np.abs(state - np.conjugate(opposite)))),
        divergence_error=float(np.max(np.abs(divergence))),
        zero_mode_error=float(np.max(np.abs(state[:, 0, 0, 0]))),
        strict_mask_error=float(np.max(np.abs(masked))),
    )


def _phi_arrays(rate: RealArray, step_size: PositiveScalar) -> tuple[RealArray, RealArray]:
    x = rate * step_size
    small = x <= 0.125
    term_one = np.ones_like(x)
    term_two = np.full_like(x, 0.5)
    sum_one = term_one.copy()
    sum_two = term_two.copy()
    for index in range(24):
        term_one = -term_one * x / (index + 2)
        term_two = -term_two * x / (index + 3)
        sum_one += term_one
        sum_two += term_two
    phi_one = np.empty_like(rate)
    phi_two = np.empty_like(rate)
    nonzero = rate > 0.0
    phi_one[nonzero] = -np.expm1(-x[nonzero]) / rate[nonzero]
    phi_two[nonzero] = (np.expm1(-x[nonzero]) + x[nonzero]) / (rate[nonzero] * x[nonzero])
    phi_one[~nonzero] = step_size
    phi_two[~nonzero] = step_size / 2.0
    return np.where(small, step_size * sum_one, phi_one), np.where(
        small, step_size * sum_two, phi_two
    )


def etdrk2_step(
    operators: SpectralOperators,
    state: FourierVelocityField,
    step_size: PositiveScalar,
) -> FourierVelocityField:
    rate = np.asarray(operators.config.viscosity * operators.wave_number_squared, dtype=np.float64)
    exponential = np.exp(-rate * step_size)
    phi_one, phi_two = _phi_arrays(rate, step_size)
    nonlinear = operators.nonlinear_hat(state)
    stage = operators.project(exponential * state + phi_one * nonlinear)
    nonlinear_stage = operators.nonlinear_hat(stage)
    return operators.project(stage + phi_two * (nonlinear_stage - nonlinear))


def first_upward_crossing_bracket(
    times: Sequence[FiniteScalar],
    values: Sequence[FiniteScalar],
) -> EventBracket | None:
    if values and values[0] >= 0.0:
        return times[0], times[0]
    for index in range(1, len(values)):
        if values[index - 1] < 0.0 <= values[index]:
            return times[index - 1], times[index]
    return None


def gap_over_c0(
    viscosity: PositiveScalar,
    gamma: PositiveScalar,
    initial_enstrophy: PositiveScalar,
    enstrophy: PositiveScalar,
    production: FiniteScalar,
    sigma: FiniteScalar,
) -> FiniteScalar:
    return viscosity**3 * production / (gamma * initial_enstrophy * enstrophy**2) - (1.0 + sigma)


def fuel_speed(
    viscosity: PositiveScalar,
    gamma: PositiveScalar,
    initial_enstrophy: PositiveScalar,
    enstrophy: PositiveScalar,
    production: FiniteScalar,
    sigma: FiniteScalar,
) -> FiniteScalar:
    return viscosity**3 * production / (gamma * initial_enstrophy * enstrophy**2 * (1.0 + sigma))


def spent_kinetic_fuel(
    viscosity: PositiveScalar,
    gamma: PositiveScalar,
    initial_enstrophy: PositiveScalar,
    reference_kinetic_energy: PositiveScalar,
    kinetic_energy: PositiveScalar,
) -> FiniteScalar:
    return (
        gamma
        * initial_enstrophy
        * (reference_kinetic_energy - kinetic_energy)
        / (2.0 * viscosity**4)
    )


def fuel_identity_error(
    integrated_fuel_speed: FiniteScalar,
    logarithmic_height: NonnegativeScalar,
) -> NonnegativeScalar:
    return abs(integrated_fuel_speed - logarithmic_height)


def _edge_enstrophy_fraction(
    operators: SpectralOperators, state: FourierVelocityField
) -> NonnegativeScalar:
    vorticity = operators.curl_hat(state)
    weights = np.sum(np.abs(vorticity) ** 2, axis=0)
    total = float(np.sum(weights))
    retained_axis = max(
        abs(mode)
        for mode in operators.mode_numbers[0, :, 0, 0]
        if 3 * abs(mode) < operators.grid_size
    )
    edge = np.max(np.abs(operators.mode_numbers), axis=0) >= max(1.0, retained_axis - 1.0)
    return float(np.sum(weights[edge]) / total)


def _shell_distribution(operators: SpectralOperators, state: FourierVelocityField) -> RealArray:
    vorticity = operators.curl_hat(state)
    weights = np.sum(np.abs(vorticity) ** 2, axis=0)
    shell = np.max(np.abs(operators.mode_numbers), axis=0).astype(np.int64)
    totals = np.bincount(shell.ravel(), weights=weights.ravel())
    return np.asarray(totals / float(np.sum(totals)), dtype=np.float64)


def _padded_difference(left: RealArray, right: RealArray) -> RealArray:
    length = max(left.size, right.size)
    padded_left = np.pad(left, (0, length - left.size))
    padded_right = np.pad(right, (0, length - right.size))
    return np.asarray(padded_left - padded_right, dtype=np.float64)


def evaluate_candidate(
    config: B185PilotConfig, candidate_index: CandidateIndex
) -> B185CandidateResult:
    parameters = deterministic_parameters(config, candidate_index)
    operators = _operators(config)
    state = construct_ladder_field(operators, parameters)
    audit = _field_audit(operators, state)
    initial_distribution = _shell_distribution(operators, state)
    initial_enstrophy = 0.0
    previous_time = 0.0
    previous_enstrophy = 0.0
    previous_kinetic_energy = 0.0
    previous_production = 0.0
    previous_fuel_speed = 0.0
    previous_spent_fuel = 0.0
    previous_relevant_gap = 0.0
    reference_kinetic_energy = 0.0
    integrated_fuel_speed = 0.0
    active_excursion = False
    sampled_state_count = 0
    enstrophy_return_count = 0
    first_global_contact_bracket: EventBracket | None = None
    first_nonnegative_sigma_contact_bracket: EventBracket | None = None
    initial_gap = 0.0
    excursion_launch_gap = 0.0
    previous_global_gap = 0.0
    maximum_global_gap = -math.inf
    maximum_nonnegative_sigma_gap = -math.inf
    maximum_post_launch_global_gap_gain: float | None = None
    maximum_post_launch_gap_gain: float | None = None
    maximum_speed = -math.inf
    maximum_height = 0.0
    maximum_spent_fuel = 0.0
    maximum_height_minus_fuel = 0.0
    minimum_fuel_slack = 0.0
    maximum_identity_error = 0.0
    maximum_legacy_zeta: float | None = None
    minimum_sigma = 0.0
    final_sigma = 0.0
    maximum_kinetic_increase = 0.0
    maximum_shape_change = 0.0
    maximum_edge_fraction = 0.0
    minimum_production = math.inf
    rejection_reason = RejectionReason.HORIZON_COMPLETED

    for step in range(config.steps + 1):
        time = step * config.step_size
        diagnostics = compute_critical_efficiency_diagnostics(operators, state)
        kinetic_energy = diagnostics.kinetic_energy
        enstrophy = diagnostics.enstrophy
        production = diagnostics.enstrophy_production
        if not all(math.isfinite(value) for value in (kinetic_energy, enstrophy, production)):
            rejection_reason = RejectionReason.NONFINITE_DIAGNOSTIC
            break
        sampled_state_count += 1
        if step == 0:
            initial_enstrophy = enstrophy
            reference_kinetic_energy = kinetic_energy
            active_excursion = True
        sigma = math.log(enstrophy / initial_enstrophy)
        minimum_sigma = min(minimum_sigma, sigma)
        final_sigma = sigma
        current_global_gap = gap_over_c0(
            config.viscosity,
            config.gamma,
            initial_enstrophy,
            enstrophy,
            production,
            sigma,
        )
        if step == 0:
            initial_gap = current_global_gap
            if current_global_gap >= 0.0:
                first_global_contact_bracket = (time, time)
        else:
            if (
                first_global_contact_bracket is None
                and previous_global_gap < 0.0 <= current_global_gap
            ):
                first_global_contact_bracket = (previous_time, time)
            global_gap_gain = current_global_gap - initial_gap
            maximum_post_launch_global_gap_gain = (
                global_gap_gain
                if maximum_post_launch_global_gap_gain is None
                else max(maximum_post_launch_global_gap_gain, global_gap_gain)
            )
        maximum_global_gap = max(maximum_global_gap, current_global_gap)
        if production > 0.0 and 1.0 + sigma > 0.0:
            log_k = math.log(config.gamma * enstrophy**3 / (config.viscosity**3 * production))
            legacy_zeta = sigma - math.log1p(sigma) - log_k
            maximum_legacy_zeta = (
                legacy_zeta
                if maximum_legacy_zeta is None
                else max(maximum_legacy_zeta, legacy_zeta)
            )

        if step and previous_enstrophy < initial_enstrophy <= enstrophy:
            interpolation = (initial_enstrophy - previous_enstrophy) / (
                enstrophy - previous_enstrophy
            )
            crossing_time = previous_time + interpolation * (time - previous_time)
            reference_kinetic_energy = previous_kinetic_energy + interpolation * (
                kinetic_energy - previous_kinetic_energy
            )
            crossing_production = previous_production + interpolation * (
                production - previous_production
            )
            previous_fuel_speed = fuel_speed(
                config.viscosity,
                config.gamma,
                initial_enstrophy,
                initial_enstrophy,
                crossing_production,
                0.0,
            )
            previous_relevant_gap = gap_over_c0(
                config.viscosity,
                config.gamma,
                initial_enstrophy,
                initial_enstrophy,
                crossing_production,
                0.0,
            )
            excursion_launch_gap = previous_relevant_gap
            if first_nonnegative_sigma_contact_bracket is None and previous_relevant_gap >= 0.0:
                first_nonnegative_sigma_contact_bracket = (crossing_time, crossing_time)
            previous_spent_fuel = 0.0
            integrated_fuel_speed = 0.0
            previous_time = crossing_time
            active_excursion = True
            enstrophy_return_count += 1

        if active_excursion and enstrophy >= initial_enstrophy:
            height = math.log1p(sigma)
            current_fuel_speed = fuel_speed(
                config.viscosity,
                config.gamma,
                initial_enstrophy,
                enstrophy,
                production,
                sigma,
            )
            current_gap = current_global_gap
            current_spent_fuel = spent_kinetic_fuel(
                config.viscosity,
                config.gamma,
                initial_enstrophy,
                reference_kinetic_energy,
                kinetic_energy,
            )
            if step == 0:
                initial_gap = current_gap
                excursion_launch_gap = current_gap
                previous_fuel_speed = current_fuel_speed
                previous_spent_fuel = current_spent_fuel
                previous_relevant_gap = current_gap
                if current_gap >= 0.0:
                    first_nonnegative_sigma_contact_bracket = (time, time)
            else:
                fuel_increment = current_spent_fuel - previous_spent_fuel
                integrated_fuel_speed += (
                    0.5 * (previous_fuel_speed + current_fuel_speed) * fuel_increment
                )
                if (
                    first_nonnegative_sigma_contact_bracket is None
                    and previous_relevant_gap < 0.0 <= current_gap
                ):
                    first_nonnegative_sigma_contact_bracket = (previous_time, time)
                post_launch_gain = current_gap - excursion_launch_gap
                maximum_post_launch_gap_gain = (
                    post_launch_gain
                    if maximum_post_launch_gap_gain is None
                    else max(maximum_post_launch_gap_gain, post_launch_gain)
                )
            maximum_nonnegative_sigma_gap = max(maximum_nonnegative_sigma_gap, current_gap)
            maximum_speed = max(maximum_speed, current_fuel_speed)
            maximum_height = max(maximum_height, height)
            maximum_spent_fuel = max(maximum_spent_fuel, current_spent_fuel)
            maximum_height_minus_fuel = max(maximum_height_minus_fuel, height - current_spent_fuel)
            if first_nonnegative_sigma_contact_bracket is None:
                minimum_fuel_slack = min(minimum_fuel_slack, current_spent_fuel - height)
            maximum_identity_error = max(
                maximum_identity_error,
                fuel_identity_error(integrated_fuel_speed, height),
            )
            previous_fuel_speed = current_fuel_speed
            previous_spent_fuel = current_spent_fuel
            previous_relevant_gap = current_gap
        elif step and active_excursion and enstrophy < initial_enstrophy:
            interpolation = (previous_enstrophy - initial_enstrophy) / (
                previous_enstrophy - enstrophy
            )
            crossing_time = previous_time + interpolation * (time - previous_time)
            crossing_production = previous_production + interpolation * (
                production - previous_production
            )
            crossing_gap = gap_over_c0(
                config.viscosity,
                config.gamma,
                initial_enstrophy,
                initial_enstrophy,
                crossing_production,
                0.0,
            )
            if (
                first_nonnegative_sigma_contact_bracket is None
                and previous_relevant_gap < 0.0 <= crossing_gap
            ):
                first_nonnegative_sigma_contact_bracket = (previous_time, crossing_time)
            active_excursion = False

        if step:
            maximum_kinetic_increase = max(
                maximum_kinetic_increase,
                kinetic_energy - previous_kinetic_energy,
            )
        maximum_shape_change = max(
            maximum_shape_change,
            0.5
            * float(
                np.sum(
                    np.abs(
                        _padded_difference(
                            _shell_distribution(operators, state), initial_distribution
                        )
                    )
                )
            ),
        )
        maximum_edge_fraction = max(
            maximum_edge_fraction, _edge_enstrophy_fraction(operators, state)
        )
        minimum_production = min(minimum_production, production)
        previous_global_gap = current_global_gap
        previous_time = time
        previous_enstrophy = enstrophy
        previous_kinetic_energy = kinetic_energy
        previous_production = production
        if step < config.steps:
            state = etdrk2_step(operators, state, config.step_size)

    return B185CandidateResult(
        parameters=parameters,
        audit=audit,
        sampled_state_count=sampled_state_count,
        rejection_reason=rejection_reason,
        first_sampled_global_contact_bracket=first_global_contact_bracket,
        first_sampled_nonnegative_sigma_contact_bracket=(first_nonnegative_sigma_contact_bracket),
        enstrophy_return_count=enstrophy_return_count,
        initial_enstrophy_over_nu_squared=(initial_enstrophy / config.viscosity**2),
        initial_gap_over_c0=initial_gap,
        maximum_global_gap_over_c0=maximum_global_gap,
        maximum_nonnegative_sigma_gap_over_c0=maximum_nonnegative_sigma_gap,
        maximum_post_launch_global_gap_gain=maximum_post_launch_global_gap_gain,
        maximum_post_launch_gap_gain_on_nonnegative_excursion=(maximum_post_launch_gap_gain),
        maximum_fuel_speed=maximum_speed,
        maximum_logarithmic_height=maximum_height,
        maximum_spent_kinetic_fuel=maximum_spent_fuel,
        maximum_height_minus_spent_fuel=maximum_height_minus_fuel,
        minimum_fuel_slack_before_sampled_contact=minimum_fuel_slack,
        fuel_identity_quadrature_max_error=maximum_identity_error,
        maximum_legacy_positive_arc_zeta=maximum_legacy_zeta,
        minimum_log_enstrophy=minimum_sigma,
        final_log_enstrophy=final_sigma,
        maximum_kinetic_energy_step_increase=maximum_kinetic_increase,
        shape_change_total_variation=maximum_shape_change,
        maximum_edge_enstrophy_fraction=maximum_edge_fraction,
        minimum_enstrophy_production=minimum_production,
        sampled_global_gap_crossing=first_global_contact_bracket is not None,
        sampled_nonnegative_sigma_gap_crossing=(
            first_nonnegative_sigma_contact_bracket is not None
        ),
        observational_only=True,
    )


def _evaluate_payload(payload: ParameterPayload) -> B185CandidateResult:
    config, candidate_index = payload
    return evaluate_candidate(config, candidate_index)


def refine_candidate(
    config: B185PilotConfig,
    baseline: B185CandidateResult,
) -> B185RefinementResult:
    spatial_config = B185PilotConfig.model_validate(
        {
            **config.model_dump(),
            "grid_size": config.refinement_grid_size,
            "refinement_grid_size": config.refinement_grid_size + 6,
        }
    )
    temporal_config = B185PilotConfig.model_validate(
        {
            **config.model_dump(),
            "steps": 2 * config.steps,
            "step_size": config.step_size / 2.0,
        }
    )
    candidate_index = baseline.parameters.candidate_index
    spatial = evaluate_candidate(spatial_config, candidate_index)
    temporal = evaluate_candidate(temporal_config, candidate_index)
    contact_flags = (
        baseline.sampled_global_gap_crossing,
        spatial.sampled_global_gap_crossing,
        temporal.sampled_global_gap_crossing,
    )
    nonnegative_sigma_contact_flags = (
        baseline.sampled_nonnegative_sigma_gap_crossing,
        spatial.sampled_nonnegative_sigma_gap_crossing,
        temporal.sampled_nonnegative_sigma_gap_crossing,
    )
    completion_reasons = (
        baseline.rejection_reason,
        spatial.rejection_reason,
        temporal.rejection_reason,
    )
    return B185RefinementResult(
        candidate_index=candidate_index,
        baseline_grid_size=config.grid_size,
        refined_grid_size=config.refinement_grid_size,
        baseline_step_size=config.step_size,
        refined_step_size=temporal_config.step_size,
        horizon=config.steps * config.step_size,
        baseline_maximum_global_gap_over_c0=baseline.maximum_global_gap_over_c0,
        spatial_maximum_global_gap_over_c0=spatial.maximum_global_gap_over_c0,
        temporal_maximum_global_gap_over_c0=temporal.maximum_global_gap_over_c0,
        spatial_gap_absolute_difference=abs(
            spatial.maximum_global_gap_over_c0 - baseline.maximum_global_gap_over_c0
        ),
        temporal_gap_absolute_difference=abs(
            temporal.maximum_global_gap_over_c0 - baseline.maximum_global_gap_over_c0
        ),
        baseline_maximum_height_minus_spent_fuel=(baseline.maximum_height_minus_spent_fuel),
        spatial_maximum_height_minus_spent_fuel=(spatial.maximum_height_minus_spent_fuel),
        temporal_maximum_height_minus_spent_fuel=(temporal.maximum_height_minus_spent_fuel),
        spatial_fuel_excess_absolute_difference=abs(
            spatial.maximum_height_minus_spent_fuel - baseline.maximum_height_minus_spent_fuel
        ),
        temporal_fuel_excess_absolute_difference=abs(
            temporal.maximum_height_minus_spent_fuel - baseline.maximum_height_minus_spent_fuel
        ),
        baseline_final_log_enstrophy=baseline.final_log_enstrophy,
        spatial_final_log_enstrophy=spatial.final_log_enstrophy,
        temporal_final_log_enstrophy=temporal.final_log_enstrophy,
        spatial_final_log_enstrophy_absolute_difference=abs(
            spatial.final_log_enstrophy - baseline.final_log_enstrophy
        ),
        temporal_final_log_enstrophy_absolute_difference=abs(
            temporal.final_log_enstrophy - baseline.final_log_enstrophy
        ),
        maximum_refined_edge_enstrophy_fraction=max(
            spatial.maximum_edge_enstrophy_fraction,
            temporal.maximum_edge_enstrophy_fraction,
        ),
        maximum_refined_kinetic_energy_step_increase=max(
            spatial.maximum_kinetic_energy_step_increase,
            temporal.maximum_kinetic_energy_step_increase,
        ),
        sampled_global_contact_flags_agree=len(set(contact_flags)) == 1,
        sampled_nonnegative_sigma_contact_flags_agree=(
            len(set(nonnegative_sigma_contact_flags)) == 1
        ),
        all_runs_completed_horizon=all(
            reason is RejectionReason.HORIZON_COMPLETED for reason in completion_reasons
        ),
        observational_only=True,
    )


def run_b185_pilot(config: B185PilotConfig) -> B185PilotReport:
    payloads: tuple[ParameterPayload, ...] = tuple(
        (config, candidate_index) for candidate_index in range(config.candidates)
    )
    if config.workers == 1:
        candidates = tuple(_evaluate_payload(payload) for payload in payloads)
    else:
        with ProcessPoolExecutor(max_workers=config.workers) as executor:
            candidates = tuple(executor.map(_evaluate_payload, payloads))
    ranked = sorted(
        candidates,
        key=lambda candidate: (
            -candidate.maximum_global_gap_over_c0,
            candidate.parameters.candidate_index,
        ),
    )
    refinements = tuple(
        refine_candidate(config, candidate) for candidate in ranked[: config.refinement_candidates]
    )
    return B185PilotReport(
        schema_version="b185-genuine-3d-kinetic-fuel-contact-search-v1",
        config=config,
        ranking_metric="maximum_global_gap_over_c0_including_launch",
        candidates=candidates,
        refinements=refinements,
        truth=B185TruthBoundary(
            strict_dealiased_genuinely_three_dimensional_pilot=True,
            b184_kinetic_fuel_coordinate_evaluated=True,
            negative_production_detours_retained=True,
            numerical_reconnaissance_only=True,
            trajectory_enclosure_proved=False,
            first_contact_proved=False,
            continuous_event_ordering_proved=False,
            fuel_quadrature_remainder_bound_proved=False,
            resolution_timestep_refinement_completed=True,
            continuation_proved=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
        ),
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the B185 genuinely-3D kinetic-fuel contact pilot."
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--candidates", type=int, default=DEFAULT_CANDIDATES)
    parser.add_argument("--grid-size", type=int, default=DEFAULT_GRID_SIZE)
    parser.add_argument("--refinement-grid-size", type=int, default=DEFAULT_REFINEMENT_GRID_SIZE)
    parser.add_argument("--steps", type=int, default=DEFAULT_STEPS)
    parser.add_argument("--step-size", type=float, default=DEFAULT_STEP_SIZE)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--refinement-candidates", type=int, default=DEFAULT_REFINEMENT_CANDIDATES)
    parser.add_argument("--output", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    namespace = _argument_parser().parse_args(argv)
    config = B185PilotConfig(
        seed=namespace.seed,
        candidates=namespace.candidates,
        grid_size=namespace.grid_size,
        refinement_grid_size=namespace.refinement_grid_size,
        steps=namespace.steps,
        step_size=namespace.step_size,
        workers=namespace.workers,
        refinement_candidates=namespace.refinement_candidates,
    )
    report = run_b185_pilot(config)
    serialized = report.model_dump_json(indent=2) + "\n"
    if namespace.output is None:
        sys.stdout.write(serialized)
    else:
        namespace.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
