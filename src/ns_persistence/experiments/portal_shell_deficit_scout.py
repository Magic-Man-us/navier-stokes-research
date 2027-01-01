from __future__ import annotations

import argparse
import hashlib
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from enum import StrEnum
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.diagnostics import (
    compute_critical_efficiency_diagnostics,
    derive_amplitude_ray_coefficients,
)
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    CandidateCount,
    CandidateIndex,
    FourierMode,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
    InvariantError,
    RandomSeed,
)

type RealArray = npt.NDArray[np.float64]
type CandidatePayload = tuple[B188PilotConfig, ShellStage, CandidateIndex]

B184_PORTAL_UPPER = Fraction(
    6_141_946_279_742_773_657_600_000_000_000,
    1_531_093_146_204_250_943_738_539_293_717,
)
# On the B187 final arc, rho/rho_0 = exp(sigma), not 1 + sigma.  The
# certified sigma < 1/3 and exp(1/3) <= 67/48 therefore give this strict cap.
PORTAL_EXPONENTIAL_UPPER = Fraction(67, 48)
PORTAL_RHO_UPPER_EXACT = PORTAL_EXPONENTIAL_UPPER * B184_PORTAL_UPPER
PORTAL_RHO_UPPER = math.nextafter(float(PORTAL_RHO_UPPER_EXACT), 0.0)
SAFE_PORTAL_RHO = math.nextafter(PORTAL_RHO_UPPER, 0.0)
STRETCHING_CONSTANT = 2.0**1.25 / math.pi
UNIFORM_DEFICIT_THRESHOLD = (19.0 / 20.0) ** 0.25
LAMBDA_FALSIFICATION_MARGIN = 1.0e-4
THETA_FALSIFICATION_THRESHOLD = 0.9505
DEFAULT_SEED: RandomSeed = 188_000
DEFAULT_GRID_SIZE: GridSize = 20
DEFAULT_REFINEMENT_GRID_SIZE: GridSize = 26
DEFAULT_NEAR_HIT_GRID_SIZE: GridSize = 32
DEFAULT_CANDIDATES_PER_STAGE: CandidateCount = 4
DEFAULT_WORKERS: CandidateCount = 1
DEFAULT_VISCOSITY = 1.0
DEFAULT_SIDE_LENGTH = 2.0 * math.pi
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-11
DEFAULT_RELATIVE_TOLERANCE = 1.0e-11
MIN_TARGET_X = 1.0001
MAX_TARGET_X = 2.0703

FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
DecisionFlag = Annotated[bool, Strict()]


class ShellStage(StrEnum):
    UNIT_124 = "unit_124"
    UP_TO_6 = "up_to_6"
    UP_TO_12 = "up_to_12"


STAGE_SHELLS: dict[ShellStage, tuple[int, ...]] = {
    ShellStage.UNIT_124: (1, 2, 4),
    ShellStage.UP_TO_6: (1, 2, 3, 4, 5, 6),
    ShellStage.UP_TO_12: tuple(range(1, 13)),
}


class _B188Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B188Model):
    numerator: int
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self) -> Self:
        reduced = Fraction(self.numerator, self.denominator)
        if (reduced.numerator, reduced.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact ratio must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class B188PilotConfig(_B188Model):
    seed: RandomSeed = DEFAULT_SEED
    candidates_per_stage: CandidateCount = DEFAULT_CANDIDATES_PER_STAGE
    grid_size: GridSize = DEFAULT_GRID_SIZE
    refinement_grid_size: GridSize = DEFAULT_REFINEMENT_GRID_SIZE
    near_hit_grid_size: GridSize = DEFAULT_NEAR_HIT_GRID_SIZE
    workers: CandidateCount = DEFAULT_WORKERS
    viscosity: PositiveScalar = DEFAULT_VISCOSITY
    side_length: PositiveScalar = DEFAULT_SIDE_LENGTH
    absolute_tolerance: PositiveScalar = DEFAULT_ABSOLUTE_TOLERANCE
    relative_tolerance: PositiveScalar = DEFAULT_RELATIVE_TOLERANCE

    @model_validator(mode="after")
    def ordered_grids_and_bounded_workers(self) -> Self:
        if self.refinement_grid_size <= self.grid_size:
            raise ValueError("the refinement grid must exceed the baseline grid")
        if self.near_hit_grid_size <= self.refinement_grid_size:
            raise ValueError("the near-hit grid must exceed the refinement grid")
        if self.workers > 16:
            raise ValueError("the reconnaissance worker count is capped at sixteen")
        if 3 * 3 >= self.grid_size:
            raise ValueError("the strict mask must retain every shell-up-to-twelve coordinate")
        return self


class FieldAudit(_B188Model):
    hermitian_error: InvariantError
    divergence_error: InvariantError
    zero_mode_error: InvariantError
    strict_mask_error: InvariantError


class ShellFraction(_B188Model):
    shell_squared: PositiveInteger
    enstrophy_fraction: NonnegativeScalar


class B188Candidate(_B188Model):
    stage: ShellStage
    candidate_index: CandidateIndex
    random_seed: RandomSeed
    base_seed: RandomSeed
    candidate_count: CandidateCount
    grid_size: GridSize
    viscosity: PositiveScalar
    side_length: PositiveScalar
    absolute_tolerance: PositiveScalar
    relative_tolerance: PositiveScalar
    target_x: PositiveScalar
    shape_sha256: Sha256Digest
    enstrophy: PositiveScalar
    absolute_stretching: NonnegativeScalar
    dissipation: PositiveScalar
    x: PositiveScalar
    lambda_ratio: NonnegativeScalar
    theta_supremum_estimate: FiniteScalar
    theta_optimizer_rho: PositiveScalar
    theta_optimizer_is_interior: DecisionFlag
    direct_theta_at_safe_rho: FiniteScalar
    direct_recomputation_error: NonnegativeScalar
    audit: FieldAudit
    shell_fractions: tuple[ShellFraction, ...]

    @model_validator(mode="after")
    def reconstructs_scalar_diagnostics(self) -> Self:
        expected_seed = (
            self.base_seed + tuple(ShellStage).index(self.stage) * 10_000 + self.candidate_index
        )
        if self.random_seed != expected_seed:
            raise ValueError("candidate seed drifted")
        if self.target_x != target_x(self.candidate_index, self.candidate_count):
            raise ValueError("candidate target ratio drifted")
        expected_x = self.dissipation / (2.0 * self.enstrophy)
        if self.x != expected_x:
            raise ValueError("shell-ratio diagnostic drifted")
        denominator = (
            STRETCHING_CONSTANT * math.pow(self.enstrophy, 0.75) * math.pow(self.dissipation, 0.75)
        )
        if self.lambda_ratio != self.absolute_stretching / denominator:
            raise ValueError("stretching-ratio diagnostic drifted")
        if tuple(fraction.shell_squared for fraction in self.shell_fractions) != tuple(
            sorted(fraction.shell_squared for fraction in self.shell_fractions)
        ):
            raise ValueError("shell fractions must be ordered")
        if not math.isclose(
            sum(fraction.enstrophy_fraction for fraction in self.shell_fractions),
            1.0,
            rel_tol=0.0,
            abs_tol=1.0e-12,
        ):
            raise ValueError("shell fractions must sum to one")
        if self.audit.hermitian_error >= 1.0e-12 or self.audit.divergence_error >= 1.0e-12:
            raise ValueError("Fourier field invariant drifted")
        if self.audit.zero_mode_error != 0.0 or self.audit.strict_mask_error != 0.0:
            raise ValueError("Fourier support invariant drifted")
        expected_field = _reconstruct_candidate_field(self)
        expected_operators = _candidate_operators(self)
        expected_coefficients = derive_amplitude_ray_coefficients(
            expected_operators, expected_field
        )
        if self.enstrophy != float(expected_coefficients.enstrophy_quadratic):
            raise ValueError("candidate enstrophy drifted")
        if self.absolute_stretching != abs(float(expected_coefficients.enstrophy_production_cubic)):
            raise ValueError("candidate stretching drifted")
        if self.dissipation != float(expected_coefficients.enstrophy_production_viscous_quadratic):
            raise ValueError("candidate dissipation drifted")
        rho_theta = (
            16.0 * self.enstrophy * self.dissipation**2 / (9.0 * self.absolute_stretching**2)
            if self.absolute_stretching > 0.0
            else math.inf
        )
        interior = rho_theta < PORTAL_RHO_UPPER
        expected_rho = rho_theta if interior else SAFE_PORTAL_RHO
        expected_supremum = _theta_at_ratio(
            self.enstrophy,
            self.absolute_stretching,
            self.dissipation,
            rho_theta if interior else PORTAL_RHO_UPPER,
        )
        if self.theta_optimizer_is_interior != interior or self.theta_optimizer_rho != expected_rho:
            raise ValueError("theta optimizer branch drifted")
        if self.theta_supremum_estimate != expected_supremum:
            raise ValueError("theta supremum drifted")
        if self.shape_sha256 != hashlib.sha256(expected_field.tobytes(order="C")).hexdigest():
            raise ValueError("candidate shape provenance drifted")
        expected_audit = _audit_field(expected_operators, expected_field)
        if self.audit != expected_audit or self.shell_fractions != _shell_fractions(
            expected_operators, expected_field
        ):
            raise ValueError("candidate Fourier diagnostics drifted")
        expected_direct = _direct_theta(expected_operators, expected_field, self.enstrophy)
        if self.direct_theta_at_safe_rho != expected_direct:
            raise ValueError("candidate direct theta drifted")
        if self.direct_recomputation_error != abs(
            expected_direct
            - _theta_at_ratio(
                self.enstrophy, self.absolute_stretching, self.dissipation, SAFE_PORTAL_RHO
            )
        ):
            raise ValueError("candidate direct error drifted")
        return self


class B188Refinement(_B188Model):
    stage: ShellStage
    candidate_index: CandidateIndex
    baseline_grid_size: GridSize
    refinement_grid_size: GridSize
    baseline_lambda_ratio: NonnegativeScalar
    refinement_lambda_ratio: NonnegativeScalar
    lambda_absolute_difference: NonnegativeScalar
    baseline_theta_supremum_estimate: FiniteScalar
    refinement_theta_supremum_estimate: FiniteScalar
    theta_absolute_difference: NonnegativeScalar
    refinement_strict_mask_error: InvariantError
    refinement_candidate: B188Candidate

    @model_validator(mode="after")
    def reconstructs_refinement_differences(self) -> Self:
        if self.refinement_grid_size <= self.baseline_grid_size:
            raise ValueError("refinement grid must exceed baseline")
        if self.lambda_absolute_difference != abs(
            self.baseline_lambda_ratio - self.refinement_lambda_ratio
        ):
            raise ValueError("lambda refinement difference drifted")
        if self.theta_absolute_difference != abs(
            self.baseline_theta_supremum_estimate - self.refinement_theta_supremum_estimate
        ):
            raise ValueError("theta refinement difference drifted")
        if self.refinement_candidate.stage is not self.stage:
            raise ValueError("refinement stage drifted")
        if self.refinement_candidate.candidate_index != self.candidate_index:
            raise ValueError("refinement candidate index drifted")
        if self.refinement_candidate.grid_size != self.refinement_grid_size:
            raise ValueError("refinement candidate grid drifted")
        if self.refinement_lambda_ratio != self.refinement_candidate.lambda_ratio:
            raise ValueError("refinement lambda diagnostic drifted")
        if (
            self.refinement_theta_supremum_estimate
            != self.refinement_candidate.theta_supremum_estimate
        ):
            raise ValueError("refinement theta diagnostic drifted")
        if self.refinement_strict_mask_error != self.refinement_candidate.audit.strict_mask_error:
            raise ValueError("refinement strict-mask diagnostic drifted")
        return self


class B188Summary(_B188Model):
    candidate_count: PositiveInteger
    best_lambda_stage: ShellStage
    best_lambda_candidate_index: CandidateIndex
    best_lambda_grid_size: GridSize
    maximum_lambda_ratio: NonnegativeScalar
    best_theta_stage: ShellStage
    best_theta_candidate_index: CandidateIndex
    best_theta_grid_size: GridSize
    maximum_theta_supremum_estimate: FiniteScalar
    uniform_deficit_falsified: DecisionFlag
    portal_theta_falsified: DecisionFlag


class B188TruthBoundary(_B188Model):
    numerical_reconnaissance_only: Literal[True]
    strict_dealiasing_checked: Literal[True]
    direct_diagnostics_recomputed: Literal[True]
    finite_shell_optimization_proved: Literal[False]
    tail_bound_proved: Literal[False]
    portal_contradiction_proved: Literal[False]
    dynamics_evaluated: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B188PilotReport(_B188Model):
    schema_version: Literal["b188-portal-shell-deficit-scout-v1"]
    config: B188PilotConfig
    portal_rho_upper_exact: ExactRational
    portal_rho_upper: PositiveScalar
    safe_portal_rho: PositiveScalar
    uniform_deficit_threshold: PositiveScalar
    lambda_falsification_margin: PositiveScalar
    theta_falsification_threshold: PositiveScalar
    candidates: tuple[B188Candidate, ...]
    refinements: tuple[B188Refinement, ...]
    near_hit_rechecks: tuple[B188Refinement, ...]
    summary: B188Summary
    truth: B188TruthBoundary

    @model_validator(mode="after")
    def reconstructs_summary_and_contract(self) -> Self:
        if self.portal_rho_upper_exact.as_fraction() != PORTAL_RHO_UPPER_EXACT:
            raise ValueError("exact portal endpoint drifted")
        if not Fraction.from_float(self.portal_rho_upper) < PORTAL_RHO_UPPER_EXACT:
            raise ValueError("binary64 portal endpoint is not strictly inside exact portal")
        if not Fraction.from_float(self.safe_portal_rho) < PORTAL_RHO_UPPER_EXACT:
            raise ValueError("safe binary64 endpoint is not strictly inside exact portal")
        if self.portal_rho_upper != PORTAL_RHO_UPPER:
            raise ValueError("portal upper ratio drifted")
        if self.safe_portal_rho != SAFE_PORTAL_RHO:
            raise ValueError("safe portal ratio drifted")
        if self.uniform_deficit_threshold != UNIFORM_DEFICIT_THRESHOLD:
            raise ValueError("uniform deficit threshold drifted")
        if self.lambda_falsification_margin != LAMBDA_FALSIFICATION_MARGIN:
            raise ValueError("lambda margin drifted")
        if self.theta_falsification_threshold != THETA_FALSIFICATION_THRESHOLD:
            raise ValueError("theta threshold drifted")
        expected = tuple(
            (stage, index)
            for stage in ShellStage
            for index in range(self.config.candidates_per_stage)
        )
        observed = tuple(
            (candidate.stage, candidate.candidate_index) for candidate in self.candidates
        )
        if observed != expected:
            raise ValueError("candidate schedule drifted")
        if len(self.candidates) != len(expected):
            raise ValueError("candidate count drifted")
        if any(
            candidate.base_seed != self.config.seed
            or candidate.candidate_count != self.config.candidates_per_stage
            or candidate.grid_size != self.config.grid_size
            or candidate.viscosity != self.config.viscosity
            or candidate.side_length != self.config.side_length
            or candidate.absolute_tolerance != self.config.absolute_tolerance
            or candidate.relative_tolerance != self.config.relative_tolerance
            for candidate in self.candidates
        ):
            raise ValueError("candidate provenance does not bind report configuration")
        if tuple((item.stage, item.candidate_index) for item in self.refinements) != expected:
            raise ValueError("refinement schedule drifted")
        if any(item.refinement_strict_mask_error != 0.0 for item in self.refinements):
            raise ValueError("a refinement retained an aliased mode")
        expected_near_hits = tuple(
            (candidate.stage, candidate.candidate_index)
            for candidate in self.candidates
            if _is_near_hit(candidate)
        )
        if tuple((item.stage, item.candidate_index) for item in self.near_hit_rechecks) != (
            expected_near_hits
        ):
            raise ValueError("near-hit recheck schedule drifted")
        if any(item.refinement_strict_mask_error != 0.0 for item in self.near_hit_rechecks):
            raise ValueError("a near-hit recheck retained an aliased mode")
        baseline_by_key = {(item.stage, item.candidate_index): item for item in self.candidates}
        for item in self.refinements + self.near_hit_rechecks:
            baseline = baseline_by_key[(item.stage, item.candidate_index)]
            if item.baseline_grid_size != baseline.grid_size:
                raise ValueError("refinement baseline grid drifted")
            if item.baseline_lambda_ratio != baseline.lambda_ratio:
                raise ValueError("refinement baseline lambda drifted")
            if item.baseline_theta_supremum_estimate != baseline.theta_supremum_estimate:
                raise ValueError("refinement baseline theta drifted")
            if (
                item.refinement_candidate.base_seed != self.config.seed
                or item.refinement_candidate.candidate_count != self.config.candidates_per_stage
                or item.refinement_candidate.viscosity != self.config.viscosity
                or item.refinement_candidate.side_length != self.config.side_length
                or item.refinement_candidate.absolute_tolerance != self.config.absolute_tolerance
                or item.refinement_candidate.relative_tolerance != self.config.relative_tolerance
            ):
                raise ValueError("refinement provenance does not bind report configuration")
        if any(
            item.refinement_grid_size != self.config.refinement_grid_size
            for item in self.refinements
        ):
            raise ValueError("refinement grid does not bind report configuration")
        if any(
            item.refinement_grid_size != self.config.near_hit_grid_size
            for item in self.near_hit_rechecks
        ):
            raise ValueError("near-hit grid does not bind report configuration")
        measurements = _measurements(self.candidates, self.refinements, self.near_hit_rechecks)
        maximum_lambda = max(measurements, key=lambda item: item.lambda_ratio)
        maximum_theta = max(measurements, key=lambda item: item.theta_supremum_estimate)
        if self.summary.candidate_count != len(self.candidates):
            raise ValueError("summary candidate count drifted")
        if self.summary.best_lambda_stage is not maximum_lambda.stage:
            raise ValueError("summary lambda stage drifted")
        if self.summary.best_lambda_candidate_index != maximum_lambda.candidate_index:
            raise ValueError("summary lambda candidate drifted")
        if self.summary.best_lambda_grid_size != maximum_lambda.grid_size:
            raise ValueError("summary lambda grid drifted")
        if self.summary.maximum_lambda_ratio != maximum_lambda.lambda_ratio:
            raise ValueError("summary lambda value drifted")
        if self.summary.best_theta_stage is not maximum_theta.stage:
            raise ValueError("summary theta stage drifted")
        if self.summary.best_theta_candidate_index != maximum_theta.candidate_index:
            raise ValueError("summary theta candidate drifted")
        if self.summary.best_theta_grid_size != maximum_theta.grid_size:
            raise ValueError("summary theta grid drifted")
        if self.summary.maximum_theta_supremum_estimate != maximum_theta.theta_supremum_estimate:
            raise ValueError("summary theta value drifted")
        expected_flags = record_falsification_flags(
            self.candidates, self.refinements, self.near_hit_rechecks
        )
        if (self.summary.uniform_deficit_falsified, self.summary.portal_theta_falsified) != (
            expected_flags
        ):
            raise ValueError("summary falsification flags drifted")
        if any(
            candidate.x < 1.0 or candidate.x > MAX_TARGET_X + 1.0e-12
            for candidate in self.candidates
        ):
            raise ValueError("candidate left the portal shell window")
        if any(candidate.audit.strict_mask_error != 0.0 for candidate in self.candidates):
            raise ValueError("a candidate retained an aliased mode")
        return self


def _mode_shell(mode: FourierMode) -> int:
    return mode[0] ** 2 + mode[1] ** 2 + mode[2] ** 2


def _is_representative(mode: FourierMode) -> bool:
    return mode > (-mode[0], -mode[1], -mode[2])


def canonical_modes(stage: ShellStage) -> tuple[FourierMode, ...]:
    shells = STAGE_SHELLS[stage]
    radius = math.isqrt(max(shells))
    return tuple(
        mode
        for mode in (
            (first, second, third)
            for first in range(-radius, radius + 1)
            for second in range(-radius, radius + 1)
            for third in range(-radius, radius + 1)
        )
        if _mode_shell(mode) in shells and _is_representative(mode)
    )


def _helical_basis(mode: FourierMode, helicity: int) -> FourierVelocityCoefficient:
    wave = np.asarray(mode, dtype=np.float64)
    direction = wave / np.linalg.norm(wave)
    anchor = np.asarray((0.0, 0.0, 1.0), dtype=np.float64)
    if abs(float(np.dot(direction, anchor))) > 0.9:
        anchor = np.asarray((0.0, 1.0, 0.0), dtype=np.float64)
    first = np.cross(direction, anchor)
    first /= np.linalg.norm(first)
    second = np.cross(direction, first)
    return np.asarray((first + 1j * helicity * second) / math.sqrt(2.0), dtype=np.complex128)


def _operators(config: B188PilotConfig, grid_size: GridSize) -> SpectralOperators:
    return SpectralOperators(
        SpectralRunConfig(
            grid_size=grid_size,
            viscosity=config.viscosity,
            side_length=config.side_length,
            seed=config.seed,
            active_bandwidth=3,
            absolute_tolerance=config.absolute_tolerance,
            relative_tolerance=config.relative_tolerance,
        )
    )


def _mode_index(mode: FourierMode, grid_size: GridSize) -> tuple[int, int, int]:
    return mode[0] % grid_size, mode[1] % grid_size, mode[2] % grid_size


def target_x(
    candidate_index: CandidateIndex, candidates_per_stage: CandidateCount
) -> PositiveScalar:
    if candidates_per_stage == 1:
        return (MIN_TARGET_X + MAX_TARGET_X) / 2.0
    return MIN_TARGET_X + (MAX_TARGET_X - MIN_TARGET_X) * candidate_index / (
        candidates_per_stage - 1
    )


def _chosen_high_shell(
    stage: ShellStage,
    target: PositiveScalar,
    candidate_index: CandidateIndex,
    candidates_per_stage: CandidateCount,
) -> int:
    eligible = tuple(shell for shell in STAGE_SHELLS[stage] if shell >= math.ceil(target))
    if candidates_per_stage == 1:
        return eligible[-1]
    return eligible[candidate_index * (len(eligible) - 1) // (candidates_per_stage - 1)]


def construct_shell_field(
    operators: SpectralOperators,
    stage: ShellStage,
    candidate_index: CandidateIndex,
    candidates_per_stage: CandidateCount,
    seed: RandomSeed,
) -> FourierVelocityField:
    target = target_x(candidate_index, candidates_per_stage)
    high_shell = _chosen_high_shell(stage, target, candidate_index, candidates_per_stage)
    high_share = (target - 1.0) / (high_shell - 1.0)
    generator = np.random.default_rng(seed)
    state = np.zeros(operators.velocity_shape, dtype=np.complex128)
    for mode in canonical_modes(stage):
        shell = _mode_shell(mode)
        if shell not in (1, high_shell):
            continue
        coefficient = generator.normal() + 1j * generator.normal()
        coefficient /= abs(coefficient)
        share = 1.0 - high_share if shell == 1 else high_share
        shell_count = sum(_mode_shell(item) == shell for item in canonical_modes(stage))
        amplitude = math.sqrt(share / (operators.volume * shell_count * shell))
        helicity = -1 if generator.integers(0, 2) == 0 else 1
        vector = coefficient * amplitude * _helical_basis(mode, helicity)
        positive_index = _mode_index(mode, operators.grid_size)
        negative_index = _mode_index((-mode[0], -mode[1], -mode[2]), operators.grid_size)
        state[:, positive_index[0], positive_index[1], positive_index[2]] = vector
        state[:, negative_index[0], negative_index[1], negative_index[2]] = np.conjugate(vector)
    return operators.project(state)


def _audit_field(operators: SpectralOperators, field: FourierVelocityField) -> FieldAudit:
    axis = np.arange(operators.grid_size)
    opposite = field[:, (-axis) % operators.grid_size, :, :]
    opposite = opposite[:, :, (-axis) % operators.grid_size, :]
    opposite = opposite[:, :, :, (-axis) % operators.grid_size]
    divergence = np.sum(operators.wave_numbers * field, axis=0)
    masked = field * np.logical_not(operators.dealias_mask)
    return FieldAudit(
        hermitian_error=float(np.max(np.abs(field - np.conjugate(opposite)))),
        divergence_error=float(np.max(np.abs(divergence))),
        zero_mode_error=float(np.max(np.abs(field[:, 0, 0, 0]))),
        strict_mask_error=float(np.max(np.abs(masked))),
    )


def _shell_fractions(
    operators: SpectralOperators, field: FourierVelocityField
) -> tuple[ShellFraction, ...]:
    vorticity = operators.curl_hat(field)
    total = 0.5 * operators.energy_inner_product(vorticity, vorticity)
    grouped: dict[int, float] = {}
    for mode in canonical_modes(ShellStage.UP_TO_12):
        shell = _mode_shell(mode)
        positive_index = _mode_index(mode, operators.grid_size)
        component = vorticity[:, positive_index[0], positive_index[1], positive_index[2]]
        grouped[shell] = grouped.get(shell, 0.0) + operators.volume * float(
            np.vdot(component, component).real
        )
    return tuple(
        ShellFraction(shell_squared=shell, enstrophy_fraction=value / total)
        for shell, value in sorted(grouped.items())
        if value > 0.0
    )


def _theta_at_ratio(enstrophy: float, stretching: float, dissipation: float, rho: float) -> float:
    gamma = 27.0 / (8.0 * math.pi**4)
    return (stretching * math.sqrt(rho) - dissipation * math.sqrt(enstrophy)) / (
        gamma * math.pow(enstrophy, 1.5) * rho**2
    )


def rho_from_reference_at_sigma(reference_rho: float, sigma: float) -> float:
    return reference_rho * math.exp(sigma)


def falsification_flags(lambda_ratio: float, theta_supremum: float) -> tuple[bool, bool]:
    return (
        lambda_ratio > UNIFORM_DEFICIT_THRESHOLD + LAMBDA_FALSIFICATION_MARGIN,
        theta_supremum > THETA_FALSIFICATION_THRESHOLD,
    )


def record_falsification_flags(
    candidates: tuple[B188Candidate, ...],
    refinements: tuple[B188Refinement, ...],
    near_hit_rechecks: tuple[B188Refinement, ...],
) -> tuple[bool, bool]:
    measurements = _measurements(candidates, refinements, near_hit_rechecks)
    return (
        any(
            value > UNIFORM_DEFICIT_THRESHOLD + LAMBDA_FALSIFICATION_MARGIN
            for value in (item.lambda_ratio for item in measurements)
        ),
        any(
            value > THETA_FALSIFICATION_THRESHOLD
            for value in (item.theta_supremum_estimate for item in measurements)
        ),
    )


def _measurements(
    candidates: tuple[B188Candidate, ...],
    refinements: tuple[B188Refinement, ...],
    near_hit_rechecks: tuple[B188Refinement, ...],
) -> tuple[B188Candidate, ...]:
    return candidates + tuple(item.refinement_candidate for item in refinements + near_hit_rechecks)


def _candidate_operators(candidate: B188Candidate) -> SpectralOperators:
    return SpectralOperators(
        SpectralRunConfig(
            grid_size=candidate.grid_size,
            viscosity=candidate.viscosity,
            side_length=candidate.side_length,
            seed=candidate.base_seed,
            active_bandwidth=3,
            absolute_tolerance=candidate.absolute_tolerance,
            relative_tolerance=candidate.relative_tolerance,
        )
    )


def _reconstruct_candidate_field(candidate: B188Candidate) -> FourierVelocityField:
    return construct_shell_field(
        _candidate_operators(candidate),
        candidate.stage,
        candidate.candidate_index,
        candidate.candidate_count,
        candidate.random_seed,
    )


def _direct_theta(
    operators: SpectralOperators, field: FourierVelocityField, enstrophy: float
) -> float:
    amplitude = math.sqrt(SAFE_PORTAL_RHO / enstrophy)
    coefficients = derive_amplitude_ray_coefficients(operators, field)
    direct = compute_critical_efficiency_diagnostics(
        operators,
        np.asarray(
            (1.0 if coefficients.enstrophy_production_cubic >= 0.0 else -1.0) * amplitude * field,
            dtype=np.complex128,
        ),
    )
    return direct.enstrophy_production / ((27.0 / (8.0 * math.pi**4)) * direct.enstrophy**3)


def _candidate(payload: CandidatePayload) -> B188Candidate:
    config, stage, candidate_index = payload
    stage_offset = tuple(ShellStage).index(stage) * 10_000
    random_seed = config.seed + stage_offset + candidate_index
    operators = _operators(config, config.grid_size)
    field = construct_shell_field(
        operators, stage, candidate_index, config.candidates_per_stage, random_seed
    )
    coefficients = derive_amplitude_ray_coefficients(operators, field)
    enstrophy = float(coefficients.enstrophy_quadratic)
    stretching = abs(float(coefficients.enstrophy_production_cubic))
    dissipation = float(coefficients.enstrophy_production_viscous_quadratic)
    rho_theta = (
        16.0 * enstrophy * dissipation**2 / (9.0 * stretching**2) if stretching > 0.0 else math.inf
    )
    interior = rho_theta < PORTAL_RHO_UPPER
    optimizer_rho = rho_theta if interior else SAFE_PORTAL_RHO
    theta_supremum = _theta_at_ratio(
        enstrophy,
        stretching,
        dissipation,
        rho_theta if interior else PORTAL_RHO_UPPER,
    )
    amplitude = math.sqrt(SAFE_PORTAL_RHO / enstrophy)
    direct = compute_critical_efficiency_diagnostics(
        operators,
        np.asarray(
            (1.0 if coefficients.enstrophy_production_cubic >= 0.0 else -1.0) * amplitude * field,
            dtype=np.complex128,
        ),
    )
    direct_theta = direct.enstrophy_production / ((27.0 / (8.0 * math.pi**4)) * direct.enstrophy**3)
    analytic_safe_theta = _theta_at_ratio(enstrophy, stretching, dissipation, SAFE_PORTAL_RHO)
    return B188Candidate(
        stage=stage,
        candidate_index=candidate_index,
        random_seed=random_seed,
        base_seed=config.seed,
        candidate_count=config.candidates_per_stage,
        grid_size=config.grid_size,
        viscosity=config.viscosity,
        side_length=config.side_length,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
        target_x=target_x(candidate_index, config.candidates_per_stage),
        shape_sha256=hashlib.sha256(field.tobytes(order="C")).hexdigest(),
        enstrophy=enstrophy,
        absolute_stretching=stretching,
        dissipation=dissipation,
        x=dissipation / (2.0 * enstrophy),
        lambda_ratio=stretching
        / (STRETCHING_CONSTANT * math.pow(enstrophy, 0.75) * math.pow(dissipation, 0.75)),
        theta_supremum_estimate=theta_supremum,
        theta_optimizer_rho=optimizer_rho,
        theta_optimizer_is_interior=interior,
        direct_theta_at_safe_rho=direct_theta,
        direct_recomputation_error=abs(direct_theta - analytic_safe_theta),
        audit=_audit_field(operators, field),
        shell_fractions=_shell_fractions(operators, field),
    )


def _is_near_hit(candidate: B188Candidate) -> bool:
    return (
        candidate.lambda_ratio >= UNIFORM_DEFICIT_THRESHOLD - LAMBDA_FALSIFICATION_MARGIN
        or candidate.theta_supremum_estimate
        >= THETA_FALSIFICATION_THRESHOLD - LAMBDA_FALSIFICATION_MARGIN
    )


def run_b188_pilot(config: B188PilotConfig | None = None) -> B188PilotReport:
    config = B188PilotConfig() if config is None else config
    payloads = tuple(
        (config, stage, candidate_index)
        for stage in ShellStage
        for candidate_index in range(config.candidates_per_stage)
    )
    if config.workers == 1:
        candidates = tuple(_candidate(payload) for payload in payloads)
    else:
        with ProcessPoolExecutor(max_workers=config.workers) as executor:
            candidates = tuple(executor.map(_candidate, payloads))
    refinement_config = config.model_copy(
        update={"grid_size": config.refinement_grid_size, "workers": 1}
    )
    refined_candidates = tuple(
        _candidate((refinement_config, stage, candidate_index))
        for stage, candidate_index in (
            (stage, candidate_index)
            for stage in ShellStage
            for candidate_index in range(config.candidates_per_stage)
        )
    )
    refinements = tuple(
        B188Refinement(
            stage=baseline.stage,
            candidate_index=baseline.candidate_index,
            baseline_grid_size=config.grid_size,
            refinement_grid_size=config.refinement_grid_size,
            baseline_lambda_ratio=baseline.lambda_ratio,
            refinement_lambda_ratio=refined.lambda_ratio,
            lambda_absolute_difference=abs(baseline.lambda_ratio - refined.lambda_ratio),
            baseline_theta_supremum_estimate=baseline.theta_supremum_estimate,
            refinement_theta_supremum_estimate=refined.theta_supremum_estimate,
            theta_absolute_difference=abs(
                baseline.theta_supremum_estimate - refined.theta_supremum_estimate
            ),
            refinement_strict_mask_error=refined.audit.strict_mask_error,
            refinement_candidate=refined,
        )
        for baseline, refined in zip(candidates, refined_candidates, strict=True)
    )
    near_hit_candidates = tuple(candidate for candidate in candidates if _is_near_hit(candidate))
    near_hit_config = config.model_copy(
        update={"grid_size": config.near_hit_grid_size, "workers": 1}
    )
    near_hit_rechecks = tuple(
        B188Refinement(
            stage=baseline.stage,
            candidate_index=baseline.candidate_index,
            baseline_grid_size=config.grid_size,
            refinement_grid_size=config.near_hit_grid_size,
            baseline_lambda_ratio=baseline.lambda_ratio,
            refinement_lambda_ratio=rechecked.lambda_ratio,
            lambda_absolute_difference=abs(baseline.lambda_ratio - rechecked.lambda_ratio),
            baseline_theta_supremum_estimate=baseline.theta_supremum_estimate,
            refinement_theta_supremum_estimate=rechecked.theta_supremum_estimate,
            theta_absolute_difference=abs(
                baseline.theta_supremum_estimate - rechecked.theta_supremum_estimate
            ),
            refinement_strict_mask_error=rechecked.audit.strict_mask_error,
            refinement_candidate=rechecked,
        )
        for baseline, rechecked in zip(
            near_hit_candidates,
            (
                _candidate((near_hit_config, candidate.stage, candidate.candidate_index))
                for candidate in near_hit_candidates
            ),
            strict=True,
        )
    )
    measurements = _measurements(candidates, refinements, near_hit_rechecks)
    maximum_lambda = max(measurements, key=lambda candidate: candidate.lambda_ratio)
    maximum_theta = max(measurements, key=lambda candidate: candidate.theta_supremum_estimate)
    uniform_deficit_falsified, portal_theta_falsified = record_falsification_flags(
        candidates, refinements, near_hit_rechecks
    )
    return B188PilotReport(
        schema_version="b188-portal-shell-deficit-scout-v1",
        config=config,
        portal_rho_upper_exact=ExactRational.from_fraction(PORTAL_RHO_UPPER_EXACT),
        portal_rho_upper=PORTAL_RHO_UPPER,
        safe_portal_rho=SAFE_PORTAL_RHO,
        uniform_deficit_threshold=UNIFORM_DEFICIT_THRESHOLD,
        lambda_falsification_margin=LAMBDA_FALSIFICATION_MARGIN,
        theta_falsification_threshold=THETA_FALSIFICATION_THRESHOLD,
        candidates=candidates,
        refinements=refinements,
        near_hit_rechecks=near_hit_rechecks,
        summary=B188Summary(
            candidate_count=len(candidates),
            best_lambda_stage=maximum_lambda.stage,
            best_lambda_candidate_index=maximum_lambda.candidate_index,
            best_lambda_grid_size=maximum_lambda.grid_size,
            maximum_lambda_ratio=maximum_lambda.lambda_ratio,
            best_theta_stage=maximum_theta.stage,
            best_theta_candidate_index=maximum_theta.candidate_index,
            best_theta_grid_size=maximum_theta.grid_size,
            maximum_theta_supremum_estimate=maximum_theta.theta_supremum_estimate,
            uniform_deficit_falsified=uniform_deficit_falsified,
            portal_theta_falsified=portal_theta_falsified,
        ),
        truth=B188TruthBoundary(
            numerical_reconnaissance_only=True,
            strict_dealiasing_checked=True,
            direct_diagnostics_recomputed=True,
            finite_shell_optimization_proved=False,
            tail_bound_proved=False,
            portal_contradiction_proved=False,
            dynamics_evaluated=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
        ),
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the B188 portal shell-deficit reconnaissance."
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    return parser


def main() -> int:
    namespace = _argument_parser().parse_args()
    report = run_b188_pilot(B188PilotConfig(workers=namespace.workers))
    serialized = report.model_dump_json(indent=2) + "\n"
    if namespace.output is None:
        sys.stdout.write(serialized)
    else:
        namespace.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
