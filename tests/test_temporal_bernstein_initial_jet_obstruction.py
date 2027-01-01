from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveInteger = Annotated[int, Field(ge=5)]
type ExactField = exact.ExactField
type ScalarPolynomial = Callable[[Rational], Rational]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "temporal-bernstein-initial-jet-obstruction.md"
)
RAW_ENSTROPHY = Fraction(168)
BASE_DISSIPATION = Fraction(163, 42)
BASE_THIRD_MOMENT = Fraction(215, 14)
LOW_CUTOFF = 3
LOW_CUTOFF_SQUARED = LOW_CUTOFF**2
ASYMPTOTIC_LOG_DERIVATIVE = Fraction(-84, 331)
MINIMUM_AMPLITUDE_FACTOR = Fraction(12, 13)
SIGMA_FOURTH_FLOOR = (2 * MINIMUM_AMPLITUDE_FACTOR**3) ** 4 / (
    Fraction(LOW_CUTOFF_SQUARED) ** 3 * RAW_ENSTROPHY**6
)


class InitialJetLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    index: PositiveInteger
    base_factor: Rational
    high_factor: Rational
    raw_enstrophy: Rational
    dissipation: Rational
    third_moment: Rational
    raw_stretching: Rational
    nonlinear_palinstrophy_production: Rational
    dissipation_rate: Rational
    raw_stretching_rate: Rational
    kinetic_gap: Rational
    kinetic_gap_rate: Rational
    centered_logarithmic_rate: Rational

    @model_validator(mode="after")
    def satisfies_exact_normalization_and_moment_formulas(self) -> Self:
        index_squared = self.index**2
        if self.base_factor != Fraction(index_squared - 1, index_squared + 1):
            raise ValueError("the base factor is not the Pythagorean factor")
        if self.high_factor != Fraction(2, index_squared + 1):
            raise ValueError("the high factor is not the Pythagorean factor")
        if self.base_factor**2 + index_squared * self.high_factor**2 != 1:
            raise ValueError("the mixed field does not have unit normalized enstrophy")
        if self.raw_enstrophy != RAW_ENSTROPHY:
            raise ValueError("the raw mixed field changed enstrophy")
        if self.dissipation != (
            self.base_factor**2 * BASE_DISSIPATION + self.index**4 * self.high_factor**2
        ):
            raise ValueError("the dissipation formula is inconsistent")
        if self.third_moment != (
            self.base_factor**2 * BASE_THIRD_MOMENT + self.index**6 * self.high_factor**2
        ):
            raise ValueError("the third-moment formula is inconsistent")
        if self.raw_stretching != 2 * self.base_factor**3:
            raise ValueError("the isolated high mode changed stretching")
        if self.nonlinear_palinstrophy_production != 6 * self.base_factor**3:
            raise ValueError("the isolated high mode changed palinstrophy production")
        expected_dissipation_rate = (
            -2 * self.third_moment
            + 2 * self.dissipation**2
            + 2
            * (self.nonlinear_palinstrophy_production - self.raw_stretching * self.dissipation)
            / RAW_ENSTROPHY
        )
        if self.dissipation_rate != expected_dissipation_rate:
            raise ValueError("the exact shape dissipation rate is inconsistent")
        if self.kinetic_gap != Fraction(23, 84) * self.base_factor**2:
            raise ValueError("the fixed low kinetic gap is inconsistent")
        return self


def _real(value: exact.Gaussian) -> Rational:
    assert value[1] == 0
    return value[0]


def _l2_inner(left: ExactField, right: ExactField) -> Rational:
    return _real(exact._field_inner(left, right))


def _high_wave(index: PositiveInteger) -> ExactField:
    field: ExactField = {}
    exact._set_hermitian_mode(
        field,
        (index, 0, 0),
        (
            exact.ZERO_GAUSSIAN,
            (Fraction(8), Fraction(4)),
            (Fraction(2), Fraction()),
        ),
    )
    return field


def _factors(index: PositiveInteger) -> tuple[Rational, Rational]:
    index_squared = index**2
    return Fraction(index_squared - 1, index_squared + 1), Fraction(
        2,
        index_squared + 1,
    )


def _mixed_raw_field(index: PositiveInteger) -> ExactField:
    base_factor, high_factor = _factors(index)
    return moving._add(
        moving._scale(exact._witness_field(), base_factor),
        moving._scale(_high_wave(index), high_factor),
    )


def _fixed_low(field: ExactField) -> ExactField:
    return {
        mode: coefficient
        for mode, coefficient in field.items()
        if exact._mode_squared(mode) <= LOW_CUTOFF_SQUARED
    }


def _raw_shape_jet(field: ExactField) -> ExactField:
    nonlinear = exact._nonlinear(field)
    dissipation = moving._inner(field, moving._lambda(field)) / RAW_ENSTROPHY
    raw_stretching = moving._inner(field, nonlinear)
    return moving._add(
        moving._scale(moving._lambda(field), Fraction(-1)),
        moving._scale(field, dissipation),
        nonlinear,
        moving._scale(field, -raw_stretching / RAW_ENSTROPHY),
    )


def _initial_jet_ledger(index: PositiveInteger) -> InitialJetLedger:
    base_factor, high_factor = _factors(index)
    field = _mixed_raw_field(index)
    nonlinear = exact._nonlinear(field)
    shape_jet = _raw_shape_jet(field)
    lambda_field = moving._lambda(field)
    raw_enstrophy = moving._inner(field, field)
    dissipation = moving._inner(field, lambda_field) / RAW_ENSTROPHY
    third_moment = moving._inner(lambda_field, lambda_field) / RAW_ENSTROPHY
    raw_stretching = moving._inner(field, nonlinear)
    nonlinear_palinstrophy_production = moving._inner(
        nonlinear,
        lambda_field,
    )
    dissipation_rate = 2 * moving._inner(shape_jet, lambda_field) / RAW_ENSTROPHY
    raw_stretching_rate = _real(exact._stretching_derivative(field, shape_jet))

    low_field = _fixed_low(field)
    low_nonlinear = _fixed_low(nonlinear)
    low_shape_jet = _fixed_low(shape_jet)
    kinetic_energy = Fraction(1, 2) * _l2_inner(low_field, low_field) / RAW_ENSTROPHY
    kinetic_energy_rate = _l2_inner(low_shape_jet, low_field) / RAW_ENSTROPHY
    raw_flux = _l2_inner(low_field, low_nonlinear)
    kinetic_gap = 2 * kinetic_energy - raw_flux / raw_stretching

    nonlinear_rate = exact._linearized_nonlinear(field, shape_jet)
    raw_flux_rate = _l2_inner(low_shape_jet, low_nonlinear) + _l2_inner(
        low_field,
        _fixed_low(nonlinear_rate),
    )
    kinetic_gap_rate = (
        2 * kinetic_energy_rate
        - raw_flux_rate / raw_stretching
        + raw_flux * raw_stretching_rate / raw_stretching**2
    )

    logarithmic_amplitude_rate = raw_stretching / RAW_ENSTROPHY - dissipation
    centered_logarithmic_rate = (
        logarithmic_amplitude_rate
        + raw_stretching_rate / raw_stretching
        + Fraction(1, 4) * dissipation_rate / dissipation
        + kinetic_gap_rate / kinetic_gap
    )
    return InitialJetLedger(
        index=index,
        base_factor=base_factor,
        high_factor=high_factor,
        raw_enstrophy=raw_enstrophy,
        dissipation=dissipation,
        third_moment=third_moment,
        raw_stretching=raw_stretching,
        nonlinear_palinstrophy_production=nonlinear_palinstrophy_production,
        dissipation_rate=dissipation_rate,
        raw_stretching_rate=raw_stretching_rate,
        kinetic_gap=kinetic_gap,
        kinetic_gap_rate=kinetic_gap_rate,
        centered_logarithmic_rate=centered_logarithmic_rate,
    )


def _stretching_efficiency_fourth(ledger: InitialJetLedger) -> Rational:
    raw_dissipation = RAW_ENSTROPHY * ledger.dissipation
    return ledger.raw_stretching**4 / (RAW_ENSTROPHY**3 * raw_dissipation**3)


def _polynomial_linear_coefficient(polynomial: ScalarPolynomial) -> Rational:
    odd_at_one = polynomial(Fraction(1)) - polynomial(Fraction(-1))
    odd_at_two = polynomial(Fraction(2)) - polynomial(Fraction(-2))
    return (8 * odd_at_one - odd_at_two) / 12


def _quadratic_linear_coefficient(polynomial: ScalarPolynomial) -> Rational:
    return (polynomial(Fraction(1)) - polynomial(Fraction(-1))) / 2


def _affine_state(field: ExactField, direction: ExactField, parameter: Rational) -> ExactField:
    return moving._add(field, moving._scale(direction, parameter))


def _stretching_polynomial(field: ExactField, direction: ExactField) -> ScalarPolynomial:
    def polynomial(parameter: Rational) -> Rational:
        varied = _affine_state(field, direction, parameter)
        return moving._inner(varied, exact._nonlinear(varied))

    return polynomial


def _low_flux_polynomial(field: ExactField, direction: ExactField) -> ScalarPolynomial:
    def polynomial(parameter: Rational) -> Rational:
        varied = _affine_state(field, direction, parameter)
        return _l2_inner(_fixed_low(varied), _fixed_low(exact._nonlinear(varied)))

    return polynomial


def _dissipation_polynomial(field: ExactField, direction: ExactField) -> ScalarPolynomial:
    def polynomial(parameter: Rational) -> Rational:
        varied = _affine_state(field, direction, parameter)
        return moving._inner(varied, moving._lambda(varied)) / RAW_ENSTROPHY

    return polynomial


def _h1_pointwise_upper(
    mass_squared: Rational,
    derivative_mass_squared: Rational,
    window_halfwidth: Rational,
) -> Rational:
    return mass_squared / window_halfwidth + 2 * window_halfwidth * derivative_mass_squared


def _p1_constant_from_temporal_bernstein(
    window_constant: Rational,
    bernstein_constant: Rational,
) -> Rational:
    return 1 / window_constant + 2 * window_constant * bernstein_constant**2


def test_pythagorean_high_wave_is_exactly_normalized_and_support_isolated() -> None:
    base = exact._witness_field()
    base_nonlinear = exact._nonlinear(base)

    assert moving._inner(base, base) == RAW_ENSTROPHY
    assert moving._inner(base, moving._lambda(base)) == 652
    assert moving._inner(moving._lambda(base), moving._lambda(base)) == 2580
    assert moving._inner(base, base_nonlinear) == 2
    assert moving._inner(base_nonlinear, moving._lambda(base)) == 6
    assert max(exact._mode_squared(mode) for mode in base_nonlinear) <= LOW_CUTOFF_SQUARED

    for index in (5, 10, 50):
        high = _high_wave(index)
        base_factor, high_factor = _factors(index)
        field = _mixed_raw_field(index)
        nonlinear = exact._nonlinear(field)

        assert _l2_inner(high, high) == RAW_ENSTROPHY
        assert exact._nonlinear(high) == {}
        assert moving._inner(field, field) == RAW_ENSTROPHY
        assert (index, 0, 0) not in nonlinear
        assert (-index, 0, 0) not in nonlinear
        assert _fixed_low(field) == moving._scale(base, base_factor)
        assert _fixed_low(nonlinear) == moving._scale(
            base_nonlinear,
            base_factor**2,
        )
        assert _l2_inner(_fixed_low(field), _fixed_low(nonlinear)) == 0
        assert base_factor**2 + index**2 * high_factor**2 == 1


def test_initial_derivatives_match_independent_exact_polynomial_coefficients() -> None:
    for index in (5, 10, 50):
        field = _mixed_raw_field(index)
        shape_jet = _raw_shape_jet(field)
        ledger = _initial_jet_ledger(index)

        nonlinear = exact._nonlinear(field)
        nonlinear_rate = exact._linearized_nonlinear(field, shape_jet)
        helper_flux_rate = _l2_inner(_fixed_low(shape_jet), _fixed_low(nonlinear)) + _l2_inner(
            _fixed_low(field),
            _fixed_low(nonlinear_rate),
        )

        assert (
            _polynomial_linear_coefficient(_stretching_polynomial(field, shape_jet))
            == ledger.raw_stretching_rate
        )
        assert (
            _polynomial_linear_coefficient(_low_flux_polynomial(field, shape_jet))
            == helper_flux_rate
        )
        assert (
            _quadratic_linear_coefficient(_dissipation_polynomial(field, shape_jet))
            == ledger.dissipation_rate
        )


def test_d_s_sigma_and_fixed_cutoff_gap_remain_uniform_along_the_family() -> None:
    ledgers = tuple(_initial_jet_ledger(index) for index in (5, 10, 50, 100, 1000))
    high_palinstrophy = tuple(ledger.index**4 * ledger.high_factor**2 for ledger in ledgers)

    assert all(ledger.dissipation < LOW_CUTOFF_SQUARED for ledger in ledgers)
    assert all(ledger.raw_stretching > 0 for ledger in ledgers)
    assert all(ledger.kinetic_gap > 0 for ledger in ledgers)
    assert all(_stretching_efficiency_fourth(ledger) > SIGMA_FOURTH_FLOOR for ledger in ledgers)
    assert all(value < 4 for value in high_palinstrophy)
    assert all(right > left for left, right in pairwise(high_palinstrophy))
    assert 4 - high_palinstrophy[-1] < Fraction(1, 100_000)
    assert abs(ledgers[-1].dissipation_rate / ledgers[-1].index ** 2 + 8) < Fraction(
        1,
        1_000,
    )

    with pytest.raises(ValidationError, match="dissipation formula"):
        InitialJetLedger.model_validate(
            ledgers[0].model_dump() | {"dissipation": ledgers[0].dissipation + 1}
        )


def test_fixed_centered_signal_has_an_unbounded_exact_logarithmic_initial_jet() -> None:
    ledgers = tuple(_initial_jet_ledger(index) for index in (50, 100, 200, 500, 1000))
    scaled_rates = tuple(ledger.centered_logarithmic_rate / ledger.index**2 for ledger in ledgers)
    errors = tuple(abs(rate - ASYMPTOTIC_LOG_DERIVATIVE) for rate in scaled_rates)
    pointwise_bernstein_ratios = tuple(
        abs(ledger.centered_logarithmic_rate) / LOW_CUTOFF_SQUARED for ledger in ledgers
    )

    assert all(rate < 0 for rate in scaled_rates)
    assert all(right < left for left, right in pairwise(errors))
    assert errors[-1] < Fraction(1, 1_000)
    assert all(right > left for left, right in pairwise(pointwise_bernstein_ratios))
    assert ledgers[0].centered_logarithmic_rate == Fraction(
        -128_127_200_874_614_224_604_291_146_450_987,
        536_037_559_449_160_954_408_479_785_928,
    )


def test_h1_in_time_plus_temporal_bernstein_implies_the_p1_shape() -> None:
    cutoff = Fraction(3)
    window_constant = Fraction(2, 3)
    bernstein_constant = Fraction(5, 4)
    mass_squared = Fraction(7, 11)
    window_halfwidth = window_constant / cutoff**2
    derivative_mass_squared = bernstein_constant**2 * cutoff**4 * mass_squared

    direct_bound = _h1_pointwise_upper(
        mass_squared,
        derivative_mass_squared,
        window_halfwidth,
    )
    p1_bound = (
        cutoff**2
        * _p1_constant_from_temporal_bernstein(
            window_constant,
            bernstein_constant,
        )
        * mass_squared
    )

    assert direct_bound == p1_bound
    assert _p1_constant_from_temporal_bernstein(
        window_constant,
        bernstein_constant,
    ) == Fraction(43, 12)


def test_proof_preserves_the_initial_jet_and_p1_truth_boundaries() -> None:
    proof = PROOF_PATH.read_text()
    required = (
        "a_n=(n^2-1)/(n^2+1)",
        "b_n=2/(n^2+1)",
        "D_n<9=q^2",
        "-84/331",
        "temporal Bernstein",
        "does not disprove P1",
        "initial jet",
        "does not solve Navier--Stokes regularity",
    )

    assert all(statement in proof for statement in required)
