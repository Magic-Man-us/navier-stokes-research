from __future__ import annotations

from fractions import Fraction
from pathlib import Path

type Mode = tuple[int, int, int]
type ExactComplex = tuple[Fraction, Fraction]
type ExactVector = tuple[ExactComplex, ExactComplex, ExactComplex]
type ExactField = dict[Mode, ExactVector]
type ExactInvariants = tuple[
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "threshold-crossing-sign-indefinite.md"
)
ZERO = Fraction(0)
ZERO_COMPLEX: ExactComplex = (ZERO, ZERO)
ZERO_VECTOR: ExactVector = (ZERO_COMPLEX, ZERO_COMPLEX, ZERO_COMPLEX)
IMAGINARY_UNIT: ExactComplex = (ZERO, Fraction(1))
ZERO_MODE: Mode = (0, 0, 0)
NONLINEAR_SUPPORT: frozenset[Mode] = frozenset(
    {
        (-2, -1, 0),
        (-1, -2, 0),
        (-1, -1, -1),
        (-1, -1, 0),
        (-1, -1, 1),
        (-1, 0, -1),
        (-1, 0, 0),
        (-1, 0, 1),
        (-1, 1, 0),
        (0, -1, -1),
        (0, -1, 0),
        (0, -1, 1),
        (0, 1, -1),
        (0, 1, 0),
        (0, 1, 1),
        (1, -1, 0),
        (1, 0, -1),
        (1, 0, 0),
        (1, 0, 1),
        (1, 1, -1),
        (1, 1, 0),
        (1, 1, 1),
        (1, 2, 0),
        (2, 1, 0),
    }
)


def complex_value(real: int | Fraction, imaginary: int | Fraction = 0) -> ExactComplex:
    return Fraction(real), Fraction(imaginary)


def complex_add(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] + right[0], left[1] + right[1]


def complex_subtract(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] - right[0], left[1] - right[1]


def complex_multiply(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def complex_scale(value: ExactComplex, scalar: Fraction) -> ExactComplex:
    return scalar * value[0], scalar * value[1]


def complex_conjugate(value: ExactComplex) -> ExactComplex:
    return value[0], -value[1]


def vector_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        complex_add(left[0], right[0]),
        complex_add(left[1], right[1]),
        complex_add(left[2], right[2]),
    )


def vector_scale(value: ExactVector, scalar: ExactComplex) -> ExactVector:
    return (
        complex_multiply(scalar, value[0]),
        complex_multiply(scalar, value[1]),
        complex_multiply(scalar, value[2]),
    )


def vector_conjugate(value: ExactVector) -> ExactVector:
    return (
        complex_conjugate(value[0]),
        complex_conjugate(value[1]),
        complex_conjugate(value[2]),
    )


def vector_cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        complex_subtract(
            complex_multiply(left[1], right[2]),
            complex_multiply(left[2], right[1]),
        ),
        complex_subtract(
            complex_multiply(left[2], right[0]),
            complex_multiply(left[0], right[2]),
        ),
        complex_subtract(
            complex_multiply(left[0], right[1]),
            complex_multiply(left[1], right[0]),
        ),
    )


def vector_dot(left: ExactVector, right: ExactVector) -> ExactComplex:
    result = ZERO_COMPLEX
    for left_component, right_component in zip(left, right, strict=True):
        result = complex_add(result, complex_multiply(left_component, right_component))
    return result


def negate_mode(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def add_modes(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def mode_determinant(first: Mode, second: Mode, third: Mode) -> int:
    return (
        first[0] * (second[1] * third[2] - second[2] * third[1])
        - first[1] * (second[0] * third[2] - second[2] * third[0])
        + first[2] * (second[0] * third[1] - second[1] * third[0])
    )


def mode_vector(mode: Mode) -> ExactVector:
    return (
        complex_value(mode[0]),
        complex_value(mode[1]),
        complex_value(mode[2]),
    )


def add_field_mode(field: ExactField, mode: Mode, value: ExactVector) -> None:
    combined = vector_add(field.get(mode, ZERO_VECTOR), value)
    if combined == ZERO_VECTOR:
        field.pop(mode, None)
    else:
        field[mode] = combined


def set_hermitian_mode(field: ExactField, mode: Mode, value: ExactVector) -> None:
    field[mode] = value
    field[negate_mode(mode)] = vector_conjugate(value)


def field_add(left: ExactField, right: ExactField) -> ExactField:
    result = dict(left)
    for mode, value in right.items():
        add_field_mode(result, mode, value)
    return result


def mode_curl(mode: Mode, value: ExactVector) -> ExactVector:
    return vector_scale(vector_cross(mode_vector(mode), value), IMAGINARY_UNIT)


def field_curl(field: ExactField) -> ExactField:
    return {
        mode: curled
        for mode, value in field.items()
        if (curled := mode_curl(mode, value)) != ZERO_VECTOR
    }


def cross_convolution(left: ExactField, right: ExactField) -> ExactField:
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            add_field_mode(
                result,
                add_modes(left_mode, right_mode),
                vector_cross(left_value, right_value),
            )
    return result


def project_mode(mode: Mode, value: ExactVector) -> ExactVector:
    if mode == ZERO_MODE:
        return ZERO_VECTOR
    wave = mode_vector(mode)
    wave_squared = Fraction(sum(component**2 for component in mode))
    longitudinal = vector_dot(wave, value)
    correction = (
        complex_scale(longitudinal, Fraction(mode[0], wave_squared)),
        complex_scale(longitudinal, Fraction(mode[1], wave_squared)),
        complex_scale(longitudinal, Fraction(mode[2], wave_squared)),
    )
    return (
        complex_subtract(value[0], correction[0]),
        complex_subtract(value[1], correction[1]),
        complex_subtract(value[2], correction[2]),
    )


def project_field(field: ExactField) -> ExactField:
    return {
        mode: projected
        for mode, value in field.items()
        if (projected := project_mode(mode, value)) != ZERO_VECTOR
    }


def nonlinear(field: ExactField) -> ExactField:
    return project_field(cross_convolution(field, field_curl(field)))


def linearized_nonlinear(field: ExactField, direction: ExactField) -> ExactField:
    first = cross_convolution(direction, field_curl(field))
    second = cross_convolution(field, field_curl(direction))
    return project_field(field_add(first, second))


def lambda_field(field: ExactField) -> ExactField:
    return {
        mode: vector_scale(value, complex_value(sum(component**2 for component in mode)))
        for mode, value in field.items()
    }


def field_inner(left: ExactField, right: ExactField) -> ExactComplex:
    result = ZERO_COMPLEX
    for mode, left_value in left.items():
        right_value = right.get(mode)
        if right_value is not None:
            result = complex_add(
                result,
                vector_dot(vector_conjugate(left_value), right_value),
            )
    return result


def enstrophy_inner(left: ExactField, right: ExactField) -> Fraction:
    value = field_inner(field_curl(left), field_curl(right))
    assert value[1] == 0
    return value[0]


def build_shape(delta: Fraction) -> ExactField:
    field: ExactField = {}
    set_hermitian_mode(
        field,
        (1, 0, 0),
        (complex_value(0), complex_value(-2, 3), complex_value(2, -2)),
    )
    set_hermitian_mode(
        field,
        (0, 1, 0),
        (complex_value(1, 2), complex_value(0), complex_value(0, 2)),
    )
    set_hermitian_mode(
        field,
        (-1, -1, 0),
        (complex_value(-2, 3), complex_value(2, -3), complex_value(-1, 3)),
    )
    set_hermitian_mode(
        field,
        (0, 0, 1),
        (complex_value(delta), complex_value(0), complex_value(0)),
    )
    return field


def reconstruct_invariants(field: ExactField) -> tuple[ExactField, ExactInvariants]:
    nonlinear_field = nonlinear(field)
    viscous_field = lambda_field(field)
    lambda_nonlinear = lambda_field(nonlinear_field)
    lambda_squared_field = lambda_field(viscous_field)
    nonlinear_on_nonlinear = linearized_nonlinear(field, nonlinear_field)
    nonlinear_on_viscous = linearized_nonlinear(field, viscous_field)

    shape_norm = enstrophy_inner(field, field)
    stretching = enstrophy_inner(field, nonlinear_field)
    dissipation = enstrophy_inner(field, viscous_field)
    mixed_pair = enstrophy_inner(nonlinear_field, viscous_field)
    nonlinear_norm = enstrophy_inner(nonlinear_field, nonlinear_field)
    quartic_linearized_pair = enstrophy_inner(field, nonlinear_on_nonlinear)
    cubic_linearized_pair = enstrophy_inner(
        field,
        field_add(nonlinear_on_viscous, lambda_nonlinear),
    )
    viscous_norm = enstrophy_inner(viscous_field, viscous_field)
    twice_viscous_pair = enstrophy_inner(field, lambda_squared_field)
    q4 = nonlinear_norm + quartic_linearized_pair
    q3 = -2 * mixed_pair - cubic_linearized_pair
    q2 = viscous_norm + twice_viscous_pair
    crossing_scalar = shape_norm * (
        q4 / stretching**2 + q3 / (stretching * dissipation) + q2 / dissipation**2
    )
    return nonlinear_field, (
        shape_norm,
        stretching,
        dissipation,
        mixed_pair,
        nonlinear_norm,
        quartic_linearized_pair,
        cubic_linearized_pair,
        viscous_norm,
        twice_viscous_pair,
        q4,
        q3,
        q2,
        crossing_scalar,
    )


def crossing_numerator(x: Fraction) -> Fraction:
    return 265 * x**3 + 92_184 * x**2 + 8_010_532 * x - 1_100_976


def crossing_formula(x: Fraction) -> Fraction:
    return (x + 102) * crossing_numerator(x) / (10 * (x + 174) ** 2)


def test_exact_rank_three_family_has_both_threshold_crossing_signs() -> None:
    assert mode_determinant((1, 0, 0), (0, 1, 0), (0, 0, 1)) == 1

    exact_signs = (
        (Fraction(1, 3), Fraction(-140_541_283_229, 1_988_946_090)),
        (Fraction(1, 2), Fraction(23_752_695_041, 77_729_440)),
    )
    for delta, expected_crossing in exact_signs:
        field = build_shape(delta)
        for mode, value in field.items():
            assert field[negate_mode(mode)] == vector_conjugate(value)
            assert vector_dot(mode_vector(mode), value) == ZERO_COMPLEX

        nonlinear_field, invariants = reconstruct_invariants(field)
        (
            shape_norm,
            stretching,
            dissipation,
            mixed_pair,
            nonlinear_norm,
            quartic_linearized_pair,
            cubic_linearized_pair,
            viscous_norm,
            twice_viscous_pair,
            q4,
            q3,
            q2,
            crossing_scalar,
        ) = invariants
        x = delta**2

        assert frozenset(nonlinear_field) == NONLINEAR_SUPPORT
        assert shape_norm == 204 + 2 * x
        assert stretching == 4 > 0
        assert dissipation == 348 + 2 * x
        assert mixed_pair == 12
        assert nonlinear_norm == 2_888 + 528 * x
        assert quartic_linearized_pair == Fraction(-14_584, 5) - 316 * x
        assert cubic_linearized_pair == 16
        assert viscous_norm == twice_viscous_pair == 636 + 2 * x
        assert q4 == Fraction(-144, 5) + 212 * x
        assert q3 == -40
        assert q2 == 1_272 + 4 * x
        assert crossing_scalar == crossing_formula(x) == expected_crossing

    assert crossing_numerator(Fraction(1, 9)) == Fraction(-152_928_491, 729)
    assert crossing_numerator(Fraction(1, 4)) == Fraction(58_075_049, 64)
    assert all(coefficient > 0 for coefficient in (795, 184_368, 8_010_532))
    assert exact_signs[0][1] < 0 < exact_signs[1][1]

    proof = PROOF_PATH.read_text()
    assert "No trajectory, continuation, or regularity conclusion" in proof
    assert "q4/S^2 + q3/(S D) + q2/D^2" in proof
    assert "265x^3+92184x^2+8010532x-1100976" in proof
