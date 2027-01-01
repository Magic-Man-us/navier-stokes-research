from __future__ import annotations

from fractions import Fraction
from functools import cache
from itertools import pairwise
from math import comb, factorial
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_balanced_multiseed_second_jet_obstruction as b42
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type DerivativeOrder = Annotated[int, Field(ge=0, le=8)]
type PositiveMultiplicity = Annotated[int, Field(ge=1)]
type RationalSequence = tuple[Rational, ...]
type ConstraintName = Literal["moment", "stretching", "signal", "gamma", "p2"]
type ExactField = exact.ExactField
type FieldSeries = tuple[ExactField, ...]

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b46-wiener-residence-majorant.md"
BASE_DECAY_RATE = 10
PARABOLIC_CUTOFF_FACTOR = 16


class LaunchJets(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    stretching_second: Rational
    stretching_third: Rational
    signal_second: Rational
    signal_third: Rational
    gamma_second: Rational
    gamma_third: Rational


class MajorantBounds(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: RationalSequence
    enstrophy: RationalSequence
    palinstrophy: RationalSequence
    stretching: RationalSequence
    flux: RationalSequence
    signal: RationalSequence
    gamma: RationalSequence


class ResidenceCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    moment_window: Rational
    stretching_window: Rational
    signal_window: Rational
    gamma_window: Rational
    p2_window: Rational
    admissible_window: Rational
    residence: Rational
    parabolic_residence: Rational
    active_constraint: ConstraintName

    @model_validator(mode="after")
    def exact_minimum(self) -> Self:
        windows = {
            "moment": self.moment_window,
            "stretching": self.stretching_window,
            "signal": self.signal_window,
            "gamma": self.gamma_window,
            "p2": self.p2_window,
        }
        if self.admissible_window != min(windows.values()):
            raise ValueError("admissible_window must be the exact minimum window")
        if self.admissible_window != windows[self.active_constraint]:
            raise ValueError("active_constraint must attain the admissible window")
        if not 0 < self.residence <= self.admissible_window:
            raise ValueError("residence must be a positive rational subwindow")
        if self.parabolic_residence != PARABOLIC_CUTOFF_FACTOR * self.residence:
            raise ValueError("parabolic residence must equal q^2 tau")
        return self


def _operator_constant(order: DerivativeOrder) -> Rational:
    epsilon = b46.EPSILON
    terms = (
        3 * b46.ALPHA * 5**order,
        Fraction(3) * 5**order,
        Fraction(41, 13) * epsilon * Fraction(57, 13) ** order,
        Fraction(477, 169) * epsilon * Fraction(887, 169) ** order,
        Fraction(5277, 2197) * epsilon * Fraction(11993, 2197) ** order,
    )
    return 2 * sum(terms, start=Fraction())


OPERATOR_CONSTANTS = tuple(_operator_constant(order) for order in range(9))
INITIAL_WIENER_EIGHT = Fraction(43 * 10**8 + 6 * 12**8, 25)
UNIFORM_WIENER_EIGHT = 2 * INITIAL_WIENER_EIGHT


def _jet_multiplier(jet_order: DerivativeOrder, weight_order: DerivativeOrder) -> Rational:
    coefficient = b46.STRENGTH * OPERATOR_CONSTANTS[weight_order]
    if jet_order == 0:
        return Fraction(1)
    if jet_order == 1:
        return 1 + coefficient
    if jet_order == 2:
        return (1 + coefficient) * _jet_multiplier(
            1, weight_order + 2
        ) + BASE_DECAY_RATE * coefficient
    if jet_order == 3:
        return (
            (1 + coefficient) * _jet_multiplier(2, weight_order + 2)
            + 2 * BASE_DECAY_RATE * coefficient * _jet_multiplier(1, weight_order + 1)
            + BASE_DECAY_RATE**2 * coefficient
        )
    raise ValueError("only the first three time derivatives are required")


def _scalar_jet_bound(jet_order: DerivativeOrder, weight_order: DerivativeOrder) -> Rational:
    if weight_order + 2 * jet_order > 8:
        raise ValueError("the W_8 majorant does not cover this derivative")
    return _jet_multiplier(jet_order, weight_order) * UNIFORM_WIENER_EIGHT


def _multinomial(parts: tuple[DerivativeOrder, ...]) -> PositiveMultiplicity:
    result = factorial(sum(parts))
    for part in parts:
        result //= factorial(part)
    return result


def _product_derivative(
    left: RationalSequence,
    right: RationalSequence,
    order: DerivativeOrder,
) -> Rational:
    return sum(
        (
            Fraction(comb(order, index)) * left[index] * right[order - index]
            for index in range(order + 1)
        ),
        start=Fraction(),
    )


def _triple_derivative(
    first: RationalSequence,
    second: RationalSequence,
    third: RationalSequence,
    order: DerivativeOrder,
) -> Rational:
    total = Fraction()
    for first_order in range(order + 1):
        for second_order in range(order - first_order + 1):
            third_order = order - first_order - second_order
            total += (
                _multinomial((first_order, second_order, third_order))
                * first[first_order]
                * second[second_order]
                * third[third_order]
            )
    return total


def _scalar_energy_bound(order: DerivativeOrder) -> Rational:
    return Fraction(1, 2) * sum(
        (
            Fraction(comb(order, index))
            * _scalar_jet_bound(index, 0)
            * _scalar_jet_bound(order - index, 0)
            for index in range(order + 1)
        ),
        start=Fraction(),
    )


def _scalar_enstrophy_bound(order: DerivativeOrder) -> Rational:
    return sum(
        (
            Fraction(comb(order, index))
            * _scalar_jet_bound(index, 0)
            * _scalar_jet_bound(order - index, 2)
            for index in range(order + 1)
        ),
        start=Fraction(),
    )


def _scalar_palinstrophy_bound(order: DerivativeOrder) -> Rational:
    return sum(
        (
            Fraction(comb(order, index))
            * _scalar_jet_bound(index, 2)
            * _scalar_jet_bound(order - index, 2)
            for index in range(order + 1)
        ),
        start=Fraction(),
    )


def _scalar_transport_bound(order: DerivativeOrder, left_weight: DerivativeOrder) -> Rational:
    total = Fraction()
    for left_order in range(order + 1):
        for base_order in range(order - left_order + 1):
            right_order = order - left_order - base_order
            total += (
                _multinomial((left_order, base_order, right_order))
                * _scalar_jet_bound(left_order, left_weight)
                * BASE_DECAY_RATE**base_order
                * b46.STRENGTH
                * OPERATOR_CONSTANTS[0]
                * _scalar_jet_bound(right_order, 1)
            )
    return total


def _base_l2_squared() -> Rational:
    return 2 * (10 * b46.ALPHA**2 + 10 + 3 * 10 * b46.EPSILON**2)


@cache
def _majorant_bounds() -> MajorantBounds:
    dilation = b46.DILATION
    base_l2 = _base_l2_squared()
    energy: list[Rational] = []
    enstrophy: list[Rational] = []
    palinstrophy: list[Rational] = []
    stretching: list[Rational] = []
    flux: list[Rational] = []
    for order in range(4):
        base_decay = (2 * BASE_DECAY_RATE) ** order
        energy.append(
            dilation**2 * Fraction(1, 2) * b46.STRENGTH**2 * base_l2 * base_decay
            + _scalar_energy_bound(order)
        )
        enstrophy.append(
            dilation**4 * BASE_DECAY_RATE * b46.STRENGTH**2 * base_l2 * base_decay
            + dilation**2 * _scalar_enstrophy_bound(order)
        )
        palinstrophy.append(
            dilation**6 * BASE_DECAY_RATE**2 * b46.STRENGTH**2 * base_l2 * base_decay
            + dilation**4 * _scalar_palinstrophy_bound(order)
        )
        stretching.append(dilation**4 * _scalar_transport_bound(order, 2))
        flux.append(dilation**2 * _scalar_transport_bound(order, 0))

    signal = tuple(
        2 * _product_derivative(tuple(stretching), tuple(energy), order)
        + _product_derivative(tuple(flux), tuple(enstrophy), order)
        for order in range(4)
    )
    gamma = tuple(
        _product_derivative(tuple(palinstrophy), signal, order)
        + _triple_derivative(
            tuple(enstrophy),
            tuple(enstrophy),
            tuple(stretching),
            order,
        )
        for order in range(4)
    )
    return MajorantBounds(
        energy=tuple(energy),
        enstrophy=tuple(enstrophy),
        palinstrophy=tuple(palinstrophy),
        stretching=tuple(stretching),
        flux=tuple(flux),
        signal=signal,
        gamma=gamma,
    )


@cache
def _launch_jets() -> LaunchJets:
    stretching_second = b46.STRETCHING_SECOND / b46.DILATION**4
    signal_second = b46.ENSTROPHY * b46.BRACKET_SECOND / b46.DILATION**4
    gamma_second = (
        b46.PALINSTROPHY * b46.ENSTROPHY * b46.BRACKET_SECOND
        - b46.ENSTROPHY**2 * b46.STRETCHING_SECOND
    ) / b46.DILATION**4
    actual = _actual_launch_jets()
    return LaunchJets(
        stretching_second=stretching_second,
        stretching_third=actual.stretching_third / b46.DILATION**6,
        signal_second=signal_second,
        signal_third=actual.signal_third / b46.DILATION**6,
        gamma_second=gamma_second,
        gamma_third=actual.gamma_third / b46.DILATION**6,
    )


@cache
def _residence_certificate() -> ResidenceCertificate:
    bounds = _majorant_bounds()
    launch = _launch_jets()
    moment_window = Fraction(
        1,
        4 * b46.STRENGTH**2 * OPERATOR_CONSTANTS[8] ** 2,
    )
    stretching_window = 3 * launch.stretching_second / (2 * bounds.stretching[3])
    signal_window = 3 * launch.signal_second / (2 * bounds.signal[3])
    gamma_window = 3 * launch.gamma_second / (2 * bounds.gamma[3])
    p2_margin = b46.ENSTROPHY * b46.P2_MARGIN
    p2_derivative_bound = (
        PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * bounds.enstrophy[1] + bounds.palinstrophy[1]
    )
    p2_window = p2_margin / (2 * p2_derivative_bound)
    admissible_window = min(
        moment_window,
        stretching_window,
        signal_window,
        gamma_window,
        p2_window,
    )
    residence = Fraction(1, 10**52)
    return ResidenceCertificate(
        moment_window=moment_window,
        stretching_window=stretching_window,
        signal_window=signal_window,
        gamma_window=gamma_window,
        p2_window=p2_window,
        admissible_window=admissible_window,
        residence=residence,
        parabolic_residence=PARABOLIC_CUTOFF_FACTOR * residence,
        active_constraint="gamma",
    )


def _add(*fields: ExactField) -> ExactField:
    result: ExactField = {}
    for field in fields:
        result = moving._add(result, field)
    return result


def _scale(field: ExactField, factor: Rational) -> ExactField:
    return moving._scale(field, factor)


def _series_product(left: RationalSequence, right: RationalSequence) -> RationalSequence:
    return tuple(
        sum(
            (left[index] * right[order - index] for index in range(order + 1)),
            start=Fraction(),
        )
        for order in range(4)
    )


@cache
def _actual_launch_jets() -> LaunchJets:
    initial = _add(
        _scale(b46._shape_base(), Fraction(b46.STRENGTH)),
        b46._scalar_field(b46.SCALAR_SCALE),
    )
    first = b42._actual_first(initial)
    second = b42._actual_second(initial, first)
    third = _add(
        exact._linearized_nonlinear(first, first),
        exact._linearized_nonlinear(initial, second),
        _scale(moving._lambda(second), Fraction(-1)),
    )
    fields: FieldSeries = (
        initial,
        first,
        _scale(second, Fraction(1, 2)),
        _scale(third, Fraction(1, 6)),
    )
    nonlinear: FieldSeries = (
        exact._nonlinear(fields[0]),
        exact._linearized_nonlinear(fields[0], fields[1]),
        _add(
            exact._nonlinear(fields[1]),
            exact._linearized_nonlinear(fields[0], fields[2]),
        ),
        _add(
            exact._linearized_nonlinear(fields[1], fields[2]),
            exact._linearized_nonlinear(fields[0], fields[3]),
        ),
    )
    stretching = tuple(
        sum(
            (moving._inner(fields[index], nonlinear[order - index]) for index in range(order + 1)),
            start=Fraction(),
        )
        for order in range(4)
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
                moving._inner(
                    fields[index],
                    moving._lambda(fields[order - index]),
                )
                for index in range(order + 1)
            ),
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
    return LaunchJets(
        stretching_second=2 * stretching[2],
        stretching_third=6 * stretching[3],
        signal_second=2 * signal[2],
        signal_third=6 * signal[3],
        gamma_second=2 * gamma[2],
        gamma_third=6 * gamma[3],
    )


def test_wiener_growth_constant_is_exact_and_uniform() -> None:
    assert all(left < right for left, right in pairwise(OPERATOR_CONSTANTS))
    assert OPERATOR_CONSTANTS[8] == Fraction(
        4610905229871564200813590345629610014194118300,
        983161492595855356299763814281675299001,
    )
    assert INITIAL_WIENER_EIGHT == Fraction(6879890176, 25)
    certificate = _residence_certificate()
    exponent = b46.STRENGTH**2 * OPERATOR_CONSTANTS[8] ** 2 * certificate.moment_window / 2
    assert exponent == Fraction(1, 8)
    assert Fraction(1, 1) / (1 - exponent) == Fraction(8, 7) < 2


def test_majorant_dominates_exact_actual_launch_jets() -> None:
    actual = _actual_launch_jets()
    bounds = _majorant_bounds()
    assert actual.stretching_second == b46.STRETCHING_SECOND
    assert actual.signal_second == b46.ENSTROPHY * b46.BRACKET_SECOND
    assert actual.gamma_second == (
        b46.PALINSTROPHY * b46.ENSTROPHY * b46.BRACKET_SECOND
        - b46.ENSTROPHY**2 * b46.STRETCHING_SECOND
    )
    assert abs(actual.stretching_third) / b46.DILATION**6 < bounds.stretching[3]
    assert abs(actual.signal_third) / b46.DILATION**6 < bounds.signal[3]
    assert abs(actual.gamma_third) / b46.DILATION**6 < bounds.gamma[3]


def test_exact_residence_is_gamma_limited_and_closes_all_signs() -> None:
    certificate = _residence_certificate()
    bounds = _majorant_bounds()
    launch = _launch_jets()
    assert certificate.active_constraint == "gamma"
    assert certificate.admissible_window == certificate.gamma_window
    assert float(certificate.admissible_window) == pytest.approx(8.836845724235e-52)
    assert certificate.residence == Fraction(1, 10**52)
    assert certificate.parabolic_residence == 16 * certificate.residence
    assert float(certificate.parabolic_residence) == pytest.approx(1.6e-51)
    assert 2 * bounds.stretching[3] * certificate.residence <= 3 * launch.stretching_second
    assert 2 * bounds.signal[3] * certificate.residence <= 3 * launch.signal_second
    assert 2 * bounds.gamma[3] * certificate.residence <= 3 * launch.gamma_second
    p2_margin = b46.ENSTROPHY * b46.P2_MARGIN
    p2_derivative_bound = (
        PARABOLIC_CUTOFF_FACTOR * b46.DILATION**2 * bounds.enstrophy[1] + bounds.palinstrophy[1]
    )
    assert p2_derivative_bound * certificate.residence <= p2_margin / 2


def test_fixed_packet_physical_and_parabolic_residence_are_exact() -> None:
    certificate = _residence_certificate()
    physical_residence = certificate.residence / b46.DILATION**2
    assert b46.CUTOFF**2 * physical_residence == certificate.parabolic_residence


def test_proof_states_the_infinite_support_and_truth_boundaries() -> None:
    proof = PROOF_PATH.read_text(encoding="utf-8")
    required = (
        "Fourier--Galerkin",
        "Fatou",
        "full scalar Wiener norm",
        "H_gamma=P G-X^2T",
        "q^2 tau",
        "fixed B46 orbit",
        "no centered-P1 theorem",
        "no parabolic Morrey theorem",
        "no continuation criterion",
        "does not solve the Clay problem",
    )
    for phrase in required:
        assert phrase in proof
