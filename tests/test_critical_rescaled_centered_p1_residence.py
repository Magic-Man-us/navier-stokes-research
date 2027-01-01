from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_launch_positive_2d3c_forward_p1_obstruction as b38
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type PositiveInteger = Annotated[int, Field(ge=1)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type UnitLowerRational = Annotated[Fraction, Field(ge=1)]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "critical-rescaled-centered-p1-residence.md"
)


class CriticalRescalingLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cutoff_root: PositiveInteger
    physical_coefficient: PositiveRational
    enstrophy: PositiveRational
    palinstrophy: PositiveRational
    stretching: Rational
    low_energy: PositiveRational
    low_flux: Rational
    low_dissipation: PositiveRational
    scaled_coefficient: PositiveRational
    scaled_enstrophy: PositiveRational
    scaled_palinstrophy: PositiveRational
    scaled_stretching: Rational
    scaled_low_energy: PositiveRational
    scaled_low_flux: Rational
    scaled_low_dissipation: PositiveRational

    @model_validator(mode="after")
    def has_exact_critical_scaling(self) -> Self:
        root = self.cutoff_root
        cutoff = root**2
        if self.scaled_coefficient != self.physical_coefficient / root:
            raise ValueError("the rescaled nonlinear coefficient is inconsistent")
        if self.scaled_enstrophy != self.enstrophy:
            raise ValueError("the critical rescaling changed enstrophy")
        if self.scaled_palinstrophy != self.palinstrophy / cutoff**2:
            raise ValueError("the rescaled palinstrophy has the wrong cutoff power")
        if self.scaled_stretching != self.stretching / root**3:
            raise ValueError("the rescaled stretching has the wrong cutoff power")
        if self.scaled_low_energy != cutoff**2 * self.low_energy:
            raise ValueError("the rescaled low energy has the wrong cutoff power")
        if self.scaled_low_flux != root * self.low_flux:
            raise ValueError("the rescaled flux has the wrong cutoff power")
        if self.scaled_low_dissipation != self.low_dissipation:
            raise ValueError("the rescaled low dissipation changed")
        physical_bracket = 2 * self.stretching * self.low_energy / self.enstrophy - self.low_flux
        scaled_bracket = (
            2 * self.scaled_stretching * self.scaled_low_energy / self.scaled_enstrophy
            - self.scaled_low_flux
        )
        if scaled_bracket != root * physical_bracket:
            raise ValueError("the division-free bracket did not scale by sqrt(q)")
        physical_signal_fourth = self.palinstrophy * physical_bracket**4 / self.enstrophy**5
        scaled_signal_fourth = (
            self.scaled_palinstrophy * scaled_bracket**4 / self.scaled_enstrophy**5
        )
        if scaled_signal_fourth != physical_signal_fourth:
            raise ValueError("the critical signal is not invariant")
        if (
            self.scaled_coefficient * self.scaled_low_flux - self.scaled_low_dissipation
            != self.physical_coefficient * self.low_flux - self.low_dissipation
        ):
            raise ValueError("the rescaled local-energy identity is inconsistent")
        return self


class CenteredHistoryLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cutoff: PositiveInteger
    center_signal_squared: PositiveRational
    physical_history: PositiveRational
    scaled_history: PositiveRational
    p1_ratio: PositiveRational

    @model_validator(mode="after")
    def preserves_the_centered_ratio(self) -> Self:
        if self.scaled_history != self.cutoff**2 * self.physical_history:
            raise ValueError("the parabolic history has the wrong Jacobian")
        if self.p1_ratio != self.center_signal_squared / self.scaled_history:
            raise ValueError("the centered P1 ratio changed under rescaling")
        return self


class MinimalDyadicShellLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    eta: PositiveRational
    base_cutoff: PositiveInteger
    cutoff: PositiveInteger
    dissipation: UnitLowerRational
    rescaled_dissipation: PositiveRational

    @model_validator(mode="after")
    def is_the_minimal_eligible_scale(self) -> Self:
        ratio = self.cutoff
        while ratio > self.base_cutoff and ratio % 2 == 0:
            ratio //= 2
        if ratio != self.base_cutoff:
            raise ValueError("the cutoff is not in the dyadic bank")
        if self.cutoff**2 < self.eta**2 * self.dissipation:
            raise ValueError("the cutoff is not P2 eligible")
        if (
            self.cutoff > self.base_cutoff
            and (self.cutoff // 2) ** 2 >= self.eta**2 * self.dissipation
        ):
            raise ValueError("the dyadic predecessor is already eligible")
        if self.rescaled_dissipation != self.dissipation / self.cutoff**2:
            raise ValueError("the rescaled dissipation is inconsistent")
        if self.rescaled_dissipation > self.eta**-2:
            raise ValueError("the rescaled shell exceeds its upper endpoint")
        if (
            self.cutoff > self.base_cutoff
            and self.rescaled_dissipation <= Fraction(1, 4) * self.eta**-2
        ):
            raise ValueError("the rescaled shell lost predecessor minimality")
        return self


class PositiveMarginLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    dissipation_quarter: PositiveRational
    efficiency: PositiveRational
    gap: PositiveRational
    stretching: PositiveRational
    kinetic_delta: PositiveRational
    bracket: PositiveRational
    signal: PositiveRational

    @model_validator(mode="after")
    def has_the_intrinsic_center_margin(self) -> Self:
        dissipation = self.dissipation_quarter**4
        if self.stretching != self.efficiency * self.dissipation_quarter**3:
            raise ValueError("the stretching does not equal sigma d^(3/4)")
        if self.kinetic_delta != self.gap / dissipation:
            raise ValueError("the kinetic delta does not equal Gamma/d")
        if self.bracket != self.stretching * self.kinetic_delta:
            raise ValueError("the division-free bracket is inconsistent")
        if self.signal != self.dissipation_quarter * self.bracket:
            raise ValueError("the rescaled signal is inconsistent")
        if self.signal != self.efficiency * self.gap:
            raise ValueError("the intrinsic margin is not sigma times Gamma")
        return self


class EnergyCompatibleEscapeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    eta: PositiveRational
    cutoff: PositiveInteger
    kinetic_energy_cap: PositiveRational
    dissipation: PositiveRational
    amplitude_squared: PositiveRational
    alpha_squared: PositiveRational

    @model_validator(mode="after")
    def permits_rescaled_coefficient_escape(self) -> Self:
        if self.dissipation * self.eta**2 > self.cutoff**2:
            raise ValueError("the packet violates P2")
        if self.amplitude_squared > 2 * self.kinetic_energy_cap * self.dissipation:
            raise ValueError("the packet violates the physical energy ceiling")
        if self.alpha_squared != self.amplitude_squared / self.cutoff:
            raise ValueError("alpha squared is not c squared over q")
        return self


class RelativeBracketLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    center_rate_factor: PositiveRational
    center_energy: PositiveRational
    center_flux: Rational
    center_bracket: PositiveRational
    relative_rate_factor: PositiveRational
    energy_increment: Rational
    flux_increment: Rational
    later_bracket: PositiveRational

    @model_validator(mode="after")
    def eliminates_the_unbounded_center_energy(self) -> Self:
        if self.center_bracket != self.center_rate_factor * self.center_energy - self.center_flux:
            raise ValueError("the center bracket is inconsistent")
        later_rate_factor = self.relative_rate_factor * self.center_rate_factor
        direct_later_bracket = (
            later_rate_factor * (self.center_energy + self.energy_increment)
            - self.center_flux
            - self.flux_increment
        )
        relative_later_bracket = (
            self.relative_rate_factor * self.center_bracket
            + (self.relative_rate_factor - 1) * self.center_flux
            + later_rate_factor * self.energy_increment
            - self.flux_increment
        )
        if direct_later_bracket != relative_later_bracket:
            raise ValueError("the relative bracket identity lost a center-energy term")
        if self.later_bracket != direct_later_bracket:
            raise ValueError("the later bracket is inconsistent")
        return self


class CausalChainLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    depth: PositiveInteger
    heat_rate: PositiveRational
    window_constant: PositiveRational
    cutoff_squared: PositiveRational
    center_time: PositiveRational
    half_width: PositiveRational
    full_mass: PositiveRational
    exponential_free_peak_squared: PositiveRational
    exponential_free_ratio_lower: PositiveRational

    @model_validator(mode="after")
    def has_exact_peak_window_and_full_mass(self) -> Self:
        factorial = math.factorial(self.depth)
        expected_center = Fraction(self.depth, 1) / self.heat_rate
        expected_cutoff_squared = self.window_constant * self.heat_rate / self.depth
        expected_mass = _exponential_moment(2 * self.depth) / self.heat_rate / factorial**2
        expected_peak = Fraction(self.depth ** (2 * self.depth), factorial**2)
        expected_ratio = expected_peak / (expected_cutoff_squared * expected_mass)
        if self.center_time != expected_center:
            raise ValueError("the chain center is not at depth over heat rate")
        if self.cutoff_squared != expected_cutoff_squared:
            raise ValueError("the chain cutoff has the wrong depth scaling")
        if self.half_width != self.window_constant / self.cutoff_squared:
            raise ValueError("the centered window has the wrong half-width")
        if self.half_width != self.center_time:
            raise ValueError("the centered chain window does not begin at launch")
        if self.full_mass != expected_mass:
            raise ValueError("the chain full-history mass is inconsistent")
        if self.exponential_free_peak_squared != expected_peak:
            raise ValueError("the chain peak is missing a factorial")
        if self.exponential_free_ratio_lower != expected_ratio:
            raise ValueError("the chain lower ratio has the wrong inequality oracle")
        return self


def _exponential_moment(power: int) -> PositiveRational:
    moment = Fraction(1, 2)
    for exponent in range(1, power + 1):
        moment *= Fraction(exponent, 2)
    return moment


def _causal_chain_log_ratio(depth: PositiveInteger, window_constant: PositiveRational) -> float:
    return (
        -2 * depth
        + (2 * depth + 1) * math.log(depth)
        + (2 * depth + 1) * math.log(2)
        - math.lgamma(2 * depth + 1)
        - math.log(float(window_constant))
    )


def _critical_rescaling_packet(scaled_low_flux: Rational | None = None) -> CriticalRescalingLedger:
    launch = b38._ledger(20)
    root = 3
    cutoff = root**2
    expected_scaled_flux = root * launch.low_flux
    return CriticalRescalingLedger(
        cutoff_root=root,
        physical_coefficient=Fraction(6),
        enstrophy=launch.enstrophy,
        palinstrophy=launch.palinstrophy,
        stretching=launch.stretching,
        low_energy=launch.low_energy,
        low_flux=launch.low_flux,
        low_dissipation=Fraction(2),
        scaled_coefficient=Fraction(2),
        scaled_enstrophy=launch.enstrophy,
        scaled_palinstrophy=launch.palinstrophy / cutoff**2,
        scaled_stretching=launch.stretching / root**3,
        scaled_low_energy=cutoff**2 * launch.low_energy,
        scaled_low_flux=(expected_scaled_flux if scaled_low_flux is None else scaled_low_flux),
        scaled_low_dissipation=Fraction(2),
    )


def _causal_chain_packet(
    *,
    half_width: PositiveRational = Fraction(1, 3),
    full_mass_multiplier: PositiveRational = Fraction(1),
) -> CausalChainLedger:
    depth = 4
    heat_rate = Fraction(12)
    window_constant = Fraction(3)
    factorial = math.factorial(depth)
    full_mass = _exponential_moment(2 * depth) / heat_rate / factorial**2 * full_mass_multiplier
    peak = Fraction(depth ** (2 * depth), factorial**2)
    cutoff_squared = window_constant * heat_rate / depth
    return CausalChainLedger(
        depth=depth,
        heat_rate=heat_rate,
        window_constant=window_constant,
        cutoff_squared=cutoff_squared,
        center_time=Fraction(depth, 1) / heat_rate,
        half_width=half_width,
        full_mass=full_mass,
        exponential_free_peak_squared=peak,
        exponential_free_ratio_lower=peak / (cutoff_squared * full_mass),
    )


def test_exact_critical_rescaling_preserves_signal_and_energy_rate() -> None:
    packet = _critical_rescaling_packet()
    assert packet.scaled_coefficient == 2


def test_critical_rescaling_rejects_a_wrong_flux_power() -> None:
    launch = b38._ledger(20)
    with pytest.raises(ValueError, match="flux"):
        _critical_rescaling_packet(scaled_low_flux=9 * launch.low_flux)


@pytest.mark.parametrize("cutoff", [1, 9, 81, 729])
def test_parabolic_history_jacobian_cancels_the_cutoff(
    cutoff: PositiveInteger,
) -> None:
    packet = CenteredHistoryLedger(
        cutoff=cutoff,
        center_signal_squared=Fraction(5, 7),
        physical_history=Fraction(3, 11 * cutoff**2),
        scaled_history=Fraction(3, 11),
        p1_ratio=Fraction(55, 21),
    )
    assert packet.p1_ratio == Fraction(55, 21)


@pytest.mark.parametrize(
    "dissipation,cutoff,expected_rescaled",
    [
        (Fraction(1), 2, Fraction(1, 4)),
        (Fraction(5), 8, Fraction(5, 64)),
        (Fraction(17), 16, Fraction(17, 256)),
    ],
)
def test_minimal_dyadic_selector_lives_in_one_rescaled_shell(
    dissipation: UnitLowerRational,
    cutoff: PositiveInteger,
    expected_rescaled: PositiveRational,
) -> None:
    packet = MinimalDyadicShellLedger(
        eta=Fraction(2),
        base_cutoff=1,
        cutoff=cutoff,
        dissipation=dissipation,
        rescaled_dissipation=expected_rescaled,
    )
    assert packet.rescaled_dissipation <= Fraction(1, 4)
    assert packet.rescaled_dissipation > Fraction(1, 16)


@pytest.mark.parametrize(
    "dissipation,cutoff,error",
    [
        (Fraction(5), 6, "dyadic bank"),
        (Fraction(1), 8, "predecessor"),
    ],
)
def test_minimal_selector_rejects_nonbank_or_nonminimal_cutoffs(
    dissipation: UnitLowerRational,
    cutoff: PositiveInteger,
    error: str,
) -> None:
    with pytest.raises(ValueError, match=error):
        MinimalDyadicShellLedger(
            eta=Fraction(2),
            base_cutoff=1,
            cutoff=cutoff,
            dissipation=dissipation,
            rescaled_dissipation=dissipation / cutoff**2,
        )


def test_center_margin_is_exactly_sigma_times_gamma() -> None:
    packet = PositiveMarginLedger(
        dissipation_quarter=Fraction(1, 2),
        efficiency=Fraction(2),
        gap=Fraction(3),
        stretching=Fraction(1, 4),
        kinetic_delta=Fraction(48),
        bracket=Fraction(12),
        signal=Fraction(6),
    )
    assert packet.signal == packet.efficiency * packet.gap


def test_inconsistent_center_margin_is_rejected() -> None:
    with pytest.raises(ValueError, match="signal"):
        PositiveMarginLedger(
            dissipation_quarter=Fraction(1, 2),
            efficiency=Fraction(2),
            gap=Fraction(3),
            stretching=Fraction(1, 4),
            kinetic_delta=Fraction(48),
            bracket=Fraction(12),
            signal=Fraction(7),
        )


def test_energy_ceiling_still_allows_alpha_to_diverge() -> None:
    alpha_squares: list[Rational] = []
    for cutoff in (16, 64, 256):
        packet = EnergyCompatibleEscapeLedger(
            eta=Fraction(2),
            cutoff=cutoff,
            kinetic_energy_cap=Fraction(1),
            dissipation=Fraction(cutoff**2, 4),
            amplitude_squared=Fraction(cutoff**2, 2),
            alpha_squared=Fraction(cutoff, 2),
        )
        alpha_squares.append(packet.alpha_squared)
    assert alpha_squares == sorted(alpha_squares)
    assert alpha_squares[-1] > alpha_squares[0]


@pytest.mark.parametrize("center_energy", [Fraction(10), Fraction(1000), Fraction(100000)])
def test_relative_bracket_algebra_does_not_need_an_energy_upper_bound(
    center_energy: PositiveRational,
) -> None:
    center_flux = Fraction(2)
    center_bracket = center_energy - center_flux
    relative_rate = Fraction(99, 100)
    energy_increment = Fraction(-1, 100)
    flux_increment = Fraction(1, 100)
    later_bracket = (
        relative_rate * (center_energy + energy_increment) - center_flux - flux_increment
    )
    packet = RelativeBracketLedger(
        center_rate_factor=Fraction(1),
        center_energy=center_energy,
        center_flux=center_flux,
        center_bracket=center_bracket,
        relative_rate_factor=relative_rate,
        energy_increment=energy_increment,
        flux_increment=flux_increment,
        later_bracket=later_bracket,
    )
    assert packet.later_bracket > Fraction(9, 10) * packet.center_bracket


def test_causal_chain_reconstructs_recurrence_peak_window_and_mass() -> None:
    packet = _causal_chain_packet()
    for depth in range(1, 9):
        assert Fraction(depth, math.factorial(depth)) == Fraction(1, math.factorial(depth - 1))
        assert _exponential_moment(2 * depth) == Fraction(
            math.factorial(2 * depth), 2 ** (2 * depth + 1)
        )
    assert packet.half_width == packet.center_time
    assert packet.exponential_free_ratio_lower > packet.exponential_free_peak_squared


@pytest.mark.parametrize(
    "half_width,mass_multiplier,error",
    [
        (Fraction(2, 3), Fraction(1), "half-width"),
        (Fraction(1, 3), Fraction(2), "full-history mass"),
    ],
)
def test_causal_chain_rejects_wrong_window_or_mass(
    half_width: PositiveRational,
    mass_multiplier: PositiveRational,
    error: str,
) -> None:
    with pytest.raises(ValueError, match=error):
        _causal_chain_packet(
            half_width=half_width,
            full_mass_multiplier=mass_multiplier,
        )


def test_growing_depth_chain_has_sqrt_depth_ratio_growth() -> None:
    window_constant = Fraction(3, 2)
    normalized_ratios: list[float] = []
    for depth in (16, 64, 256, 1024):
        ratio = math.exp(_causal_chain_log_ratio(depth, window_constant))
        normalized_ratios.append(ratio / math.sqrt(depth))
    limit = 1 / (float(window_constant) * math.sqrt(math.pi))
    assert normalized_ratios == sorted(normalized_ratios)
    assert all(value < limit for value in normalized_ratios)
    assert normalized_ratios[-1] == pytest.approx(limit, rel=5e-4)


def test_proof_preserves_the_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    assert "fixed-density pairing" in proof
    assert "deliberately not the per-volume average" in proof
    assert "c_n/sqrt(q_n)->infinity" in proof
    assert "energy permits `alpha_n` to diverge" in proof
    assert "no upper bound for `E_1(0)` enters" in proof
    assert "uniform convergence in (31)" in proof
    assert "It is only a scalar oracle" in proof
    assert "No growing-depth Navier--Stokes chain" in proof
    assert "Clay solution" in proof
