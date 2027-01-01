from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_cutoff_flux_scale_critical_frontier as sharp
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from ns_persistence.certification.intervals import (
    add_intervals,
    point_interval,
    scale_interval,
    vector_real_inner_product,
)
from ns_persistence.sparse_diagnostics import sparse_rhs

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(ge=1)]
type TriadIndex = Annotated[int, Field(ge=2)]
type Mode = exact.Mode
type Gaussian = exact.Gaussian
type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "smooth-flat-top-flux-commutator-frontier.md"
)


class NonFlatCounterexamplePacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    base_weight: Rational
    curvature: PositiveRational
    polynomial_radius: PositiveRational
    cutoff: PositiveRational
    maximum_frequency_squared: NonnegativeRational

    @model_validator(mode="after")
    def support_lies_in_the_polynomial_window(self) -> Self:
        if self.maximum_frequency_squared > (self.polynomial_radius * self.cutoff) ** 2:
            raise ValueError("the Fourier support must remain inside the polynomial window")
        return self


class FlatTopBoundPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    passband_radius: PositiveRational
    transition_end: PositiveRational
    derivative_bound: NonnegativeRational
    oscillation: NonnegativeRational
    cutoff: PositiveRational
    dissipation: PositiveRational
    fourier_counting_constant: PositiveRational
    sobolev_constant_square_root: PositiveRational

    @model_validator(mode="after")
    def has_ordered_transition_and_resolved_split(self) -> Self:
        if self.transition_end <= self.passband_radius:
            raise ValueError("the transition must end beyond the flat passband")
        if _split_radius(self) < 1:
            raise ValueError("the low/high split must contain the first nonzero shell")
        return self


class AdaptiveFlatTopPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    passband_radius: PositiveRational
    tail_defect: NonnegativeRational
    eta_square_root: PositiveRational
    stretching_efficiency_floor: PositiveRational
    flat_top_flux_constant: NonnegativeRational

    @model_validator(mode="after")
    def has_positive_flat_top_gap(self) -> Self:
        if _adaptive_flat_top_gap(self) <= 0:
            raise ValueError("the adaptive flat-top gap must be positive")
        return self


def _mode_squared(mode: Mode) -> int:
    return sum(component**2 for component in mode)


def _subtract_modes(left: Mode, right: Mode) -> Mode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


def _weighted_field(field: ExactField, symbols: dict[Mode, Rational]) -> ExactField:
    return {
        mode: exact._vector_scale(coefficient, (symbols[mode], Fraction()))
        for mode, coefficient in field.items()
    }


def _trilinear(advector: ExactField, differentiated: ExactField, target: ExactField) -> Gaussian:
    result = exact.ZERO_GAUSSIAN
    for output_mode, target_coefficient in target.items():
        conjugate_target = exact._vector_conjugate(target_coefficient)
        for advecting_mode, advecting_coefficient in advector.items():
            differentiated_mode = _subtract_modes(output_mode, advecting_mode)
            differentiated_coefficient = differentiated.get(differentiated_mode)
            if differentiated_coefficient is None:
                continue
            derivative_contraction = exact._vector_dot(
                advecting_coefficient,
                exact._mode_vector(differentiated_mode),
            )
            output_contraction = exact._vector_dot(
                conjugate_target,
                differentiated_coefficient,
            )
            term = exact._gaussian_multiply(
                exact.IMAGINARY_UNIT,
                exact._gaussian_multiply(derivative_contraction, output_contraction),
            )
            result = exact._gaussian_add(result, term)
    return result


def _commutator_sum(field: ExactField, symbols: dict[Mode, Rational]) -> Gaussian:
    result = exact.ZERO_GAUSSIAN
    for output_mode, output_coefficient in field.items():
        conjugate_output = exact._vector_conjugate(output_coefficient)
        for advecting_mode, advecting_coefficient in field.items():
            differentiated_mode = _subtract_modes(output_mode, advecting_mode)
            differentiated_coefficient = field.get(differentiated_mode)
            if differentiated_coefficient is None:
                continue
            symbol_difference = symbols[output_mode] - symbols[differentiated_mode]
            derivative_contraction = exact._vector_dot(
                advecting_coefficient,
                exact._mode_vector(differentiated_mode),
            )
            output_contraction = exact._vector_dot(
                conjugate_output,
                differentiated_coefficient,
            )
            term = exact._gaussian_multiply(
                exact.IMAGINARY_UNIT,
                exact._gaussian_multiply(derivative_contraction, output_contraction),
            )
            result = exact._gaussian_add(
                result,
                exact._gaussian_scale(term, symbol_difference),
            )
    return result


def _quadratic_low_frequency_symbol(
    mode: Mode,
    packet: NonFlatCounterexamplePacket,
) -> Rational:
    return packet.base_weight - packet.curvature * _mode_squared(mode) / packet.cutoff**2


def _rational_flat_top_symbol(mode_squared: int, cutoff: TriadIndex) -> Rational:
    scaled_squared_radius = Fraction(mode_squared, cutoff**2)
    if scaled_squared_radius <= 1:
        return Fraction(1)
    if scaled_squared_radius >= 4:
        return Fraction()
    return (4 - scaled_squared_radius) / 3


def _repository_weighted_triad_flux(index: TriadIndex) -> Rational:
    field = sharp._exact_triad_field(index)
    nonlinear = sparse_rhs(
        field,
        inverse_sqrt_volume=point_interval(Fraction(1)),
        viscosity=Fraction(),
    ).field
    flux = point_interval(Fraction())
    for mode, coefficient in field.items():
        weighted_pairing = scale_interval(
            vector_real_inner_product(coefficient, nonlinear[mode]),
            _rational_flat_top_symbol(_mode_squared(mode), index),
        )
        flux = add_intervals(flux, weighted_pairing)
    return sharp._exact_interval_value(flux)


def _split_radius(packet: FlatTopBoundPacket) -> Rational:
    return packet.passband_radius * packet.cutoff / 3


def _flat_top_bracket(packet: FlatTopBoundPacket) -> Rational:
    low_commutator = (
        (packet.transition_end + packet.passband_radius / 3) * packet.derivative_bound / 2
    )
    return packet.fourier_counting_constant * (packet.oscillation + low_commutator) + (
        packet.oscillation * packet.sobolev_constant_square_root**3
    )


def _flat_top_bound_squared(packet: FlatTopBoundPacket) -> Rational:
    return _flat_top_bracket(packet) ** 2 * packet.dissipation**3 / _split_radius(packet) ** 7


def _adaptive_flat_top_gap(packet: AdaptiveFlatTopPacket) -> Rational:
    eta = packet.eta_square_root**2
    return (
        1
        - packet.tail_defect / (packet.passband_radius**2 * eta**2)
        - packet.flat_top_flux_constant
        / (packet.stretching_efficiency_floor * packet.eta_square_root**7)
    )


def test_nonflat_quadratic_low_frequency_jet_gives_exact_q_inverse_two_flux() -> None:
    field = exact._witness_field()
    nonlinear = exact._nonlinear(field)
    packet = NonFlatCounterexamplePacket(
        base_weight=Fraction(1),
        curvature=Fraction(3, 5),
        polynomial_radius=Fraction(1, 2),
        cutoff=Fraction(6),
        maximum_frequency_squared=Fraction(max(_mode_squared(mode) for mode in field)),
    )
    symbols = {mode: _quadratic_low_frequency_symbol(mode, packet) for mode in field}
    weighted = _weighted_field(field, symbols)
    energy_transfer = exact._field_inner(field, nonlinear)
    stretching = exact._enstrophy_inner(field, nonlinear)
    weighted_flux = exact._field_inner(weighted, nonlinear)

    assert energy_transfer == exact.ZERO_GAUSSIAN
    assert stretching == (Fraction(2), Fraction())
    assert weighted_flux == (
        -packet.curvature * stretching[0] / packet.cutoff**2,
        Fraction(),
    )
    assert weighted_flux == (Fraction(-1, 30), Fraction())

    with pytest.raises(ValidationError, match="inside the polynomial window"):
        NonFlatCounterexamplePacket.model_validate(packet.model_dump() | {"cutoff": Fraction(3)})


def test_direct_fourier_commutator_identity_keeps_the_multiplier_difference() -> None:
    field = exact._witness_field()
    symbols = {mode: _rational_flat_top_symbol(_mode_squared(mode), 1) for mode in field}
    weighted = _weighted_field(field, symbols)
    advective_flux = _trilinear(field, field, weighted)
    reversed_flux = _trilinear(field, weighted, field)
    commutator = _commutator_sum(field, symbols)
    repository_flux = exact._field_inner(weighted, exact._nonlinear(field))

    assert advective_flux != exact.ZERO_GAUSSIAN
    assert reversed_flux == exact._gaussian_scale(advective_flux, Fraction(-1))
    assert commutator == exact._gaussian_scale(advective_flux, Fraction(2))
    assert repository_flux == exact._gaussian_scale(advective_flux, Fraction(-1))


def test_flat_top_constant_and_adaptive_gap_are_exact_rational_ledgers() -> None:
    bound = FlatTopBoundPacket(
        passband_radius=Fraction(3),
        transition_end=Fraction(6),
        derivative_bound=Fraction(4, 3),
        oscillation=Fraction(1),
        cutoff=Fraction(5),
        dissipation=Fraction(4),
        fourier_counting_constant=Fraction(2),
        sobolev_constant_square_root=Fraction(1),
    )
    adaptive = AdaptiveFlatTopPacket(
        passband_radius=Fraction(1),
        tail_defect=Fraction(1),
        eta_square_root=Fraction(2),
        stretching_efficiency_floor=Fraction(1),
        flat_top_flux_constant=Fraction(2),
    )

    assert _split_radius(bound) == 5
    assert _flat_top_bracket(bound) == Fraction(37, 3)
    assert _flat_top_bound_squared(bound) == Fraction(87_616, 703_125)
    assert _adaptive_flat_top_gap(adaptive) == Fraction(59, 64)

    with pytest.raises(ValidationError, match="positive"):
        AdaptiveFlatTopPacket.model_validate(
            adaptive.model_dump() | {"eta_square_root": Fraction(1)}
        )


def test_b29_sparse_triad_improves_to_q_inverse_five_but_is_not_universal() -> None:
    indices: tuple[TriadIndex, ...] = (2, 3, 5, 11, 40)
    scaled_fluxes: list[Rational] = []
    for index in indices:
        n = Fraction(index)
        expected = -2 * (n**2 - 1) / (3 * n**7)
        flux = _repository_weighted_triad_flux(index)
        assert flux == expected
        scaled_fluxes.append(abs(flux) * n**5)

    assert scaled_fluxes == sorted(scaled_fluxes)
    assert scaled_fluxes[-1] < Fraction(2, 3)
    assert scaled_fluxes[-1] > Fraction(33, 50)


def test_proof_separates_sealed_flat_top_theorem_from_unsealed_saturation() -> None:
    proof = PROOF_PATH.read_text()

    sealed_statements = (
        "Phi_(a,q)=-c S/q^2",
        "2 Phi_(a,q)",
        "|Phi_(a,q)| <= C_a D^(3/2) q^(-7/2)",
        "gamma_(a,eta)",
        "59/64",
        "order `n^(-5)`",
    )
    boundary_statements = (
        "not sealed here",
        "No weak chain rule",
        "does not prove a continuation criterion",
        "does not solve Navier--Stokes regularity",
    )

    assert all(statement in proof for statement in sealed_statements)
    assert all(statement in proof for statement in boundary_statements)
