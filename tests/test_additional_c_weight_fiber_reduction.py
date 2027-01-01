from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import test_finite_support_clean_edge_obstruction as exact
import test_fourier_commutator_absorption_obstruction as fourier
import test_lie_bracket_endpoint_observability as lie
import test_moving_normal_residual_sign_obstruction as moving
import test_nonlinear_weight_log_gradient_robustness as phase_source
from pydantic import BaseModel, ConfigDict

type ExactField = exact.ExactField
type ExactMatrix = tuple[tuple[Fraction, ...], ...]
type PhasePoint = tuple[Fraction, Fraction]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "additional-C-weight-fiber-reduction.md"
)
TWIST_MODE = (0, 2, 1)
CROSSING_RATE_PHASE_DEGREE = 8


class MaterialCJetPacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    norm: Fraction
    stretching: Fraction
    dissipation: Fraction
    normalized_stretching_squared: Fraction
    normalized_dissipation: Fraction
    crossing: Fraction
    crossing_rate: Fraction
    stretching_rate: Fraction
    dissipation_rate: Fraction
    nonlinear: ExactField
    direction_z: ExactField
    nonlinear_rate: ExactField
    second_nonlinear_term: ExactField
    iterated_nonlinear_term: ExactField
    outside_fourfold_support: int


class ReducedFiberRate(BaseModel):
    model_config = ConfigDict(frozen=True)

    residual_rate: Fraction
    invariant_rate: Fraction
    crossing_rate: Fraction


class QuadraticNumber(BaseModel):
    model_config = ConfigDict(frozen=True)

    constant: Fraction
    radical_coefficient: Fraction
    radicand: Fraction


def _phase_shape(scalar: exact.Gaussian) -> ExactField:
    shape = phase_source._phase_shape("1")
    moving._set_mode(
        shape,
        TWIST_MODE,
        exact._vector_scale(shape[TWIST_MODE], scalar),
    )
    return shape


def _minkowski(left: set[exact.Mode], right: set[exact.Mode]) -> set[exact.Mode]:
    return {exact._add_modes(left_mode, right_mode) for left_mode in left for right_mode in right}


def _material_c_packet(shape: ExactField) -> MaterialCJetPacket:
    norm = moving._inner(shape, shape)
    nonlinear = exact._nonlinear(shape)
    lambda_shape = moving._lambda(shape)
    stretching = moving._inner(shape, nonlinear)
    dissipation = moving._inner(shape, lambda_shape)
    direction_z = moving._add(
        moving._scale(nonlinear, 1 / stretching),
        moving._scale(lambda_shape, -1 / dissipation),
    )

    nonlinear_rate = exact._linearized_nonlinear(shape, direction_z)
    lambda_rate = moving._lambda(direction_z)
    nonlinear_on_nonlinear = exact._linearized_nonlinear(shape, nonlinear)
    mixed = moving._add(
        exact._linearized_nonlinear(shape, lambda_shape),
        moving._lambda(nonlinear),
    )
    stretching_rate_raw = moving._inner(direction_z, nonlinear) + moving._inner(
        shape,
        nonlinear_rate,
    )
    dissipation_rate_raw = 2 * moving._inner(direction_z, lambda_shape)

    q4 = moving._inner(nonlinear, nonlinear) + moving._inner(
        shape,
        nonlinear_on_nonlinear,
    )
    q3 = -2 * moving._inner(nonlinear, lambda_shape) - moving._inner(shape, mixed)
    q2 = moving._inner(lambda_shape, lambda_shape) + moving._inner(
        shape,
        moving._lambda(lambda_shape),
    )

    second_nonlinear_term = exact._linearized_nonlinear(direction_z, nonlinear)
    iterated_nonlinear_term = exact._linearized_nonlinear(shape, nonlinear_rate)
    q4_rate = (
        2 * moving._inner(nonlinear, nonlinear_rate)
        + moving._inner(direction_z, nonlinear_on_nonlinear)
        + moving._inner(
            shape,
            moving._add(second_nonlinear_term, iterated_nonlinear_term),
        )
    )
    mixed_rate = moving._add(
        exact._linearized_nonlinear(direction_z, lambda_shape),
        exact._linearized_nonlinear(shape, lambda_rate),
        moving._lambda(nonlinear_rate),
    )
    q3_rate = (
        -2 * (moving._inner(nonlinear_rate, lambda_shape) + moving._inner(nonlinear, lambda_rate))
        - moving._inner(direction_z, mixed)
        - moving._inner(shape, mixed_rate)
    )
    q2_rate = (
        2 * moving._inner(lambda_rate, lambda_shape)
        + moving._inner(direction_z, moving._lambda(lambda_shape))
        + moving._inner(shape, moving._lambda(lambda_rate))
    )

    raw_crossing = q4 / stretching**2 + q3 / (stretching * dissipation) + q2 / dissipation**2
    raw_crossing_rate = (
        q4_rate / stretching**2
        - 2 * q4 * stretching_rate_raw / stretching**3
        + q3_rate / (stretching * dissipation)
        - q3
        * (stretching_rate_raw * dissipation + stretching * dissipation_rate_raw)
        / (stretching**2 * dissipation**2)
        + q2_rate / dissipation**2
        - 2 * q2 * dissipation_rate_raw / dissipation**3
    )

    occupied = set(shape)
    twice = _minkowski(occupied, occupied)
    threefold = _minkowski(occupied, twice)
    fourfold = occupied | twice | threefold | _minkowski(twice, twice)
    direct_fields = (second_nonlinear_term, iterated_nonlinear_term)
    return MaterialCJetPacket(
        norm=norm,
        stretching=stretching,
        dissipation=dissipation,
        normalized_stretching_squared=stretching**2 / norm**3,
        normalized_dissipation=dissipation / norm,
        crossing=norm * raw_crossing,
        crossing_rate=Fraction(3, 2) * norm**2 * raw_crossing_rate,
        stretching_rate=Fraction(3, 2) * norm * stretching_rate_raw / stretching,
        dissipation_rate=Fraction(3, 2) * norm * dissipation_rate_raw / dissipation,
        nonlinear=nonlinear,
        direction_z=direction_z,
        nonlinear_rate=nonlinear_rate,
        second_nonlinear_term=second_nonlinear_term,
        iterated_nonlinear_term=iterated_nonlinear_term,
        outside_fourfold_support=len(
            set().union(*(set(field) for field in direct_fields)) - fourfold
        ),
    )


def _trigonometric_basis(point: PhasePoint, degree: int) -> tuple[Fraction, ...]:
    real, imaginary = point
    power_real = Fraction(1)
    power_imaginary = Fraction(0)
    values = [Fraction(1)]
    for _ in range(degree):
        power_real, power_imaginary = (
            power_real * real - power_imaginary * imaginary,
            power_real * imaginary + power_imaginary * real,
        )
        values.extend((power_real, power_imaginary))
    return tuple(values)


def _interpolate_trigonometric(
    points: tuple[PhasePoint, ...],
    values: tuple[Fraction, ...],
    degree: int,
) -> tuple[Fraction, ...]:
    matrix: ExactMatrix = tuple(_trigonometric_basis(point, degree) for point in points)
    return moving._solve(matrix, values)


def _quadratic(constant: Fraction, coefficient: Fraction, radicand: Fraction) -> QuadraticNumber:
    return QuadraticNumber(
        constant=constant,
        radical_coefficient=coefficient,
        radicand=radicand,
    )


def _quadratic_add(left: QuadraticNumber, right: QuadraticNumber) -> QuadraticNumber:
    assert left.radicand == right.radicand
    return _quadratic(
        left.constant + right.constant,
        left.radical_coefficient + right.radical_coefficient,
        left.radicand,
    )


def _quadratic_negate(value: QuadraticNumber) -> QuadraticNumber:
    return _quadratic(-value.constant, -value.radical_coefficient, value.radicand)


def _quadratic_scale(value: QuadraticNumber, scalar: Fraction) -> QuadraticNumber:
    return _quadratic(
        scalar * value.constant,
        scalar * value.radical_coefficient,
        value.radicand,
    )


def _quadratic_multiply(left: QuadraticNumber, right: QuadraticNumber) -> QuadraticNumber:
    assert left.radicand == right.radicand
    return _quadratic(
        left.constant * right.constant
        + left.radical_coefficient * right.radical_coefficient * left.radicand,
        left.constant * right.radical_coefficient + left.radical_coefficient * right.constant,
        left.radicand,
    )


def _quadratic_trigonometric_basis(
    point: tuple[QuadraticNumber, QuadraticNumber],
    degree: int,
) -> tuple[QuadraticNumber, ...]:
    real, imaginary = point
    one = _quadratic(Fraction(1), Fraction(0), real.radicand)
    zero = _quadratic(Fraction(0), Fraction(0), real.radicand)
    power_real, power_imaginary = one, zero
    values = [one]
    for _ in range(degree):
        next_real = _quadratic_add(
            _quadratic_multiply(power_real, real),
            _quadratic_negate(_quadratic_multiply(power_imaginary, imaginary)),
        )
        next_imaginary = _quadratic_add(
            _quadratic_multiply(power_real, imaginary),
            _quadratic_multiply(power_imaginary, real),
        )
        power_real, power_imaginary = next_real, next_imaginary
        values.extend((power_real, power_imaginary))
    return tuple(values)


def _evaluate_quadratic_trigonometric(
    coefficients: tuple[Fraction, ...],
    point: tuple[QuadraticNumber, QuadraticNumber],
) -> QuadraticNumber:
    basis = _quadratic_trigonometric_basis(point, (len(coefficients) - 1) // 2)
    result = _quadratic(Fraction(0), Fraction(0), point[0].radicand)
    for coefficient, value in zip(coefficients, basis, strict=True):
        result = _quadratic_add(result, _quadratic_scale(value, coefficient))
    return result


def test_exact_material_c_rate_has_connection_identity_fourfold_support_and_dilation() -> None:
    expected = (
        (
            Fraction(1_296_936, 361),
            Fraction(-5_069_352_886_416, 130_321),
            (24, 26, 76, 112, 168),
        ),
        (
            Fraction(1_900_295, 1089),
            Fraction(-3_580_165_309_775, 395_307),
            (24, 26, 80, 122, 178),
        ),
    )
    for shape, values in zip(
        (fourier._build_adverse_shape(), fourier._build_positive_shape()),
        expected,
        strict=True,
    ):
        packet = _material_c_packet(shape)
        expected_crossing, expected_rate, expected_support = values
        _, _, tangent_gradient, _ = fourier._gradient_and_commutator(shape)
        gradient_rate = moving._tangent_gradient_derivative(shape, packet.direction_z)
        _, direction_z_rate = lie._frame_derivatives(shape, packet.direction_z)
        connection_rate = Fraction(3, 2) * (
            moving._inner(gradient_rate, packet.direction_z)
            + moving._inner(tangent_gradient, direction_z_rate)
        )

        occupied = set(shape)
        twice = _minkowski(occupied, occupied)
        threefold = _minkowski(occupied, twice)
        assert packet.crossing == expected_crossing
        assert packet.crossing_rate == connection_rate == expected_rate
        assert (
            len(packet.nonlinear),
            len(packet.direction_z),
            len(packet.nonlinear_rate),
            len(packet.second_nonlinear_term),
            len(packet.iterated_nonlinear_term),
        ) == expected_support
        assert set(gradient_rate) <= occupied | twice | threefold
        assert set(direction_z_rate) <= occupied | twice | threefold
        assert packet.outside_fourfold_support == 0

        dilated = _material_c_packet(fourier._dilate(shape, 3))
        assert dilated.crossing == packet.crossing
        assert dilated.crossing_rate == packet.crossing_rate
        assert dilated.stretching == packet.stretching
        assert dilated.dissipation == 9 * packet.dissipation
        assert len(dilated.nonlinear_rate) == len(packet.nonlinear_rate)
        assert dilated.outside_fourfold_support == 0


def test_full_weight_law_and_nonzero_c_fibers_are_two_sided_feasible() -> None:
    second_phase: exact.Gaussian = (
        Fraction(1_039_264, 1_042_985),
        Fraction(88_023, 1_042_985),
    )
    assert second_phase[0] ** 2 + second_phase[1] ** 2 == 1
    packets = (
        _material_c_packet(_phase_shape((Fraction(1), Fraction(0)))),
        _material_c_packet(_phase_shape(second_phase)),
    )
    common = (
        Fraction(1_521, 3_010_936_384),
        Fraction(7_075, 1_444),
        Fraction(-424_559_300_787_305_951, 32_661_745_813_125),
    )
    assert {
        (packet.normalized_stretching_squared, packet.normalized_dissipation, packet.crossing)
        for packet in packets
    } == {common}
    assert {(packet.norm, packet.stretching) for packet in packets} == {
        (Fraction(5_776), Fraction(312))
    }
    assert Fraction(312, 76**3) == Fraction(39, 54_872) > 0
    assert packets[1].crossing_rate - packets[0].crossing_rate == Fraction(
        -57_253_487_987_059_810_708,
        962_988_295_601_475,
    )
    assert all(
        packet.stretching_rate - packet.dissipation_rate == Fraction(3, 2) * packet.crossing
        for packet in packets
    )

    dynamics = tuple(
        (
            moving._inner(packet.nonlinear, packet.nonlinear),
            moving._inner(packet.nonlinear, moving._lambda(packet.nonlinear)),
        )
        for packet in packets
    )
    assert dynamics[1][0] - dynamics[0][0] == Fraction(84_952_992, 7_193)
    assert dynamics[1][1] - dynamics[0][1] == Fraction(16_910_336_064, 208_597)

    residual_rates = (Fraction(-17, 5), Fraction(29, 7))
    common_shift = Fraction(3, 2) * common[2]
    magnitude = 1 + max(abs(rate) for rate in residual_rates) / abs(common_shift)
    positive_t = magnitude if common_shift > 0 else -magnitude
    negative_t = -positive_t
    assert all(rate + positive_t * common_shift > 0 for rate in residual_rates)
    assert all(rate + negative_t * common_shift < 0 for rate in residual_rates)


def test_zero_c_farkas_reduction_has_two_effective_columns() -> None:
    rates = (
        ReducedFiberRate(
            residual_rate=Fraction(-1),
            invariant_rate=Fraction(1),
            crossing_rate=Fraction(0),
        ),
        ReducedFiberRate(
            residual_rate=Fraction(-1),
            invariant_rate=Fraction(0),
            crossing_rate=Fraction(1),
        ),
        ReducedFiberRate(
            residual_rate=Fraction(1),
            invariant_rate=Fraction(-1),
            crossing_rate=Fraction(-1),
        ),
    )
    multipliers = (Fraction(1), Fraction(1), Fraction(1))
    assert (
        sum(
            multiplier * rate.invariant_rate
            for multiplier, rate in zip(multipliers, rates, strict=True)
        )
        == 0
    )
    assert (
        sum(
            multiplier * rate.crossing_rate
            for multiplier, rate in zip(multipliers, rates, strict=True)
        )
        == 0
    )
    assert (
        sum(
            multiplier * rate.residual_rate
            for multiplier, rate in zip(multipliers, rates, strict=True)
        )
        < 0
    )


def test_exact_algebraic_zero_c_phase_pair_is_noncollapsed_but_one_sided() -> None:
    modulus = Fraction(3, 5)
    circle_points: tuple[PhasePoint, ...] = (
        (Fraction(1), Fraction(0)),
        (Fraction(-1), Fraction(0)),
        (Fraction(0), Fraction(1)),
        (Fraction(0), Fraction(-1)),
        (Fraction(3, 5), Fraction(4, 5)),
        (Fraction(4, 5), Fraction(3, 5)),
        (Fraction(5, 13), Fraction(12, 13)),
        (Fraction(12, 13), Fraction(5, 13)),
        (Fraction(-7, 25), Fraction(24, 25)),
    )
    phase_packets = tuple(
        _material_c_packet(_phase_shape((modulus * point[0], modulus * point[1])))
        for point in circle_points
    )
    crossing_constant = Fraction(14_311_077_818_437_253, 7_507_251_984_375)
    crossing_cosine = Fraction(-155_918, 65)
    crossing_sine = Fraction(-257_054, 2_535)
    for point, packet in zip(circle_points, phase_packets, strict=True):
        assert (
            packet.norm,
            packet.stretching,
            packet.dissipation,
            packet.normalized_stretching_squared,
            packet.normalized_dissipation,
        ) == (
            Fraction(4_816),
            Fraction(312),
            Fraction(23_500),
            Fraction(1_521, 1_745_337_664),
            Fraction(5_875, 1_204),
        )
        assert packet.crossing == (
            crossing_constant + crossing_cosine * point[0] + crossing_sine * point[1]
        )

    invariant_rate_constant = Fraction(2_435_621_701_751, 851_886_750)
    invariant_rate_cosine = Fraction(-233_877, 65)
    invariant_rate_sine = Fraction(-128_527, 845)
    for point, packet in zip(circle_points, phase_packets, strict=True):
        assert packet.stretching_rate == (
            invariant_rate_constant
            + invariant_rate_cosine * point[0]
            + invariant_rate_sine * point[1]
        )

    dynamics_constant = Fraction(4_777_244, 5)
    dynamics_cosine = Fraction(-488_736, 5)
    dynamics_sine = Fraction(399_168, 5)
    for point, packet in zip(circle_points, phase_packets, strict=True):
        assert moving._inner(packet.nonlinear, packet.nonlinear) == (
            dynamics_constant + dynamics_cosine * point[0] + dynamics_sine * point[1]
        )

    radius_squared = crossing_cosine**2 + crossing_sine**2
    radicand = radius_squared - crossing_constant**2
    assert (
        radicand
        == Fraction(
            120_058_243_141_602_962_786_334_104_938_991,
            56_358_832_356_902_375_244_140_625,
        )
        > 0
    )
    roots = tuple(
        (
            _quadratic(
                -crossing_constant * crossing_cosine / radius_squared,
                sign * -crossing_sine / radius_squared,
                radicand,
            ),
            _quadratic(
                -crossing_constant * crossing_sine / radius_squared,
                sign * crossing_cosine / radius_squared,
                radicand,
            ),
        )
        for sign in (Fraction(1), Fraction(-1))
    )
    zero = _quadratic(Fraction(0), Fraction(0), radicand)
    one = _quadratic(Fraction(1), Fraction(0), radicand)
    for root in roots:
        assert (
            _quadratic_add(
                _quadratic_multiply(root[0], root[0]),
                _quadratic_multiply(root[1], root[1]),
            )
            == one
        )
        assert (
            _quadratic_add(
                _quadratic(crossing_constant, Fraction(0), radicand),
                _quadratic_add(
                    _quadratic_scale(root[0], crossing_cosine),
                    _quadratic_scale(root[1], crossing_sine),
                ),
            )
            == zero
        )

    interpolation_points = tuple(
        (
            (1 - parameter**2) / (1 + parameter**2),
            2 * parameter / (1 + parameter**2),
        )
        for parameter in (Fraction(index - 8, 4) for index in range(17))
    )
    interpolation_values = tuple(
        _material_c_packet(_phase_shape((modulus * point[0], modulus * point[1]))).crossing_rate
        for point in interpolation_points
    )
    crossing_rate_coefficients = _interpolate_trigonometric(
        interpolation_points,
        interpolation_values,
        CROSSING_RATE_PHASE_DEGREE,
    )
    assert crossing_rate_coefficients == (
        Fraction(
            -371_983_011_486_183_965_361_738_656_315_491,
            18_786_277_452_300_791_748_046_875,
        ),
        Fraction(206_151_749_274_298_954, 7_550_814_375),
        Fraction(103_118_564_760_073_086, 119_974_050_625),
        Fraction(-18_455_038_102_144, 2_142_075),
        Fraction(-40_079_345_572, 54_925),
        *(Fraction(0) for _ in range(12)),
    )
    assert all(coefficient == 0 for coefficient in crossing_rate_coefficients[5:])
    for parameter in (Fraction(7, 3), Fraction(-8, 5), Fraction(11, 7)):
        point = (
            (1 - parameter**2) / (1 + parameter**2),
            2 * parameter / (1 + parameter**2),
        )
        direct = _material_c_packet(
            _phase_shape((modulus * point[0], modulus * point[1]))
        ).crossing_rate
        fitted = sum(
            (
                coefficient * basis
                for coefficient, basis in zip(
                    crossing_rate_coefficients,
                    _trigonometric_basis(point, CROSSING_RATE_PHASE_DEGREE),
                    strict=True,
                )
            ),
            start=Fraction(0),
        )
        assert direct == fitted

    algebraic_crossing_rates = tuple(
        _evaluate_quadratic_trigonometric(crossing_rate_coefficients, root) for root in roots
    )
    expected_constant = Fraction(
        -291_410_619_778_904_302_612_552_006_054,
        789_376_531_329_238_475_390_625,
    )
    expected_coefficient = Fraction(64_459_818_129_571, 525_742_663_875)
    assert algebraic_crossing_rates == (
        _quadratic(expected_constant, expected_coefficient, radicand),
        _quadratic(expected_constant, -expected_coefficient, radicand),
    )
    assert expected_constant < 0
    assert expected_coefficient > 0
    assert (
        expected_constant**2 - expected_coefficient**2 * radicand
        == Fraction(
            598_929_459_631_442_965_623_173_686_028_066_807_626_918_134_296_257_229,
            5_744_563_294_971_240_203_870_831_892_276_763_916_015_625,
        )
        > 0
    )

    algebraic_invariant_rates = tuple(
        _quadratic_add(
            _quadratic(invariant_rate_constant, Fraction(0), radicand),
            _quadratic_add(
                _quadratic_scale(root[0], invariant_rate_cosine),
                _quadratic_scale(root[1], invariant_rate_sine),
            ),
        )
        for root in roots
    )
    common_invariant_rate = Fraction(-161_405_832, 448_703_125)
    assert algebraic_invariant_rates == (
        _quadratic(common_invariant_rate, Fraction(0), radicand),
        _quadratic(common_invariant_rate, Fraction(0), radicand),
    )
    assert common_invariant_rate < 0
    determinant = _quadratic_add(
        _quadratic_multiply(algebraic_invariant_rates[0], algebraic_crossing_rates[1]),
        _quadratic_negate(
            _quadratic_multiply(algebraic_invariant_rates[1], algebraic_crossing_rates[0])
        ),
    )
    assert determinant == _quadratic(
        Fraction(0),
        Fraction(
            6_936_127_050_514_727_372_048,
            78_634_125_408_845_703_125,
        ),
        radicand,
    )
    assert determinant.radical_coefficient > 0

    assert crossing_cosine * dynamics_sine - crossing_sine * dynamics_cosine == Fraction(
        -170_192_874_432,
        845,
    )


def test_proof_states_exact_reduction_search_target_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "r_0+a r_S+b r_D+c r_C",
        "r_S-r_D=(3/2)C",
        "Phi_t=(S/D)^t",
        "C_tau=(3/2)J_C",
        "y_tautau=(9/2)C_tau",
        "through 4K",
        "degree at most eight",
        "two effective jet columns",
        "three states",
        "two independently twistable Fourier modes",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
