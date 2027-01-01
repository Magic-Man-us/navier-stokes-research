from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from ns_persistence.certification.genuinely_3d import (
    INITIAL_SUPPORT,
    INITIAL_TRIADS,
    VISCOSITY,
)
from ns_persistence.lattice import (
    integer_lattice_rank,
    is_closed_triad,
    primitive_integer_normal,
)
from ns_persistence.types import FourierMode, FourierSupport

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "explicit-small-global-rank-three.md"
AMPLITUDE = Fraction(1, 2_000)
SQRT_TWO_UPPER = Fraction(3, 2)
PI_UPPER = Fraction(22, 7)
PI_SQUARED_LOWER = Fraction(9)
PI_SQUARED_UPPER = Fraction(10)

ExactComplex = tuple[Fraction, Fraction]
ExactVector = tuple[ExactComplex, ExactComplex, ExactComplex]


def _multiply_complex(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _subtract_complex(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return (left[0] - right[0], left[1] - right[1])


def _scale_complex(value: ExactComplex, scale: Fraction) -> ExactComplex:
    return (scale * value[0], scale * value[1])


def _scale_vector(value: ExactVector, scale: Fraction) -> ExactVector:
    return (
        _scale_complex(value[0], scale),
        _scale_complex(value[1], scale),
        _scale_complex(value[2], scale),
    )


def _cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _subtract_complex(
            _multiply_complex(left[1], right[2]),
            _multiply_complex(left[2], right[1]),
        ),
        _subtract_complex(
            _multiply_complex(left[2], right[0]),
            _multiply_complex(left[0], right[2]),
        ),
        _subtract_complex(
            _multiply_complex(left[0], right[1]),
            _multiply_complex(left[1], right[0]),
        ),
    )


def _leray_project(value: ExactVector, wave: FourierMode) -> ExactVector:
    wave_squared = Fraction(sum(component**2 for component in wave))
    wave_dot_value: ExactComplex = (
        sum(
            (Fraction(wave[index]) * value[index][0] for index in range(3)),
            start=Fraction(0),
        ),
        sum(
            (Fraction(wave[index]) * value[index][1] for index in range(3)),
            start=Fraction(0),
        ),
    )
    return (
        _subtract_complex(
            value[0],
            _scale_complex(wave_dot_value, Fraction(wave[0]) / wave_squared),
        ),
        _subtract_complex(
            value[1],
            _scale_complex(wave_dot_value, Fraction(wave[1]) / wave_squared),
        ),
        _subtract_complex(
            value[2],
            _scale_complex(wave_dot_value, Fraction(wave[2]) / wave_squared),
        ),
    )


def test_scaled_witness_reuses_exact_rank_three_support_and_mixed_interaction() -> None:
    representative_support: FourierSupport = (
        (1, 0, 0),
        (0, 1, 0),
        (-1, -1, 0),
        (0, 0, 1),
        (-1, 0, -1),
    )
    conjugate_support = tuple((-mode[0], -mode[1], -mode[2]) for mode in representative_support)
    qualitative_support: FourierSupport = tuple(
        sorted((*representative_support, *conjugate_support))
    )

    assert qualitative_support == INITIAL_SUPPORT
    assert all(is_closed_triad(triad) for triad in INITIAL_TRIADS)
    assert integer_lattice_rank(qualitative_support) == 3
    assert primitive_integer_normal(qualitative_support) is None

    zero: ExactComplex = (Fraction(0), Fraction(0))
    scaled_h_b: ExactVector = (
        (Fraction(0), Fraction(1)),
        zero,
        (Fraction(1), Fraction(0)),
    )
    scaled_h_d: ExactVector = (
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(-1)),
        zero,
    )
    grouped_before_projection = _scale_vector(
        _cross(scaled_h_b, scaled_h_d),
        Fraction(-1),
    )
    wave: FourierMode = (0, 1, 1)
    projected = _leray_project(grouped_before_projection, wave)
    scaled_mixed_interaction = _scale_vector(projected, AMPLITUDE**2)

    negative_i: ExactComplex = (Fraction(0), Fraction(-1))
    negative_one: ExactComplex = (Fraction(-1), Fraction(0))
    assert grouped_before_projection == (negative_i, negative_one, negative_one)
    assert projected == (negative_i, zero, zero)
    assert scaled_mixed_interaction == (
        (Fraction(0), Fraction(-1, 4_000_000)),
        zero,
        zero,
    )


def test_exact_energy_product_satisfies_the_strict_small_data_condition() -> None:
    volume_pi_cubed_coefficient = Fraction(8)
    kinetic_energy_pi_cubed_coefficient = 5 * volume_pi_cubed_coefficient * AMPLITUDE**2
    enstrophy_pi_cubed_coefficient = 7 * volume_pi_cubed_coefficient * AMPLITUDE**2
    gamma_pi_to_negative_four_coefficient = Fraction(27, 8)
    small_data_ratio_pi_squared_coefficient = (
        gamma_pi_to_negative_four_coefficient
        * kinetic_energy_pi_cubed_coefficient
        * enstrophy_pi_cubed_coefficient
        / (2 * VISCOSITY**4)
    )
    reciprocal_bound_denominator_lower = (
        1 - small_data_ratio_pi_squared_coefficient * PI_SQUARED_UPPER
    )
    coarse_enstrophy_bound_pi_cubed_coefficient = (
        enstrophy_pi_cubed_coefficient / reciprocal_bound_denominator_lower
    )

    assert PI_UPPER**2 == Fraction(484, 49) < PI_SQUARED_UPPER
    assert kinetic_energy_pi_cubed_coefficient == Fraction(1, 100_000)
    assert enstrophy_pi_cubed_coefficient == Fraction(7, 500_000)
    assert small_data_ratio_pi_squared_coefficient == Fraction(189, 8_000)
    assert small_data_ratio_pi_squared_coefficient * PI_SQUARED_UPPER == Fraction(1_890, 8_000) < 1
    assert reciprocal_bound_denominator_lower == Fraction(611, 800)
    assert coarse_enstrophy_bound_pi_cubed_coefficient == Fraction(7, 381_875)


def test_scaled_witness_has_strictly_negative_initial_efficiency_signs() -> None:
    enstrophy_production_bracket_upper = SQRT_TWO_UPPER * AMPLITUDE - 22 * VISCOSITY
    normalized_amplitude = AMPLITUDE / VISCOSITY
    q_real = Fraction(262) * normalized_amplitude**2 - 436
    q_sqrt_two = Fraction(196, 5) * normalized_amplitude**2 + 18 * normalized_amplitude
    q_upper = q_real + SQRT_TWO_UPPER * q_sqrt_two
    enstrophy_growth_threshold_fourth_power = Fraction(4 * 11**4)
    small_data_ceiling_fourth_power_upper = Fraction(
        1,
        3_780 * PI_SQUARED_LOWER,
    )
    overlap_ratio_pi_to_negative_two_coefficient = (
        2 * 4 * 8**4 / (Fraction(27, 8) * (5 * 8) * (7 * 8) * (22 * 8) ** 4)
    )

    assert enstrophy_production_bracket_upper == Fraction(-877, 4_000)
    assert q_real == Fraction(-87_069, 200)
    assert q_sqrt_two == Fraction(499, 500)
    assert q_upper == Fraction(-54_231, 125) < 0
    assert enstrophy_growth_threshold_fourth_power == 58_564
    assert small_data_ceiling_fourth_power_upper == Fraction(1, 34_020)
    assert overlap_ratio_pi_to_negative_two_coefficient == Fraction(
        1,
        221_371_920,
    )
    assert small_data_ceiling_fourth_power_upper < enstrophy_growth_threshold_fourth_power


def test_proof_records_exact_theorem_overlap_criterion_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "c = 1/2000",
        "nu = 1/100",
        "K(u_0) = pi^3/100000",
        "E(u_0) = 7 pi^3/500000",
        "189 pi^2/8000 < 1890/8000 < 1",
        "E(t) < 7 pi^3/381875",
        "integer lattice rank three",
        "no nonzero common normal",
        "N_hat(u_0)(0,1,1) = (-i/4000000,0,0)",
        "E'(0) < 0",
        "Q(0) < 0",
        "R = 2S^4/(gamma k e D^4)",
        "1 < t < R^(1/4)",
        "8,960",
        "E1",
        "standard small-data class",
        "not a novelty claim",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
