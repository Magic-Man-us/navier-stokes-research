from __future__ import annotations

from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_launch_positive_2d3c_forward_p1_obstruction as b38
import test_moving_normal_residual_sign_obstruction as moving
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type PositiveInteger = Annotated[int, Field(ge=1)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type FamilyIndex = b38.FamilyIndex

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "centered-p1-compact-core-exclusion.md"
)


class NormalizedScaleLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    amplitude: PositiveRational
    dissipation: PositiveRational
    efficiency: PositiveRational
    normalized_gap: PositiveRational
    signal: PositiveRational
    normalized_bracket: PositiveRational
    physical_enstrophy: PositiveRational
    physical_palinstrophy: PositiveRational
    physical_stretching: PositiveRational
    physical_bracket: PositiveRational
    physical_signal_fourth: PositiveRational

    @model_validator(mode="after")
    def has_exact_normalization_and_scaling(self) -> Self:
        if self.signal != self.efficiency * self.normalized_gap:
            raise ValueError("the normalized signal is not sigma times Gamma")
        if self.dissipation * self.normalized_bracket**4 != self.signal**4:
            raise ValueError("the normalized bracket is missing a dissipation factor")
        if self.physical_enstrophy != self.amplitude**2:
            raise ValueError("the physical enstrophy has the wrong amplitude power")
        if self.physical_palinstrophy != self.amplitude**2 * self.dissipation:
            raise ValueError("the physical palinstrophy has the wrong amplitude power")
        if self.physical_stretching**4 != (
            self.efficiency**4 * (self.physical_enstrophy * self.physical_palinstrophy) ** 3
        ):
            raise ValueError("the physical efficiency identity is inconsistent")
        if self.physical_bracket != self.amplitude**3 * self.normalized_bracket:
            raise ValueError("the physical bracket has the wrong amplitude power")
        if self.physical_signal_fourth != (
            self.physical_palinstrophy * self.physical_bracket**4 / self.physical_enstrophy**5
        ):
            raise ValueError("the physical division-free signal is inconsistent")
        if self.physical_signal_fourth != (self.amplitude * self.signal) ** 4:
            raise ValueError("the P1 signal did not scale linearly")
        return self


class EnergyEligibleCenter(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    kinetic_energy_cap: PositiveRational
    dissipation: PositiveRational
    amplitude_squared: PositiveRational
    cutoff: PositiveInteger
    eta: PositiveRational

    @model_validator(mode="after")
    def satisfies_energy_and_p2_bounds(self) -> Self:
        if self.amplitude_squared > 2 * self.kinetic_energy_cap * self.dissipation:
            raise ValueError("the amplitude exceeds the Fourier energy bound")
        if self.dissipation * self.eta**2 > self.cutoff**2:
            raise ValueError("the center violates P2")
        return self


class CompactCoreWindowLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    common_forward_time: PositiveRational
    window_constant: PositiveRational
    cutoff_ceiling: PositiveInteger
    cutoff: PositiveInteger
    center_signal_upper: PositiveRational
    dwell_signal_lower: PositiveRational
    common_interval: PositiveRational
    p1_constant: PositiveRational

    @model_validator(mode="after")
    def has_exact_common_interval_and_p1_constant(self) -> Self:
        if self.cutoff > self.cutoff_ceiling:
            raise ValueError("the cutoff exceeds the compact-core ceiling")
        expected_interval = min(
            self.common_forward_time,
            self.window_constant / self.cutoff_ceiling**2,
        )
        if self.common_interval != expected_interval:
            raise ValueError("the common interval does not fit every right half-window")
        if self.common_interval > self.window_constant / self.cutoff**2:
            raise ValueError("the common interval exceeds this member's right half-window")
        expected_p1_constant = self.center_signal_upper**2 / (
            self.common_interval * self.dwell_signal_lower**2
        )
        if self.p1_constant != expected_p1_constant:
            raise ValueError("the compact-core P1 constant is inconsistent")
        return self


def _minimal_dyadic_cutoff(
    dissipation: PositiveRational,
    eta: PositiveRational,
    base_cutoff: PositiveInteger = 1,
) -> PositiveInteger:
    cutoff = base_cutoff
    while cutoff**2 < eta**2 * dissipation:
        cutoff *= 2
    return cutoff


def _b38_normalized_margins(index: FamilyIndex) -> tuple[Rational, Rational, Rational]:
    ledger = b38._ledger(index)
    dissipation = ledger.palinstrophy / ledger.enstrophy
    normalized_gap = dissipation * ledger.kinetic_gap
    efficiency_fourth = ledger.stretching**4 / (ledger.enstrophy * ledger.palinstrophy) ** 3
    normalized_signal_fourth = ledger.centered_signal_fourth / ledger.enstrophy**2
    return normalized_gap, efficiency_fourth, normalized_signal_fourth


def test_exact_amplitude_normalization_preserves_the_p1_ratio_signal() -> None:
    packet = NormalizedScaleLedger(
        amplitude=Fraction(3),
        dissipation=Fraction(16),
        efficiency=Fraction(2, 5),
        normalized_gap=Fraction(7, 3),
        signal=Fraction(14, 15),
        normalized_bracket=Fraction(7, 15),
        physical_enstrophy=Fraction(9),
        physical_palinstrophy=Fraction(144),
        physical_stretching=Fraction(432, 5),
        physical_bracket=Fraction(63, 5),
        physical_signal_fourth=Fraction(14, 5) ** 4,
    )
    assert packet.physical_signal_fourth / packet.amplitude**4 == packet.signal**4


def test_energy_ceiling_and_p2_bound_amplitude_on_a_fixed_cutoff() -> None:
    packet = EnergyEligibleCenter(
        kinetic_energy_cap=Fraction(3),
        dissipation=Fraction(16),
        amplitude_squared=Fraction(81),
        cutoff=8,
        eta=Fraction(2),
    )
    assert packet.amplitude_squared <= 2 * packet.kinetic_energy_cap * packet.dissipation
    assert packet.dissipation <= (Fraction(packet.cutoff) / packet.eta) ** 2


@pytest.mark.parametrize(
    "amplitude_squared,dissipation",
    [
        (Fraction(97), Fraction(16)),
        (Fraction(81), Fraction(17)),
    ],
)
def test_energy_or_p2_violations_are_rejected(
    amplitude_squared: PositiveRational,
    dissipation: PositiveRational,
) -> None:
    with pytest.raises(ValueError):
        EnergyEligibleCenter(
            kinetic_energy_cap=Fraction(3),
            dissipation=dissipation,
            amplitude_squared=amplitude_squared,
            cutoff=8,
            eta=Fraction(2),
        )


def test_nonlinear_parameter_difference_keeps_the_coefficient_forcing() -> None:
    left_field = b38._family_field(7)
    right_field = b38._family_field(9)
    left_coefficient = Fraction(3, 2)
    right_coefficient = Fraction(2, 3)
    left = moving._add(
        moving._scale(exact._nonlinear(left_field), left_coefficient),
        moving._scale(exact._nonlinear(right_field), -right_coefficient),
    )
    right = moving._add(
        moving._scale(
            moving._add(
                exact._nonlinear(left_field),
                moving._scale(exact._nonlinear(right_field), Fraction(-1)),
            ),
            left_coefficient,
        ),
        moving._scale(
            exact._nonlinear(right_field),
            left_coefficient - right_coefficient,
        ),
    )
    assert left == right


@pytest.mark.parametrize(
    "dissipation,eta,expected",
    [
        (Fraction(1, 100), Fraction(1), 1),
        (Fraction(1), Fraction(2), 2),
        (Fraction(5), Fraction(1), 4),
        (Fraction(4), Fraction(2), 4),
        (Fraction(16), Fraction(2), 8),
        (Fraction(64), Fraction(2), 16),
    ],
)
def test_minimal_dyadic_selector_is_equivalent_to_dissipation_escape(
    dissipation: PositiveRational,
    eta: PositiveRational,
    expected: PositiveInteger,
) -> None:
    cutoff = _minimal_dyadic_cutoff(dissipation, eta)
    assert cutoff == expected
    assert eta**2 * dissipation <= cutoff**2
    assert cutoff**2 < 4 * eta**2 * dissipation or cutoff == 1
    if cutoff > 1:
        assert (cutoff // 2) ** 2 < eta**2 * dissipation


@pytest.mark.parametrize("cutoff", [1, 8])
def test_compact_core_constant_uses_one_interval_for_every_cutoff(
    cutoff: PositiveInteger,
) -> None:
    packet = CompactCoreWindowLedger(
        common_forward_time=Fraction(1, 20),
        window_constant=Fraction(2),
        cutoff_ceiling=8,
        cutoff=cutoff,
        center_signal_upper=Fraction(3),
        dwell_signal_lower=Fraction(1, 2),
        common_interval=Fraction(1, 32),
        p1_constant=Fraction(1152),
    )
    dwell_mass_lower = packet.common_interval * packet.dwell_signal_lower**2
    assert packet.common_interval <= packet.window_constant / packet.cutoff**2
    assert packet.p1_constant * packet.cutoff**2 * dwell_mass_lower >= packet.center_signal_upper**2


@pytest.mark.parametrize("wrong_interval", [Fraction(1, 20), Fraction(1, 4)])
def test_compact_core_rejects_max_or_linear_cutoff_window(
    wrong_interval: PositiveRational,
) -> None:
    with pytest.raises(ValueError, match="common interval"):
        CompactCoreWindowLedger(
            common_forward_time=Fraction(1, 20),
            window_constant=Fraction(2),
            cutoff_ceiling=8,
            cutoff=8,
            center_signal_upper=Fraction(3),
            dwell_signal_lower=Fraction(1, 2),
            common_interval=wrong_interval,
            p1_constant=Fraction(1152),
        )


def test_b38_realizes_signal_margin_escape_with_other_core_data_bounded() -> None:
    gap_errors: list[Rational] = []
    efficiency_errors: list[Rational] = []
    signal_errors: list[Rational] = []
    for index in (80, 640, 5120):
        gap, efficiency_fourth, signal_fourth = _b38_normalized_margins(index)
        gap_errors.append(abs(gap - 25))
        efficiency_errors.append(abs(index**8 * efficiency_fourth - Fraction(4, 15625)))
        signal_errors.append(abs(index**8 * signal_fourth - 100))
    assert all(left > right for left, right in pairwise(gap_errors))
    assert all(left > right for left, right in pairwise(efficiency_errors))
    assert all(left > right for left, right in pairwise(signal_errors))
    assert gap_errors[-1] < Fraction(1, 20)
    assert efficiency_errors[-1] < Fraction(1, 100000)
    assert signal_errors[-1] < Fraction(1, 10)


def test_proof_keeps_every_escape_channel_and_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    assert "fixed amplitude normalization, not a Navier--Stokes scaling symmetry" in proof
    assert "including the heat limit `c=0`" in proof
    assert "Only the right half of the centered window is needed" in proof
    assert "q_n+c_n+D_n+mu_n^(-1) ->infinity" in proof
    assert "over-resolution, not normalized-`H^2` loss" in proof
    assert "Without a common energy ceiling" in proof
    assert "No centered counterexample" in proof
    assert "Clay solution" in proof
