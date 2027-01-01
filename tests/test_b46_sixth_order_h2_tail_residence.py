from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from functools import cache
from math import comb, factorial
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_b46_paired_wiener_five_residence as b49
import test_b46_scalar_scale_residence_optimization as b48
import test_b46_time_weighted_wiener_four_residence as b50
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type ExactField = exact.ExactField
type FieldSeries = tuple[ExactField, ...]
type ScalarSeries = tuple[Rational, ...]
type Interval = tuple[Rational, Rational]
type ConstraintName = Literal["T", "G", "H", "P2"]
type Pairing = Callable[[ExactField, ExactField], Rational]

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b46-sixth-order-h2-tail-residence.md"
SCALE = Fraction(20)
ORDER = 6
SLAB_COUNT = 512
PROMOTED_RESIDENCE = Fraction(1, 1_250_000_000)
PARABOLIC_RESIDENCE = Fraction(1, 78_125_000)
IMPROVEMENT_OVER_B50 = Fraction(8 * 10**17)
SUPPORT_COUNTS = (10, 102, 522, 1820, 4944, 11300, 22808)


class FunctionalPolynomials(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy_scalar: ScalarSeries
    enstrophy_scalar: ScalarSeries
    palinstrophy_scalar: ScalarSeries
    stretching_scalar: ScalarSeries
    flux_scalar: ScalarSeries
    energy_base: PositiveRational
    enstrophy_base: PositiveRational
    palinstrophy_base: PositiveRational


class FullFunctionalPolynomials(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: ScalarSeries
    enstrophy: ScalarSeries
    palinstrophy: ScalarSeries
    stretching: ScalarSeries
    flux: ScalarSeries
    signal: ScalarSeries
    gamma: ScalarSeries
    p2: ScalarSeries


class SlabCenterValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: Interval
    enstrophy: Interval
    palinstrophy: Interval
    stretching_quotient: Interval
    flux_quotient: Interval
    signal_quotient: Interval
    gamma_quotient: Interval
    p2: Interval


class DiagnosticErrorInputs(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    upper_time: PositiveRational
    error_coefficient: PositiveRational
    center_cap: PositiveRational
    transport_constant: PositiveRational
    commutator_constant: PositiveRational


class ResidualComponents(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    residence: PositiveRational
    polynomial: PositiveRational
    transport_cap: PositiveRational
    exponential_tail: PositiveRational
    total: PositiveRational

    @model_validator(mode="after")
    def exact_residual_sum(self) -> Self:
        expected_tail = (
            Fraction(10 ** (ORDER + 1), factorial(ORDER + 1)) * self.residence * self.transport_cap
        )
        if self.exponential_tail != expected_tail:
            raise ValueError("exponential residual tail has the wrong exact coefficient")
        if self.total != self.polynomial + self.exponential_tail:
            raise ValueError("residual total must retain both exact components")
        return self


class DiagnosticErrors(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy_over_s2: PositiveRational
    enstrophy_over_s2: PositiveRational
    palinstrophy_over_s2: PositiveRational
    stretching_over_s2: PositiveRational
    flux_over_s2: PositiveRational
    signal_terms: tuple[
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
    ]
    signal_over_s2: PositiveRational
    gamma_terms: tuple[
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
    ]
    gamma_over_s2: PositiveRational
    p2_terms: tuple[PositiveRational, PositiveRational]
    p2: PositiveRational

    @model_validator(mode="after")
    def exact_term_sums(self) -> Self:
        if self.signal_over_s2 != sum(self.signal_terms, start=Fraction()):
            raise ValueError("signal error must retain all six exact product terms")
        if self.gamma_over_s2 != sum(self.gamma_terms, start=Fraction()):
            raise ValueError("gamma error must retain all five exact product terms")
        if self.p2 != sum(self.p2_terms, start=Fraction()):
            raise ValueError("P2 error must retain both exact terms")
        return self


class ResidenceCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    residence: PositiveRational
    parabolic_residence: PositiveRational
    slab_count: PositiveInteger
    transport_constant: PositiveRational
    commutator_constant: PositiveRational
    growth_constant: PositiveRational
    growth_denominator: PositiveRational
    residual_coefficient: PositiveRational
    error_coefficient: PositiveRational
    center_cap: PositiveRational
    stretching_margin: Rational
    signal_margin: Rational
    gamma_margin: Rational
    p2_margin: Rational
    failed_slab: tuple[Annotated[int, Field(ge=0)], ConstraintName] | None

    @model_validator(mode="after")
    def exact_geometry(self) -> Self:
        if self.parabolic_residence != 16 * self.residence:
            raise ValueError("parabolic residence must equal q squared times physical residence")
        if self.growth_constant != self.transport_constant**2 / 2 + self.commutator_constant:
            raise ValueError("growth constant must retain transport absorption and commutator")
        expected_denominator = 1 - self.growth_constant * self.residence
        if expected_denominator <= 0 or self.growth_denominator != expected_denominator:
            raise ValueError("growth denominator must equal one minus growth times residence")
        if self.error_coefficient != self.residual_coefficient / (7 * self.growth_denominator):
            raise ValueError("error coefficient must retain exact seventh-order integration")
        if self.failed_slab is not None:
            raise ValueError("a residence certificate cannot retain a failed slab")
        if (
            min(
                self.stretching_margin,
                self.signal_margin,
                self.gamma_margin,
                self.p2_margin,
            )
            <= 0
        ):
            raise ValueError("every certified margin must be strictly positive")
        return self


class PromotionClaim(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    residence: PositiveRational
    parabolic_residence: PositiveRational
    improvement_over_b50: PositiveRational

    @model_validator(mode="after")
    def exact_claim_boundary(self) -> Self:
        if self.residence > PROMOTED_RESIDENCE:
            raise ValueError("residence exceeds the promoted theorem boundary")
        if self.parabolic_residence != 16 * self.residence:
            raise ValueError("parabolic residence has the wrong cutoff factor")
        if self.improvement_over_b50 != self.residence / b50.PROMOTED_RESIDENCE:
            raise ValueError("improvement must compare against the B50 residence")
        return self


def _add_intervals(left: Interval, right: Interval) -> Interval:
    return left[0] + right[0], left[1] + right[1]


def _negate_interval(value: Interval) -> Interval:
    return -value[1], -value[0]


def _subtract_intervals(left: Interval, right: Interval) -> Interval:
    return _add_intervals(left, _negate_interval(right))


def _multiply_intervals(left: Interval, right: Interval) -> Interval:
    products = tuple(a * b for a in left for b in right)
    return min(products), max(products)


def _scale_interval(value: Interval, scale: Rational) -> Interval:
    return _multiply_intervals(value, (scale, scale))


def _square_interval(value: Interval) -> Interval:
    if value[0] <= 0 <= value[1]:
        return Fraction(), max(value[0] ** 2, value[1] ** 2)
    squares = value[0] ** 2, value[1] ** 2
    return min(squares), max(squares)


def _absolute_upper(value: Interval) -> Rational:
    return max(abs(value[0]), abs(value[1]))


def _polynomial_interval(coefficients: ScalarSeries, domain: Interval) -> Interval:
    result: Interval = (Fraction(), Fraction())
    for coefficient in reversed(coefficients):
        result = _add_intervals(
            _multiply_intervals(result, domain),
            (coefficient, coefficient),
        )
    return result


def _exponential_negative_interval(rate: PositiveInteger, domain: Interval) -> Interval:
    if rate * domain[1] > 1:
        raise ValueError("alternating exponential enclosure requires rate times time at most one")

    def partial(value: Rational, degree: PositiveInteger) -> Rational:
        return sum(
            (Fraction((-rate * value) ** index, factorial(index)) for index in range(degree + 1)),
            start=Fraction(),
        )

    lower = partial(domain[1], 13)
    upper = partial(domain[0], 12)
    if not (0 < lower <= upper <= 1):
        raise ValueError("alternating exponential enclosure failed")
    return lower, upper


def _gaussian_l1(value: exact.Gaussian) -> Rational:
    return abs(value[0]) + abs(value[1])


def _vector_l1(value: exact.ExactVector) -> Rational:
    return sum((_gaussian_l1(component) for component in value), start=Fraction())


def _normalized_b_wiener(field: ExactField) -> Rational:
    return sum(
        (
            (1 + Fraction(exact._mode_squared(mode), b46.DILATION**2)) * _vector_l1(coefficient)
            for mode, coefficient in field.items()
        ),
        start=Fraction(),
    )


@cache
def _scalar_derivatives() -> FieldSeries:
    derivatives: list[ExactField] = [b46._scalar_field(SCALE)]
    for order in range(ORDER):
        next_derivative = b49._scale_field(
            b49._normalized_heat(derivatives[order]),
            Fraction(-1),
        )
        for base_order in range(order + 1):
            next_derivative = b49._add_fields(
                next_derivative,
                b49._scale_field(
                    b49._normalized_transport(derivatives[order - base_order]),
                    Fraction(comb(order, base_order) * (-10) ** base_order),
                ),
            )
        derivatives.append(next_derivative)
    return tuple(derivatives)


@cache
def _center() -> FieldSeries:
    return tuple(
        b49._scale_field(derivative, Fraction(1, factorial(order)))
        for order, derivative in enumerate(_scalar_derivatives())
    )


def _zero_field_series(length: PositiveInteger) -> list[ExactField]:
    return [{} for _ in range(length)]


@cache
def _residual_polynomial() -> FieldSeries:
    center = _center()
    transport = tuple(b49._normalized_transport(coefficient) for coefficient in center)
    result = _zero_field_series(2 * ORDER + 1)
    for order in range(ORDER):
        result[order] = b49._add_fields(
            result[order],
            b49._scale_field(center[order + 1], Fraction(order + 1)),
        )
    for order, coefficient in enumerate(center):
        result[order] = b49._add_fields(
            result[order],
            b49._normalized_heat(coefficient),
        )
    for exponential_order in range(ORDER + 1):
        exponential_coefficient = Fraction(
            (-10) ** exponential_order,
            factorial(exponential_order),
        )
        for center_order, transported in enumerate(transport):
            total_order = exponential_order + center_order
            result[total_order] = b49._add_fields(
                result[total_order],
                b49._scale_field(transported, -exponential_coefficient),
            )
    return tuple(result)


@cache
def _residual_components(residence: Rational) -> ResidualComponents:
    residual = _residual_polynomial()
    if any(residual[order] for order in range(ORDER)):
        raise ValueError("Taylor residual failed below its sixth order")
    polynomial = sum(
        (
            _normalized_b_wiener(residual[order]) * residence ** (order - ORDER)
            for order in range(ORDER, len(residual))
        ),
        start=Fraction(),
    )
    transported = tuple(b49._normalized_transport(coefficient) for coefficient in _center())
    transport_cap = sum(
        (
            _normalized_b_wiener(coefficient) * residence**order
            for order, coefficient in enumerate(transported)
        ),
        start=Fraction(),
    )
    exponential_tail = Fraction(10 ** (ORDER + 1), factorial(ORDER + 1)) * residence * transport_cap
    return ResidualComponents(
        residence=residence,
        polynomial=polynomial,
        transport_cap=transport_cap,
        exponential_tail=exponential_tail,
        total=polynomial + exponential_tail,
    )


@cache
def _residual_coefficient(residence: Rational) -> Rational:
    return _residual_components(residence).total


@cache
def _operator_constants() -> tuple[Rational, Rational]:
    transport = Fraction()
    commutator = Fraction()
    for mode, amplitude in b49.SIGNED_BASE:
        radius = Fraction(max(abs(mode[0]), abs(mode[1])), b46.DILATION)
        coefficient = b46.STRENGTH * amplitude * radius
        transport += coefficient
        commutator += coefficient * (10 + 4 * radius)
    return transport, commutator


def _scalar_convolution(
    left: FieldSeries,
    right: FieldSeries,
    pairing: Pairing,
    factor: Rational = Fraction(1),
) -> ScalarSeries:
    values: list[Rational] = []
    for order in range(len(left) + len(right) - 1):
        total = Fraction()
        for left_order, left_value in enumerate(left):
            right_order = order - left_order
            if 0 <= right_order < len(right):
                total += pairing(left_value, right[right_order])
        values.append(factor * total)
    return tuple(values)


@cache
def _functionals() -> FunctionalPolynomials:
    center = _center()
    low = tuple(b37._sharp_low(coefficient, b46.CUTOFF) for coefficient in center)
    physical_transport = tuple(
        b49._scale_field(
            b49._normalized_transport(coefficient),
            Fraction(b46.DILATION**2),
        )
        for coefficient in center
    )
    heated = tuple(moving._lambda(coefficient) for coefficient in center)
    base = b49._scale_field(b46._shape_base(), Fraction(b46.STRENGTH))
    low_base = b37._sharp_low(base, b46.CUTOFF)
    low_transport = tuple(b37._sharp_low(value, b46.CUTOFF) for value in physical_transport)
    return FunctionalPolynomials(
        energy_scalar=_scalar_convolution(low, low, jet._l2_inner, Fraction(1, 2)),
        enstrophy_scalar=_scalar_convolution(center, center, moving._inner),
        palinstrophy_scalar=_scalar_convolution(center, heated, moving._inner),
        stretching_scalar=_scalar_convolution(center, physical_transport, moving._inner),
        flux_scalar=_scalar_convolution(low, low_transport, jet._l2_inner),
        energy_base=Fraction(1, 2) * jet._l2_inner(low_base, low_base),
        enstrophy_base=moving._inner(base, base),
        palinstrophy_base=moving._inner(base, moving._lambda(base)),
    )


def _remove_quadratic_zero(coefficients: ScalarSeries, name: ConstraintName) -> ScalarSeries:
    if coefficients[0] or coefficients[1]:
        raise ValueError(f"{name} does not have its two exact launch zeros")
    return coefficients[2:]


@cache
def _center_wiener_cap(residence: Rational) -> Rational:
    return sum(
        (
            _normalized_b_wiener(coefficient) * residence**order
            for order, coefficient in enumerate(_center())
        ),
        start=Fraction(),
    )


def _slab_center(domain: Interval) -> SlabCenterValues:
    values = _functionals()
    exp10 = _exponential_negative_interval(10, domain)
    exp20 = _exponential_negative_interval(20, domain)
    energy = _add_intervals(
        _scale_interval(exp20, values.energy_base),
        _polynomial_interval(values.energy_scalar, domain),
    )
    enstrophy = _add_intervals(
        _scale_interval(exp20, values.enstrophy_base),
        _polynomial_interval(values.enstrophy_scalar, domain),
    )
    palinstrophy = _add_intervals(
        _scale_interval(exp20, values.palinstrophy_base),
        _polynomial_interval(values.palinstrophy_scalar, domain),
    )
    stretching = _multiply_intervals(
        exp10,
        _polynomial_interval(
            _remove_quadratic_zero(values.stretching_scalar, "T"),
            domain,
        ),
    )
    flux = _multiply_intervals(
        exp10,
        _polynomial_interval(
            _remove_quadratic_zero(values.flux_scalar, "G"),
            domain,
        ),
    )
    signal = _subtract_intervals(
        _scale_interval(_multiply_intervals(stretching, energy), Fraction(2)),
        _multiply_intervals(flux, enstrophy),
    )
    gamma = _subtract_intervals(
        _multiply_intervals(palinstrophy, signal),
        _multiply_intervals(_square_interval(enstrophy), stretching),
    )
    p2 = _subtract_intervals(
        _scale_interval(enstrophy, Fraction(16 * b46.DILATION**2)),
        palinstrophy,
    )
    return SlabCenterValues(
        energy=energy,
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        stretching_quotient=stretching,
        flux_quotient=flux,
        signal_quotient=signal,
        gamma_quotient=gamma,
        p2=p2,
    )


def _diagnostic_errors(
    center: SlabCenterValues,
    inputs: DiagnosticErrorInputs,
) -> DiagnosticErrors:
    error_over_s2 = inputs.error_coefficient * inputs.upper_time**5
    quadratic_error_over_s2 = (
        2 * inputs.center_cap * error_over_s2 + inputs.error_coefficient**2 * inputs.upper_time**12
    )
    energy_over_s2 = quadratic_error_over_s2 / 2
    enstrophy_over_s2 = b46.DILATION**2 * quadratic_error_over_s2
    palinstrophy_over_s2 = b46.DILATION**4 * quadratic_error_over_s2
    stretching_over_s2 = b46.DILATION**4 * inputs.commutator_constant * quadratic_error_over_s2 / 2
    flux_over_s2 = b46.DILATION**2 * inputs.transport_constant * quadratic_error_over_s2
    time_squared = inputs.upper_time**2
    energy = time_squared * energy_over_s2
    enstrophy = time_squared * enstrophy_over_s2
    palinstrophy = time_squared * palinstrophy_over_s2
    signal_terms = (
        2 * _absolute_upper(center.stretching_quotient) * energy,
        2 * _absolute_upper(center.energy) * stretching_over_s2,
        2 * stretching_over_s2 * energy,
        _absolute_upper(center.flux_quotient) * enstrophy,
        _absolute_upper(center.enstrophy) * flux_over_s2,
        flux_over_s2 * enstrophy,
    )
    signal_over_s2 = sum(signal_terms, start=Fraction())
    gamma_terms = (
        _absolute_upper(center.palinstrophy) * signal_over_s2,
        _absolute_upper(center.signal_quotient) * palinstrophy,
        palinstrophy * signal_over_s2,
        (2 * _absolute_upper(center.enstrophy) * enstrophy + enstrophy**2)
        * (_absolute_upper(center.stretching_quotient) + stretching_over_s2),
        _absolute_upper(center.enstrophy) ** 2 * stretching_over_s2,
    )
    gamma_over_s2 = sum(gamma_terms, start=Fraction())
    p2_terms = (
        16 * b46.DILATION**2 * enstrophy,
        palinstrophy,
    )
    return DiagnosticErrors(
        energy_over_s2=energy_over_s2,
        enstrophy_over_s2=enstrophy_over_s2,
        palinstrophy_over_s2=palinstrophy_over_s2,
        stretching_over_s2=stretching_over_s2,
        flux_over_s2=flux_over_s2,
        signal_terms=signal_terms,
        signal_over_s2=signal_over_s2,
        gamma_terms=gamma_terms,
        gamma_over_s2=gamma_over_s2,
        p2_terms=p2_terms,
        p2=sum(p2_terms, start=Fraction()),
    )


def _error_inputs_for_slab(
    domain: Interval,
    error_coefficient: Rational,
    center_cap: Rational,
    transport_constant: Rational,
    commutator_constant: Rational,
) -> DiagnosticErrorInputs:
    return DiagnosticErrorInputs(
        upper_time=domain[1],
        error_coefficient=error_coefficient,
        center_cap=center_cap,
        transport_constant=transport_constant,
        commutator_constant=commutator_constant,
    )


@cache
def _certificate(
    residence: Rational = PROMOTED_RESIDENCE,
    slab_count: PositiveInteger = SLAB_COUNT,
) -> ResidenceCertificate:
    transport_constant, commutator_constant = _operator_constants()
    growth_constant = transport_constant**2 / 2 + commutator_constant
    growth_denominator = 1 - growth_constant * residence
    if growth_denominator <= 0:
        raise ValueError("Hilbert error growth bound is not perturbative")
    residual = _residual_coefficient(residence)
    error_coefficient = residual / (7 * growth_denominator)
    center_cap = _center_wiener_cap(residence)
    minimum_t: Rational | None = None
    minimum_g: Rational | None = None
    minimum_h: Rational | None = None
    minimum_p2: Rational | None = None
    failed_slab: tuple[int, ConstraintName] | None = None
    for slab in range(slab_count):
        domain = (
            residence * slab / slab_count,
            residence * (slab + 1) / slab_count,
        )
        center = _slab_center(domain)
        errors = _diagnostic_errors(
            center,
            _error_inputs_for_slab(
                domain,
                error_coefficient,
                center_cap,
                transport_constant,
                commutator_constant,
            ),
        )
        margins: tuple[tuple[ConstraintName, Rational], ...] = (
            ("T", center.stretching_quotient[0] - errors.stretching_over_s2),
            ("G", center.signal_quotient[0] - errors.signal_over_s2),
            ("H", center.gamma_quotient[0] - errors.gamma_over_s2),
            ("P2", center.p2[0] - errors.p2),
        )
        minimum_t = margins[0][1] if minimum_t is None else min(minimum_t, margins[0][1])
        minimum_g = margins[1][1] if minimum_g is None else min(minimum_g, margins[1][1])
        minimum_h = margins[2][1] if minimum_h is None else min(minimum_h, margins[2][1])
        minimum_p2 = margins[3][1] if minimum_p2 is None else min(minimum_p2, margins[3][1])
        if failed_slab is None:
            for name, margin in margins:
                if margin <= 0:
                    failed_slab = slab, name
                    break
    if None in (minimum_t, minimum_g, minimum_h, minimum_p2):
        raise ValueError("certificate requires at least one interval slab")
    assert minimum_t is not None
    assert minimum_g is not None
    assert minimum_h is not None
    assert minimum_p2 is not None
    return ResidenceCertificate(
        residence=residence,
        parabolic_residence=16 * residence,
        slab_count=slab_count,
        transport_constant=transport_constant,
        commutator_constant=commutator_constant,
        growth_constant=growth_constant,
        growth_denominator=growth_denominator,
        residual_coefficient=residual,
        error_coefficient=error_coefficient,
        center_cap=center_cap,
        stretching_margin=minimum_t,
        signal_margin=minimum_g,
        gamma_margin=minimum_h,
        p2_margin=minimum_p2,
        failed_slab=failed_slab,
    )


def _poly_add(left: ScalarSeries, right: ScalarSeries) -> ScalarSeries:
    return tuple(
        (left[index] if index < len(left) else Fraction())
        + (right[index] if index < len(right) else Fraction())
        for index in range(max(len(left), len(right)))
    )


def _poly_scale(values: ScalarSeries, factor: Rational) -> ScalarSeries:
    return tuple(factor * value for value in values)


def _poly_product(left: ScalarSeries, right: ScalarSeries) -> ScalarSeries:
    result = [Fraction()] * (len(left) + len(right) - 1)
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            result[left_index + right_index] += left_value * right_value
    return tuple(result)


def _truncated_exponential(rate: int, length: PositiveInteger) -> ScalarSeries:
    return tuple(Fraction(rate**order, factorial(order)) for order in range(length))


@cache
def _full_functional_polynomials() -> FullFunctionalPolynomials:
    values = _functionals()
    exp10 = _truncated_exponential(-10, 13)
    exp20 = _truncated_exponential(-20, 13)
    energy = _poly_add(
        values.energy_scalar,
        _poly_scale(exp20, values.energy_base),
    )
    enstrophy = _poly_add(
        values.enstrophy_scalar,
        _poly_scale(exp20, values.enstrophy_base),
    )
    palinstrophy = _poly_add(
        values.palinstrophy_scalar,
        _poly_scale(exp20, values.palinstrophy_base),
    )
    stretching = _poly_product(exp10, values.stretching_scalar)
    flux = _poly_product(exp10, values.flux_scalar)
    signal = _poly_add(
        _poly_scale(_poly_product(stretching, energy), Fraction(2)),
        _poly_scale(_poly_product(flux, enstrophy), Fraction(-1)),
    )
    gamma = _poly_add(
        _poly_product(palinstrophy, signal),
        _poly_scale(
            _poly_product(_poly_product(enstrophy, enstrophy), stretching),
            Fraction(-1),
        ),
    )
    p2 = _poly_add(
        _poly_scale(enstrophy, Fraction(16 * b46.DILATION**2)),
        _poly_scale(palinstrophy, Fraction(-1)),
    )
    return FullFunctionalPolynomials(
        energy=energy,
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        stretching=stretching,
        flux=flux,
        signal=signal,
        gamma=gamma,
        p2=p2,
    )


def _normalized_b(field: ExactField) -> ExactField:
    return {
        mode: exact._vector_scale(
            coefficient,
            (
                1 + Fraction(exact._mode_squared(mode), b46.DILATION**2),
                Fraction(),
            ),
        )
        for mode, coefficient in field.items()
    }


def test_literal_taylor_recurrence_support_and_residual_order() -> None:
    derivatives = _scalar_derivatives()
    assert tuple(len(field) for field in derivatives) == SUPPORT_COUNTS
    assert derivatives[:4] == b49._scalar_word_jets(SCALE)
    residual = _residual_polynomial()
    assert all(not residual[order] for order in range(ORDER))
    assert residual[ORDER]
    assert _normalized_b_wiener(residual[ORDER]) > 0


def test_residual_rejects_a_missing_base_decay_derivative() -> None:
    derivatives = list(_scalar_derivatives())
    wrong_second = b49._add_fields(
        b49._scale_field(b49._normalized_heat(derivatives[1]), Fraction(-1)),
        b49._normalized_transport(derivatives[1]),
        b49._normalized_transport(derivatives[0]),
    )
    assert wrong_second != derivatives[2]
    assert b49._add_fields(
        wrong_second,
        b49._scale_field(derivatives[2], Fraction(-1)),
    )


def test_residual_polynomial_and_exponential_components_are_independently_exact() -> None:
    components = _residual_components(PROMOTED_RESIDENCE)
    residual = _residual_polynomial()
    expected_polynomial = sum(
        (
            _normalized_b_wiener(residual[order]) * PROMOTED_RESIDENCE ** (order - ORDER)
            for order in range(ORDER, len(residual))
        ),
        start=Fraction(),
    )
    transported = tuple(b49._normalized_transport(coefficient) for coefficient in _center())
    expected_transport_cap = sum(
        (
            _normalized_b_wiener(coefficient) * PROMOTED_RESIDENCE**order
            for order, coefficient in enumerate(transported)
        ),
        start=Fraction(),
    )
    expected_tail = Fraction(10**7, factorial(7)) * PROMOTED_RESIDENCE * expected_transport_cap
    assert components.polynomial == expected_polynomial
    assert components.transport_cap == expected_transport_cap
    assert components.exponential_tail == expected_tail
    assert components.total == expected_polynomial + expected_tail

    missing_residence = components.model_dump()
    missing_residence["exponential_tail"] = Fraction(10**7, factorial(7)) * expected_transport_cap
    with pytest.raises(ValidationError, match="wrong exact coefficient"):
        ResidualComponents.model_validate(missing_residence)

    wrong_factorial = components.model_dump()
    wrong_factorial["exponential_tail"] = (
        Fraction(10**7, factorial(6)) * PROMOTED_RESIDENCE * expected_transport_cap
    )
    with pytest.raises(ValidationError, match="wrong exact coefficient"):
        ResidualComponents.model_validate(wrong_factorial)

    missing_tail = components.model_dump()
    missing_tail["total"] = components.polynomial
    with pytest.raises(ValidationError, match="both exact components"):
        ResidualComponents.model_validate(missing_tail)


def test_full_functional_coefficients_match_independent_navier_stokes_jets() -> None:
    polynomials = _full_functional_polynomials()
    actual = b49._actual_functional_derivatives(SCALE)
    comparisons = (
        (polynomials.energy, actual.energy),
        (polynomials.enstrophy, actual.enstrophy),
        (polynomials.palinstrophy, actual.palinstrophy),
        (polynomials.stretching, actual.stretching),
        (polynomials.flux, actual.flux),
        (polynomials.signal, actual.signal),
        (polynomials.gamma, actual.gamma),
        (polynomials.p2, actual.p2_margin),
    )
    for polynomial, derivatives in comparisons:
        assert tuple(factorial(order) * polynomial[order] for order in range(4)) == derivatives


def test_hilbert_commutator_is_fieldwise_and_has_nonzero_collision_pairing() -> None:
    dilation = b46.DILATION
    field: ExactField = {}
    exact._set_hermitian_mode(
        field,
        (2 * dilation, 7 * dilation, 0),
        (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, (Fraction(1), Fraction())),
    )
    exact._set_hermitian_mode(
        field,
        (-dilation, 6 * dilation, 0),
        (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, (Fraction(), Fraction(1))),
    )
    heated = b49._normalized_heat(field)
    transported = b49._normalized_transport(field)
    commutator = b49._add_fields(
        b49._normalized_heat(transported),
        b49._scale_field(b49._normalized_transport(heated), Fraction(-1)),
    )
    b_transport = _normalized_b(transported)
    transport_b = b49._normalized_transport(_normalized_b(field))
    assert b49._add_fields(b_transport, b49._scale_field(transport_b, Fraction(-1))) == commutator
    pairing = jet._l2_inner(_normalized_b(field), commutator)
    assert pairing < 0
    _, commutator_constant = _operator_constants()
    assert jet._l2_inner(commutator, commutator) < commutator_constant**2 * jet._l2_inner(
        _normalized_b(field), _normalized_b(field)
    )


def test_operator_constants_and_conservative_growth_are_exact() -> None:
    assert {
        Fraction(exact._mode_squared((mode[0], mode[1], 0)), b46.DILATION**2)
        for mode, _ in b49.SIGNED_BASE
    } == {Fraction(10)}
    transport, commutator = _operator_constants()
    assert transport == Fraction(2914123758954015132, 3979371285238477)
    assert commutator == Fraction(64109877011300435304, 3979371285238477)
    growth = transport**2 / 2 + commutator
    assert growth == Fraction(
        4501175644929078748004540231592480720,
        15835395825780528276922761279529,
    )
    assert growth * PROMOTED_RESIDENCE < Fraction(1, 4000)


def test_every_diagnostic_product_error_is_retained_and_mutation_rejected() -> None:
    certificate = _certificate()
    domain = (
        PROMOTED_RESIDENCE * (SLAB_COUNT - 1) / SLAB_COUNT,
        PROMOTED_RESIDENCE,
    )
    center = _slab_center(domain)
    errors = _diagnostic_errors(
        center,
        DiagnosticErrorInputs(
            upper_time=PROMOTED_RESIDENCE,
            error_coefficient=certificate.error_coefficient,
            center_cap=certificate.center_cap,
            transport_constant=certificate.transport_constant,
            commutator_constant=certificate.commutator_constant,
        ),
    )
    assert all(term > 0 for term in errors.signal_terms)
    assert all(term > 0 for term in errors.gamma_terms)
    assert all(term > 0 for term in errors.p2_terms)
    for term in errors.signal_terms:
        mutated = errors.model_dump()
        mutated["signal_over_s2"] = errors.signal_over_s2 - term
        with pytest.raises(ValidationError, match="retain"):
            DiagnosticErrors.model_validate(mutated)
    for term in errors.gamma_terms:
        mutated = errors.model_dump()
        mutated["gamma_over_s2"] = errors.gamma_over_s2 - term
        with pytest.raises(ValidationError, match="retain"):
            DiagnosticErrors.model_validate(mutated)
    for term in errors.p2_terms:
        mutated = errors.model_dump()
        mutated["p2"] = errors.p2 - term
        with pytest.raises(ValidationError, match="retain"):
            DiagnosticErrors.model_validate(mutated)


def test_exponential_parity_and_upper_slab_error_endpoint_are_exact() -> None:
    domain = (
        PROMOTED_RESIDENCE * (SLAB_COUNT - 1) / SLAB_COUNT,
        PROMOTED_RESIDENCE,
    )

    def partial(rate: int, value: Rational, degree: int) -> Rational:
        return sum(
            (Fraction((-rate * value) ** index, factorial(index)) for index in range(degree + 1)),
            start=Fraction(),
        )

    enclosure = _exponential_negative_interval(20, domain)
    assert enclosure == (
        partial(20, domain[1], 13),
        partial(20, domain[0], 12),
    )
    wrong_even_lower = partial(20, domain[1], 12)
    assert 0 < wrong_even_lower <= enclosure[1] <= 1
    assert wrong_even_lower > enclosure[0]
    assert partial(20, domain[0], 13) > enclosure[0]

    certificate = _certificate()
    center = _slab_center(domain)
    upper_inputs = _error_inputs_for_slab(
        domain,
        certificate.error_coefficient,
        certificate.center_cap,
        certificate.transport_constant,
        certificate.commutator_constant,
    )
    assert upper_inputs.upper_time == domain[1]
    lower_inputs = DiagnosticErrorInputs(
        upper_time=domain[0],
        error_coefficient=certificate.error_coefficient,
        center_cap=certificate.center_cap,
        transport_constant=certificate.transport_constant,
        commutator_constant=certificate.commutator_constant,
    )
    upper_errors = _diagnostic_errors(center, upper_inputs)
    lower_errors = _diagnostic_errors(center, lower_inputs)
    comparisons = (
        (upper_errors.energy_over_s2, lower_errors.energy_over_s2),
        (upper_errors.enstrophy_over_s2, lower_errors.enstrophy_over_s2),
        (upper_errors.palinstrophy_over_s2, lower_errors.palinstrophy_over_s2),
        (upper_errors.stretching_over_s2, lower_errors.stretching_over_s2),
        (upper_errors.flux_over_s2, lower_errors.flux_over_s2),
        (upper_errors.signal_over_s2, lower_errors.signal_over_s2),
        (upper_errors.gamma_over_s2, lower_errors.gamma_over_s2),
        (upper_errors.p2, lower_errors.p2),
    )
    assert all(upper > lower > 0 for upper, lower in comparisons)


def test_exact_512_slab_certificate_promotes_the_target() -> None:
    certificate = _certificate()
    assert certificate.residence == PROMOTED_RESIDENCE
    assert certificate.parabolic_residence == PARABOLIC_RESIDENCE
    assert certificate.slab_count == SLAB_COUNT
    assert certificate.failed_slab is None
    assert certificate.stretching_margin > 0
    assert certificate.signal_margin > 0
    assert certificate.gamma_margin > 0
    assert certificate.p2_margin > 0
    assert certificate.residual_coefficient > 6 * 10**28
    assert certificate.error_coefficient < 9 * 10**27
    assert certificate.gamma_margin > 5 * 10**59


def test_certificate_rejects_denominator_error_sign_and_failure_mutations() -> None:
    certificate = _certificate()

    wrong_denominator = certificate.model_dump()
    wrong_denominator["growth_denominator"] = certificate.growth_denominator / 2
    with pytest.raises(ValidationError, match="growth denominator"):
        ResidenceCertificate.model_validate(wrong_denominator)

    missing_integration = certificate.model_dump()
    missing_integration["error_coefficient"] = (
        certificate.residual_coefficient / certificate.growth_denominator
    )
    with pytest.raises(ValidationError, match="seventh-order integration"):
        ResidenceCertificate.model_validate(missing_integration)

    nonperturbative = certificate.model_dump()
    nonperturbative_residence = 1 / certificate.growth_constant
    nonperturbative["residence"] = nonperturbative_residence
    nonperturbative["parabolic_residence"] = 16 * nonperturbative_residence
    nonperturbative["growth_denominator"] = Fraction()
    with pytest.raises(ValidationError, match="greater than 0"):
        ResidenceCertificate.model_validate(nonperturbative)

    failed = certificate.model_dump()
    failed["failed_slab"] = (0, "H")
    with pytest.raises(ValidationError, match="failed slab"):
        ResidenceCertificate.model_validate(failed)

    for margin_name in (
        "stretching_margin",
        "signal_margin",
        "gamma_margin",
        "p2_margin",
    ):
        nonpositive = certificate.model_dump()
        nonpositive[margin_name] = Fraction(-1)
        with pytest.raises(ValidationError, match="strictly positive"):
            ResidenceCertificate.model_validate(nonpositive)


def test_promotion_is_exactly_eight_hundred_quadrillion_over_b50() -> None:
    claim = PromotionClaim(
        residence=PROMOTED_RESIDENCE,
        parabolic_residence=PARABOLIC_RESIDENCE,
        improvement_over_b50=IMPROVEMENT_OVER_B50,
    )
    assert claim.improvement_over_b50 == PROMOTED_RESIDENCE / b50.PROMOTED_RESIDENCE
    with pytest.raises(ValidationError, match="exceeds"):
        PromotionClaim(
            residence=PROMOTED_RESIDENCE + Fraction(1, 10**20),
            parabolic_residence=16 * (PROMOTED_RESIDENCE + Fraction(1, 10**20)),
            improvement_over_b50=(PROMOTED_RESIDENCE + Fraction(1, 10**20))
            / b50.PROMOTED_RESIDENCE,
        )


def test_candidate_preserves_b46_graph_terminal_and_launch_p2() -> None:
    scalar = b46._scalar_field(SCALE)
    assert set(scalar) == set(b46._scalar_field(b48.REFERENCE_SCALE))
    jets = b49._scalar_expanded_word_jets(SCALE)
    for order in range(3):
        assert jets[order].get(b46.TERMINAL, exact.ZERO_VECTOR) == exact.ZERO_VECTOR
    expected = b46._scaled_gaussian(
        b46.TERMINAL_THIRD_JET,
        SCALE / (b48.REFERENCE_SCALE * b46.DILATION**6),
    )
    assert jets[3][b46.TERMINAL][2] == expected != exact.ZERO_GAUSSIAN
    contributions = b49._terminal_word_contributions(SCALE)
    assert len(contributions) == 6
    assert b49._sum_gaussians(contributions) == expected
    assert b49._actual_functional_derivatives(SCALE).p2_margin[0] > 0


def test_proof_states_the_hilbert_oracle_and_strict_scope() -> None:
    proof = PROOF_PATH.read_text()
    required = (
        "Y(s)=||(I+H)e(s)||_2",
        "L^(-4)T=(exp(-10s)/2)<b,[H,A]b>",
        "weighted Fourier l1 quantities are only exact upper oracles",
        "0<s<=S_*",
        "512 exact rational slabs",
        "no centered-P1 theorem",
        "does not solve the Clay problem",
    )
    for phrase in required:
        assert phrase in proof
