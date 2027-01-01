from __future__ import annotations

from fractions import Fraction
from functools import cache
from math import comb, factorial
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_b46_scalar_scale_residence_optimization as b48
import test_b46_wiener_residence_majorant as b47
import test_balanced_multiseed_second_jet_obstruction as b42
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveModeSize = Annotated[int, Field(gt=0)]
type DerivativeOrder = Annotated[int, Field(ge=0, le=3)]
type MomentOrder = Annotated[int, Field(ge=0, le=5)]
type ConstraintName = Literal["moment", "stretching", "signal", "gamma", "p2"]
type Coordinate = int
type Shift = tuple[Coordinate, Coordinate]
type BaseMode = tuple[Shift, Rational]
type RationalSequence = tuple[Rational, ...]
type Polynomial = tuple[Rational, ...]
type PolynomialSequence = tuple[Polynomial, ...]
type ExactField = exact.ExactField
type Gaussian = exact.Gaussian
type FieldSeries = tuple[ExactField, ...]
type WindowEntry = tuple[ConstraintName, Rational]

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b46-paired-wiener-five-residence.md"
PARABOLIC_CUTOFF_FACTOR = 16
CANDIDATE_SCALE = Fraction(11, 500)
PROMOTED_RESIDENCE = Fraction(121, 5 * 10**32)
B48_PARABOLIC_RESIDENCE = PARABOLIC_CUTOFF_FACTOR * b48.PROMOTED_RESIDENCE
IMPROVEMENT_FACTOR = Fraction(242000000000000000, 9)
LOWER_OPTIMIZER_BRACKET = Fraction(2195537685739679, 10**17)
UPPER_OPTIMIZER_BRACKET = Fraction(2195537685739680, 10**17)
SCALAR_L2_SHAPE = b48.SCALAR_L2_SHAPE
BASE_L2_NORMALIZED = b48.BASE_L2_NORMALIZED
Z_COEFFICIENT = b48.Z_COEFFICIENT
P2_Z_LIMIT = b48.P2_Z_LIMIT
WINDOW_ORDER: tuple[ConstraintName, ...] = (
    "moment",
    "stretching",
    "signal",
    "gamma",
    "p2",
)

BASE_POSITIVE: tuple[BaseMode, ...] = (
    ((-6591, -2197), b46.ALPHA),
    ((-6591, 2197), Fraction(1)),
    ((6929, 507), b46.EPSILON),
    ((6201, 3133), b46.EPSILON),
    ((4519, 5277), b46.EPSILON),
)
SIGNED_BASE: tuple[BaseMode, ...] = tuple(
    signed
    for mode, amplitude in BASE_POSITIVE
    for signed in ((mode, amplitude), ((-mode[0], -mode[1]), amplitude))
)


class OperatorWord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    shift: Shift
    coefficient: PositiveRational
    degree: NonnegativeInteger
    transport_count: NonnegativeInteger


type WordCollection = tuple[OperatorWord, ...]
type JetWords = tuple[WordCollection, ...]


class ExactOperatorStep(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["heat", "transport"]
    mode: Shift | None = None

    @model_validator(mode="after")
    def transport_owns_exactly_one_mode(self) -> Self:
        if (self.kind == "transport") != (self.mode is not None):
            raise ValueError("only a transport step carries a Fourier mode")
        return self


class ExactOperatorWord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    steps: tuple[ExactOperatorStep, ...]
    coefficient: Rational


type ExactWordCollection = tuple[ExactOperatorWord, ...]
type ExactJetWords = tuple[ExactWordCollection, ...]


class ScalarScaleInput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    lambda_scale: PositiveRational

    @model_validator(mode="after")
    def strictly_p2_eligible(self) -> Self:
        if Z_COEFFICIENT * self.lambda_scale**2 >= P2_Z_LIMIT:
            raise ValueError("scalar scale must satisfy the strict P2 z limit")
        return self


class FunctionalSequences(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: RationalSequence
    enstrophy: RationalSequence
    palinstrophy: RationalSequence
    stretching: RationalSequence
    flux: RationalSequence
    signal: RationalSequence
    gamma: RationalSequence
    p2_margin: RationalSequence = ()


class MajorantPolynomials(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: PolynomialSequence
    enstrophy: PolynomialSequence
    palinstrophy: PolynomialSequence
    stretching: PolynomialSequence
    flux: PolynomialSequence
    signal: PolynomialSequence
    gamma: PolynomialSequence


class GammaOptimizer(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    launch_positive: PositiveRational
    launch_negative: PositiveRational
    bound_linear: PositiveRational
    bound_quadratic: PositiveRational
    bound_cubic: PositiveRational

    def derivative_numerator(self, scale_squared: PositiveRational) -> Rational:
        return (
            self.launch_positive * self.bound_linear
            - 2 * self.launch_negative * self.bound_linear * scale_squared
            - (
                self.launch_positive * self.bound_cubic
                + self.launch_negative * self.bound_quadratic
            )
            * scale_squared**2
        )


class ScaleCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    scale: ScalarScaleInput
    z: PositiveRational
    moment_window: PositiveRational
    stretching_window: PositiveRational
    signal_window: PositiveRational
    gamma_window: PositiveRational
    p2_window: PositiveRational
    active_constraint: ConstraintName
    admissible_window: PositiveRational
    promoted_residence: PositiveRational
    parabolic_residence: PositiveRational
    improvement_factor: PositiveRational

    @model_validator(mode="after")
    def exact_window_and_promotion(self) -> Self:
        windows = (
            self.moment_window,
            self.stretching_window,
            self.signal_window,
            self.gamma_window,
            self.p2_window,
        )
        if self.admissible_window != min(windows):
            raise ValueError("admissible_window must be the exact minimum")
        if self.admissible_window != windows[WINDOW_ORDER.index(self.active_constraint)]:
            raise ValueError("active_constraint must attain the minimum")
        if self.promoted_residence > self.admissible_window:
            raise ValueError("promoted residence exceeds the exact certificate")
        if self.parabolic_residence != PARABOLIC_CUTOFF_FACTOR * self.promoted_residence:
            raise ValueError("parabolic residence must equal q^2 tau")
        if self.improvement_factor != self.parabolic_residence / B48_PARABOLIC_RESIDENCE:
            raise ValueError("improvement factor must compare against B48")
        return self


def _shift_weight(shift: Shift) -> Rational:
    return 1 + Fraction(abs(shift[0]) + abs(shift[1]), b46.DILATION)


def _add_shift(left: Shift, right: Shift) -> Shift:
    return left[0] + right[0], left[1] + right[1]


def _word(
    shift: Shift,
    coefficient: Rational,
    degree: NonnegativeInteger,
    transport_count: NonnegativeInteger,
) -> OperatorWord:
    return OperatorWord.model_validate(
        {
            "shift": shift,
            "coefficient": coefficient,
            "degree": degree,
            "transport_count": transport_count,
        }
    )


def _apply_heat(words: WordCollection, factor: Rational = Fraction(1)) -> WordCollection:
    return tuple(
        _word(
            word.shift,
            word.coefficient * factor * _shift_weight(word.shift) ** 2,
            word.degree + 2,
            word.transport_count,
        )
        for word in words
    )


def _apply_transport(words: WordCollection, factor: Rational = Fraction(1)) -> WordCollection:
    result: list[OperatorWord] = []
    for word in words:
        source_shift_weight = _shift_weight(word.shift)
        for mode, amplitude in SIGNED_BASE:
            result.append(
                _word(
                    _add_shift(word.shift, mode),
                    word.coefficient
                    * factor
                    * b46.STRENGTH
                    * amplitude
                    * Fraction(max(abs(mode[0]), abs(mode[1])), b46.DILATION)
                    * source_shift_weight,
                    word.degree + 1,
                    word.transport_count + 1,
                )
            )
    return tuple(result)


@cache
def _jet_words() -> JetWords:
    jets: list[WordCollection] = [(_word((0, 0), Fraction(1), 0, 0),)]
    for order in range(3):
        next_jet = list(_apply_heat(jets[order]))
        for base_order in range(order + 1):
            factor = Fraction(comb(order, base_order) * b47.BASE_DECAY_RATE**base_order)
            next_jet.extend(_apply_transport(jets[order - base_order], factor))
        jets.append(tuple(next_jet))
    return tuple(jets)


def _exact_step(kind: Literal["heat", "transport"], mode: Shift | None = None) -> ExactOperatorStep:
    return ExactOperatorStep.model_validate({"kind": kind, "mode": mode})


def _exact_word(
    steps: tuple[ExactOperatorStep, ...],
    coefficient: Rational,
) -> ExactOperatorWord:
    return ExactOperatorWord.model_validate({"steps": steps, "coefficient": coefficient})


@cache
def _exact_jet_words() -> ExactJetWords:
    jets: list[ExactWordCollection] = [(_exact_word((), Fraction(1)),)]
    for order in range(3):
        next_jet = [
            _exact_word((*word.steps, _exact_step("heat")), -word.coefficient)
            for word in jets[order]
        ]
        for base_order in range(order + 1):
            factor = Fraction(comb(order, base_order) * (-b47.BASE_DECAY_RATE) ** base_order)
            next_jet.extend(
                _exact_word(
                    (*word.steps, _exact_step("transport", mode)),
                    factor * word.coefficient,
                )
                for word in jets[order - base_order]
                for mode, _ in SIGNED_BASE
            )
        jets.append(tuple(next_jet))
    return tuple(jets)


def _paired_word_bound(
    left: WordCollection,
    right: WordCollection,
    moment_order: MomentOrder = 5,
) -> Rational:
    total = Fraction()
    for left_word in left:
        for right_word in right:
            if left_word.degree + right_word.degree > 2 * moment_order:
                raise ValueError("paired differential degree exceeds the available moment")
            gap = (
                left_word.shift[0] - right_word.shift[0],
                left_word.shift[1] - right_word.shift[1],
            )
            transferred_degree = max(
                left_word.degree - moment_order,
                right_word.degree - moment_order,
                0,
            )
            total += (
                left_word.coefficient
                * right_word.coefficient
                * _shift_weight(gap) ** transferred_degree
            )
    return total


def _multinomial(parts: tuple[DerivativeOrder, ...]) -> int:
    result = factorial(sum(parts))
    for part in parts:
        result //= factorial(part)
    return result


@cache
def _paired_functional_coefficients() -> FunctionalSequences:
    jets = _jet_words()
    energy: list[Rational] = []
    enstrophy: list[Rational] = []
    palinstrophy: list[Rational] = []
    stretching: list[Rational] = []
    flux: list[Rational] = []
    for order in range(4):
        energy.append(
            Fraction(1, 2)
            * sum(
                (
                    Fraction(comb(order, index))
                    * _paired_word_bound(jets[index], jets[order - index])
                    for index in range(order + 1)
                ),
                start=Fraction(),
            )
        )
        enstrophy.append(
            sum(
                (
                    Fraction(comb(order, index))
                    * _paired_word_bound(jets[index], _apply_heat(jets[order - index]))
                    for index in range(order + 1)
                ),
                start=Fraction(),
            )
        )
        palinstrophy.append(
            sum(
                (
                    Fraction(comb(order, index))
                    * _paired_word_bound(
                        _apply_heat(jets[index]),
                        _apply_heat(jets[order - index]),
                    )
                    for index in range(order + 1)
                ),
                start=Fraction(),
            )
        )
        stretching_total = Fraction()
        flux_total = Fraction()
        for left_order in range(order + 1):
            for base_order in range(order - left_order + 1):
                right_order = order - left_order - base_order
                factor = Fraction(
                    _multinomial((left_order, base_order, right_order))
                    * b47.BASE_DECAY_RATE**base_order
                )
                transported = _apply_transport(jets[right_order], factor)
                stretching_total += _paired_word_bound(
                    _apply_heat(jets[left_order]),
                    transported,
                )
                flux_total += _paired_word_bound(jets[left_order], transported)
        stretching.append(stretching_total)
        flux.append(flux_total)
    return FunctionalSequences(
        energy=tuple(energy),
        enstrophy=tuple(enstrophy),
        palinstrophy=tuple(palinstrophy),
        stretching=tuple(stretching),
        flux=tuple(flux),
        signal=(),
        gamma=(),
    )


INITIAL_WIENER_FIVE_PER_SCALE = Fraction(172 * 10**5 + 24 * 12**5)
UNIFORM_WIENER_FIVE_PER_SCALE = 2 * INITIAL_WIENER_FIVE_PER_SCALE


def _poly_add(left: Polynomial, right: Polynomial) -> Polynomial:
    size = max(len(left), len(right))
    return tuple(
        (left[index] if index < len(left) else Fraction())
        + (right[index] if index < len(right) else Fraction())
        for index in range(size)
    )


def _poly_scale(polynomial: Polynomial, factor: Rational) -> Polynomial:
    return tuple(factor * coefficient for coefficient in polynomial)


def _poly_product(left: Polynomial, right: Polynomial) -> Polynomial:
    result = [Fraction()] * (len(left) + len(right) - 1)
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            result[left_index + right_index] += left_value * right_value
    return tuple(result)


def _poly_value(polynomial: Polynomial, value: Rational) -> Rational:
    return sum(
        (coefficient * value**order for order, coefficient in enumerate(polynomial)),
        start=Fraction(),
    )


def _temporal_product(
    left: PolynomialSequence,
    right: PolynomialSequence,
    order: DerivativeOrder,
) -> Polynomial:
    result: Polynomial = (Fraction(),)
    for index in range(order + 1):
        result = _poly_add(
            result,
            _poly_scale(
                _poly_product(left[index], right[order - index]),
                Fraction(comb(order, index)),
            ),
        )
    return result


def _temporal_triple(
    first: PolynomialSequence,
    second: PolynomialSequence,
    third: PolynomialSequence,
    order: DerivativeOrder,
) -> Polynomial:
    result: Polynomial = (Fraction(),)
    for first_order in range(order + 1):
        for second_order in range(order - first_order + 1):
            third_order = order - first_order - second_order
            result = _poly_add(
                result,
                _poly_scale(
                    _poly_product(
                        _poly_product(first[first_order], second[second_order]),
                        third[third_order],
                    ),
                    Fraction(_multinomial((first_order, second_order, third_order))),
                ),
            )
    return result


@cache
def _majorant_polynomials() -> MajorantPolynomials:
    paired = _paired_functional_coefficients()
    scalar_cap_squared = UNIFORM_WIENER_FIVE_PER_SCALE**2
    energy: list[Polynomial] = []
    enstrophy: list[Polynomial] = []
    palinstrophy: list[Polynomial] = []
    stretching: list[Polynomial] = []
    flux: list[Polynomial] = []
    for order in range(4):
        base_decay = (2 * b47.BASE_DECAY_RATE) ** order
        energy.append(
            (
                b46.DILATION**2
                * Fraction(1, 2)
                * b46.STRENGTH**2
                * BASE_L2_NORMALIZED
                * base_decay,
                paired.energy[order] * scalar_cap_squared,
            )
        )
        enstrophy.append(
            (
                b46.DILATION**4
                * b47.BASE_DECAY_RATE
                * b46.STRENGTH**2
                * BASE_L2_NORMALIZED
                * base_decay,
                b46.DILATION**2 * paired.enstrophy[order] * scalar_cap_squared,
            )
        )
        palinstrophy.append(
            (
                b46.DILATION**6
                * b47.BASE_DECAY_RATE**2
                * b46.STRENGTH**2
                * BASE_L2_NORMALIZED
                * base_decay,
                b46.DILATION**4 * paired.palinstrophy[order] * scalar_cap_squared,
            )
        )
        stretching.append(
            (
                Fraction(),
                b46.DILATION**4 * paired.stretching[order] * scalar_cap_squared,
            )
        )
        flux.append(
            (
                Fraction(),
                b46.DILATION**2 * paired.flux[order] * scalar_cap_squared,
            )
        )
    energy_sequence = tuple(energy)
    enstrophy_sequence = tuple(enstrophy)
    palinstrophy_sequence = tuple(palinstrophy)
    stretching_sequence = tuple(stretching)
    flux_sequence = tuple(flux)
    signal = tuple(
        _poly_add(
            _poly_scale(
                _temporal_product(stretching_sequence, energy_sequence, order),
                Fraction(2),
            ),
            _temporal_product(flux_sequence, enstrophy_sequence, order),
        )
        for order in range(4)
    )
    gamma = tuple(
        _poly_add(
            _temporal_product(palinstrophy_sequence, signal, order),
            _temporal_triple(
                enstrophy_sequence,
                enstrophy_sequence,
                stretching_sequence,
                order,
            ),
        )
        for order in range(4)
    )
    return MajorantPolynomials(
        energy=energy_sequence,
        enstrophy=enstrophy_sequence,
        palinstrophy=palinstrophy_sequence,
        stretching=stretching_sequence,
        flux=flux_sequence,
        signal=signal,
        gamma=gamma,
    )


@cache
def _optimizer() -> GammaOptimizer:
    base_energy = b46.DILATION**2 * Fraction(1, 2) * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    base_enstrophy = b46.DILATION**4 * b47.BASE_DECAY_RATE * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    scalar_enstrophy = b46.DILATION**2 * 65 * SCALAR_L2_SHAPE
    scalar_palinstrophy = b46.DILATION**4 * 65**2 * SCALAR_L2_SHAPE
    stretching_coefficient = b46.STRETCHING_SECOND / (b46.DILATION**4 * b48.REFERENCE_SCALE**2)
    gamma_third = _majorant_polynomials().gamma[3]
    assert gamma_third[0] == 0
    return GammaOptimizer(
        launch_positive=stretching_coefficient
        * (2 * base_energy * scalar_palinstrophy - 2 * base_enstrophy * scalar_enstrophy),
        launch_negative=stretching_coefficient * scalar_enstrophy**2,
        bound_linear=gamma_third[1],
        bound_quadratic=gamma_third[2],
        bound_cubic=gamma_third[3],
    )


def _certificate(
    raw_scale: Rational,
    promoted_residence: Rational | None = None,
) -> ScaleCertificate:
    scale = ScalarScaleInput.model_validate({"lambda_scale": raw_scale})
    scale_squared = scale.lambda_scale**2
    polynomials = _majorant_polynomials()
    optimizer = _optimizer()
    base_energy = b46.DILATION**2 * Fraction(1, 2) * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    stretching_second = (
        b46.STRETCHING_SECOND * scale_squared / (b46.DILATION**4 * b48.REFERENCE_SCALE**2)
    )
    signal_second = 2 * base_energy * stretching_second
    gamma_second = scale_squared**2 * (
        optimizer.launch_positive - optimizer.launch_negative * scale_squared
    )
    moment_window = Fraction(
        1,
        4 * b46.STRENGTH**2 * b47._operator_constant(5) ** 2,
    )
    stretching_window = (
        3 * stretching_second / (2 * _poly_value(polynomials.stretching[3], scale_squared))
    )
    signal_window = 3 * signal_second / (2 * _poly_value(polynomials.signal[3], scale_squared))
    gamma_window = 3 * gamma_second / (2 * _poly_value(polynomials.gamma[3], scale_squared))
    enstrophy = (
        b46.DILATION**4 * b47.BASE_DECAY_RATE * b46.STRENGTH**2 * BASE_L2_NORMALIZED
        + b46.DILATION**2 * 65 * SCALAR_L2_SHAPE * scale_squared
    )
    palinstrophy = (
        b46.DILATION**6 * b47.BASE_DECAY_RATE**2 * b46.STRENGTH**2 * BASE_L2_NORMALIZED
        + b46.DILATION**4 * 65**2 * SCALAR_L2_SHAPE * scale_squared
    )
    p2_margin = PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * enstrophy - palinstrophy
    p2_derivative_bound = PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * _poly_value(
        polynomials.enstrophy[1], scale_squared
    ) + _poly_value(polynomials.palinstrophy[1], scale_squared)
    p2_window = p2_margin / (2 * p2_derivative_bound)
    windows: tuple[WindowEntry, ...] = (
        ("moment", moment_window),
        ("stretching", stretching_window),
        ("signal", signal_window),
        ("gamma", gamma_window),
        ("p2", p2_window),
    )
    active_constraint, admissible_window = min(
        enumerate(windows),
        key=lambda indexed: (indexed[1][1], indexed[0]),
    )[1]
    residence = admissible_window if promoted_residence is None else promoted_residence
    parabolic_residence = PARABOLIC_CUTOFF_FACTOR * residence
    return ScaleCertificate(
        scale=scale,
        z=Z_COEFFICIENT * scale_squared,
        moment_window=moment_window,
        stretching_window=stretching_window,
        signal_window=signal_window,
        gamma_window=gamma_window,
        p2_window=p2_window,
        active_constraint=active_constraint,
        admissible_window=admissible_window,
        promoted_residence=residence,
        parabolic_residence=parabolic_residence,
        improvement_factor=parabolic_residence / B48_PARABOLIC_RESIDENCE,
    )


def _scale_field(field: ExactField, factor: Rational) -> ExactField:
    return moving._scale(field, factor)


def _add_fields(*fields: ExactField) -> ExactField:
    return moving._add(*fields)


def _vertical(field: ExactField) -> ExactField:
    result: ExactField = {}
    for mode, coefficient in field.items():
        vertical = (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, coefficient[2])
        if vertical != exact.ZERO_VECTOR:
            result[mode] = vertical
    return result


def _normalized_heat(field: ExactField) -> ExactField:
    return _scale_field(moving._lambda(field), Fraction(1, b46.DILATION**2))


def _normalized_transport(field: ExactField) -> ExactField:
    base = _scale_field(b46._shape_base(), Fraction(b46.STRENGTH))
    transported = exact._linearized_nonlinear(base, field)
    return _vertical(_scale_field(transported, Fraction(1, b46.DILATION**2)))


def _normalized_transport_mode(mode: Shift, field: ExactField) -> ExactField:
    full_base = _scale_field(b46._shape_base(), Fraction(b46.STRENGTH))
    mode_3d = (mode[0], mode[1], 0)
    one_mode: ExactField = {mode_3d: full_base[mode_3d]}
    transported = exact._linearized_nonlinear(one_mode, field)
    return _vertical(_scale_field(transported, Fraction(1, b46.DILATION**2)))


def _apply_exact_word(word: ExactOperatorWord, initial: ExactField) -> ExactField:
    result = initial
    for step in word.steps:
        if step.kind == "heat":
            result = _normalized_heat(result)
        else:
            if step.mode is None:
                raise ValueError("transport step is missing its validated mode")
            result = _normalized_transport_mode(step.mode, result)
    return _scale_field(result, word.coefficient)


def _scalar_expanded_word_jets(scale: Rational) -> FieldSeries:
    initial = b46._scalar_field(scale)
    jets: list[ExactField] = []
    for words in _exact_jet_words():
        result: ExactField = {}
        for word in words:
            result = _add_fields(result, _apply_exact_word(word, initial))
        jets.append(result)
    return tuple(jets)


@cache
def _terminal_word_contributions(scale: Rational) -> tuple[Gaussian, ...]:
    initial = b46._scalar_field(scale)
    contributions: list[Gaussian] = []
    for word in _exact_jet_words()[3]:
        field = _apply_exact_word(word, initial)
        coefficient = field.get(b46.TERMINAL, exact.ZERO_VECTOR)[2]
        if coefficient != exact.ZERO_GAUSSIAN:
            contributions.append(coefficient)
    return tuple(contributions)


def _sum_gaussians(values: tuple[Gaussian, ...]) -> Gaussian:
    result = exact.ZERO_GAUSSIAN
    for value in values:
        result = exact._gaussian_add(result, value)
    return result


def _scalar_word_jets(scale: Rational) -> FieldSeries:
    jets: list[ExactField] = [b46._scalar_field(scale)]
    for order in range(3):
        next_jet = _scale_field(_normalized_heat(jets[order]), Fraction(-1))
        for base_order in range(order + 1):
            next_jet = _add_fields(
                next_jet,
                _scale_field(
                    _normalized_transport(jets[order - base_order]),
                    Fraction(comb(order, base_order) * (-b47.BASE_DECAY_RATE) ** base_order),
                ),
            )
        jets.append(next_jet)
    return tuple(jets)


def _full_normalized_jets(scale: Rational) -> FieldSeries:
    initial = _add_fields(
        _scale_field(b46._shape_base(), Fraction(b46.STRENGTH)),
        b46._scalar_field(scale),
    )
    first = b42._actual_first(initial)
    second = b42._actual_second(initial, first)
    third = _add_fields(
        exact._linearized_nonlinear(first, first),
        exact._linearized_nonlinear(initial, second),
        _scale_field(moving._lambda(second), Fraction(-1)),
    )
    physical = (initial, first, second, third)
    return tuple(
        _scale_field(field, Fraction(1, b46.DILATION ** (2 * order)))
        for order, field in enumerate(physical)
    )


def _series_product(left: RationalSequence, right: RationalSequence) -> RationalSequence:
    return tuple(
        sum(
            (left[index] * right[order - index] for index in range(order + 1)),
            start=Fraction(),
        )
        for order in range(4)
    )


@cache
def _actual_functional_derivatives(scale: Rational) -> FunctionalSequences:
    derivatives = _full_normalized_jets(scale)
    fields = tuple(
        _scale_field(field, Fraction(1, factorial(order)))
        for order, field in enumerate(derivatives)
    )
    nonlinear: FieldSeries = (
        exact._nonlinear(fields[0]),
        exact._linearized_nonlinear(fields[0], fields[1]),
        _add_fields(
            exact._nonlinear(fields[1]),
            exact._linearized_nonlinear(fields[0], fields[2]),
        ),
        _add_fields(
            exact._linearized_nonlinear(fields[1], fields[2]),
            exact._linearized_nonlinear(fields[0], fields[3]),
        ),
    )
    low = tuple(b37._sharp_low(field, b46.CUTOFF) for field in fields)
    energy = tuple(
        Fraction(1, 2)
        * sum(
            (jet._l2_inner(low[index], low[order - index]) for index in range(order + 1)),
            start=Fraction(),
        )
        for order in range(4)
    )
    enstrophy = tuple(
        sum(
            (moving._inner(fields[index], fields[order - index]) for index in range(order + 1)),
            start=Fraction(),
        )
        for order in range(4)
    )
    palinstrophy = tuple(
        sum(
            (
                moving._inner(fields[index], moving._lambda(fields[order - index]))
                for index in range(order + 1)
            ),
            start=Fraction(),
        )
        for order in range(4)
    )
    stretching = tuple(
        sum(
            (moving._inner(fields[index], nonlinear[order - index]) for index in range(order + 1)),
            start=Fraction(),
        )
        for order in range(4)
    )
    flux = tuple(
        sum(
            (
                jet._l2_inner(
                    low[index],
                    b37._sharp_low(nonlinear[order - index], b46.CUTOFF),
                )
                for index in range(order + 1)
            ),
            start=Fraction(),
        )
        for order in range(4)
    )
    signal = tuple(
        2 * _series_product(stretching, energy)[order] - _series_product(flux, enstrophy)[order]
        for order in range(4)
    )
    gamma = tuple(
        _series_product(palinstrophy, signal)[order]
        - _series_product(_series_product(enstrophy, enstrophy), stretching)[order]
        for order in range(4)
    )
    p2_margin = tuple(
        PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * enstrophy[order] - palinstrophy[order]
        for order in range(4)
    )
    return FunctionalSequences(
        energy=tuple(factorial(order) * value for order, value in enumerate(energy)),
        enstrophy=tuple(factorial(order) * value for order, value in enumerate(enstrophy)),
        palinstrophy=tuple(factorial(order) * value for order, value in enumerate(palinstrophy)),
        stretching=tuple(factorial(order) * value for order, value in enumerate(stretching)),
        flux=tuple(factorial(order) * value for order, value in enumerate(flux)),
        signal=tuple(factorial(order) * value for order, value in enumerate(signal)),
        gamma=tuple(factorial(order) * value for order, value in enumerate(gamma)),
        p2_margin=tuple(factorial(order) * value for order, value in enumerate(p2_margin)),
    )


def test_signed_base_and_word_ledger_are_exact() -> None:
    expected_signed_modes = {
        (-6929, -507),
        (-6591, -2197),
        (-6591, 2197),
        (-6201, -3133),
        (-4519, -5277),
        (4519, 5277),
        (6201, 3133),
        (6591, -2197),
        (6591, 2197),
        (6929, 507),
    }
    assert {mode for mode, _ in SIGNED_BASE} == expected_signed_modes
    jets = _jet_words()
    assert tuple(len(jet_words) for jet_words in jets) == (1, 11, 131, 1561)
    assert tuple(len(jet_words) for jet_words in _exact_jet_words()) == (1, 11, 131, 1561)
    assert tuple({word.degree for word in jet_words} for jet_words in jets) == (
        {0},
        {1, 2},
        {1, 2, 3, 4},
        {1, 2, 3, 4, 5, 6},
    )
    reachable: list[set[Shift]] = [{(0, 0)}]
    for _ in range(3):
        reachable.append(
            {_add_shift(source, mode) for source in reachable[-1] for mode, _ in SIGNED_BASE}
        )
    for jet_words in jets:
        shifts = {word.shift for word in jet_words}
        assert {(-shift[0], -shift[1]) for shift in shifts} == shifts
        for word in jet_words:
            assert word.transport_count <= 3
            assert word.shift in reachable[word.transport_count]
    for majorant_jet, exact_jet in zip(jets, _exact_jet_words(), strict=True):
        for majorant_word, exact_word in zip(majorant_jet, exact_jet, strict=True):
            exact_shift = (0, 0)
            exact_degree = 0
            exact_transport_count = 0
            for step in exact_word.steps:
                if step.kind == "heat":
                    exact_degree += 2
                else:
                    assert step.mode is not None
                    exact_shift = _add_shift(exact_shift, step.mode)
                    exact_degree += 1
                    exact_transport_count += 1
            assert majorant_word.shift == exact_shift
            assert majorant_word.degree == exact_degree
            assert majorant_word.transport_count == exact_transport_count


@pytest.mark.parametrize("scale", (b48.REFERENCE_SCALE, CANDIDATE_SCALE))
def test_generated_scalar_words_match_full_vector_navier_stokes_jets(scale: Rational) -> None:
    expanded_word_jets = _scalar_expanded_word_jets(scale)
    word_jets = _scalar_word_jets(scale)
    actual_jets = _full_normalized_jets(scale)
    assert expanded_word_jets == word_jets
    assert tuple(_vertical(field) for field in actual_jets) == word_jets


def test_exactly_six_third_order_words_create_the_terminal() -> None:
    jets = _scalar_expanded_word_jets(CANDIDATE_SCALE)
    for order in range(3):
        assert jets[order].get(b46.TERMINAL, exact.ZERO_VECTOR) == exact.ZERO_VECTOR
    expected = b46._scaled_gaussian(
        b46.TERMINAL_THIRD_JET,
        CANDIDATE_SCALE / (b48.REFERENCE_SCALE * b46.DILATION**6),
    )
    terminal_third = jets[3][b46.TERMINAL][2]
    assert terminal_third == expected != exact.ZERO_GAUSSIAN
    contributions = _terminal_word_contributions(CANDIDATE_SCALE)
    assert len(contributions) == 6
    assert _sum_gaussians(contributions) == terminal_third


def test_wiener_five_growth_and_pair_constants_are_exact() -> None:
    assert INITIAL_WIENER_FIVE_PER_SCALE == 23171968
    assert UNIFORM_WIENER_FIVE_PER_SCALE == 46343936
    assert b47._operator_constant(5) == Fraction(
        3478251570000666067523451972047100,
        92711730937442656803838901437,
    )
    paired = _paired_functional_coefficients()
    assert paired.energy[0] == Fraction(1, 2)
    assert paired.enstrophy[0] == 1
    assert paired.palinstrophy[0] == 1
    assert paired.stretching[0] == Fraction(2914123758954015132, 3979371285238477)
    assert paired.flux[0] == paired.stretching[0]


@pytest.mark.parametrize("scale", (b48.REFERENCE_SCALE, CANDIDATE_SCALE))
def test_all_exact_functional_derivatives_are_bounded(scale: Rational) -> None:
    actual = _actual_functional_derivatives(scale)
    bounds = _majorant_polynomials()
    scale_squared = scale**2
    primary_pairs = (
        (actual.energy, bounds.energy),
        (actual.enstrophy, bounds.enstrophy),
        (actual.palinstrophy, bounds.palinstrophy),
        (actual.stretching, bounds.stretching),
        (actual.flux, bounds.flux),
    )
    for actual_sequence, bound_sequence in primary_pairs:
        for order in range(4):
            assert abs(actual_sequence[order]) <= _poly_value(
                bound_sequence[order],
                scale_squared,
            )
    chart_pairs = (
        (actual.stretching, bounds.stretching),
        (actual.signal, bounds.signal),
        (actual.gamma, bounds.gamma),
    )
    for actual_sequence, bound_sequence in chart_pairs:
        for order in range(4):
            assert abs(actual_sequence[order]) <= _poly_value(
                bound_sequence[order],
                scale_squared,
            )
    p2_first_bound = PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * _poly_value(
        bounds.enstrophy[1], scale_squared
    ) + _poly_value(bounds.palinstrophy[1], scale_squared)
    assert actual.p2_margin[0] > 0
    assert abs(actual.p2_margin[1]) <= p2_first_bound


def test_wiener_four_cannot_close_the_statewise_pairwise_architecture() -> None:
    def normalized_heat_palinstrophy_third(mode_size: PositiveModeSize) -> Rational:
        weight = Fraction(1 + mode_size)
        heat_eigenvalue = Fraction(mode_size**2)
        coefficient = weight**-4
        return 16 * heat_eigenvalue**5 * coefficient**2

    assert normalized_heat_palinstrophy_third(100) > 50 * normalized_heat_palinstrophy_third(10)


def test_optimizer_and_candidate_certificate_are_exact() -> None:
    optimizer = _optimizer()
    assert optimizer.derivative_numerator(LOWER_OPTIMIZER_BRACKET**2) > 0
    assert optimizer.derivative_numerator(UPPER_OPTIMIZER_BRACKET**2) < 0
    candidate = _certificate(CANDIDATE_SCALE, PROMOTED_RESIDENCE)
    assert candidate.scale.lambda_scale == CANDIDATE_SCALE
    assert candidate.z < P2_Z_LIMIT
    assert candidate.active_constraint == "gamma"
    assert candidate.admissible_window == candidate.gamma_window
    assert candidate.gamma_window > PROMOTED_RESIDENCE
    assert float(candidate.moment_window) == pytest.approx(4.7733990015541055e-14)
    assert float(candidate.stretching_window) == pytest.approx(3.2140496302627865e-20)
    assert float(candidate.signal_window) == pytest.approx(5.24789819906334e-21)
    assert float(candidate.gamma_window) == pytest.approx(2.422024725475738e-31)
    assert float(candidate.p2_window) == pytest.approx(6.011721236689021e-5)
    assert candidate.promoted_residence == PROMOTED_RESIDENCE
    assert candidate.parabolic_residence == Fraction(121, 3125 * 10**28)
    assert candidate.improvement_factor == IMPROVEMENT_FACTOR


def test_full_minimum_optimizer_is_gamma_limited() -> None:
    lower = _certificate(LOWER_OPTIMIZER_BRACKET)
    upper = _certificate(UPPER_OPTIMIZER_BRACKET)
    polynomials = _majorant_polynomials()
    optimizer = _optimizer()
    lower_squared = LOWER_OPTIMIZER_BRACKET**2
    upper_squared = UPPER_OPTIMIZER_BRACKET**2
    assert optimizer.launch_positive - 2 * optimizer.launch_negative * upper_squared > 0
    gamma_bracket_upper = (
        Fraction(3, 2)
        * upper_squared
        * (optimizer.launch_positive - optimizer.launch_negative * upper_squared)
        / (
            optimizer.bound_linear
            + optimizer.bound_quadratic * lower_squared
            + optimizer.bound_cubic * lower_squared**2
        )
    )
    assert gamma_bracket_upper < Fraction(1, 10**30)
    assert polynomials.stretching[3][0] == 0 < polynomials.stretching[3][1]
    assert polynomials.signal[3][0] == 0
    assert polynomials.signal[3][1] > 0
    assert polynomials.signal[3][2] > 0
    assert lower.moment_window == upper.moment_window
    assert lower.stretching_window == upper.stretching_window
    assert lower.signal_window > upper.signal_window

    exact_enstrophy_zero = (
        b46.DILATION**4 * b47.BASE_DECAY_RATE * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    )
    exact_enstrophy_one = b46.DILATION**2 * 65 * SCALAR_L2_SHAPE
    exact_palinstrophy_zero = (
        b46.DILATION**6 * b47.BASE_DECAY_RATE**2 * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    )
    exact_palinstrophy_one = b46.DILATION**4 * 65**2 * SCALAR_L2_SHAPE
    margin_zero = (
        PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * exact_enstrophy_zero - exact_palinstrophy_zero
    )
    margin_one = (
        PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * exact_enstrophy_one - exact_palinstrophy_one
    )
    derivative_zero, derivative_one = _poly_add(
        _poly_scale(
            polynomials.enstrophy[1],
            Fraction(PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2),
        ),
        polynomials.palinstrophy[1],
    )
    assert margin_zero > 0 > margin_one
    assert derivative_zero > 0 and derivative_one > 0
    assert margin_one * derivative_zero - margin_zero * derivative_one < 0
    assert lower.p2_window > upper.p2_window

    for certificate in (lower, upper):
        assert certificate.active_constraint == "gamma"
        assert certificate.gamma_window < Fraction(1, 10**30)
    assert upper.moment_window > Fraction(1, 10**20)
    assert upper.stretching_window > Fraction(1, 10**20)
    assert upper.signal_window > Fraction(1, 10**21)
    assert upper.p2_window > Fraction(1, 10**6)


def test_general_scalar_boundary_validates_domain_and_exact_minimum() -> None:
    for scale in (Fraction(1, 10**20), b48.REFERENCE_SCALE, CANDIDATE_SCALE, b48.NEAR_P2_SCALE):
        certificate = _certificate(scale)
        windows = (
            certificate.moment_window,
            certificate.stretching_window,
            certificate.signal_window,
            certificate.gamma_window,
            certificate.p2_window,
        )
        assert certificate.admissible_window == min(windows)
        assert certificate.promoted_residence == certificate.admissible_window
    for invalid in (Fraction(), Fraction(-1), Fraction(2000)):
        with pytest.raises(ValidationError):
            ScalarScaleInput.model_validate({"lambda_scale": invalid})
    assert INITIAL_WIENER_FIVE_PER_SCALE * abs(-CANDIDATE_SCALE) == (
        INITIAL_WIENER_FIVE_PER_SCALE * CANDIDATE_SCALE
    )


def test_proof_records_scope_and_truth_boundaries() -> None:
    proof = PROOF_PATH.read_text(encoding="utf-8")
    required = (
        "finite-shift word",
        "Fourier--Galerkin",
        "Fatou",
        "W_5",
        "statewise pairwise architecture",
        "lambda=11/500",
        "121/(5*10^32)",
        "3.872*10^(-30)",
        "242000000000000000/9",
        "no centered-P1 theorem",
        "no continuation criterion",
        "does not solve the Clay problem",
    )
    for phrase in required:
        assert phrase in proof
