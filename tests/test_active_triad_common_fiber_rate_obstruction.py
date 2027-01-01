from __future__ import annotations

from fractions import Fraction
from itertools import combinations_with_replacement
from pathlib import Path

import test_additional_c_weight_fiber_reduction as b25
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_nonlinear_weight_log_gradient_robustness as phase_source

type ExactField = exact.ExactField
type TriadOrbit = tuple[exact.Mode, exact.Mode, exact.Mode]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "active-triad-common-fiber-rate-obstruction.md"
)
MODE_X = (1, 0, 0)
MODE_Y = (0, 1, 0)
MODE_Z = (1, 1, 0)
MODE_ONE = (0, 0, 1)
MODE_SHELL = (1, 2, 0)
MODE_TWIST = (0, 2, 1)


def _negate_mode(mode: exact.Mode) -> exact.Mode:
    return -mode[0], -mode[1], -mode[2]


def _restricted(shape: ExactField, representatives: set[exact.Mode]) -> ExactField:
    return {
        mode: value
        for mode, value in shape.items()
        if mode in representatives or tuple(-entry for entry in mode) in representatives
    }


def _mode_energy(shape: ExactField, mode: exact.Mode) -> Fraction:
    restricted = _restricted(shape, {mode})
    return moving._inner(restricted, restricted)


def _triad_coefficients(
    shape: ExactField, representatives: set[exact.Mode]
) -> tuple[Fraction, ...]:
    restricted = _restricted(shape, representatives)
    nonlinear = exact._nonlinear(restricted)
    return (
        moving._inner(restricted, nonlinear),
        moving._inner(moving._lambda(restricted), nonlinear),
    )


def _triad_orbits(shape: ExactField) -> set[TriadOrbit]:
    def canonical(triad: TriadOrbit) -> TriadOrbit:
        direct_modes = sorted(triad)
        negated_modes = sorted(_negate_mode(mode) for mode in triad)
        direct = direct_modes[0], direct_modes[1], direct_modes[2]
        negated = negated_modes[0], negated_modes[1], negated_modes[2]
        return min(direct, negated)

    return {
        canonical(triad)
        for triad in combinations_with_replacement(sorted(shape), 3)
        if all(sum(mode[coordinate] for mode in triad) == 0 for coordinate in range(3))
    }


def _algebraic_phase_roots() -> tuple[
    tuple[b25.QuadraticNumber, b25.QuadraticNumber],
    tuple[b25.QuadraticNumber, b25.QuadraticNumber],
]:
    crossing_constant = Fraction(14_311_077_818_437_253, 7_507_251_984_375)
    crossing_cosine = Fraction(-155_918, 65)
    crossing_sine = Fraction(-257_054, 2_535)
    radius_squared = crossing_cosine**2 + crossing_sine**2
    radicand = radius_squared - crossing_constant**2
    positive = (
        b25._quadratic(
            -crossing_constant * crossing_cosine / radius_squared,
            -crossing_sine / radius_squared,
            radicand,
        ),
        b25._quadratic(
            -crossing_constant * crossing_sine / radius_squared,
            crossing_cosine / radius_squared,
            radicand,
        ),
    )
    negative = (
        b25._quadratic(
            -crossing_constant * crossing_cosine / radius_squared,
            crossing_sine / radius_squared,
            radicand,
        ),
        b25._quadratic(
            -crossing_constant * crossing_sine / radius_squared,
            -crossing_cosine / radius_squared,
            radicand,
        ),
    )
    return positive, negative


def _fiber_scales(
    x: Fraction,
    y: Fraction,
    z: Fraction,
) -> tuple[Fraction, Fraction, Fraction]:
    shell = (39 / (y * z) + 4 * x) / 43
    one_squared = (145 - 56 * x**2 - 20 * y**2 - 33 * z**2) / 36
    twist_squared = (4_671 - 11 * z**2 - 4_120 * shell**2) / 1_500
    return shell, one_squared, twist_squared


def _fiber_invariants(
    x: Fraction,
    y: Fraction,
    z: Fraction,
) -> tuple[Fraction, ...]:
    shell, one_squared, twist_squared = _fiber_scales(x, y, z)
    norm = (
        56 * x**2
        + 20 * y**2
        + 44 * z**2
        + 36 * one_squared
        + 4_120 * shell**2
        + 1_500 * twist_squared
    )
    stretching = -32 * x * y * z + 344 * y * z * shell
    dissipation = (
        56 * x**2
        + 20 * y**2
        + 88 * z**2
        + 36 * one_squared
        + 20_600 * shell**2
        + 7_500 * twist_squared
    )
    spectral_moment = (
        56 * x**2
        + 20 * y**2
        + 176 * z**2
        + 36 * one_squared
        + 103_000 * shell**2
        + 37_500 * twist_squared
    )
    weighted_stretching = -96 * x * y * z + 1_464 * y * z * shell
    return norm, stretching, dissipation, spectral_moment, weighted_stretching


def test_exact_mode_energies_and_two_active_triad_coefficients() -> None:
    shape = phase_source._phase_shape("1")
    assert {
        mode: _mode_energy(shape, mode)
        for mode in (MODE_X, MODE_Y, MODE_Z, MODE_ONE, MODE_SHELL, MODE_TWIST)
    } == {
        MODE_X: Fraction(56),
        MODE_Y: Fraction(20),
        MODE_Z: Fraction(44),
        MODE_ONE: Fraction(36),
        MODE_SHELL: Fraction(4_120),
        MODE_TWIST: Fraction(1_500),
    }
    assert _triad_coefficients(shape, {MODE_X, MODE_Y, MODE_Z}) == (
        Fraction(-32),
        Fraction(-96),
    )
    assert _triad_coefficients(shape, {MODE_Y, MODE_Z, MODE_SHELL}) == (
        Fraction(344),
        Fraction(1_464),
    )


def test_signed_zero_sum_orbits_and_full_field_phase_invariants_are_complete() -> None:
    shape = phase_source._phase_shape("1")
    assert _triad_orbits(shape) == {
        ((-1, -2, 0), (0, 1, 0), (1, 1, 0)),
        ((-1, -1, 0), (0, 1, 0), (1, 0, 0)),
    }
    for phase in (
        (Fraction(3, 5), Fraction()),
        (Fraction(), Fraction(3, 5)),
        (Fraction(-3, 5), Fraction()),
        (Fraction(), Fraction(-3, 5)),
    ):
        full_shape = b25._phase_shape(phase)
        nonlinear = exact._nonlinear(full_shape)
        assert moving._inner(full_shape, nonlinear) == -32 + 344 == 312
        assert moving._inner(moving._lambda(full_shape), nonlinear) == -96 + 1_464 == 1_368


def test_parameter_elimination_fixes_q_s_d_and_reduces_q_t() -> None:
    samples = (
        (Fraction(1), Fraction(1), Fraction(1)),
        (Fraction(9, 10), Fraction(11, 10), Fraction(1)),
        (Fraction(101, 100), Fraction(99, 100), Fraction(1)),
    )
    for x, y, z in samples:
        shell, one_squared, twist_squared = _fiber_scales(x, y, z)
        assert one_squared > 0
        assert twist_squared > 0
        norm, stretching, dissipation, spectral_moment, weighted_stretching = _fiber_invariants(
            x, y, z
        )
        assert (norm, stretching, dissipation) == (
            Fraction(4_816),
            Fraction(312),
            Fraction(23_500),
        )
        assert spectral_moment == 116_920 - 132 * z**2
        assert weighted_stretching == (57_096 + 1_728 * x * y * z) / 43
        assert shell == (39 / (y * z) + 4 * x) / 43


def test_admissibility_forces_a_strict_negative_reduced_rate_half_plane() -> None:
    product_square_bound = Fraction(145**3, 27 * 56 * 20 * 33)
    z_square_bound = Fraction(145, 33)
    assert product_square_bound == Fraction(609_725, 199_584) < 4
    assert z_square_bound < 5
    assert Fraction(39 - 4 * 2, 43) == Fraction(31, 43) > 0

    numerator_upper = -226_842_720 + 40_608_000 * 2 + 1_770_912 * 5
    assert numerator_upper == -136_772_160 < 0
    rate_upper = (
        3
        * Fraction(4_816)
        * Fraction(numerator_upper, 43)
        / (Fraction(312) * Fraction(23_500) ** 2)
    )
    assert rate_upper == Fraction(-23_935_128, 89_740_625) < 0

    theta_zero = b25._material_c_packet(b25._phase_shape((Fraction(3, 5), Fraction())))
    common_rate = Fraction(-161_405_832, 448_703_125)
    assert theta_zero.crossing != 0
    assert theta_zero.stretching_rate != theta_zero.dissipation_rate == common_rate

    crossing_constant = Fraction(14_311_077_818_437_253, 7_507_251_984_375)
    crossing_cosine = Fraction(-155_918, 65)
    crossing_sine = Fraction(-257_054, 2_535)
    invariant_rate_constant = Fraction(2_435_621_701_751, 851_886_750)
    invariant_rate_cosine = Fraction(-233_877, 65)
    invariant_rate_sine = Fraction(-128_527, 845)
    roots = _algebraic_phase_roots()
    radicand = roots[0][0].radicand
    zero = b25._quadratic(Fraction(), Fraction(), radicand)
    one = b25._quadratic(Fraction(1), Fraction(), radicand)
    algebraic_common_rate = b25._quadratic(common_rate, Fraction(), radicand)
    for cosine, sine in roots:
        assert (
            b25._quadratic_add(
                b25._quadratic_multiply(cosine, cosine),
                b25._quadratic_multiply(sine, sine),
            )
            == one
        )
        crossing = b25._quadratic_add(
            b25._quadratic(crossing_constant, Fraction(), radicand),
            b25._quadratic_add(
                b25._quadratic_scale(cosine, crossing_cosine),
                b25._quadratic_scale(sine, crossing_sine),
            ),
        )
        assert crossing == zero
        stretching_rate = b25._quadratic_add(
            b25._quadratic(invariant_rate_constant, Fraction(), radicand),
            b25._quadratic_add(
                b25._quadratic_scale(cosine, invariant_rate_cosine),
                b25._quadratic_scale(sine, invariant_rate_sine),
            ),
        )
        assert stretching_rate == algebraic_common_rate


def test_proof_records_exact_scope_corrected_search_and_next_target() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "r_S < -23935128/89740625 < 0",
        "four-real-parameter family",
        "`u` cannot vanish",
        "both signed triad orbits",
        "four distinct rational twist phases",
        "The rational phase `theta=0`",
        "satisfy `C(theta)=0`",
        "every admitted state has rank three",
        "Q=||Lambda w||_E^2=116920-132z^2",
        "T=(57096+1728X)/43",
        "609725/199584",
        "258925",
        "2678",
        "seed `270027`",
        "failed to hold `q,S,D` fixed",
        "scalar-rescaling ansatz",
        "not a necessity for the unrestricted problem",
        "family-specific algebraic obstruction",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
