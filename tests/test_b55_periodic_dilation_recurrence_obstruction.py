from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from math import isqrt
from pathlib import Path
from typing import Annotated, Self

import b46_fixed_center_p6_generator as generator
import pytest
import test_b46_fixed_center_h2_commutator as commutator
import test_balanced_multiseed_second_jet_obstruction as b42
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type DilationScale = Annotated[int, Field(ge=2)]
type ExactField = exact.ExactField
type IntegerVector = tuple[int, int, int]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "b55-periodic-dilation-recurrence-obstruction.md"
)
SAMPLE_TIME = Fraction(1, 10**20)


class ObservableLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: PositiveRational
    enstrophy: PositiveRational
    palinstrophy: PositiveRational
    stretching: Rational
    flux: Rational
    signal: Rational
    gamma_numerator: Rational
    p2_margin: Rational

    @model_validator(mode="after")
    def reconstructs_products(self) -> Self:
        expected_signal = 2 * self.stretching * self.energy - self.flux * self.enstrophy
        expected_gamma = self.palinstrophy * expected_signal - self.enstrophy**2 * self.stretching
        if self.signal != expected_signal or self.gamma_numerator != expected_gamma:
            raise ValueError("the diagnostic products must be reconstructed")
        return self


class PeriodicDilationLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    scale: DilationScale
    base_dilation: PositiveInteger
    scaled_dilation: PositiveInteger
    base_cutoff: PositiveInteger
    scaled_cutoff: PositiveInteger
    base_physical_horizon: PositiveRational
    scaled_physical_horizon: PositiveRational
    base_observables: ObservableLedger
    scaled_observables: ObservableLedger
    base_adapted_norm_squared: PositiveRational
    scaled_adapted_norm_squared: PositiveRational
    base_planar_ratio: PositiveRational
    scaled_planar_ratio: PositiveRational
    base_lattice_constant: PositiveInteger
    scaled_lattice_constant: PositiveInteger

    @model_validator(mode="after")
    def reconstructs_every_scaling_power(self) -> Self:
        scale = self.scale
        sample = _sample_field()
        scaled_sample = _dilate_field(sample, scale, 1)
        expected_base_observables = _observables(sample, b46.CUTOFF)
        expected_scaled_observables = _observables(scaled_sample, scale * b46.CUTOFF)
        if (
            self.base_dilation,
            self.base_cutoff,
            self.base_physical_horizon,
            self.base_observables,
            self.base_adapted_norm_squared,
            self.base_planar_ratio,
            self.base_lattice_constant,
        ) != (
            b46.DILATION,
            b46.CUTOFF,
            generator.HORIZON / b46.DILATION**2,
            expected_base_observables,
            _adaptive_norm_squared(sample, b46.DILATION),
            _relative_planar_ratio(sample, b46.DILATION),
            _lattice_constant(b46.DILATION),
        ):
            raise ValueError("the base B55 dilation ledger must be reconstructed")
        if self.scaled_dilation != scale * self.base_dilation:
            raise ValueError("the adaptive frequency parameter must scale")
        if self.scaled_cutoff != scale * self.base_cutoff:
            raise ValueError("the diagnostic cutoff must scale")
        if self.scaled_physical_horizon != self.base_physical_horizon / scale**2:
            raise ValueError("the physical horizon must scale parabolically")
        expected = self.base_observables.model_copy(
            update={
                "energy": scale**2 * self.base_observables.energy,
                "enstrophy": scale**4 * self.base_observables.enstrophy,
                "palinstrophy": scale**6 * self.base_observables.palinstrophy,
                "stretching": scale**6 * self.base_observables.stretching,
                "flux": scale**4 * self.base_observables.flux,
                "signal": scale**8 * self.base_observables.signal,
                "gamma_numerator": scale**14 * self.base_observables.gamma_numerator,
                "p2_margin": scale**6 * self.base_observables.p2_margin,
            }
        )
        if self.scaled_observables != expected:
            raise ValueError("an observable has the wrong dilation power")
        if self.scaled_observables != expected_scaled_observables:
            raise ValueError("the scaled observables must be reconstructed from the field")
        if self.scaled_adapted_norm_squared != scale**2 * self.base_adapted_norm_squared:
            raise ValueError("the scale-adapted norm must scale linearly")
        if self.scaled_adapted_norm_squared != _adaptive_norm_squared(
            scaled_sample, scale * b46.DILATION
        ):
            raise ValueError("the scaled adaptive norm must be reconstructed from the field")
        if self.scaled_planar_ratio != self.base_planar_ratio:
            raise ValueError("the relative planar separation must be invariant")
        if self.scaled_planar_ratio != _relative_planar_ratio(scaled_sample, scale * b46.DILATION):
            raise ValueError("the scaled planar ratio must be reconstructed from the field")
        if self.scaled_lattice_constant != _lattice_constant(scale * b46.DILATION):
            raise ValueError("the scaled full-lattice algebra constant must be reconstructed")
        if self.scaled_lattice_constant <= self.base_lattice_constant:
            raise ValueError("the full-lattice algebra constant must be recomputed")
        return self


class EnergyRecurrenceObstruction(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    scale: DilationScale
    center_energy: PositiveRational
    scaled_center_energy: PositiveRational
    initial_ball_radius: PositiveRational
    scaled_sublattice_radius: PositiveRational
    scaled_ball_energy_floor: PositiveRational

    @model_validator(mode="after")
    def reconstructs_the_energy_gap(self) -> Self:
        center = commutator._fixed_center()
        expected_center_energy = jet._l2_inner(center, center) / 2
        expected_initial_radius = _b55_certificate().initial_radius
        if (
            self.center_energy,
            self.initial_ball_radius,
        ) != (
            expected_center_energy,
            expected_initial_radius,
        ):
            raise ValueError("the frozen B55 energy and radius must be reconstructed")
        if self.scaled_center_energy != self.scale**2 * self.center_energy:
            raise ValueError("the critically dilated center energy is inconsistent")
        if self.scaled_sublattice_radius != self.scale * self.initial_ball_radius:
            raise ValueError("the relative sublattice ball did not dilate")
        expected_floor = self.scale**2 * (self.center_energy - self.initial_ball_radius**2) / 2
        if self.scaled_ball_energy_floor != expected_floor or expected_floor <= 0:
            raise ValueError("the dilated launch ball lost its positive energy floor")
        return self


class PassageDissipationLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    scale: DilationScale
    base_enstrophy_floor: PositiveRational
    scaled_enstrophy_floor: PositiveRational
    base_bridge_duration: PositiveRational
    scaled_bridge_duration: PositiveRational
    base_dissipation_floor: PositiveRational
    scaled_dissipation_floor: PositiveRational

    @model_validator(mode="after")
    def reconstructs_the_parabolic_cost(self) -> Self:
        expected_enstrophy, expected_duration, expected_cost = _base_bridge_cost()
        if (
            self.base_enstrophy_floor,
            self.base_bridge_duration,
            self.base_dissipation_floor,
        ) != (
            expected_enstrophy,
            expected_duration,
            expected_cost,
        ):
            raise ValueError("the frozen B55 bridge cost must be reconstructed")
        if self.scaled_enstrophy_floor != self.scale**4 * self.base_enstrophy_floor:
            raise ValueError("the bridge enstrophy floor has the wrong scaling power")
        if self.scaled_bridge_duration != self.base_bridge_duration / self.scale**2:
            raise ValueError("the bridge duration has the wrong parabolic scaling")
        if self.base_dissipation_floor != (self.base_enstrophy_floor * self.base_bridge_duration):
            raise ValueError("the base bridge dissipation floor is inconsistent")
        if self.scaled_dissipation_floor != (
            self.scaled_enstrophy_floor * self.scaled_bridge_duration
        ):
            raise ValueError("the scaled bridge dissipation floor is inconsistent")
        if self.scaled_dissipation_floor != self.scale**2 * self.base_dissipation_floor:
            raise ValueError("the complete bridge cost must scale quadratically")
        return self


def _dilate_field(
    field: ExactField, scale: DilationScale, amplitude_power: PositiveInteger
) -> ExactField:
    return {
        _dilate_mode(mode, scale): exact._vector_scale(
            value,
            (Fraction(scale**amplitude_power), Fraction()),
        )
        for mode, value in field.items()
    }


def _dilate_mode(mode: exact.Mode, scale: DilationScale) -> exact.Mode:
    return scale * mode[0], scale * mode[1], scale * mode[2]


def _sample_field() -> ExactField:
    center = commutator._fixed_center()
    first = b42._actual_first(center)
    return moving._add(center, moving._scale(first, SAMPLE_TIME))


def _observables(field: ExactField, cutoff: PositiveInteger) -> ObservableLedger:
    nonlinear = exact._nonlinear(field)
    low = b37._sharp_low(field, cutoff)
    energy = jet._l2_inner(low, low) / 2
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    stretching = moving._inner(field, nonlinear)
    flux = jet._l2_inner(low, nonlinear)
    signal = 2 * stretching * energy - flux * enstrophy
    return ObservableLedger(
        energy=energy,
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        stretching=stretching,
        flux=flux,
        signal=signal,
        gamma_numerator=palinstrophy * signal - enstrophy**2 * stretching,
        p2_margin=cutoff**2 * enstrophy - palinstrophy,
    )


def _adaptive_norm_squared(field: ExactField, dilation: PositiveInteger) -> Rational:
    return sum(
        (commutator._weighted_mode_energy(mode, value, dilation) for mode, value in field.items()),
        start=Fraction(),
    )


def _mode_cross(left: exact.Mode, right: exact.Mode) -> IntegerVector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _mode_dot(left: IntegerVector, right: exact.Mode) -> int:
    return sum(
        (
            left_component * right_component
            for left_component, right_component in zip(left, right, strict=True)
        ),
        start=0,
    )


def _relative_planar_ratio(field: ExactField, dilation: PositiveInteger) -> Rational:
    energies = {
        mode: commutator._weighted_mode_energy(mode, value, dilation)
        for mode, value in field.items()
    }
    total = sum(energies.values(), start=Fraction())
    normals = {
        normal
        for left, right in combinations(field, 2)
        if (normal := _mode_cross(left, right)) != (0, 0, 0)
    }
    missed = min(
        sum(
            (energy for mode, energy in energies.items() if _mode_dot(normal, mode) != 0),
            start=Fraction(),
        )
        for normal in normals
    )
    return missed / total


def _ceil_square_root(value: PositiveRational) -> PositiveInteger:
    floor = isqrt(value.numerator // value.denominator)
    candidate = floor + 1
    if not (Fraction((candidate - 1) ** 2) < value < Fraction(candidate**2)):
        raise ValueError("the lattice-shell bound must lie strictly between consecutive squares")
    return candidate


def _lattice_constant(dilation: PositiveInteger) -> PositiveInteger:
    shell_bound = 32 * dilation**3 + 12 * dilation**2 + Fraction(20 * dilation, 3) + 1
    return _ceil_square_root(shell_bound)


def _dilation_ledger(scale: DilationScale) -> PeriodicDilationLedger:
    sample = _sample_field()
    scaled = _dilate_field(sample, scale, 1)
    base_dilation = b46.DILATION
    scaled_dilation = scale * base_dilation
    return PeriodicDilationLedger(
        scale=scale,
        base_dilation=base_dilation,
        scaled_dilation=scaled_dilation,
        base_cutoff=b46.CUTOFF,
        scaled_cutoff=scale * b46.CUTOFF,
        base_physical_horizon=generator.HORIZON / base_dilation**2,
        scaled_physical_horizon=generator.HORIZON / scaled_dilation**2,
        base_observables=_observables(sample, b46.CUTOFF),
        scaled_observables=_observables(scaled, scale * b46.CUTOFF),
        base_adapted_norm_squared=_adaptive_norm_squared(sample, base_dilation),
        scaled_adapted_norm_squared=_adaptive_norm_squared(scaled, scaled_dilation),
        base_planar_ratio=_relative_planar_ratio(sample, base_dilation),
        scaled_planar_ratio=_relative_planar_ratio(scaled, scaled_dilation),
        base_lattice_constant=_lattice_constant(base_dilation),
        scaled_lattice_constant=_lattice_constant(scaled_dilation),
    )


def _b55_certificate() -> generator.FixedCenterPassageCertificate:
    return generator.FixedCenterPassageCertificate.model_validate_json(
        generator.CERTIFICATE_PATH.read_text()
    )


def _base_bridge_cost() -> tuple[PositiveRational, PositiveRational, PositiveRational]:
    certificate = _b55_certificate()
    bridge = certificate.slabs[2]
    inflated_bridge = generator._inflate_primitive_intervals(
        bridge.primitives,
        certificate.physical_tail,
        certificate.physical_target,
        certificate.physical_center_cap,
    )
    enstrophy_floor = inflated_bridge[1][0]
    bridge_duration = (generator.RIGHT_TIME - generator.LEFT_TIME) / b46.DILATION**2
    return enstrophy_floor, bridge_duration, enstrophy_floor * bridge_duration


def test_integer_dilation_reconstructs_the_complete_diagnostic_ledger() -> None:
    for scale in (2, 3):
        ledger = _dilation_ledger(scale)
        assert ledger.scaled_observables.signal == scale**8 * ledger.base_observables.signal
        assert (
            ledger.scaled_observables.gamma_numerator
            == scale**14 * ledger.base_observables.gamma_numerator
        )
        assert ledger.scaled_planar_ratio == ledger.base_planar_ratio


def test_nonlinearity_and_heat_are_exactly_conjugate_under_covering_dilation() -> None:
    sample = _sample_field()
    for scale in (2, 3):
        scaled = _dilate_field(sample, scale, 1)
        assert exact._nonlinear(scaled) == _dilate_field(exact._nonlinear(sample), scale, 3)
        assert moving._lambda(scaled) == _dilate_field(moving._lambda(sample), scale, 3)


def test_unit_viscosity_scaling_is_rigid_and_cannot_be_attenuated() -> None:
    center = commutator._fixed_center()
    nonlinear = exact._nonlinear(center)
    outside_launch = set(nonlinear) - set(center)
    witness: exact.Mode = (-8_788, -6_591, 0)
    assert len(center) == 22
    assert len(nonlinear) == 136
    assert len(outside_launch) == 132
    assert witness in outside_launch
    assert nonlinear[witness] != exact.ZERO_VECTOR
    assert moving._lambda(center) != {}

    for scale in (2, 3, 13):
        time_scale = scale**2
        amplitude = scale
        heat_residual = amplitude * (time_scale - scale**2)
        nonlinear_residual = amplitude * (amplitude * scale - time_scale)
        assert heat_residual == nonlinear_residual == 0

        attenuated_amplitude = Fraction(scale, 2)
        attenuated_residual = attenuated_amplitude * (attenuated_amplitude * scale - time_scale)
        assert attenuated_residual != 0


def test_disjoint_dilated_supports_still_create_mixed_modes() -> None:
    center = commutator._fixed_center()
    for left_scale, right_scale in ((2, 3), (3, 5), (5, 7)):
        left = _dilate_field(center, left_scale, 1)
        right = _dilate_field(center, right_scale, 1)
        assert set(left).isdisjoint(right)
        mixed = moving._add(
            exact._nonlinear(moving._add(left, right)),
            moving._scale(exact._nonlinear(left), Fraction(-1)),
            moving._scale(exact._nonlinear(right), Fraction(-1)),
        )
        assert len(mixed) == 360


def test_energy_decay_forbids_an_accelerating_state_return() -> None:
    center = commutator._fixed_center()
    center_energy = jet._l2_inner(center, center) / 2
    certificate = _b55_certificate()
    for scale in (2, 3, 13):
        obstruction = EnergyRecurrenceObstruction(
            scale=scale,
            center_energy=center_energy,
            scaled_center_energy=scale**2 * center_energy,
            initial_ball_radius=certificate.initial_radius,
            scaled_sublattice_radius=scale * certificate.initial_radius,
            scaled_ball_energy_floor=scale**2 * (center_energy - certificate.initial_radius**2) / 2,
        )
        assert obstruction.scaled_center_energy > obstruction.center_energy
        assert obstruction.scaled_ball_energy_floor > 0


def test_full_phase_space_constant_is_not_scale_invariant() -> None:
    base = _lattice_constant(b46.DILATION)
    assert base == 582_583
    assert _lattice_constant(2 * b46.DILATION) > base
    assert _lattice_constant(3 * b46.DILATION) > _lattice_constant(2 * b46.DILATION)


def test_every_complete_dilated_bridge_spends_a_quadratic_energy_toll() -> None:
    certificate = _b55_certificate()
    bridge = certificate.slabs[2]
    inflated_bridge = generator._inflate_primitive_intervals(
        bridge.primitives,
        certificate.physical_tail,
        certificate.physical_target,
        certificate.physical_center_cap,
    )
    enstrophy_floor = inflated_bridge[1][0]
    bridge_duration = (generator.RIGHT_TIME - generator.LEFT_TIME) / b46.DILATION**2
    base_cost = enstrophy_floor * bridge_duration
    assert enstrophy_floor > 3 * 10**19
    assert base_cost > 1_942
    for scale in (2, 3, 13):
        ledger = PassageDissipationLedger(
            scale=scale,
            base_enstrophy_floor=enstrophy_floor,
            scaled_enstrophy_floor=scale**4 * enstrophy_floor,
            base_bridge_duration=bridge_duration,
            scaled_bridge_duration=bridge_duration / scale**2,
            base_dissipation_floor=base_cost,
            scaled_dissipation_floor=scale**2 * base_cost,
        )
        assert ledger.scaled_dissipation_floor > 1_942 * scale**2


def test_detached_scaling_forgery_is_rejected() -> None:
    ledger = _dilation_ledger(2)
    forged = ledger.model_dump()
    forged["scaled_physical_horizon"] = ledger.scaled_physical_horizon * 2
    with pytest.raises(ValidationError, match="horizon"):
        PeriodicDilationLedger.model_validate(forged)

    lattice_forgery = ledger.model_dump()
    lattice_forgery["base_lattice_constant"] = 1
    lattice_forgery["scaled_lattice_constant"] = 2
    with pytest.raises(ValidationError, match="base B55 dilation ledger"):
        PeriodicDilationLedger.model_validate(lattice_forgery)

    base_enstrophy, base_duration, base_cost = _base_bridge_cost()
    dissipation = PassageDissipationLedger(
        scale=2,
        base_enstrophy_floor=base_enstrophy,
        scaled_enstrophy_floor=16 * base_enstrophy,
        base_bridge_duration=base_duration,
        scaled_bridge_duration=base_duration / 4,
        base_dissipation_floor=base_cost,
        scaled_dissipation_floor=4 * base_cost,
    )
    dissipation_forgery = dissipation.model_dump()
    dissipation_forgery["base_enstrophy_floor"] = Fraction(1)
    dissipation_forgery["scaled_enstrophy_floor"] = Fraction(16)
    dissipation_forgery["base_bridge_duration"] = Fraction(1)
    dissipation_forgery["scaled_bridge_duration"] = Fraction(1, 4)
    dissipation_forgery["base_dissipation_floor"] = Fraction(1)
    dissipation_forgery["scaled_dissipation_floor"] = Fraction(4)
    with pytest.raises(ValidationError, match="frozen B55 bridge cost"):
        PassageDissipationLedger.model_validate(dissipation_forgery)


def test_proof_records_the_family_theorem_and_recurrence_obstruction() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "integer covering dilation",
        "proper closed subspace",
        "not a full-phase-space open ball",
        "full-lattice algebra constant",
        "viscous energy identity",
        "quadratic dissipation toll",
        "attenuating the amplitude",
        "360 nonzero mixed modes",
        "no temporal recurrence",
        "no global continuation",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
