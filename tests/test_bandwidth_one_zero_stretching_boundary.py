from __future__ import annotations

import hashlib
from collections import defaultdict
from collections.abc import Iterable
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Literal

type Mode = tuple[int, int, int]
type Gaussian = tuple[int, int]
type GaussianVector = tuple[Gaussian, Gaussian, Gaussian]
type Exact = tuple[Fraction, Fraction, Fraction, Fraction]
type SparseMatrix = dict[tuple[int, int], Fraction]
type Monomial = tuple[int, ...]
type Polynomial = dict[Monomial, Exact]

ZERO: Exact = (Fraction(0), Fraction(0), Fraction(0), Fraction(0))
ONE: Exact = (Fraction(1), Fraction(0), Fraction(0), Fraction(0))
ROOT_TWO: Exact = (Fraction(0), Fraction(1), Fraction(0), Fraction(0))
ROOT_THREE: Exact = (Fraction(0), Fraction(0), Fraction(1), Fraction(0))
ROOT_SIX: Exact = (Fraction(0), Fraction(0), Fraction(0), Fraction(1))


def rational(value: int | Fraction) -> Exact:
    return Fraction(value), Fraction(0), Fraction(0), Fraction(0)


def exact_add(left: Exact, right: Exact) -> Exact:
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
        left[3] + right[3],
    )


def exact_negate(value: Exact) -> Exact:
    return -value[0], -value[1], -value[2], -value[3]


def exact_scale(value: Exact, scalar: int | Fraction) -> Exact:
    factor = Fraction(scalar)
    return tuple(factor * item for item in value)  # type: ignore[return-value]


def exact_multiply(left: Exact, right: Exact) -> Exact:
    output = [Fraction(0)] * 4
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            common = left_index & right_index
            factor = (2 if common & 1 else 1) * (3 if common & 2 else 1)
            output[left_index ^ right_index] += factor * left_value * right_value
    return tuple(output)  # type: ignore[return-value]


def exact_conjugate(value: Exact, root: int) -> Exact:
    return tuple(item * (-1 if index & root else 1) for index, item in enumerate(value))  # type: ignore[return-value]


def exact_inverse(value: Exact) -> Exact:
    numerator = exact_multiply(exact_conjugate(value, 1), exact_conjugate(value, 2))
    numerator = exact_multiply(numerator, exact_conjugate(exact_conjugate(value, 1), 2))
    denominator = exact_multiply(value, numerator)
    assert denominator[1:] == (Fraction(0), Fraction(0), Fraction(0))
    return exact_scale(numerator, 1 / denominator[0])


def gaussian_add(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def gaussian_multiply(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def gaussian_conjugate(value: Gaussian) -> Gaussian:
    return value[0], -value[1]


def vector_cross(left: GaussianVector, right: GaussianVector) -> GaussianVector:
    def subtract(first: Gaussian, second: Gaussian) -> Gaussian:
        return gaussian_add(first, (-second[0], -second[1]))

    return (
        subtract(gaussian_multiply(left[1], right[2]), gaussian_multiply(left[2], right[1])),
        subtract(gaussian_multiply(left[2], right[0]), gaussian_multiply(left[0], right[2])),
        subtract(gaussian_multiply(left[0], right[1]), gaussian_multiply(left[1], right[0])),
    )


def vector_inner(left: GaussianVector, right: GaussianVector) -> Gaussian:
    value = (0, 0)
    for left_item, right_item in zip(left, right, strict=True):
        value = gaussian_add(value, gaussian_multiply(gaussian_conjugate(left_item), right_item))
    return value


def integer_vector(value: Mode, *, imaginary: bool = False) -> GaussianVector:
    return tuple((0, item) if imaginary else (item, 0) for item in value)  # type: ignore[return-value]


def mode_cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def curl(mode: Mode, velocity: GaussianVector) -> GaussianVector:
    return tuple(
        gaussian_multiply((0, 1), item) for item in vector_cross(integer_vector(mode), velocity)
    )  # type: ignore[return-value]


def canonical(mode: Mode) -> bool:
    return next(component for component in mode if component) > 0


def representatives(bandwidth: int) -> tuple[Mode, ...]:
    return tuple(
        (x, y, z)
        for x in range(-bandwidth, bandwidth + 1)
        for y in range(-bandwidth, bandwidth + 1)
        for z in range(-bandwidth, bandwidth + 1)
        if (x, y, z) != (0, 0, 0) and canonical((x, y, z))
    )


def transverse(mode: Mode) -> tuple[Mode, Mode]:
    reference_index = min(range(3), key=lambda index: abs(mode[index]))
    reference: Mode = tuple(1 if index == reference_index else 0 for index in range(3))  # type: ignore[assignment]
    first = mode_cross(reference, mode)
    return first, mode_cross(mode, first)


def mode_negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def mode_subtract(left: Mode, right: Mode) -> Mode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


type Record = tuple[int, Mode, GaussianVector, GaussianVector]


def signed_records(modes: tuple[Mode, ...]) -> tuple[Record, ...]:
    records: list[Record] = []
    for mode_index, mode in enumerate(modes):
        first, second = transverse(mode)
        for component in range(4):
            vector = first if component < 2 else second
            velocity = integer_vector(vector, imaginary=bool(component % 2))
            coordinate = 4 * mode_index + component
            records.append((coordinate, mode, velocity, curl(mode, velocity)))
            negative_velocity: GaussianVector = tuple(gaussian_conjugate(item) for item in velocity)  # type: ignore[assignment]
            negative_mode = mode_negate(mode)
            records.append(
                (
                    coordinate,
                    negative_mode,
                    negative_velocity,
                    curl(negative_mode, negative_velocity),
                )
            )
    return tuple(records)


def trilinear(first: Record, second: Record, third: Record) -> int:
    nonlinear = vector_cross(second[2], third[3])
    value = vector_inner(first[3], curl(first[1], nonlinear))
    return value[0]


ACTIVE_MODES = representatives(1)
COMPLETE_MODES = representatives(2)
OUTER_MODES = tuple(mode for mode in COMPLETE_MODES if mode not in frozenset(ACTIVE_MODES))
ACTIVE_RECORDS = signed_records(ACTIVE_MODES)
COMPLETE_RECORDS = signed_records(COMPLETE_MODES)


def build_tensor() -> tuple[SparseMatrix, ...]:
    by_mode: dict[Mode, list[Record]] = defaultdict(list)
    for record in ACTIVE_RECORDS:
        by_mode[record[1]].append(record)
    raw: list[defaultdict[tuple[int, int], Fraction]] = [defaultdict(Fraction) for _ in range(248)]
    for variation in COMPLETE_RECORDS:
        matrix = raw[variation[0]]
        for second in ACTIVE_RECORDS:
            for third in by_mode.get(mode_subtract(variation[1], second[1]), ()):
                matrix[(second[0], third[0])] += trilinear(variation, second, third)
        for first in ACTIVE_RECORDS:
            for third in by_mode.get(mode_subtract(first[1], variation[1]), ()):
                matrix[(first[0], third[0])] += trilinear(first, variation, third)
                matrix[(first[0], third[0])] += trilinear(first, third, variation)
    output: list[SparseMatrix] = []
    for matrix in raw:
        symmetric: SparseMatrix = {}
        keys = frozenset((*matrix.keys(), *((right, left) for left, right in matrix)))
        for left, right in keys:
            value = (matrix[(left, right)] + matrix[(right, left)]) / 2
            if value:
                symmetric[(left, right)] = value
        output.append(symmetric)
    return tuple(output)


TENSOR = build_tensor()
COMPLETE_INDEX = {mode: index for index, mode in enumerate(COMPLETE_MODES)}
ACTIVE_ROWS = tuple(
    4 * COMPLETE_INDEX[mode] + component for mode in ACTIVE_MODES for component in range(4)
)
OUTER_ROWS = tuple(
    4 * COMPLETE_INDEX[mode] + component for mode in OUTER_MODES for component in range(4)
)


def bilinear(matrix: SparseMatrix, left: tuple[Exact, ...], right: tuple[Exact, ...]) -> Exact:
    value = ZERO
    for (left_index, right_index), coefficient in matrix.items():
        product_value = exact_multiply(left[left_index], right[right_index])
        value = exact_add(value, exact_scale(product_value, coefficient))
    return value


def q_values(rows: tuple[int, ...], values: tuple[Exact, ...]) -> tuple[Exact, ...]:
    return tuple(bilinear(TENSOR[row], values, values) for row in rows)


def q_bilinear(
    rows: tuple[int, ...], left: tuple[Exact, ...], right: tuple[Exact, ...]
) -> tuple[Exact, ...]:
    return tuple(bilinear(TENSOR[row], left, right) for row in rows)


def stretching(values: tuple[Exact, ...]) -> Exact:
    derivatives = q_values(ACTIVE_ROWS, values)
    value = ZERO
    for coordinate, derivative in zip(values, derivatives, strict=True):
        value = exact_add(value, exact_multiply(coordinate, derivative))
    return exact_scale(value, Fraction(1, 3))


def six_trilinear(
    left: tuple[Exact, ...], middle: tuple[Exact, ...], right: tuple[Exact, ...]
) -> Exact:
    value = ZERO
    permutations = (
        (left, middle, right),
        (left, right, middle),
        (middle, left, right),
        (middle, right, left),
        (right, left, middle),
        (right, middle, left),
    )
    for first, second, third in permutations:
        for coordinate, row in enumerate(ACTIVE_ROWS):
            value = exact_add(
                value,
                exact_multiply(first[coordinate], bilinear(TENSOR[row], second, third)),
            )
    return exact_scale(value, Fraction(1, 3))


def unit(index: int) -> tuple[Exact, ...]:
    return tuple(ONE if coordinate == index else ZERO for coordinate in range(52))


def field_inner(left: tuple[Exact, ...], right: tuple[Exact, ...]) -> Exact:
    value = ZERO
    for index, (left_value, right_value) in enumerate(zip(left, right, strict=True)):
        basis = transverse(ACTIVE_MODES[index // 4])[(index % 4) // 2]
        weight = sum(item * item for item in basis)
        value = exact_add(value, exact_scale(exact_multiply(left_value, right_value), weight))
    return value


def matrix_rank(matrix: list[list[Exact]]) -> int:
    work = [row[:] for row in matrix]
    pivot_row = 0
    for column in range(len(work[0])):
        pivot = next(
            (row for row in range(pivot_row, len(work)) if work[row][column] != ZERO),
            None,
        )
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        inverse = exact_inverse(work[pivot_row][column])
        work[pivot_row] = [exact_multiply(value, inverse) for value in work[pivot_row]]
        for row in range(len(work)):
            if row != pivot_row and work[row][column] != ZERO:
                factor = work[row][column]
                work[row] = [
                    exact_add(left, exact_negate(exact_multiply(factor, right)))
                    for left, right in zip(work[row], work[pivot_row], strict=True)
                ]
        pivot_row += 1
    return pivot_row


def solve_linear(matrix: list[list[Exact]], right: list[Exact]) -> list[Exact]:
    work = [[*row, value] for row, value in zip(matrix, right, strict=True)]
    columns = len(matrix[0])
    pivot_columns: list[int] = []
    pivot_row = 0
    for column in range(columns):
        pivot = next(
            (row for row in range(pivot_row, len(work)) if work[row][column] != ZERO),
            None,
        )
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        inverse = exact_inverse(work[pivot_row][column])
        work[pivot_row] = [exact_multiply(value, inverse) for value in work[pivot_row]]
        for row in range(len(work)):
            if row != pivot_row and work[row][column] != ZERO:
                factor = work[row][column]
                work[row] = [
                    exact_add(left, exact_negate(exact_multiply(factor, pivot_value)))
                    for left, pivot_value in zip(work[row], work[pivot_row], strict=True)
                ]
        pivot_columns.append(column)
        pivot_row += 1
    for row in range(pivot_row, len(work)):
        assert all(value == ZERO for value in work[row][:-1]) and work[row][-1] == ZERO
    solution = [ZERO] * columns
    for row, column in enumerate(pivot_columns):
        solution[column] = work[row][-1]
    return solution


def base_field() -> tuple[Exact, ...]:
    values = [ZERO] * 52
    k_index = ACTIVE_MODES.index((0, 1, 1))
    l_index = ACTIVE_MODES.index((1, 0, 0))
    values[4 * k_index + 2] = exact_scale(ROOT_THREE, Fraction(1, 4))
    values[4 * l_index] = exact_scale(ROOT_TWO, Fraction(-1, 4))
    values[4 * l_index + 2] = exact_scale(ROOT_TWO, Fraction(1, 4))
    return tuple(values)


KERNEL = tuple(
    4 * ACTIVE_MODES.index(mode) + component
    for mode, components in (
        ((0, 1, -1), (2, 3)),
        ((0, 1, 1), (0, 1, 2, 3)),
        ((1, -1, -1), (2, 3)),
        ((1, 0, 0), (0, 1, 2, 3)),
        ((1, 1, 1), (2, 3)),
    )
    for component in components
)
NONKERNEL = tuple(index for index in range(52) if index not in frozenset(KERNEL))
P = base_field()
B_COLUMNS = tuple(
    tuple(exact_scale(value, 2) for value in q_bilinear(OUTER_ROWS, P, unit(index)))
    for index in range(52)
)
B_REDUCED = [[B_COLUMNS[column][row] for column in NONKERNEL] for row in range(196)]


def test_exact_normalized_base_and_first_variations_vanish() -> None:
    assert len(ACTIVE_MODES) == 13
    assert len(OUTER_MODES) == 49
    assert sum(len(matrix) for matrix in TENSOR) == 6432
    assert field_inner(P, P) == ONE
    assert stretching(P) == ZERO
    assert q_values(tuple(range(248)), P) == (ZERO,) * 248


def test_outer_linearization_has_the_complete_fourteen_dimensional_kernel() -> None:
    assert len(KERNEL) == 14
    assert all(B_COLUMNS[index] == (ZERO,) * 196 for index in KERNEL)
    assert matrix_rank(B_REDUCED) == 38
    assert all(
        six_trilinear(P, unit(left), unit(right)) == ZERO for left in KERNEL for right in KERNEL
    )


K_MODE = ACTIVE_MODES.index((0, 1, 1))
L_MODE = ACTIVE_MODES.index((1, 0, 0))
DEPENDENT = 4 * K_MODE + 2
INDEPENDENT = tuple(index for index in KERNEL if index != DEPENDENT)
VARIABLE_INDEX = {coordinate: index for index, coordinate in enumerate(INDEPENDENT)}
MONOMIALS = tuple((left, right) for left in range(13) for right in range(left, 13))


def polynomial_add(left: Polynomial, right: Polynomial) -> Polynomial:
    output = dict(left)
    for monomial, coefficient in right.items():
        combined = exact_add(output.get(monomial, ZERO), coefficient)
        if combined == ZERO:
            output.pop(monomial, None)
        else:
            output[monomial] = combined
    return output


def polynomial_scale(value: Polynomial, scalar: Exact) -> Polynomial:
    return {
        monomial: exact_multiply(coefficient, scalar)
        for monomial, coefficient in value.items()
        if exact_multiply(coefficient, scalar) != ZERO
    }


def polynomial_subtract_multiple(left: Polynomial, factor: Exact, right: Polynomial) -> Polynomial:
    return polynomial_add(left, polynomial_scale(right, exact_negate(factor)))


def polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    output: Polynomial = {}
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial = tuple(sorted((*left_monomial, *right_monomial)))
            coefficient = exact_multiply(left_coefficient, right_coefficient)
            output = polynomial_add(output, {monomial: coefficient})
    return output


def coordinate_linear_forms() -> tuple[Polynomial, ...]:
    forms: list[Polynomial] = [{} for _ in range(52)]
    for coordinate, variable in VARIABLE_INDEX.items():
        forms[coordinate] = {(variable,): ONE}
    factor = exact_scale(ROOT_SIX, Fraction(1, 12))
    forms[DEPENDENT] = {
        (VARIABLE_INDEX[4 * L_MODE],): factor,
        (VARIABLE_INDEX[4 * L_MODE + 2],): exact_negate(factor),
    }
    return tuple(forms)


LINEAR_FORMS = coordinate_linear_forms()


def q_polynomials() -> list[Polynomial]:
    result: list[Polynomial] = []
    for row in OUTER_ROWS:
        polynomial: Polynomial = {}
        for (left, right), coefficient in TENSOR[row].items():
            if not LINEAR_FORMS[left] or not LINEAR_FORMS[right]:
                continue
            term = polynomial_scale(
                polynomial_multiply(LINEAR_FORMS[left], LINEAR_FORMS[right]),
                rational(coefficient),
            )
            polynomial = polynomial_add(polynomial, term)
        result.append(polynomial)
    return result


def eliminate_corrections(
    matrix: list[list[Exact]], rhs: list[Polynomial]
) -> tuple[list[Polynomial], list[Polynomial]]:
    work = [row[:] for row in matrix]
    polynomials = [dict(value) for value in rhs]
    pivot_row = 0
    for column in range(38):
        pivot = next(row for row in range(pivot_row, 196) if work[row][column] != ZERO)
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        polynomials[pivot_row], polynomials[pivot] = polynomials[pivot], polynomials[pivot_row]
        inverse = exact_inverse(work[pivot_row][column])
        work[pivot_row] = [exact_multiply(value, inverse) for value in work[pivot_row]]
        polynomials[pivot_row] = polynomial_scale(polynomials[pivot_row], inverse)
        for row in range(196):
            if row == pivot_row or work[row][column] == ZERO:
                continue
            factor = work[row][column]
            work[row] = [
                exact_add(left, exact_negate(exact_multiply(factor, right)))
                for left, right in zip(work[row], work[pivot_row], strict=True)
            ]
            polynomials[row] = polynomial_subtract_multiple(
                polynomials[row], factor, polynomials[pivot_row]
            )
        pivot_row += 1
    assert pivot_row == 38
    assert all(all(value == ZERO for value in work[row]) for row in range(38, 196))
    solution = [polynomial_scale(value, rational(-1)) for value in polynomials[:38]]
    residuals = [polynomial_scale(value, rational(-1)) for value in polynomials[38:] if value]
    return solution, residuals


def independent_generators(polynomials: list[Polynomial]) -> list[Polynomial]:
    work = [dict(value) for value in polynomials]
    pivot_row = 0
    for monomial in MONOMIALS:
        pivot = next(
            (row for row in range(pivot_row, len(work)) if work[row].get(monomial, ZERO) != ZERO),
            None,
        )
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        inverse = exact_inverse(work[pivot_row][monomial])
        work[pivot_row] = polynomial_scale(work[pivot_row], inverse)
        for row in range(len(work)):
            if row == pivot_row:
                continue
            factor = work[row].get(monomial, ZERO)
            if factor != ZERO:
                work[row] = polynomial_subtract_multiple(work[row], factor, work[pivot_row])
        pivot_row += 1
    assert all(not value for value in work[pivot_row:])
    return work[:pivot_row]


def polynomial(*terms: tuple[Exact, tuple[int, ...]]) -> Polynomial:
    return {tuple(sorted(monomial)): coefficient for coefficient, monomial in terms}


def expected_generators() -> list[Polynomial]:
    generators = [
        polynomial((ONE, (left, right))) for left in (0, 1) for right in (2, 5, 6, 11, 12)
    ]
    factor = exact_scale(ROOT_SIX, Fraction(5, 14))
    generators.extend(
        (
            polynomial(
                (ONE, (2, 5)),
                (ONE, (3, 6)),
                (factor, (5, 7)),
                (factor, (5, 9)),
                (exact_negate(factor), (6, 8)),
                (exact_negate(factor), (6, 10)),
            ),
            polynomial(
                (ONE, (2, 6)),
                (rational(-1), (3, 5)),
                (factor, (5, 8)),
                (factor, (5, 10)),
                (factor, (6, 7)),
                (factor, (6, 9)),
            ),
            polynomial(
                (ONE, (2, 11)),
                (rational(-1), (3, 12)),
                (exact_negate(factor), (7, 11)),
                (factor, (8, 12)),
                (exact_negate(factor), (9, 11)),
                (factor, (10, 12)),
            ),
            polynomial(
                (ONE, (2, 12)),
                (ONE, (3, 11)),
                (exact_negate(factor), (7, 12)),
                (exact_negate(factor), (8, 11)),
                (exact_negate(factor), (9, 12)),
                (exact_negate(factor), (10, 11)),
            ),
        )
    )
    return generators


J_SOLUTION, COMPATIBILITY_ROWS = eliminate_corrections(B_REDUCED, q_polynomials())
GENERATORS = independent_generators(COMPATIBILITY_ROWS)


def test_second_order_compatibility_has_fourteen_minimal_exact_generators() -> None:
    assert len(INDEPENDENT) == 13
    assert len(COMPATIBILITY_ROWS) == 26
    assert len(GENERATORS) == 14
    assert GENERATORS == expected_generators()
    assert all(len(monomial) == 2 for generator in GENERATORS for monomial in generator)


def branch_substitution(branch: str) -> tuple[Polynomial, ...]:
    dimensions = {"L": 8, "C00": 7, "C01": 7, "C10": 7, "C11": 8}
    forms: list[Polynomial] = [{} for _ in range(13)]

    def assign(variable: int, parameter: int, coefficient: Exact = ONE) -> None:
        forms[variable][(parameter,)] = coefficient

    if branch == "L":
        for parameter, variable in enumerate((0, 1, 3, 4, 7, 8, 9, 10)):
            assign(variable, parameter)
    elif branch == "C00":
        for parameter, variable in enumerate((2, 3, 4, 7, 8, 9, 10)):
            assign(variable, parameter)
    elif branch == "C01":
        for parameter, variable in enumerate((4, 7, 8, 9, 10, 11, 12)):
            assign(variable, parameter)
        factor = exact_scale(ROOT_SIX, Fraction(5, 14))
        forms[2] = {(1,): factor, (3,): factor}
        forms[3] = {(2,): factor, (4,): factor}
    elif branch == "C10":
        for parameter, variable in enumerate((4, 5, 6, 7, 8, 9, 10)):
            assign(variable, parameter)
        factor = exact_scale(ROOT_SIX, Fraction(5, 14))
        forms[2] = {(3,): exact_negate(factor), (5,): exact_negate(factor)}
        forms[3] = {(4,): factor, (6,): factor}
    elif branch == "C11":
        for parameter, variable in enumerate((4, 5, 6, 7, 8, 10, 11, 12)):
            assign(variable, parameter)
        forms[9] = {(3,): rational(-1)}
        factor = exact_scale(ROOT_SIX, Fraction(5, 14))
        forms[3] = {(4,): factor, (5,): factor}
    else:
        raise ValueError(branch)
    parameter_count = max((item[0] for form in forms for item in form), default=-1) + 1
    assert parameter_count == dimensions[branch]
    return tuple(forms)


def polynomial_substitute(value: Polynomial, forms: tuple[Polynomial, ...]) -> Polynomial:
    output: Polynomial = {}
    for monomial, coefficient in value.items():
        term: Polynomial = {(): coefficient}
        for variable in monomial:
            term = polynomial_multiply(term, forms[variable])
        output = polynomial_add(output, term)
    return output


def test_exact_real_tangent_cone_is_the_five_noncontained_linear_branches() -> None:
    branches = ("L", "C00", "C01", "C10", "C11")
    assert {
        branch: max(
            (item[0] for form in branch_substitution(branch) for item in form),
            default=-1,
        )
        + 1
        for branch in branches
    } == {"L": 8, "C00": 7, "C01": 7, "C10": 7, "C11": 8}
    assert all(
        not polynomial_substitute(generator, branch_substitution(branch))
        for branch in branches
        for generator in GENERATORS
    )

    factor = exact_scale(ROOT_SIX, Fraction(5, 14))
    canonical_products = (
        polynomial(
            (ONE, (2, 5)),
            (ONE, (3, 6)),
            (factor, (5, 7)),
            (factor, (5, 9)),
            (exact_negate(factor), (6, 8)),
            (exact_negate(factor), (6, 10)),
        ),
        polynomial(
            (ONE, (2, 6)),
            (rational(-1), (3, 5)),
            (factor, (5, 8)),
            (factor, (5, 10)),
            (factor, (6, 7)),
            (factor, (6, 9)),
        ),
        polynomial(
            (ONE, (2, 11)),
            (rational(-1), (3, 12)),
            (exact_negate(factor), (7, 11)),
            (factor, (8, 12)),
            (exact_negate(factor), (9, 11)),
            (factor, (10, 12)),
        ),
        polynomial(
            (ONE, (2, 12)),
            (ONE, (3, 11)),
            (exact_negate(factor), (7, 12)),
            (exact_negate(factor), (8, 11)),
            (exact_negate(factor), (9, 12)),
            (exact_negate(factor), (10, 11)),
        ),
    )
    assert GENERATORS[10:] == list(canonical_products)


def q_polynomial(row: int, values: tuple[Polynomial, ...]) -> Polynomial:
    output: Polynomial = {}
    for (left, right), coefficient in TENSOR[row].items():
        term = polynomial_scale(
            polynomial_multiply(values[left], values[right]), rational(coefficient)
        )
        output = polynomial_add(output, term)
    return output


def cubic_functional() -> Polynomial:
    h = LINEAR_FORMS
    j: list[Polynomial] = [{} for _ in range(52)]
    for coordinate, value in zip(NONKERNEL, J_SOLUTION, strict=True):
        j[coordinate] = value

    active_q = [q_polynomial(row, h) for row in ACTIVE_ROWS]
    cubic: Polynomial = {}
    for coordinate in range(52):
        cubic = polynomial_add(cubic, polynomial_multiply(h[coordinate], active_q[coordinate]))
    cubic = polynomial_scale(cubic, rational(Fraction(1, 3)))

    hessian_term: Polynomial = {}
    for output_coordinate, row in enumerate(ACTIVE_ROWS):
        if not j[output_coordinate]:
            continue
        linearized: Polynomial = {}
        for (left, right), coefficient in TENSOR[row].items():
            if P[right] == ZERO:
                continue
            scaled = exact_scale(exact_multiply(P[right], rational(coefficient)), 2)
            linearized = polynomial_add(linearized, polynomial_scale(h[left], scaled))
        hessian_term = polynomial_add(
            hessian_term,
            polynomial_multiply(j[output_coordinate], linearized),
        )
    return polynomial_add(cubic, hessian_term)


def parameter(variable: int) -> Polynomial:
    return {(variable,): ONE}


def expected_branch_cubic(branch: str) -> Polynomial:
    coefficient = exact_scale(ROOT_SIX, Fraction(10, 21))
    if branch in {"L", "C00"}:
        return {}
    if branch == "C01":
        real_l = polynomial_add(parameter(1), parameter(3))
        imag_l = polynomial_add(parameter(2), parameter(4))
        real_m = parameter(5)
        imag_m = parameter(6)
        first = polynomial_add(
            polynomial_scale(polynomial_multiply(real_l, real_l), rational(5)),
            polynomial_scale(polynomial_multiply(imag_l, imag_l), rational(-1)),
        )
        second = polynomial_scale(polynomial_multiply(real_l, imag_l), rational(-6))
        expression = polynomial_add(
            polynomial_multiply(first, imag_m), polynomial_multiply(second, real_m)
        )
        return polynomial_scale(expression, coefficient)
    if branch == "C10":
        real_r = parameter(1)
        imag_r = parameter(2)
        real_l = polynomial_add(parameter(3), parameter(5))
        imag_l = polynomial_add(parameter(4), parameter(6))
        first = polynomial_scale(polynomial_multiply(real_l, imag_l), rational(6))
        second = polynomial_add(
            polynomial_multiply(imag_l, imag_l),
            polynomial_scale(polynomial_multiply(real_l, real_l), rational(-5)),
        )
        expression = polynomial_add(
            polynomial_multiply(first, real_r), polynomial_multiply(second, imag_r)
        )
        return polynomial_scale(expression, coefficient)
    if branch == "C11":
        imag_r = parameter(2)
        imag_l = polynomial_add(parameter(4), parameter(5))
        imag_m = parameter(7)
        expression = polynomial_multiply(
            polynomial_multiply(imag_l, imag_l),
            polynomial_add(imag_r, polynomial_scale(imag_m, rational(-1))),
        )
        return polynomial_scale(expression, coefficient)
    raise ValueError(branch)


CUBIC = cubic_functional()


def test_cubic_functional_and_its_zero_loci_factor_exactly_on_every_cone() -> None:
    assert len(CUBIC) == 22
    for branch in ("L", "C00", "C01", "C10", "C11"):
        restricted = polynomial_substitute(CUBIC, branch_substitution(branch))
        assert restricted == expected_branch_cubic(branch)


KERNEL_UNITS = tuple(unit(index) for index in KERNEL)
OUTER_WEIGHTS = tuple(
    Fraction(
        1,
        2
        * sum(item * item for item in mode)
        * sum(item * item for item in transverse(mode)[component // 2]),
    )
    for mode in OUTER_MODES
    for component in range(4)
)


def branch_witness(branch: str) -> tuple[Exact, ...]:
    h = [ZERO] * 52
    k = ACTIVE_MODES.index((0, 1, 1))
    axis = ACTIVE_MODES.index((1, 0, 0))
    minus = ACTIVE_MODES.index((1, -1, -1))
    plus = ACTIVE_MODES.index((1, 1, 1))
    factor = exact_scale(ROOT_SIX, Fraction(5, 7))
    if branch == "C01":
        h[4 * k] = factor
        h[4 * axis] = ONE
        h[4 * axis + 2] = ONE
        h[4 * plus + 3] = exact_scale(ROOT_SIX, Fraction(1, 6))
    elif branch == "C10":
        h[4 * k] = exact_negate(factor)
        h[4 * axis] = ONE
        h[4 * axis + 2] = ONE
        h[4 * minus + 3] = exact_scale(ROOT_SIX, Fraction(1, 6))
    elif branch == "C11":
        h[4 * k + 1] = factor
        h[4 * axis + 1] = ONE
        h[4 * axis + 3] = ONE
        h[4 * minus + 3] = exact_scale(ROOT_SIX, Fraction(1, 6))
    else:
        raise ValueError(branch)
    return tuple(h)


def fixed_fiber_kkt_value(h: tuple[Exact, ...]) -> tuple[Exact, Exact, int]:
    qh = q_values(OUTER_ROWS, h)
    nonkernel_values = solve_linear(B_REDUCED, [exact_negate(value) for value in qh])
    jpart = [ZERO] * 52
    for coordinate, value in zip(NONKERNEL, nonkernel_values, strict=True):
        jpart[coordinate] = value
    jpart_tuple = tuple(jpart)
    kh = field_inner(h, h)

    fixed_column = tuple(exact_scale(value, 2) for value in q_bilinear(OUTER_ROWS, h, jpart_tuple))
    kernel_columns = [
        tuple(exact_scale(value, 2) for value in q_bilinear(OUTER_ROWS, h, direction))
        for direction in KERNEL_UNITS
    ]
    columns = kernel_columns + [B_COLUMNS[index] for index in NONKERNEL] + [fixed_column]
    variable_count = len(columns)
    gram = [[ZERO for _ in range(variable_count)] for _ in range(variable_count)]
    for left in range(variable_count):
        for right in range(left, variable_count):
            value = ZERO
            for row, weight in enumerate(OUTER_WEIGHTS):
                product_value = exact_multiply(columns[left][row], columns[right][row])
                value = exact_add(value, exact_scale(product_value, weight))
            gram[left][right] = value
            gram[right][left] = value

    energy = [field_inner(P, direction) for direction in KERNEL_UNITS]
    energy.extend(ZERO for _ in NONKERNEL)
    energy.append(exact_add(field_inner(P, jpart_tuple), exact_scale(kh, Fraction(1, 2))))
    cubic = exact_add(stretching(h), six_trilinear(P, h, jpart_tuple))
    denominator = [six_trilinear(P, h, direction) for direction in KERNEL_UNITS]
    denominator.extend(ZERO for _ in NONKERNEL)
    denominator.append(cubic)
    assert all(value == ZERO for value in denominator[:-1])
    assert cubic != ZERO

    constraints = (energy, denominator)
    kkt = [
        [exact_scale(gram[row][column], 2) for column in range(variable_count)]
        + [constraints[0][row], constraints[1][row]]
        for row in range(variable_count)
    ]
    kkt.append([*constraints[0], ZERO, ZERO])
    kkt.append([*constraints[1], ZERO, ZERO])
    right_hand_side = [ZERO] * variable_count + [ZERO, ONE]
    solution = solve_linear(kkt, right_hand_side)
    assert all(
        sum_exact(
            exact_multiply(coefficient, value)
            for coefficient, value in zip(row, solution, strict=True)
        )
        == expected
        for row, expected in zip(kkt, right_hand_side, strict=True)
    )
    minimizer = solution[:variable_count]
    objective = sum_exact(
        exact_multiply(minimizer[left], exact_multiply(gram[left][right], minimizer[right]))
        for left in range(variable_count)
        for right in range(variable_count)
    )
    return kh, objective, variable_count + 2


def sum_exact(values: Iterable[Exact]) -> Exact:
    result = ZERO
    for value in values:
        result = exact_add(result, value)
    return result


def test_fixed_fiber_kkt_certificates_are_exact_and_not_projective_infima() -> None:
    expected = {
        "C01": rational(Fraction(197, 2025)),
        "C10": rational(Fraction(197, 2025)),
        "C11": rational(Fraction(197, 81)),
    }
    for branch, expected_value in expected.items():
        kh, objective, kkt_dimension = fixed_fiber_kkt_value(branch_witness(branch))
        assert kh == rational(Fraction(447, 49))
        assert objective == expected_value
        assert kkt_dimension == 55


def test_proof_records_the_first_unclosed_quartic_system() -> None:
    proof = Path(__file__).parents[1] / "proofs" / "bandwidth-one-zero-stretching-boundary.md"
    text = proof.read_text()
    assert "2 Q(h,j) + B r = 0" in text
    assert "q_4 = q(j) + 2 Q(h,r) + B s" in text
    assert "not global projective infima" in text


type PolynomialVector = tuple[Polynomial, ...]


def q_bilinear_polynomial(row: int, left: PolynomialVector, right: PolynomialVector) -> Polynomial:
    output: Polynomial = {}
    for (left_index, right_index), coefficient in TENSOR[row].items():
        term = polynomial_scale(
            polynomial_multiply(left[left_index], right[right_index]),
            rational(coefficient),
        )
        output = polynomial_add(output, term)
    return output


def q_polynomial_rows(
    rows: tuple[int, ...], left: PolynomialVector, right: PolynomialVector
) -> list[Polynomial]:
    return [q_bilinear_polynomial(row, left, right) for row in rows]


def polynomial_field_inner(left: PolynomialVector, right: PolynomialVector) -> Polynomial:
    output: Polynomial = {}
    for index, (left_value, right_value) in enumerate(zip(left, right, strict=True)):
        basis = transverse(ACTIVE_MODES[index // 4])[(index % 4) // 2]
        weight = sum(item * item for item in basis)
        output = polynomial_add(
            output,
            polynomial_scale(polynomial_multiply(left_value, right_value), rational(weight)),
        )
    return output


def polynomial_stretching(values: PolynomialVector) -> Polynomial:
    output: Polynomial = {}
    for coordinate, row in enumerate(ACTIVE_ROWS):
        output = polynomial_add(
            output,
            polynomial_multiply(values[coordinate], q_bilinear_polynomial(row, values, values)),
        )
    return polynomial_scale(output, rational(Fraction(1, 3)))


def polynomial_six(
    left: PolynomialVector,
    middle: PolynomialVector,
    right: PolynomialVector,
) -> Polynomial:
    output: Polynomial = {}
    permutations = (
        (left, middle, right),
        (left, right, middle),
        (middle, left, right),
        (middle, right, left),
        (right, left, middle),
        (right, middle, left),
    )
    for first, second, third in permutations:
        for coordinate, row in enumerate(ACTIVE_ROWS):
            output = polynomial_add(
                output,
                polynomial_multiply(first[coordinate], q_bilinear_polynomial(row, second, third)),
            )
    return polynomial_scale(output, rational(Fraction(1, 3)))


def constant_polynomial_vector(values: tuple[Exact, ...]) -> PolynomialVector:
    return tuple({(): value} if value != ZERO else {} for value in values)


P_POLYNOMIAL = constant_polynomial_vector(P)


def outer_linear_action(values: PolynomialVector) -> list[Polynomial]:
    return [
        polynomial_scale(value, rational(2))
        for value in q_polynomial_rows(OUTER_ROWS, P_POLYNOMIAL, values)
    ]


def add_polynomial_rows(left: list[Polynomial], right: list[Polynomial]) -> list[Polynomial]:
    return [polynomial_add(a, b) for a, b in zip(left, right, strict=True)]


def compose_branch_field(branch: str) -> PolynomialVector:
    forms = branch_substitution(branch)
    return tuple(polynomial_substitute(value, forms) for value in LINEAR_FORMS)


def independent_polynomial_generators(polynomials: list[Polynomial]) -> list[Polynomial]:
    monomials = sorted({monomial for value in polynomials for monomial in value})
    work = [dict(value) for value in polynomials]
    pivot_row = 0
    for monomial in monomials:
        pivot = next(
            (row for row in range(pivot_row, len(work)) if work[row].get(monomial, ZERO) != ZERO),
            None,
        )
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        inverse = exact_inverse(work[pivot_row][monomial])
        work[pivot_row] = polynomial_scale(work[pivot_row], inverse)
        for row in range(len(work)):
            if row == pivot_row:
                continue
            factor = work[row].get(monomial, ZERO)
            if factor != ZERO:
                work[row] = polynomial_subtract_multiple(work[row], factor, work[pivot_row])
        pivot_row += 1
    assert all(not value for value in work[pivot_row:])
    return work[:pivot_row]


def branch_parameter_count(branch: str) -> int:
    return {"L": 8, "C00": 7}[branch]


@cache
def order_three_data(
    branch: str,
) -> tuple[PolynomialVector, PolynomialVector, tuple[Polynomial, ...]]:
    dimension = branch_parameter_count(branch)
    h = compose_branch_field(branch)
    forms = branch_substitution(branch)
    j_values: list[Polynomial] = [{} for _ in range(52)]
    for coordinate, value in zip(NONKERNEL, J_SOLUTION, strict=True):
        j_values[coordinate] = polynomial_substitute(value, forms)
    kernel_parameters = tuple(parameter(dimension + index) for index in range(13))
    for coordinate, value in enumerate(LINEAR_FORMS):
        j_values[coordinate] = polynomial_add(
            j_values[coordinate], polynomial_substitute(value, kernel_parameters)
        )
    kinetic_h = polynomial_field_inner(h, h)
    j_values[DEPENDENT] = polynomial_add(
        j_values[DEPENDENT],
        polynomial_scale(kinetic_h, exact_scale(ROOT_THREE, Fraction(-1, 6))),
    )
    j = tuple(j_values)
    q_three = [
        polynomial_scale(value, rational(2)) for value in q_polynomial_rows(OUTER_ROWS, h, j)
    ]
    _, residuals = eliminate_corrections(B_REDUCED, q_three)
    generators = tuple(independent_polynomial_generators(residuals))
    return h, j, generators


def expected_l_order_three_generators() -> tuple[Polynomial, ...]:
    dimension = branch_parameter_count("L")
    root_factor = exact_scale(ROOT_THREE, Fraction(1, 4))
    generators = []
    for first in (0, 1):
        generators.append(polynomial((ONE, (first, 2, 3)), (root_factor, (first, dimension + 2))))
        generators.extend(
            polynomial((ONE, (first, dimension + correction))) for correction in (5, 6, 11, 12)
        )
    factor = exact_scale(ROOT_SIX, Fraction(5, 14))
    a = polynomial(
        (ONE, (2,)),
        (exact_negate(factor), (5,)),
        (exact_negate(factor), (7,)),
    )
    b = polynomial((factor, (4,)), (factor, (6,)))
    for left, right in ((5, 6), (11, 12)):
        generators.extend(
            (
                polynomial_add(
                    polynomial_multiply(a, parameter(dimension + left)),
                    polynomial_scale(
                        polynomial_multiply(b, parameter(dimension + right)), rational(-1)
                    ),
                ),
                polynomial_add(
                    polynomial_multiply(b, parameter(dimension + left)),
                    polynomial_multiply(a, parameter(dimension + right)),
                ),
            )
        )
    return tuple(generators)


def expected_c00_order_three_generators() -> tuple[Polynomial, ...]:
    dimension = branch_parameter_count("C00")
    factor = exact_scale(ROOT_SIX, Fraction(5, 14))
    plus = polynomial((ONE, (0,)), (factor, (3,)), (factor, (5,)))
    minus = polynomial((ONE, (0,)), (exact_negate(factor), (3,)), (exact_negate(factor), (5,)))
    d_value = polynomial((ONE, (1,)), (exact_negate(factor), (4,)), (exact_negate(factor), (6,)))
    generators = [
        polynomial((ONE, (0, dimension))),
        polynomial((ONE, (0, dimension + 1))),
    ]
    generators.extend(
        (
            polynomial_add(
                polynomial_multiply(plus, parameter(dimension + 5)),
                polynomial_multiply(d_value, parameter(dimension + 6)),
            ),
            polynomial_add(
                polynomial_scale(
                    polynomial_multiply(d_value, parameter(dimension + 5)), rational(-1)
                ),
                polynomial_multiply(plus, parameter(dimension + 6)),
            ),
            polynomial_add(
                polynomial_multiply(minus, parameter(dimension + 11)),
                polynomial_scale(
                    polynomial_multiply(d_value, parameter(dimension + 12)), rational(-1)
                ),
            ),
            polynomial_add(
                polynomial_multiply(d_value, parameter(dimension + 11)),
                polynomial_multiply(minus, parameter(dimension + 12)),
            ),
        )
    )
    return tuple(generators)


def evaluate_kernel_matrix(
    generators: tuple[Polynomial, ...], dimension: int, point: tuple[Exact, ...]
) -> list[list[Exact]]:
    matrix = [[ZERO for _ in range(13)] for _ in generators]
    for row, generator in enumerate(generators):
        for monomial, coefficient in generator.items():
            kernel_variables = [item for item in monomial if item >= dimension]
            if len(kernel_variables) != 1:
                continue
            value = coefficient
            for variable in monomial:
                if variable < dimension:
                    value = exact_multiply(value, point[variable])
            column = kernel_variables[0] - dimension
            matrix[row][column] = exact_add(matrix[row][column], value)
    return matrix


def kernel_coefficient_polynomial(
    value: Polynomial, dimension: int, kernel_variable: int
) -> Polynomial:
    output: Polynomial = {}
    target = dimension + kernel_variable
    for monomial, coefficient in value.items():
        if monomial.count(target) != 1 or any(
            variable >= dimension and variable != target for variable in monomial
        ):
            continue
        reduced = list(monomial)
        reduced.remove(target)
        output = polynomial_add(output, {tuple(reduced): coefficient})
    return output


def canonical_kernel_substitution(branch: str) -> tuple[Polynomial, ...]:
    dimension = branch_parameter_count(branch)
    forms = [parameter(index) for index in range(dimension)]
    forms.extend({} for _ in range(13))
    if branch == "L":
        forms[dimension + 2] = polynomial((exact_scale(ROOT_THREE, Fraction(-4, 3)), (2, 3)))
    return tuple(forms)


def canonical_second_order_data(branch: str) -> tuple[PolynomialVector, PolynomialVector]:
    h, general_j, _ = order_three_data(branch)
    return h, tuple(
        polynomial_substitute(value, canonical_kernel_substitution(branch)) for value in general_j
    )


def canonical_third_order_data(
    branch: str, h: PolynomialVector, j: PolynomialVector
) -> PolynomialVector:
    q_three = [
        polynomial_scale(value, rational(2)) for value in q_polynomial_rows(OUTER_ROWS, h, j)
    ]
    solution, residuals = eliminate_corrections(B_REDUCED, q_three)
    assert not residuals
    r_values: list[Polynomial] = [{} for _ in range(52)]
    for coordinate, value in zip(NONKERNEL, solution, strict=True):
        r_values[coordinate] = value
    kernel_values: list[Polynomial] = [{} for _ in range(13)]
    if branch == "L":
        coefficient = exact_scale(ROOT_SIX, Fraction(4, 9))
        kernel_values[2] = polynomial(
            (coefficient, (2, 3, 4)),
            (exact_negate(coefficient), (2, 3, 6)),
        )
    kernel_forms = tuple(kernel_values)
    for coordinate, value in enumerate(LINEAR_FORMS):
        r_values[coordinate] = polynomial_add(
            r_values[coordinate], polynomial_substitute(value, kernel_forms)
        )
    r_values[DEPENDENT] = polynomial_add(
        r_values[DEPENDENT],
        polynomial_scale(polynomial_field_inner(h, j), exact_scale(ROOT_THREE, Fraction(-1, 3))),
    )
    return tuple(r_values)


def canonical_fourth_order_data(
    h: PolynomialVector, j: PolynomialVector, r_value: PolynomialVector
) -> PolynomialVector:
    q_four = add_polynomial_rows(
        q_polynomial_rows(OUTER_ROWS, j, j),
        [
            polynomial_scale(value, rational(2))
            for value in q_polynomial_rows(OUTER_ROWS, h, r_value)
        ],
    )
    solution, residuals = eliminate_corrections(B_REDUCED, q_four)
    assert not residuals
    s_values: list[Polynomial] = [{} for _ in range(52)]
    for coordinate, value in zip(NONKERNEL, solution, strict=True):
        s_values[coordinate] = value
    energy = polynomial_add(
        polynomial_field_inner(h, r_value),
        polynomial_scale(polynomial_field_inner(j, j), rational(Fraction(1, 2))),
    )
    s_values[DEPENDENT] = polynomial_scale(energy, exact_scale(ROOT_THREE, Fraction(-1, 3)))
    return tuple(s_values)


def test_full_two_mode_space_is_an_exact_zero_stretching_outer_component() -> None:
    coordinates = tuple(4 * mode + component for mode in (K_MODE, L_MODE) for component in range(4))
    values: list[Polynomial] = [{} for _ in range(52)]
    for variable, coordinate in enumerate(coordinates):
        values[coordinate] = parameter(variable)
    field = tuple(values)
    assert all(not value for value in q_polynomial_rows(OUTER_ROWS, field, field))
    assert polynomial_stretching(field) == {}
    assert any(q_polynomial_rows(ACTIVE_ROWS, field, field))

    c00_tangent = list(compose_branch_field("C00"))
    c00_tangent[DEPENDENT] = polynomial_add(c00_tangent[DEPENDENT], parameter(7))
    tangent_matrix = [
        [c00_tangent[coordinate].get((variable,), ZERO) for variable in range(8)]
        for coordinate in coordinates
    ]
    assert matrix_rank(tangent_matrix) == 8
    assert all(
        not value for coordinate, value in enumerate(c00_tangent) if coordinate not in coordinates
    )


def test_order_three_strata_and_universal_corrections_are_exact() -> None:
    _, l_general_j, l_generators = order_three_data("L")
    _, c00_general_j, c00_generators = order_three_data("C00")
    assert l_generators == expected_l_order_three_generators()
    assert c00_generators == expected_c00_order_three_generators()

    l_a = kernel_coefficient_polynomial(l_generators[10], 8, 5)
    l_b = polynomial_scale(kernel_coefficient_polynomial(l_generators[10], 8, 6), rational(-1))
    l_determinant = polynomial_add(polynomial_multiply(l_a, l_a), polynomial_multiply(l_b, l_b))
    assert l_determinant == polynomial_add(
        polynomial_multiply(
            kernel_coefficient_polynomial(l_generators[10], 8, 5),
            kernel_coefficient_polynomial(l_generators[11], 8, 6),
        ),
        polynomial_scale(
            polynomial_multiply(
                kernel_coefficient_polynomial(l_generators[10], 8, 6),
                kernel_coefficient_polynomial(l_generators[11], 8, 5),
            ),
            rational(-1),
        ),
    )

    c00_plus = kernel_coefficient_polynomial(c00_generators[2], 7, 5)
    c00_d = kernel_coefficient_polynomial(c00_generators[2], 7, 6)
    c00_minus = kernel_coefficient_polynomial(c00_generators[4], 7, 11)
    assert polynomial_add(
        polynomial_multiply(c00_plus, c00_plus), polynomial_multiply(c00_d, c00_d)
    ) == polynomial_add(
        polynomial_multiply(
            kernel_coefficient_polynomial(c00_generators[2], 7, 5),
            kernel_coefficient_polynomial(c00_generators[3], 7, 6),
        ),
        polynomial_scale(
            polynomial_multiply(
                kernel_coefficient_polynomial(c00_generators[2], 7, 6),
                kernel_coefficient_polynomial(c00_generators[3], 7, 5),
            ),
            rational(-1),
        ),
    )
    assert polynomial_add(
        polynomial_multiply(c00_minus, c00_minus), polynomial_multiply(c00_d, c00_d)
    ) == polynomial_add(
        polynomial_multiply(
            kernel_coefficient_polynomial(c00_generators[4], 7, 11),
            kernel_coefficient_polynomial(c00_generators[5], 7, 12),
        ),
        polynomial_scale(
            polynomial_multiply(
                kernel_coefficient_polynomial(c00_generators[4], 7, 12),
                kernel_coefficient_polynomial(c00_generators[5], 7, 11),
            ),
            rational(-1),
        ),
    )
    assert (branch_parameter_count("L") - 1, 5, 3) == (7, 5, 3)
    assert (branch_parameter_count("C00") - 1, 5, 4, 3) == (6, 5, 4, 3)

    l_points = (
        ((ONE, ZERO, ZERO, ZERO, ZERO, ZERO, ZERO, ZERO), 5),
        ((ZERO, ZERO, ONE, ZERO, ZERO, ZERO, ZERO, ZERO), 4),
        ((ZERO, ZERO, ZERO, ONE, ZERO, ZERO, ZERO, ZERO), 0),
    )
    c00_points = (
        ((ONE, ZERO, ZERO, ZERO, ZERO, ZERO, ZERO), 6),
        ((ZERO, ONE, ZERO, ZERO, ZERO, ZERO, ZERO), 4),
        (
            (
                ONE,
                ZERO,
                ZERO,
                exact_scale(ROOT_SIX, Fraction(-7, 15)),
                ZERO,
                ZERO,
                ZERO,
            ),
            4,
        ),
        ((ZERO, ZERO, ONE, ZERO, ZERO, ZERO, ZERO), 0),
    )
    assert [
        matrix_rank(evaluate_kernel_matrix(l_generators, 8, point)) for point, _ in l_points
    ] == [rank for _, rank in l_points]
    assert [
        matrix_rank(evaluate_kernel_matrix(c00_generators, 7, point)) for point, _ in c00_points
    ] == [rank for _, rank in c00_points]

    for branch, general_j, generators in (
        ("L", l_general_j, l_generators),
        ("C00", c00_general_j, c00_generators),
    ):
        substitution = canonical_kernel_substitution(branch)
        assert all(not polynomial_substitute(value, substitution) for value in generators)
        h = compose_branch_field(branch)
        j = tuple(polynomial_substitute(value, substitution) for value in general_j)
        energy = polynomial_add(
            polynomial_field_inner(P_POLYNOMIAL, j),
            polynomial_scale(polynomial_field_inner(h, h), rational(Fraction(1, 2))),
        )
        assert energy == {}


def test_canonical_quartic_lifts_cancel_and_l_has_exact_order_five_obstruction() -> None:
    for branch in ("L", "C00"):
        h, j = canonical_second_order_data(branch)
        r_value = canonical_third_order_data(branch, h, j)
        s_value = canonical_fourth_order_data(h, j, r_value)
        q_two = add_polynomial_rows(q_polynomial_rows(OUTER_ROWS, h, h), outer_linear_action(j))
        q_three = add_polynomial_rows(
            [polynomial_scale(value, rational(2)) for value in q_polynomial_rows(OUTER_ROWS, h, j)],
            outer_linear_action(r_value),
        )
        q_four = add_polynomial_rows(
            add_polynomial_rows(
                q_polynomial_rows(OUTER_ROWS, j, j),
                [
                    polynomial_scale(value, rational(2))
                    for value in q_polynomial_rows(OUTER_ROWS, h, r_value)
                ],
            ),
            outer_linear_action(s_value),
        )
        assert not any(q_two)
        assert not any(q_three)
        assert not any(q_four)
        assert (
            polynomial_add(
                polynomial_field_inner(P_POLYNOMIAL, r_value),
                polynomial_field_inner(h, j),
            )
            == {}
        )
        assert (
            polynomial_add(
                polynomial_add(
                    polynomial_field_inner(P_POLYNOMIAL, s_value),
                    polynomial_field_inner(h, r_value),
                ),
                polynomial_scale(polynomial_field_inner(j, j), rational(Fraction(1, 2))),
            )
            == {}
        )
        s_three = polynomial_add(polynomial_stretching(h), polynomial_six(P_POLYNOMIAL, h, j))
        s_four = polynomial_add(
            polynomial_six(P_POLYNOMIAL, h, r_value),
            polynomial_scale(polynomial_six(P_POLYNOMIAL, j, j), rational(Fraction(1, 2))),
        )
        s_four = polynomial_add(
            s_four,
            polynomial_scale(polynomial_six(h, h, j), rational(Fraction(1, 2))),
        )
        assert s_three == {}
        assert s_four == {}

    h, j = canonical_second_order_data("L")
    r_value = canonical_third_order_data("L", h, j)
    s_value = canonical_fourth_order_data(h, j, r_value)
    q_five = [
        polynomial_scale(polynomial_add(left, right), rational(2))
        for left, right in zip(
            q_polynomial_rows(OUTER_ROWS, h, s_value),
            q_polynomial_rows(OUTER_ROWS, j, r_value),
            strict=True,
        )
    ]
    _, residuals = eliminate_corrections(B_REDUCED, q_five)
    generators = tuple(independent_polynomial_generators(residuals))
    h_factor = polynomial(
        (ONE, (0, 0)),
        (ONE, (1, 1)),
        (rational(Fraction(1, 2)), (2, 2)),
        (ONE, (3, 3)),
        (rational(Fraction(3, 8)), (4, 4)),
        (rational(Fraction(-1, 4)), (4, 6)),
        (rational(Fraction(1, 4)), (5, 5)),
        (rational(Fraction(3, 8)), (6, 6)),
        (rational(Fraction(1, 4)), (7, 7)),
    )
    common = polynomial_multiply(polynomial_multiply(parameter(2), parameter(3)), h_factor)
    assert generators == (
        polynomial_multiply(parameter(0), common),
        polynomial_multiply(parameter(1), common),
    )
    positive_square_decomposition = polynomial(
        (ONE, (0, 0)),
        (ONE, (1, 1)),
        (rational(Fraction(1, 2)), (2, 2)),
        (ONE, (3, 3)),
        (rational(Fraction(1, 4)), (4, 4)),
        (rational(Fraction(1, 4)), (5, 5)),
        (rational(Fraction(1, 4)), (6, 6)),
        (rational(Fraction(1, 4)), (7, 7)),
    )
    difference = polynomial_add(parameter(4), polynomial_scale(parameter(6), rational(-1)))
    positive_square_decomposition = polynomial_add(
        positive_square_decomposition,
        polynomial_scale(polynomial_multiply(difference, difference), rational(Fraction(1, 8))),
    )
    assert h_factor == positive_square_decomposition
    branch_forms = (
        ({0, 1}, 5),
        ({2}, 6),
        ({3}, 6),
    )
    for zero_variables, projective_dimension in branch_forms:
        forms = tuple(
            {} if variable in zero_variables else parameter(variable) for variable in range(8)
        )
        assert all(not polynomial_substitute(value, forms) for value in generators)
        assert 8 - len(zero_variables) - 1 == projective_dimension


def test_proof_preserves_the_canonical_lift_and_outer_system_boundaries() -> None:
    proof = Path(__file__).parents[1] / "proofs" / "bandwidth-one-zero-stretching-boundary.md"
    text = proof.read_text()
    assert "selected canonical lift" in text
    assert "not the saturated" in text
    assert "inner bandwidth-one variations may remain" in text
    assert "does not prove that every continuation has zero stretching" in text


LOCALIZED_FREE_KERNEL = (0, 1, 3, 4, 7, 8, 9, 10)
LOCALIZED_CONSTRAINED_KERNEL = (2, 5, 6, 11, 12)

type LocalizedComponent = Literal["Y2", "Y3"]
type SeriesOrder = int
type ParameterOffset = int
type VariableIndex = int
type CertificateHash = str
type KernelCoordinates = tuple[VariableIndex, ...]
type PolynomialSeries = list[PolynomialVector]
type CompatibilityCertificate = tuple[
    PolynomialSeries,
    tuple[tuple[Polynomial, ...], ...],
    tuple[list[Polynomial], ...],
]


def zero_polynomial_vector() -> PolynomialVector:
    return tuple({} for _ in range(52))


def substitute_polynomial_vector(
    value: PolynomialVector, forms: tuple[Polynomial, ...]
) -> PolynomialVector:
    return tuple(polynomial_substitute(item, forms) for item in value)


def localized_component_forms(component: LocalizedComponent) -> tuple[Polynomial, ...]:
    omitted = {"Y2": 2, "Y3": 3}[component]
    forms: list[Polynomial] = []
    parameter_index = 0
    for old_parameter in range(8):
        if old_parameter == omitted:
            forms.append({})
        else:
            forms.append(parameter(parameter_index))
            parameter_index += 1
    assert parameter_index == 7
    return tuple(forms)


def series_q_coefficient(series: PolynomialSeries, order: SeriesOrder) -> list[Polynomial]:
    output: list[Polynomial] = [{} for _ in OUTER_ROWS]
    for left_order in range(1, order):
        right_order = order - left_order
        if left_order >= len(series) or right_order >= len(series):
            continue
        output = add_polynomial_rows(
            output,
            q_polynomial_rows(OUTER_ROWS, series[left_order], series[right_order]),
        )
    return output


def series_energy_middle(series: PolynomialSeries, order: SeriesOrder) -> Polynomial:
    output: Polynomial = {}
    for left_order in range(1, order):
        right_order = order - left_order
        if left_order >= len(series) or right_order >= len(series):
            continue
        output = polynomial_add(
            output,
            polynomial_field_inner(series[left_order], series[right_order]),
        )
    return output


def series_stretching_coefficient(series: PolynomialSeries, order: SeriesOrder) -> Polynomial:
    output: Polynomial = {}
    for first_order in range(order + 1):
        if first_order >= len(series):
            continue
        for second_order in range(order + 1 - first_order):
            third_order = order - first_order - second_order
            if second_order >= len(series) or third_order >= len(series):
                continue
            derivatives = q_polynomial_rows(
                ACTIVE_ROWS,
                series[second_order],
                series[third_order],
            )
            for coordinate, derivative in enumerate(derivatives):
                output = polynomial_add(
                    output,
                    polynomial_multiply(series[first_order][coordinate], derivative),
                )
    return polynomial_scale(output, rational(Fraction(1, 3)))


def add_kernel_parameters(
    base: PolynomialVector,
    offset: ParameterOffset,
    kernel_variables: KernelCoordinates,
) -> PolynomialVector:
    output = [dict(item) for item in base]
    kernel_forms = tuple(
        parameter(offset + kernel_variables.index(kernel_variable))
        if kernel_variable in kernel_variables
        else {}
        for kernel_variable in range(13)
    )
    for coordinate, form in enumerate(LINEAR_FORMS):
        output[coordinate] = polynomial_add(
            output[coordinate],
            polynomial_substitute(form, kernel_forms),
        )
    return tuple(output)


def impose_series_energy(
    base: PolynomialVector,
    series: PolynomialSeries,
    order: SeriesOrder,
) -> PolynomialVector:
    output = [dict(item) for item in base]
    output[DEPENDENT] = polynomial_add(
        output[DEPENDENT],
        polynomial_scale(
            series_energy_middle(series, order),
            exact_scale(ROOT_THREE, Fraction(-1, 6)),
        ),
    )
    return tuple(output)


def solve_outer_range(rhs: list[Polynomial]) -> tuple[PolynomialVector, list[Polynomial]]:
    solution, residuals = eliminate_corrections(B_REDUCED, rhs)
    output = [dict(item) for item in zero_polynomial_vector()]
    for coordinate, value in zip(NONKERNEL, solution, strict=True):
        output[coordinate] = value
    return tuple(output), independent_polynomial_generators(residuals)


def divide_polynomial_by_variable(value: Polynomial, variable_index: VariableIndex) -> Polynomial:
    output: Polynomial = {}
    for monomial, coefficient in value.items():
        reduced = list(monomial)
        reduced.remove(variable_index)
        output[tuple(reduced)] = coefficient
    return output


def graph_ideal(
    residuals: list[Polynomial], offset: ParameterOffset
) -> tuple[tuple[Polynomial, ...], tuple[Polynomial, ...]]:
    graphs: list[Polynomial] = []
    solved_in_old_coordinates: dict[VariableIndex, Polynomial] = {}
    for kernel_variable in LOCALIZED_CONSTRAINED_KERNEL:
        target_index = offset + kernel_variable
        target_monomial = tuple(sorted((0, target_index)))
        row = next(
            value
            for value in residuals
            if value.get(target_monomial, ZERO) != ZERO and all(0 in monomial for monomial in value)
        )
        graph = divide_polynomial_by_variable(row, 0)
        assert polynomial_multiply(parameter(0), graph) in residuals
        assert polynomial_multiply(parameter(1), graph) in residuals
        coefficient = graph[(target_index,)]
        remainder = polynomial_add(graph, {(target_index,): exact_negate(coefficient)})
        graphs.append(graph)
        solved_in_old_coordinates[target_index] = polynomial_scale(
            remainder,
            exact_negate(exact_inverse(coefficient)),
        )

    forms = [parameter(index) for index in range(offset)]
    next_variable = offset
    for kernel_variable in range(13):
        old_index = offset + kernel_variable
        if kernel_variable in LOCALIZED_FREE_KERNEL:
            forms.append(parameter(next_variable))
            next_variable += 1
        else:
            forms.append({})
        assert len(forms) == old_index + 1
    for old_index, solution in solved_in_old_coordinates.items():
        forms[old_index] = polynomial_substitute(solution, tuple(forms))

    assert next_variable == offset + 8
    assert all(not polynomial_substitute(value, tuple(forms)) for value in residuals)
    return tuple(graphs), tuple(forms)


def localized_initial_compatibility(
    component: LocalizedComponent,
) -> tuple[PolynomialSeries, list[Polynomial]]:
    h = substitute_polynomial_vector(
        compose_branch_field("L"), localized_component_forms(component)
    )
    series: PolynomialSeries = [P_POLYNOMIAL, h]

    j_range, residuals = solve_outer_range(series_q_coefficient(series, 2))
    assert not residuals
    j = add_kernel_parameters(j_range, 7, LOCALIZED_FREE_KERNEL)
    j = impose_series_energy(j, [*series, j], 2)
    series.append(j)
    assert not any(add_polynomial_rows(series_q_coefficient(series, 2), outer_linear_action(j)))

    r_range, residuals = solve_outer_range(series_q_coefficient(series, 3))
    assert not residuals
    r_value = add_kernel_parameters(r_range, 15, tuple(range(13)))
    r_value = impose_series_energy(r_value, [*series, r_value], 3)
    series.append(r_value)
    assert not any(
        add_polynomial_rows(series_q_coefficient(series, 3), outer_linear_action(r_value))
    )
    _, compatibility = solve_outer_range(series_q_coefficient(series, 4))
    return series, compatibility


@cache
def localized_compatibility_certificate(component: LocalizedComponent) -> CompatibilityCertificate:
    series, residuals = localized_initial_compatibility(component)
    ideals: list[tuple[Polynomial, ...]] = []
    residual_history: list[list[Polynomial]] = []
    offset = 15
    for order in range(4, 10):
        residual_history.append(residuals)
        graphs, forms = graph_ideal(residuals, offset)
        ideals.append(graphs)
        series = [substitute_polynomial_vector(value, forms) for value in series]
        offset += 8
        if order == 9:
            break
        correction_range, remaining = solve_outer_range(series_q_coefficient(series, order))
        assert not remaining
        correction = add_kernel_parameters(correction_range, offset, tuple(range(13)))
        correction = impose_series_energy(correction, [*series, correction], order)
        series.append(correction)
        assert not any(
            add_polynomial_rows(
                series_q_coefficient(series, order),
                outer_linear_action(correction),
            )
        )
        _, residuals = solve_outer_range(series_q_coefficient(series, order + 1))
    assert offset == 63
    return series, tuple(ideals), tuple(residual_history)


def polynomial_digest(value: Polynomial) -> CertificateHash:
    return hashlib.sha256(repr(sorted(value.items())).encode()).hexdigest()


def assert_prime_graph_ideal(
    graphs: tuple[Polynomial, ...],
    offset: ParameterOffset,
    expected_target_coefficient: Exact,
) -> None:
    assert len(graphs) == 5
    constrained_indices = {offset + variable for variable in LOCALIZED_CONSTRAINED_KERNEL}
    for graph_index, (graph, kernel_variable) in enumerate(
        zip(graphs, LOCALIZED_CONSTRAINED_KERNEL, strict=True)
    ):
        target = offset + kernel_variable
        assert graph[(target,)] == (expected_target_coefficient if graph_index == 0 else ONE)
        assert all(
            variable == target or variable not in constrained_indices
            for monomial in graph
            for variable in monomial
        )


def expected_localized_low_order_graphs(
    component: LocalizedComponent,
) -> tuple[Polynomial, Polynomial]:
    eta = parameter(2)
    zeta = parameter(9 if component == "Y2" else 10)
    omega = parameter(17 if component == "Y2" else 18)
    q4_graph = polynomial_add(
        polynomial_multiply(eta, zeta),
        polynomial_scale(parameter(17), exact_scale(ROOT_THREE, Fraction(1, 4))),
    )

    difference = polynomial_add(parameter(3), polynomial_scale(parameter(5), rational(-1)))
    first = polynomial_multiply(polynomial_multiply(eta, difference), zeta)
    second = polynomial_add(
        polynomial_multiply(eta, omega),
        polynomial_multiply(parameter(9), parameter(10)),
    )
    q5_graph = polynomial_add(
        first,
        polynomial_scale(second, exact_scale(ROOT_TWO, Fraction(-3, 2))),
    )
    q5_graph = polynomial_add(
        q5_graph,
        polynomial_scale(parameter(25), exact_scale(ROOT_SIX, Fraction(-3, 8))),
    )
    return q4_graph, q5_graph


def test_half_translation_parity_forces_stretching_to_vanish_identically() -> None:
    odd_coordinates = tuple(
        4 * mode_index + component
        for mode_index, mode in enumerate(ACTIVE_MODES)
        if (mode[0] + mode[1]) % 2
        for component in range(4)
    )
    field: list[Polynomial] = [{} for _ in range(52)]
    for variable, coordinate in enumerate(odd_coordinates):
        field[coordinate] = parameter(variable)
    assert odd_coordinates
    assert all(
        (ACTIVE_MODES[coordinate // 4][0] + ACTIVE_MODES[coordinate // 4][1]) % 2
        for coordinate in odd_coordinates
    )
    assert polynomial_stretching(tuple(field)) == {}


def test_y2_is_tangent_to_an_exact_rank_three_outer_component() -> None:
    component_modes = ((0, 1, -1), (0, 1, 1), (1, 0, 0))
    component_coordinates = tuple(
        4 * ACTIVE_MODES.index(mode) + coordinate
        for mode, coordinates in (
            ((0, 1, -1), (2, 3)),
            ((0, 1, 1), (2, 3)),
            ((1, 0, 0), (0, 1, 2, 3)),
        )
        for coordinate in coordinates
    )
    values: list[Polynomial] = [{} for _ in range(52)]
    for variable, coordinate in enumerate(component_coordinates):
        values[coordinate] = parameter(variable)
    field = tuple(values)
    assert all(not value for value in q_polynomial_rows(OUTER_ROWS, field, field))
    assert polynomial_stretching(field) == {}
    assert any(q_polynomial_rows(ACTIVE_ROWS, field, field))

    first, second, third = component_modes
    determinant = sum(
        left * right for left, right in zip(first, mode_cross(second, third), strict=True)
    )
    assert abs(determinant) == 2

    y2_tangent = substitute_polynomial_vector(
        compose_branch_field("L"), localized_component_forms("Y2")
    )
    tangent_and_normal = tuple(
        polynomial_add(value, polynomial_scale({(7,): ONE}, base_value))
        for value, base_value in zip(y2_tangent, P, strict=True)
    )
    support_matrix = [
        [tangent_and_normal[coordinate].get((variable,), ZERO) for variable in range(8)]
        for coordinate in component_coordinates
    ]
    assert matrix_rank(support_matrix) == 8
    assert all(
        not value
        for coordinate, value in enumerate(tangent_and_normal)
        if coordinate not in frozenset(component_coordinates)
    )

    axis_record = next(
        record
        for record in ACTIVE_RECORDS
        if record[0] == 4 * ACTIVE_MODES.index((1, 0, 0)) and record[1] == (1, 0, 0)
    )
    face_record = next(
        record
        for record in ACTIVE_RECORDS
        if record[0] == 4 * ACTIVE_MODES.index((0, 1, 1)) + 2 and record[1] == (0, 1, 1)
    )
    corner_mode = (1, 1, 1)
    first_interaction = vector_cross(axis_record[2], face_record[3])
    second_interaction = vector_cross(face_record[2], axis_record[3])
    nonlinear_corner: GaussianVector = (
        gaussian_add(first_interaction[0], second_interaction[0]),
        gaussian_add(first_interaction[1], second_interaction[1]),
        gaussian_add(first_interaction[2], second_interaction[2]),
    )
    corner_basis = integer_vector(transverse(corner_mode)[0])
    assert vector_inner(corner_basis, nonlinear_corner) != (0, 0)


def test_localized_boundary_compatibility_is_a_prime_graph_through_order_nine() -> None:
    expected_target_coefficients = (
        exact_scale(ROOT_THREE, Fraction(1, 4)),
        exact_scale(ROOT_SIX, Fraction(-3, 8)),
        exact_scale(ROOT_THREE, Fraction(3, 32)),
        exact_scale(ROOT_SIX, Fraction(-3, 64)),
        exact_scale(ROOT_THREE, Fraction(3, 128)),
        exact_scale(ROOT_SIX, Fraction(-9, 1280)),
    )
    expected_graph_digests = {
        "Y2": (
            "9079b8561307f54abf55dc0e4fac9b21b3b1f2dc44a92816cc9e2fcb1c0d2dfd",
            "bcc62339a62736cc145878d15a89c6e9a6bc79bd3c8e3c3f75344c8b21b90aea",
            "61f1580b5249371e31676a1e98091e193e8e4cfc30c32fe0e44a782628863575",
            "054d5c9ecb6e78f10f5d7ce39f09fda43e98941a66a9d88bf16503a317f7fb28",
            "46c1540f98831ea1632e9333b3691abfd8c0ad1a6bb24b0df1bbcc040d8ac9e0",
            "ec3990bc310d12ff992b60b5782b80502e13452f367bbb6ffa3ee62becc67031",
        ),
        "Y3": (
            "597ef8385e9a9283963c462ae7f9c61d495bdb3f59c9ff4074ab77a3d39e1919",
            "21ca83a47ec151773335823001937ed180dbf1949caaeaf4e00a6bd5a0ba30a3",
            "b77ee8cdddfab773954397ead99e83692572cefe19bdb5cce7980ad11deb57a9",
            "a07da9db80d2c227238e8bec616c78bec6655185a72db5780fb06d7c8035a95d",
            "625c87d8c52277a3b34e0dbef538daa1ac0049121cb8fc684e3c1f3ad3046c92",
            "b32f058eba185139b1a9b2671732b3aeb92f3c2d042f8405cbe135b51a04ce6b",
        ),
    }
    odd_coordinate_set = {
        4 * mode_index + component
        for mode_index, mode in enumerate(ACTIVE_MODES)
        if (mode[0] + mode[1]) % 2
        for component in range(4)
    }

    for component in ("Y2", "Y3"):
        series, ideals, residual_history = localized_compatibility_certificate(component)
        assert [len(residuals) for residuals in residual_history] == [14] * 6
        assert [len(graphs[0]) for graphs in ideals] == [2, 5, 18, 55, 170, 470]
        assert [len(graph) for graph in ideals[-2]] == [170, 1, 1, 1, 1]
        assert [len(graph) for graph in ideals[-1]] == [470, 1, 1, 1, 1]
        assert (
            tuple(polynomial_digest(graphs[0]) for graphs in ideals)
            == expected_graph_digests[component]
        )
        assert (ideals[0][0], ideals[1][0]) == expected_localized_low_order_graphs(component)
        for order, (graphs, target_coefficient) in enumerate(
            zip(ideals, expected_target_coefficients, strict=True),
            start=4,
        ):
            assert_prime_graph_ideal(graphs, 15 + 8 * (order - 4), target_coefficient)
        assert all(
            not coordinate_value
            for coefficient in series
            for coordinate, coordinate_value in enumerate(coefficient)
            if coordinate not in odd_coordinate_set
        )
        assert all(series_stretching_coefficient(series, order) == {} for order in range(5, 10))

        q9_range, remaining = solve_outer_range(series_q_coefficient(series, 9))
        assert not remaining
        assert not any(
            add_polynomial_rows(series_q_coefficient(series, 9), outer_linear_action(q9_range))
        )

    assert 7 + 6 * (13 - len(LOCALIZED_CONSTRAINED_KERNEL)) == 55
    assert 7 + 7 * (13 - len(LOCALIZED_CONSTRAINED_KERNEL)) == 63


def test_proof_bounds_the_saturated_result_at_the_first_unclosed_order() -> None:
    proof = Path(__file__).parents[1] / "proofs" / "bandwidth-one-zero-stretching-boundary.md"
    text = proof.read_text()
    assert "compatible-data dimension through `q_8` is 55" in text
    assert "conventional degree-eight jet dimension is 68" in text
    assert "Order ten is the first unclosed compatibility equation" in text
    assert "does not prove convergence" in text
