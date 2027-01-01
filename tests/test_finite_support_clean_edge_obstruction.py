from __future__ import annotations

from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "finite-support-clean-edge-obstruction.md"
)

type Mode = tuple[int, int, int]
type IntegerVector = tuple[int, int, int]
type Gaussian = tuple[Fraction, Fraction]
type ExactVector = tuple[Gaussian, Gaussian, Gaussian]
type ExactField = dict[Mode, ExactVector]
type ModePair = tuple[Mode, Mode]
type ModeCoefficient = tuple[Mode, IntegerVector]
type BilinearRow = tuple[int, int, int, int]
type CartesianBlock = tuple[Mode, tuple[int, int, int], tuple[BilinearRow, BilinearRow]]

ZERO_MODE: Mode = (0, 0, 0)
ZERO = Fraction(0)
ZERO_GAUSSIAN: Gaussian = (ZERO, ZERO)
ONE_GAUSSIAN: Gaussian = (Fraction(1), ZERO)
IMAGINARY_UNIT: Gaussian = (ZERO, Fraction(1))
ZERO_VECTOR: ExactVector = (ZERO_GAUSSIAN, ZERO_GAUSSIAN, ZERO_GAUSSIAN)

APEX: Mode = (0, 0, 2)
FIRST: Mode = (1, 0, 0)
SECOND: Mode = (0, 1, 0)
THIRD: Mode = (-1, -1, 0)
POSITIVE_SUPPORT = (APEX, FIRST, SECOND, THIRD)
POPULATED_FIRST_NEAREST: Mode = (1, 0, 1)
POPULATED_FIRST_ENDPOINT: Mode = (2, 0, 0)
POPULATED_SECOND_NEAREST: Mode = (0, 1, 1)
POPULATED_SECOND_ENDPOINT: Mode = (0, 2, 0)
POPULATED_POSITIVE_SUPPORT = (
    APEX,
    POPULATED_FIRST_NEAREST,
    POPULATED_FIRST_ENDPOINT,
    POPULATED_SECOND_NEAREST,
    POPULATED_SECOND_ENDPOINT,
)


def _gaussian_add(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def _gaussian_subtract(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] - right[0], left[1] - right[1]


def _gaussian_multiply(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gaussian_scale(value: Gaussian, scalar: Fraction) -> Gaussian:
    return scalar * value[0], scalar * value[1]


def _gaussian_conjugate(value: Gaussian) -> Gaussian:
    return value[0], -value[1]


def _vector_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _gaussian_add(left[0], right[0]),
        _gaussian_add(left[1], right[1]),
        _gaussian_add(left[2], right[2]),
    )


def _vector_subtract(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _gaussian_subtract(left[0], right[0]),
        _gaussian_subtract(left[1], right[1]),
        _gaussian_subtract(left[2], right[2]),
    )


def _vector_scale(value: ExactVector, scalar: Gaussian) -> ExactVector:
    return (
        _gaussian_multiply(scalar, value[0]),
        _gaussian_multiply(scalar, value[1]),
        _gaussian_multiply(scalar, value[2]),
    )


def _vector_conjugate(value: ExactVector) -> ExactVector:
    return (
        _gaussian_conjugate(value[0]),
        _gaussian_conjugate(value[1]),
        _gaussian_conjugate(value[2]),
    )


def _vector_cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _gaussian_subtract(
            _gaussian_multiply(left[1], right[2]),
            _gaussian_multiply(left[2], right[1]),
        ),
        _gaussian_subtract(
            _gaussian_multiply(left[2], right[0]),
            _gaussian_multiply(left[0], right[2]),
        ),
        _gaussian_subtract(
            _gaussian_multiply(left[0], right[1]),
            _gaussian_multiply(left[1], right[0]),
        ),
    )


def _vector_dot(left: ExactVector, right: ExactVector) -> Gaussian:
    result = ZERO_GAUSSIAN
    for left_component, right_component in zip(left, right, strict=True):
        result = _gaussian_add(
            result,
            _gaussian_multiply(left_component, right_component),
        )
    return result


def _integer_cross(left: IntegerVector, right: IntegerVector) -> IntegerVector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _exact_vector(value: IntegerVector) -> ExactVector:
    return (
        (Fraction(value[0]), ZERO),
        (Fraction(value[1]), ZERO),
        (Fraction(value[2]), ZERO),
    )


def _negate_mode(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _add_modes(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_squared(mode: Mode) -> int:
    return sum(component * component for component in mode)


def _mode_vector(mode: Mode) -> ExactVector:
    return _exact_vector(mode)


def _set_hermitian_mode(field: ExactField, mode: Mode, value: ExactVector) -> None:
    field[mode] = value
    field[_negate_mode(mode)] = _vector_conjugate(value)


def _field_add_mode(field: ExactField, mode: Mode, value: ExactVector) -> None:
    combined = _vector_add(field.get(mode, ZERO_VECTOR), value)
    if combined == ZERO_VECTOR:
        field.pop(mode, None)
    else:
        field[mode] = combined


def _field_add(left: ExactField, right: ExactField) -> ExactField:
    result = dict(left)
    for mode, value in right.items():
        _field_add_mode(result, mode, value)
    return result


def _field_curl(field: ExactField) -> ExactField:
    return {
        mode: _vector_scale(_vector_cross(_mode_vector(mode), value), IMAGINARY_UNIT)
        for mode, value in field.items()
    }


def _cross_convolution(left: ExactField, right: ExactField) -> ExactField:
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            _field_add_mode(
                result,
                _add_modes(left_mode, right_mode),
                _vector_cross(left_value, right_value),
            )
    return result


def _project_mode(mode: Mode, value: ExactVector) -> ExactVector:
    if mode == ZERO_MODE:
        return value
    longitudinal = _vector_dot(_mode_vector(mode), value)
    mode_squared = _mode_squared(mode)
    correction = (
        _gaussian_scale(longitudinal, Fraction(mode[0], mode_squared)),
        _gaussian_scale(longitudinal, Fraction(mode[1], mode_squared)),
        _gaussian_scale(longitudinal, Fraction(mode[2], mode_squared)),
    )
    return _vector_subtract(value, correction)


def _project_field(field: ExactField) -> ExactField:
    result: ExactField = {}
    for mode, value in field.items():
        projected = _project_mode(mode, value)
        if projected != ZERO_VECTOR:
            result[mode] = projected
    return result


def _nonlinear(field: ExactField) -> ExactField:
    return _project_field(_cross_convolution(field, _field_curl(field)))


def _linearized_nonlinear(field: ExactField, direction: ExactField) -> ExactField:
    return _project_field(
        _field_add(
            _cross_convolution(direction, _field_curl(field)),
            _cross_convolution(field, _field_curl(direction)),
        )
    )


def _field_inner(left: ExactField, right: ExactField) -> Gaussian:
    result = ZERO_GAUSSIAN
    for mode, left_value in left.items():
        right_value = right.get(mode)
        if right_value is not None:
            result = _gaussian_add(
                result,
                _vector_dot(_vector_conjugate(left_value), right_value),
            )
    return result


def _enstrophy_inner(left: ExactField, right: ExactField) -> Gaussian:
    return _field_inner(_field_curl(left), _field_curl(right))


def _stretching(field: ExactField) -> Gaussian:
    return _enstrophy_inner(field, _nonlinear(field))


def _stretching_derivative(field: ExactField, direction: ExactField) -> Gaussian:
    return _gaussian_add(
        _enstrophy_inner(direction, _nonlinear(field)),
        _enstrophy_inner(field, _linearized_nonlinear(field, direction)),
    )


def _integer_transverse_basis(mode: Mode) -> tuple[ExactVector, ExactVector]:
    reference = (0, 1, 0) if mode[1:] == (0, 0) else (1, 0, 0)
    first = _integer_cross(reference, mode)
    second = _integer_cross(mode, first)
    return _exact_vector(first), _exact_vector(second)


def _direction_field(mode: Mode, vector: ExactVector, phase: Gaussian) -> ExactField:
    field: ExactField = {}
    _set_hermitian_mode(field, mode, _vector_scale(vector, phase))
    return field


def _derivative_covector(field: ExactField, mode: Mode) -> tuple[Gaussian, ...]:
    return tuple(
        _stretching_derivative(field, _direction_field(mode, vector, phase))
        for vector in _integer_transverse_basis(mode)
        for phase in (ONE_GAUSSIAN, IMAGINARY_UNIT)
    )


def _witness_field() -> ExactField:
    field: ExactField = {}
    _set_hermitian_mode(field, FIRST, _exact_vector((0, 0, -1)))
    _set_hermitian_mode(field, SECOND, _exact_vector((1, 0, 0)))
    _set_hermitian_mode(
        field,
        THIRD,
        (ZERO_GAUSSIAN, ZERO_GAUSSIAN, (ZERO, Fraction(-1))),
    )
    _set_hermitian_mode(field, APEX, _exact_vector((4, -2, 0)))
    return field


def _canonical_pair(left: Mode, right: Mode) -> ModePair:
    return (left, right) if left <= right else (right, left)


def _pair_representations(support: set[Mode], target: Mode) -> set[ModePair]:
    return {
        _canonical_pair(left, right)
        for left, right in combinations_with_replacement(sorted(support), 2)
        if _add_modes(left, right) == target
    }


def _is_representative(mode: Mode) -> bool:
    return next(component for component in mode if component) > 0


def _determinant(first: Mode, second: Mode, third: Mode) -> int:
    return (
        first[0] * (second[1] * third[2] - second[2] * third[1])
        - first[1] * (second[0] * third[2] - second[2] * third[0])
        + first[2] * (second[0] * third[1] - second[1] * third[0])
    )


def _integer_dot(left: IntegerVector, right: IntegerVector) -> int:
    return sum(
        left_value * right_value for left_value, right_value in zip(left, right, strict=True)
    )


def _trilinear_stretching_term(
    first: ModeCoefficient,
    second: ModeCoefficient,
    third: ModeCoefficient,
) -> int:
    first_mode, first_value = first
    second_mode, second_value = second
    third_mode, third_value = third
    if _add_modes(_add_modes(first_mode, second_mode), third_mode) != ZERO_MODE:
        return 0
    return _mode_squared(first_mode) * _integer_dot(
        first_value,
        _integer_cross(second_value, _integer_cross(third_mode, third_value)),
    )


def _symmetrized_triad_term(
    output: ModeCoefficient,
    first: ModeCoefficient,
    second: ModeCoefficient,
) -> int:
    entries = output, first, second
    return sum(
        _trilinear_stretching_term(entries[i], entries[j], entries[k])
        for i, j, k in permutations(range(3))
    )


def _cartesian_unique_pair_block(
    first_mode: Mode,
    first_basis: tuple[IntegerVector, IntegerVector],
    second_mode: Mode,
    second_basis: tuple[IntegerVector, IntegerVector],
) -> CartesianBlock:
    output_mode = _negate_mode(_add_modes(first_mode, second_mode))
    output_basis: tuple[IntegerVector, IntegerVector] = ((1, -1, 0), (0, 0, 1))

    def build_row(output_value: IntegerVector) -> BilinearRow:
        return (
            _symmetrized_triad_term(
                (output_mode, output_value),
                (first_mode, first_basis[0]),
                (second_mode, second_basis[0]),
            ),
            _symmetrized_triad_term(
                (output_mode, output_value),
                (first_mode, first_basis[0]),
                (second_mode, second_basis[1]),
            ),
            _symmetrized_triad_term(
                (output_mode, output_value),
                (first_mode, first_basis[1]),
                (second_mode, second_basis[0]),
            ),
            _symmetrized_triad_term(
                (output_mode, output_value),
                (first_mode, first_basis[1]),
                (second_mode, second_basis[1]),
            ),
        )

    rows = build_row(output_basis[0]), build_row(output_basis[1])
    return (
        output_mode,
        (
            _mode_squared(first_mode),
            _mode_squared(second_mode),
            _mode_squared(output_mode),
        ),
        (rows[0], rows[1]),
    )


def _bilinear_row_value(
    row: BilinearRow,
    first: tuple[int, int],
    second: tuple[int, int],
) -> int:
    monomials = (
        first[0] * second[0],
        first[0] * second[1],
        first[1] * second[0],
        first[1] * second[1],
    )
    return sum(coefficient * monomial for coefficient, monomial in zip(row, monomials, strict=True))


def _affine_edge_parameter(mode: Mode, start: Mode, end: Mode) -> Fraction | None:
    parameter: Fraction | None = None
    for value, start_value, end_value in zip(mode, start, end, strict=True):
        direction = end_value - start_value
        if direction == 0:
            if value != start_value:
                return None
            continue
        coordinate_parameter = Fraction(value - start_value, direction)
        if parameter is None:
            parameter = coordinate_parameter
        elif coordinate_parameter != parameter:
            return None
    if parameter is None or not ZERO <= parameter <= 1:
        return None
    return parameter


def test_one_sided_cartesian_block_survives_opposite_length_equality() -> None:
    axis: Mode = (2, 0, 0)
    diagonal: Mode = (-1, 1, 0)
    axis_basis: tuple[IntegerVector, IntegerVector] = ((0, 1, 0), (0, 0, 1))
    diagonal_basis: tuple[IntegerVector, IntegerVector] = ((1, 1, 0), (0, 0, 1))
    support = {axis, _negate_mode(axis), diagonal, _negate_mode(diagonal)}
    absent_sum = _add_modes(axis, diagonal)

    assert _integer_cross(axis, diagonal) != ZERO_MODE
    assert absent_sum not in support
    assert _pair_representations(support, absent_sum) == {_canonical_pair(axis, diagonal)}

    q_equals_output = _cartesian_unique_pair_block(
        axis,
        axis_basis,
        diagonal,
        diagonal_basis,
    )
    p_equals_output = _cartesian_unique_pair_block(
        diagonal,
        diagonal_basis,
        axis,
        axis_basis,
    )

    assert q_equals_output == (
        (-1, -1, 0),
        (4, 2, 2),
        ((0, 0, 0, 4), (0, 0, 4, 0)),
    )
    assert p_equals_output == (
        (-1, -1, 0),
        (2, 4, 2),
        ((0, 0, 0, 4), (0, 4, 0, 0)),
    )

    coordinate_pairs = tuple((first, second) for first, second in product(range(-1, 2), repeat=2))
    nonzero_coordinate_pairs = tuple(pair for pair in coordinate_pairs if pair != (0, 0))

    q_equal_rows = q_equals_output[2]
    for first in coordinate_pairs:
        for second in nonzero_coordinate_pairs:
            if all(_bilinear_row_value(row, first, second) == 0 for row in q_equal_rows):
                assert first[1] == 0

    p_equal_rows = p_equals_output[2]
    for first in nonzero_coordinate_pairs:
        for second in coordinate_pairs:
            if all(_bilinear_row_value(row, first, second) == 0 for row in p_equal_rows):
                assert second[1] == 0


def test_bandwidth_two_corner_cannot_match_the_absent_sum_length() -> None:
    corners = tuple((x, y, z) for x, y, z in product((-2, 2), repeat=3))
    bandwidth_two = tuple(
        (x, y, z) for x, y, z in product(range(-2, 3), repeat=3) if (x, y, z) != ZERO_MODE
    )

    for corner in corners:
        assert _mode_squared(corner) == 12
        same_sum_length = tuple(
            mode
            for mode in bandwidth_two
            if _mode_squared(_add_modes(corner, mode)) == _mode_squared(corner)
        )
        same_shell = tuple(
            mode for mode in bandwidth_two if _mode_squared(mode) == _mode_squared(corner)
        )
        assert same_sum_length == ()
        assert set(same_shell) == set(corners)


def test_populated_exposed_edges_have_unique_nearest_absent_sums() -> None:
    support = {
        mode
        for representative in POPULATED_POSITIVE_SUPPORT
        for mode in (representative, _negate_mode(representative))
    }
    assert _determinant(APEX, POPULATED_FIRST_NEAREST, POPULATED_SECOND_NEAREST) == 2

    for nearest, endpoint, functional in (
        (POPULATED_FIRST_NEAREST, POPULATED_FIRST_ENDPOINT, (1, 0, 1)),
        (POPULATED_SECOND_NEAREST, POPULATED_SECOND_ENDPOINT, (0, 1, 1)),
    ):
        functional_values = {
            mode: sum(left * right for left, right in zip(functional, mode, strict=True))
            for mode in support
        }
        maximum = functional_values[APEX]
        exposed_support = {mode for mode, value in functional_values.items() if value == maximum}
        edge_parameters = {
            mode: parameter
            for mode in support
            if (parameter := _affine_edge_parameter(mode, APEX, endpoint)) is not None
        }
        positive_parameters = tuple(
            parameter for parameter in edge_parameters.values() if parameter > 0
        )
        target = _add_modes(APEX, nearest)

        assert maximum == max(functional_values.values())
        assert exposed_support == {APEX, nearest, endpoint}
        assert edge_parameters == {
            APEX: ZERO,
            nearest: Fraction(1, 2),
            endpoint: Fraction(1),
        }
        assert min(positive_parameters) == Fraction(1, 2)
        assert exposed_support != {APEX, endpoint}
        assert target not in support
        assert _pair_representations(support, target) == {_canonical_pair(APEX, nearest)}
        assert (
            _mode_squared(APEX),
            _mode_squared(nearest),
            _mode_squared(target),
        ) == (4, 2, 10)


def test_exact_witness_has_two_clean_exposed_edges_and_positive_stretching() -> None:
    field = _witness_field()
    support = set(field)
    expected_support = {
        mode
        for representative in POSITIVE_SUPPORT
        for mode in (representative, _negate_mode(representative))
    }
    assert support == expected_support
    assert all(value != ZERO_VECTOR for value in field.values())
    assert all(
        _vector_dot(_mode_vector(mode), value) == ZERO_GAUSSIAN for mode, value in field.items()
    )
    assert all(
        field[_negate_mode(mode)] == _vector_conjugate(value) for mode, value in field.items()
    )
    assert _stretching(field) == (Fraction(2), ZERO)
    assert _determinant(APEX, FIRST, SECOND) == 2

    for neighbor, functional in (
        (FIRST, (2, -1, 1)),
        (SECOND, (-1, 2, 1)),
    ):
        maximum = sum(left * right for left, right in zip(functional, APEX, strict=True))
        functional_values = {
            mode: sum(left * right for left, right in zip(functional, mode, strict=True))
            for mode in support
        }
        exposed = {mode for mode, value in functional_values.items() if value == maximum}
        target = _add_modes(APEX, neighbor)
        assert maximum == max(functional_values.values())
        assert exposed == {APEX, neighbor}
        assert target not in support
        assert _pair_representations(support, target) == {_canonical_pair(APEX, neighbor)}
        assert len({_mode_squared(APEX), _mode_squared(neighbor), _mode_squared(target)}) == 3


def test_zero_stretching_separates_ds_outer_from_saturation_stationarity() -> None:
    field = _witness_field()
    _set_hermitian_mode(field, THIRD, _exact_vector((0, 0, 1)))

    assert _stretching(field) == ZERO_GAUSSIAN
    assert _derivative_covector(field, _add_modes(APEX, FIRST)) == (
        ZERO_GAUSSIAN,
        (Fraction(16), ZERO),
        ZERO_GAUSSIAN,
        ZERO_GAUSSIAN,
    )


def test_exact_oracle_checks_every_generated_absent_mode() -> None:
    field = _witness_field()
    support = set(field)
    generated = {
        target
        for left in support
        for right in support
        if (target := _add_modes(left, right)) != ZERO_MODE
    }
    absent = generated - support
    absent_representatives = tuple(sorted(mode for mode in absent if _is_representative(mode)))
    nonzero_covectors: dict[Mode, tuple[Gaussian, ...]] = {}
    for mode in absent_representatives:
        covector = _derivative_covector(field, mode)
        if any(value != ZERO_GAUSSIAN for value in covector):
            nonzero_covectors[mode] = covector

    assert len(absent) == 26
    assert len(absent_representatives) == 13
    assert set(nonzero_covectors) == {
        (0, 1, -2),
        (0, 1, 2),
        (1, -1, 0),
        (1, 0, -2),
        (1, 0, 2),
        (1, 1, -2),
        (1, 1, 2),
        (1, 2, 0),
        (2, 1, 0),
    }
    assert nonzero_covectors[(1, 0, 2)] == (
        ZERO_GAUSSIAN,
        (Fraction(16), ZERO),
        ZERO_GAUSSIAN,
        ZERO_GAUSSIAN,
    )
    assert nonzero_covectors[(0, 1, 2)] == (
        ZERO_GAUSSIAN,
        (Fraction(48), ZERO),
        ZERO_GAUSSIAN,
        (Fraction(80), ZERO),
    )


def test_proof_states_the_exact_theorem_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "`K=-K` be the exact nonzero Fourier support",
        "two support-clean exposed edges",
        "support-clean condition is the special case",
        "alpha+beta=tau",
        "does not depend on the pair lying on an exposed edge",
        "|p| != |q| and |p| != |p+q|",
        "No comparison between the other two lengths is needed",
        "its factors contain no `(Q0^2-d^2)`",
        "does not divide by either helicity coordinate",
        "consumes neither (9)--(10) nor the determinant factorization",
        "all `p`-generic incident-edge radial planes coincide",
        "|p|=|q_e| or |p|=|p+q_e|",
        "The second alternative in (*) is therefore impossible",
        "necessary neighbor is another corner",
        "does not guarantee that both edges in such a pair are `p`-generic",
        "whenever `S(v) != 0`",
        "unconditional statement is about the defined `DS`-outer property",
        "physically relevant branch is `S(v)>0`",
        "q'=-q",
        "m=p-q'=p+q",
        "span_C{p,q} intersect span_C{p,r}=span_C{p}",
        "S=2",
        "(K+K) minus (K union {0})",
        "support-populated exposed edges",
        "opposite-length equality branch",
        "does not reduce the separately enumerated eight-representative frontier",
        "coplanar edge planes",
        "outer necessary condition",
        "does not solve the Clay Millennium problem",
    )
    for statement in required_statements:
        assert statement in proof
