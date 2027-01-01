from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Annotated

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ns_persistence.certification.intervals import (
    add_intervals,
    complex_conjugate,
    point_interval,
    scale_interval,
    vector_real_inner_product,
)
from ns_persistence.sparse_diagnostics import sparse_rhs
from ns_persistence.types import (
    ExactComplexInterval,
    ExactSparseFourierField,
    ExactVectorInterval,
    FourierMode,
    RationalIntervalBounds,
)

type Rational = Fraction
type UnitIntervalRational = Annotated[Fraction, Field(ge=0, le=1)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type HolderExponent = Annotated[Fraction, Field(gt=0, le=1)]
type TriadIndex = Annotated[int, Field(ge=2)]
type ContactOrder = Annotated[int, Field(ge=1)]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "smooth-filter-triad-cancellation-frontier.md"
)


class ExactPacket(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class TriadWeightPacket(ExactPacket):
    index: TriadIndex
    low_weight: UnitIntervalRational
    boundary_weight: UnitIntervalRational
    outer_weight: UnitIntervalRational


class HolderRatePacket(ExactPacket):
    exponent: HolderExponent


class C1CoefficientPacket(ExactPacket):
    cutoff_ratio: PositiveRational
    value_at_zero: UnitIntervalRational
    value_at_boundary: UnitIntervalRational
    derivative_at_boundary: Rational


class FlatContactPacket(ExactPacket):
    index: TriadIndex
    contact_order: ContactOrder


class NarrowingSymbolPacket(ExactPacket):
    index: TriadIndex
    transition_weight_at_zero: UnitIntervalRational
    transition_weight_at_one: UnitIntervalRational


def _point_complex(real: Rational, imaginary: Rational = Fraction()) -> ExactComplexInterval:
    return point_interval(real), point_interval(imaginary)


def _point_vector(
    first: ExactComplexInterval,
    second: ExactComplexInterval,
    third: ExactComplexInterval,
) -> ExactVectorInterval:
    return first, second, third


def _negate_mode(mode: FourierMode) -> FourierMode:
    return -mode[0], -mode[1], -mode[2]


def _conjugate_vector(vector: ExactVectorInterval) -> ExactVectorInterval:
    return (
        complex_conjugate(vector[0]),
        complex_conjugate(vector[1]),
        complex_conjugate(vector[2]),
    )


def _exact_triad_field(index: TriadIndex) -> ExactSparseFourierField:
    n = Fraction(index)
    zero = _point_complex(Fraction())
    p: FourierMode = (0, 1, 0)
    k: FourierMode = (index, 0, 0)
    r: FourierMode = (index, -1, 0)
    positive: ExactSparseFourierField = {
        p: _point_vector(_point_complex(Fraction(1)), zero, zero),
        k: _point_vector(zero, _point_complex(Fraction(), 1 / n**2), zero),
        r: _point_vector(_point_complex(1 / n**3), _point_complex(1 / n**2), zero),
    }
    return positive | {
        _negate_mode(mode): _conjugate_vector(coefficient) for mode, coefficient in positive.items()
    }


def _exact_value(interval: RationalIntervalBounds) -> Rational:
    assert interval[0] == interval[1]
    return Fraction(interval[0])


def _mode_weight(mode: FourierMode, packet: TriadWeightPacket) -> Rational:
    squared_length = sum(component**2 for component in mode)
    if squared_length == 1:
        return packet.low_weight
    if squared_length == packet.index**2:
        return packet.boundary_weight
    if squared_length == packet.index**2 + 1:
        return packet.outer_weight
    raise AssertionError(f"unexpected velocity support mode: {mode}")


def _repository_weighted_flux(packet: TriadWeightPacket) -> Rational:
    field = _exact_triad_field(packet.index)
    nonlinear = sparse_rhs(
        field,
        inverse_sqrt_volume=point_interval(Fraction(1)),
        viscosity=Fraction(),
    ).field
    result = point_interval(Fraction())
    for mode, coefficient in field.items():
        transfer = vector_real_inner_product(coefficient, nonlinear[mode])
        result = add_intervals(result, scale_interval(transfer, _mode_weight(mode, packet)))
    return _exact_value(result)


def _ledger_weighted_flux(packet: TriadWeightPacket) -> Rational:
    n = Fraction(packet.index)
    common = 2 / n**5
    return common * (
        packet.low_weight - n**2 * packet.boundary_weight + (n**2 - 1) * packet.outer_weight
    )


def _difference_weighted_flux(packet: TriadWeightPacket) -> Rational:
    n = Fraction(packet.index)
    return (
        2 * (packet.outer_weight - packet.boundary_weight) / n**3
        + 2 * (packet.low_weight - packet.outer_weight) / n**5
    )


def _raw_enstrophy_squared(index: TriadIndex) -> Rational:
    n = Fraction(index)
    return 2 * (1 + 1 / n**2 + (n**2 + 1) ** 2 / n**6)


def _raw_dissipation(index: TriadIndex) -> Rational:
    n = Fraction(index)
    return 2 * (2 + (n**2 + 1) ** 3 / n**6)


def _normalized_dissipation(index: TriadIndex) -> Rational:
    return _raw_dissipation(index) / _raw_enstrophy_squared(index)


def _holder_decay_exponent(packet: HolderRatePacket) -> Rational:
    return min(Fraction(5), 3 + 2 * packet.exponent)


def _c1_raw_coefficient(packet: C1CoefficientPacket) -> Rational:
    boundary_radius = 1 / packet.cutoff_ratio
    return boundary_radius * packet.derivative_at_boundary + 2 * (
        packet.value_at_zero - packet.value_at_boundary
    )


def _rational_smooth_weight_packet_at_cutoff(
    index: TriadIndex,
    cutoff: PositiveRational,
) -> TriadWeightPacket:
    n = Fraction(index)
    q = cutoff
    return TriadWeightPacket(
        index=index,
        low_weight=q**4 / (q**2 + 1) ** 2,
        boundary_weight=q**4 / (q**2 + n**2) ** 2,
        outer_weight=q**4 / (q**2 + n**2 + 1) ** 2,
    )


def _rational_smooth_weight_packet(index: TriadIndex) -> TriadWeightPacket:
    return _rational_smooth_weight_packet_at_cutoff(index, Fraction(index))


def _flat_contact_weight_packet(packet: FlatContactPacket) -> TriadWeightPacket:
    n = Fraction(packet.index)
    mismatch = 1 / n ** (2 * packet.contact_order)
    return TriadWeightPacket(
        index=packet.index,
        low_weight=Fraction(1),
        boundary_weight=Fraction(1),
        outer_weight=1 - mismatch,
    )


def _narrowing_weight_packet(packet: NarrowingSymbolPacket) -> TriadWeightPacket:
    return TriadWeightPacket(
        index=packet.index,
        low_weight=Fraction(1),
        boundary_weight=packet.transition_weight_at_zero,
        outer_weight=packet.transition_weight_at_one,
    )


def _h2_sections(proof: str) -> tuple[tuple[str, str], ...]:
    sections: list[tuple[str, str]] = []
    current_heading: str | None = None
    current_lines: list[str] = []
    for line in proof.splitlines():
        if line.startswith("## "):
            if current_heading is not None:
                sections.append((current_heading, "\n".join(current_lines)))
            current_heading = line.removeprefix("## ")
            current_lines = []
        elif current_heading is not None:
            current_lines.append(line)
    if current_heading is not None:
        sections.append((current_heading, "\n".join(current_lines)))
    return tuple(sections)


def test_repository_convolution_reconstructs_the_exact_general_weight_formula() -> None:
    weights = (
        (Fraction(1), Fraction(1), Fraction()),
        (Fraction(7, 9), Fraction(5, 8), Fraction(2, 7)),
        (Fraction(1), Fraction(1), Fraction(1)),
        (Fraction(1), Fraction(), Fraction()),
    )
    for index in (2, 3, 5, 11):
        for low_weight, boundary_weight, outer_weight in weights:
            packet = TriadWeightPacket(
                index=index,
                low_weight=low_weight,
                boundary_weight=boundary_weight,
                outer_weight=outer_weight,
            )
            assert _repository_weighted_flux(packet) == _ledger_weighted_flux(packet)
            assert _ledger_weighted_flux(packet) == _difference_weighted_flux(packet)


def test_sharp_boundary_jump_is_exactly_the_q_cubed_family() -> None:
    for index in (2, 3, 5, 11, 64):
        packet = TriadWeightPacket(
            index=index,
            low_weight=Fraction(1),
            boundary_weight=Fraction(1),
            outer_weight=Fraction(),
        )
        n = Fraction(index)
        scaled_raw_flux = n**3 * _repository_weighted_flux(packet)

        assert scaled_raw_flux == -2 + 2 / n**2
        assert n**2 * (scaled_raw_flux + 2) == 2
        assert _normalized_dissipation(index) < 3


def test_continuous_c1_rational_symbol_cancels_q_cubed_and_has_q_fifth_limit() -> None:
    coefficient = C1CoefficientPacket(
        cutoff_ratio=Fraction(1),
        value_at_zero=Fraction(1),
        value_at_boundary=Fraction(1, 4),
        derivative_at_boundary=Fraction(-1, 2),
    )
    assert _c1_raw_coefficient(coefficient) == 1

    indices: tuple[TriadIndex, ...] = (2, 4, 8, 16, 64)
    scaled_fluxes = tuple(
        Fraction(index) ** 5 * _repository_weighted_flux(_rational_smooth_weight_packet(index))
        for index in indices
    )
    assert scaled_fluxes == tuple(sorted(scaled_fluxes))
    assert all(0 < value < 1 for value in scaled_fluxes)
    assert all(
        1 - value < 4 / Fraction(index) ** 2
        for index, value in zip(indices, scaled_fluxes, strict=True)
    )
    assert scaled_fluxes[-1] > Fraction(999, 1000)


def test_q_fifth_verdict_requires_the_cutoff_to_remain_comparable_to_the_triad_scale() -> None:
    indices: tuple[TriadIndex, ...] = (4, 8, 16, 64)
    scaled_by_n_ninth = tuple(
        Fraction(index) ** 9
        * _repository_weighted_flux(
            _rational_smooth_weight_packet_at_cutoff(index, Fraction(index) ** 2)
        )
        for index in indices
    )

    assert all(0 < value < 6 for value in scaled_by_n_ninth)
    assert scaled_by_n_ninth == tuple(sorted(scaled_by_n_ninth))
    assert scaled_by_n_ninth[-1] > Fraction(599, 100)

    for index in indices:
        n = Fraction(index)
        cutoff = n**2
        raw_flux = _repository_weighted_flux(
            _rational_smooth_weight_packet_at_cutoff(index, cutoff)
        )
        assert cutoff**5 * raw_flux > n


def test_holder_modulus_gives_the_exact_family_decay_exponent() -> None:
    assert _holder_decay_exponent(HolderRatePacket(exponent=Fraction(1, 4))) == Fraction(7, 2)
    assert _holder_decay_exponent(HolderRatePacket(exponent=Fraction(3, 4))) == Fraction(9, 2)
    assert _holder_decay_exponent(HolderRatePacket(exponent=Fraction(1))) == 5

    with pytest.raises(ValidationError):
        HolderRatePacket(exponent=Fraction(5, 4))


def test_compact_plateau_and_support_placements_have_exact_family_fluxes() -> None:
    for index in (2, 5, 17):
        plateau_packet = TriadWeightPacket(
            index=index,
            low_weight=Fraction(1),
            boundary_weight=Fraction(1),
            outer_weight=Fraction(1),
        )
        outer_packet = TriadWeightPacket(
            index=index,
            low_weight=Fraction(1),
            boundary_weight=Fraction(),
            outer_weight=Fraction(),
        )
        n = Fraction(index)

        assert _repository_weighted_flux(plateau_packet) == 0
        assert _repository_weighted_flux(outer_packet) == 2 / n**5

    for order in (1, 2, 4, 8):
        contact = FlatContactPacket(index=11, contact_order=order)
        weighted = _flat_contact_weight_packet(contact)
        n = Fraction(contact.index)
        scaled_flux = n ** (3 + 2 * order) * _difference_weighted_flux(weighted)
        assert scaled_flux == -2 + 2 / n**2


def test_q_dependent_smooth_narrowing_restores_a_q_cubed_family() -> None:
    for index in (2, 4, 16, 64):
        narrowing = NarrowingSymbolPacket(
            index=index,
            transition_weight_at_zero=Fraction(9, 16),
            transition_weight_at_one=Fraction(1, 4),
        )
        weighted = _narrowing_weight_packet(narrowing)
        n = Fraction(index)
        scaled_raw_flux = n**3 * _repository_weighted_flux(weighted)

        assert scaled_raw_flux == Fraction(-5, 8) + Fraction(3, 2) / n**2
        assert n**2 * (scaled_raw_flux + Fraction(5, 8)) == Fraction(3, 2)


def test_proof_keeps_family_theorems_separate_from_unproved_general_claims() -> None:
    sections = _h2_sections(PROOF_PATH.read_text())
    headings = tuple(heading for heading, _body in sections)
    proposed_index = headings.index("Subsequent universal theorem and unsealed sharpness frontier")
    exact_body = "\n".join(body for _heading, body in sections[:proposed_index])
    proposed_body = sections[proposed_index][1]

    assert headings[:3] == (
        "Exact scope",
        "Exact B29 transfer ledger",
        "Exact general radial-weight formula",
    )
    assert "Every theorem above is restricted to the B29 three-mode family" in exact_body
    assert "`q_n/n->alpha` in `(0,infinity)`" in exact_body
    assert "B32 commutator theorem" in proposed_body
    assert "arbitrary fields" in proposed_body
    assert "many-triad" in proposed_body
    assert "construction or lower bound is proved" in proposed_body
