from __future__ import annotations

import hashlib
import json
from collections import Counter
from collections.abc import Iterable, Mapping
from fractions import Fraction
from math import prod
from pathlib import Path
from typing import cast

import test_bandwidth_two_eight_support_obstruction as eight
import test_bandwidth_two_five_support_obstruction as five
import test_bandwidth_two_nine_rank_three_obstruction as nine
import test_bandwidth_two_seven_support_obstruction as seven
import test_bandwidth_two_ten_rank_three_obstruction as ten

type Field = dict[Mode, Vector]
type Gaussian = tuple[Fraction, Fraction]
type Laurent = dict[int, Quadratic]
type Mode = tuple[int, int, int]
type Polynomial = dict[tuple[int, ...], Fraction]
type Quadratic = tuple[Fraction, Fraction]
type Rotation = tuple[Mode, Mode, Mode]
type Support = tuple[Mode, ...]
type Variable = tuple[Mode, int]
type Vector = tuple[Gaussian, Gaussian, Gaussian]

ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = ROOT / "proofs" / "bandwidth-two-ten-rank-two-frontier.md"
RANK_TWO_FRONTIER_COUNT = 58
GENERIC_ZERO_INDICES = (9, 35)
GENERIC_PROPAGATION_INDICES = (
    0,
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    10,
    11,
    12,
    13,
    14,
    15,
    16,
    18,
    19,
    20,
    21,
    32,
    36,
    53,
    54,
    55,
)
NEWLY_CLOSED_INDICES = (
    22,
    23,
    24,
    25,
    26,
    27,
    28,
    29,
    30,
    31,
    33,
    37,
    38,
    39,
    40,
    41,
    42,
    43,
    45,
    46,
    47,
    48,
    50,
    51,
    52,
    56,
    57,
)
RESIDUAL_INDICES = (8, 17, 34, 44, 49)
PLANE_CERTIFICATE_SHA256 = "f27390c5bf01c7344d10418b9a8cd2f5a6c612394f42c54ce2c595e705ee36c3"
CASE_17_MODES: Support = (
    (0, 0, 1),
    (0, 1, -2),
    (0, 1, -1),
    (0, 1, 0),
    (0, 1, 1),
    (0, 1, 2),
    (0, 2, -2),
    (0, 2, -1),
    (0, 2, 1),
    (0, 2, 2),
)
CASE_17_PLANAR = (
    Fraction(1),
    Fraction(1_408, 243),
    Fraction(49_984, 2_187),
    Fraction(0),
    Fraction(0),
    Fraction(-32, 9),
    Fraction(1_936, 729),
    Fraction(1_408, 243),
    Fraction(-32, 9),
    Fraction(1),
)
CASE_17_NORMAL = (
    Fraction(1),
    Fraction(0),
    Fraction(1),
    Fraction(1),
    Fraction(-27, 44),
    Fraction(0),
    Fraction(0),
    Fraction(0),
    Fraction(0),
    Fraction(0),
)


def _polynomial_add(left: Polynomial, right: Polynomial) -> Polynomial:
    result = dict(left)
    for monomial, coefficient in right.items():
        result[monomial] = result.get(monomial, Fraction(0)) + coefficient
        if result[monomial] == 0:
            del result[monomial]
    return result


def _polynomial_scale(polynomial: Polynomial, scalar: Fraction | int) -> Polynomial:
    return {
        monomial: coefficient * scalar
        for monomial, coefficient in polynomial.items()
        if coefficient * scalar
    }


def _polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial = tuple(
                left_exponent + right_exponent
                for left_exponent, right_exponent in zip(left_monomial, right_monomial, strict=True)
            )
            result[monomial] = result.get(monomial, Fraction(0)) + (
                left_coefficient * right_coefficient
            )
    return {monomial: coefficient for monomial, coefficient in result.items() if coefficient}


def _monomial(exponents: tuple[int, ...], coefficient: Fraction | int = 1) -> Polynomial:
    return {} if coefficient == 0 else {exponents: Fraction(coefficient)}


def _polynomial_determinant(
    matrix: tuple[tuple[Polynomial, ...], ...], variable_count: int
) -> Polynomial:
    size = len(matrix)
    assert size > 0 and all(len(row) == size for row in matrix)
    zero_monomial = (0,) * variable_count
    states: dict[int, Polynomial] = {0: {zero_monomial: Fraction(1)}}
    for row in matrix:
        next_states: dict[int, Polynomial] = {}
        for mask, accumulated in states.items():
            for column, entry in enumerate(row):
                if mask & (1 << column) or not entry:
                    continue
                inversions = sum(bool(mask & (1 << later)) for later in range(column + 1, size))
                product = _polynomial_multiply(accumulated, entry)
                if inversions % 2:
                    product = _polynomial_scale(product, -1)
                next_mask = mask | (1 << column)
                next_states[next_mask] = _polynomial_add(next_states.get(next_mask, {}), product)
        states = next_states
    return states.get((1 << size) - 1, {})


def _fraction(value: object) -> Fraction:
    if isinstance(value, int):
        return Fraction(value)
    numerator, denominator = cast(tuple[int, int], value)
    return Fraction(numerator, denominator)


def _linearize_terms(
    terms: tuple[dict[str, object], ...],
    zero_indices: set[int],
    planar_positions: dict[int, int],
    normal_positions: dict[int, int],
) -> tuple[Polynomial, ...]:
    result: list[Polynomial] = [{} for _ in planar_positions]
    variable_count = len(normal_positions)
    for term in terms:
        variables = cast(tuple[int, ...], term["monomial"])
        if set(variables) & zero_indices:
            continue
        planar = tuple(variable for variable in variables if variable in planar_positions)
        normal = tuple(variable for variable in variables if variable in normal_positions)
        assert len(planar) == 1 and len(normal) == len(variables) - 1
        exponents = [0] * variable_count
        for variable in normal:
            exponents[normal_positions[variable]] += 1
        column = planar_positions[planar[0]]
        result[column] = _polynomial_add(
            result[column],
            _monomial(tuple(exponents), _fraction(term["coefficient"])),
        )
    return tuple(result)


def _residual_linear_system(
    record: dict[str, object],
) -> tuple[
    tuple[tuple[Polynomial, ...], ...],
    tuple[Polynomial, ...],
    tuple[Variable, ...],
    tuple[Variable, ...],
]:
    variable_rows = cast(tuple[tuple[Variable, Mode], ...], record["variables"])
    variables = tuple(variable for variable, _vector in variable_rows)
    zero_indices = set(cast(tuple[int, ...], record["zero_indices"]))
    planar_indices = tuple(
        index
        for index, (_mode, polarization) in enumerate(variables)
        if polarization == 0 and index not in zero_indices
    )
    normal_indices = tuple(
        index
        for index, (_mode, polarization) in enumerate(variables)
        if polarization == 1 and index not in zero_indices
    )
    planar_positions = {
        variable_index: position for position, variable_index in enumerate(planar_indices)
    }
    normal_positions = {
        variable_index: position for position, variable_index in enumerate(normal_indices)
    }
    matrix = tuple(
        linearized
        for row in cast(
            tuple[dict[str, object], ...],
            record["complete_restricted_outer_rows"],
        )
        if any(
            linearized := _linearize_terms(
                cast(tuple[dict[str, object], ...], row["terms"]),
                zero_indices,
                planar_positions,
                normal_positions,
            )
        )
    )
    stretching = _linearize_terms(
        cast(
            tuple[dict[str, object], ...],
            record["restricted_stretching_polynomial"],
        ),
        zero_indices,
        planar_positions,
        normal_positions,
    )
    return (
        matrix,
        stretching,
        tuple(variables[index] for index in planar_indices),
        tuple(variables[index] for index in normal_indices),
    )


def _substitute_polynomial(polynomial: Polynomial, images: tuple[Polynomial, ...]) -> Polynomial:
    variable_count = len(next(iter(images[0])))
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        substituted = _monomial((0,) * variable_count, coefficient)
        for exponent, image in zip(monomial, images, strict=True):
            for _power in range(exponent):
                substituted = _polynomial_multiply(substituted, image)
        result = _polynomial_add(result, substituted)
    return result


def _zero_polynomial_variables(polynomial: Polynomial, indices: frozenset[int]) -> Polynomial:
    return {
        monomial: coefficient
        for monomial, coefficient in polynomial.items()
        if not any(monomial[index] for index in indices)
    }


def _quadratic_add(left: Quadratic, right: Quadratic) -> Quadratic:
    return left[0] + right[0], left[1] + right[1]


def _quadratic_multiply(left: Quadratic, right: Quadratic) -> Quadratic:
    rho_squared = Fraction(152, 119)
    return (
        left[0] * right[0] + left[1] * right[1] * rho_squared,
        left[0] * right[1] + left[1] * right[0],
    )


def _laurent_add(left: Laurent, right: Laurent) -> Laurent:
    result = dict(left)
    for exponent, coefficient in right.items():
        result[exponent] = _quadratic_add(
            result.get(exponent, (Fraction(0), Fraction(0))), coefficient
        )
        if result[exponent] == (Fraction(0), Fraction(0)):
            del result[exponent]
    return result


def _laurent_scale(left: Laurent, scalar: Quadratic) -> Laurent:
    return {
        exponent: product
        for exponent, coefficient in left.items()
        if (product := _quadratic_multiply(coefficient, scalar)) != (Fraction(0), Fraction(0))
    }


def _laurent_multiply(left: Laurent, right: Laurent) -> Laurent:
    result: Laurent = {}
    for left_exponent, left_coefficient in left.items():
        for right_exponent, right_coefficient in right.items():
            exponent = left_exponent + right_exponent
            result[exponent] = _quadratic_add(
                result.get(exponent, (Fraction(0), Fraction(0))),
                _quadratic_multiply(left_coefficient, right_coefficient),
            )
    return {
        exponent: coefficient
        for exponent, coefficient in result.items()
        if coefficient != (Fraction(0), Fraction(0))
    }


def _laurent_determinant(
    matrix: tuple[tuple[Laurent, ...], ...],
) -> Laurent:
    size = len(matrix)
    assert size > 0 and all(len(row) == size for row in matrix)
    states: dict[int, Laurent] = {0: {0: (Fraction(1), Fraction(0))}}
    for row in matrix:
        next_states: dict[int, Laurent] = {}
        for mask, accumulated in states.items():
            for column, entry in enumerate(row):
                if mask & (1 << column) or not entry:
                    continue
                inversions = sum(bool(mask & (1 << later)) for later in range(column + 1, size))
                product = _laurent_multiply(accumulated, entry)
                if inversions % 2:
                    product = _laurent_scale(product, (Fraction(-1), Fraction(0)))
                next_mask = mask | (1 << column)
                next_states[next_mask] = _laurent_add(next_states.get(next_mask, {}), product)
        states = next_states
    return states.get((1 << size) - 1, {})


def _case_17_plane_coordinates(variables: tuple[Variable, ...]) -> tuple[Gaussian, ...]:
    position = {mode: index for index, mode in enumerate(CASE_17_MODES)}
    coordinates: list[Gaussian] = []
    for mode, polarization in variables:
        representative = seven._canonical(mode)
        index = position[representative]
        if polarization == 0:
            imaginary = CASE_17_PLANAR[index]
            if mode != representative:
                imaginary = -imaginary
            coordinates.append((Fraction(0), imaginary))
        else:
            coordinates.append((CASE_17_NORMAL[index], Fraction(0)))
    return tuple(coordinates)


def _evaluate_gaussian_terms(
    polynomial: Mapping[tuple[int, ...], Fraction | int],
    coordinates: tuple[Gaussian, ...],
) -> Gaussian:
    total = nine.ZERO
    for monomial, coefficient in polynomial.items():
        value = (Fraction(coefficient), Fraction(0))
        for variable in monomial:
            value = nine._gmul(value, coordinates[variable])
        total = nine._gadd(total, value)
    return total


def _case_17_field() -> Field:
    positive: Field = {}
    for mode, planar, normal in zip(CASE_17_MODES, CASE_17_PLANAR, CASE_17_NORMAL, strict=True):
        planar_vector = (0, -mode[2], mode[1])
        positive[mode] = (
            (normal, Fraction(0)),
            (Fraction(0), planar * planar_vector[1]),
            (Fraction(0), planar * planar_vector[2]),
        )
    field = dict(positive)
    field.update(
        {nine._mode_negate(mode): nine._vconjugate(value) for mode, value in positive.items()}
    )
    return field


def _branch_images(orbit_index: int) -> tuple[Polynomial, ...]:
    x = _monomial((1, 0, 0, 0))
    y = _monomial((0, 1, 0, 0))
    conjugate_x = _monomial((0, 0, 1, 0))
    conjugate_y = _monomial((0, 0, 0, 1))
    if orbit_index in (8, 34):
        conjugate_z = _monomial((-1, 0, 1, 1))
        z = _monomial((1, 1, -1, 0))
        return conjugate_z, conjugate_y, conjugate_x, x, y, z
    assert orbit_index == 49
    conjugate_z = _monomial((-1, 1, 1, 0))
    z = _monomial((1, 0, -1, 1))
    return conjugate_z, conjugate_x, conjugate_y, y, x, z


def _assert_row_module_identity(
    matrix: tuple[tuple[Polynomial, ...], ...],
    stretching: tuple[Polynomial, ...],
    images: tuple[Polynomial, ...],
    denominator: Polynomial,
    multipliers: tuple[tuple[int, Polynomial], ...],
) -> None:
    substituted_matrix = tuple(
        tuple(_substitute_polynomial(entry, images) for entry in row) for row in matrix
    )
    substituted_stretching = tuple(_substitute_polynomial(entry, images) for entry in stretching)
    for column, stretching_entry in enumerate(substituted_stretching):
        right: Polynomial = {}
        for row, multiplier in multipliers:
            right = _polynomial_add(
                right,
                _polynomial_multiply(multiplier, substituted_matrix[row][column]),
            )
        assert _polynomial_multiply(denominator, stretching_entry) == right


def _polynomial_matrix_vector(
    matrix: tuple[tuple[Polynomial, ...], ...],
    vector: tuple[Polynomial, ...],
) -> tuple[Polynomial, ...]:
    return tuple(
        _sum_polynomials(
            _polynomial_multiply(entry, coordinate)
            for entry, coordinate in zip(row, vector, strict=True)
        )
        for row in matrix
    )


def _sum_polynomials(values: Iterable[Polynomial]) -> Polynomial:
    result: Polynomial = {}
    for value in values:
        result = _polynomial_add(result, value)
    return result


def _polynomial_to_laurent(polynomial: Polynomial, images: tuple[Laurent, ...]) -> Laurent:
    result: Laurent = {}
    for monomial, coefficient in polynomial.items():
        substituted: Laurent = {0: (Fraction(coefficient), Fraction(0))}
        for exponent, image in zip(monomial, images, strict=True):
            for _power in range(exponent):
                substituted = _laurent_multiply(substituted, image)
        result = _laurent_add(result, substituted)
    return result


def _laurent_matrix_vector(
    matrix: tuple[tuple[Laurent, ...], ...],
    vector: tuple[Laurent, ...],
) -> tuple[Laurent, ...]:
    return tuple(
        sum_row
        for row in matrix
        for sum_row in (
            _sum_laurent(
                _laurent_multiply(entry, coordinate)
                for entry, coordinate in zip(row, vector, strict=True)
            ),
        )
    )


def _sum_laurent(values: Iterable[Laurent]) -> Laurent:
    result: Laurent = {}
    for value in values:
        result = _laurent_add(result, value)
    return result


def _rational_rank(matrix: tuple[tuple[Fraction, ...], ...]) -> int:
    reduced = [list(row) for row in matrix]
    row = 0
    for column in range(len(reduced[0])):
        pivot = next(
            (candidate for candidate in range(row, len(reduced)) if reduced[candidate][column]),
            None,
        )
        if pivot is None:
            continue
        reduced[row], reduced[pivot] = reduced[pivot], reduced[row]
        pivot_value = reduced[row][column]
        reduced[row] = [value / pivot_value for value in reduced[row]]
        for candidate in range(len(reduced)):
            if candidate == row or not reduced[candidate][column]:
                continue
            factor = reduced[candidate][column]
            reduced[candidate] = [
                value - factor * pivot_entry
                for value, pivot_entry in zip(reduced[candidate], reduced[row], strict=True)
            ]
        row += 1
        if row == len(reduced):
            break
    return row


def _rank_two_supports() -> tuple[Support, ...]:
    representatives = ten.representatives()
    supports = tuple(
        ten.support_from_mask(mask, representatives)
        for mask in ten.FRONTIER_MASKS[:RANK_TWO_FRONTIER_COUNT]
    )
    assert len(supports) == RANK_TWO_FRONTIER_COUNT
    assert all(five._rank_of_support(support) == 2 for support in supports)
    assert all(
        five._rank_of_support(ten.support_from_mask(mask, representatives)) == 3
        for mask in ten.FRONTIER_MASKS[RANK_TWO_FRONTIER_COUNT:]
    )
    return supports


def _plane_restriction_data(
    support: Support,
) -> tuple[Mode, tuple[Mode, ...], tuple[Variable, ...], dict[Variable, Mode]]:
    normal = seven._plane_normal(support)
    forced = tuple(
        sorted(
            {
                seven._canonical(mode)
                for _output, left, right in seven._generic_pairs(support)
                for mode in (left, right)
            }
        )
    )
    forced_set = set(forced)
    variables: list[Variable] = []
    vectors: dict[Variable, Mode] = {}
    for mode in sorted(seven._signed_support(support)):
        representative = seven._canonical(mode)
        basis = (seven._cross(normal, representative), normal)
        for polarization, vector in enumerate(basis):
            if polarization == 1 and representative in forced_set:
                continue
            variable = mode, polarization
            variables.append(variable)
            vectors[variable] = vector
    return normal, forced, tuple(variables), vectors


def _plane_outer_rows(
    support: Support,
    normal: Mode,
    variables: tuple[Variable, ...],
    vectors: dict[Variable, Mode],
) -> tuple[dict[str, object], ...]:
    rows: list[dict[str, object]] = []
    for output in sorted(seven._absent_set(seven._signed_support(support))):
        for polarization, output_vector in enumerate(
            (seven._cross(normal, seven._canonical(output)), normal)
        ):
            polynomial = seven._derivative_polynomial(output, output_vector, variables, vectors)
            if polynomial:
                rows.append(
                    {
                        "output": output,
                        "polarization": polarization,
                        "variation_vector": output_vector,
                        "terms": seven._integer_terms(polynomial),
                    }
                )
    return tuple(rows)


def _plane_record(orbit_index: int, support: Support) -> dict[str, object]:
    normal, forced, variables, vectors = _plane_restriction_data(support)
    rows = _plane_outer_rows(support, normal, variables, vectors)
    stretching = seven._stretching_polynomial(variables, vectors)
    eight._assert_hermitian_signs(variables, rows, stretching)
    zero, steps, terminal = eight._propagate_outer_rows(variables, forced, rows)
    remaining_stretching = {
        monomial: coefficient
        for monomial, coefficient in stretching.items()
        if not set(monomial) & zero
    }
    if terminal is not None:
        outcome = "exact_support_contradiction"
    elif not stretching:
        outcome = "stretching_identically_zero"
    elif not remaining_stretching:
        outcome = "propagation_kills_stretching"
    else:
        outcome = "residual_cycle"
    return {
        "orbit_index": orbit_index,
        "mask": ten.FRONTIER_MASKS[orbit_index],
        "support": support,
        "plane_normal": normal,
        "forced_planar_modes": forced,
        "variables": tuple((variable, vectors[variable]) for variable in variables),
        "complete_restricted_outer_rows": rows,
        "restricted_stretching_polynomial": seven._fraction_terms(stretching),
        "propagation_steps": steps,
        "terminal": terminal,
        "zero_indices": tuple(sorted(zero)),
        "remaining_stretching": seven._fraction_terms(remaining_stretching),
        "outcome": outcome,
    }


def _plane_records() -> tuple[dict[str, object], ...]:
    return tuple(
        _plane_record(orbit_index, support)
        for orbit_index, support in enumerate(_rank_two_supports())
    )


def _indices_with_outcome(records: tuple[dict[str, object], ...], outcome: str) -> tuple[int, ...]:
    return tuple(
        cast(int, record["orbit_index"]) for record in records if record["outcome"] == outcome
    )


def _matrix_negate(matrix: Rotation) -> Rotation:
    return (
        seven._negate(matrix[0]),
        seven._negate(matrix[1]),
        seven._negate(matrix[2]),
    )


def _support_image(matrix: Rotation, support: Support) -> Support:
    return tuple(sorted(seven._canonical(five._rotate(matrix, mode)) for mode in support))


def _ladder(first: Mode, second: Mode) -> frozenset[Mode]:
    return frozenset(
        (
            first,
            seven._add(first, first),
            *(seven._add(second, _scale(first, offset)) for offset in range(-2, 3)),
            *(seven._add(_scale(second, 2), _scale(first, offset)) for offset in range(-2, 3)),
        )
    )


def _scale(mode: Mode, factor: int) -> Mode:
    return mode[0] * factor, mode[1] * factor, mode[2] * factor


def _hole_templates(first: Mode, second: Mode) -> tuple[frozenset[Mode], ...]:
    return (
        frozenset(
            (
                seven._add(_scale(second, 2), seven._negate(first)),
                seven._add(_scale(second, 2), first),
            )
        ),
        frozenset((_scale(first, 2), _scale(second, 2))),
        frozenset(
            (
                seven._add(second, _scale(first, -2)),
                seven._add(second, _scale(first, 2)),
            )
        ),
    )


def test_plane_basis_is_an_exact_invertible_coordinate_change() -> None:
    for support in _rank_two_supports():
        normal = seven._plane_normal(support)
        normal_squared = seven._norm_squared(normal)
        assert normal_squared > 0
        for mode in support:
            planar = seven._cross(normal, mode)
            assert seven._dot(normal, mode) == 0
            assert seven._dot(planar, mode) == 0
            assert seven._dot(normal, planar) == 0
            assert seven._norm_squared(planar) == (normal_squared * seven._norm_squared(mode))
            gram_determinant = (
                seven._norm_squared(planar) * normal_squared - seven._dot(planar, normal) ** 2
            )
            assert gram_determinant == (normal_squared**2 * seven._norm_squared(mode))
            assert gram_determinant > 0


def test_generic_and_plane_basis_taxonomies_are_exact() -> None:
    generic_records = ten._frontier_records()[:RANK_TWO_FRONTIER_COUNT]
    assert Counter(cast(str, record["outcome"]) for record in generic_records) == {
        "stretching_identically_zero": 2,
        "propagation_kills_stretching": 24,
        "residual_cycle": 32,
    }
    assert _indices_with_outcome(generic_records, "stretching_identically_zero") == (
        GENERIC_ZERO_INDICES
    )
    assert _indices_with_outcome(generic_records, "propagation_kills_stretching") == (
        GENERIC_PROPAGATION_INDICES
    )

    plane_records = _plane_records()
    assert Counter(cast(str, record["outcome"]) for record in plane_records) == {
        "stretching_identically_zero": 2,
        "propagation_kills_stretching": 51,
        "residual_cycle": 5,
    }
    assert all(record["terminal"] is None for record in plane_records)
    assert _indices_with_outcome(plane_records, "stretching_identically_zero") == (
        GENERIC_ZERO_INDICES
    )
    plane_propagation = _indices_with_outcome(plane_records, "propagation_kills_stretching")
    assert (
        tuple(index for index in plane_propagation if index not in GENERIC_PROPAGATION_INDICES)
        == NEWLY_CLOSED_INDICES
    )
    assert _indices_with_outcome(plane_records, "residual_cycle") == RESIDUAL_INDICES
    assert (
        sum(
            len(cast(tuple[object, ...], record["complete_restricted_outer_rows"]))
            for record in plane_records
        )
        == 1_746
    )
    assert (
        sum(
            len(cast(tuple[object, ...], record["restricted_stretching_polynomial"]))
            for record in plane_records
        )
        == 616
    )
    assert (
        sum(len(cast(tuple[object, ...], record["propagation_steps"])) for record in plane_records)
        == 378
    )

    serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n" for record in plane_records
    )
    assert hashlib.sha256(serialized.encode()).hexdigest() == PLANE_CERTIFICATE_SHA256


def test_five_residuals_are_three_hole_templates_in_one_ladder() -> None:
    supports = _rank_two_supports()
    vertical: Mode = (0, 0, 1)
    axis_step: Mode = (0, 1, 0)
    diagonal_step: Mode = (1, -1, 0)
    cases = (
        (8, vertical, axis_step, 0),
        (17, vertical, axis_step, 1),
        (34, vertical, diagonal_step, 0),
        (44, vertical, diagonal_step, 1),
        (49, vertical, diagonal_step, 2),
    )
    for orbit_index, first, second, template_index in cases:
        ladder = _ladder(first, second)
        templates = _hole_templates(first, second)
        assert len(ladder) == 12
        assert all(len(holes) == 2 and holes < ladder for holes in templates)
        assert frozenset(supports[orbit_index]) == ladder - templates[template_index]
        assert seven._plane_normal(supports[orbit_index]) == seven._primitive(
            seven._cross(first, second)
        )

    axis_ladder = _ladder(vertical, axis_step)
    axis_templates = _hole_templates(vertical, axis_step)
    axis_first = tuple(sorted(axis_ladder - axis_templates[0]))
    axis_third = tuple(sorted(axis_ladder - axis_templates[2]))
    assert five._orbit_key(axis_first) == five._orbit_key(axis_third)


def test_indices_8_34_49_have_exact_cramer_and_rank_drop_certificates() -> None:
    records = _plane_records()
    cramer_data = {
        8: (
            (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14),
            (0, 1, 2, 3, 5, 7, 8, 11, 12, 14, 16, 17, 18, 19),
            2_250_167_726_112_768,
        ),
        34: (
            (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14),
            (0, 1, 2, 3, 5, 7, 8, 11, 12, 14, 16, 17, 18, 19),
            36_147_354_243_125_699_288_236_032,
        ),
        49: (
            (0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14),
            (0, 1, 2, 3, 4, 8, 9, 10, 11, 15, 16, 17, 18, 19),
            -30_660_702_259_794_119_931_985_920,
        ),
    }
    for orbit_index, (rows, columns, constant) in cramer_data.items():
        matrix, stretching, _planar, normal = _residual_linear_system(records[orbit_index])
        assert len(matrix) == 18 and len(stretching) == 20
        assert len(normal) == 6
        cramer_matrix = tuple(tuple(matrix[row][column] for column in columns) for row in rows)
        determinant = _polynomial_determinant(cramer_matrix, len(normal))
        if orbit_index in (8, 34):
            z_fifth_y_fifth = _monomial((0, 0, 0, 0, 5, 5))
            first_factor = _polynomial_add(
                _monomial((0, 0, 0, 1, 1, 0)),
                _monomial((0, 0, 1, 0, 0, 1), -1),
            )
            second_factor = _polynomial_add(
                _monomial((1, 0, 0, 1, 0, 0)),
                _monomial((0, 1, 1, 0, 0, 0), -1),
            )
            expected = _polynomial_scale(
                _polynomial_multiply(
                    z_fifth_y_fifth,
                    _polynomial_multiply(first_factor, second_factor),
                ),
                constant,
            )
        else:
            base = _monomial((0, 0, 3, 4, 0, 5))
            factor = _polynomial_add(
                _monomial((0, 0, 1, 0, 1, 0)),
                _monomial((0, 1, 0, 0, 0, 1), -1),
            )
            expected = _polynomial_scale(_polynomial_multiply(base, factor), constant)
        assert determinant == expected

        for extra_column in range(20):
            if extra_column in columns:
                continue
            augmented_columns = (*columns, extra_column)
            augmented = (
                *(tuple(matrix[row][column] for column in augmented_columns) for row in rows),
                tuple(stretching[column] for column in augmented_columns),
            )
            assert _polynomial_determinant(augmented, len(normal)) == {}

    for orbit_index, scalar in ((8, 21), (34, 9)):
        matrix, stretching, _planar, _normal = _residual_linear_system(records[orbit_index])
        denominator = _monomial((1, 0, 1, 0), scalar)
        multipliers = (
            (8, _monomial((0, 0, 3, 0), -1)),
            (9, _monomial((3, 0, 0, 0), -1)),
        )
        _assert_row_module_identity(
            matrix,
            stretching,
            _branch_images(orbit_index),
            denominator,
            multipliers,
        )

    matrix_49, stretching_49, _planar, _normal = _residual_linear_system(records[49])
    multipliers_49 = (
        (5, _monomial((0, 3, 4, 0), -1)),
        (6, _monomial((0, 3, 3, 1), 4)),
        (7, _monomial((2, 1, 1, 3), 4)),
        (8, _monomial((3, 0, 1, 3), -1)),
        (9, _monomial((1, 3, 3, 0), -1)),
        (10, _monomial((1, 3, 2, 1), 4)),
        (11, _monomial((3, 1, 0, 3), 4)),
        (12, _monomial((4, 0, 0, 3), -1)),
    )
    _assert_row_module_identity(
        matrix_49,
        stretching_49,
        _branch_images(49),
        _monomial((1, 2, 1, 2), 36),
        multipliers_49,
    )


def test_indices_8_34_49_cover_every_zero_factor_without_division() -> None:
    records = _plane_records()
    cases = (
        (8, 8, 12, (3, 2), (4, 1), (5, 0), 5, 1, -21, -21, 11),
        (34, 8, 12, (3, 2), (4, 1), (5, 0), 5, 1, 72, 72, -56),
        (49, 8, 13, (4, 1), (3, 2), (5, 0), 0, 3, -128, -64, 76),
    )
    for (
        orbit_index,
        equivalence_row,
        contradiction_row,
        x_pair,
        y_pair,
        z_pair,
        y_zero_normal,
        z_zero_normal,
        y_zero_coefficient,
        z_zero_coefficient,
        x_zero_coefficient,
    ) in cases:
        matrix, stretching, planar, normal = _residual_linear_system(records[orbit_index])
        assert len(normal) == 6
        y_zero = tuple(
            _zero_polynomial_variables(entry, frozenset(y_pair))
            for entry in matrix[equivalence_row]
        )
        y_terms = tuple(entry for entry in y_zero if entry)
        assert len(y_terms) == 1
        assert next(iter(y_terms[0].values())) == y_zero_coefficient
        assert next(iter(y_terms[0]))[y_zero_normal] == 1

        z_zero = tuple(
            _zero_polynomial_variables(entry, frozenset(z_pair))
            for entry in matrix[equivalence_row]
        )
        z_terms = tuple(entry for entry in z_zero if entry)
        assert len(z_terms) == 1
        assert next(iter(z_terms[0].values())) == z_zero_coefficient
        assert next(iter(z_terms[0]))[z_zero_normal] == 1

        both_zero = frozenset((*y_pair, *z_pair))
        assert all(not _zero_polynomial_variables(entry, both_zero) for entry in stretching)

        x_zero = tuple(
            _zero_polynomial_variables(entry, frozenset(x_pair))
            for entry in matrix[contradiction_row]
        )
        x_terms = tuple((column, entry) for column, entry in enumerate(x_zero) if entry)
        assert len(x_terms) == 1
        column, coefficient = x_terms[0]
        assert next(iter(coefficient.values())) == x_zero_coefficient
        assert next(iter(coefficient))[y_pair[1]] == 1
        forced = set(cast(tuple[Mode, ...], records[orbit_index]["forced_planar_modes"]))
        assert seven._canonical(planar[column][0]) in forced


def test_index_44_fitting_relations_and_sector_ranks_are_exact() -> None:
    record = _plane_records()[44]
    matrix, stretching, planar, normal = _residual_linear_system(record)
    assert len(matrix) == 24 and len(planar) == 20 and len(normal) == 8
    x_pair = frozenset((3, 4))
    y_pair = frozenset((2, 5))
    z_pair = frozenset((0, 7))
    assert sum(bool(_zero_polynomial_variables(entry, x_pair)) for entry in matrix[5]) == 1
    assert sum(bool(_zero_polynomial_variables(entry, x_pair)) for entry in matrix[8]) == 1
    assert sum(bool(_zero_polynomial_variables(entry, z_pair)) for entry in matrix[5]) == 1
    assert sum(bool(_zero_polynomial_variables(entry, y_pair)) for entry in matrix[8]) == 1
    x_y_z_zero = frozenset((*x_pair, *y_pair, *z_pair))
    reduced_row_zero = tuple(_zero_polynomial_variables(entry, x_y_z_zero) for entry in matrix[0])
    assert sum(bool(entry) for entry in reduced_row_zero) == 1
    assert next(iter(next(entry for entry in reduced_row_zero if entry)))[6] == 1
    assert all(not _zero_polynomial_variables(entry, frozenset(range(8))) for entry in stretching)
    coordinate_axes = (6, 9, 10, 13)
    assert all(all(not row[column] for row in matrix) for column in coordinate_axes)
    fifth_kernel: list[Polynomial] = [{} for _ in range(20)]
    fifth_kernel[5] = _monomial((1, 0, 0, 0, 0, 0, 0, 0), -1)
    fifth_kernel[7] = _monomial((0, 0, 1, 0, 0, 0, 0, 0), -1)
    fifth_kernel[12] = _monomial((0, 0, 0, 0, 0, 1, 0, 0))
    fifth_kernel[14] = _monomial((0, 0, 0, 0, 0, 0, 0, 1))
    assert all(not entry for entry in _polynomial_matrix_vector(matrix, tuple(fifth_kernel)))
    columns = (0, 1, 2, 3, 4, 5, 7, 8, 11, 12, 15, 16, 17, 18, 19)
    first_rows = (0, 1, 2, 3, 5, 6, 7, 10, 11, 12, 13, 14, 15, 17, 19)
    second_rows = (1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 19)
    first_minor = _polynomial_determinant(
        tuple(tuple(matrix[row][column] for column in columns) for row in first_rows),
        8,
    )
    second_minor = _polynomial_determinant(
        tuple(tuple(matrix[row][column] for column in columns) for row in second_rows),
        8,
    )
    first_base = _monomial((0, 0, 1, 0, 1, 4, 0, 7))
    first_core = _polynomial_add(
        _monomial((0, 0, 0, 0, 0, 0, 2, 0), 85),
        _monomial((0, 0, 0, 0, 0, 1, 0, 1), 152),
    )
    assert first_minor == _polynomial_scale(
        _polynomial_multiply(first_base, first_core),
        17_116_895_955_581_678_282_342_400,
    )
    second_base = _monomial((0, 0, 1, 0, 1, 4, 1, 6))
    second_core = _polynomial_add(
        _monomial((0, 0, 0, 0, 2, 0, 0, 0), 5),
        _monomial((0, 0, 1, 0, 0, 0, 0, 1), 7),
    )
    assert second_minor == _polynomial_scale(
        _polynomial_multiply(second_base, second_core),
        -166_278_417_854_222_017_599_897_600,
    )

    rational_values = tuple(map(Fraction, (2, 3, 5, 7, 11, 13, 17, 19)))
    evaluated = tuple(
        tuple(
            sum(
                (
                    coefficient
                    * prod(
                        value**exponent
                        for value, exponent in zip(rational_values, monomial, strict=True)
                    )
                    for monomial, coefficient in entry.items()
                ),
                start=Fraction(0),
            )
            for entry in row
        )
        for row in matrix
    )
    forced_modes = set(cast(tuple[Mode, ...], record["forced_planar_modes"]))
    forced_columns = tuple(
        column
        for column, (mode, _polarization) in enumerate(planar)
        if seven._canonical(mode) in forced_modes
    )
    assert forced_columns == (0, 1, 2, 3, 4, 8, 11, 15, 16, 17, 18, 19)
    assert _rational_rank(evaluated) == 15
    assert all(
        _rational_rank(
            tuple(
                tuple(entry for column, entry in enumerate(row) if column != forced_column)
                for row in evaluated
            )
        )
        == 14
        for forced_column in forced_columns
    )

    rho: Laurent = {0: (Fraction(0), Fraction(1))}
    one: Laurent = {0: (Fraction(1), Fraction(0))}
    t: Laurent = {1: (Fraction(1), Fraction(0))}
    z: Laurent = {-1: (Fraction(-5, 7), Fraction(0))}
    normal_images = (z, rho, t, one, one, t, rho, z)
    laurent_matrix = tuple(
        tuple(_polynomial_to_laurent(entry, normal_images) for entry in row) for row in matrix
    )
    positive_modes = tuple(sorted(cast(Support, record["support"])))
    positive_positions = {mode: position for position, mode in enumerate(positive_modes)}

    def sector_matrix(sign: int) -> tuple[tuple[Laurent, ...], ...]:
        rows: list[tuple[Laurent, ...]] = []
        for row in laurent_matrix:
            result: list[Laurent] = [{} for _ in positive_modes]
            for column, entry in enumerate(row):
                mode = planar[column][0]
                representative = seven._canonical(mode)
                scalar = 1 if mode == representative else sign
                position = positive_positions[representative]
                result[position] = _laurent_add(
                    result[position],
                    _laurent_scale(entry, (Fraction(scalar), Fraction(0))),
                )
            rows.append(tuple(result))
        return tuple(rows)

    real_matrix = sector_matrix(1)
    imaginary_matrix = sector_matrix(-1)
    real_kernels = (
        tuple(one if column == 0 else {} for column in range(10)),
        tuple(one if column == 3 else {} for column in range(10)),
    )
    imaginary_kernels: tuple[tuple[Laurent, ...], ...] = (
        *real_kernels,
        (
            {},
            {},
            {2: (Fraction(-7, 5), Fraction(0))},
            {},
            one,
            {},
            {},
            {},
            {},
            {},
        ),
    )
    assert all(
        all(not entry for entry in _laurent_matrix_vector(real_matrix, kernel))
        for kernel in real_kernels
    )
    assert all(
        all(not entry for entry in _laurent_matrix_vector(imaginary_matrix, kernel))
        for kernel in imaginary_kernels
    )

    real_rows = (0, 2, 3, 5, 6, 7, 10, 11)
    real_columns = (1, 2, 4, 5, 6, 7, 8, 9)
    real_minor = _laurent_determinant(
        tuple(tuple(real_matrix[row][column] for column in real_columns) for row in real_rows)
    )
    assert real_minor == {-1: (Fraction(-206_561_083_392_000_000, 343), Fraction(0))}
    imaginary_rows = (0, 2, 3, 5, 6, 7, 11)
    imaginary_columns = (1, 2, 5, 6, 7, 8, 9)
    imaginary_minor = _laurent_determinant(
        tuple(
            tuple(imaginary_matrix[row][column] for column in imaginary_columns)
            for row in imaginary_rows
        )
    )
    coefficient = Fraction(101_921_587_200_000, 343)
    assert imaginary_minor == {
        -3: (Fraction(0), 5 * coefficient),
        -1: (Fraction(0), 7 * coefficient),
    }
    assert tuple(
        position for position, mode in enumerate(positive_modes) if mode in forced_modes
    ) == (1, 5, 6, 7, 8, 9)
    forced_positive = (1, 5, 6, 7, 8, 9)
    assert all(
        all(not kernel[position] for position in forced_positive)
        for kernel in (*real_kernels, *imaginary_kernels)
    )


def test_index_17_plane_tensor_has_an_exact_nonzero_stretching_field() -> None:
    support = CASE_17_MODES
    assert support == cast(Support, _plane_records()[17]["support"])
    normal, _forced, variables, vectors = _plane_restriction_data(support)
    assert normal == (1, 0, 0)
    coordinates = _case_17_plane_coordinates(variables)
    absent = tuple(sorted(seven._absent_set(seven._signed_support(support))))
    rows = tuple(
        _evaluate_gaussian_terms(
            seven._derivative_polynomial(output, output_vector, variables, vectors),
            coordinates,
        )
        for output in absent
        for output_vector in (
            seven._cross(normal, seven._canonical(output)),
            normal,
        )
    )
    assert len(absent) == 60
    assert len(rows) == 120
    assert all(row == nine.ZERO for row in rows)
    stretching = _evaluate_gaussian_terms(
        seven._stretching_polynomial(variables, vectors), coordinates
    )
    assert stretching == (Fraction(0), Fraction(-71, 22))
    assert all(
        CASE_17_PLANAR[index] != 0 or CASE_17_NORMAL[index] != 0
        for index in range(len(CASE_17_MODES))
    )


def test_index_17_cartesian_reconstruction_and_occupied_direction_are_exact() -> None:
    field = _case_17_field()
    support = frozenset(field)
    expected_support = seven._signed_support(CASE_17_MODES)
    assert support == expected_support
    assert len(field) == 20
    assert five._rank_of_support(CASE_17_MODES) == 2
    assert all(mode[0] == 0 for mode in support)
    assert all(value != nine.ZERO_VECTOR for value in field.values())
    assert all(
        nine._vdot(nine._mode_vector(mode), value) == nine.ZERO
        and field[nine._mode_negate(mode)] == nine._vconjugate(value)
        for mode, value in field.items()
    )

    absent = nine._actual_absent(support)
    stripped_rows = tuple(
        nine._stripped_outer_row(field, output, nine._mode_vector(basis))
        for output in absent
        for basis in nine._transverse_basis(output)
    )
    physical_rows = tuple(
        nine._physical_derivative(
            field,
            nine._hermitian_direction(output, basis, quadrature),
        )
        for output in absent
        if output > nine.ZERO_MODE
        for basis in nine._transverse_basis(output)
        for quadrature in range(2)
    )
    assert len(absent) == 60
    assert len(stripped_rows) == len(physical_rows) == 120
    assert all(row == nine.ZERO for row in stripped_rows)
    assert all(row == nine.ZERO for row in physical_rows)
    assert nine._stripped_stretching(field) == (
        Fraction(0),
        Fraction(-71, 22),
    )
    assert nine._physical_stretching(field) == (
        Fraction(71, 22),
        Fraction(0),
    )

    occupied_mode: Mode = (0, 1, 0)
    occupied_basis: Mode = (0, 0, 1)
    assert occupied_basis in nine._transverse_basis(occupied_mode)
    direction = nine._hermitian_direction(occupied_mode, occupied_basis, 1)
    derivative_stretching = nine._physical_derivative(field, direction)
    derivative_enstrophy = nine._real_inner(nine._curl(field), nine._curl(direction))
    derivative_dissipation = nine._gscale(
        nine._real_inner(
            nine._curl(direction),
            nine._curl(nine._laplacian(field)),
        ),
        2,
    )
    assert (
        derivative_enstrophy,
        derivative_dissipation,
        derivative_stretching,
    ) == (
        nine.ZERO,
        nine.ZERO,
        (Fraction(-71, 22), Fraction(0)),
    )


def test_improper_cube_symmetries_add_no_hermitian_support_orbits() -> None:
    proper = five._proper_cube_rotations()
    improper = tuple(_matrix_negate(rotation) for rotation in proper)
    assert len(proper) == len(improper) == 24
    assert {five._determinant(rotation) for rotation in proper} == {1}
    assert {five._determinant(rotation) for rotation in improper} == {-1}
    for support in _rank_two_supports():
        proper_images = {_support_image(rotation, support) for rotation in proper}
        improper_images = {_support_image(rotation, support) for rotation in improper}
        assert proper_images == improper_images
        for proper_rotation, improper_rotation in zip(proper, improper, strict=True):
            assert _support_image(proper_rotation, support) == _support_image(
                improper_rotation, support
            )


def test_proof_records_the_reduction_and_its_boundary() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "u_k=A_k(n\\times k)+B_k n",
        "2  stretching-identically-zero",
        "51  propagation-kills-S",
        "8, 17, 34, 44, 49",
        "12-point ladder",
        "proper and improper",
        PLANE_CERTIFICATE_SHA256,
        "57 of the 58",
        "36 xX y^2 Y^2 S",
        "119 |w|^2=152 |x|^2",
        "S=71/22",
        "DS(h)=-71/22",
        "2D3C",
        "not a proof of the Clay",
    )
    assert all(phrase in text for phrase in required)
