from __future__ import annotations

from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type PositiveInteger = Annotated[int, Field(ge=1)]
type FamilyIndex = Annotated[int, Field(ge=5)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "launch-positive-2d3c-forward-p1-obstruction.md"
)


class LaunchLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    index: FamilyIndex
    ell_squared: PositiveInteger
    high_kinetic_mass: PositiveRational
    enstrophy: PositiveRational
    palinstrophy: PositiveRational
    low_energy: PositiveRational
    stretching: PositiveRational
    low_flux: PositiveRational

    @model_validator(mode="after")
    def has_exact_2d3c_formulas(self) -> Self:
        index = self.index
        ell_squared = 2 * index**2 - 2 * index + 1
        if self.ell_squared != ell_squared:
            raise ValueError("the oblique high-mode eigenvalue is inconsistent")
        if self.high_kinetic_mass != Fraction(12 * index**2 - 4 * index + 2, index**6):
            raise ValueError("the high kinetic mass is inconsistent")
        if self.enstrophy != (
            2
            + Fraction(12, index**2)
            + Fraction(2 * ell_squared, index**4)
            + Fraction(2 * ell_squared**2, index**6)
        ):
            raise ValueError("the exact enstrophy is inconsistent")
        if self.palinstrophy != (
            26 + Fraction(2 * ell_squared**2, index**4) + Fraction(2 * ell_squared**3, index**6)
        ):
            raise ValueError("the exact palinstrophy is inconsistent")
        if self.low_energy != 1:
            raise ValueError("the fixed-cutoff energy changed")
        if self.stretching != Fraction(2 * (2 * index - 1), index**3):
            raise ValueError("the launch stretching is inconsistent")
        if self.low_flux != self.stretching / index**2:
            raise ValueError("the launch flux is inconsistent")
        return self

    @property
    def kinetic_gap(self) -> Rational:
        return 2 * self.low_energy / self.enstrophy - self.low_flux / self.stretching

    @property
    def centered_bracket(self) -> Rational:
        return self.stretching * self.kinetic_gap

    @property
    def centered_signal_fourth(self) -> PositiveRational:
        return self.palinstrophy * self.centered_bracket**4 / self.enstrophy**5


class ForwardEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    launch: LaunchLedger
    cutoff: PositiveInteger
    initial_square_lower: PositiveRational
    pointwise_square_coefficient: PositiveRational
    history_upper: PositiveRational
    ratio_lower: PositiveRational

    @model_validator(mode="after")
    def has_parabolic_decay_exponents(self) -> Self:
        if self.launch.centered_signal_fourth <= self.initial_square_lower**2:
            raise ValueError(
                "the exact launch signal does not imply the claimed square lower bound"
            )
        expected_history = self.pointwise_square_coefficient / self.launch.index**6
        if self.history_upper != expected_history:
            raise ValueError("the exponential history has the wrong parabolic power")
        expected_ratio = self.initial_square_lower / (self.cutoff**2 * self.history_upper)
        if self.ratio_lower != expected_ratio:
            raise ValueError("the forward-P1 ratio is inconsistent")
        return self


def _family_field(index: FamilyIndex) -> ExactField:
    field: ExactField = {}
    exact._set_hermitian_mode(
        field,
        (0, 1, 0),
        ((Fraction(1), Fraction()), exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN),
    )
    exact._set_hermitian_mode(
        field,
        (index, index, 0),
        (
            (Fraction(-1, index**2), Fraction()),
            (Fraction(1, index**2), Fraction()),
            (Fraction(1, index**2), Fraction()),
        ),
    )
    exact._set_hermitian_mode(
        field,
        (-index, 1 - index, 0),
        (
            (Fraction(), Fraction(index - 1, index**3)),
            (Fraction(), Fraction(-1, index**2)),
            (Fraction(), Fraction(-1, index**2)),
        ),
    )
    return field


def _high_part(field: ExactField) -> ExactField:
    return {mode: coefficient for mode, coefficient in field.items() if mode[0] != 0}


def _ledger(index: FamilyIndex, cutoff: PositiveInteger = 3) -> LaunchLedger:
    field = _family_field(index)
    nonlinear = exact._nonlinear(field)
    low_field = b37._sharp_low(field, cutoff)
    low_nonlinear = b37._sharp_low(nonlinear, cutoff)
    high = _high_part(field)
    return LaunchLedger(
        index=index,
        ell_squared=2 * index**2 - 2 * index + 1,
        high_kinetic_mass=jet._l2_inner(high, high),
        enstrophy=moving._inner(field, field),
        palinstrophy=moving._inner(field, moving._lambda(field)),
        low_energy=Fraction(1, 2) * jet._l2_inner(low_field, low_field),
        stretching=moving._inner(field, nonlinear),
        low_flux=jet._l2_inner(low_field, low_nonlinear),
    )


@pytest.mark.parametrize("index", [5, 13, 41])
def test_exact_family_is_real_transverse_2d3c_and_sublattice_closed(
    index: FamilyIndex,
) -> None:
    field = _family_field(index)
    assert any(coefficient[2] != exact.ZERO_GAUSSIAN for coefficient in field.values())
    for mode, coefficient in field.items():
        assert exact._vector_dot(exact._mode_vector(mode), coefficient) == exact.ZERO_GAUSSIAN
        assert field[exact._negate_mode(mode)] == exact._vector_conjugate(coefficient)
        assert mode[2] == 0
        assert mode[0] % index == 0

    nonlinear = exact._nonlinear(field)
    assert nonlinear
    assert all(mode[2] == 0 and mode[0] % index == 0 for mode in nonlinear)


@pytest.mark.parametrize("index", [5, 13, 41])
def test_exact_launch_ledger_has_positive_stretching_and_gap(index: FamilyIndex) -> None:
    ledger = _ledger(index)
    assert 2 < ledger.enstrophy < 3
    assert 26 < ledger.palinstrophy < 50
    assert ledger.palinstrophy / ledger.enstrophy < 25
    assert ledger.kinetic_gap > Fraction(47, 75)
    assert ledger.centered_bracket > Fraction(1, index**2)
    assert ledger.centered_signal_fourth > Fraction(26, 243 * index**8)
    assert ledger.centered_signal_fourth > Fraction(5, 27 * index**4) ** 2

    dissipation = ledger.palinstrophy / ledger.enstrophy
    normalized_gap = dissipation * ledger.kinetic_gap
    centered_rate = ledger.stretching * normalized_gap / ledger.palinstrophy
    assert ledger.enstrophy * centered_rate == ledger.centered_bracket
    assert dissipation * centered_rate**4 == ledger.centered_signal_fourth


def test_family_converges_strongly_in_inhomogeneous_h1() -> None:
    errors: list[Rational] = []
    for index in (5, 10, 20, 40):
        ledger = _ledger(index)
        h1_difference_squared = ledger.high_kinetic_mass + ledger.enstrophy - 2
        errors.append(h1_difference_squared)
        assert h1_difference_squared < Fraction(25, index**2)
        assert ledger.palinstrophy < 50
    assert all(left > right for left, right in pairwise(errors))


def test_absolute_launch_signal_fixes_every_factor_and_power() -> None:
    ledger = _ledger(5)
    assert ledger.enstrophy == Fraction(44162, 15625)
    assert ledger.palinstrophy == Fraction(628142, 15625)
    assert ledger.kinetic_gap == Fraction(368544, 552025)
    assert ledger.centered_bracket == Fraction(6633792, 69003125)
    assert ledger.centered_signal_fourth == Fraction(
        23759389272205021847055860367360000,
        1247867976408627875684848257060425517121,
    )


def test_low_flux_is_exactly_the_high_high_return() -> None:
    index = 13
    cutoff = 3
    field = _family_field(index)
    high = _high_part(field)
    assert exact._nonlinear(b37._sharp_low(field, cutoff)) == {}
    assert b37._sharp_low(exact._nonlinear(field), cutoff) == b37._sharp_low(
        exact._nonlinear(high),
        cutoff,
    )


def test_parabolic_decay_envelope_forces_quadratic_ratio_growth() -> None:
    index = 100
    cutoff = 7
    signal_coefficient = Fraction(11)
    packet = ForwardEnvelope(
        launch=_ledger(index),
        cutoff=cutoff,
        initial_square_lower=Fraction(5, 27 * index**4),
        pointwise_square_coefficient=signal_coefficient,
        history_upper=signal_coefficient / index**6,
        ratio_lower=Fraction(5 * index**2, 27 * cutoff**2 * signal_coefficient),
    )
    assert packet.ratio_lower > 1


def test_proof_preserves_the_endpoint_and_chart_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    assert "exactly the B30 signal" in proof
    assert "launch positivity plus full-window P2" in proof
    assert "not** refute B30's literal P1 statement" in proof
    assert "does not preserve\n  either sign" in proof
    assert "uniform `sigma_0>0`" in proof
    assert "Clay Millennium problem" in proof
