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
type PositiveInteger = Annotated[int, Field(ge=5)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type CutoffSquared = Annotated[int, Field(ge=1)]
type ExactField = exact.ExactField

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b34-heat-layer-p1-closure.md"
RAW_BASE_L2 = Fraction(46)
RAW_BASE_ENSTROPHY = Fraction(168)
RAW_BASE_PALINSTROPHY = Fraction(652)
RAW_HIGH_NORM = Fraction(168)
LOW_ENERGY = Fraction(23)
LOW_CUTOFF_SQUARED = 9


class PhysicalScalars(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    enstrophy: PositiveRational
    palinstrophy: PositiveRational
    stretching: PositiveRational
    low_energy: PositiveRational
    low_flux: Rational

    @property
    def dissipation(self) -> Rational:
        return self.palinstrophy / self.enstrophy

    @property
    def kinetic_gap(self) -> Rational:
        return 2 * self.low_energy / self.enstrophy - self.low_flux / self.stretching

    @property
    def centered_bracket(self) -> Rational:
        return 2 * self.stretching * self.low_energy / self.enstrophy - self.low_flux

    @property
    def centered_signal_fourth(self) -> Rational:
        return self.palinstrophy * self.centered_bracket**4 / self.enstrophy**5


class DwellBounds(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    window_constant: PositiveRational
    cutoff: PositiveInteger
    signal_lower: PositiveRational
    signal_upper: PositiveRational
    reverse_holder_constant: PositiveRational

    @model_validator(mode="after")
    def has_exact_reverse_holder_constant(self) -> Self:
        expected = self.signal_upper**2 / (self.window_constant * self.signal_lower**2)
        if self.reverse_holder_constant != expected:
            raise ValueError("the reverse-Holder constant is inconsistent with the dwell bounds")
        return self


def _difference_from_base(index: PositiveInteger) -> ExactField:
    return moving._add(
        jet._mixed_raw_field(index),
        moving._scale(exact._witness_field(), Fraction(-1)),
    )


def _sharp_low(field: ExactField, cutoff_squared: CutoffSquared) -> ExactField:
    return {
        mode: coefficient
        for mode, coefficient in field.items()
        if exact._mode_squared(mode) <= cutoff_squared
    }


def _physical_scalars(
    field: ExactField,
    cutoff_squared: CutoffSquared = LOW_CUTOFF_SQUARED,
) -> PhysicalScalars:
    nonlinear = exact._nonlinear(field)
    low_field = _sharp_low(field, cutoff_squared)
    low_nonlinear = _sharp_low(nonlinear, cutoff_squared)
    return PhysicalScalars(
        enstrophy=moving._inner(field, field),
        palinstrophy=moving._inner(field, moving._lambda(field)),
        stretching=moving._inner(field, nonlinear),
        low_energy=Fraction(1, 2) * jet._l2_inner(low_field, low_field),
        low_flux=jet._l2_inner(low_field, low_nonlinear),
    )


def _ideal_heat_reference(index: PositiveInteger, damping: Rational) -> ExactField:
    _, high_factor = jet._factors(index)
    return moving._add(
        exact._witness_field(),
        moving._scale(jet._high_wave(index), high_factor * damping),
    )


@pytest.mark.parametrize("index", [5, 12, 100])
def test_exact_initial_norm_convergence(index: PositiveInteger) -> None:
    difference = _difference_from_base(index)
    denominator = index**2 + 1
    assert jet._l2_inner(difference, difference) == Fraction(856, denominator**2)
    assert moving._inner(difference, difference) == Fraction(672, denominator)

    field = jet._mixed_raw_field(index)
    base_factor, high_factor = jet._factors(index)
    assert moving._inner(field, field) == RAW_BASE_ENSTROPHY
    assert moving._inner(field, moving._lambda(field)) == (
        RAW_BASE_PALINSTROPHY * base_factor**2 + RAW_HIGH_NORM * index**4 * high_factor**2
    )
    assert moving._inner(field, moving._lambda(field)) < Fraction(1324)


@pytest.mark.parametrize("index,damping", [(5, Fraction()), (9, Fraction(1, 2)), (20, Fraction(1))])
def test_ideal_heat_reference_has_exact_support_separation(
    index: PositiveInteger,
    damping: Rational,
) -> None:
    scalars = _physical_scalars(_ideal_heat_reference(index, damping))
    _, high_factor = jet._factors(index)
    assert scalars.enstrophy == (
        RAW_BASE_ENSTROPHY + RAW_HIGH_NORM * index**2 * high_factor**2 * damping**2
    )
    assert scalars.palinstrophy == (
        RAW_BASE_PALINSTROPHY + RAW_HIGH_NORM * index**4 * high_factor**2 * damping**2
    )
    assert scalars.stretching == 2
    assert scalars.low_energy == LOW_ENERGY
    assert scalars.low_flux == 0
    assert scalars.kinetic_gap == 46 / scalars.enstrophy
    assert scalars.dissipation < 9


def test_exact_signal_profile_enters_the_asymptotic_regime() -> None:
    damping = Fraction(1, 2)
    target_fourth_power_ratio = Fraction(163, 331) + Fraction(168, 331) * damping**2
    errors: list[Rational] = []
    for index in (20, 80, 320):
        damped = _physical_scalars(_ideal_heat_reference(index, damping))
        launch = _physical_scalars(_ideal_heat_reference(index, Fraction(1)))
        ratio = damped.centered_signal_fourth / launch.centered_signal_fourth
        errors.append(abs(ratio - target_fourth_power_ratio))
    assert all(left > right for left, right in pairwise(errors))
    assert errors[-1] < Fraction(1, 5000)


def test_absolute_signal_value_fixes_every_power_and_factor() -> None:
    scalars = _physical_scalars(_ideal_heat_reference(9, Fraction(1, 2)))
    expected = scalars.palinstrophy * Fraction(92) ** 4 / scalars.enstrophy**9
    assert scalars.centered_signal_fourth == expected


def test_nonzero_low_flux_fixes_the_cross_multiplied_sign() -> None:
    scalars = _physical_scalars(exact._witness_field(), cutoff_squared=1)
    assert scalars.low_energy == 2
    assert scalars.low_flux == -2
    assert scalars.centered_bracket == Fraction(43, 21)


def test_uniform_dwell_bounds_imply_the_forward_p1_constant() -> None:
    packet = DwellBounds(
        window_constant=Fraction(3, 2),
        cutoff=7,
        signal_lower=Fraction(2),
        signal_upper=Fraction(5),
        reverse_holder_constant=Fraction(25, 6),
    )
    window_length = packet.window_constant / packet.cutoff**2
    integral_floor = window_length * packet.signal_lower**2
    assert (
        packet.reverse_holder_constant * packet.cutoff**2 * integral_floor == packet.signal_upper**2
    )


def test_proof_separates_family_closure_from_the_open_problem() -> None:
    proof = PROOF_PATH.read_text()
    assert "actual-trajectory decomposition" in proof
    assert "S_n=log n" in proof
    assert "forward endpoint estimate" in proof
    assert "does **not** prove P1 uniformly" in proof
    assert "does not prove\n  P1 for another family" in proof
    assert "Clay Millennium problem" in proof
