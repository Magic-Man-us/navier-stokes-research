from __future__ import annotations

import hashlib
import itertools
import json
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import cast

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "bandwidth-one-outer-system-reduction.md"
)
POLARIZATIONS = 2
ZERO_MODE = (0, 0, 0)

type Mode = tuple[int, int, int]
type Vector = tuple[int, int, int]
type Variable = tuple[Mode, int]
type Monomial = tuple[int, ...]
type IntegerPolynomial = dict[Monomial, int]
type RationalPolynomial = dict[Monomial, Fraction]
type ModePair = tuple[Mode, Mode]
type Line = tuple[int, int]
type Matrix2 = tuple[tuple[int, int], tuple[int, int]]
type Coordinate = tuple[Mode, int]
type CoordinateMonomial = tuple[Coordinate, ...]
type CoordinatePolynomial = dict[CoordinateMonomial, int]
type SupportRecord = tuple[frozenset[Mode], dict[Mode, Line]]
type PropagationResult = tuple[str, str | None, dict[Mode, Line]]
type OuterSystem = tuple[
    tuple[Variable, ...],
    tuple[Mode, ...],
    dict[Variable, IntegerPolynomial],
]


def _is_representative(mode: Mode) -> bool:
    return next(component for component in mode if component) > 0


def _representative_cube_support(bandwidth: int) -> tuple[Mode, ...]:
    modes = (
        (first, second, third)
        for first in range(-bandwidth, bandwidth + 1)
        for second in range(-bandwidth, bandwidth + 1)
        for third in range(-bandwidth, bandwidth + 1)
        if (first, second, third) != ZERO_MODE
    )
    return tuple(mode for mode in modes if _is_representative(mode))


def _negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _dot(left: Vector, right: Vector) -> int:
    return sum(
        left_component * right_component
        for left_component, right_component in zip(left, right, strict=True)
    )


def _cross(left: Vector, right: Vector) -> Vector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _canonical_mode(mode: Mode) -> Mode:
    return mode if _is_representative(mode) else _negate(mode)


def _transverse_basis(mode: Mode) -> tuple[Vector, Vector]:
    representative = _canonical_mode(mode)
    reference = (0, 1, 0) if representative[1:] == (0, 0) else (1, 0, 0)
    first = _cross(reference, representative)
    second = _cross(representative, first)
    assert _dot(representative, first) == 0
    assert _dot(representative, second) == 0
    assert _dot(first, second) == 0
    return first, second


def _stripped_trilinear(
    first: Variable,
    second: Variable,
    third: Variable,
) -> int:
    if _add(_add(first[0], second[0]), third[0]) != ZERO_MODE:
        return 0
    first_vector = _transverse_basis(first[0])[first[1]]
    second_vector = _transverse_basis(second[0])[second[1]]
    third_vector = _transverse_basis(third[0])[third[1]]
    return _dot(first[0], first[0]) * _dot(
        first_vector,
        _cross(second_vector, _cross(third[0], third_vector)),
    )


def _derivative_polynomial(
    variation: Variable,
    variables: tuple[Variable, ...],
) -> IntegerPolynomial:
    polynomial: IntegerPolynomial = {}
    for left_index in range(len(variables)):
        for right_index in range(left_index, len(variables)):
            ordered_pairs = (
                ((left_index, right_index),)
                if left_index == right_index
                else ((left_index, right_index), (right_index, left_index))
            )
            coefficient = 0
            for ordered_left, ordered_right in ordered_pairs:
                left = variables[ordered_left]
                right = variables[ordered_right]
                coefficient += _stripped_trilinear(variation, left, right)
                coefficient += _stripped_trilinear(left, variation, right)
                coefficient += _stripped_trilinear(left, right, variation)
            if coefficient:
                polynomial[(left_index, right_index)] = coefficient
    return polynomial


def _stretching_polynomial(variables: tuple[Variable, ...]) -> RationalPolynomial:
    polynomial: defaultdict[Monomial, Fraction] = defaultdict(Fraction)
    for variable_index, variable in enumerate(variables):
        derivative = _derivative_polynomial(variable, variables)
        for monomial, coefficient in derivative.items():
            polynomial[tuple(sorted((variable_index, *monomial)))] += Fraction(coefficient, 3)
    return {monomial: coefficient for monomial, coefficient in polynomial.items() if coefficient}


def _outer_system() -> OuterSystem:
    active_representatives = _representative_cube_support(1)
    complete_representatives = _representative_cube_support(2)
    active_signed = active_representatives + tuple(map(_negate, active_representatives))
    outer_representatives = tuple(
        mode for mode in complete_representatives if mode not in frozenset(active_representatives)
    )
    outer_signed = outer_representatives + tuple(map(_negate, outer_representatives))
    variables = tuple(
        (mode, polarization) for mode in active_signed for polarization in range(POLARIZATIONS)
    )
    derivatives = {
        (mode, polarization): _derivative_polynomial((mode, polarization), variables)
        for mode in outer_signed
        for polarization in range(POLARIZATIONS)
    }
    return variables, outer_signed, derivatives


def _row_rank(rows: tuple[IntegerPolynomial, ...]) -> int:
    monomials = sorted(set().union(*(row for row in rows)))
    matrix = [[Fraction(row.get(monomial, 0)) for monomial in monomials] for row in rows]
    rank = 0
    for column in range(len(monomials)):
        pivot = next((index for index in range(rank, len(rows)) if matrix[index][column]), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        pivot_value = matrix[rank][column]
        matrix[rank] = [entry / pivot_value for entry in matrix[rank]]
        for index in range(len(rows)):
            if index != rank and matrix[index][column]:
                scale = matrix[index][column]
                matrix[index] = [
                    entry - scale * pivot_entry
                    for entry, pivot_entry in zip(matrix[index], matrix[rank], strict=True)
                ]
        rank += 1
    return rank


def _mode_type(mode: Mode) -> Mode:
    return cast(Mode, tuple(sorted(map(abs, mode))))


def _active_mode_class(mode: Mode) -> str:
    return {1: "axis", 2: "face", 3: "corner"}[sum(component != 0 for component in mode)]


def _input_pairs(
    polynomial: IntegerPolynomial,
    variables: tuple[Variable, ...],
) -> set[ModePair]:
    pairs: set[ModePair] = set()
    for left_index, right_index in polynomial:
        pairs.add(
            cast(
                ModePair,
                tuple(sorted((variables[left_index][0], variables[right_index][0]))),
            )
        )
    return pairs


def _bilinear_matrix(
    rows: tuple[IntegerPolynomial, IntegerPolynomial],
    variables: tuple[Variable, ...],
    pair: ModePair,
    row_index: int,
) -> Matrix2:
    variable_index = {variable: index for index, variable in enumerate(variables)}
    entries = tuple(
        tuple(
            rows[row_index].get(
                tuple(
                    sorted(
                        (
                            variable_index[(pair[0], left_polarization)],
                            variable_index[(pair[1], right_polarization)],
                        )
                    )
                ),
                0,
            )
            for right_polarization in range(POLARIZATIONS)
        )
        for left_polarization in range(POLARIZATIONS)
    )
    return cast(Matrix2, entries)


def _determinant_polynomial(first: Matrix2, second: Matrix2) -> tuple[int, int, int]:
    a00, a01 = first[0]
    a10, a11 = first[1]
    b00, b01 = second[0]
    b10, b11 = second[1]
    return (
        a00 * b01 - a01 * b00,
        a00 * b11 + a10 * b01 - a01 * b10 - a11 * b00,
        a10 * b11 - a11 * b10,
    )


def _primitive_line_from_square(quadratic: tuple[int, int, int]) -> Line:
    aa, ab, bb = quadratic
    if aa and not ab and not bb:
        return 0, 1
    if bb and not ab and not aa:
        return 1, 0
    assert ab * ab == 4 * aa * bb
    raw = (ab, -2 * aa) if aa else (-2 * bb, ab)
    common = abs(__import__("math").gcd(*raw))
    line = raw[0] // common, raw[1] // common
    if next(component for component in line if component) < 0:
        line = -line[0], -line[1]
    return line


def _transpose(matrix: Matrix2) -> Matrix2:
    return (matrix[0][0], matrix[1][0]), (matrix[0][1], matrix[1][1])


def _evaluate_bilinear(matrix: Matrix2, left: Line, right: Line) -> int:
    return sum(matrix[i][j] * left[i] * right[j] for i in range(2) for j in range(2))


def _common_projective_lines(first: Matrix2, second: Matrix2) -> tuple[Line, Line]:
    left = _primitive_line_from_square(_determinant_polynomial(first, second))
    right = _primitive_line_from_square(
        _determinant_polynomial(_transpose(first), _transpose(second))
    )
    assert _evaluate_bilinear(first, left, right) == 0
    assert _evaluate_bilinear(second, left, right) == 0
    return left, right


def _coefficient_vector(mode: Mode, line: Line) -> Vector:
    transverse = _transverse_basis(mode)
    return cast(
        Vector,
        tuple(
            line[0] * transverse[0][index] + line[1] * transverse[1][index] for index in range(3)
        ),
    )


def _transform_matrix(matrix: Matrix2, left_line: Line, right_line: Line) -> Matrix2:
    left_change = (left_line, (-left_line[1], left_line[0]))
    right_change = (right_line, (-right_line[1], right_line[0]))
    return cast(
        Matrix2,
        tuple(
            tuple(
                sum(
                    left_change[left_coordinate][i]
                    * matrix[i][j]
                    * right_change[right_coordinate][j]
                    for i in range(2)
                    for j in range(2)
                )
                for right_coordinate in range(2)
            )
            for left_coordinate in range(2)
        ),
    )


def _primitive(values: tuple[int, ...]) -> tuple[int, ...]:
    import math

    common = 0
    for value in values:
        common = math.gcd(common, abs(value))
    answer = tuple(value // common for value in values)
    if next(value for value in answer if value) < 0:
        answer = tuple(-value for value in answer)
    return answer


def _radical_normal_form(
    first: Matrix2,
    second: Matrix2,
    left_line: Line,
    right_line: Line,
) -> tuple[int, int, int]:
    transformed = (
        _transform_matrix(first, left_line, right_line),
        _transform_matrix(second, left_line, right_line),
    )
    assert transformed[0][0][0] == transformed[1][0][0] == 0
    cross_coefficients = tuple((matrix[0][1], matrix[1][0]) for matrix in transformed)
    assert cross_coefficients[0][0] * cross_coefficients[1][1] == (
        cross_coefficients[0][1] * cross_coefficients[1][0]
    )
    if cross_coefficients[0][0]:
        annihilator = cross_coefficients[1][0], -cross_coefficients[0][0]
    else:
        annihilator = cross_coefficients[1][1], -cross_coefficients[0][1]
    product_matrix = cast(
        Matrix2,
        tuple(
            tuple(
                sum(
                    scale * matrix[row][column]
                    for scale, matrix in zip(annihilator, transformed, strict=True)
                )
                for column in range(2)
            )
            for row in range(2)
        ),
    )
    product_coefficient = product_matrix[1][1]
    assert product_matrix == ((0, 0), (0, product_coefficient))
    source = next(matrix for matrix in transformed if matrix[0][1] and matrix[1][0])
    reduced_matrix = cast(
        Matrix2,
        tuple(
            tuple(
                product_coefficient * source[row][column]
                - source[1][1] * product_matrix[row][column]
                for column in range(2)
            )
            for row in range(2)
        ),
    )
    alpha = reduced_matrix[0][1]
    beta = reduced_matrix[1][0]
    assert alpha and beta and product_coefficient
    assert reduced_matrix == ((0, alpha), (beta, 0))
    return cast(tuple[int, int, int], _primitive((alpha, beta, product_coefficient)))


def _polynomial_add(
    left: IntegerPolynomial,
    right: IntegerPolynomial,
) -> IntegerPolynomial:
    result: defaultdict[Monomial, int] = defaultdict(int, left)
    for monomial, coefficient in right.items():
        result[monomial] += coefficient
        if not result[monomial]:
            del result[monomial]
    return dict(result)


def _polynomial_scale(polynomial: IntegerPolynomial, scalar: int) -> IntegerPolynomial:
    return {monomial: scalar * coefficient for monomial, coefficient in polynomial.items()}


def _polynomial_multiply(
    left: IntegerPolynomial,
    right: IntegerPolynomial,
) -> IntegerPolynomial:
    result: defaultdict[Monomial, int] = defaultdict(int)
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            powers = tuple(
                left_power + right_power
                for left_power, right_power in zip(
                    left_monomial,
                    right_monomial,
                    strict=True,
                )
            )
            result[powers] += left_coefficient * right_coefficient
    return dict(result)


def _type_122_labels(
    variables: tuple[Variable, ...],
    outer_signed: tuple[Mode, ...],
    derivatives: dict[Variable, IntegerPolynomial],
) -> dict[ModePair, tuple[Line, Line]]:
    labels: dict[ModePair, tuple[Line, Line]] = {}
    for outer in (mode for mode in outer_signed if _mode_type(mode) == (1, 2, 2)):
        rows = derivatives[(outer, 0)], derivatives[(outer, 1)]
        pairs = _input_pairs(rows[0], variables) | _input_pairs(rows[1], variables)
        assert len(pairs) == 1
        pair = next(iter(pairs))
        first = _bilinear_matrix(rows, variables, pair, 0)
        second = _bilinear_matrix(rows, variables, pair, 1)
        lines = _common_projective_lines(first, second)
        normal = _cross(*pair)
        assert _dot(_coefficient_vector(pair[0], lines[0]), normal) == 0
        assert _dot(_coefficient_vector(pair[1], lines[1]), normal) == 0
        _radical_normal_form(first, second, *lines)
        labels[pair] = lines
    return labels


def _permutation_sign(permutation: tuple[int, int, int]) -> int:
    inversions = sum(
        permutation[left] > permutation[right] for left in range(3) for right in range(left + 1, 3)
    )
    return -1 if inversions % 2 else 1


def _proper_cube_rotations() -> tuple[tuple[tuple[int, int, int], Mode], ...]:
    return tuple(
        (cast(tuple[int, int, int], permutation), cast(Mode, signs))
        for permutation in itertools.permutations(range(3))
        for signs in itertools.product((-1, 1), repeat=3)
        if _permutation_sign(cast(tuple[int, int, int], permutation))
        * signs[0]
        * signs[1]
        * signs[2]
        == 1
    )


def _rotate_mode(
    mode: Mode,
    rotation: tuple[tuple[int, int, int], Mode],
) -> Mode:
    permutation, signs = rotation
    return cast(Mode, tuple(signs[index] * mode[permutation[index]] for index in range(3)))


def _primitive_coordinate_polynomial(
    polynomial: CoordinatePolynomial,
) -> CoordinatePolynomial:
    monomials = sorted(polynomial)
    coefficients = _primitive(tuple(polynomial[monomial] for monomial in monomials))
    return dict(zip(monomials, coefficients, strict=True))


def _restrict_polynomial(
    polynomial: IntegerPolynomial | RationalPolynomial,
    variables: tuple[Variable, ...],
    support: frozenset[Mode],
    lines: dict[Mode, Line],
    *,
    axis_lines: dict[Mode, Line] | None = None,
) -> CoordinatePolynomial:
    restricted: defaultdict[CoordinateMonomial, Fraction] = defaultdict(Fraction)
    for monomial, coefficient in polynomial.items():
        coordinates: list[Coordinate] = []
        scale = Fraction(coefficient)
        for variable_index in monomial:
            mode, polarization = variables[variable_index]
            if _active_mode_class(mode) == "axis":
                line = None if axis_lines is None else axis_lines.get(mode)
            elif mode not in support:
                scale = Fraction(0)
                break
            else:
                line = lines.get(mode)
            if line is None:
                coordinates.append((mode, polarization))
                continue
            scale *= line[polarization]
            if not scale:
                break
            coordinates.append((mode, -1))
        if scale:
            restricted[tuple(sorted(coordinates))] += scale
    answer = {monomial: value for monomial, value in restricted.items() if value}
    assert all(value.denominator == 1 for value in answer.values())
    return {monomial: int(value) for monomial, value in answer.items()}


def _contains_axis_coordinate(polynomial: CoordinatePolynomial) -> bool:
    return any(
        _active_mode_class(coordinate[0]) == "axis"
        for monomial in polynomial
        for coordinate in monomial
    )


def _restricted_outer_equations(
    variables: tuple[Variable, ...],
    outer_signed: tuple[Mode, ...],
    derivatives: dict[Variable, IntegerPolynomial],
    support: frozenset[Mode],
    lines: dict[Mode, Line],
    *,
    require_axis_free: bool,
) -> tuple[CoordinatePolynomial, ...]:
    unique: dict[tuple[tuple[CoordinateMonomial, int], ...], CoordinatePolynomial] = {}
    for outer in outer_signed:
        for polarization in range(POLARIZATIONS):
            restricted = _restrict_polynomial(
                derivatives[(outer, polarization)],
                variables,
                support,
                lines,
            )
            if not restricted or (
                require_axis_free and _contains_axis_coordinate(restricted)
            ):
                continue
            primitive = _primitive_coordinate_polynomial(restricted)
            unique[tuple(sorted(primitive.items()))] = primitive
    return tuple(unique.values())


def _strip_common_line_scalars(
    polynomial: CoordinatePolynomial,
) -> CoordinatePolynomial:
    common = Counter(next(iter(polynomial)))
    for monomial in polynomial:
        common &= Counter(monomial)
    common = Counter(
        {coordinate: count for coordinate, count in common.items() if coordinate[1] == -1}
    )
    reduced: CoordinatePolynomial = {}
    for monomial, coefficient in polynomial.items():
        remainder = list(monomial)
        for coordinate, count in common.items():
            for _ in range(count):
                remainder.remove(coordinate)
        reduced[tuple(remainder)] = coefficient
    return _primitive_coordinate_polynomial(reduced)


def _linear_row(polynomial: CoordinatePolynomial) -> tuple[Mode, Line] | None:
    coordinates = {coordinate for monomial in polynomial for coordinate in monomial}
    modes = {coordinate[0] for coordinate in coordinates}
    if (
        len(modes) != 1
        or any(len(monomial) != 1 for monomial in polynomial)
        or any(coordinate[1] not in range(POLARIZATIONS) for coordinate in coordinates)
    ):
        return None
    mode = next(iter(modes))
    row = cast(
        Line,
        tuple(polynomial.get(((mode, polarization),), 0) for polarization in range(POLARIZATIONS)),
    )
    return mode, row


def _bilinear_row(polynomial: CoordinatePolynomial) -> tuple[ModePair, Matrix2] | None:
    coordinates = {coordinate for monomial in polynomial for coordinate in monomial}
    modes = tuple(sorted({coordinate[0] for coordinate in coordinates}))
    if (
        len(modes) != 2
        or any(len(monomial) != 2 for monomial in polynomial)
        or any(coordinate[1] not in range(POLARIZATIONS) for coordinate in coordinates)
        or any(
            {coordinate[0] for coordinate in monomial} != set(modes)
            for monomial in polynomial
        )
    ):
        return None
    pair = modes
    matrix = cast(
        Matrix2,
        tuple(
            tuple(
                polynomial.get(
                    tuple(sorted(((pair[0], left), (pair[1], right)))),
                    0,
                )
                for right in range(POLARIZATIONS)
            )
            for left in range(POLARIZATIONS)
        ),
    )
    return pair, matrix


def _rank(rows: tuple[tuple[int, ...], ...]) -> int:
    if not rows:
        return 0
    matrix = [[Fraction(value) for value in row] for row in rows]
    rank = 0
    for column in range(len(matrix[0])):
        pivot = next(
            (index for index in range(rank, len(matrix)) if matrix[index][column]),
            None,
        )
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        pivot_value = matrix[rank][column]
        matrix[rank] = [value / pivot_value for value in matrix[rank]]
        for index, row in enumerate(matrix):
            if index == rank or not row[column]:
                continue
            scale = row[column]
            matrix[index] = [
                value - scale * pivot_entry
                for value, pivot_entry in zip(row, matrix[rank], strict=True)
            ]
        rank += 1
    return rank


def _matrix_row(matrix: Matrix2) -> tuple[int, ...]:
    return matrix[0] + matrix[1]


def _projective_lines(rows: tuple[Matrix2, ...]) -> tuple[Line, Line] | None:
    independent = next(
        (
            (first, second)
            for first, second in itertools.combinations(rows, 2)
            if _rank((_matrix_row(first), _matrix_row(second))) == 2
        ),
        None,
    )
    if independent is None:
        return None
    left_resultant = _determinant_polynomial(*independent)
    right_resultant = _determinant_polynomial(
        _transpose(independent[0]),
        _transpose(independent[1]),
    )
    if (
        left_resultant == (0, 0, 0)
        or right_resultant == (0, 0, 0)
        or left_resultant[1] ** 2 != 4 * left_resultant[0] * left_resultant[2]
        or right_resultant[1] ** 2 != 4 * right_resultant[0] * right_resultant[2]
    ):
        return None
    lines = (
        _primitive_line_from_square(left_resultant),
        _primitive_line_from_square(right_resultant),
    )
    if any(_evaluate_bilinear(row, *lines) for row in rows):
        return None
    return lines


def _line_from_row(row: Line) -> Line:
    return cast(Line, _primitive((row[1], -row[0])))


def _support_records(
    variables: tuple[Variable, ...],
    labels: dict[ModePair, tuple[Line, Line]],
) -> tuple[SupportRecord, ...]:
    vertex_labels: defaultdict[Mode, list[tuple[Mode, Line]]] = defaultdict(list)
    for (left, right), (left_line, right_line) in labels.items():
        vertex_labels[left].append((right, left_line))
        vertex_labels[right].append((left, right_line))
    nonaxial = tuple(
        sorted(
            mode
            for mode in {variable[0] for variable in variables}
            if mode in vertex_labels
        )
    )
    representatives = tuple(sorted({_canonical_mode(mode) for mode in nonaxial}))
    records: list[SupportRecord] = []
    for mask in range(1 << len(representatives)):
        support = frozenset(
            mode
            for index, representative in enumerate(representatives)
            if mask & (1 << index)
            for mode in (representative, _negate(representative))
        )
        required = {
            mode: {line for neighbor, line in vertex_labels[mode] if neighbor in support}
            for mode in support
        }
        if not all(
            len(lines) <= 1 and lines == required[_negate(mode)]
            for mode, lines in required.items()
        ):
            continue
        records.append(
            (
                support,
                {mode: next(iter(lines)) for mode, lines in required.items() if lines},
            )
        )
    return tuple(records)


def _propagate_nonaxial_lines(
    record: SupportRecord,
    variables: tuple[Variable, ...],
    outer_signed: tuple[Mode, ...],
    derivatives: dict[Variable, IntegerPolynomial],
) -> PropagationResult:
    support, initial_lines = record
    lines = dict(initial_lines)
    for _ in range(8):
        equations = _restricted_outer_equations(
            variables,
            outer_signed,
            derivatives,
            support,
            lines,
            require_axis_free=True,
        )
        reduced = tuple(_strip_common_line_scalars(equation) for equation in equations)
        if any(polynomial == {(): 1} for polynomial in reduced):
            return "infeasible", "nonzero scalar monomial", lines

        pair_rows: defaultdict[ModePair, list[Matrix2]] = defaultdict(list)
        for polynomial in reduced:
            bilinear = _bilinear_row(polynomial)
            if bilinear is None or any(mode in lines for mode in bilinear[0]):
                continue
            pair_rows[bilinear[0]].append(bilinear[1])
        pair_additions: dict[Mode, Line] = {}
        for pair, bilinear_rows in pair_rows.items():
            projective = _projective_lines(tuple(bilinear_rows))
            if projective is None:
                continue
            for mode, line in zip(pair, projective, strict=True):
                if mode in pair_additions and pair_additions[mode] != line:
                    return "infeasible", "incompatible bilinear projective lines", lines
                pair_additions[mode] = line
        if pair_additions:
            for mode, line in tuple(pair_additions.items()):
                opposite = _negate(mode)
                opposite_line = pair_additions.get(opposite) or lines.get(opposite)
                if opposite_line is not None and opposite_line != line:
                    return "infeasible", "incompatible bilinear projective lines", lines
                pair_additions[opposite] = line
            lines.update(pair_additions)
            continue

        rows_by_mode: defaultdict[Mode, list[Line]] = defaultdict(list)
        for polynomial in reduced:
            linear = _linear_row(polynomial)
            if linear is not None and linear[0] not in lines:
                rows_by_mode[linear[0]].append(linear[1])
        additions: dict[Mode, Line] = {}
        for mode, linear_rows in rows_by_mode.items():
            row_rank = _rank(tuple(linear_rows))
            if row_rank == 2:
                return "infeasible", "two independent projective line constraints", lines
            if row_rank == 1:
                additions[mode] = _line_from_row(linear_rows[0])
        for mode, line in tuple(additions.items()):
            opposite = _negate(mode)
            opposite_line = additions.get(opposite) or lines.get(opposite)
            if opposite_line is not None and opposite_line != line:
                return "infeasible", "two independent projective line constraints", lines
            additions[opposite] = line
        if not additions:
            return "survives", None, lines
        lines.update(additions)
    raise AssertionError("nonaxial line propagation did not terminate")


def _axis_rank_closes_stretching(
    support: frozenset[Mode],
    lines: dict[Mode, Line],
    variables: tuple[Variable, ...],
    outer_signed: tuple[Mode, ...],
    derivatives: dict[Variable, IntegerPolynomial],
    stretching: RationalPolynomial,
) -> tuple[bool, tuple[tuple[Mode, int, Line | None], ...]]:
    assert support <= lines.keys()
    equations = _restricted_outer_equations(
        variables,
        outer_signed,
        derivatives,
        support,
        lines,
        require_axis_free=False,
    )
    rows_by_mode: defaultdict[Mode, list[Line]] = defaultdict(list)
    for equation in equations:
        parsed = _linear_row(_strip_common_line_scalars(equation))
        if parsed is not None and _active_mode_class(parsed[0]) == "axis":
            rows_by_mode[parsed[0]].append(parsed[1])
    axis_lines: dict[Mode, Line] = {}
    certificate: list[tuple[Mode, int, Line | None]] = []
    axis_modes = sorted(
        mode
        for mode in {variable[0] for variable in variables}
        if _active_mode_class(mode) == "axis"
    )
    for mode in axis_modes:
        rows = tuple(rows_by_mode[mode])
        rank = _rank(rows)
        line = _line_from_row(rows[0]) if rank == 1 else None
        certificate.append((mode, rank, line))
        if rank == 2:
            axis_lines[mode] = (0, 0)
        elif line is not None:
            axis_lines[mode] = line
    reduced_stretching = _restrict_polynomial(
        stretching,
        variables,
        support,
        lines,
        axis_lines=axis_lines,
    )
    return not reduced_stretching, tuple(certificate)


def _rotation_orbits(
    supports: tuple[frozenset[Mode], ...],
) -> tuple[set[frozenset[Mode]], ...]:
    lookup = set(supports)
    unseen = set(supports)
    orbits: list[set[frozenset[Mode]]] = []
    while unseen:
        representative = min(unseen, key=lambda support: tuple(sorted(support)))
        orbit = {
            frozenset(_rotate_mode(mode, rotation) for mode in representative)
            for rotation in _proper_cube_rotations()
        }
        assert orbit <= lookup
        orbits.append(orbit)
        unseen -= orbit
    return tuple(orbits)


def test_integer_oracle_derives_every_outer_character_rank_and_pair_class() -> None:
    variables, outer_signed, derivatives = _outer_system()
    expected = (
        ((0, 0, 2), 6, 2, 4, (("corner", "corner", 2), ("face", "face", 2))),
        ((0, 1, 2), 24, 2, 3, (("axis", "face", 1), ("corner", "face", 2))),
        ((0, 2, 2), 12, 1, 1, (("corner", "corner", 1),)),
        ((1, 1, 2), 24, 2, 2, (("axis", "corner", 1), ("face", "face", 1))),
        ((1, 2, 2), 24, 2, 1, (("corner", "face", 1),)),
        ((2, 2, 2), 8, 0, 0, ()),
    )
    assert len(variables) == 52
    assert len(outer_signed) == 98
    assert len(derivatives) == 196

    total_rank = 0
    for mode_type, signed_count, rank, pair_count, expected_pair_classes in expected:
        modes = tuple(mode for mode in outer_signed if _mode_type(mode) == mode_type)
        assert len(modes) == signed_count
        for mode in modes:
            rows = derivatives[(mode, 0)], derivatives[(mode, 1)]
            pairs = _input_pairs(rows[0], variables) | _input_pairs(rows[1], variables)
            pair_classes = Counter(
                tuple(sorted((_active_mode_class(left), _active_mode_class(right))))
                for left, right in pairs
            )
            assert _row_rank(rows) == rank
            assert len(pairs) == pair_count
            assert (
                tuple(sorted((left, right, count) for (left, right), count in pair_classes.items()))
                == expected_pair_classes
            )
            total_rank += rank
    assert total_rank == 168


def test_representative_and_all_signed_type_122_blocks_have_the_exact_radical() -> None:
    variables, outer_signed, derivatives = _outer_system()
    representative_rows = derivatives[((1, 2, 2), 0)], derivatives[((1, 2, 2), 1)]
    representative_pair = ((-1, -1, -1), (0, -1, -1))
    assert _bilinear_matrix(representative_rows, variables, representative_pair, 0) == (
        (0, 48),
        (-56, 0),
    )
    assert _bilinear_matrix(representative_rows, variables, representative_pair, 1) == (
        (-8, 0),
        (0, 0),
    )

    a: IntegerPolynomial = {(1, 0, 0, 1): 1}
    b: IntegerPolynomial = {(0, 1, 1, 0): 1}
    c: IntegerPolynomial = {(1, 0, 1, 0): 1}
    f = _polynomial_add(_polynomial_scale(a, 6), _polynomial_scale(b, -7))
    x1_y1: IntegerPolynomial = {(0, 1, 0, 1): 1}
    shared = _polynomial_multiply(x1_y1, c)
    assert _polynomial_scale(_polynomial_multiply(a, a), 36) == _polynomial_add(
        _polynomial_scale(_polynomial_multiply(a, f), 6),
        _polynomial_scale(shared, 42),
    )
    assert _polynomial_scale(_polynomial_multiply(b, b), 49) == _polynomial_add(
        _polynomial_scale(_polynomial_multiply(b, f), -7),
        _polynomial_scale(shared, 42),
    )

    labels = _type_122_labels(variables, outer_signed, derivatives)
    assert len(labels) == 24
    normal_forms: Counter[tuple[int, int, int]] = Counter()
    for pair, lines in labels.items():
        outer = _negate(_add(*pair))
        rows = derivatives[(outer, 0)], derivatives[(outer, 1)]
        normal_forms[
            _radical_normal_form(
                _bilinear_matrix(rows, variables, pair, 0),
                _bilinear_matrix(rows, variables, pair, 1),
                *lines,
            )
        ] += 1
    assert sorted(normal_forms.values()) == [2, 2, 2, 2, 4, 4, 4, 4]


def test_type_122_support_graph_has_the_sharp_cube_reduction() -> None:
    variables, outer_signed, derivatives = _outer_system()
    labels = _type_122_labels(variables, outer_signed, derivatives)
    vertex_labels: defaultdict[Mode, list[tuple[Mode, Line]]] = defaultdict(list)
    for (left, right), (left_line, right_line) in labels.items():
        vertex_labels[left].append((right, left_line))
        vertex_labels[right].append((left, right_line))
    nonaxial = tuple(
        sorted(mode for mode in {variable[0] for variable in variables} if vertex_labels[mode])
    )
    assert Counter(len(vertex_labels[mode]) for mode in nonaxial) == {2: 12, 3: 8}
    assert all(
        len({line for _, line in vertex_labels[mode]}) == 1
        for mode in nonaxial
        if _active_mode_class(mode) == "face"
    )
    assert all(
        len({line for _, line in vertex_labels[mode]}) == 3
        for mode in nonaxial
        if _active_mode_class(mode) == "corner"
    )

    best_supports: list[frozenset[Mode]] = []
    best_size = 0
    for mask in range(1 << len(nonaxial)):
        support = frozenset(
            nonaxial[index] for index in range(len(nonaxial)) if mask & (1 << index)
        )
        valid = all(
            len({line for neighbor, line in vertex_labels[mode] if neighbor in support}) <= 1
            for mode in support
        )
        if not valid or len(support) < best_size:
            continue
        if len(support) > best_size:
            best_size = len(support)
            best_supports = []
        best_supports.append(support)
    assert best_size == 12
    assert len(best_supports) == 32
    assert Counter(
        (
            sum(_active_mode_class(mode) == "face" for mode in support),
            sum(_active_mode_class(mode) == "corner" for mode in support),
        )
        for support in best_supports
    ) == {(4, 8): 9, (6, 6): 16, (8, 4): 6, (12, 0): 1}

    representatives = tuple(sorted({_canonical_mode(mode) for mode in nonaxial}))
    hermitian_valid: list[frozenset[Mode]] = []
    for mask in range(1 << len(representatives)):
        support = frozenset(
            mode
            for index, representative in enumerate(representatives)
            if mask & (1 << index)
            for mode in (representative, _negate(representative))
        )
        valid = all(
            len(required := {line for neighbor, line in vertex_labels[mode] if neighbor in support})
            <= 1
            and required
            == {line for neighbor, line in vertex_labels[_negate(mode)] if neighbor in support}
            for mode in support
        )
        if valid:
            hermitian_valid.append(support)
    maximal = tuple(
        support
        for support in hermitian_valid
        if not any(support < larger for larger in hermitian_valid)
    )
    assert len(hermitian_valid) == 378
    assert len(maximal) == 32
    assert Counter(map(len, maximal)) == {10: 24, 12: 8}

    rotations = _proper_cube_rotations()
    maximal_lookup = set(maximal)
    unseen = set(maximal)
    orbits: list[set[frozenset[Mode]]] = []
    while unseen:
        representative = next(iter(unseen))
        orbit = {
            frozenset(_rotate_mode(mode, rotation) for mode in representative)
            for rotation in rotations
        } & maximal_lookup
        orbits.append(orbit)
        unseen -= orbit
    assert sorted(
        (
            len(orbit),
            len(next(iter(orbit))),
            sum(_active_mode_class(mode) == "face" for mode in next(iter(orbit))),
            sum(_active_mode_class(mode) == "corner" for mode in next(iter(orbit))),
        )
        for orbit in orbits
    ) == [
        (1, 12, 12, 0),
        (3, 12, 4, 8),
        (4, 12, 6, 6),
        (12, 10, 6, 4),
        (12, 10, 8, 2),
    ]


def test_radicals_reduce_stretching_and_close_only_the_corner_free_stratum() -> None:
    variables, outer_signed, derivatives = _outer_system()
    stretching = _stretching_polynomial(variables)
    variable_index = {variable: index for index, variable in enumerate(variables)}
    wave_triads = {
        cast(tuple[Mode, Mode, Mode], tuple(sorted(variables[index][0] for index in monomial)))
        for monomial in stretching
    }
    assert len(stretching) == 184
    assert len(wave_triads) == 36

    labels = _type_122_labels(variables, outer_signed, derivatives)
    acf_triads = tuple(
        triad
        for triad in wave_triads
        if tuple(sorted(_active_mode_class(mode) for mode in triad)) == ("axis", "corner", "face")
    )
    tested_axis_polarizations = 0
    for triad in acf_triads:
        axis = next(mode for mode in triad if _active_mode_class(mode) == "axis")
        corner = next(mode for mode in triad if _active_mode_class(mode) == "corner")
        face = next(mode for mode in triad if _active_mode_class(mode) == "face")
        edge = cast(ModePair, tuple(sorted((corner, _negate(face)))))
        line_by_mode = dict(zip(edge, labels[edge], strict=True))
        for axis_polarization in range(POLARIZATIONS):
            coefficient = sum(
                (
                    stretching.get(
                        tuple(
                            sorted(
                                (
                                    variable_index[(axis, axis_polarization)],
                                    variable_index[(corner, corner_polarization)],
                                    variable_index[(face, face_polarization)],
                                )
                            )
                        ),
                        Fraction(0),
                    )
                    * line_by_mode[corner][corner_polarization]
                    * line_by_mode[_negate(face)][face_polarization]
                    for corner_polarization in range(POLARIZATIONS)
                    for face_polarization in range(POLARIZATIONS)
                ),
                start=Fraction(0),
            )
            assert coefficient == 0
            tested_axis_polarizations += 1
    assert len(acf_triads) == 24
    assert tested_axis_polarizations == 48

    axis_face_labels: dict[ModePair, tuple[Line, Line]] = {}
    for outer in (mode for mode in outer_signed if _mode_type(mode) == (0, 1, 2)):
        rows = derivatives[(outer, 0)], derivatives[(outer, 1)]
        pairs = _input_pairs(rows[0], variables) | _input_pairs(rows[1], variables)
        pair = next(
            candidate
            for candidate in pairs
            if {_active_mode_class(mode) for mode in candidate} == {"axis", "face"}
        )
        matrices = (
            _bilinear_matrix(rows, variables, pair, 0),
            _bilinear_matrix(rows, variables, pair, 1),
        )
        lines = _common_projective_lines(*matrices)
        normal = _cross(*pair)
        assert _dot(_coefficient_vector(pair[0], lines[0]), normal) == 0
        assert _dot(_coefficient_vector(pair[1], lines[1]), normal) == 0
        _radical_normal_form(*matrices, *lines)
        axis_face_labels[pair] = lines
    assert len(axis_face_labels) == 24

    aaf_triads = tuple(
        triad
        for triad in wave_triads
        if tuple(sorted(_active_mode_class(mode) for mode in triad)) == ("axis", "axis", "face")
    )
    for triad in aaf_triads:
        axes = tuple(mode for mode in triad if _active_mode_class(mode) == "axis")
        face = next(mode for mode in triad if _active_mode_class(mode) == "face")
        axis_lines: dict[Mode, Line] = {}
        face_lines: set[Line] = set()
        for axis in axes:
            edge = cast(ModePair, tuple(sorted((axis, _negate(face)))))
            line_by_mode = dict(zip(edge, axis_face_labels[edge], strict=True))
            axis_lines[axis] = line_by_mode[axis]
            face_lines.add(line_by_mode[_negate(face)])
        assert len(face_lines) == 1
        face_line = next(iter(face_lines))
        coefficient = sum(
            (
                stretching.get(
                    tuple(
                        sorted(
                            (
                                variable_index[(axes[0], first_polarization)],
                                variable_index[(axes[1], second_polarization)],
                                variable_index[(face, face_polarization)],
                            )
                        )
                    ),
                    Fraction(0),
                )
                * axis_lines[axes[0]][first_polarization]
                * axis_lines[axes[1]][second_polarization]
                * face_line[face_polarization]
                for first_polarization in range(POLARIZATIONS)
                for second_polarization in range(POLARIZATIONS)
                for face_polarization in range(POLARIZATIONS)
            ),
            start=Fraction(0),
        )
        assert coefficient == 0
    assert len(aaf_triads) == 12


def test_every_bandwidth_one_outer_system_stratum_has_zero_stretching() -> None:
    variables, outer_signed, derivatives = _outer_system()
    stretching = _stretching_polynomial(variables)
    records = _support_records(
        variables,
        _type_122_labels(variables, outer_signed, derivatives),
    )
    corner_free = tuple(
        record
        for record in records
        if not any(_active_mode_class(mode) == "corner" for mode in record[0])
    )
    corner_bearing = tuple(record for record in records if record not in corner_free)
    assert (len(records), len(corner_free), len(corner_bearing)) == (378, 64, 314)

    propagated = tuple(
        (record, _propagate_nonaxial_lines(record, variables, outer_signed, derivatives))
        for record in corner_bearing
    )
    reasons = Counter(
        reason
        for _, (status, reason, _) in propagated
        if status == "infeasible" and reason is not None
    )
    survivors = tuple(
        (record[0], lines)
        for record, (status, _, lines) in propagated
        if status == "survives"
    )
    assert reasons == {
        "two independent projective line constraints": 144,
        "nonzero scalar monomial": 103,
        "incompatible bilinear projective lines": 22,
    }
    assert len(survivors) == 45

    maximal_survivors = tuple(
        support
        for support, _ in survivors
        if not any(support < larger for larger, _ in survivors)
    )
    maximal_orbits = _rotation_orbits(maximal_survivors)
    maximal_descriptors = sorted(
        (
            len(orbit),
            len(next(iter(orbit))),
            sum(
                _active_mode_class(mode) == "face"
                for mode in next(iter(orbit))
            ),
            sum(
                _active_mode_class(mode) == "corner"
                for mode in next(iter(orbit))
            ),
        )
        for orbit in maximal_orbits
    )
    assert len(maximal_survivors) == 19
    assert maximal_descriptors == [(1, 8, 0, 8), (6, 6, 2, 4), (12, 4, 2, 2)]

    structural_zero = 0
    axis_closed: list[tuple[frozenset[Mode], tuple[tuple[Mode, int, Line | None], ...]]] = []
    for support, lines in survivors:
        restricted_stretching = _restrict_polynomial(
            stretching,
            variables,
            support,
            lines,
        )
        if not restricted_stretching:
            structural_zero += 1
            continue
        closed, certificate = _axis_rank_closes_stretching(
            support,
            lines,
            variables,
            outer_signed,
            derivatives,
            stretching,
        )
        assert closed
        axis_closed.append((support, certificate))
    assert structural_zero == 15
    assert len(axis_closed) == 30

    axis_orbits = _rotation_orbits(tuple(support for support, _ in axis_closed))
    axis_descriptors = sorted(
        (
            len(orbit),
            len(next(iter(orbit))),
            sum(
                _active_mode_class(mode) == "face"
                for mode in next(iter(orbit))
            ),
            sum(
                _active_mode_class(mode) == "corner"
                for mode in next(iter(orbit))
            ),
            tuple(
                sorted(
                    rank
                    for candidate, certificate in axis_closed
                    if candidate == next(iter(orbit))
                    for _, rank, _ in certificate
                )
            ),
        )
        for orbit in axis_orbits
    )
    assert axis_descriptors == [
        (6, 6, 2, 4, (1, 1, 2, 2, 2, 2)),
        (12, 4, 2, 2, (1, 1, 2, 2, 2, 2)),
        (12, 4, 2, 2, (2, 2, 2, 2, 2, 2)),
    ]

    summary = {
        "support_counts": (378, 64, 314),
        "infeasibility_reasons": sorted(reasons.items()),
        "survivor_counts": (45, 19, structural_zero, len(axis_closed)),
        "maximal_orbits": maximal_descriptors,
        "axis_orbits": axis_descriptors,
    }
    digest = hashlib.sha256(
        json.dumps(summary, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    assert digest == "e4d04472751081c415890f23f5e9a9dcdc89d1acf8989445a71a7a5bc3f74167"


def test_nonaxial_propagation_excludes_mixed_axis_rows_without_specializing_them() -> None:
    variables, outer_signed, derivatives = _outer_system()
    records = _support_records(
        variables,
        _type_122_labels(variables, outer_signed, derivatives),
    )
    support = frozenset(
        {
            (-1, 1, 0),
            (-1, 1, 1),
            (0, -1, 1),
            (0, 1, -1),
            (1, -1, -1),
            (1, -1, 0),
        }
    )
    lines = next(lines for candidate, lines in records if candidate == support)
    mixed_row = _restrict_polynomial(
        derivatives[((1, -2, 0), 0)],
        variables,
        support,
        lines,
    )
    assert mixed_row == {
        (((-1, 1, 0), -1), ((0, 1, 0), 1)): 6,
        (((-1, 1, 1), -1), ((0, 1, -1), 0)): 8,
        (((-1, 1, 1), -1), ((0, 1, -1), 1)): 40,
    }
    assert _contains_axis_coordinate(mixed_row)
    axis_free_equations = _restricted_outer_equations(
        variables,
        outer_signed,
        derivatives,
        support,
        lines,
        require_axis_free=True,
    )
    assert _primitive_coordinate_polynomial(mixed_row) not in axis_free_equations


def test_four_dense_corner_orbits_have_explicit_outer_contradictions() -> None:
    variables, outer_signed, derivatives = _outer_system()
    records = _support_records(
        variables,
        _type_122_labels(variables, outer_signed, derivatives),
    )
    dense_supports = (
        (
            frozenset(
                {
                    (-1, -1, -1),
                    (-1, -1, 0),
                    (-1, -1, 1),
                    (-1, 1, -1),
                    (-1, 1, 0),
                    (-1, 1, 1),
                    (1, -1, -1),
                    (1, -1, 0),
                    (1, -1, 1),
                    (1, 1, -1),
                    (1, 1, 0),
                    (1, 1, 1),
                }
            ),
            3,
        ),
        (
            frozenset(
                {
                    (-1, -1, -1),
                    (-1, -1, 0),
                    (-1, 0, 1),
                    (-1, 1, -1),
                    (-1, 1, 0),
                    (1, -1, 0),
                    (1, -1, 1),
                    (1, 0, -1),
                    (1, 1, 0),
                    (1, 1, 1),
                }
            ),
            12,
        ),
        (
            frozenset(
                {
                    (-1, -1, -1),
                    (-1, -1, 0),
                    (-1, 0, 1),
                    (-1, 1, -1),
                    (-1, 1, 1),
                    (0, -1, 1),
                    (0, 1, -1),
                    (1, -1, -1),
                    (1, -1, 1),
                    (1, 0, -1),
                    (1, 1, 0),
                    (1, 1, 1),
                }
            ),
            4,
        ),
        (
            frozenset(
                {
                    (-1, -1, -1),
                    (-1, -1, 0),
                    (-1, 0, 1),
                    (-1, 1, 0),
                    (0, -1, 1),
                    (0, 1, -1),
                    (1, -1, 0),
                    (1, 0, -1),
                    (1, 1, 0),
                    (1, 1, 1),
                }
            ),
            12,
        ),
    )
    records_by_support = {support: (support, lines) for support, lines in records}
    for support, orbit_size in dense_supports:
        record = records_by_support[support]
        status, _, _ = _propagate_nonaxial_lines(
            record,
            variables,
            outer_signed,
            derivatives,
        )
        assert status == "infeasible"
        assert len(
            {
                frozenset(_rotate_mode(mode, rotation) for mode in support)
                for rotation in _proper_cube_rotations()
            }
        ) == orbit_size

    first_rows = tuple(
        _restrict_polynomial(
            derivatives[character],
            variables,
            dense_supports[index][0],
            records_by_support[dense_supports[index][0]][1],
        )
        for index, character in enumerate(
            (((0, 2, -2), 0), ((0, 2, -1), 0), ((0, 0, 2), 0))
        )
    )
    assert tuple(next(iter(row.values())) for row in first_rows) == (480, 16, 24)
    assert all(len(row) == 1 for row in first_rows)

    last_support = dense_supports[-1][0]
    last_lines = records_by_support[last_support][1]
    last_rows = tuple(
        _strip_common_line_scalars(
            _restrict_polynomial(
                derivatives[((0, 1, 2), polarization)],
                variables,
                last_support,
                last_lines,
            )
        )
        for polarization in range(POLARIZATIONS)
    )
    parsed_rows = tuple(_linear_row(row) for row in last_rows)
    assert parsed_rows == (
        ((1, 0, -1), (11, -26)),
        ((1, 0, -1), (1, -4)),
    )
    assert 11 * (-4) - (-26) == -18


def test_proof_states_the_global_bandwidth_one_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())

    assert "98 signed outer characters" in proof
    assert "real radical" in proof
    assert "378 Hermitian support strata" in proof
    assert "32 inclusion-maximal templates" in proof
    assert "five proper-cube rotation orbits" in proof
    assert "q_outer=0 implies S=0 for every bandwidth-one field" in proof
    assert "378=64+314" in proof
    assert "144+103+22=269" in proof
    assert "15+30=45" in proof
    assert "never sets an axial coefficient to zero inside a mixed row" in proof
    assert "outer necessary system only" in proof
    assert "does not prove a finite-support no-go theorem" in proof
    assert "does not prove regularity or blowup" in proof
    assert "does not solve the Clay Millennium problem" in proof
