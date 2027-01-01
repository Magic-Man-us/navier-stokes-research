from __future__ import annotations

from fractions import Fraction
from math import cosh, isclose, tanh
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(ge=1)]
type Mode = exact.Mode
type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "physical-ratio-parabolic-morrey-frontier.md"
)


class PhysicalRatioPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    viscosity: PositiveRational
    amplitude: PositiveRational
    enstrophy_squared: PositiveRational
    physical_palinstrophy: PositiveRational
    physical_stretching: PositiveRational
    weighted_energy: Rational
    weighted_viscous_term: Rational
    weighted_flux: Rational
    weighted_energy_rate: Rational
    enstrophy_rate: Rational
    dissipation_fourth_root: PositiveRational
    stretching_efficiency: PositiveRational

    @model_validator(mode="after")
    def satisfies_physical_scalings_and_balances(self) -> Self:
        if self.enstrophy_squared != self.amplitude**2:
            raise ValueError("the physical amplitude must be the enstrophy norm")
        if self.physical_palinstrophy != (self.enstrophy_squared * self.dissipation_fourth_root**4):
            raise ValueError("the physical palinstrophy scaling is inconsistent")
        if self.physical_stretching != (
            self.amplitude**3 * self.stretching_efficiency * self.dissipation_fourth_root**3
        ):
            raise ValueError("the physical stretching scaling is inconsistent")
        if self.weighted_energy_rate != (
            self.weighted_flux - self.viscosity * self.weighted_viscous_term
        ):
            raise ValueError("the weighted physical energy balance is inconsistent")
        if self.enstrophy_rate != 2 * (
            self.physical_stretching - self.viscosity * self.physical_palinstrophy
        ):
            raise ValueError("the physical enstrophy balance is inconsistent")
        return self


class SpikePacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    amplitude: PositiveInteger
    window_halfwidth: PositiveRational


class ParabolicMorreyPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    reverse_holder_constant: PositiveRational
    window_halfwidth: PositiveRational
    morrey_mass_squared: NonnegativeRational
    pointwise_squared: NonnegativeRational

    @model_validator(mode="after")
    def satisfies_reverse_holder_bound(self) -> Self:
        if self.pointwise_squared > _pointwise_bound_from_morrey(self):
            raise ValueError("the pointwise value exceeds the parabolic Morrey bound")
        return self


class EnergyHistoryPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    viscosity: PositiveRational
    stretching_constant: PositiveRational
    initial_kinetic_energy: PositiveRational
    critical_l4_history: NonnegativeRational


def _physical_centered_residual(packet: PhysicalRatioPacket) -> Rational:
    x = packet.enstrophy_squared
    return 2 * packet.physical_stretching * packet.weighted_energy / (
        packet.viscosity * x**2
    ) - packet.weighted_flux / (packet.viscosity * x)


def _physical_kinetic_gap(packet: PhysicalRatioPacket) -> Rational:
    x = packet.enstrophy_squared
    return (
        2 * packet.physical_palinstrophy * packet.weighted_energy / x** 2
        - packet.physical_palinstrophy * packet.weighted_flux / (x * packet.physical_stretching)
    )


def _centered_residual_from_differentiated_quotient(
    packet: PhysicalRatioPacket,
) -> Rational:
    x = packet.enstrophy_squared
    normalized_energy = packet.weighted_energy / x
    normalized_dissipation = packet.physical_palinstrophy / x
    normalized_viscous_term = packet.weighted_viscous_term / x
    normalized_energy_rate = packet.weighted_energy_rate / (
        packet.viscosity * x
    ) - packet.weighted_energy * packet.enstrophy_rate / (packet.viscosity * x**2)
    return (
        2 * normalized_dissipation * normalized_energy
        - normalized_viscous_term
        - normalized_energy_rate
    )


def _kinetic_gap_from_normalized_shapes(packet: PhysicalRatioPacket) -> Rational:
    x = packet.enstrophy_squared
    normalized_energy = packet.weighted_energy / x
    normalized_dissipation = packet.physical_palinstrophy / x
    shape_stretching = packet.physical_stretching / packet.amplitude**3
    shape_flux = packet.weighted_flux / packet.amplitude**3
    return normalized_dissipation * (2 * normalized_energy - shape_flux / shape_stretching)


def _quotient_signal(packet: PhysicalRatioPacket) -> Rational:
    return (
        packet.dissipation_fourth_root
        * _physical_centered_residual(packet)
        / _physical_kinetic_gap(packet)
    )


def _intrinsic_quotient_signal(packet: PhysicalRatioPacket) -> Rational:
    return packet.amplitude * packet.stretching_efficiency / packet.viscosity


def _amplitude_from_quotient(packet: PhysicalRatioPacket) -> Rational:
    return packet.viscosity * _quotient_signal(packet) / packet.stretching_efficiency


def _covering(field: ExactField, dilation: PositiveInteger) -> ExactField:
    return {
        (dilation * mode[0], dilation * mode[1], dilation * mode[2]): exact._vector_scale(
            coefficient,
            (Fraction(1, dilation), Fraction()),
        )
        for mode, coefficient in field.items()
    }


def _scale_field(field: ExactField, scalar: Rational) -> ExactField:
    return {
        mode: exact._vector_scale(coefficient, (scalar, Fraction()))
        for mode, coefficient in field.items()
    }


def _sharp_low(field: ExactField, cutoff_squared: int) -> ExactField:
    return {
        mode: coefficient
        for mode, coefficient in field.items()
        if exact._mode_squared(mode) <= cutoff_squared
    }


def _spike_cutoff(packet: SpikePacket) -> int:
    return packet.amplitude**2


def _spike_global_l2_squared(packet: SpikePacket) -> Rational:
    return Fraction(2, packet.amplitude**2)


def _gap_scaled_l2_squared(packet: SpikePacket, gap: PositiveRational) -> Rational:
    return gap**2 * _spike_global_l2_squared(packet)


def _sech(value: float) -> float:
    return 1 / cosh(value)


def _p1_ratio_at_scaled_time(scaled_time: float, window_halfwidth: float) -> float:
    local_integral = tanh(scaled_time + window_halfwidth) - tanh(scaled_time - window_halfwidth)
    return _sech(scaled_time) ** 2 / local_integral


def _p1_sharp_constant(window_halfwidth: float) -> float:
    return 1 / (2 * tanh(window_halfwidth))


def _pointwise_bound_from_morrey(packet: ParabolicMorreyPacket) -> Rational:
    return packet.reverse_holder_constant * packet.morrey_mass_squared


def _morrey_bound_from_pointwise(
    pointwise_squared: NonnegativeRational,
    window_halfwidth: PositiveRational,
) -> Rational:
    return 2 * window_halfwidth * pointwise_squared


def _centered_window_is_admissible(
    interval_start: Rational,
    interval_end: Rational,
    center: Rational,
    cutoff: PositiveRational,
    window_halfwidth: PositiveRational,
) -> bool:
    radius = window_halfwidth / cutoff**2
    return interval_start <= center - radius and center + radius <= interval_end


def _point_lies_in_centered_window(
    center: Rational,
    point: Rational,
    cutoff: PositiveRational,
    window_halfwidth: PositiveRational,
) -> bool:
    return abs(point - center) <= window_halfwidth / cutoff**2


def _global_q_l2_bound(packet: EnergyHistoryPacket) -> Rational:
    return packet.stretching_constant**2 * packet.initial_kinetic_energy / packet.viscosity**2


def _critical_log_amplitude_growth(packet: EnergyHistoryPacket) -> Rational:
    return Fraction(27, 256) * packet.critical_l4_history


def _critical_polynomial(signal: Rational, dissipation_fourth_root: Rational) -> Rational:
    return signal * dissipation_fourth_root**3 - dissipation_fourth_root**4


def test_physical_centered_identity_and_amplitude_substitution_are_exact() -> None:
    packet = PhysicalRatioPacket(
        viscosity=Fraction(2),
        amplitude=Fraction(3),
        enstrophy_squared=Fraction(9),
        physical_palinstrophy=Fraction(144),
        physical_stretching=Fraction(216),
        weighted_energy=Fraction(6),
        weighted_viscous_term=Fraction(4),
        weighted_flux=Fraction(20),
        weighted_energy_rate=Fraction(12),
        enstrophy_rate=Fraction(-144),
        dissipation_fourth_root=Fraction(2),
        stretching_efficiency=Fraction(1),
    )
    residual = _physical_centered_residual(packet)
    gap = _physical_kinetic_gap(packet)

    assert residual == Fraction(134, 9)
    assert gap == Fraction(536, 27)
    assert residual == _centered_residual_from_differentiated_quotient(packet)
    assert gap == _kinetic_gap_from_normalized_shapes(packet)
    assert packet.enstrophy_squared * residual == (
        2
        * packet.physical_stretching
        * packet.weighted_energy
        / (packet.viscosity * packet.enstrophy_squared)
        - packet.weighted_flux / packet.viscosity
    )
    assert packet.enstrophy_squared * gap == (
        2 * packet.physical_palinstrophy * packet.weighted_energy / packet.enstrophy_squared
        - packet.physical_palinstrophy * packet.weighted_flux / packet.physical_stretching
    )
    assert residual == (
        packet.physical_stretching * gap / (packet.viscosity * packet.physical_palinstrophy)
    )
    assert _quotient_signal(packet) == Fraction(3, 2)
    assert _quotient_signal(packet) == _intrinsic_quotient_signal(packet)
    assert _amplitude_from_quotient(packet) == packet.amplitude

    with pytest.raises(ValidationError, match="weighted physical energy"):
        PhysicalRatioPacket.model_validate(
            packet.model_dump() | {"weighted_energy_rate": Fraction(13)}
        )

    signed_packet = PhysicalRatioPacket.model_validate(
        packet.model_dump()
        | {
            "weighted_energy": Fraction(-6),
            "weighted_viscous_term": Fraction(-4),
            "weighted_energy_rate": Fraction(28),
        }
    )
    assert signed_packet.weighted_energy < 0
    assert signed_packet.weighted_viscous_term < 0

    zero_gap_packet = PhysicalRatioPacket.model_validate(
        packet.model_dump()
        | {
            "weighted_flux": Fraction(288),
            "weighted_energy_rate": Fraction(280),
        }
    )
    assert _physical_centered_residual(zero_gap_packet) == 0
    assert _physical_kinetic_gap(zero_gap_packet) == 0
    assert _intrinsic_quotient_signal(zero_gap_packet) == Fraction(3, 2)
    with pytest.raises(ZeroDivisionError):
        _quotient_signal(zero_gap_packet)


def test_covering_sublattice_is_invisible_to_the_complete_fixed_low_history() -> None:
    base = exact._witness_field()
    covering = _covering(base, 11)
    cutoff_squared = 25

    assert exact._enstrophy_inner(covering, covering) == exact._enstrophy_inner(base, base)
    assert exact._stretching(covering) == exact._stretching(base)
    assert _sharp_low(covering, cutoff_squared) == {}

    for amplitude in (Fraction(2), Fraction(7)):
        physical = _scale_field(covering, amplitude)
        nonlinear = exact._nonlinear(physical)
        assert all(all(component % 11 == 0 for component in mode) for mode in physical | nonlinear)
        assert _sharp_low(physical, cutoff_squared) == {}
        assert exact._field_inner(_sharp_low(physical, cutoff_squared), physical) == (
            Fraction(),
            Fraction(),
        )
        assert exact._field_inner(_sharp_low(physical, cutoff_squared), nonlinear) == (
            Fraction(),
            Fraction(),
        )


def test_sech_spikes_obey_uniform_p1_while_l2_vanishes_and_supremum_grows() -> None:
    packets = tuple(
        SpikePacket(amplitude=amplitude, window_halfwidth=Fraction(1))
        for amplitude in (1, 2, 4, 8, 16)
    )
    sharp_constant = _p1_sharp_constant(1.0)

    assert tuple(_spike_cutoff(packet) for packet in packets) == (1, 4, 16, 64, 256)
    assert tuple(_spike_global_l2_squared(packet) for packet in packets) == (
        Fraction(2),
        Fraction(1, 2),
        Fraction(1, 8),
        Fraction(1, 32),
        Fraction(1, 128),
    )
    assert tuple(packet.amplitude for packet in packets) == (1, 2, 4, 8, 16)
    for scaled_time in (-8.0, -2.0, -0.5, 0.0, 0.5, 2.0, 8.0):
        assert _p1_ratio_at_scaled_time(scaled_time, 1.0) <= sharp_constant
    assert isclose(_p1_ratio_at_scaled_time(0.0, 1.0), sharp_constant)

    largest = packets[-1]
    optimizer_frequency = Fraction(3 * largest.amplitude, 4) ** 2
    assert Fraction(_spike_cutoff(largest), 1) / optimizer_frequency == Fraction(16, 9)
    assert Fraction(1, _spike_cutoff(largest) ** 2) == Fraction(1, largest.amplitude**4)


def test_p1_plus_parabolic_morrey_is_quantitatively_equivalent_to_pointwise_control() -> None:
    packet = ParabolicMorreyPacket(
        reverse_holder_constant=Fraction(3),
        window_halfwidth=Fraction(2, 5),
        morrey_mass_squared=Fraction(5, 7),
        pointwise_squared=Fraction(15, 7),
    )

    assert packet.pointwise_squared == _pointwise_bound_from_morrey(packet)
    assert _morrey_bound_from_pointwise(
        packet.pointwise_squared,
        packet.window_halfwidth,
    ) == Fraction(12, 7)

    with pytest.raises(ValidationError, match="exceeds"):
        ParabolicMorreyPacket.model_validate(
            packet.model_dump() | {"pointwise_squared": Fraction(16, 7)}
        )

    assert _centered_window_is_admissible(
        Fraction(),
        Fraction(4),
        Fraction(2),
        Fraction(2),
        Fraction(1),
    )
    assert not _centered_window_is_admissible(
        Fraction(),
        Fraction(4),
        Fraction(),
        Fraction(2),
        Fraction(1),
    )
    assert _centered_window_is_admissible(
        Fraction(),
        Fraction(1),
        Fraction(1, 2),
        Fraction(1),
        Fraction(2, 5),
    )
    assert _point_lies_in_centered_window(
        Fraction(1, 2),
        Fraction(1, 10),
        Fraction(1),
        Fraction(2, 5),
    )
    assert not _centered_window_is_admissible(
        Fraction(),
        Fraction(1),
        Fraction(1, 10),
        Fraction(1),
        Fraction(2, 5),
    )


def test_variable_gap_separates_the_energy_signal_from_the_p1_signal() -> None:
    packets = tuple(
        SpikePacket(amplitude=amplitude, window_halfwidth=Fraction(1))
        for amplitude in (1, 2, 4, 8, 16)
    )
    intrinsic_masses = tuple(_spike_global_l2_squared(packet) for packet in packets)
    centered_masses = tuple(
        _gap_scaled_l2_squared(packet, Fraction(packet.amplitude**2)) for packet in packets
    )

    assert intrinsic_masses == tuple(sorted(intrinsic_masses, reverse=True))
    assert centered_masses == tuple(sorted(centered_masses))
    assert centered_masses == tuple(Fraction(value) for value in (2, 8, 32, 128, 512))


def test_energy_gives_only_l2_but_critical_l4_controls_log_amplitude() -> None:
    packet = EnergyHistoryPacket(
        viscosity=Fraction(2),
        stretching_constant=Fraction(3),
        initial_kinetic_energy=Fraction(8),
        critical_l4_history=Fraction(16, 3),
    )
    signal = Fraction(8, 3)
    optimizer = 3 * signal / 4

    assert _global_q_l2_bound(packet) == 18
    assert _critical_log_amplitude_growth(packet) == Fraction(9, 16)
    assert _critical_polynomial(signal, optimizer) == Fraction(27, 256) * signal**4
    for comparison in (Fraction(), signal / 2, signal, 2 * signal):
        assert _critical_polynomial(signal, comparison) <= _critical_polynomial(
            signal,
            optimizer,
        )


def test_nonpositive_stretching_chart_strictly_decreases_amplitude() -> None:
    viscosity = Fraction(2)
    dissipation = Fraction(5)
    amplitude = Fraction(3)
    shape_stretching = Fraction(-1, 4)
    logarithmic_rate = amplitude * shape_stretching / viscosity - dissipation

    assert logarithmic_rate == Fraction(-43, 8)
    assert logarithmic_rate <= -dissipation


def test_proof_keeps_scalar_logic_and_navier_stokes_truth_boundaries_separate() -> None:
    proof = PROOF_PATH.read_text()

    sealed_statements = (
        "X R_(a,q)=2T E_(a,q)/(nu X)-F_(a,q)/nu",
        "X Gamma_(a,q)=2P E_(a,q)/X-P F_(a,q)/T",
        "Q=D^(1/4)R_(a,q)/Gamma_(a,q)",
        "27/256",
        "2/A^2",
        "parabolic Morrey",
        "S<=0",
    )
    boundary_statements = (
        "not Navier--Stokes trajectories",
        "No weak enstrophy chain rule",
        "does not prove the missing P1 estimate",
        "does not solve Navier--Stokes regularity",
    )

    assert all(statement in proof for statement in sealed_statements)
    assert all(statement in proof for statement in boundary_statements)
