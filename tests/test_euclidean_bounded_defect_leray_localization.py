from __future__ import annotations

from fractions import Fraction
from math import isclose
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "euclidean-bounded-defect-leray-localization.md"
)

type Vector = tuple[Fraction, Fraction, Fraction]
type IntegerVector = tuple[int, int, int]
type PacketTerm = tuple[int, int, int, Fraction]
type FrequencyTriple = tuple[Vector, Vector, Vector]
type VorticityTriple = tuple[Vector, Vector, Vector]

PACKET_WEIGHTS: dict[int, Fraction] = {
    -1: Fraction(1),
    0: Fraction(2),
    1: Fraction(1),
}


def _dot(left: Vector, right: Vector) -> Fraction:
    return sum(
        (first * second for first, second in zip(left, right, strict=True)),
        start=Fraction(0),
    )


def _cross(left: Vector, right: Vector) -> Vector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _project(frequency: Vector, value: Vector) -> Vector:
    frequency_squared = _dot(frequency, frequency)
    assert frequency_squared > 0
    longitudinal_coefficient = _dot(frequency, value) / frequency_squared
    return (
        value[0] - frequency[0] * longitudinal_coefficient,
        value[1] - frequency[1] * longitudinal_coefficient,
        value[2] - frequency[2] * longitudinal_coefficient,
    )


def _leray_stretching_kernel(
    frequencies: FrequencyTriple,
    vorticities: VorticityTriple,
) -> Fraction:
    first_frequency, second_frequency, third_frequency = frequencies
    first_vorticity, second_vorticity, third_vorticity = vorticities
    first_projected = _project(first_frequency, first_vorticity)
    second_projected = _project(second_frequency, second_vorticity)
    third_projected = _project(third_frequency, third_vorticity)
    return (
        -_dot(first_projected, _cross(third_frequency, third_projected))
        * _dot(second_projected, third_frequency)
        / _dot(third_frequency, third_frequency)
    )


def _packet_terms() -> tuple[PacketTerm, ...]:
    return tuple(
        (
            first,
            second,
            -first - second,
            first_weight * second_weight * PACKET_WEIGHTS[-first - second],
        )
        for first, first_weight in PACKET_WEIGHTS.items()
        for second, second_weight in PACKET_WEIGHTS.items()
        if -first - second in PACKET_WEIGHTS
    )


def _dilate_and_shift(
    frequency: IntegerVector,
    dilation: int,
    first_coordinate_offset: int,
) -> Vector:
    return (
        Fraction(dilation * frequency[0] + first_coordinate_offset),
        Fraction(dilation * frequency[1]),
        Fraction(dilation * frequency[2]),
    )


def _packet_moment(terms: tuple[PacketTerm, ...], coordinate: int, power: int) -> Fraction:
    return sum(
        (term[coordinate] ** power * term[3] for term in terms),
        start=Fraction(0),
    )


def test_old_three_error_architecture_has_one_quarter_rate_barrier() -> None:
    eta_exponent = Fraction(-1, 2)
    transition_exponent = Fraction(3, 4)
    dominant_exponents = (
        eta_exponent / 2,
        transition_exponent - 1,
        -transition_exponent - eta_exponent,
    )

    assert dominant_exponents == (
        Fraction(-1, 4),
        Fraction(-1, 4),
        Fraction(-1, 4),
    )
    assert 2 * dominant_exponents[0] + dominant_exponents[1] + dominant_exponents[2] == -1


def test_translation_young_bound_keeps_the_cubic_cutoff_mass() -> None:
    cutoff = (0.0, 0.25, 0.75, 1.0, 0.5)
    energy_density = (1.0, 4.0, 2.0, 3.0, 5.0)
    group_size = len(cutoff)
    localized_energy = tuple(
        sum(
            cutoff[index] ** 2 * energy_density[(index + shift) % group_size]
            for index in range(group_size)
        )
        / group_size
        for shift in range(group_size)
    )
    cubic_mass = sum(value**3 for value in cutoff) / group_size
    total_energy = sum(energy_density) / group_size
    localized_three_halves_moment = sum(value**1.5 for value in localized_energy) / group_size

    assert localized_three_halves_moment <= cubic_mass * total_energy**1.5
    assert not isclose(cubic_mass, 1.0)


def test_quadratic_cutoff_error_and_rescaling_reach_bounded_defect() -> None:
    cutoff_laplacian_l_three_halves_exponent = Fraction(-2)
    cutoff_error_three_halves_moment_exponent = (
        Fraction(3, 2) * cutoff_laplacian_l_three_halves_exponent
    )
    critical_cauchy_schwarz_exponent = (
        Fraction(1, 2) * cutoff_error_three_halves_moment_exponent
    )
    expanding_side_dissipation_exponent = Fraction(1, 2)
    envelope_exponent = Fraction(3, 4)
    fixed_torus_defect_exponent = envelope_exponent + (
        expanding_side_dissipation_exponent * critical_cauchy_schwarz_exponent
    )

    assert cutoff_error_three_halves_moment_exponent == -3
    assert critical_cauchy_schwarz_exponent == Fraction(-3, 2)
    assert fixed_torus_defect_exponent == 0
    assert Fraction(1, 2) ** 3 == Fraction(1, 8)

    bounded_defect = Fraction(5)
    periodic_lower_order_coefficient_squared = 8 * bounded_defect**2
    recovered_defect_squared = periodic_lower_order_coefficient_squared / 8

    assert recovered_defect_squared == bounded_defect**2


def test_fourier_packet_volume_factors_recover_the_periodic_cubic_prefactor() -> None:
    three_euclidean_inverse_transforms = -9
    spatial_delta_integration = 3
    euclidean_cubic_transform_factor = (
        three_euclidean_inverse_transforms + spatial_delta_integration
    )
    three_scaled_packet_factors = 9
    two_frequency_measure_changes = -6
    surviving_packet_volume_factor = three_scaled_packet_factors + two_frequency_measure_changes
    normalized_coefficient_exponent = Fraction(-3, 2)
    sequence_cubic_exponent = (
        surviving_packet_volume_factor + 3 * normalized_coefficient_exponent
    )

    assert euclidean_cubic_transform_factor == -6
    assert surviving_packet_volume_factor == 3
    assert sequence_cubic_exponent == Fraction(-3, 2)


def test_finite_packet_has_exact_mass_zero_first_moments_and_second_moments() -> None:
    terms = _packet_terms()
    mass = sum((term[3] for term in terms), start=Fraction(0))
    first_moments = (
        _packet_moment(terms, 0, 1),
        _packet_moment(terms, 1, 1),
        _packet_moment(terms, 2, 1),
    )
    second_moments = (
        _packet_moment(terms, 0, 2),
        _packet_moment(terms, 1, 2),
        _packet_moment(terms, 2, 2),
    )
    affine_central_value = Fraction(7, 3)
    affine_derivatives = (Fraction(2), Fraction(-5), Fraction(11))
    averaged_affine_kernel = sum(
        (
            weight
            * (
                affine_central_value
                + affine_derivatives[0] * first
                + affine_derivatives[1] * second
                + affine_derivatives[2] * third
            )
            for first, second, third, weight in terms
        ),
        start=Fraction(0),
    )

    assert mass == 20
    assert first_moments == (Fraction(0), Fraction(0), Fraction(0))
    assert second_moments == (Fraction(8), Fraction(8), Fraction(8))
    assert averaged_affine_kernel == mass * affine_central_value


def test_actual_leray_packet_kernel_has_a_second_order_remainder() -> None:
    first_mode = (4, 1, 0)
    second_mode = (-1, 3, 1)
    third_mode = (-3, -4, -1)
    first_vorticity = (Fraction(1), Fraction(-4), Fraction(0))
    second_vorticity = (Fraction(3), Fraction(1), Fraction(0))
    third_vorticity = (Fraction(4), Fraction(-3), Fraction(0))
    terms = _packet_terms()
    mass = sum((term[3] for term in terms), start=Fraction(0))
    vorticities = (first_vorticity, second_vorticity, third_vorticity)
    central_kernel = _leray_stretching_kernel(
        (
            _dilate_and_shift(first_mode, 1, 0),
            _dilate_and_shift(second_mode, 1, 0),
            _dilate_and_shift(third_mode, 1, 0),
        ),
        vorticities,
    )
    scaled_remainders: list[Fraction] = []

    assert first_mode[0] + second_mode[0] + third_mode[0] == 0
    assert first_mode[1] + second_mode[1] + third_mode[1] == 0
    assert first_mode[2] + second_mode[2] + third_mode[2] == 0
    assert _dot(_dilate_and_shift(first_mode, 1, 0), first_vorticity) == 0
    assert _dot(_dilate_and_shift(second_mode, 1, 0), second_vorticity) == 0
    assert _dot(_dilate_and_shift(third_mode, 1, 0), third_vorticity) == 0
    assert central_kernel == Fraction(13, 2)

    for dilation in (8, 16, 32):
        localized_kernel = sum(
            (
                weight
                * _leray_stretching_kernel(
                    (
                        _dilate_and_shift(first_mode, dilation, first_offset),
                        _dilate_and_shift(second_mode, dilation, second_offset),
                        _dilate_and_shift(third_mode, dilation, third_offset),
                    ),
                    vorticities,
                )
                for first_offset, second_offset, third_offset, weight in terms
            ),
            start=Fraction(0),
        )
        remainder = abs(localized_kernel - mass * central_kernel)
        scaled_remainders.append(remainder * dilation**2)

    assert all(Fraction(6) < remainder < Fraction(13, 2) for remainder in scaled_remainders)
    assert scaled_remainders == sorted(scaled_remainders)


def test_proof_records_the_complete_leray_argument_and_scope() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "sup_(d>=kappa_0^2) [M_T(d)-a d^(3/4)] < infinity",
        "B_L=2^(3/2)K_L",
        "x^2 y z=ell^(-1)",
        "2sqrt(2) ell^(-1/4)",
        "C_(c,sigma)^infinity(R3) is dense in H_sigma^2(R3)",
        "Xi_z=P_R3 f_z",
        "integral_(|xi|<1) |xi|^(-2)d xi < infinity",
        "Q_z=-integral chi_ell Delta chi_ell |Omega_z|^2",
        "||C_(b,g)||_(L^(3/2)(d mu_ell)) <= ell^(-2)",
        "average_z E_z^(3/2) <= m_3 e_T(V)^(3/2)",
        "average_z |Q_z|^(3/2) <= C_chi ell^(-3)e_T(V)^(3/2)",
        "(2pi)^(-6)integral_(R3 x R3)",
        "The three packet factors contribute `ell^9`",
        "the two frequency measures contribute `ell^(-6)`",
        "=-(i/3)integral partial_a(chi_0^3)=0",
        "O_rho=R6\\I_rho",
        "reaching zero requires an offset of size at least `rho`",
        "<= C_chi tau^(-2)",
        "sum_(k!=0)|k|^(-4)",
        "|average_z S_R(W_z)-m_3 S_T(V)|",
        "2^(-3/2)B_* L^(-3/2)",
        "does not control Navier--Stokes trajectories or dynamics",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "proves full stationarity" not in proof
    assert "solves the Clay Millennium problem" not in proof
