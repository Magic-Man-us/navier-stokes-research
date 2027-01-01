from __future__ import annotations

from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type PositiveInteger = Annotated[int, Field(ge=1)]
type PlanarIndex = Annotated[int, Field(ge=5)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "h1-compact-h2-bounded-p1-neighborhood.md"
)


class PlanarLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    index: PlanarIndex
    ell_squared: PositiveInteger
    enstrophy: PositiveRational
    palinstrophy: PositiveRational
    low_energy: PositiveRational
    stretching: Rational
    low_flux: PositiveRational
    high_kinetic_mass: PositiveRational

    @model_validator(mode="after")
    def has_exact_planar_formulas(self) -> Self:
        index = self.index
        ell_squared = 2 * index**2 - 2 * index + 1
        if self.ell_squared != ell_squared:
            raise ValueError("the oblique high-mode eigenvalue is inconsistent")
        if self.enstrophy != 2 + Fraction(8, index**2) + Fraction(2 * ell_squared**2, index**6):
            raise ValueError("the exact enstrophy formula is inconsistent")
        if self.palinstrophy != 18 + Fraction(2 * ell_squared**3, index**6):
            raise ValueError("the exact palinstrophy formula is inconsistent")
        if self.low_energy != 1 or self.stretching != 0:
            raise ValueError("the planar low energy or stretching changed")
        if self.low_flux != Fraction(2 * (2 * index - 1), index**5):
            raise ValueError("the exact low-flux return is inconsistent")
        expected_mass = Fraction(4, index**4) + Fraction(2 * ell_squared, index**6)
        if self.high_kinetic_mass != expected_mass:
            raise ValueError("the nonzero-x kinetic mass is inconsistent")
        return self

    @property
    def centered_signal_fourth(self) -> PositiveRational:
        bracket = -self.low_flux
        return self.palinstrophy * bracket**4 / self.enstrophy**5


class DwellPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cutoff: PositiveInteger
    window_constant: PositiveRational
    signal_lower: PositiveRational
    signal_upper: PositiveRational
    forward_constant: PositiveRational
    centered_constant: PositiveRational

    @model_validator(mode="after")
    def has_exact_p1_constants(self) -> Self:
        ratio = self.signal_upper**2 / (self.window_constant * self.signal_lower**2)
        if self.forward_constant != ratio or self.centered_constant != ratio / 2:
            raise ValueError("the P1 constants are inconsistent with the dwell packet")
        return self


def _real_vector(
    first: Rational, second: Rational, third: Rational = Fraction()
) -> exact.ExactVector:
    return (first, Fraction()), (second, Fraction()), (third, Fraction())


def _imaginary_vector(
    first: Rational,
    second: Rational,
    third: Rational = Fraction(),
) -> exact.ExactVector:
    return (Fraction(), first), (Fraction(), second), (Fraction(), third)


def _planar_field(index: PlanarIndex) -> ExactField:
    field: ExactField = {}
    exact._set_hermitian_mode(field, (0, 1, 0), _real_vector(Fraction(1), Fraction()))
    exact._set_hermitian_mode(
        field,
        (index, index, 0),
        _real_vector(Fraction(-1, index**2), Fraction(1, index**2)),
    )
    exact._set_hermitian_mode(
        field,
        (-index, 1 - index, 0),
        _imaginary_vector(Fraction(index - 1, index**3), Fraction(-1, index**2)),
    )
    return field


def _sharp_low(field: ExactField, cutoff: PositiveInteger) -> ExactField:
    cutoff_squared = cutoff**2
    return {
        mode: coefficient
        for mode, coefficient in field.items()
        if exact._mode_squared(mode) <= cutoff_squared
    }


def _high_part(field: ExactField) -> ExactField:
    return {mode: coefficient for mode, coefficient in field.items() if mode[0] != 0}


def _ledger(index: PlanarIndex, cutoff: PositiveInteger = 3) -> PlanarLedger:
    field = _planar_field(index)
    nonlinear = exact._nonlinear(field)
    low_field = _sharp_low(field, cutoff)
    low_nonlinear = _sharp_low(nonlinear, cutoff)
    high = _high_part(field)
    return PlanarLedger(
        index=index,
        ell_squared=2 * index**2 - 2 * index + 1,
        enstrophy=moving._inner(field, field),
        palinstrophy=moving._inner(field, moving._lambda(field)),
        low_energy=Fraction(1, 2) * jet._l2_inner(low_field, low_field),
        stretching=moving._inner(field, nonlinear),
        low_flux=jet._l2_inner(low_field, low_nonlinear),
        high_kinetic_mass=jet._l2_inner(high, high),
    )


@pytest.mark.parametrize("index", [5, 13, 41])
def test_exact_planar_field_is_transverse_real_and_sublattice_closed(index: PlanarIndex) -> None:
    field = _planar_field(index)
    for mode, coefficient in field.items():
        assert exact._vector_dot(exact._mode_vector(mode), coefficient) == exact.ZERO_GAUSSIAN
        assert field[exact._negate_mode(mode)] == exact._vector_conjugate(coefficient)
        assert mode[2] == 0
        assert coefficient[2] == exact.ZERO_GAUSSIAN
        assert mode[0] % index == 0

    nonlinear = exact._nonlinear(field)
    assert nonlinear
    assert all(mode[2] == 0 and mode[0] % index == 0 for mode in nonlinear)
    assert all(coefficient[2] == exact.ZERO_GAUSSIAN for coefficient in nonlinear.values())


@pytest.mark.parametrize("index", [5, 13, 41])
def test_exact_planar_scalar_ledger(index: PlanarIndex) -> None:
    ledger = _ledger(index)
    assert 2 < ledger.enstrophy < 3
    assert 18 < ledger.palinstrophy < 34
    assert ledger.low_flux >= Fraction(2, index**4)
    assert ledger.centered_signal_fourth >= Fraction(32, 27 * index**16)


def test_planar_family_converges_in_h1_with_a_uniform_h2_cap() -> None:
    errors: list[Rational] = []
    for index in (5, 10, 20, 40):
        ledger = _ledger(index)
        errors.append(ledger.enstrophy - 2)
        assert ledger.palinstrophy < 34
        assert ledger.high_kinetic_mass < Fraction(8, index**4)
    assert all(left > right for left, right in pairwise(errors))
    assert errors[-1] < Fraction(1, 100)


def test_absolute_initial_signal_fixes_every_factor_and_power() -> None:
    ledger = _ledger(5)
    assert ledger.centered_signal_fourth == Fraction(
        1768044375,
        6271155999662664016,
    )


def test_low_flux_is_an_exact_high_high_return() -> None:
    index = 13
    cutoff = 3
    field = _planar_field(index)
    high = _high_part(field)
    assert exact._nonlinear(_sharp_low(field, cutoff)) == {}
    assert _sharp_low(exact._nonlinear(field), cutoff) == _sharp_low(
        exact._nonlinear(high),
        cutoff,
    )


def test_dwell_packet_fixes_forward_and_centered_p1_constants() -> None:
    packet = DwellPacket(
        cutoff=7,
        window_constant=Fraction(3, 2),
        signal_lower=Fraction(2),
        signal_upper=Fraction(5),
        forward_constant=Fraction(25, 6),
        centered_constant=Fraction(25, 12),
    )
    forward_length = packet.window_constant / packet.cutoff**2
    centered_length = 2 * forward_length
    assert packet.forward_constant * packet.cutoff**2 * forward_length * packet.signal_lower**2 == (
        packet.signal_upper**2
    )
    assert (
        packet.centered_constant * packet.cutoff** 2 * centered_length * packet.signal_lower** 2
        == (packet.signal_upper**2)
    )


def test_proof_records_the_compactness_gain_and_sharp_boundary() -> None:
    proof = PROOF_PATH.read_text()
    assert "There is no claim of strong `H^2` convergence" in proof
    assert "The constant may grow with `q`" in proof
    assert "positive chart and P2" in proof
    assert "ratio diverges at least quadratically" in proof
    assert "not a counterexample to B30" in proof
    assert "Clay Millennium problem" in proof
