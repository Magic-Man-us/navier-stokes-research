from __future__ import annotations

from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Literal

import test_arbitrary_local_weight_common_fiber_obstruction as b23
import test_finite_support_clean_edge_obstruction as exact
import test_fourier_commutator_absorption_obstruction as fourier
import test_moving_normal_residual_sign_obstruction as moving
import test_weighted_normal_residual_monomial_obstruction as weighted
from pydantic import BaseModel, ConfigDict

type EnvelopeWitness = Literal["positive_shell_rate", "negative_shell_rate"]
type ExactField = exact.ExactField
type ShellLedger = dict[int, Fraction]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "monotone-shell-envelope-common-fiber-obstruction.md"
)
SHELLS = frozenset({1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 14, 21})
WITNESS_SOURCE: dict[EnvelopeWitness, b23.WitnessName] = {
    "positive_shell_rate": "exclude_nonnegative_1",
    "negative_shell_rate": "exclude_nonnegative_2",
}


class ShellEnvelopePacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    norm: Fraction
    stretching: Fraction
    dissipation: Fraction
    relative_dissipation_rate: Fraction
    residual: ExactField
    residual_rate: ExactField
    shortened_residual_rate: ExactField
    shell_energies: ShellLedger
    shell_rates: ShellLedger
    shortened_shell_rates: ShellLedger
    derivative_support: int
    outside_directional_support: int


def _shell_ledgers(
    residual: ExactField,
    residual_rate: ExactField,
    norm: Fraction,
) -> tuple[ShellLedger, ShellLedger]:
    shell_energies: ShellLedger = {}
    shell_rates: ShellLedger = {}
    shell_rate_imaginary: ShellLedger = {}
    for mode, residual_coefficient in residual.items():
        mode_squared = exact._mode_squared(mode)
        rate_coefficient = residual_rate.get(mode, exact.ZERO_VECTOR)
        energy = exact._vector_dot(
            exact._vector_conjugate(residual_coefficient),
            residual_coefficient,
        )
        rate = exact._vector_dot(
            exact._vector_conjugate(residual_coefficient),
            rate_coefficient,
        )
        assert energy[1] == 0
        shell_energies[mode_squared] = (
            shell_energies.get(mode_squared, Fraction()) + mode_squared * energy[0] / norm
        )
        shell_rates[mode_squared] = (
            shell_rates.get(mode_squared, Fraction()) + 2 * mode_squared * rate[0] / norm
        )
        shell_rate_imaginary[mode_squared] = (
            shell_rate_imaginary.get(mode_squared, Fraction()) + 2 * mode_squared * rate[1] / norm
        )
    assert all(value == 0 for value in shell_rate_imaginary.values())
    assert all(value > 0 for value in shell_energies.values())
    return shell_energies, shell_rates


def _shell_packet(shape: ExactField) -> ShellEnvelopePacket:
    norm = moving._inner(shape, shape)
    nonlinear = exact._nonlinear(shape)
    lambda_shape = moving._lambda(shape)
    stretching = moving._inner(shape, nonlinear)
    dissipation = moving._inner(shape, lambda_shape)
    stretching_gradient = moving._stretching_gradient(shape)

    tangent_gradient = moving._add(
        moving._scale(stretching_gradient, norm / stretching),
        moving._scale(lambda_shape, -2 * norm / dissipation),
        moving._scale(shape, Fraction(-1)),
    )
    direction_y = moving._add(
        moving._scale(nonlinear, norm / (2 * stretching)),
        moving._scale(shape, Fraction(-1, 2)),
    )
    direction_z = moving._add(
        moving._scale(nonlinear, norm / stretching),
        moving._scale(lambda_shape, -norm / dissipation),
    )
    frame = direction_y, direction_z
    gram = moving._gram(frame)
    coefficients = moving._solve(
        gram,
        tuple(moving._inner(tangent_gradient, field) for field in frame),
    )
    residual = moving._add(
        tangent_gradient,
        moving._scale(direction_y, -coefficients[0]),
        moving._scale(direction_z, -coefficients[1]),
    )
    assert all(moving._inner(residual, field) == 0 for field in frame)

    velocity = moving._scale(direction_z, Fraction(3, 2))
    stretching_rate = moving._stretching_derivative(shape, velocity)
    dissipation_rate = 2 * moving._inner(velocity, lambda_shape)
    stretching_gradient_rate = moving._stretching_gradient_derivative(shape, velocity)
    tangent_gradient_rate = weighted._bar_tangent_projection(
        shape,
        norm,
        moving._add(
            moving._scale(stretching_gradient_rate, norm / stretching),
            moving._scale(
                stretching_gradient,
                -norm * stretching_rate / stretching**2,
            ),
            moving._scale(moving._lambda(velocity), -2 * norm / dissipation),
            moving._scale(
                lambda_shape,
                2 * norm * dissipation_rate / dissipation**2,
            ),
            moving._scale(velocity, Fraction(-1)),
        ),
    )

    nonlinear_rate = exact._linearized_nonlinear(shape, velocity)
    direction_y_rate = weighted._bar_tangent_projection(
        shape,
        norm,
        moving._add(
            moving._scale(nonlinear_rate, norm / (2 * stretching)),
            moving._scale(
                nonlinear,
                -norm * stretching_rate / (2 * stretching**2),
            ),
            moving._scale(velocity, Fraction(-1, 2)),
        ),
    )
    direction_z_rate = weighted._bar_tangent_projection(
        shape,
        norm,
        moving._add(
            moving._scale(nonlinear_rate, norm / stretching),
            moving._scale(
                nonlinear,
                -norm * stretching_rate / stretching**2,
            ),
            moving._scale(moving._lambda(velocity), -norm / dissipation),
            moving._scale(
                lambda_shape,
                norm * dissipation_rate / dissipation**2,
            ),
        ),
    )
    frame_rate = direction_y_rate, direction_z_rate
    shortened_residual_rate = moving._add(
        tangent_gradient_rate,
        moving._scale(direction_y_rate, -coefficients[0]),
        moving._scale(direction_z_rate, -coefficients[1]),
    )

    gram_rate = tuple(
        tuple(
            moving._inner(frame_rate[row], frame[column])
            + moving._inner(frame[row], frame_rate[column])
            for column in range(2)
        )
        for row in range(2)
    )
    action_rate = tuple(
        moving._inner(frame_rate[index], tangent_gradient)
        + moving._inner(frame[index], tangent_gradient_rate)
        for index in range(2)
    )
    coefficient_rate_right = tuple(
        action_rate[row] - sum(gram_rate[row][column] * coefficients[column] for column in range(2))
        for row in range(2)
    )
    coefficient_rates = moving._solve(gram, coefficient_rate_right)
    assert (
        tuple(
            sum(gram[row][column] * coefficient_rates[column] for column in range(2))
            for row in range(2)
        )
        == coefficient_rate_right
    )

    residual_rate = weighted._bar_tangent_projection(
        shape,
        norm,
        moving._add(
            shortened_residual_rate,
            moving._scale(direction_y, -coefficient_rates[0]),
            moving._scale(direction_z, -coefficient_rates[1]),
        ),
    )
    assert all(
        moving._inner(residual_rate, frame[index]) + moving._inner(residual, frame_rate[index]) == 0
        for index in range(2)
    )
    assert moving._inner(shape, residual_rate) == 0
    assert moving._inner(velocity, residual) == 0

    shell_energies, shell_rates = _shell_ledgers(residual, residual_rate, norm)
    _, shortened_shell_rates = _shell_ledgers(residual, shortened_residual_rate, norm)
    shape_support = set(shape)
    velocity_support = set(velocity)
    directional_domain = (
        shape_support
        | velocity_support
        | {
            exact._add_modes(shape_mode, velocity_mode)
            for shape_mode in shape_support
            for velocity_mode in velocity_support
        }
    )

    return ShellEnvelopePacket(
        norm=norm,
        stretching=stretching,
        dissipation=dissipation,
        relative_dissipation_rate=dissipation_rate / dissipation,
        residual=residual,
        residual_rate=residual_rate,
        shortened_residual_rate=shortened_residual_rate,
        shell_energies=shell_energies,
        shell_rates=shell_rates,
        shortened_shell_rates=shortened_shell_rates,
        derivative_support=len(residual_rate),
        outside_directional_support=len(set(residual_rate) - directional_domain),
    )


@cache
def _b23_shell_packet(name: EnvelopeWitness) -> ShellEnvelopePacket:
    return _shell_packet(b23._build(WITNESS_SOURCE[name]))


def _profile_rate(packet: ShellEnvelopePacket, power: int) -> Fraction:
    normalized_dissipation = packet.dissipation / packet.norm
    result = Fraction()
    for shell, shell_rate in packet.shell_rates.items():
        coordinate = Fraction(shell) / normalized_dissipation
        profile = 1 + coordinate**power
        derivative = Fraction() if power == 0 else power * coordinate ** (power - 1)
        result += (
            profile * shell_rate
            - packet.relative_dissipation_rate
            * coordinate
            * derivative
            * packet.shell_energies[shell]
        )
    return result


def test_common_fiber_has_opposite_exact_shellwise_material_rates() -> None:
    positive = _b23_shell_packet("positive_shell_rate")
    negative = _b23_shell_packet("negative_shell_rate")

    assert {
        (packet.norm, packet.stretching, packet.dissipation) for packet in (positive, negative)
    } == {(Fraction(13_600), Fraction(6_052), Fraction(63_200))}
    assert (
        positive.dissipation / positive.norm
        == negative.dissipation / negative.norm
        == Fraction(
            79,
            17,
        )
    )
    assert set(positive.shell_energies) == set(negative.shell_energies) == SHELLS
    assert set(positive.shell_rates) == set(negative.shell_rates) == SHELLS
    assert positive.relative_dissipation_rate == Fraction(-833_988, 2_777_245) < 0
    assert negative.relative_dissipation_rate == Fraction(3_199_197, 555_449) > 0
    assert all(rate > 0 for rate in positive.shell_rates.values())
    assert all(rate < 0 for rate in negative.shell_rates.values())
    assert all(energy > 0 for energy in positive.shell_energies.values())
    assert all(energy > 0 for energy in negative.shell_energies.values())


def test_full_moving_projector_derivative_is_required_shellwise() -> None:
    for name in WITNESS_SOURCE:
        packet = _b23_shell_packet(name)
        stored = b23._packet(WITNESS_SOURCE[name])
        assert sum(packet.shell_rates.values(), start=Fraction()) == stored.c_zero
        assert (
            2 * moving._inner(packet.residual, packet.residual_rate) / packet.norm == stored.c_zero
        )
        assert packet.shortened_shell_rates != packet.shell_rates
        assert packet.residual_rate != packet.shortened_residual_rate
        assert packet.derivative_support == 154
        assert packet.outside_directional_support == 0
        for field in (packet.residual, packet.residual_rate):
            assert exact.ZERO_MODE not in field
            assert all(
                exact._vector_dot(exact._mode_vector(mode), coefficient) == exact.ZERO_GAUSSIAN
                for mode, coefficient in field.items()
            )
            assert all(
                field[exact._negate_mode(mode)] == exact._vector_conjugate(coefficient)
                for mode, coefficient in field.items()
            )


def test_positive_monotone_normalized_shell_profiles_keep_opposite_signs() -> None:
    positive = _b23_shell_packet("positive_shell_rate")
    negative = _b23_shell_packet("negative_shell_rate")
    for power in range(4):
        assert _profile_rate(positive, power) > 0
        assert _profile_rate(negative, power) < 0


def test_smaller_b20_pair_is_misleadingly_one_sided() -> None:
    expected = (
        (Fraction(1), Fraction(1, 216), Fraction(19, 18), Fraction(1944, 361), {1, 2, 3, 5}),
        (Fraction(1), Fraction(1, 500), Fraction(66, 25), Fraction(175, 726), {1, 2, 3, 5, 6, 9}),
    )
    for shape, values in zip(
        (fourier._build_adverse_shape(), fourier._build_positive_shape()),
        expected,
        strict=True,
    ):
        packet = _shell_packet(shape)
        norm, stretching, dissipation, relative_dissipation_rate, shells = values
        assert (
            packet.norm,
            packet.stretching,
            packet.dissipation,
            packet.relative_dissipation_rate,
        ) == (norm, stretching, dissipation, relative_dissipation_rate)
        assert set(packet.shell_rates) == shells
        assert all(rate < 0 for rate in packet.shell_rates.values())
        assert packet.relative_dissipation_rate > 0


def test_proof_states_envelope_theorem_exact_criterion_and_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "F_psi=sum_m psi(m/D) E_m",
        "psi(x_m) C_m-r_D x_m psi'(x_m) E_m",
        "polar-cone criterion",
        "833988/2777245",
        "3199197/555449",
        "{1,2,3,4,5,6,8,9,10,11,13,14,21}",
        "critical dilation",
        "both B20 shell-rate ledgers are negative",
        "off-diagonal",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
