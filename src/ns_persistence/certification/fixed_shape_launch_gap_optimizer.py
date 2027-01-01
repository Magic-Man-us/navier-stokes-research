from __future__ import annotations

import argparse
import hashlib
import math
import sys
from enum import StrEnum
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.diagnostics import (
    compute_critical_efficiency_diagnostics,
    derive_amplitude_ray_coefficients,
)
from ns_persistence.experiments import genuine_3d_accumulated_action_search as b185
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import CandidateIndex, FourierVelocityField, GridSize

type ExactScalar = Fraction
type Orientation = Literal[-1, 1]
type BoundarySupremumExpression = Literal[
    "lim_(rho_up_to_U)_[s*sqrt(rho)-d*sqrt(e)]/[gamma*e^(3/2)*rho^2]-1"
]

FiniteFloat = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite B186 observational scalar"),
]
PositiveFloat = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Positive B186 observational scalar"),
]
NonnegativeFloat = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Non-negative B186 error"),
]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
SignedInteger = Annotated[int, Strict()]
DecisionFlag = Annotated[bool, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]

B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER = Fraction(
    6_141_946_279_742_773_657_600_000_000_000,
    1_531_093_146_204_250_943_738_539_293_717,
)
ENDPOINT_SAFETY_ULPS: PositiveInteger = 16
OBSERVATIONAL_CANDIDATE_COUNT: PositiveInteger = 64


def _step_binary64_toward_zero(value: PositiveFloat, steps: PositiveInteger) -> PositiveFloat:
    result = value
    for _ in range(steps):
        result = math.nextafter(result, 0.0)
    return result


SAFE_ENDPOINT_RATIO = _step_binary64_toward_zero(
    float(B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER),
    ENDPOINT_SAFETY_ULPS,
)
OBSERVATIONAL_VISCOSITIES: tuple[PositiveFloat, PositiveFloat] = (0.01, 1.0)
BOUNDARY_SUPREMUM_EXPRESSION: BoundarySupremumExpression = (
    "lim_(rho_up_to_U)_[s*sqrt(rho)-d*sqrt(e)]/[gamma*e^(3/2)*rho^2]-1"
)


class OptimizerCase(StrEnum):
    NONPOSITIVE_STRETCHING = "nonpositive_stretching"
    INTERIOR = "interior"
    STRICT_UPPER_BOUNDARY = "strict_upper_boundary"


class UpperRelation(StrEnum):
    NOT_APPLICABLE = "not_applicable"
    LESS = "less"
    EQUAL = "equal"
    GREATER = "greater"


class ExactSign(StrEnum):
    NEGATIVE = "negative"
    ZERO = "zero"
    POSITIVE = "positive"


class _B186Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B186Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced_with_positive_denominator(self) -> Self:
        reduced = Fraction(self.numerator, self.denominator)
        if reduced.numerator != self.numerator or reduced.denominator != self.denominator:
            raise ValueError("exact rational must be stored in reduced form")
        return self

    @classmethod
    def from_fraction(cls, value: ExactScalar) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class ExactRayCoefficients(_B186Model):
    enstrophy: ExactRational
    stretching: ExactRational
    dissipation: ExactRational
    gamma: ExactRational
    strict_upper_ratio: ExactRational

    @model_validator(mode="after")
    def positive_denominators_and_quadratics(self) -> Self:
        if self.enstrophy.as_fraction() <= 0:
            raise ValueError("fixed-shape enstrophy must be positive")
        if self.dissipation.as_fraction() <= 0:
            raise ValueError("fixed-shape dissipation must be positive")
        if self.gamma.as_fraction() <= 0:
            raise ValueError("gamma must be positive")
        if self.strict_upper_ratio.as_fraction() <= 0:
            raise ValueError("the strict upper ratio must be positive")
        return self


class _ExactDecision(_B186Model):
    optimizer_case: OptimizerCase
    rho_theta: Fraction | None
    rho_theta_relation: UpperRelation
    supremum_attained: DecisionFlag
    attaining_rho: Fraction | None
    exact_interior_gap: Fraction | None
    boundary_gap_sign: ExactSign | None
    all_admissible_launch_gaps_strictly_negative: DecisionFlag
    admissible_launch_contact_exists: DecisionFlag


class ExactLaunchGapCertificate(_B186Model):
    schema_version: Literal["b186-exact-fixed-shape-launch-gap-v1"]
    coefficients: ExactRayCoefficients
    launch_gap_formula: Literal["g(rho)=[s*sqrt(rho)-d*sqrt(e)]/[gamma*e^(3/2)*rho^2]-1"]
    derivative_formula: Literal["g_prime(rho)=rho^(-3)/gamma*[2*d/e-3*s*sqrt(rho)/(2*e^(3/2))]"]
    optimizer_case: OptimizerCase
    rho_theta: ExactRational | None
    rho_theta_relation: UpperRelation
    supremum_attained: DecisionFlag
    attaining_rho: ExactRational | None
    exact_interior_gap: ExactRational | None
    boundary_supremum_expression: BoundarySupremumExpression
    boundary_gap_sign: ExactSign | None
    all_admissible_launch_gaps_strictly_negative: DecisionFlag
    admissible_launch_contact_exists: DecisionFlag
    strict_open_domain: Literal["0<rho<U"]

    @model_validator(mode="after")
    def reconstructs_exact_calculus(self) -> Self:
        expected = _derive_exact_decision(self.coefficients)
        observed_rho = self.rho_theta.as_fraction() if self.rho_theta is not None else None
        observed_attainer = (
            self.attaining_rho.as_fraction() if self.attaining_rho is not None else None
        )
        observed_gap = (
            self.exact_interior_gap.as_fraction() if self.exact_interior_gap is not None else None
        )
        if self.optimizer_case is not expected.optimizer_case:
            raise ValueError("exact optimizer branch drifted")
        if observed_rho != expected.rho_theta:
            raise ValueError("exact rho_theta drifted")
        if self.rho_theta_relation is not expected.rho_theta_relation:
            raise ValueError("exact upper-bound relation drifted")
        if self.supremum_attained is not expected.supremum_attained:
            raise ValueError("strict-domain attainment drifted")
        if observed_attainer != expected.attaining_rho:
            raise ValueError("exact attaining ratio drifted")
        if observed_gap != expected.exact_interior_gap:
            raise ValueError("exact interior gap drifted")
        if self.boundary_gap_sign is not expected.boundary_gap_sign:
            raise ValueError("exact boundary-gap sign drifted")
        if (
            self.all_admissible_launch_gaps_strictly_negative
            is not expected.all_admissible_launch_gaps_strictly_negative
        ):
            raise ValueError("exact all-admissible negativity decision drifted")
        if self.admissible_launch_contact_exists is not expected.admissible_launch_contact_exists:
            raise ValueError("exact launch-contact decision drifted")
        return self


class ObservationalRay(_B186Model):
    candidate_index: CandidateIndex
    random_seed: NonnegativeInteger
    shape_sha256: Sha256Digest
    selected_orientation: Orientation
    enstrophy: PositiveFloat
    raw_stretching: FiniteFloat
    oriented_stretching: NonnegativeFloat
    dissipation: PositiveFloat
    optimizer_case: OptimizerCase
    rho_theta: PositiveFloat
    exact_binary64_boundary_gap_sign: ExactSign
    safe_endpoint_ratio: PositiveFloat
    boundary_supremum_float_estimate: FiniteFloat
    safe_endpoint_analytic_gap: FiniteFloat
    direct_gap_at_viscosity_0_01: FiniteFloat
    direct_gap_at_viscosity_1: FiniteFloat
    direct_ratio_at_viscosity_0_01: PositiveFloat
    direct_ratio_at_viscosity_1: PositiveFloat
    analytic_direct_error_at_viscosity_0_01: NonnegativeFloat
    analytic_direct_error_at_viscosity_1: NonnegativeFloat
    viscosity_gap_difference: NonnegativeFloat

    @model_validator(mode="after")
    def reconstructs_recorded_binary64_calculus(self) -> Self:
        expected_orientation = preferred_orientation(self.raw_stretching)
        if self.selected_orientation != expected_orientation:
            raise ValueError("observational orientation drifted")
        expected_stretching = abs(self.raw_stretching)
        if self.oriented_stretching != expected_stretching:
            raise ValueError("observational oriented stretching drifted")

        coefficients = ExactRayCoefficients(
            enstrophy=ExactRational.from_fraction(Fraction.from_float(self.enstrophy)),
            stretching=ExactRational.from_fraction(Fraction.from_float(expected_stretching)),
            dissipation=ExactRational.from_fraction(Fraction.from_float(self.dissipation)),
            gamma=ExactRational.from_fraction(Fraction.from_float(b185.DEFAULT_GAMMA)),
            strict_upper_ratio=ExactRational.from_fraction(
                B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER
            ),
        )
        decision = _derive_exact_decision(coefficients)
        if decision.rho_theta is None or decision.boundary_gap_sign is None:
            raise ValueError("observational ray must have a positive-stretching optimizer")
        if self.optimizer_case is not decision.optimizer_case:
            raise ValueError("observational optimizer branch drifted")
        if self.rho_theta != float(decision.rho_theta):
            raise ValueError("observational rho_theta drifted")
        if self.exact_binary64_boundary_gap_sign is not decision.boundary_gap_sign:
            raise ValueError("observational exact boundary-gap sign drifted")
        if self.safe_endpoint_ratio != SAFE_ENDPOINT_RATIO:
            raise ValueError("observational safe endpoint drifted")

        expected_boundary_gap = launch_gap_at_ratio(
            self.enstrophy,
            expected_stretching,
            self.dissipation,
            b185.DEFAULT_GAMMA,
            float(B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER),
        )
        if self.boundary_supremum_float_estimate != expected_boundary_gap:
            raise ValueError("observational boundary-gap estimate drifted")
        expected_safe_gap = launch_gap_at_ratio(
            self.enstrophy,
            expected_stretching,
            self.dissipation,
            b185.DEFAULT_GAMMA,
            self.safe_endpoint_ratio,
        )
        if self.safe_endpoint_analytic_gap != expected_safe_gap:
            raise ValueError("observational safe analytic gap drifted")
        expected_low_error = abs(expected_safe_gap - self.direct_gap_at_viscosity_0_01)
        if self.analytic_direct_error_at_viscosity_0_01 != expected_low_error:
            raise ValueError("observational low-viscosity analytic/direct error drifted")
        expected_unit_error = abs(expected_safe_gap - self.direct_gap_at_viscosity_1)
        if self.analytic_direct_error_at_viscosity_1 != expected_unit_error:
            raise ValueError("observational unit-viscosity analytic/direct error drifted")
        expected_viscosity_difference = abs(
            self.direct_gap_at_viscosity_0_01 - self.direct_gap_at_viscosity_1
        )
        if self.viscosity_gap_difference != expected_viscosity_difference:
            raise ValueError("observational viscosity gap difference drifted")
        return self


class ObservationalSummary(_B186Model):
    candidate_count: PositiveInteger
    raw_positive_stretching_count: NonnegativeInteger
    strict_upper_boundary_count: NonnegativeInteger
    interior_count: NonnegativeInteger
    best_candidate_index: CandidateIndex
    best_boundary_gap: FiniteFloat
    maximum_analytic_direct_gap_error: NonnegativeFloat
    maximum_viscosity_gap_difference: NonnegativeFloat
    every_boundary_supremum_negative: Literal[True]


class B186TruthBoundary(_B186Model):
    symbolic_fixed_shape_calculus_exact: Literal[True]
    binary64_branch_classification_exact_for_recorded_coefficients: Literal[True]
    observational_replay_only: Literal[True]
    fourier_coefficients_rigorously_enclosed: Literal[False]
    finite_family_launch_theorem_proved: Literal[False]
    dynamics_evaluated: Literal[False]
    trajectory_reachability_proved: Literal[False]
    first_contact_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B186ObservationalReport(_B186Model):
    schema_version: Literal["b186-fixed-shape-launch-gap-optimizer-v1"]
    coefficient_convention: Literal["E(cw)=c^2*e_and_E_prime(cw)=c^3*s-nu*c^2*d"]
    orientation_policy: Literal["choose_sign_so_oriented_stretching=abs(raw_stretching)"]
    strict_domain: Literal["0<rho<U"]
    exact_upper_ratio: ExactRational
    safe_binary64_endpoint_ratio: PositiveFloat
    viscosities: tuple[PositiveFloat, PositiveFloat]
    rays: tuple[ObservationalRay, ...]
    summary: ObservationalSummary
    truth: B186TruthBoundary

    @model_validator(mode="after")
    def reconstructs_observational_summary(self) -> Self:
        if self.exact_upper_ratio.as_fraction() != B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER:
            raise ValueError("observational exact upper ratio drifted")
        if self.safe_binary64_endpoint_ratio != SAFE_ENDPOINT_RATIO:
            raise ValueError("observational report endpoint drifted")
        if self.viscosities != OBSERVATIONAL_VISCOSITIES:
            raise ValueError("observational viscosity pair drifted")
        if len(self.rays) != OBSERVATIONAL_CANDIDATE_COUNT:
            raise ValueError("observational ray schedule must contain all B185 candidates")
        if tuple(ray.candidate_index for ray in self.rays) != tuple(range(len(self.rays))):
            raise ValueError("observational rays must be complete and ordered")
        if any(ray.random_seed != b185.DEFAULT_SEED + ray.candidate_index for ray in self.rays):
            raise ValueError("observational random-seed schedule drifted")
        if any(ray.safe_endpoint_ratio != self.safe_binary64_endpoint_ratio for ray in self.rays):
            raise ValueError("a ray endpoint differs from the report endpoint")
        positive_count = sum(ray.raw_stretching > 0.0 for ray in self.rays)
        boundary_count = sum(
            ray.optimizer_case is OptimizerCase.STRICT_UPPER_BOUNDARY for ray in self.rays
        )
        interior_count = sum(ray.optimizer_case is OptimizerCase.INTERIOR for ray in self.rays)
        best = max(self.rays, key=lambda ray: ray.boundary_supremum_float_estimate)
        maximum_error = max(
            max(
                ray.analytic_direct_error_at_viscosity_0_01,
                ray.analytic_direct_error_at_viscosity_1,
            )
            for ray in self.rays
        )
        maximum_viscosity_difference = max(ray.viscosity_gap_difference for ray in self.rays)
        if self.summary.candidate_count != len(self.rays):
            raise ValueError("observational candidate count drifted")
        if self.summary.raw_positive_stretching_count != positive_count:
            raise ValueError("observational stretching-sign count drifted")
        if self.summary.strict_upper_boundary_count != boundary_count:
            raise ValueError("observational boundary-branch count drifted")
        if self.summary.interior_count != interior_count:
            raise ValueError("observational interior-branch count drifted")
        if self.summary.best_candidate_index != best.candidate_index:
            raise ValueError("observational best candidate drifted")
        if self.summary.best_boundary_gap != best.boundary_supremum_float_estimate:
            raise ValueError("observational best gap drifted")
        if self.summary.maximum_analytic_direct_gap_error != maximum_error:
            raise ValueError("observational direct-gap error drifted")
        if self.summary.maximum_viscosity_gap_difference != maximum_viscosity_difference:
            raise ValueError("observational viscosity comparison drifted")
        if any(ray.boundary_supremum_float_estimate >= 0.0 for ray in self.rays):
            raise ValueError("the declared negative observational screen drifted")
        if any(ray.exact_binary64_boundary_gap_sign is not ExactSign.NEGATIVE for ray in self.rays):
            raise ValueError("an exact binary64 boundary sign is not negative")
        exact_upper = self.exact_upper_ratio.as_fraction()
        if any(
            Fraction.from_float(actual_ratio) >= exact_upper
            for ray in self.rays
            for actual_ratio in (
                ray.direct_ratio_at_viscosity_0_01,
                ray.direct_ratio_at_viscosity_1,
            )
        ):
            raise ValueError("a directly recomputed launch ratio reached the strict upper bound")
        return self


class _DirectLaunchObservation(_B186Model):
    gap: FiniteFloat
    actual_ratio: PositiveFloat


def _fraction_relation(left: ExactScalar, right: ExactScalar) -> UpperRelation:
    if left < right:
        return UpperRelation.LESS
    if left > right:
        return UpperRelation.GREATER
    return UpperRelation.EQUAL


def _comparison_sign(left: ExactScalar, right: ExactScalar) -> ExactSign:
    if left < right:
        return ExactSign.NEGATIVE
    if left > right:
        return ExactSign.POSITIVE
    return ExactSign.ZERO


def _derive_exact_decision(coefficients: ExactRayCoefficients) -> _ExactDecision:
    enstrophy = coefficients.enstrophy.as_fraction()
    stretching = coefficients.stretching.as_fraction()
    dissipation = coefficients.dissipation.as_fraction()
    gamma = coefficients.gamma.as_fraction()
    upper_ratio = coefficients.strict_upper_ratio.as_fraction()
    if stretching <= 0:
        return _ExactDecision(
            optimizer_case=OptimizerCase.NONPOSITIVE_STRETCHING,
            rho_theta=None,
            rho_theta_relation=UpperRelation.NOT_APPLICABLE,
            supremum_attained=False,
            attaining_rho=None,
            exact_interior_gap=None,
            boundary_gap_sign=ExactSign.NEGATIVE,
            all_admissible_launch_gaps_strictly_negative=True,
            admissible_launch_contact_exists=False,
        )
    rho_theta = Fraction(16) * enstrophy * dissipation**2 / (9 * stretching**2)
    relation = _fraction_relation(rho_theta, upper_ratio)
    if relation is UpperRelation.LESS:
        interior_gap = (
            Fraction(27) * stretching**4 / (256 * gamma * enstrophy**3 * dissipation**3) - 1
        )
        return _ExactDecision(
            optimizer_case=OptimizerCase.INTERIOR,
            rho_theta=rho_theta,
            rho_theta_relation=relation,
            supremum_attained=True,
            attaining_rho=rho_theta,
            exact_interior_gap=interior_gap,
            boundary_gap_sign=None,
            all_admissible_launch_gaps_strictly_negative=interior_gap < 0,
            admissible_launch_contact_exists=interior_gap >= 0,
        )
    boundary_left = stretching**2 * upper_ratio
    boundary_right = enstrophy * (dissipation + gamma * enstrophy * upper_ratio**2) ** 2
    boundary_sign = _comparison_sign(boundary_left, boundary_right)
    return _ExactDecision(
        optimizer_case=OptimizerCase.STRICT_UPPER_BOUNDARY,
        rho_theta=rho_theta,
        rho_theta_relation=relation,
        supremum_attained=False,
        attaining_rho=None,
        exact_interior_gap=None,
        boundary_gap_sign=boundary_sign,
        all_admissible_launch_gaps_strictly_negative=(boundary_sign is not ExactSign.POSITIVE),
        admissible_launch_contact_exists=(boundary_sign is ExactSign.POSITIVE),
    )


def certify_exact_optimizer(
    enstrophy: ExactScalar,
    stretching: ExactScalar,
    dissipation: ExactScalar,
    gamma: ExactScalar,
    upper_ratio: ExactScalar,
) -> ExactLaunchGapCertificate:
    coefficients = ExactRayCoefficients(
        enstrophy=ExactRational.from_fraction(enstrophy),
        stretching=ExactRational.from_fraction(stretching),
        dissipation=ExactRational.from_fraction(dissipation),
        gamma=ExactRational.from_fraction(gamma),
        strict_upper_ratio=ExactRational.from_fraction(upper_ratio),
    )
    decision = _derive_exact_decision(coefficients)
    return ExactLaunchGapCertificate(
        schema_version="b186-exact-fixed-shape-launch-gap-v1",
        coefficients=coefficients,
        launch_gap_formula=("g(rho)=[s*sqrt(rho)-d*sqrt(e)]/[gamma*e^(3/2)*rho^2]-1"),
        derivative_formula=("g_prime(rho)=rho^(-3)/gamma*[2*d/e-3*s*sqrt(rho)/(2*e^(3/2))]"),
        optimizer_case=decision.optimizer_case,
        rho_theta=(
            ExactRational.from_fraction(decision.rho_theta)
            if decision.rho_theta is not None
            else None
        ),
        rho_theta_relation=decision.rho_theta_relation,
        supremum_attained=decision.supremum_attained,
        attaining_rho=(
            ExactRational.from_fraction(decision.attaining_rho)
            if decision.attaining_rho is not None
            else None
        ),
        exact_interior_gap=(
            ExactRational.from_fraction(decision.exact_interior_gap)
            if decision.exact_interior_gap is not None
            else None
        ),
        boundary_supremum_expression=BOUNDARY_SUPREMUM_EXPRESSION,
        boundary_gap_sign=decision.boundary_gap_sign,
        all_admissible_launch_gaps_strictly_negative=(
            decision.all_admissible_launch_gaps_strictly_negative
        ),
        admissible_launch_contact_exists=decision.admissible_launch_contact_exists,
        strict_open_domain="0<rho<U",
    )


def preferred_orientation(stretching: FiniteFloat) -> Orientation:
    return -1 if stretching < 0.0 else 1


def launch_gap_at_ratio(
    enstrophy: PositiveFloat,
    stretching: FiniteFloat,
    dissipation: PositiveFloat,
    gamma: PositiveFloat,
    ratio: PositiveFloat,
) -> FiniteFloat:
    numerator = stretching * math.sqrt(ratio) - dissipation * math.sqrt(enstrophy)
    denominator = gamma * math.pow(enstrophy, 1.5) * math.pow(ratio, 2.0)
    return numerator / denominator - 1.0


def _operators(viscosity: PositiveFloat, grid_size: GridSize) -> SpectralOperators:
    return SpectralOperators(
        SpectralRunConfig(
            grid_size=grid_size,
            viscosity=viscosity,
            side_length=b185.DEFAULT_SIDE_LENGTH,
            seed=b185.DEFAULT_SEED,
            active_bandwidth=b185.ACTIVE_BANDWIDTH,
            absolute_tolerance=b185.DEFAULT_ABSOLUTE_TOLERANCE,
            relative_tolerance=b185.DEFAULT_RELATIVE_TOLERANCE,
        )
    )


def _direct_launch_gap(
    operators: SpectralOperators,
    shape: FourierVelocityField,
    orientation: Orientation,
    shape_enstrophy: PositiveFloat,
    ratio: PositiveFloat,
) -> _DirectLaunchObservation:
    viscosity = operators.config.viscosity
    amplitude = viscosity * math.sqrt(ratio / shape_enstrophy)
    state = np.asarray(orientation * amplitude * shape, dtype=np.complex128)
    diagnostics = compute_critical_efficiency_diagnostics(operators, state)
    return _DirectLaunchObservation(
        gap=(
            viscosity**3
            * diagnostics.enstrophy_production
            / (b185.DEFAULT_GAMMA * diagnostics.enstrophy**3)
            - 1.0
        ),
        actual_ratio=diagnostics.enstrophy / viscosity**2,
    )


def _observational_ray(candidate_index: CandidateIndex) -> ObservationalRay:
    unit_viscosity = OBSERVATIONAL_VISCOSITIES[1]
    config = b185.B185PilotConfig(viscosity=unit_viscosity)
    operators = _operators(unit_viscosity, config.grid_size)
    parameters = b185.deterministic_parameters(config, candidate_index)
    shape = b185.construct_ladder_field(operators, parameters)
    coefficients = derive_amplitude_ray_coefficients(operators, shape)
    enstrophy = float(coefficients.enstrophy_quadratic)
    raw_stretching = float(coefficients.enstrophy_production_cubic)
    dissipation = float(coefficients.enstrophy_production_viscous_quadratic)
    orientation = preferred_orientation(raw_stretching)
    oriented_stretching = abs(raw_stretching)
    exact = certify_exact_optimizer(
        enstrophy=Fraction.from_float(enstrophy),
        stretching=Fraction.from_float(oriented_stretching),
        dissipation=Fraction.from_float(dissipation),
        gamma=Fraction.from_float(b185.DEFAULT_GAMMA),
        upper_ratio=B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER,
    )
    if exact.rho_theta is None or exact.boundary_gap_sign is None:
        raise ValueError("the B185 observational shapes must have nonzero oriented stretching")
    safe_analytic_gap = launch_gap_at_ratio(
        enstrophy,
        oriented_stretching,
        dissipation,
        b185.DEFAULT_GAMMA,
        SAFE_ENDPOINT_RATIO,
    )
    exact_upper_float = float(B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER)
    boundary_gap = launch_gap_at_ratio(
        enstrophy,
        oriented_stretching,
        dissipation,
        b185.DEFAULT_GAMMA,
        exact_upper_float,
    )
    low_operators = _operators(OBSERVATIONAL_VISCOSITIES[0], config.grid_size)
    direct_low = _direct_launch_gap(
        low_operators,
        shape,
        orientation,
        enstrophy,
        SAFE_ENDPOINT_RATIO,
    )
    direct_unit = _direct_launch_gap(
        operators,
        shape,
        orientation,
        enstrophy,
        SAFE_ENDPOINT_RATIO,
    )
    return ObservationalRay(
        candidate_index=candidate_index,
        random_seed=parameters.random_seed,
        shape_sha256=hashlib.sha256(shape.tobytes(order="C")).hexdigest(),
        selected_orientation=orientation,
        enstrophy=enstrophy,
        raw_stretching=raw_stretching,
        oriented_stretching=oriented_stretching,
        dissipation=dissipation,
        optimizer_case=exact.optimizer_case,
        rho_theta=float(exact.rho_theta.as_fraction()),
        exact_binary64_boundary_gap_sign=exact.boundary_gap_sign,
        safe_endpoint_ratio=SAFE_ENDPOINT_RATIO,
        boundary_supremum_float_estimate=boundary_gap,
        safe_endpoint_analytic_gap=safe_analytic_gap,
        direct_gap_at_viscosity_0_01=direct_low.gap,
        direct_gap_at_viscosity_1=direct_unit.gap,
        direct_ratio_at_viscosity_0_01=direct_low.actual_ratio,
        direct_ratio_at_viscosity_1=direct_unit.actual_ratio,
        analytic_direct_error_at_viscosity_0_01=abs(safe_analytic_gap - direct_low.gap),
        analytic_direct_error_at_viscosity_1=abs(safe_analytic_gap - direct_unit.gap),
        viscosity_gap_difference=abs(direct_low.gap - direct_unit.gap),
    )


def build_b186_observational_report() -> B186ObservationalReport:
    rays = tuple(
        _observational_ray(candidate_index)
        for candidate_index in range(OBSERVATIONAL_CANDIDATE_COUNT)
    )
    best = max(rays, key=lambda ray: ray.boundary_supremum_float_estimate)
    maximum_error = max(
        max(
            ray.analytic_direct_error_at_viscosity_0_01,
            ray.analytic_direct_error_at_viscosity_1,
        )
        for ray in rays
    )
    maximum_viscosity_difference = max(ray.viscosity_gap_difference for ray in rays)
    return B186ObservationalReport(
        schema_version="b186-fixed-shape-launch-gap-optimizer-v1",
        coefficient_convention="E(cw)=c^2*e_and_E_prime(cw)=c^3*s-nu*c^2*d",
        orientation_policy="choose_sign_so_oriented_stretching=abs(raw_stretching)",
        strict_domain="0<rho<U",
        exact_upper_ratio=ExactRational.from_fraction(B182_REFERENCE_ENSTROPHY_RATIO_EXACT_UPPER),
        safe_binary64_endpoint_ratio=SAFE_ENDPOINT_RATIO,
        viscosities=OBSERVATIONAL_VISCOSITIES,
        rays=rays,
        summary=ObservationalSummary(
            candidate_count=len(rays),
            raw_positive_stretching_count=sum(ray.raw_stretching > 0.0 for ray in rays),
            strict_upper_boundary_count=sum(
                ray.optimizer_case is OptimizerCase.STRICT_UPPER_BOUNDARY for ray in rays
            ),
            interior_count=sum(ray.optimizer_case is OptimizerCase.INTERIOR for ray in rays),
            best_candidate_index=best.candidate_index,
            best_boundary_gap=best.boundary_supremum_float_estimate,
            maximum_analytic_direct_gap_error=maximum_error,
            maximum_viscosity_gap_difference=maximum_viscosity_difference,
            every_boundary_supremum_negative=True,
        ),
        truth=B186TruthBoundary(
            symbolic_fixed_shape_calculus_exact=True,
            binary64_branch_classification_exact_for_recorded_coefficients=True,
            observational_replay_only=True,
            fourier_coefficients_rigorously_enclosed=False,
            finite_family_launch_theorem_proved=False,
            dynamics_evaluated=False,
            trajectory_reachability_proved=False,
            first_contact_proved=False,
            continuation_proved=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
        ),
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build the B186 fixed-shape launch-gap observational packet."
    )
    parser.add_argument("--output", type=Path)
    return parser


def main() -> int:
    namespace = _argument_parser().parse_args()
    serialized = build_b186_observational_report().model_dump_json(indent=2) + "\n"
    if namespace.output is None:
        sys.stdout.write(serialized)
    else:
        namespace.output.write_text(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
