from __future__ import annotations

import hashlib
from fractions import Fraction
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227

type ExactScalar = Fraction

HEAT_TIME = Fraction(1, 100)
DELTA = Fraction(1, 100)
STRIP_WIDTH = Fraction(1, 10)
MAXIMUM_Y_FREQUENCY: Literal[13] = 13
MAXIMUM_Z_FREQUENCY: Literal[128] = 128
VERTICAL_GRID_SIZE: Literal[8192] = 8192
SIGNED_GRID_LOWER: Literal[-4096] = -4096
SIGNED_GRID_UPPER: Literal[4095] = 4095
POSITIVE_SHIFT_START: Literal[3968] = 3968
NEGATIVE_SHIFT_START: Literal[3969] = 3969
PROFILE_PREFIX_TERMS: Literal[10] = 10

MASS_ELEMENTARY_LOWER = Fraction(24, 25 * 22) - Fraction(100, 101 * 25)
MASS_LOWER = Fraction(1, 250)
POINT_RESPONSE_SUM_TARGET = Fraction(3, 16)
Q_RHO_UPPER = Fraction(1, 4)
F_RHO_ELEMENTARY_UPPER = Fraction(200, 199) + 2 * Fraction(50, 49)
F_RHO_UPPER = Fraction(31, 10)
C_RHO_ELEMENTARY_UPPER = STRIP_WIDTH * F_RHO_UPPER * Q_RHO_UPPER / MASS_LOWER
C_RHO_UPPER = Fraction(20)
EXPONENTIAL_BASE_UPPER = Fraction(3)
PROFILE_SHIFT_ONE_UPPER = Fraction(350_000)
PROFILE_SHIFT_TWO_UPPER = Fraction(1, 4_000_000)
PROFILE_SHIFT_THREE_UPPER = Fraction(350_000)
GEOMETRIC_RATIO_UPPER = Fraction(10, 11)
DISPLAY_BOUND = Fraction(5_773, 10**156)
THEOREM_BOUND = Fraction(1, 10**152)

B238_REPORT_SHA256: b227.Sha256Digest = (
    "029d28b5232553ff8ee1f15c85b6c85dbae01aafb97c14488eb1b05daaa10a26"
)
VERDICT: Literal["ANALYTIC_VERTICAL_TAIL_BELOW_1E_MINUS_152_CERTIFIED"] = (
    "ANALYTIC_VERTICAL_TAIL_BELOW_1E_MINUS_152_CERTIFIED"
)


class _B239Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


def _point_response_coefficient(frequency: b227.PositiveInteger) -> ExactScalar:
    squared_frequency = frequency**2
    return Fraction(
        2 * frequency,
        (squared_frequency + 4) * (2 * squared_frequency + 3),
    )


def _point_response_sum_upper(prefix_terms: b227.PositiveInteger) -> ExactScalar:
    prefix = sum(
        (_point_response_coefficient(frequency) for frequency in range(1, prefix_terms + 1)),
        start=Fraction(),
    )
    return prefix + Fraction(1, 2 * prefix_terms**2)


def geometric_zero_moment(
    ratio: ExactScalar,
    first_index: b227.PositiveInteger,
) -> ExactScalar:
    if not 0 < ratio < 1:
        raise ValueError("the geometric ratio must lie strictly between zero and one")
    return ratio**first_index / (1 - ratio)


def geometric_first_moment(
    ratio: ExactScalar,
    first_index: b227.PositiveInteger,
) -> ExactScalar:
    if not 0 < ratio < 1:
        raise ValueError("the geometric ratio must lie strictly between zero and one")
    numerator = ratio**first_index * (first_index - (first_index - 1) * ratio)
    return numerator / (1 - ratio) ** 2


def omitted_profile_shift_starts(
    maximum_z_frequency: b227.PositiveInteger,
) -> tuple[b227.PositiveInteger, b227.PositiveInteger]:
    if maximum_z_frequency > SIGNED_GRID_UPPER:
        raise ValueError("the supported vertical frequencies must lie inside the signed grid")
    return (
        SIGNED_GRID_UPPER + 1 - maximum_z_frequency,
        1 - SIGNED_GRID_LOWER - maximum_z_frequency,
    )


def asymmetric_zero_moment_upper_for(
    maximum_z_frequency: b227.PositiveInteger,
) -> ExactScalar:
    positive_shift_start, negative_shift_start = omitted_profile_shift_starts(maximum_z_frequency)
    return geometric_zero_moment(
        GEOMETRIC_RATIO_UPPER,
        positive_shift_start,
    ) + geometric_zero_moment(
        GEOMETRIC_RATIO_UPPER,
        negative_shift_start,
    )


def asymmetric_zero_moment_upper() -> ExactScalar:
    return asymmetric_zero_moment_upper_for(MAXIMUM_Z_FREQUENCY)


def asymmetric_first_moment_upper_for(
    maximum_z_frequency: b227.PositiveInteger,
) -> ExactScalar:
    positive_shift_start, negative_shift_start = omitted_profile_shift_starts(maximum_z_frequency)
    return geometric_first_moment(
        GEOMETRIC_RATIO_UPPER,
        positive_shift_start,
    ) + geometric_first_moment(
        GEOMETRIC_RATIO_UPPER,
        negative_shift_start,
    )


def asymmetric_first_moment_upper() -> ExactScalar:
    return asymmetric_first_moment_upper_for(MAXIMUM_Z_FREQUENCY)


def normalized_vertical_tail_upper_for_support(
    maximum_y_frequency: b227.PositiveInteger,
    maximum_z_frequency: b227.PositiveInteger,
) -> ExactScalar:
    zero_moment = asymmetric_zero_moment_upper_for(maximum_z_frequency)
    first_moment = asymmetric_first_moment_upper_for(maximum_z_frequency)
    shift_caps = (
        PROFILE_SHIFT_ONE_UPPER,
        PROFILE_SHIFT_TWO_UPPER,
        PROFILE_SHIFT_THREE_UPPER,
    )
    bound = Fraction()
    for absolute_shift, coefficient_cap in enumerate(shift_caps, start=1):
        bound += coefficient_cap * (
            maximum_z_frequency * zero_moment
            + Fraction(maximum_y_frequency, absolute_shift) * first_moment
        )
    return 2 * bound


def normalized_vertical_tail_upper_for(
    maximum_y_frequency: b227.PositiveInteger,
) -> ExactScalar:
    return normalized_vertical_tail_upper_for_support(
        maximum_y_frequency,
        MAXIMUM_Z_FREQUENCY,
    )


def normalized_vertical_tail_upper() -> ExactScalar:
    return normalized_vertical_tail_upper_for(MAXIMUM_Y_FREQUENCY)


def _fraction_digest(value: ExactScalar) -> b227.Sha256Digest:
    canonical = f"{value.numerator}/{value.denominator}".encode()
    return hashlib.sha256(canonical).hexdigest()


class TailGeometry(_B239Model):
    source_report: Literal["research/runs/b238-vertical-cutoff-replay/b238-report.json"]
    source_report_sha256: b227.Sha256Digest
    maximum_y_frequency: Literal[13]
    maximum_z_frequency: Literal[128]
    vertical_grid_size: Literal[8192]
    signed_grid_lower: Literal[-4096]
    signed_grid_upper: Literal[4095]
    positive_profile_shift_start: Literal[3968]
    negative_profile_shift_start: Literal[3969]
    exterior_split: Literal["s>=4096_or_s<=-4097"]
    diffusion_tail: Literal["zero_because_diffusion_is_diagonal_and_the_input_is_inside_the_grid"]

    @model_validator(mode="after")
    def shift_starts_reconstruct(self: Self) -> Self:
        if self.source_report_sha256 != B238_REPORT_SHA256:
            raise ValueError("the sealed B238 source digest drifted")
        positive_start = self.signed_grid_upper + 1 - self.maximum_z_frequency
        negative_start = 1 - self.signed_grid_lower - self.maximum_z_frequency
        if positive_start != self.positive_profile_shift_start:
            raise ValueError("the positive omitted profile shift is inconsistent")
        if negative_start != self.negative_profile_shift_start:
            raise ValueError("the negative omitted profile shift is inconsistent")
        return self


class AnalyticProfileBounds(_B239Model):
    profile: Literal["B234_infinite_periodic_heat_profile_q_t"]
    fourier_convention: Literal["hat_f(j)=(2*pi)^-1*integral_0^(2*pi)_f(x)*exp(-i*j*x)_dx"]
    heat_time: b227.ExactRational
    delta: b227.ExactRational
    strip_width: b227.ExactRational
    mass_inequality: Literal["M_t>(24/25)/22-(100/101)/25=112/27775>1/250"]
    mass_elementary_lower: b227.ExactRational
    mass_lower: b227.ExactRational
    point_response_prefix_terms: Literal[10]
    point_response_sum_upper: b227.ExactRational
    point_response_sum_target: b227.ExactRational
    q_rho_upper: b227.ExactRational
    f_rho_elementary_upper: b227.ExactRational
    f_rho_upper: b227.ExactRational
    c_rho_elementary_upper: b227.ExactRational
    c_rho_upper: b227.ExactRational
    exponential_base_upper: b227.ExactRational
    shift_one_coefficient_upper: b227.ExactRational
    shift_two_coefficient_upper: b227.ExactRational
    shift_three_coefficient_upper: b227.ExactRational
    coefficient_bound: Literal["abs(hat_Q_p(j))<=C_p*exp(-rho*abs(j))_for_p=1,2,3"]
    binary_floating_point_used: Literal[False]

    @model_validator(mode="after")
    def rational_profile_bounds_reconstruct(self: Self) -> Self:
        if self.heat_time.as_fraction() != HEAT_TIME:
            raise ValueError("the canonical heat time drifted")
        if self.delta.as_fraction() != DELTA:
            raise ValueError("the canonical delta drifted")
        if self.strip_width.as_fraction() != STRIP_WIDTH:
            raise ValueError("the selected strip width drifted")
        if self.mass_elementary_lower.as_fraction() != MASS_ELEMENTARY_LOWER:
            raise ValueError("the elementary mass bound drifted")
        if self.mass_lower.as_fraction() != MASS_LOWER:
            raise ValueError("the rational mass cap drifted")
        if MASS_ELEMENTARY_LOWER <= MASS_LOWER:
            raise ValueError("the elementary mass inequality did not close")

        response_sum_upper = _point_response_sum_upper(self.point_response_prefix_terms)
        if self.point_response_sum_upper.as_fraction() != response_sum_upper:
            raise ValueError("the point-response sum bound drifted")
        if self.point_response_sum_target.as_fraction() != POINT_RESPONSE_SUM_TARGET:
            raise ValueError("the point-response target drifted")
        if response_sum_upper >= POINT_RESPONSE_SUM_TARGET:
            raise ValueError("the point-response sum target did not close")
        if self.q_rho_upper.as_fraction() != Q_RHO_UPPER:
            raise ValueError("the Q_rho cap drifted")
        if Fraction(4, 3) * POINT_RESPONSE_SUM_TARGET != Q_RHO_UPPER:
            raise ValueError("the Q_rho exponential majorant did not reconstruct")

        if self.f_rho_elementary_upper.as_fraction() != F_RHO_ELEMENTARY_UPPER:
            raise ValueError("the elementary F_rho bound drifted")
        if self.f_rho_upper.as_fraction() != F_RHO_UPPER:
            raise ValueError("the rational F_rho cap drifted")
        if F_RHO_ELEMENTARY_UPPER >= F_RHO_UPPER:
            raise ValueError("the F_rho cap did not close")
        if self.c_rho_elementary_upper.as_fraction() != C_RHO_ELEMENTARY_UPPER:
            raise ValueError("the elementary C_rho bound drifted")
        if self.c_rho_upper.as_fraction() != C_RHO_UPPER:
            raise ValueError("the rational C_rho cap drifted")
        if C_RHO_ELEMENTARY_UPPER >= C_RHO_UPPER:
            raise ValueError("the C_rho cap did not close")
        if self.exponential_base_upper.as_fraction() != EXPONENTIAL_BASE_UPPER:
            raise ValueError("the elementary exponential base cap drifted")

        shift_one_raw = DELTA**2 * EXPONENTIAL_BASE_UPPER**C_RHO_UPPER
        shift_two_raw = DELTA**3 * Q_RHO_UPPER
        shift_three_raw = shift_one_raw * (1 + 2 * DELTA**2 * Q_RHO_UPPER**2)
        observed_caps = (
            self.shift_one_coefficient_upper.as_fraction(),
            self.shift_two_coefficient_upper.as_fraction(),
            self.shift_three_coefficient_upper.as_fraction(),
        )
        expected_caps = (
            PROFILE_SHIFT_ONE_UPPER,
            PROFILE_SHIFT_TWO_UPPER,
            PROFILE_SHIFT_THREE_UPPER,
        )
        if observed_caps != expected_caps:
            raise ValueError("the analytic profile coefficient caps drifted")
        if shift_one_raw > observed_caps[0]:
            raise ValueError("the Q1 coefficient cap did not close")
        if shift_two_raw > observed_caps[1]:
            raise ValueError("the Q2 coefficient cap did not close")
        if shift_three_raw > observed_caps[2]:
            raise ValueError("the Q3 coefficient cap did not close")
        return self


class ExactTailBound(_B239Model):
    geometric_ratio_inequality: Literal["exp(-1/10)<10/11_from_exp(1/10)>1+1/10"]
    geometric_ratio_upper: b227.ExactRational
    zero_moment_formula: Literal["q^Lplus/(1-q)+q^Lminus/(1-q)"]
    first_moment_formula: Literal[
        "q^Lplus*(Lplus-(Lplus-1)*q)/(1-q)^2+q^Lminus*(Lminus-(Lminus-1)*q)/(1-q)^2"
    ]
    zero_moment_sha256: b227.Sha256Digest
    first_moment_sha256: b227.Sha256Digest
    normalized_bound_formula: Literal["2*sum_p=1^3_Cp*(Nz*S0+(Ny/p)*S1)"]
    exact_normalized_bound_sha256: b227.Sha256Digest
    display_upper: b227.ExactRational
    theorem_upper: b227.ExactRational
    strict_display_bound_proved: Literal[True]
    strict_theorem_bound_proved: Literal[True]

    @model_validator(mode="after")
    def exact_tail_bound_reconstructs(self: Self) -> Self:
        if self.geometric_ratio_upper.as_fraction() != GEOMETRIC_RATIO_UPPER:
            raise ValueError("the geometric ratio cap drifted")
        zero_moment = asymmetric_zero_moment_upper()
        first_moment = asymmetric_first_moment_upper()
        normalized_bound = normalized_vertical_tail_upper()
        if self.zero_moment_sha256 != _fraction_digest(zero_moment):
            raise ValueError("the exact zero-moment digest does not reconstruct")
        if self.first_moment_sha256 != _fraction_digest(first_moment):
            raise ValueError("the exact first-moment digest does not reconstruct")
        if self.exact_normalized_bound_sha256 != _fraction_digest(normalized_bound):
            raise ValueError("the exact normalized tail digest does not reconstruct")
        if self.display_upper.as_fraction() != DISPLAY_BOUND:
            raise ValueError("the display tail cap drifted")
        if self.theorem_upper.as_fraction() != THEOREM_BOUND:
            raise ValueError("the theorem tail cap drifted")
        if not normalized_bound < DISPLAY_BOUND < THEOREM_BOUND:
            raise ValueError("the strict analytic tail gate did not close")
        return self


class TruthBoundary(_B239Model):
    exact_rational_arithmetic_only: Literal[True]
    analytic_infinite_profile_vertical_tail_certified: Literal[True]
    applies_to_every_nonzero_input_supported_in_b238_rectangle: Literal[True]
    signed_fft_endpoint_asymmetry_preserved: Literal[True]
    b238_binary64_candidate_coefficients_needed_for_this_bound: Literal[False]
    sampled_96_term_profile_resolved_coefficients_enclosed: Literal[False]
    sampled_profile_to_analytic_infinite_profile_difference_enclosed: Literal[False]
    full_analytic_operator_residual_enclosed: Literal[False]
    cofinal_joint_cutoff_sequence_constructed: Literal[False]
    adjoint_kernel_proved: Literal[False]
    external_source_incompatibility_proved: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B239Mathematics(_B239Model):
    geometry: TailGeometry
    profile: AnalyticProfileBounds
    tail: ExactTailBound
    truth: TruthBoundary


class B239AnalyticVerticalTailCertificate(_B239Model):
    schema_version: Literal["b239-analytic-vertical-tail-v1"]
    verdict: Literal["ANALYTIC_VERTICAL_TAIL_BELOW_1E_MINUS_152_CERTIFIED"]
    mathematics: B239Mathematics
    mathematical_sha256: b227.Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.mathematics.model_dump_json().encode()).hexdigest()
        if observed != self.mathematical_sha256:
            raise ValueError("the B239 mathematical digest does not reconstruct")
        return self


def _exact_rational(value: ExactScalar) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(value)


def build_b239_analytic_vertical_tail_certificate() -> B239AnalyticVerticalTailCertificate:
    geometry = TailGeometry(
        source_report="research/runs/b238-vertical-cutoff-replay/b238-report.json",
        source_report_sha256=B238_REPORT_SHA256,
        maximum_y_frequency=MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=MAXIMUM_Z_FREQUENCY,
        vertical_grid_size=VERTICAL_GRID_SIZE,
        signed_grid_lower=SIGNED_GRID_LOWER,
        signed_grid_upper=SIGNED_GRID_UPPER,
        positive_profile_shift_start=POSITIVE_SHIFT_START,
        negative_profile_shift_start=NEGATIVE_SHIFT_START,
        exterior_split="s>=4096_or_s<=-4097",
        diffusion_tail="zero_because_diffusion_is_diagonal_and_the_input_is_inside_the_grid",
    )
    profile = AnalyticProfileBounds(
        profile="B234_infinite_periodic_heat_profile_q_t",
        fourier_convention=("hat_f(j)=(2*pi)^-1*integral_0^(2*pi)_f(x)*exp(-i*j*x)_dx"),
        heat_time=_exact_rational(HEAT_TIME),
        delta=_exact_rational(DELTA),
        strip_width=_exact_rational(STRIP_WIDTH),
        mass_inequality="M_t>(24/25)/22-(100/101)/25=112/27775>1/250",
        mass_elementary_lower=_exact_rational(MASS_ELEMENTARY_LOWER),
        mass_lower=_exact_rational(MASS_LOWER),
        point_response_prefix_terms=PROFILE_PREFIX_TERMS,
        point_response_sum_upper=_exact_rational(_point_response_sum_upper(PROFILE_PREFIX_TERMS)),
        point_response_sum_target=_exact_rational(POINT_RESPONSE_SUM_TARGET),
        q_rho_upper=_exact_rational(Q_RHO_UPPER),
        f_rho_elementary_upper=_exact_rational(F_RHO_ELEMENTARY_UPPER),
        f_rho_upper=_exact_rational(F_RHO_UPPER),
        c_rho_elementary_upper=_exact_rational(C_RHO_ELEMENTARY_UPPER),
        c_rho_upper=_exact_rational(C_RHO_UPPER),
        exponential_base_upper=_exact_rational(EXPONENTIAL_BASE_UPPER),
        shift_one_coefficient_upper=_exact_rational(PROFILE_SHIFT_ONE_UPPER),
        shift_two_coefficient_upper=_exact_rational(PROFILE_SHIFT_TWO_UPPER),
        shift_three_coefficient_upper=_exact_rational(PROFILE_SHIFT_THREE_UPPER),
        coefficient_bound="abs(hat_Q_p(j))<=C_p*exp(-rho*abs(j))_for_p=1,2,3",
        binary_floating_point_used=False,
    )
    tail = ExactTailBound(
        geometric_ratio_inequality="exp(-1/10)<10/11_from_exp(1/10)>1+1/10",
        geometric_ratio_upper=_exact_rational(GEOMETRIC_RATIO_UPPER),
        zero_moment_formula="q^Lplus/(1-q)+q^Lminus/(1-q)",
        first_moment_formula=(
            "q^Lplus*(Lplus-(Lplus-1)*q)/(1-q)^2+q^Lminus*(Lminus-(Lminus-1)*q)/(1-q)^2"
        ),
        zero_moment_sha256=_fraction_digest(asymmetric_zero_moment_upper()),
        first_moment_sha256=_fraction_digest(asymmetric_first_moment_upper()),
        normalized_bound_formula="2*sum_p=1^3_Cp*(Nz*S0+(Ny/p)*S1)",
        exact_normalized_bound_sha256=_fraction_digest(normalized_vertical_tail_upper()),
        display_upper=_exact_rational(DISPLAY_BOUND),
        theorem_upper=_exact_rational(THEOREM_BOUND),
        strict_display_bound_proved=True,
        strict_theorem_bound_proved=True,
    )
    truth = TruthBoundary(
        exact_rational_arithmetic_only=True,
        analytic_infinite_profile_vertical_tail_certified=True,
        applies_to_every_nonzero_input_supported_in_b238_rectangle=True,
        signed_fft_endpoint_asymmetry_preserved=True,
        b238_binary64_candidate_coefficients_needed_for_this_bound=False,
        sampled_96_term_profile_resolved_coefficients_enclosed=False,
        sampled_profile_to_analytic_infinite_profile_difference_enclosed=False,
        full_analytic_operator_residual_enclosed=False,
        cofinal_joint_cutoff_sequence_constructed=False,
        adjoint_kernel_proved=False,
        external_source_incompatibility_proved=False,
        stationary_root_constructed=False,
        trajectory_controlled=False,
        navier_stokes_regularity_proved=False,
        clay_problem_solved=False,
        literature_novelty_claimed=False,
    )
    mathematics = B239Mathematics(
        geometry=geometry,
        profile=profile,
        tail=tail,
        truth=truth,
    )
    digest = hashlib.sha256(mathematics.model_dump_json().encode()).hexdigest()
    return B239AnalyticVerticalTailCertificate(
        schema_version="b239-analytic-vertical-tail-v1",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=digest,
    )
