from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import test_finite_support_clean_edge_obstruction as exact

from ns_persistence.lattice import integer_lattice_rank

type ExactField = exact.ExactField
type ExactScalar = exact.Gaussian
type ExactMatrix = tuple[tuple[Fraction, ...], ...]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "moving-normal-residual-sign-obstruction.md"
)
ZERO = Fraction(0)
REAL_PHASE: ExactScalar = (Fraction(1), ZERO)
IMAGINARY_PHASE: ExactScalar = (ZERO, Fraction(1))


def _complex(real: int, imaginary: int = 0) -> ExactScalar:
    return Fraction(real), Fraction(imaginary)


def _vector(
    first: ExactScalar,
    second: ExactScalar,
    third: ExactScalar,
) -> exact.ExactVector:
    return first, second, third


def _real(value: ExactScalar) -> Fraction:
    assert value[1] == 0
    return value[0]


def _scale(field: ExactField, value: Fraction) -> ExactField:
    scalar = (value, ZERO)
    return {
        mode: coefficient
        for mode, source in field.items()
        if (coefficient := exact._vector_scale(source, scalar)) != exact.ZERO_VECTOR
    }


def _add(*fields: ExactField) -> ExactField:
    result: ExactField = {}
    for field in fields:
        result = exact._field_add(result, field)
    return {
        mode: coefficient
        for mode, coefficient in result.items()
        if coefficient != exact.ZERO_VECTOR
    }


def _lambda(field: ExactField) -> ExactField:
    return {
        mode: exact._vector_scale(
            coefficient,
            (Fraction(exact._mode_squared(mode)), ZERO),
        )
        for mode, coefficient in field.items()
    }


def _inner(left: ExactField, right: ExactField) -> Fraction:
    return _real(exact._enstrophy_inner(left, right))


def _stretching_derivative(shape: ExactField, direction: ExactField) -> Fraction:
    return _real(exact._stretching_derivative(shape, direction))


def _stretching_second_derivative(
    shape: ExactField,
    first: ExactField,
    second: ExactField,
) -> Fraction:
    return (
        _inner(first, exact._linearized_nonlinear(shape, second))
        + _inner(second, exact._linearized_nonlinear(shape, first))
        + _inner(shape, exact._linearized_nonlinear(first, second))
    )


def _is_representative(mode: exact.Mode) -> bool:
    return mode != exact.ZERO_MODE and exact._is_representative(mode)


def _complete_modes(shape: ExactField) -> tuple[exact.Mode, ...]:
    support = set(shape)
    return tuple(
        sorted(
            mode
            for mode in support
            | {exact._add_modes(left, right) for left in support for right in support}
            if _is_representative(mode)
        )
    )


def _complete_directions(shape: ExactField) -> tuple[ExactField, ...]:
    return _directions(_complete_modes(shape))


def _directional_complete_modes(
    shape: ExactField,
    applied_direction: ExactField,
) -> tuple[exact.Mode, ...]:
    shape_support = set(shape)
    direction_support = set(applied_direction)
    return tuple(
        sorted(
            mode
            for mode in shape_support
            | direction_support
            | {
                exact._add_modes(shape_mode, direction_mode)
                for shape_mode in shape_support
                for direction_mode in direction_support
            }
            if _is_representative(mode)
        )
    )


def _directions(modes: tuple[exact.Mode, ...]) -> tuple[ExactField, ...]:
    return tuple(
        exact._direction_field(mode, basis, phase)
        for mode in modes
        for basis in exact._integer_transverse_basis(mode)
        for phase in (REAL_PHASE, IMAGINARY_PHASE)
    )


def _reconstruct_gradient(
    modes: tuple[exact.Mode, ...],
    action: Callable[[ExactField], Fraction],
) -> ExactField:
    result: ExactField = {}
    for direction in _directions(modes):
        result = _add(
            result,
            _scale(direction, action(direction) / _inner(direction, direction)),
        )
    return result


def _stretching_gradient(shape: ExactField) -> ExactField:
    def weak_action(direction: ExactField) -> Fraction:
        return _stretching_derivative(shape, direction)

    return _reconstruct_gradient(_complete_modes(shape), weak_action)


def _stretching_gradient_derivative(
    shape: ExactField,
    applied_direction: ExactField,
) -> ExactField:
    def weak_action(test_direction: ExactField) -> Fraction:
        return _stretching_second_derivative(
            shape,
            test_direction,
            applied_direction,
        )

    return _reconstruct_gradient(
        _directional_complete_modes(shape, applied_direction),
        weak_action,
    )


def _tangent_projection(shape: ExactField, field: ExactField) -> ExactField:
    return _add(
        field,
        _scale(shape, -_inner(shape, field) / _inner(shape, shape)),
    )


def _tangent_gradient(shape: ExactField) -> tuple[ExactField, ExactField]:
    nonlinear = exact._nonlinear(shape)
    lambda_shape = _lambda(shape)
    stretching = _inner(shape, nonlinear)
    dissipation = _inner(shape, lambda_shape)
    stretching_gradient = _stretching_gradient(shape)
    tangent_gradient = _add(
        _scale(stretching_gradient, 1 / stretching),
        _scale(lambda_shape, -2 / dissipation),
        _scale(shape, Fraction(-1)),
    )
    return stretching_gradient, tangent_gradient


def _tangent_gradient_derivative(
    shape: ExactField,
    direction: ExactField,
) -> ExactField:
    nonlinear = exact._nonlinear(shape)
    lambda_shape = _lambda(shape)
    stretching = _inner(shape, nonlinear)
    dissipation = _inner(shape, lambda_shape)
    stretching_gradient = _stretching_gradient(shape)
    stretching_directional_derivative = _stretching_derivative(shape, direction)
    dissipation_directional_derivative = 2 * _inner(direction, lambda_shape)
    return _tangent_projection(
        shape,
        _add(
            _scale(_stretching_gradient_derivative(shape, direction), 1 / stretching),
            _scale(
                stretching_gradient,
                -stretching_directional_derivative / stretching**2,
            ),
            _scale(_lambda(direction), -2 / dissipation),
            _scale(
                lambda_shape,
                2 * dissipation_directional_derivative / dissipation**2,
            ),
            _scale(direction, Fraction(-1)),
        ),
    )


def _endpoint_frame(shape: ExactField) -> tuple[ExactField, ExactField]:
    nonlinear = exact._nonlinear(shape)
    lambda_shape = _lambda(shape)
    stretching = _inner(shape, nonlinear)
    dissipation = _inner(shape, lambda_shape)
    y_direction = _add(
        _scale(nonlinear, 1 / (2 * stretching)),
        _scale(shape, Fraction(-1, 2)),
    )
    z_direction = _add(
        _scale(nonlinear, 1 / stretching),
        _scale(lambda_shape, -1 / dissipation),
    )
    return y_direction, z_direction


def _endpoint_frame_derivative(
    shape: ExactField,
    direction: ExactField,
) -> tuple[ExactField, ExactField]:
    nonlinear = exact._nonlinear(shape)
    nonlinear_derivative = exact._linearized_nonlinear(shape, direction)
    lambda_shape = _lambda(shape)
    stretching = _inner(shape, nonlinear)
    dissipation = _inner(shape, lambda_shape)
    stretching_derivative = _stretching_derivative(shape, direction)
    dissipation_derivative = 2 * _inner(direction, lambda_shape)
    y_derivative = _add(
        _scale(nonlinear_derivative, 1 / (2 * stretching)),
        _scale(nonlinear, -stretching_derivative / (2 * stretching**2)),
        _scale(direction, Fraction(-1, 2)),
    )
    z_derivative = _add(
        _scale(nonlinear_derivative, 1 / stretching),
        _scale(nonlinear, -stretching_derivative / stretching**2),
        _scale(_lambda(direction), -1 / dissipation),
        _scale(lambda_shape, dissipation_derivative / dissipation**2),
    )
    return (
        _tangent_projection(shape, y_derivative),
        _tangent_projection(shape, z_derivative),
    )


def _solve(matrix: ExactMatrix, right: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    size = len(right)
    rows = [[*matrix[index], right[index]] for index in range(size)]
    for column in range(size):
        pivot = next(row for row in range(column, size) if rows[row][column] != 0)
        rows[column], rows[pivot] = rows[pivot], rows[column]
        pivot_value = rows[column][column]
        rows[column] = [entry / pivot_value for entry in rows[column]]
        for row in range(size):
            if row == column:
                continue
            factor = rows[row][column]
            rows[row] = [
                left - factor * right_entry
                for left, right_entry in zip(rows[row], rows[column], strict=True)
            ]
    return tuple(rows[index][-1] for index in range(size))


def _determinant_2(matrix: ExactMatrix) -> Fraction:
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def _determinant_3(matrix: ExactMatrix) -> Fraction:
    return (
        matrix[0][0] * (matrix[1][1] * matrix[2][2] - matrix[1][2] * matrix[2][1])
        - matrix[0][1] * (matrix[1][0] * matrix[2][2] - matrix[1][2] * matrix[2][0])
        + matrix[0][2] * (matrix[1][0] * matrix[2][1] - matrix[1][1] * matrix[2][0])
    )


def _gram(fields: tuple[ExactField, ...]) -> ExactMatrix:
    return tuple(tuple(_inner(left, right) for right in fields) for left in fields)


def _linear_combination(
    fields: tuple[ExactField, ...],
    coefficients: tuple[Fraction, ...],
) -> ExactField:
    return _add(
        *(
            _scale(field, coefficient)
            for field, coefficient in zip(fields, coefficients, strict=True)
        )
    )


def _normal_residual_components(
    shape: ExactField,
    production_coordinate: Fraction = ZERO,
) -> tuple[
    Fraction,
    Fraction,
    tuple[Fraction, Fraction],
    ExactField,
    ExactField,
    ExactField,
    tuple[ExactField, ExactField],
    tuple[ExactField, ExactField],
    ExactField,
]:
    _, tangent_gradient = _tangent_gradient(shape)
    frame = _endpoint_frame(shape)
    gram = _gram(frame)
    coefficients = _solve(gram, tuple(_inner(tangent_gradient, field) for field in frame))
    observed = _linear_combination(frame, coefficients)
    residual = _add(tangent_gradient, _scale(observed, Fraction(-1)))
    shape_velocity = _add(
        _scale(frame[0], production_coordinate),
        _scale(frame[1], Fraction(3, 2)),
    )
    gradient_derivative = _tangent_gradient_derivative(shape, shape_velocity)
    frame_derivative = _endpoint_frame_derivative(shape, shape_velocity)
    moving_packet = _add(
        gradient_derivative,
        _scale(frame_derivative[0], -coefficients[0]),
        _scale(frame_derivative[1], -coefficients[1]),
    )
    normal_rate = _inner(residual, moving_packet)
    return (
        _determinant_2(gram),
        normal_rate,
        (coefficients[0], coefficients[1]),
        tangent_gradient,
        residual,
        gradient_derivative,
        frame,
        frame_derivative,
        moving_packet,
    )


def _set_mode(
    field: ExactField,
    mode: exact.Mode,
    coefficient: exact.ExactVector,
) -> None:
    exact._set_hermitian_mode(field, mode, coefficient)


def _build_negative_shape() -> ExactField:
    shape: ExactField = {}
    _set_mode(
        shape,
        (1, 0, 0),
        _vector(_complex(0), _complex(-1, 1), _complex(-1, 3)),
    )
    _set_mode(
        shape,
        (0, 1, 0),
        _vector(_complex(-1, -3), _complex(0), _complex(3, 1)),
    )
    _set_mode(
        shape,
        (1, 1, 0),
        _vector(_complex(0), _complex(0), _complex(-1, -1)),
    )
    _set_mode(
        shape,
        (0, 0, 1),
        _vector(_complex(-3, 3), _complex(3, 3), _complex(0)),
    )
    return _scale(shape, Fraction(1, 12))


def _build_positive_shape() -> ExactField:
    shape: ExactField = {}
    _set_mode(
        shape,
        (1, 0, 0),
        _vector(_complex(0), _complex(3, -3), _complex(-1, -3)),
    )
    _set_mode(
        shape,
        (0, 1, 0),
        _vector(_complex(-2, -1), _complex(0), _complex(-2, 1)),
    )
    _set_mode(
        shape,
        (1, 1, 0),
        _vector(_complex(1, 2), _complex(-1, -2), _complex(-1)),
    )
    _set_mode(
        shape,
        (0, 0, 1),
        _vector(_complex(-3, 3), _complex(0), _complex(0)),
    )
    _set_mode(
        shape,
        (1, 2, 0),
        _vector(_complex(12, -12), _complex(-6, 6), _complex(6, -4)),
    )
    _set_mode(
        shape,
        (0, 2, 1),
        _vector(_complex(10, 5), _complex(-2, -1), _complex(4, 2)),
    )
    return _scale(shape, Fraction(1, 76))


def _build_bracket_shape() -> ExactField:
    shape: ExactField = {}
    _set_mode(
        shape,
        (1, 0, 0),
        _vector(_complex(0), _complex(1, -1), _complex(-3, -2)),
    )
    _set_mode(
        shape,
        (0, 1, 0),
        _vector(_complex(-2, -1), _complex(0), _complex(2, -2)),
    )
    _set_mode(
        shape,
        (1, 1, 0),
        _vector(_complex(3, 3), _complex(-3, -3), _complex(1)),
    )
    _set_mode(
        shape,
        (0, 0, 1),
        _vector(_complex(-3, -2), _complex(-3, -2), _complex(0)),
    )
    return _scale(shape, Fraction(1, 16))


def _assert_admissible(shape: ExactField, representative_count: int) -> None:
    positive_support = tuple(mode for mode in shape if _is_representative(mode))
    assert len(positive_support) == representative_count
    assert integer_lattice_rank(positive_support) == 3
    assert all(
        exact._vector_dot(exact._mode_vector(mode), coefficient) == exact.ZERO_GAUSSIAN
        for mode, coefficient in shape.items()
    )
    assert all(
        shape[exact._negate_mode(mode)] == exact._vector_conjugate(coefficient)
        for mode, coefficient in shape.items()
    )


def _direct_projector_derivative(
    shape: ExactField,
    tangent_gradient: ExactField,
    residual: ExactField,
    gradient_derivative: ExactField,
    frame: tuple[ExactField, ExactField],
    frame_derivative: tuple[ExactField, ExactField],
) -> tuple[ExactField, Fraction, tuple[Fraction, Fraction]]:
    gram = _gram(frame)
    coefficients = _solve(gram, tuple(_inner(tangent_gradient, field) for field in frame))
    gram_derivative: ExactMatrix = tuple(
        tuple(
            _inner(frame_derivative[row], frame[column])
            + _inner(frame[row], frame_derivative[column])
            for column in range(2)
        )
        for row in range(2)
    )
    action_derivative = tuple(
        _inner(frame_derivative[index], tangent_gradient)
        + _inner(frame[index], gradient_derivative)
        for index in range(2)
    )
    coefficient_right = tuple(
        action_derivative[row]
        - sum(gram_derivative[row][column] * coefficients[column] for column in range(2))
        for row in range(2)
    )
    coefficient_derivative = _solve(gram, coefficient_right)
    observed_derivative = _add(
        _linear_combination(frame_derivative, coefficients),
        _linear_combination(frame, coefficient_derivative),
    )
    residual_derivative = _add(
        gradient_derivative,
        _scale(observed_derivative, Fraction(-1)),
    )
    return (
        _tangent_projection(shape, residual_derivative),
        _inner(residual, residual_derivative),
        (coefficient_derivative[0], coefficient_derivative[1]),
    )


def _dilate(field: ExactField, dilation: int) -> ExactField:
    return {
        (
            dilation * mode[0],
            dilation * mode[1],
            dilation * mode[2],
        ): exact._vector_scale(coefficient, (Fraction(1, dilation), ZERO))
        for mode, coefficient in field.items()
    }


def test_complete_exact_witnesses_give_both_moving_normal_rate_signs() -> None:
    negative = _build_negative_shape()
    positive = _build_positive_shape()
    _assert_admissible(negative, 4)
    _assert_admissible(positive, 6)

    negative_nonlinear = exact._nonlinear(negative)
    positive_nonlinear = exact._nonlinear(positive)
    assert (
        _inner(negative, negative),
        _inner(negative, negative_nonlinear),
        _inner(negative, _lambda(negative)),
        len(_complete_modes(negative)),
        len(_complete_directions(negative)),
    ) == (Fraction(1), Fraction(1, 216), Fraction(19, 18), 17, 68)
    assert (
        _inner(positive, positive),
        _inner(positive, positive_nonlinear),
        _inner(positive, _lambda(positive)),
        len(_complete_modes(positive)),
        len(_complete_directions(positive)),
    ) == (Fraction(1), Fraction(39, 54_872), Fraction(7075, 1444), 30, 120)

    negative_packet = _normal_residual_components(negative)
    positive_packet = _normal_residual_components(positive)
    assert negative_packet[0] == Fraction(3285, 38)
    assert negative_packet[1] == Fraction(-2_579_207_330_830_482, 913_790_275) < 0
    assert negative_packet[2] == (
        Fraction(-51_974, 6935),
        Fraction(309, 73),
    )
    assert _inner(negative_packet[4], negative_packet[4]) == Fraction(742_698, 1387)

    assert positive_packet[0] == Fraction(9_012_794_877_717, 33_837_602_500)
    assert (
        positive_packet[1]
        == Fraction(
            6_591_303_944_635_969_996_254_677_302_189_477_895_271_698_775_413,
            8_949_912_919_165_809_278_273_789_368_396_291_417_500,
        )
        > 0
    )
    assert positive_packet[2] == (
        Fraction(-1_090_619_160_974_706_646, 6_265_640_073_369_105),
        Fraction(108_826_896_804_859_702, 1_253_128_014_673_821),
    )
    assert _inner(positive_packet[4], positive_packet[4]) == Fraction(
        13_148_209_178_917_139_618_624_639,
        349_434_746_891_794_985_850,
    )

    positive_at_one = _normal_residual_components(positive, Fraction(1))[1]
    positive_at_minus_three = _normal_residual_components(positive, Fraction(-3))[1]
    rate_slope = positive_at_one - positive_packet[1]
    assert (
        rate_slope
        == Fraction(
            1_164_634_440_681_032_185_579_449_902_130_802_247_511_761_281,
            4_743_770_098_497_778_769_403_068_569_821_355_875,
        )
        > 0
    )
    assert positive_at_minus_three == positive_packet[1] - 3 * rate_slope
    assert (
        positive_at_minus_three
        == Fraction(
            -94_493_386_887_605_186_481_826_048_209_221_022_928_111,
            1_604_789_836_680_259_867_002_651_850_169_677_500,
        )
        < 0
    )
    unique_root = -positive_packet[1] / rate_slope
    assert unique_root == Fraction(
        -54_775_379_041_296_149_553_362_969_270_272_669_489_792_510_599,
        18_259_919_485_469_922_909_639_020_626_205_929_974_838_140_860,
    )
    assert Fraction(-3) < unique_root < 0
    physical_negative_coordinate = Fraction(-29_999, 10_000)
    physical_negative_rate = positive_packet[1] + physical_negative_coordinate * rate_slope
    assert Fraction(-3) < physical_negative_coordinate < unique_root
    assert (
        physical_negative_rate
        == Fraction(
            -460_892_881_295_529_078_994_731_483_991_221_431_259_284_127_977,
            13_424_869_378_748_713_917_410_684_052_594_437_126_250_000,
        )
        < 0
    )

    for shape, packet, expected_counts in (
        (negative, negative_packet, (41, 164, 80, 32, 48)),
        (positive, positive_packet, (80, 320, 156, 56, 100)),
    ):
        shape_velocity = _scale(packet[6][1], Fraction(3, 2))
        directional_modes = _directional_complete_modes(shape, shape_velocity)
        directional_signed = {
            signed_mode
            for mode in directional_modes
            for signed_mode in (mode, exact._negate_mode(mode))
        }
        old_signed = {
            signed_mode
            for mode in _complete_modes(shape)
            for signed_mode in (mode, exact._negate_mode(mode))
        }
        derivative_support = set(packet[5])
        omitted_support = derivative_support - old_signed
        omitted_derivative = {
            mode: coefficient for mode, coefficient in packet[5].items() if mode in omitted_support
        }
        assert (
            len(directional_modes),
            4 * len(directional_modes),
            len(derivative_support),
            len(derivative_support & old_signed),
            len(omitted_support),
        ) == expected_counts
        assert derivative_support <= directional_signed
        assert _inner(packet[4], omitted_derivative) == 0

        direct_derivative, direct_rate, coefficient_derivative = _direct_projector_derivative(
            shape,
            packet[3],
            packet[4],
            packet[5],
            packet[6],
            packet[7],
        )
        full_identity_derivative = _add(
            packet[8],
            _scale(packet[6][0], -coefficient_derivative[0]),
            _scale(packet[6][1], -coefficient_derivative[1]),
        )
        assert direct_derivative == full_identity_derivative
        assert set(direct_derivative) <= directional_signed
        assert packet[1] == direct_rate == _inner(packet[4], direct_derivative)
        assert packet[1] == _inner(packet[4], packet[8])


def test_lie_bracket_substantially_but_not_completely_reduces_the_residual() -> None:
    shape = _build_bracket_shape()
    _assert_admissible(shape, 4)
    nonlinear = exact._nonlinear(shape)
    assert (
        _inner(shape, shape),
        _inner(shape, nonlinear),
        _inner(shape, _lambda(shape)),
        len(_complete_modes(shape)),
        len(_complete_directions(shape)),
    ) == (Fraction(1), Fraction(3, 2048), Fraction(101, 64), 17, 68)

    _, tangent_gradient = _tangent_gradient(shape)
    y_direction, z_direction = _endpoint_frame(shape)
    y_on_z, _ = _endpoint_frame_derivative(shape, z_direction)
    _, z_on_y = _endpoint_frame_derivative(shape, y_direction)
    bracket = _add(z_on_y, _scale(y_on_z, Fraction(-1)))
    augmented_frame = (y_direction, z_direction, bracket)
    gram = _gram(augmented_frame)
    assert (
        _determinant_3(gram)
        == Fraction(
            81_460_754_498_191_360,
            936_543_609,
        )
        > 0
    )

    coefficients = _solve(
        gram,
        tuple(_inner(tangent_gradient, field) for field in augmented_frame),
    )
    assert coefficients == (
        Fraction(-133_869_562_714, 8_739_790_803),
        Fraction(8_762_579_746_273, 1_118_693_222_784),
        Fraction(-79_913_045_977, 124_299_246_976),
    )
    residual = _add(
        tangent_gradient,
        _scale(_linear_combination(augmented_frame, coefficients), Fraction(-1)),
    )
    assert (
        _inner(residual, residual)
        == Fraction(
            462_562_269_296_896,
            218_494_770_075,
        )
        > 0
    )
    residual_fraction = _inner(residual, residual) / _inner(tangent_gradient, tangent_gradient)
    assert residual_fraction == Fraction(
        4_718_597_709_097_636_096,
        96_885_003_252_362_280_221,
    )
    assert residual_fraction < Fraction(1, 20)


def test_integer_dilation_preserves_the_complete_moving_normal_rate() -> None:
    shape = _build_negative_shape()
    dilation = 3
    packet = _normal_residual_components(shape)
    dilated_packet = _normal_residual_components(_dilate(shape, dilation))
    assert dilated_packet[0] == packet[0]
    assert dilated_packet[1] == packet[1]
    assert dilated_packet[2] == packet[2]
    assert dilated_packet[3] == _dilate(packet[3], dilation)
    assert dilated_packet[4] == _dilate(packet[4], dilation)

    rate_at_one = _normal_residual_components(shape, Fraction(1))[1]
    dilated_rate_at_one = _normal_residual_components(
        _dilate(shape, dilation),
        Fraction(1),
    )[1]
    assert dilated_rate_at_one == rate_at_one


def test_proof_records_local_trajectory_and_strict_truth_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "(h_perp,nabla_V h-(nabla_V L)alpha)_E",
        "-2579207330830482/913790275<0",
        "6591303944635969996254677302189477895271698775413",
        "81460754498191360/936543609",
        "c=nu D/S",
        "does not prove a uniform or macroscopic persistence theorem",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
