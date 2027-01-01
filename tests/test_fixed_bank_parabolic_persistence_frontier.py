from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Annotated, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from ns_persistence.certification.intervals import point_interval
from ns_persistence.sparse_diagnostics import homogeneous_sobolev_squared
from ns_persistence.types import (
    ExactComplexInterval,
    ExactSparseFourierField,
    ExactVectorInterval,
    FourierMode,
    RationalIntervalBounds,
)

type Rational = Fraction
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type UnitOrLargerRational = Annotated[Fraction, Field(ge=1)]
type UnitIntervalRational = Annotated[Fraction, Field(ge=0, le=1)]
type NonnegativeIndex = Annotated[int, Field(ge=0)]
type PositiveMode = Annotated[int, Field(ge=1)]
type DissipationTrace = Annotated[tuple[PositiveRational, ...], Field(min_length=1)]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "fixed-bank-parabolic-persistence-frontier.md"
)


class ExactPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class FixedBankSelectorPacket(ExactPacket):
    base_cutoff: PositiveRational
    dissipation: PositiveRational
    eta: UnitOrLargerRational
    selected_index: NonnegativeIndex

    @model_validator(mode="after")
    def selects_the_first_eligible_fixed_coordinate(self) -> Self:
        if self.selected_index != _minimal_bank_index(
            self.base_cutoff,
            self.eta**2 * self.dissipation,
        ):
            raise ValueError("the selected coordinate must be the first eligible bank cutoff")
        return self


class FixedBankIntervalPacket(ExactPacket):
    selector: FixedBankSelectorPacket
    viscosity: PositiveRational
    dissipation_fourth_root: PositiveRational
    stretching_efficiency_floor: PositiveRational
    agmon_constant: PositiveRational
    fourier_counting_constant: PositiveRational
    sobolev_constant_square_root: PositiveRational
    centered_scaled_rate_bound: NonnegativeRational

    @model_validator(mode="after")
    def matches_the_selected_state_and_has_a_positive_gap(self) -> Self:
        if self.selector.dissipation != self.dissipation_fourth_root**4:
            raise ValueError("the selector and interval record must use the same dissipation")
        if _adaptive_gap(self) <= 0:
            raise ValueError("the fixed bank must leave a positive adaptive gap")
        return self


class FrozenCutoffRecord(ExactPacket):
    dissipation: PositiveRational
    stretching: PositiveRational
    ray_shift: PositiveRational
    kinetic_energy: NonnegativeRational
    low_enstrophy: NonnegativeRational
    flux: Rational
    frozen_kinetic_rate: Rational

    @model_validator(mode="after")
    def satisfies_the_centered_frozen_cutoff_identity(self) -> Self:
        if 3 * _centered_rate(self) != self.ray_shift * _kinetic_gap(self):
            raise ValueError("the record violates the frozen-cutoff kinetic identity")
        return self


class StoppingEpochPacket(ExactPacket):
    base_cutoff: PositiveRational
    eta: UnitOrLargerRational
    initial_dissipation: PositiveRational
    current_dissipation: PositiveRational
    epoch_index: NonnegativeIndex
    starting_offset: NonnegativeIndex
    active_bank_index: NonnegativeIndex

    @model_validator(mode="after")
    def uses_the_record_high_offset_and_an_eligible_cutoff(self) -> Self:
        expected_offset = _minimal_bank_index(
            self.base_cutoff,
            2 * self.eta**2 * self.initial_dissipation,
        )
        if self.starting_offset != expected_offset:
            raise ValueError("the stopping bank has the wrong starting offset")
        if self.active_bank_index != self.starting_offset + self.epoch_index:
            raise ValueError("the active cutoff must advance once per record-high epoch")
        upper_threshold = _epoch_upper_threshold(self)
        if self.current_dissipation >= upper_threshold:
            raise ValueError("the current state lies beyond the half-open stopping epoch")
        if _bank_cutoff(self.base_cutoff, self.active_bank_index) ** 2 < (
            self.eta**2 * upper_threshold
        ):
            raise ValueError("the frozen epoch cutoff is not adaptive-eligible")
        return self


class StoppingTracePacket(ExactPacket):
    dissipation_samples: DissipationTrace


class StitchSwitchPacket(ExactPacket):
    old_projected_energy: NonnegativeRational
    new_projected_energy: NonnegativeRational
    cumulative_compensation_before: NonnegativeRational

    @model_validator(mode="after")
    def respects_nested_projectors(self) -> Self:
        if self.new_projected_energy < self.old_projected_energy:
            raise ValueError("an upward nested cutoff cannot remove projected kinetic energy")
        return self


class SmoothFilterDerivativePacket(ExactPacket):
    multiplier: UnitIntervalRational
    multiplier_log_cutoff_derivative: Rational
    state: Rational
    state_derivative: Rational
    log_cutoff_derivative: Rational


def _bank_cutoff(base_cutoff: PositiveRational, index: NonnegativeIndex) -> Rational:
    return base_cutoff * Fraction(2) ** index


def _minimal_bank_index(
    base_cutoff: PositiveRational,
    target_squared: PositiveRational,
) -> NonnegativeIndex:
    index = 0
    while _bank_cutoff(base_cutoff, index) ** 2 < target_squared:
        index += 1
    return index


def _adaptive_gap(packet: FixedBankIntervalPacket) -> Rational:
    eta = packet.selector.eta
    eta_square_root = _exact_rational_square_root(eta)
    flux_error = (
        2 * packet.agmon_constant / eta**3
        + 4
        * (packet.fourier_counting_constant + packet.sobolev_constant_square_root**3)
        / (eta**3 * eta_square_root)
    ) / packet.stretching_efficiency_floor
    return 1 - 1 / eta**2 - flux_error


def _exact_rational_square_root(value: PositiveRational) -> Rational:
    numerator_root = isqrt(value.numerator)
    denominator_root = isqrt(value.denominator)
    if numerator_root**2 != value.numerator or denominator_root**2 != value.denominator:
        raise ValueError("the exact regression packet requires eta to be a rational square")
    return Fraction(numerator_root, denominator_root)


def _amplitude_upper(packet: FixedBankIntervalPacket) -> Rational:
    return (
        packet.viscosity
        * packet.centered_scaled_rate_bound
        / (packet.stretching_efficiency_floor * _adaptive_gap(packet))
    )


def _kinetic_gap(record: FrozenCutoffRecord) -> Rational:
    return record.dissipation * (2 * record.kinetic_energy - record.flux / record.stretching)


def _centered_rate(record: FrozenCutoffRecord) -> Rational:
    return (
        2 * record.dissipation * record.kinetic_energy
        - record.low_enstrophy
        - record.frozen_kinetic_rate
    )


def _epoch_indices(trace: StoppingTracePacket) -> tuple[NonnegativeIndex, ...]:
    initial = trace.dissipation_samples[0]
    record_high = initial
    epoch_index = 0
    indices: list[NonnegativeIndex] = []
    for dissipation in trace.dissipation_samples:
        record_high = max(record_high, dissipation)
        while record_high >= 2 ** (epoch_index + 1) * initial:
            epoch_index += 1
        indices.append(epoch_index)
    return tuple(indices)


def _epoch_upper_threshold(packet: StoppingEpochPacket) -> Rational:
    return Fraction(2) ** (packet.epoch_index + 1) * packet.initial_dissipation


def _switch_jump(packet: StitchSwitchPacket) -> Rational:
    return packet.new_projected_energy - packet.old_projected_energy


def _compensated_left(packet: StitchSwitchPacket) -> Rational:
    return packet.old_projected_energy - packet.cumulative_compensation_before


def _compensated_right(packet: StitchSwitchPacket) -> Rational:
    return packet.new_projected_energy - (
        packet.cumulative_compensation_before + _switch_jump(packet)
    )


def _compensated_for_raw_centered_error(
    dissipation: PositiveRational,
    cumulative_compensation: NonnegativeRational,
) -> Rational:
    return -2 * dissipation * cumulative_compensation


def _smooth_fixed_derivative(packet: SmoothFilterDerivativePacket) -> Rational:
    return packet.multiplier**2 * packet.state * packet.state_derivative


def _smooth_moving_correction(packet: SmoothFilterDerivativePacket) -> Rational:
    return (
        packet.log_cutoff_derivative
        * packet.multiplier
        * packet.multiplier_log_cutoff_derivative
        * packet.state**2
    )


def _smooth_total_derivative(packet: SmoothFilterDerivativePacket) -> Rational:
    filtered_state = packet.multiplier * packet.state
    filtered_state_derivative = (
        packet.multiplier * packet.state_derivative
        + packet.log_cutoff_derivative * packet.multiplier_log_cutoff_derivative * packet.state
    )
    return filtered_state * filtered_state_derivative


def _point_complex(real: Rational) -> ExactComplexInterval:
    return point_interval(real), point_interval(Fraction())


def _point_vector(amplitude: Rational) -> ExactVectorInterval:
    zero = _point_complex(Fraction())
    return zero, _point_complex(amplitude), zero


def _shell_field(
    specification: tuple[tuple[PositiveMode, Rational], ...],
) -> ExactSparseFourierField:
    field: ExactSparseFourierField = {}
    for shell, amplitude in specification:
        positive_mode: FourierMode = (shell, 0, 0)
        negative_mode: FourierMode = (-shell, 0, 0)
        coefficient = _point_vector(amplitude)
        field[positive_mode] = coefficient
        field[negative_mode] = coefficient
    return field


def _sharp_project(
    field: ExactSparseFourierField,
    cutoff: PositiveRational,
) -> ExactSparseFourierField:
    return {
        mode: coefficient
        for mode, coefficient in field.items()
        if sum(component**2 for component in mode) <= cutoff**2
    }


def _exact_value(interval: RationalIntervalBounds) -> Rational:
    assert interval[0] == interval[1]
    return Fraction(interval[0])


def _projected_kinetic_energy(
    field: ExactSparseFourierField,
    cutoff: PositiveRational,
) -> Rational:
    projected = _sharp_project(field, cutoff)
    return _exact_value(homogeneous_sobolev_squared(projected, 0)) / 2


def test_countable_fixed_bank_selects_only_after_frozen_differentiation() -> None:
    selector = FixedBankSelectorPacket(
        base_cutoff=Fraction(1),
        dissipation=Fraction(81),
        eta=Fraction(16),
        selected_index=8,
    )

    selected_cutoff = _bank_cutoff(selector.base_cutoff, selector.selected_index)
    previous_cutoff = _bank_cutoff(selector.base_cutoff, selector.selected_index - 1)
    assert selected_cutoff == 256
    assert previous_cutoff**2 < selector.eta**2 * selector.dissipation <= selected_cutoff**2

    with pytest.raises(ValidationError, match="first eligible"):
        FixedBankSelectorPacket.model_validate(selector.model_dump() | {"selected_index": 9})


def test_conditional_interval_corollary_has_the_exact_b29_gap_and_amplitude_bound() -> None:
    selector = FixedBankSelectorPacket(
        base_cutoff=Fraction(1),
        dissipation=Fraction(81),
        eta=Fraction(16),
        selected_index=8,
    )
    packet = FixedBankIntervalPacket(
        selector=selector,
        viscosity=Fraction(1, 10),
        dissipation_fourth_root=Fraction(3),
        stretching_efficiency_floor=Fraction(1),
        agmon_constant=Fraction(1),
        fourier_counting_constant=Fraction(1),
        sobolev_constant_square_root=Fraction(1),
        centered_scaled_rate_bound=Fraction(5, 2),
    )

    assert _adaptive_gap(packet) == Fraction(1019, 1024)
    assert _amplitude_upper(packet) == Fraction(256, 1019)

    with pytest.raises(ValidationError, match="same dissipation"):
        FixedBankIntervalPacket.model_validate(
            packet.model_dump() | {"dissipation_fourth_root": Fraction(2)}
        )


def test_cross_scale_identity_is_exact_without_dividing_by_a_kinetic_gap() -> None:
    first = FrozenCutoffRecord(
        dissipation=Fraction(16),
        stretching=Fraction(8),
        ray_shift=Fraction(6),
        kinetic_energy=Fraction(1, 10),
        low_enstrophy=Fraction(3, 5),
        flux=Fraction(1, 4),
        frozen_kinetic_rate=Fraction(-14, 5),
    )
    second = FrozenCutoffRecord(
        dissipation=Fraction(16),
        stretching=Fraction(8),
        ray_shift=Fraction(6),
        kinetic_energy=Fraction(1, 5),
        low_enstrophy=Fraction(7, 10),
        flux=Fraction(-1, 8),
        frozen_kinetic_rate=Fraction(-38, 5),
    )
    zero_gap = FrozenCutoffRecord(
        dissipation=Fraction(16),
        stretching=Fraction(8),
        ray_shift=Fraction(6),
        kinetic_energy=Fraction(1, 10),
        low_enstrophy=Fraction(3, 5),
        flux=Fraction(8, 5),
        frozen_kinetic_rate=Fraction(13, 5),
    )

    assert _kinetic_gap(first) == Fraction(27, 10)
    assert _centered_rate(first) == Fraction(27, 5)
    assert _kinetic_gap(second) == Fraction(133, 20)
    assert _centered_rate(second) == Fraction(133, 10)
    assert _centered_rate(first) * _kinetic_gap(second) == (
        _centered_rate(second) * _kinetic_gap(first)
    )
    assert _kinetic_gap(zero_gap) == _centered_rate(zero_gap) == 0
    assert _centered_rate(first) * _kinetic_gap(zero_gap) == (
        _centered_rate(zero_gap) * _kinetic_gap(first)
    )

    with pytest.raises(ValidationError, match="frozen-cutoff kinetic identity"):
        FrozenCutoffRecord.model_validate(
            first.model_dump() | {"frozen_kinetic_rate": Fraction(-13, 5)}
        )


def test_record_high_epochs_cover_downward_oscillations_without_downward_switches() -> None:
    trace = StoppingTracePacket(
        dissipation_samples=(
            Fraction(4),
            Fraction(6),
            Fraction(9),
            Fraction(7),
            Fraction(17),
            Fraction(3),
            Fraction(33),
        )
    )
    epoch_indices = _epoch_indices(trace)
    assert epoch_indices == (0, 0, 1, 1, 2, 2, 3)
    assert epoch_indices == tuple(sorted(epoch_indices))

    packets = tuple(
        StoppingEpochPacket(
            base_cutoff=Fraction(1),
            eta=Fraction(2),
            initial_dissipation=trace.dissipation_samples[0],
            current_dissipation=dissipation,
            epoch_index=epoch_index,
            starting_offset=3,
            active_bank_index=3 + epoch_index,
        )
        for dissipation, epoch_index in zip(trace.dissipation_samples, epoch_indices, strict=True)
    )
    active_cutoffs = tuple(
        _bank_cutoff(packet.base_cutoff, packet.active_bank_index) for packet in packets
    )
    assert active_cutoffs == tuple(Fraction(value) for value in (8, 8, 16, 16, 32, 32, 64))
    assert all(
        cutoff**2 >= packet.eta**2 * _epoch_upper_threshold(packet)
        for cutoff, packet in zip(active_cutoffs, packets, strict=True)
    )

    with pytest.raises(ValidationError, match="wrong starting offset"):
        StoppingEpochPacket.model_validate(packets[0].model_dump() | {"starting_offset": 2})


def test_minimal_statewise_selector_can_chatter_but_record_high_epochs_do_not() -> None:
    dissipation_trace = (Fraction(15), Fraction(17), Fraction(15), Fraction(17))
    selected_indices = tuple(
        _minimal_bank_index(Fraction(1), dissipation) for dissipation in dissipation_trace
    )

    assert selected_indices == (2, 3, 2, 3)
    assert selected_indices != tuple(sorted(selected_indices))


def test_repo_fourier_projection_seals_nested_switch_compensation_and_jump_atom() -> None:
    field = _shell_field(
        (
            (1, Fraction(1)),
            (2, Fraction(1, 2)),
            (4, Fraction(1, 4)),
            (8, Fraction(1, 8)),
        )
    )
    energies = tuple(_projected_kinetic_energy(field, Fraction(cutoff)) for cutoff in (1, 2, 4, 8))
    assert energies == (Fraction(1), Fraction(5, 4), Fraction(21, 16), Fraction(85, 64))

    first_switch = StitchSwitchPacket(
        old_projected_energy=energies[0],
        new_projected_energy=energies[1],
        cumulative_compensation_before=Fraction(),
    )
    second_switch = StitchSwitchPacket(
        old_projected_energy=energies[1],
        new_projected_energy=energies[2],
        cumulative_compensation_before=_switch_jump(first_switch),
    )

    assert _switch_jump(first_switch) == Fraction(1, 4)
    assert _switch_jump(second_switch) == Fraction(1, 16)
    assert _compensated_left(first_switch) == _compensated_right(first_switch) == 1
    assert _compensated_left(second_switch) == _compensated_right(second_switch) == 1
    cumulative_after_second = _switch_jump(first_switch) + _switch_jump(second_switch)
    assert _compensated_for_raw_centered_error(Fraction(16), cumulative_after_second) == Fraction(
        -10
    )

    selected_frozen_derivatives = (Fraction(), Fraction())
    uncorrected_composite_jump = _switch_jump(first_switch)
    assert selected_frozen_derivatives == (Fraction(), Fraction())
    assert uncorrected_composite_jump == Fraction(1, 4)


def test_moving_smooth_filter_has_an_exact_nonzero_log_cutoff_correction() -> None:
    packet = SmoothFilterDerivativePacket(
        multiplier=Fraction(2, 3),
        multiplier_log_cutoff_derivative=Fraction(1, 5),
        state=Fraction(3, 2),
        state_derivative=Fraction(-2, 7),
        log_cutoff_derivative=Fraction(5, 4),
    )

    assert _smooth_fixed_derivative(packet) == Fraction(-4, 21)
    assert _smooth_moving_correction(packet) == Fraction(3, 8)
    assert _smooth_total_derivative(packet) == Fraction(31, 168)
    assert _smooth_total_derivative(packet) == (
        _smooth_fixed_derivative(packet) + _smooth_moving_correction(packet)
    )


def test_proof_locks_exact_results_away_from_proposed_and_unproved_boundaries() -> None:
    proof = PROOF_PATH.read_text()

    exact_boundaries = (
        "countably infinite bank",
        "It is **not** the derivative of the composite function",
        "pointwise record hypothesis",
        "A finite bank ending at `q_M`",
        "The raw `K^st=Khat+C_j`, not `Khat`",
        "Infinitely many switches can accumulate",
    )
    proposed_boundaries = (
        "Proposed only: the missing persistence lemma",
        "This is **proposed, not proved**",
        "B32 commutator theorem",
        "spatial improvement does not prove (P1)",
    )
    excluded_claims = (
        "No weak chain rule",
        "Galerkin-stable selector",
        "continuation theorem",
        "global regularity theorem",
    )

    assert all(boundary in proof for boundary in exact_boundaries)
    assert all(boundary in proof for boundary in proposed_boundaries)
    assert all(claim in proof for claim in excluded_claims)
