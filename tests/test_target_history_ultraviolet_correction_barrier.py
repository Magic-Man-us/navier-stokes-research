from __future__ import annotations

from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path

import test_finite_support_clean_edge_obstruction as exact
import test_fourier_commutator_absorption_obstruction as fourier
import test_moving_normal_residual_sign_obstruction as moving
import test_target_history_material_jet_observability as history
from pydantic import BaseModel, ConfigDict

type ExactField = exact.ExactField
type SupportLedger = tuple[int, int, int, int, int]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "target-history-ultraviolet-correction-barrier.md"
)
BASE_DISSIPATION = Fraction(19, 18)
BASE_STRETCHING = Fraction(1, 216)
HIGH_H_LIMIT = Fraction(2592, 361)
HIGH_A_SQUARED_LIMIT = Fraction(18, 1) / BASE_DISSIPATION**4
CORRECTION_PAIRING_LIMIT = Fraction(-9, 1) / BASE_DISSIPATION**3


class SequencePacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    frequency: int
    alpha: Fraction
    high_amplitude: Fraction
    shape: ExactField
    enstrophy: Fraction
    stretching: Fraction
    dissipation: Fraction
    strong_h2_distance_squared: Fraction
    high_h3_squared: Fraction
    high_stretching_gradient_squared: Fraction
    high_residual_squared: Fraction
    shape_support: int
    nonlinear_support: int
    stretching_gradient_support: int


class MaterialPacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    velocity: ExactField
    covector_jet: ExactField
    high_covector_jet_squared: Fraction
    correction_pairing: Fraction
    velocity_support: int
    covector_jet_support: int
    outside_directional_support: int


class FixedWitnessPacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    correction_slope: Fraction
    acceleration_residual_squared: Fraction
    gramian_small_eigenvalue_coefficient: Fraction
    correction_l2_squared_coefficient: Fraction
    limiting_ratio_squared: Fraction


def _high_mode(frequency: int) -> exact.Mode:
    return frequency, 0, 0


def _high_pair(field: ExactField, frequency: int) -> ExactField:
    mode = _high_mode(frequency)
    negative_mode = exact._negate_mode(mode)
    return {selected: field[selected] for selected in (mode, negative_mode) if selected in field}


def _twice_high_modes(frequency: int) -> set[exact.Mode]:
    positive = {
        (2 * frequency - 1, -1, 0),
        (2 * frequency, -1, 0),
        (2 * frequency, 0, -1),
        (2 * frequency, 0, 1),
        (2 * frequency, 1, 0),
        (2 * frequency + 1, 1, 0),
    }
    return positive | {exact._negate_mode(mode) for mode in positive}


def _support_ledger(field: ExactField, frequency: int) -> SupportLedger:
    support = set(field)
    isolated = {_high_mode(frequency), exact._negate_mode(_high_mode(frequency))} & support
    fixed = {mode for mode in support if abs(mode[0]) <= 3}
    one_high = {
        mode for mode in support if frequency - 2 <= abs(mode[0]) <= frequency + 2
    } - isolated
    twice_high = {
        mode for mode in support if 2 * frequency - 1 <= abs(mode[0]) <= 2 * frequency + 1
    }
    classified = fixed | isolated | one_high | twice_high
    return (
        len(fixed),
        len(isolated),
        len(one_high),
        len(twice_high),
        len(support - classified),
    )


def _directional_domain(shape: ExactField, direction: ExactField) -> set[exact.Mode]:
    shape_support = set(shape)
    direction_support = set(direction)
    return (
        shape_support
        | direction_support
        | {
            exact._add_modes(shape_mode, direction_mode)
            for shape_mode in shape_support
            for direction_mode in direction_support
        }
    )


def _sequence_shape(frequency: int) -> tuple[ExactField, Fraction, Fraction]:
    alpha = Fraction(2 * frequency**4 - 1, 2 * frequency**4 + 1)
    high_amplitude = Fraction(2 * frequency, 2 * frequency**4 + 1)
    shape = moving._scale(fourier._build_adverse_shape(), alpha)
    exact._set_hermitian_mode(
        shape,
        _high_mode(frequency),
        (
            exact.ZERO_GAUSSIAN,
            (high_amplitude, Fraction(0)),
            exact.ZERO_GAUSSIAN,
        ),
    )
    return shape, alpha, high_amplitude


@cache
def _sequence_packet(frequency: int) -> SequencePacket:
    assert frequency >= 4
    base = fourier._build_adverse_shape()
    shape, alpha, high_amplitude = _sequence_shape(frequency)
    nonlinear = exact._nonlinear(shape)
    lambda_shape = moving._lambda(shape)
    stretching_gradient = moving._stretching_gradient(shape)
    enstrophy = moving._inner(shape, shape)
    stretching = moving._inner(shape, nonlinear)
    dissipation = moving._inner(shape, lambda_shape)
    residual = moving._add(
        moving._scale(stretching_gradient, enstrophy / stretching),
        moving._scale(lambda_shape, -2 * enstrophy / dissipation),
        moving._scale(shape, Fraction(-1)),
    )
    difference = moving._add(shape, moving._scale(base, Fraction(-1)))

    return SequencePacket(
        frequency=frequency,
        alpha=alpha,
        high_amplitude=high_amplitude,
        shape=shape,
        enstrophy=enstrophy,
        stretching=stretching,
        dissipation=dissipation,
        strong_h2_distance_squared=moving._inner(
            difference,
            moving._lambda(difference),
        ),
        high_h3_squared=2 * frequency**6 * high_amplitude**2,
        high_stretching_gradient_squared=moving._inner(
            _high_pair(stretching_gradient, frequency),
            _high_pair(stretching_gradient, frequency),
        ),
        high_residual_squared=moving._inner(
            _high_pair(residual, frequency),
            _high_pair(residual, frequency),
        ),
        shape_support=len(shape),
        nonlinear_support=len(nonlinear),
        stretching_gradient_support=len(stretching_gradient),
    )


@cache
def _material_packet(frequency: int) -> MaterialPacket:
    shape = _sequence_packet(frequency).shape
    nonlinear = exact._nonlinear(shape)
    lambda_shape = moving._lambda(shape)
    stretching = moving._inner(shape, nonlinear)
    dissipation = moving._inner(shape, lambda_shape)
    direction_z = moving._add(
        moving._scale(nonlinear, 1 / stretching),
        moving._scale(lambda_shape, -1 / dissipation),
    )
    velocity = moving._scale(direction_z, Fraction(3, 2))
    covector_jet = moving._tangent_gradient_derivative(shape, velocity)
    directional_domain = _directional_domain(shape, velocity)

    return MaterialPacket(
        velocity=velocity,
        covector_jet=covector_jet,
        high_covector_jet_squared=moving._inner(
            _high_pair(covector_jet, frequency),
            _high_pair(covector_jet, frequency),
        ),
        correction_pairing=moving._inner(covector_jet, velocity),
        velocity_support=len(velocity),
        covector_jet_support=len(covector_jet),
        outside_directional_support=len(set(covector_jet) - directional_domain),
    )


@cache
def _fixed_witness_packet(positive: bool) -> FixedWitnessPacket:
    shape = fourier._build_positive_shape() if positive else fourier._build_adverse_shape()
    target = history._target_packet(shape)
    covector_jet = moving._tangent_gradient_derivative(shape, target.velocity)
    correction_slope = moving._inner(covector_jet, target.velocity)
    velocity_squared = moving._inner(
        target.horizontal_velocity,
        target.horizontal_velocity,
    )
    acceleration_residual_squared = target.gram_determinant / velocity_squared

    return FixedWitnessPacket(
        correction_slope=correction_slope,
        acceleration_residual_squared=acceleration_residual_squared,
        gramian_small_eigenvalue_coefficient=acceleration_residual_squared / 12,
        correction_l2_squared_coefficient=correction_slope**2 / 3,
        limiting_ratio_squared=4 * correction_slope**2 / acceleration_residual_squared,
    )


def test_unit_rational_sequence_has_exact_budgets_and_separated_support() -> None:
    base = fourier._build_adverse_shape()
    base_sumset = {exact._add_modes(left, right) for left in base for right in base}

    for frequency in (4, 8, 16):
        packet = _sequence_packet(frequency)
        assert packet.alpha**2 + 2 * frequency**2 * packet.high_amplitude**2 == 1
        assert packet.enstrophy == 1
        assert packet.stretching == packet.alpha**3 * BASE_STRETCHING
        assert packet.dissipation == (
            packet.alpha**2 * BASE_DISSIPATION + 2 * frequency**4 * packet.high_amplitude**2
        )
        assert packet.strong_h2_distance_squared == (
            (1 - packet.alpha) ** 2 * BASE_DISSIPATION + 2 * frequency**4 * packet.high_amplitude**2
        )
        assert packet.high_h3_squared == 2 * frequency**6 * packet.high_amplitude**2
        assert _high_mode(frequency) not in base_sumset
        assert exact._negate_mode(_high_mode(frequency)) not in base_sumset
        assert packet.high_stretching_gradient_squared == 0
        assert packet.shape_support == 10
        assert packet.nonlinear_support == 36
        assert packet.stretching_gradient_support == 36


def test_high_residual_pair_is_exact_and_does_not_vanish() -> None:
    for frequency in (4, 8, 16, 32):
        packet = _sequence_packet(frequency)
        expected = (
            2
            * frequency**2
            * packet.high_amplitude**2
            * (1 + 2 * frequency**2 / packet.dissipation) ** 2
        )
        assert packet.high_residual_squared == expected

    packet = _sequence_packet(32)
    assert abs(packet.high_residual_squared - HIGH_H_LIMIT) < Fraction(1, 50)
    assert packet.high_residual_squared > 7


def test_sequence_is_strong_h2_and_uniform_h3_but_not_higher() -> None:
    packets = tuple(_sequence_packet(frequency) for frequency in (4, 8, 16, 32))
    assert all(
        later.strong_h2_distance_squared < earlier.strong_h2_distance_squared
        for earlier, later in pairwise(packets)
    )
    assert packets[-1].strong_h2_distance_squared < Fraction(1, 500)
    assert all(packet.high_h3_squared < 2 for packet in packets)
    assert packets[-1].high_h3_squared > Fraction(199, 100)

    higher_high_terms = tuple(
        2 * packet.frequency**7 * packet.high_amplitude**2 for packet in packets
    )
    assert all(later > earlier for earlier, later in pairwise(higher_high_terms))
    assert higher_high_terms[-1] > 60


def test_material_covector_jet_has_the_exact_ultraviolet_leading_terms() -> None:
    material = _material_packet(80)
    scaled_high_energy = material.high_covector_jet_squared / 80**4
    assert abs(scaled_high_energy - HIGH_A_SQUARED_LIMIT) < Fraction(1, 10)
    assert material.outside_directional_support == 0
    assert (material.velocity_support, material.covector_jet_support) == (40, 158)

    far_packet = _sequence_packet(8192)
    far_material = _material_packet(8192)
    scaled_pairing = far_material.correction_pairing / 8192**2
    assert abs(scaled_pairing - CORRECTION_PAIRING_LIMIT) < 1
    assert far_packet.dissipation > 1
    assert far_material.outside_directional_support == 0
    assert (far_material.velocity_support, far_material.covector_jet_support) == (40, 158)

    for frequency, packet in ((80, material), (8192, far_material)):
        assert _support_ledger(packet.velocity, frequency) == (26, 2, 12, 0, 0)
        assert _support_ledger(packet.covector_jet, frequency) == (80, 2, 64, 12, 0)
        twice_high_modes = _twice_high_modes(frequency)
        twice_high_jet = {
            mode: packet.covector_jet[mode]
            for mode in twice_high_modes
            if mode in packet.covector_jet
        }
        assert set(twice_high_jet) == twice_high_modes
        assert twice_high_modes.isdisjoint(packet.velocity)
        assert moving._inner(twice_high_jet, packet.velocity) == 0


def test_fixed_witness_short_time_correction_is_not_perturbative() -> None:
    expected = (
        (
            Fraction(-7_613_409_690_063, 260_642),
            Fraction(92_430_154_449_103_041, 50_027_380),
        ),
        (
            Fraction(-7_758_421_962_025, 1_054_152),
            Fraction(
                1_094_974_497_517_399_046_413_225,
                132_645_945_769_216,
            ),
        ),
    )
    for positive, values in zip((False, True), expected, strict=True):
        packet = _fixed_witness_packet(positive)
        assert (
            packet.correction_slope,
            packet.acceleration_residual_squared,
        ) == values
        assert packet.gramian_small_eigenvalue_coefficient > 0
        assert packet.correction_l2_squared_coefficient > 0
        assert packet.limiting_ratio_squared > 0


def test_proof_states_the_conditional_theorem_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "alpha_N=(2N^4-1)/(2N^4+1)",
        "a_N=2N/(2N^4+1)",
        "2592/361",
        "18 N^4/D_0^4",
        "-52488/6859",
        "twice-high sidebands",
        "strongly in H^2",
        "uniformly bounded in H^3",
        "2|gamma|/||b_perp||_E",
        "finite-dimensional history coercivity",
        "cutoff-uniform tail compactness",
        "covector-jet correction control",
        "does not prove regularity",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
