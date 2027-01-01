from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type ExactScale = Fraction | int
type RationalInterval = tuple[ExactScalar, ExactScalar]
type PhaseLabel = Literal["theta0=+pi/4", "theta0=-pi/4"]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]

MASS = Fraction(3, 550)
ATAN_TERMS = 48
TRIG_TERMS = 20
EXP_TERMS = 24
EXP_SQUARINGS = 6
PI_SCALE = 10**30
SQRT_SCALE = 10**30
INTERVAL_SCALE = 10**45
PI_ENCLOSURE = (
    Fraction(3_141_592_653_589_793_238_462_643_383_279, PI_SCALE),
    Fraction(3_141_592_653_589_793_238_462_643_383_280, PI_SCALE),
)
SQRT_THREE_HALVES_ENCLOSURE = (
    Fraction(1_224_744_871_391_589_049_098_642_037_352, SQRT_SCALE),
    Fraction(1_224_744_871_391_589_049_098_642_037_353, SQRT_SCALE),
)

VERDICT: Literal["POINT_LAYER_R4_POSITIVE_AND_PROFILEWISE_NARROW_LAYER_PERSISTENCE"] = (
    "POINT_LAYER_R4_POSITIVE_AND_PROFILEWISE_NARROW_LAYER_PERSISTENCE"
)


class _B227Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ExactRational(_B227Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self: Self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls: type[Self], value: ExactScalar) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self: Self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class RationalIntervalEvidence(_B227Model):
    lower: ExactRational
    upper: ExactRational

    @model_validator(mode="after")
    def is_ordered(self: Self) -> Self:
        if self.lower.as_fraction() > self.upper.as_fraction():
            raise ValueError("the rational interval is reversed")
        return self

    @classmethod
    def from_interval(cls: type[Self], value: RationalInterval) -> Self:
        return cls(
            lower=ExactRational.from_fraction(value[0]),
            upper=ExactRational.from_fraction(value[1]),
        )

    def as_interval(self: Self) -> RationalInterval:
        return self.lower.as_fraction(), self.upper.as_fraction()


class ArithmeticLedger(_B227Model):
    endpoint_type: Literal["fractions.Fraction_only"]
    directed_rounding: Literal[
        "every_arithmetic_operation_rounded_outward_to_the_exact_10^-45_rational_grid"
    ]
    pi_enclosure: Literal["pi=16*atan(1/5)-4*atan(1/239)_with_consecutive_alternating_partial_sums"]
    sqrt_enclosure: Literal["predeclared_30_decimal_rational_endpoints_verified_by_exact_squaring"]
    trigonometric_enclosure: Literal[
        "sin_and_cos_by_consecutive_alternating_Taylor_sums_on_0<=2*x<1"
    ]
    exponential_enclosure: Literal[
        "exp_after_division_by_2^6_by_24_term_rational_Taylor_sum_plus_geometric_tail_then_6_interval_squarings"
    ]
    root_method: Literal["predeclared_rational_brackets_with_directed_phase_residual_signs"]
    binary_floating_point_used: Literal[False]
    pi: RationalIntervalEvidence
    sqrt_three_halves: RationalIntervalEvidence


class PhaseResonanceEvidence(_B227Model):
    phase: PhaseLabel
    root_equation: Literal["phi(x0)=-pi/4_for_theta0=+pi/4_or_phi(x0)=-3*pi/4_for_theta0=-pi/4"]
    root: RationalIntervalEvidence
    left_phase_residual: RationalIntervalEvidence
    right_phase_residual: RationalIntervalEvidence
    theta_prime: RationalIntervalEvidence
    r4_at_b_equals_one: RationalIntervalEvidence

    @model_validator(mode="after")
    def signs_are_strict(self: Self) -> Self:
        if self.left_phase_residual.lower.as_fraction() <= 0:
            raise ValueError("the left endpoint does not have a strict positive residual")
        if self.right_phase_residual.upper.as_fraction() >= 0:
            raise ValueError("the right endpoint does not have a strict negative residual")
        if self.theta_prime.upper.as_fraction() >= 0:
            raise ValueError("the phase root is not certified simple and decreasing")
        if self.r4_at_b_equals_one.lower.as_fraction() <= 0:
            raise ValueError("r4 is not certified strictly positive")
        return self


class FiniteWidthPersistenceLedger(_B227Model):
    layer_hypotheses: Literal[
        "rho_is_fixed_even_nonnegative_C_c_infinity((-1,1))_and_integral_rho=1"
    ]
    b218_specialization: Literal["rho=phi^2/integral(phi^2)_for_B218_even_nonzero_phi"]
    multiplier: Literal["m_epsilon(n)=integral_rho(t)*cos(n*epsilon*t)_dt"]
    convolution_identity: Literal[
        "q_epsilon_is_the_periodic_convolution_integral_rho(t)*q0(x-epsilon*t)_dt"
    ]
    local_convergence: Literal[
        "q_epsilon_to_q0_in_C4_only_on_compact_root_neighborhoods_separated_from_the_layer_center"
    ]
    phase_normalization: Literal[
        "M_epsilon=abs(mean(fprime*q_epsilon))_to_3/550_and_phi_epsilon_prime=fprime*q_epsilon/M_epsilon"
    ]
    stress_zero_phases: Literal["theta0=plus_or_minus_pi/4_remain_exact_by_parity"]
    persistence_argument: Literal[
        "simple_root_continuation_and_continuity_of_the_invariant_r4_jet_functional"
    ]
    conclusion: Literal[
        "for_each_fixed_admissible_rho_there_exists_epsilon0(rho)>0_such_that_both_continued_roots_have_r4>0_for_0<epsilon<epsilon0(rho)"
    ]
    explicit_uniform_width_threshold_proved: Literal[False]


class TruthBoundary(_B227Model):
    point_layer_both_phase_roots_interval_certified: Literal[True]
    point_layer_both_r4_signs_positive: Literal[True]
    finite_width_profilewise_persistence_proved: Literal[True]
    finite_width_uniform_numeric_threshold_proved: Literal[False]
    b_normalization: Literal["B=1_and_general_sign_unchanged_by_r4_scaling_B^-6"]
    x_exclusion_scope: Literal["only_s>=5/2_for_the_displayed_Q3/H4_rescue_equation"]
    lower_regularities_excluded: Literal[False]
    simultaneous_larger_system_excluded: Literal[False]
    stationary_root_constructed: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B227Mathematics(_B227Model):
    arithmetic: ArithmeticLedger
    phases: tuple[PhaseResonanceEvidence, PhaseResonanceEvidence]
    finite_width: FiniteWidthPersistenceLedger
    truth: TruthBoundary

    @model_validator(mode="after")
    def phase_order_is_exact(self: Self) -> Self:
        if tuple(row.phase for row in self.phases) != (
            "theta0=+pi/4",
            "theta0=-pi/4",
        ):
            raise ValueError("the two stress-zero phases are missing or reordered")
        return self


class B227PointLayerResonanceCertificate(_B227Model):
    schema_version: Literal["b227-point-layer-resonance-v1"]
    verdict: Literal["POINT_LAYER_R4_POSITIVE_AND_PROFILEWISE_NARROW_LAYER_PERSISTENCE"]
    mathematics: B227Mathematics
    mathematical_sha256: Sha256Digest

    @property
    def phases(self: Self) -> tuple[PhaseResonanceEvidence, PhaseResonanceEvidence]:
        return self.mathematics.phases

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.mathematics.model_dump_json().encode()).hexdigest()
        if observed != self.mathematical_sha256:
            raise ValueError("the B227 mathematical digest does not reconstruct")
        return self


def _interval(lower: ExactScalar, upper: ExactScalar) -> RationalInterval:
    if lower > upper:
        raise ValueError("interval endpoints are reversed")
    return lower, upper


def _point(value: ExactScalar) -> RationalInterval:
    return value, value


def _round_lower(value: ExactScalar) -> ExactScalar:
    scaled = value * INTERVAL_SCALE
    return Fraction(scaled.numerator // scaled.denominator, INTERVAL_SCALE)


def _round_upper(value: ExactScalar) -> ExactScalar:
    scaled = value * INTERVAL_SCALE
    ceiling = -((-scaled.numerator) // scaled.denominator)
    return Fraction(ceiling, INTERVAL_SCALE)


def _outward(value: RationalInterval) -> RationalInterval:
    return _round_lower(value[0]), _round_upper(value[1])


def _add(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return _outward((left[0] + right[0], left[1] + right[1]))


def _subtract(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return _outward((left[0] - right[1], left[1] - right[0]))


def _multiply(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return _outward((min(products), max(products)))


def _reciprocal(value: RationalInterval) -> RationalInterval:
    if value[0] <= 0 <= value[1]:
        raise ArithmeticError("the reciprocal interval contains zero")
    return _outward((min(1 / value[0], 1 / value[1]), max(1 / value[0], 1 / value[1])))


def _divide(numerator: RationalInterval, denominator: RationalInterval) -> RationalInterval:
    return _multiply(numerator, _reciprocal(denominator))


def _scale(value: RationalInterval, scalar: ExactScale) -> RationalInterval:
    return _multiply(value, _point(Fraction(scalar)))


def _negate(value: RationalInterval) -> RationalInterval:
    return -value[1], -value[0]


def _power(value: RationalInterval, exponent: int) -> RationalInterval:
    if exponent < 0:
        raise ValueError("interval powers must be nonnegative")
    result = _point(Fraction(1))
    for _ in range(exponent):
        result = _multiply(result, value)
    return result


def _alternating_pair(first_term: ExactScalar, ratio_step: ExactScalar) -> RationalInterval:
    total = first_term
    term = first_term
    for index in range(1, TRIG_TERMS + 1):
        term *= -ratio_step / Fraction((2 * index) * (2 * index + 1))
        total += term
    next_index = TRIG_TERMS + 1
    next_term = term * -ratio_step / Fraction((2 * next_index) * (2 * next_index + 1))
    return min(total, total + next_term), max(total, total + next_term)


def _sin_point(value: ExactScalar) -> RationalInterval:
    if not 0 <= value < 1:
        raise ValueError("the certified sine range is 0 <= x < 1")
    return _alternating_pair(value, value * value)


def _cos_point(value: ExactScalar) -> RationalInterval:
    if not 0 <= value < 1:
        raise ValueError("the certified cosine range is 0 <= x < 1")
    total = Fraction(1)
    term = Fraction(1)
    square = value * value
    for index in range(1, TRIG_TERMS + 1):
        term *= -square / Fraction((2 * index - 1) * (2 * index))
        total += term
    next_index = TRIG_TERMS + 1
    next_term = term * -square / Fraction((2 * next_index - 1) * (2 * next_index))
    return min(total, total + next_term), max(total, total + next_term)


def _sin(value: RationalInterval) -> RationalInterval:
    if value[0] < 0 or value[1] >= 1:
        raise ValueError("the certified sine interval is outside its monotone range")
    return _sin_point(value[0])[0], _sin_point(value[1])[1]


def _cos(value: RationalInterval) -> RationalInterval:
    if value[0] < 0 or value[1] >= 1:
        raise ValueError("the certified cosine interval is outside its monotone range")
    return _cos_point(value[1])[0], _cos_point(value[0])[1]


def _atan_reciprocal(denominator: PositiveInteger) -> RationalInterval:
    inverse = Fraction(1, denominator)
    total = inverse
    term_power = inverse
    square = inverse * inverse
    for index in range(1, ATAN_TERMS + 1):
        term_power *= square
        total += (-1 if index % 2 else 1) * term_power / Fraction(2 * index + 1)
    next_index = ATAN_TERMS + 1
    next_value = (-1 if next_index % 2 else 1) * term_power * square / Fraction(2 * next_index + 1)
    return min(total, total + next_value), max(total, total + next_value)


@cache
def pi_interval() -> RationalInterval:
    machin = _subtract(
        _scale(_atan_reciprocal(5), Fraction(16)),
        _scale(_atan_reciprocal(239), 4),
    )
    if PI_ENCLOSURE[0] > machin[0] or PI_ENCLOSURE[1] < machin[1]:
        raise ArithmeticError("the predeclared rational pi enclosure failed the Machin replay")
    return PI_ENCLOSURE


@cache
def sqrt_three_halves_interval() -> RationalInterval:
    target = Fraction(3, 2)
    lower, upper = SQRT_THREE_HALVES_ENCLOSURE
    if lower * lower > target or upper * upper < target:
        raise ArithmeticError("the predeclared sqrt(3/2) enclosure failed exact squaring")
    return SQRT_THREE_HALVES_ENCLOSURE


def _exp_positive_point(value: ExactScalar) -> RationalInterval:
    if value < 0:
        raise ValueError("the exponential Taylor input must be nonnegative")
    reduced = value / (2**EXP_SQUARINGS)
    total = Fraction(1)
    term = Fraction(1)
    for index in range(1, EXP_TERMS + 1):
        term *= reduced / index
        total += term
    first_omitted = term * reduced / (EXP_TERMS + 1)
    tail_ratio = reduced / (EXP_TERMS + 2)
    if tail_ratio >= 1:
        raise ArithmeticError("the exponential tail ratio is not contractive")
    enclosure = _outward((total, total + first_omitted / (1 - tail_ratio)))
    for _ in range(EXP_SQUARINGS):
        enclosure = _multiply(enclosure, enclosure)
    return enclosure


@cache
def _exp_positive(value: RationalInterval) -> RationalInterval:
    if value[0] < 0:
        raise ValueError("the exponential interval must be nonnegative")
    return _exp_positive_point(value[0])[0], _exp_positive_point(value[1])[1]


def _sinh(value: RationalInterval) -> RationalInterval:
    positive = _exp_positive(value)
    negative = _reciprocal(positive)
    return _scale(_subtract(positive, negative), Fraction(1, 2))


def _cosh(value: RationalInterval) -> RationalInterval:
    positive = _exp_positive(value)
    negative = _reciprocal(positive)
    return _scale(_add(positive, negative), Fraction(1, 2))


def _sinh_cosh(value: RationalInterval) -> tuple[RationalInterval, RationalInterval]:
    positive = _exp_positive(value)
    negative = _reciprocal(positive)
    return (
        _scale(_subtract(positive, negative), Fraction(1, 2)),
        _scale(_add(positive, negative), Fraction(1, 2)),
    )


@cache
def _hyperbolic_ratios(
    frequency: RationalInterval,
    x: RationalInterval,
    pi: RationalInterval,
) -> tuple[RationalInterval, RationalInterval]:
    denominator_argument = _multiply(frequency, pi)
    numerator_argument = _multiply(frequency, _subtract(pi, x))
    denominator = _sinh(denominator_argument)
    numerator_sinh, numerator_cosh = _sinh_cosh(numerator_argument)
    return (
        _divide(numerator_sinh, denominator),
        _divide(numerator_cosh, denominator),
    )


@cache
def _integrated_sine_hyperbolic(
    frequency: RationalInterval,
    harmonic: Literal[1, 2],
    x: RationalInterval,
    pi: RationalInterval,
) -> RationalInterval:
    sine_ratio, cosine_ratio = _hyperbolic_ratios(frequency, x, pi)
    harmonic_interval = _point(Fraction(harmonic))
    harmonic_x = _scale(x, Fraction(harmonic))
    numerator = _subtract(
        harmonic_interval,
        _add(
            _multiply(_multiply(frequency, _sin(harmonic_x)), cosine_ratio),
            _scale(_multiply(_cos(harmonic_x), sine_ratio), Fraction(harmonic)),
        ),
    )
    denominator = _add(_power(frequency, 2), _point(Fraction(harmonic * harmonic)))
    return _divide(numerator, denominator)


@cache
def _phase_primitive(x: RationalInterval, pi: RationalInterval) -> RationalInterval:
    root = sqrt_three_halves_interval()
    two = _point(Fraction(2))
    first = _subtract(
        _integrated_sine_hyperbolic(root, 1, x, pi),
        _integrated_sine_hyperbolic(two, 1, x, pi),
    )
    second = _subtract(
        _integrated_sine_hyperbolic(root, 2, x, pi),
        _integrated_sine_hyperbolic(two, 2, x, pi),
    )
    return _multiply(_scale(pi, Fraction(110, 3)), _subtract(first, _scale(second, 2)))


@cache
def _phase_residual(
    x: RationalInterval,
    phase: PhaseLabel,
    pi: RationalInterval,
) -> RationalInterval:
    target_shift = Fraction(1, 4) if phase == "theta0=+pi/4" else Fraction(3, 4)
    return _add(_phase_primitive(x, pi), _scale(pi, target_shift))


def _isolate_root(phase: PhaseLabel, pi: RationalInterval) -> RationalInterval:
    if phase == "theta0=+pi/4":
        lower = Fraction(22_810_110_266, 100_000_000_000)
        upper = Fraction(22_810_110_267, 100_000_000_000)
    else:
        lower = Fraction(34_872_505_512, 100_000_000_000)
        upper = Fraction(34_872_505_513, 100_000_000_000)
    left_residual = _phase_residual(_point(lower), phase, pi)
    right_residual = _phase_residual(_point(upper), phase, pi)
    if left_residual[0] <= 0 or right_residual[1] >= 0:
        raise ArithmeticError("the phase root endpoints do not have opposite strict signs")
    return lower, upper


@cache
def _q_derivatives(
    x: RationalInterval,
    pi: RationalInterval,
) -> tuple[
    RationalInterval,
    RationalInterval,
    RationalInterval,
    RationalInterval,
    RationalInterval,
]:
    root = sqrt_three_halves_interval()
    two = _point(Fraction(2))
    root_sinh, root_cosh = _hyperbolic_ratios(root, x, pi)
    two_sinh, two_cosh = _hyperbolic_ratios(two, x, pi)
    root_rows = (
        root_sinh,
        _negate(_multiply(root, root_cosh)),
        _multiply(_power(root, 2), root_sinh),
        _negate(_multiply(_power(root, 3), root_cosh)),
        _multiply(_power(root, 4), root_sinh),
    )
    two_rows = (
        two_sinh,
        _negate(_multiply(two, two_cosh)),
        _multiply(_power(two, 2), two_sinh),
        _negate(_multiply(_power(two, 3), two_cosh)),
        _multiply(_power(two, 4), two_sinh),
    )
    factor = _scale(pi, Fraction(1, 5))
    rows = tuple(
        _multiply(factor, _subtract(root_row, two_row))
        for root_row, two_row in zip(root_rows, two_rows, strict=True)
    )
    return rows[0], rows[1], rows[2], rows[3], rows[4]


def _shear_derivatives(
    x: RationalInterval,
) -> tuple[RationalInterval, RationalInterval, RationalInterval, RationalInterval]:
    sine_x = _sin(x)
    sine_two_x = _sin(_scale(x, 2))
    cosine_x = _cos(x)
    cosine_two_x = _cos(_scale(x, 2))
    return (
        _subtract(sine_x, _scale(sine_two_x, 2)),
        _subtract(cosine_x, _scale(cosine_two_x, 4)),
        _add(_negate(sine_x), _scale(sine_two_x, 8)),
        _add(_negate(cosine_x), _scale(cosine_two_x, 16)),
    )


@cache
def _theta_derivatives(
    x: RationalInterval,
    pi: RationalInterval,
) -> tuple[RationalInterval, RationalInterval, RationalInterval, RationalInterval]:
    q0, q1, q2, q3, _ = _q_derivatives(x, pi)
    shear0, shear1, shear2, shear3 = _shear_derivatives(x)
    theta1 = _scale(_multiply(shear0, q0), 1 / MASS)
    theta2 = _scale(_add(_multiply(shear1, q0), _multiply(shear0, q1)), 1 / MASS)
    theta3 = _scale(
        _add(
            _add(_multiply(shear2, q0), _scale(_multiply(shear1, q1), 2)),
            _multiply(shear0, q2),
        ),
        1 / MASS,
    )
    theta4 = _scale(
        _add(
            _add(_multiply(shear3, q0), _scale(_multiply(shear2, q1), 3)),
            _add(_scale(_multiply(shear1, q2), 3), _multiply(shear0, q3)),
        ),
        1 / MASS,
    )
    return theta1, theta2, theta3, theta4


@cache
def _r4_at_b_equals_one(x: RationalInterval, pi: RationalInterval) -> RationalInterval:
    q0, q1, q2, q3, q4 = _q_derivatives(x, pi)
    theta1, theta2, theta3, theta4 = _theta_derivatives(x, pi)
    p = theta1
    p1 = theta2
    p2 = _subtract(theta3, _power(theta1, 3))
    p3 = _subtract(theta4, _scale(_multiply(_power(theta1, 2), theta2), 6))

    g1 = _scale(_multiply(q0, q1), 2)
    g2 = _scale(_add(_multiply(q0, q2), _power(q1, 2)), 2)
    g3 = _scale(_add(_multiply(q0, q3), _scale(_multiply(q1, q2), 3)), 2)
    g4 = _scale(
        _add(
            _add(_multiply(q0, q4), _scale(_multiply(q1, q3), 4)),
            _scale(_power(q2, 2), 3),
        ),
        2,
    )

    d4 = _divide(g4, _power(p, 4))
    d4 = _subtract(d4, _scale(_divide(_multiply(g3, p1), _power(p, 5)), 6))
    d4 = _subtract(d4, _scale(_divide(_multiply(g2, p2), _power(p, 5)), 4))
    d4 = _add(
        d4,
        _scale(_divide(_multiply(g2, _power(p1, 2)), _power(p, 6)), 15),
    )
    d4 = _subtract(d4, _divide(_multiply(g1, p3), _power(p, 5)))
    d4 = _add(
        d4,
        _scale(_divide(_multiply(_multiply(g1, p1), p2), _power(p, 6)), 10),
    )
    d4 = _subtract(
        d4,
        _scale(_divide(_multiply(g1, _power(p1, 3)), _power(p, 7)), 15),
    )
    return _scale(_negate(d4), Fraction(1, 12))


def _phase_evidence(phase: PhaseLabel, pi: RationalInterval) -> PhaseResonanceEvidence:
    root = _isolate_root(phase, pi)
    return PhaseResonanceEvidence(
        phase=phase,
        root_equation=("phi(x0)=-pi/4_for_theta0=+pi/4_or_phi(x0)=-3*pi/4_for_theta0=-pi/4"),
        root=RationalIntervalEvidence.from_interval(root),
        left_phase_residual=RationalIntervalEvidence.from_interval(
            _phase_residual(_point(root[0]), phase, pi)
        ),
        right_phase_residual=RationalIntervalEvidence.from_interval(
            _phase_residual(_point(root[1]), phase, pi)
        ),
        theta_prime=RationalIntervalEvidence.from_interval(_theta_derivatives(root, pi)[0]),
        r4_at_b_equals_one=RationalIntervalEvidence.from_interval(_r4_at_b_equals_one(root, pi)),
    )


def _mathematical_digest(mathematics: B227Mathematics) -> Sha256Digest:
    return hashlib.sha256(mathematics.model_dump_json().encode()).hexdigest()


def build_b227_point_layer_resonance_certificate() -> B227PointLayerResonanceCertificate:
    pi = pi_interval()
    mathematics = B227Mathematics(
        arithmetic=ArithmeticLedger(
            endpoint_type="fractions.Fraction_only",
            directed_rounding=(
                "every_arithmetic_operation_rounded_outward_to_the_exact_10^-45_rational_grid"
            ),
            pi_enclosure=(
                "pi=16*atan(1/5)-4*atan(1/239)_with_consecutive_alternating_partial_sums"
            ),
            sqrt_enclosure=("predeclared_30_decimal_rational_endpoints_verified_by_exact_squaring"),
            trigonometric_enclosure=(
                "sin_and_cos_by_consecutive_alternating_Taylor_sums_on_0<=2*x<1"
            ),
            exponential_enclosure=(
                "exp_after_division_by_2^6_by_24_term_rational_Taylor_sum_plus_geometric_tail_then_6_interval_squarings"
            ),
            root_method="predeclared_rational_brackets_with_directed_phase_residual_signs",
            binary_floating_point_used=False,
            pi=RationalIntervalEvidence.from_interval(pi),
            sqrt_three_halves=RationalIntervalEvidence.from_interval(sqrt_three_halves_interval()),
        ),
        phases=(
            _phase_evidence("theta0=+pi/4", pi),
            _phase_evidence("theta0=-pi/4", pi),
        ),
        finite_width=FiniteWidthPersistenceLedger(
            layer_hypotheses=(
                "rho_is_fixed_even_nonnegative_C_c_infinity((-1,1))_and_integral_rho=1"
            ),
            b218_specialization="rho=phi^2/integral(phi^2)_for_B218_even_nonzero_phi",
            multiplier="m_epsilon(n)=integral_rho(t)*cos(n*epsilon*t)_dt",
            convolution_identity=(
                "q_epsilon_is_the_periodic_convolution_integral_rho(t)*q0(x-epsilon*t)_dt"
            ),
            local_convergence=(
                "q_epsilon_to_q0_in_C4_only_on_compact_root_neighborhoods_separated_from_the_layer_center"
            ),
            phase_normalization=(
                "M_epsilon=abs(mean(fprime*q_epsilon))_to_3/550_and_phi_epsilon_prime=fprime*q_epsilon/M_epsilon"
            ),
            stress_zero_phases="theta0=plus_or_minus_pi/4_remain_exact_by_parity",
            persistence_argument=(
                "simple_root_continuation_and_continuity_of_the_invariant_r4_jet_functional"
            ),
            conclusion=(
                "for_each_fixed_admissible_rho_there_exists_epsilon0(rho)>0_such_that_both_continued_roots_have_r4>0_for_0<epsilon<epsilon0(rho)"
            ),
            explicit_uniform_width_threshold_proved=False,
        ),
        truth=TruthBoundary(
            point_layer_both_phase_roots_interval_certified=True,
            point_layer_both_r4_signs_positive=True,
            finite_width_profilewise_persistence_proved=True,
            finite_width_uniform_numeric_threshold_proved=False,
            b_normalization="B=1_and_general_sign_unchanged_by_r4_scaling_B^-6",
            x_exclusion_scope="only_s>=5/2_for_the_displayed_Q3/H4_rescue_equation",
            lower_regularities_excluded=False,
            simultaneous_larger_system_excluded=False,
            stationary_root_constructed=False,
            continuation_proved=False,
            global_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B227PointLayerResonanceCertificate(
        schema_version="b227-point-layer-resonance-v1",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=_mathematical_digest(mathematics),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the exact B227 interval certificate.")
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    certificate = build_b227_point_layer_resonance_certificate()
    arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
