from __future__ import annotations

from fractions import Fraction
from itertools import combinations_with_replacement, product
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "single-triad-stationarity-obstruction.md"
)
README_PATH = Path(__file__).resolve().parents[1] / "README.md"
JOURNAL_PATH = Path(__file__).resolve().parents[1] / "research" / "journal.md"

type Mode = tuple[int, int, int]
type RationalVector = tuple[Fraction, Fraction, Fraction]
type ExactComplex = tuple[Fraction, Fraction]
type ExactVector = tuple[ExactComplex, ExactComplex, ExactComplex]
type ExactField = dict[Mode, ExactVector]
type ModePair = tuple[Mode, Mode]
type HelicityPair = tuple[Fraction, Fraction]
type RationalMatrix = tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]
type OuterCovectorTable = tuple[
    tuple[Fraction, Fraction, Fraction, Fraction],
    tuple[Fraction, Fraction, Fraction, Fraction],
]

ZERO = Fraction(0)
ZERO_COMPLEX: ExactComplex = (ZERO, ZERO)
ONE_COMPLEX: ExactComplex = (Fraction(1), ZERO)
IMAGINARY_UNIT: ExactComplex = (ZERO, Fraction(1))


def _complex_add(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] + right[0], left[1] + right[1]


def _complex_subtract(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] - right[0], left[1] - right[1]


def _complex_multiply(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] * right[0] - left[1] * right[1], (left[0] * right[1] + left[1] * right[0])


def _complex_scale(value: ExactComplex, scalar: Fraction) -> ExactComplex:
    return scalar * value[0], scalar * value[1]


def _complex_conjugate(value: ExactComplex) -> ExactComplex:
    return value[0], -value[1]


def _complex_cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _complex_subtract(
            _complex_multiply(left[1], right[2]),
            _complex_multiply(left[2], right[1]),
        ),
        _complex_subtract(
            _complex_multiply(left[2], right[0]),
            _complex_multiply(left[0], right[2]),
        ),
        _complex_subtract(
            _complex_multiply(left[0], right[1]),
            _complex_multiply(left[1], right[0]),
        ),
    )


def _complex_dot(left: ExactVector, right: ExactVector) -> ExactComplex:
    result = ZERO_COMPLEX
    for left_component, right_component in zip(left, right, strict=True):
        result = _complex_add(
            result,
            _complex_multiply(left_component, right_component),
        )
    return result


def _rational_cross(left: RationalVector, right: RationalVector) -> RationalVector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _rational_dot(left: RationalVector, right: RationalVector) -> Fraction:
    return sum(
        (
            left_component * right_component
            for left_component, right_component in zip(left, right, strict=True)
        ),
        start=ZERO,
    )


def _exact_vector(value: RationalVector) -> ExactVector:
    return (
        (value[0], ZERO),
        (value[1], ZERO),
        (value[2], ZERO),
    )


def _vector_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _complex_add(left[0], right[0]),
        _complex_add(left[1], right[1]),
        _complex_add(left[2], right[2]),
    )


def _vector_scale(value: ExactVector, scalar: ExactComplex) -> ExactVector:
    return (
        _complex_multiply(scalar, value[0]),
        _complex_multiply(scalar, value[1]),
        _complex_multiply(scalar, value[2]),
    )


def _vector_conjugate(value: ExactVector) -> ExactVector:
    return (
        _complex_conjugate(value[0]),
        _complex_conjugate(value[1]),
        _complex_conjugate(value[2]),
    )


def _vector_is_zero(value: ExactVector) -> bool:
    return value == (ZERO_COMPLEX, ZERO_COMPLEX, ZERO_COMPLEX)


def _field_add_mode(field: ExactField, mode: Mode, value: ExactVector) -> None:
    combined = _vector_add(
        field.get(mode, (ZERO_COMPLEX, ZERO_COMPLEX, ZERO_COMPLEX)),
        value,
    )
    if _vector_is_zero(combined):
        field.pop(mode, None)
    else:
        field[mode] = combined


def _set_hermitian_mode(field: ExactField, mode: Mode, value: ExactVector) -> None:
    field[mode] = value
    field[_negate_mode(mode)] = _vector_conjugate(value)


def _field_add(left: ExactField, right: ExactField) -> ExactField:
    result = dict(left)
    for mode, value in right.items():
        _field_add_mode(result, mode, value)
    return result


def _field_scale(field: ExactField, scalar: ExactComplex) -> ExactField:
    return {
        mode: scaled
        for mode, value in field.items()
        if not _vector_is_zero(scaled := _vector_scale(value, scalar))
    }


def _rational_mode(mode: Mode) -> RationalVector:
    return Fraction(mode[0]), Fraction(mode[1]), Fraction(mode[2])


def _mode_cross(mode: Mode, value: ExactVector) -> ExactVector:
    wave = _exact_vector(_rational_mode(mode))
    return _vector_scale(_complex_cross(wave, value), IMAGINARY_UNIT)


def _field_curl(field: ExactField) -> ExactField:
    return {
        mode: curled
        for mode, value in field.items()
        if not _vector_is_zero(curled := _mode_cross(mode, value))
    }


def _field_cross_convolution(left: ExactField, right: ExactField) -> ExactField:
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            _field_add_mode(
                result,
                _add_modes(left_mode, right_mode),
                _complex_cross(left_value, right_value),
            )
    return result


def _project_mode(mode: Mode, value: ExactVector) -> ExactVector:
    if mode == (0, 0, 0):
        return value
    wave = _exact_vector(_rational_mode(mode))
    wave_squared = Fraction(sum(component * component for component in mode))
    longitudinal = _complex_dot(wave, value)
    correction = (
        _complex_scale(longitudinal, Fraction(mode[0], wave_squared)),
        _complex_scale(longitudinal, Fraction(mode[1], wave_squared)),
        _complex_scale(longitudinal, Fraction(mode[2], wave_squared)),
    )
    return (
        _complex_subtract(value[0], correction[0]),
        _complex_subtract(value[1], correction[1]),
        _complex_subtract(value[2], correction[2]),
    )


def _project_field(field: ExactField) -> ExactField:
    return {
        mode: projected
        for mode, value in field.items()
        if not _vector_is_zero(projected := _project_mode(mode, value))
    }


def _nonlinear(field: ExactField) -> ExactField:
    return _project_field(_field_cross_convolution(field, _field_curl(field)))


def _linearized_nonlinear(field: ExactField, direction: ExactField) -> ExactField:
    return _project_field(
        _field_add(
            _field_cross_convolution(direction, _field_curl(field)),
            _field_cross_convolution(field, _field_curl(direction)),
        )
    )


def _field_inner(left: ExactField, right: ExactField) -> ExactComplex:
    result = ZERO_COMPLEX
    for mode, left_value in left.items():
        right_value = right.get(mode)
        if right_value is not None:
            result = _complex_add(
                result,
                _complex_dot(_vector_conjugate(left_value), right_value),
            )
    return result


def _enstrophy_inner(left: ExactField, right: ExactField) -> ExactComplex:
    return _field_inner(_field_curl(left), _field_curl(right))


def _stretching(field: ExactField) -> ExactComplex:
    return _enstrophy_inner(field, _nonlinear(field))


def _stretching_derivative(field: ExactField, direction: ExactField) -> ExactComplex:
    return _complex_add(
        _enstrophy_inner(direction, _nonlinear(field)),
        _enstrophy_inner(field, _linearized_nonlinear(field, direction)),
    )


def _direction_field(
    mode: Mode,
    vector: ExactVector,
    phase: ExactComplex,
) -> ExactField:
    direction: ExactField = {}
    _set_hermitian_mode(direction, mode, _vector_scale(vector, phase))
    return direction


def _integer_transverse_basis(mode: Mode) -> tuple[ExactVector, ExactVector]:
    rational_mode = _rational_mode(mode)
    reference: RationalVector = (
        (ZERO, Fraction(1), ZERO) if mode[1:] == (0, 0) else (Fraction(1), ZERO, ZERO)
    )
    first = _rational_cross(reference, rational_mode)
    second = _rational_cross(rational_mode, first)
    assert _rational_dot(rational_mode, first) == 0
    assert _rational_dot(rational_mode, second) == 0
    assert _rational_dot(first, second) == 0
    return _exact_vector(first), _exact_vector(second)


def _scaled_helical_vector(
    unit_wave: RationalVector,
    normal: RationalVector,
    helicity: int,
) -> ExactVector:
    tangent = _rational_cross(normal, unit_wave)
    return (
        (tangent[0], Fraction(helicity) * normal[0]),
        (tangent[1], Fraction(helicity) * normal[1]),
        (tangent[2], Fraction(helicity) * normal[2]),
    )


def _add_modes(left: Mode, right: Mode) -> Mode:
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
    )


def _negate_mode(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _canonical_pair(left: Mode, right: Mode) -> ModePair:
    return (left, right) if left <= right else (right, left)


def _pair_representations(support: set[Mode], target: Mode) -> set[ModePair]:
    return {
        _canonical_pair(left, right)
        for left, right in combinations_with_replacement(sorted(support), 2)
        if _add_modes(left, right) == target
    }


def _single_triad_field() -> ExactField:
    normal: RationalVector = (ZERO, ZERO, Fraction(1))
    waves: tuple[Mode, Mode, Mode] = (
        (3, 0, 0),
        (0, 4, 0),
        (-3, -4, 0),
    )
    lengths = (Fraction(3), Fraction(4), Fraction(5))
    helicities = (1, 1, -1)
    phases = (
        ONE_COMPLEX,
        ONE_COMPLEX,
        _complex_scale(IMAGINARY_UNIT, Fraction(-1)),
    )
    field: ExactField = {}
    for mode, length, helicity, phase in zip(
        waves,
        lengths,
        helicities,
        phases,
        strict=True,
    ):
        unit_wave: RationalVector = (
            Fraction(mode[0], length),
            Fraction(mode[1], length),
            Fraction(mode[2], length),
        )
        coefficient = _vector_scale(
            _scaled_helical_vector(unit_wave, normal, helicity),
            phase,
        )
        _set_hermitian_mode(field, mode, coefficient)
    return field


def _outer_helicity_factors(
    first_eigenvalue: Fraction,
    second_eigenvalue: Fraction,
    outer_length: Fraction,
) -> tuple[Fraction, Fraction]:
    positive_outer = (
        (first_eigenvalue - second_eigenvalue)
        * (second_eigenvalue - outer_length)
        * (outer_length - first_eigenvalue)
    )
    negative_outer = (
        (first_eigenvalue - second_eigenvalue)
        * (second_eigenvalue + outer_length)
        * (-outer_length - first_eigenvalue)
    )
    return positive_outer, negative_outer


def _exceptional_pairs(outer_length: Fraction) -> set[tuple[Fraction, Fraction]]:
    candidates = {
        -outer_length,
        outer_length,
        Fraction(-7, 5),
        Fraction(0),
        Fraction(11, 6),
    }
    return {
        (first, second)
        for first, second in product(candidates, repeat=2)
        if first != second and _outer_helicity_factors(first, second, outer_length) == (ZERO, ZERO)
    }


def _outer_factor(first: Fraction, second: Fraction, outer: Fraction) -> Fraction:
    return (first + second + outer) * (first - second) * (second - outer) * (outer - first)


def _mixed_outer_covector_table(
    first_length: Fraction,
    second_length: Fraction,
    outer_length: Fraction,
) -> OuterCovectorTable:
    first_positive_second_positive = _outer_factor(
        first_length,
        second_length,
        outer_length,
    )
    first_positive_second_negative = _outer_factor(
        first_length,
        -second_length,
        outer_length,
    )
    first_negative_second_positive = _outer_factor(
        -first_length,
        second_length,
        outer_length,
    )
    first_negative_second_negative = _outer_factor(
        -first_length,
        -second_length,
        outer_length,
    )
    return (
        (
            first_positive_second_positive,
            first_positive_second_negative,
            first_negative_second_positive,
            first_negative_second_negative,
        ),
        (
            first_negative_second_negative,
            first_negative_second_positive,
            first_positive_second_negative,
            first_positive_second_positive,
        ),
    )


def _fixed_first_matrix(
    table: OuterCovectorTable,
    first_coefficients: HelicityPair,
) -> RationalMatrix:
    positive, negative = first_coefficients
    return (
        (
            table[0][0] * positive + table[0][2] * negative,
            table[0][1] * positive + table[0][3] * negative,
        ),
        (
            table[1][0] * positive + table[1][2] * negative,
            table[1][1] * positive + table[1][3] * negative,
        ),
    )


def _fixed_second_matrix(
    table: OuterCovectorTable,
    second_coefficients: HelicityPair,
) -> RationalMatrix:
    positive, negative = second_coefficients
    return (
        (
            table[0][0] * positive + table[0][1] * negative,
            table[0][2] * positive + table[0][3] * negative,
        ),
        (
            table[1][0] * positive + table[1][1] * negative,
            table[1][2] * positive + table[1][3] * negative,
        ),
    )


def _matrix_determinant(matrix: RationalMatrix) -> Fraction:
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def _complex_rank(matrix: RationalMatrix) -> int:
    if matrix == ((ZERO, ZERO), (ZERO, ZERO)):
        return 0
    if _matrix_determinant(matrix) == 0:
        return 1
    return 2


def _complex_and_real_rank(matrix: RationalMatrix) -> tuple[int, int]:
    complex_rank = _complex_rank(matrix)
    return complex_rank, 2 * complex_rank


def _unit_wave(mode: Mode, length: Fraction) -> RationalVector:
    return (
        Fraction(mode[0]) / length,
        Fraction(mode[1]) / length,
        Fraction(mode[2]) / length,
    )


def _corner_planarity_line(corner: Mode, face: Mode) -> RationalVector:
    return (
        Fraction(3 * face[0] - 2 * corner[0]),
        Fraction(3 * face[1] - 2 * corner[1]),
        Fraction(3 * face[2] - 2 * corner[2]),
    )


def _oracle_mixed_outer_covector_table(
    first_mode: Mode,
    first_length: Fraction,
    second_mode: Mode,
    second_length: Fraction,
    outer_length: Fraction,
) -> OuterCovectorTable:
    first_wave = _rational_mode(first_mode)
    second_wave = _rational_mode(second_mode)
    cross = _rational_cross(first_wave, second_wave)
    assert cross[0] == cross[1] == ZERO
    normal: RationalVector = (ZERO, ZERO, Fraction(1 if cross[2] > 0 else -1))
    oriented_area = _rational_dot(normal, cross)
    outer_mode = _add_modes(first_mode, _negate_mode(second_mode))
    common_factor = -2 * oriented_area / (first_length * second_length * outer_length)
    helicity_pairs = ((1, 1), (1, -1), (-1, 1), (-1, -1))
    rows: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []

    for outer_helicity in (1, -1):
        row: list[Fraction] = []
        outer_vector = _scaled_helical_vector(
            _unit_wave(outer_mode, outer_length),
            normal,
            outer_helicity,
        )
        for first_helicity, second_helicity in helicity_pairs:
            field: ExactField = {}
            _set_hermitian_mode(
                field,
                first_mode,
                _scaled_helical_vector(
                    _unit_wave(first_mode, first_length),
                    normal,
                    first_helicity,
                ),
            )
            _set_hermitian_mode(
                field,
                second_mode,
                _scaled_helical_vector(
                    _unit_wave(second_mode, second_length),
                    normal,
                    second_helicity,
                ),
            )
            real_derivative = _stretching_derivative(
                field,
                _direction_field(outer_mode, outer_vector, ONE_COMPLEX),
            )
            imaginary_derivative = _stretching_derivative(
                field,
                _direction_field(outer_mode, outer_vector, IMAGINARY_UNIT),
            )

            assert real_derivative == ZERO_COMPLEX
            assert imaginary_derivative[1] == ZERO
            row.append(imaginary_derivative[0] / common_factor)
        rows.append((row[0], row[1], row[2], row[3]))

    return rows[0], rows[1]


def test_sparse_convolution_derives_single_triad_outer_obstruction() -> None:
    field = _single_triad_field()
    nonlinear = _nonlinear(field)
    stretching = _stretching(field)
    expected_eigenvalues = {
        (3, 0, 0): Fraction(3),
        (0, 4, 0): Fraction(4),
        (-3, -4, 0): Fraction(-5),
    }

    assert nonlinear[(3, -4, 0)] == (
        (ZERO, Fraction(-28, 25)),
        (ZERO, Fraction(-21, 25)),
        (Fraction(1), ZERO),
    )
    assert stretching == (Fraction(288, 5), ZERO)
    for mode, eigenvalue in expected_eigenvalues.items():
        assert _field_curl(field)[mode] == _vector_scale(
            field[mode],
            (eigenvalue, ZERO),
        )
        negative = _negate_mode(mode)
        assert _field_curl(field)[negative] == _vector_scale(
            field[negative],
            (eigenvalue, ZERO),
        )
    for mode, coefficient in nonlinear.items():
        rational_mode = _rational_mode(mode)
        assert _complex_dot(_exact_vector(rational_mode), coefficient) == ZERO_COMPLEX

    outer_mode = (3, -4, 0)
    outer_unit_wave: RationalVector = (Fraction(3, 5), Fraction(-4, 5), ZERO)
    normal: RationalVector = (ZERO, ZERO, Fraction(1))
    observed_derivatives: dict[tuple[int, ExactComplex], ExactComplex] = {}
    for helicity in (-1, 1):
        outer_helical = _scaled_helical_vector(outer_unit_wave, normal, helicity)
        for phase in (ONE_COMPLEX, IMAGINARY_UNIT):
            direction = _direction_field(outer_mode, outer_helical, phase)
            linearized = _linearized_nonlinear(field, direction)
            central_nonlinear_difference = _field_scale(
                _field_add(
                    _nonlinear(_field_add(field, direction)),
                    _field_scale(
                        _nonlinear(
                            _field_add(field, _field_scale(direction, (-Fraction(1), ZERO)))
                        ),
                        (-Fraction(1), ZERO),
                    ),
                ),
                (Fraction(1, 2), ZERO),
            )
            derivative = _stretching_derivative(field, direction)
            central_stretching_difference = _complex_scale(
                _complex_subtract(
                    _stretching(_field_add(field, direction)),
                    _stretching(_field_add(field, _field_scale(direction, (-Fraction(1), ZERO)))),
                ),
                Fraction(1, 2),
            )

            assert _nonlinear(direction) == {}
            assert linearized == central_nonlinear_difference
            assert derivative == central_stretching_difference
            observed_derivatives[(helicity, phase)] = derivative

    assert all(
        any(
            observed_derivatives[(helicity, phase)] != ZERO_COMPLEX
            for phase in (ONE_COMPLEX, IMAGINARY_UNIT)
        )
        for helicity in (-1, 1)
    )
    assert observed_derivatives == {
        (-1, ONE_COMPLEX): ZERO_COMPLEX,
        (-1, IMAGINARY_UNIT): (Fraction(-288, 5), ZERO),
        (1, ONE_COMPLEX): ZERO_COMPLEX,
        (1, IMAGINARY_UNIT): (Fraction(-48, 5), ZERO),
    }


def test_helical_geometry_and_vandermonde_are_derived_exactly() -> None:
    waves: tuple[Mode, Mode, Mode] = (
        (3, 0, 0),
        (0, 4, 0),
        (-3, -4, 0),
    )
    lengths = (Fraction(3), Fraction(4), Fraction(5))
    normal: RationalVector = (ZERO, ZERO, Fraction(1))
    rational_waves: tuple[RationalVector, RationalVector, RationalVector] = (
        (Fraction(3), ZERO, ZERO),
        (ZERO, Fraction(4), ZERO),
        (Fraction(-3), Fraction(-4), ZERO),
    )
    unit_waves: tuple[RationalVector, RationalVector, RationalVector] = (
        (
            rational_waves[0][0] / lengths[0],
            rational_waves[0][1] / lengths[0],
            rational_waves[0][2] / lengths[0],
        ),
        (
            rational_waves[1][0] / lengths[1],
            rational_waves[1][1] / lengths[1],
            rational_waves[1][2] / lengths[1],
        ),
        (
            rational_waves[2][0] / lengths[2],
            rational_waves[2][1] / lengths[2],
            rational_waves[2][2] / lengths[2],
        ),
    )
    oriented_area = _rational_dot(
        normal,
        _rational_cross(rational_waves[0], rational_waves[1]),
    )

    assert _add_modes(_add_modes(waves[0], waves[1]), waves[2]) == (0, 0, 0)
    assert tuple(_rational_dot(wave, wave) for wave in rational_waves) == tuple(
        length**2 for length in lengths
    )
    assert oriented_area == 12

    for helicities in product((-1, 1), repeat=3):
        helical_vectors = tuple(
            _scaled_helical_vector(unit_wave, normal, helicity)
            for unit_wave, helicity in zip(unit_waves, helicities, strict=True)
        )
        scaled_scalar_triple = _complex_dot(
            helical_vectors[0],
            _complex_cross(helical_vectors[1], helical_vectors[2]),
        )
        eigenvalues = tuple(
            Fraction(helicity) * length
            for helicity, length in zip(helicities, lengths, strict=True)
        )
        signed_perimeter = sum(eigenvalues, start=ZERO)
        expected_scaled_triple: ExactComplex = (
            ZERO,
            oriented_area * signed_perimeter / (lengths[0] * lengths[1] * lengths[2]),
        )
        first, second, third = eigenvalues
        cyclic_weight = (
            third**2 * (second - first) + first**2 * (third - second) + second**2 * (first - third)
        )
        vandermonde = (first - second) * (second - third) * (third - first)

        assert scaled_scalar_triple == expected_scaled_triple
        assert scaled_scalar_triple != ZERO_COMPLEX
        assert cyclic_weight == vandermonde
        assert vandermonde != 0
        assert scaled_scalar_triple[1] * cyclic_weight != 0


def test_single_triad_outer_differences_are_absent_and_uniquely_represented() -> None:
    first = (1, 0, 0)
    second = (0, 1, 0)
    third = (-1, -1, 0)
    triad = (first, second, third)
    support = set(triad) | {_negate_mode(mode) for mode in triad}
    differences = (
        (first, second),
        (second, third),
        (third, first),
    )

    for left, right in differences:
        difference = _add_modes(left, _negate_mode(right))
        expected = {_canonical_pair(left, _negate_mode(right))}

        assert difference not in support
        assert _pair_representations(support, difference) == expected


def test_two_unique_outer_equations_contradict_distinct_eigenvalues() -> None:
    first_outer_length = Fraction(3, 2)
    second_outer_length = Fraction(3, 2)
    first_pairs = _exceptional_pairs(first_outer_length)
    second_pairs = _exceptional_pairs(second_outer_length)
    joined_triples = {
        (first, shared, third)
        for first, shared in first_pairs
        for second_shared, third in second_pairs
        if shared == second_shared
    }

    assert first_pairs == {
        (-first_outer_length, first_outer_length),
        (first_outer_length, -first_outer_length),
    }
    assert joined_triples == {
        (-first_outer_length, first_outer_length, -first_outer_length),
        (first_outer_length, -first_outer_length, first_outer_length),
    }
    assert all(first == third for first, _, third in joined_triples)
    assert not any(len({first, second, third}) == 3 for first, second, third in joined_triples)

    unequal_length_triples = {
        (first, shared, third)
        for first, shared in _exceptional_pairs(Fraction(2))
        for second_shared, third in _exceptional_pairs(Fraction(3))
        if shared == second_shared
    }
    assert not unequal_length_triples


def test_sparse_convolution_derives_mixed_outer_covectors() -> None:
    representatives = (
        ((3, 0, 0), Fraction(3), (0, 4, 0), Fraction(4), Fraction(5)),
        ((8, 0, 0), Fraction(8), (4, 3, 0), Fraction(5), Fraction(5)),
        ((4, 3, 0), Fraction(5), (8, 0, 0), Fraction(8), Fraction(5)),
        ((3, 4, 0), Fraction(5), (3, -4, 0), Fraction(5), Fraction(8)),
    )

    for first_mode, first_length, second_mode, second_length, outer_length in representatives:
        assert _oracle_mixed_outer_covector_table(
            first_mode,
            first_length,
            second_mode,
            second_length,
            outer_length,
        ) == _mixed_outer_covector_table(first_length, second_length, outer_length)


def test_conjugated_positive_q_amplitudes_bind_to_outer_columns() -> None:
    normal: RationalVector = (ZERO, ZERO, Fraction(1))
    first_mode = (3, 0, 0)
    second_mode = (0, 4, 0)
    second_length = Fraction(4)
    negative_second_mode = _negate_mode(second_mode)
    positive_q_amplitude = (Fraction(2), Fraction(3))
    conjugated_positive_q_amplitude = _complex_conjugate(positive_q_amplitude)

    for helicity in (1, -1):
        positive_q_vector = _scaled_helical_vector(
            _unit_wave(second_mode, second_length),
            normal,
            helicity,
        )
        negative_q_basis_vector = _scaled_helical_vector(
            _unit_wave(negative_second_mode, second_length),
            normal,
            helicity,
        )
        conjugated_positive_q_vector = _vector_conjugate(positive_q_vector)
        reality_coefficient = _vector_conjugate(
            _vector_scale(positive_q_vector, positive_q_amplitude)
        )

        assert negative_q_basis_vector == _vector_scale(
            conjugated_positive_q_vector,
            (-Fraction(1), ZERO),
        )
        assert reality_coefficient == _vector_scale(
            negative_q_basis_vector,
            _complex_scale(conjugated_positive_q_amplitude, Fraction(-1)),
        )
        assert _mode_cross(negative_second_mode, negative_q_basis_vector) == _vector_scale(
            negative_q_basis_vector,
            (Fraction(helicity) * second_length, ZERO),
        )

    covectors = _oracle_mixed_outer_covector_table(
        first_mode,
        Fraction(3),
        second_mode,
        second_length,
        Fraction(5),
    )
    positive_positive = _outer_factor(Fraction(3), Fraction(4), Fraction(5))
    positive_negative = _outer_factor(Fraction(3), Fraction(-4), Fraction(5))
    negative_positive = _outer_factor(Fraction(-3), Fraction(4), Fraction(5))
    negative_negative = _outer_factor(Fraction(-3), Fraction(-4), Fraction(5))

    assert covectors == (
        (positive_positive, positive_negative, negative_positive, negative_negative),
        (negative_negative, negative_positive, positive_negative, positive_positive),
    )
    assert covectors[0] == (
        Fraction(24),
        Fraction(-504),
        Fraction(336),
        Fraction(144),
    )

    proof = " ".join(PROOF_PATH.read_text().split())
    required_bindings = (
        "v_hat(q)=b_+ h_q^+ + b_- h_q^-",
        "gamma=conjugate(b_+), delta=conjugate(b_-)",
        "h_(-q)^sigma=-conjugate(h_q^sigma)",
        "v_hat(-q)=-gamma h_(-q)^+ - delta h_(-q)^-",
    )
    for binding in required_bindings:
        assert binding in proof


def test_mixed_outer_determinants_and_all_length_branches_are_exact() -> None:
    nonplanar = (Fraction(1), Fraction(2))
    planar = (Fraction(1), Fraction(1))
    generic_table = _mixed_outer_covector_table(Fraction(3), Fraction(4), Fraction(5))
    fixed_first = _fixed_first_matrix(generic_table, nonplanar)
    fixed_second = _fixed_second_matrix(generic_table, nonplanar)

    assert _matrix_determinant(fixed_first) == (
        4
        * Fraction(3) ** 2
        * Fraction(4)
        * Fraction(5)
        * (Fraction(3) ** 2 - Fraction(4) ** 2)
        * (Fraction(3) ** 2 - Fraction(5) ** 2)
        * (nonplanar[0] - nonplanar[1]) ** 2
    )
    assert _matrix_determinant(fixed_second) == (
        4
        * Fraction(3)
        * Fraction(4) ** 2
        * Fraction(5)
        * (Fraction(3) ** 2 - Fraction(4) ** 2)
        * (Fraction(5) ** 2 - Fraction(4) ** 2)
        * (nonplanar[0] - nonplanar[1]) ** 2
    )
    assert _complex_and_real_rank(fixed_first) == (2, 4)
    assert _complex_and_real_rank(fixed_second) == (2, 4)
    assert _complex_and_real_rank(_fixed_first_matrix(generic_table, planar)) == (1, 2)
    assert _complex_and_real_rank(_fixed_second_matrix(generic_table, planar)) == (1, 2)
    assert (
        _fixed_first_matrix(generic_table, planar)[0][0]
        == -_fixed_first_matrix(
            generic_table,
            planar,
        )[0][1]
    )

    second_equals_outer = _mixed_outer_covector_table(
        Fraction(8),
        Fraction(5),
        Fraction(5),
    )
    assert _complex_and_real_rank(_fixed_first_matrix(second_equals_outer, nonplanar)) == (2, 4)
    assert _complex_and_real_rank(_fixed_first_matrix(second_equals_outer, planar)) == (0, 0)
    assert _complex_and_real_rank(_fixed_second_matrix(second_equals_outer, nonplanar)) == (1, 2)
    assert _complex_and_real_rank(_fixed_second_matrix(second_equals_outer, planar)) == (1, 2)

    first_equals_outer = _mixed_outer_covector_table(
        Fraction(5),
        Fraction(8),
        Fraction(5),
    )
    assert _complex_and_real_rank(_fixed_first_matrix(first_equals_outer, nonplanar)) == (1, 2)
    assert _complex_and_real_rank(_fixed_first_matrix(first_equals_outer, planar)) == (1, 2)
    assert _complex_and_real_rank(_fixed_second_matrix(first_equals_outer, nonplanar)) == (2, 4)
    assert _complex_and_real_rank(_fixed_second_matrix(first_equals_outer, planar)) == (0, 0)

    equal_inputs = _mixed_outer_covector_table(Fraction(5), Fraction(5), Fraction(8))
    assert _complex_and_real_rank(_fixed_first_matrix(equal_inputs, nonplanar)) == (1, 2)
    assert _complex_and_real_rank(_fixed_first_matrix(equal_inputs, planar)) == (1, 2)
    assert _complex_and_real_rank(_fixed_second_matrix(equal_inputs, nonplanar)) == (1, 2)
    assert _complex_and_real_rank(_fixed_second_matrix(equal_inputs, planar)) == (1, 2)
    assert _fixed_first_matrix(equal_inputs, nonplanar) == (
        (Fraction(6240), Fraction(-3120)),
        (Fraction(-6240), Fraction(3120)),
    )

    equal_shell = _mixed_outer_covector_table(Fraction(1), Fraction(1), Fraction(1))
    assert equal_shell == ((ZERO, ZERO, ZERO, ZERO), (ZERO, ZERO, ZERO, ZERO))
    assert _complex_and_real_rank(_fixed_first_matrix(equal_shell, nonplanar)) == (0, 0)
    assert _complex_and_real_rank(_fixed_second_matrix(equal_shell, nonplanar)) == (0, 0)


def test_equal_shell_mixed_outer_block_vanishes_in_cartesian_coordinates() -> None:
    first_mode = (1, 1, 0)
    second_mode = (1, 0, 1)
    outer_mode = _add_modes(first_mode, _negate_mode(second_mode))

    for first_vector in _integer_transverse_basis(first_mode):
        for second_vector in _integer_transverse_basis(second_mode):
            for first_phase, second_phase in product(
                (ONE_COMPLEX, IMAGINARY_UNIT),
                repeat=2,
            ):
                field: ExactField = {}
                _set_hermitian_mode(
                    field,
                    first_mode,
                    _vector_scale(first_vector, first_phase),
                )
                _set_hermitian_mode(
                    field,
                    second_mode,
                    _vector_scale(second_vector, second_phase),
                )
                for outer_vector in _integer_transverse_basis(outer_mode):
                    for outer_phase in (ONE_COMPLEX, IMAGINARY_UNIT):
                        direction = _direction_field(outer_mode, outer_vector, outer_phase)
                        assert _stretching_derivative(field, direction) == ZERO_COMPLEX


def test_bandwidth_one_corner_pairs_have_distinct_planarity_lines() -> None:
    coordinates = (-1, 0, 1)
    support: set[Mode] = {
        (first, second, third)
        for first in coordinates
        for second in coordinates
        for third in coordinates
        if (first, second, third) != (0, 0, 0)
    }
    generated = {_add_modes(left, right) for left in support for right in support}
    unique_outer_modes = {
        target: representations
        for target in generated
        if tuple(sorted(abs(component) for component in target)) == (1, 2, 2)
        if len(representations := _pair_representations(support, target)) == 1
    }

    assert len(unique_outer_modes) == 24
    for target, representations in unique_outer_modes.items():
        first, second = next(iter(representations))
        absolute_types = {
            tuple(sorted(abs(component) for component in first)),
            tuple(sorted(abs(component) for component in second)),
        }
        assert absolute_types == {(0, 1, 1), (1, 1, 1)}
        assert _add_modes(first, second) == target

    corners = {mode for mode in support if all(abs(component) == 1 for component in mode)}
    for corner in corners:
        adjacent_faces: tuple[Mode, Mode, Mode] = (
            (0, corner[1], corner[2]),
            (corner[0], 0, corner[2]),
            (corner[0], corner[1], 0),
        )
        corner_lines: tuple[RationalVector, RationalVector, RationalVector] = (
            _corner_planarity_line(corner, adjacent_faces[0]),
            _corner_planarity_line(corner, adjacent_faces[1]),
            _corner_planarity_line(corner, adjacent_faces[2]),
        )
        for line in corner_lines:
            assert _rational_dot(_rational_mode(corner), line) == ZERO
        for first_line, second_line in combinations_with_replacement(corner_lines, 2):
            if first_line != second_line:
                assert _rational_cross(first_line, second_line) != (ZERO, ZERO, ZERO)


def test_self_interaction_is_removed_by_leray_projection_exactly() -> None:
    wave: RationalVector = (Fraction(2), Fraction(-1), Fraction(3))
    coefficient: RationalVector = (Fraction(1), Fraction(2), ZERO)
    doubled_wave: RationalVector = (
        2 * wave[0],
        2 * wave[1],
        2 * wave[2],
    )
    self_interaction = _rational_cross(
        coefficient,
        _rational_cross(wave, coefficient),
    )
    wave_squared = _rational_dot(doubled_wave, doubled_wave)
    projection_coefficient = _rational_dot(doubled_wave, self_interaction) / wave_squared
    projected: RationalVector = (
        self_interaction[0] - projection_coefficient * doubled_wave[0],
        self_interaction[1] - projection_coefficient * doubled_wave[1],
        self_interaction[2] - projection_coefficient * doubled_wave[2],
    )

    assert _rational_dot(wave, coefficient) == 0
    assert self_interaction == (5 * wave[0], 5 * wave[1], 5 * wave[2])
    assert projected == (ZERO, ZERO, ZERO)


def test_exact_beltrami_face_defeats_outermost_support_induction() -> None:
    normal: RationalVector = (ZERO, ZERO, Fraction(1))
    first_face_mode = (3, 4, 0)
    second_face_mode = (3, -4, 0)
    face_modes = (first_face_mode, second_face_mode)
    face_field: ExactField = {}
    for mode, phase in zip(face_modes, (ONE_COMPLEX, IMAGINARY_UNIT), strict=True):
        unit_wave: RationalVector = (
            Fraction(mode[0], 5),
            Fraction(mode[1], 5),
            ZERO,
        )
        _set_hermitian_mode(
            face_field,
            mode,
            _vector_scale(
                _scaled_helical_vector(unit_wave, normal, 1),
                phase,
            ),
        )

    assert _field_curl(face_field) == _field_scale(face_field, (Fraction(5), ZERO))
    assert _nonlinear(face_field) == {}
    assert _stretching(face_field) == ZERO_COMPLEX

    generated_face_modes = {
        _add_modes(left, right)
        for left in face_field
        for right in face_field
        if _add_modes(left, right) != (0, 0, 0)
    }
    tested_face_directions = 0
    for mode in generated_face_modes:
        for vector in _integer_transverse_basis(mode):
            for phase in (ONE_COMPLEX, IMAGINARY_UNIT):
                direction = _direction_field(mode, vector, phase)
                assert _stretching_derivative(face_field, direction) == ZERO_COMPLEX
                tested_face_directions += 1
    assert tested_face_directions == 32

    base_modes = ((1, 0, 0), (0, 1, 0), (-1, -1, 0))
    base_vectors: tuple[ExactVector, ExactVector, ExactVector] = (
        _integer_transverse_basis(base_modes[0])[0],
        _integer_transverse_basis(base_modes[1])[1],
        _vector_scale(
            _integer_transverse_basis(base_modes[2])[0],
            IMAGINARY_UNIT,
        ),
    )
    base_field: ExactField = {}
    for mode, vector in zip(base_modes, base_vectors, strict=True):
        _set_hermitian_mode(base_field, mode, vector)
    if _stretching(base_field)[0] < 0:
        base_field = _field_scale(base_field, (-Fraction(1), ZERO))
    combined = _field_add(base_field, face_field)

    assert _stretching(base_field) == (Fraction(2), ZERO)
    assert _stretching(combined) == (Fraction(2), ZERO)
    maximal_layer_modes = {
        _add_modes(left, right)
        for left in combined
        for right in combined
        if abs(left[0] + right[0]) == 6
    }
    face_support = set(face_field)
    full_support = set(combined)
    for target in maximal_layer_modes:
        representations = _pair_representations(full_support, target)
        assert representations
        assert all(
            left in face_support and right in face_support for left, right in representations
        )
        for vector in _integer_transverse_basis(target):
            for phase in (ONE_COMPLEX, IMAGINARY_UNIT):
                direction = _direction_field(target, vector, phase)
                assert _stretching_derivative(combined, direction) == ZERO_COMPLEX
                assert _stretching_derivative(combined, direction) == _stretching_derivative(
                    face_field,
                    direction,
                )

    assert maximal_layer_modes == {
        (6, 8, 0),
        (6, 0, 0),
        (6, -8, 0),
        (-6, -8, 0),
        (-6, 0, 0),
        (-6, 8, 0),
    }


def test_proof_records_the_exact_scope_and_open_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "arbitrary mixed-helicity coefficients",
        "F(x,y,z)=(x+y+z)(x-y)(y-z)(z-x)",
        "4 P^2 Q d (P^2-Q^2)(P^2-d^2)(a_+-a_-)^2",
        "4 P Q^2 d (P^2-Q^2)(d^2-Q^2)(gamma-delta)^2",
        "P,Q,d pairwise distinct",
        "Q=d!=P",
        "P=d!=Q",
        "P=Q!=d",
        "P=Q=d",
        "unique largest length",
        "two largest lengths tie",
        "all-equal zero block",
        "at most one of its three adjacent face-diagonal coefficients",
        "(lambda_p-lambda_q)(lambda_q-lambda_r)(lambda_r-lambda_p)",
        "{lambda_p,lambda_q}={d,-d}",
        "two uniquely represented absent outer differences",
        "counterexample to exposed-face induction",
        "does not prove the general finite-support no-go theorem",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof

    readme = " ".join(README_PATH.read_text().split())
    journal = " ".join(JOURNAL_PATH.read_text().split())
    for summary in (readme, journal):
        assert "arbitrary mixed-helicity coefficients" in summary
        assert "larger-support" in summary
        assert "pure-helical" in summary
        assert "multiply represented" in summary
        assert "Clay" in summary
