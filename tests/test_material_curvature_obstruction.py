from __future__ import annotations

from fractions import Fraction
from itertools import product
from pathlib import Path

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "material-curvature-obstruction.md"

type Quadratic = tuple[Fraction, Fraction]
type RationalVector = tuple[Fraction, ...]
type Mode = tuple[int, int, int]
type Support = frozenset[Mode]
type OracleScalar = tuple[
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
    Fraction,
]
type OracleComplex = tuple[OracleScalar, OracleScalar]
type OracleVector = tuple[OracleComplex, OracleComplex, OracleComplex]
type OracleSparseField = dict[Mode, OracleVector]
type OracleMaterialValues = tuple[
    Quadratic,
    Quadratic,
    Quadratic,
    Quadratic,
    Quadratic,
    Quadratic,
]


def _oracle_scalar(values: list[Fraction]) -> OracleScalar:
    return (
        values[0],
        values[1],
        values[2],
        values[3],
        values[4],
        values[5],
        values[6],
        values[7],
    )


class _ExactTower:
    def __init__(
        self: _ExactTower,
        radicand: int,
        nested_radicand: Quadratic,
    ) -> None:
        self.radicand = radicand
        self.nested_radicand = nested_radicand
        self.zero = self.rational(0)
        self.one = self.rational(1)
        self.root = self.basis(1, 0, 0)
        self.nested_root = self.basis(0, 1, 0)
        self.root_two = self.basis(0, 0, 1)

    @staticmethod
    def index(root_bit: int, nested_bit: int, two_bit: int) -> int:
        return 4 * root_bit + 2 * nested_bit + two_bit

    def basis(
        self: _ExactTower,
        root_bit: int,
        nested_bit: int,
        two_bit: int,
    ) -> OracleScalar:
        values = [Fraction(0)] * 8
        values[self.index(root_bit, nested_bit, two_bit)] = Fraction(1)
        return _oracle_scalar(values)

    def rational(self: _ExactTower, value: Fraction | int) -> OracleScalar:
        values = [Fraction(0)] * 8
        values[0] = Fraction(value)
        return _oracle_scalar(values)

    def add(
        self: _ExactTower,
        left: OracleScalar,
        right: OracleScalar,
    ) -> OracleScalar:
        return _oracle_scalar([first + second for first, second in zip(left, right, strict=True)])

    def negate(self: _ExactTower, value: OracleScalar) -> OracleScalar:
        return _oracle_scalar([-coefficient for coefficient in value])

    def subtract(
        self: _ExactTower,
        left: OracleScalar,
        right: OracleScalar,
    ) -> OracleScalar:
        return self.add(left, self.negate(right))

    def scale(
        self: _ExactTower,
        value: OracleScalar,
        scalar: Fraction | int,
    ) -> OracleScalar:
        return _oracle_scalar([Fraction(scalar) * coefficient for coefficient in value])

    def multiply(
        self: _ExactTower,
        left: OracleScalar,
        right: OracleScalar,
    ) -> OracleScalar:
        products: dict[tuple[int, int, int], Fraction] = {}
        for left_bits in product((0, 1), repeat=3):
            left_coefficient = left[self.index(*left_bits)]
            if left_coefficient == 0:
                continue
            for right_bits in product((0, 1), repeat=3):
                right_coefficient = right[self.index(*right_bits)]
                if right_coefficient == 0:
                    continue
                powers = (
                    left_bits[0] + right_bits[0],
                    left_bits[1] + right_bits[1],
                    left_bits[2] + right_bits[2],
                )
                products[powers] = (
                    products.get(powers, Fraction(0)) + left_coefficient * right_coefficient
                )

        reduced: dict[tuple[int, int, int], Fraction] = {}
        for (root_power, nested_power, two_power), coefficient in products.items():
            coefficient *= 2 ** (two_power // 2)
            two_power %= 2
            nested_terms: tuple[tuple[int, Fraction], ...] = ((root_power, coefficient),)
            if nested_power == 2:
                nested_terms = (
                    (root_power, coefficient * self.nested_radicand[0]),
                    (root_power + 1, coefficient * self.nested_radicand[1]),
                )
                nested_power = 0
            for expanded_power, expanded_coefficient in nested_terms:
                expanded_coefficient *= self.radicand ** (expanded_power // 2)
                bits = (expanded_power % 2, nested_power, two_power)
                reduced[bits] = reduced.get(bits, Fraction(0)) + expanded_coefficient

        values = [Fraction(0)] * 8
        for bits, coefficient in reduced.items():
            values[self.index(*bits)] += coefficient
        return _oracle_scalar(values)

    def quadratic(self: _ExactTower, value: OracleScalar) -> Quadratic:
        assert all(value[index] == 0 for index in (1, 2, 3, 5, 6, 7)), value
        return value[0], value[4]


def _oracle_complex_add(
    tower: _ExactTower,
    left: OracleComplex,
    right: OracleComplex,
) -> OracleComplex:
    return tower.add(left[0], right[0]), tower.add(left[1], right[1])


def _oracle_complex_negate(tower: _ExactTower, value: OracleComplex) -> OracleComplex:
    return tower.negate(value[0]), tower.negate(value[1])


def _oracle_complex_subtract(
    tower: _ExactTower,
    left: OracleComplex,
    right: OracleComplex,
) -> OracleComplex:
    return _oracle_complex_add(tower, left, _oracle_complex_negate(tower, right))


def _oracle_complex_multiply(
    tower: _ExactTower,
    left: OracleComplex,
    right: OracleComplex,
) -> OracleComplex:
    return (
        tower.subtract(tower.multiply(left[0], right[0]), tower.multiply(left[1], right[1])),
        tower.add(tower.multiply(left[0], right[1]), tower.multiply(left[1], right[0])),
    )


def _oracle_complex_conjugate(
    tower: _ExactTower,
    value: OracleComplex,
) -> OracleComplex:
    return value[0], tower.negate(value[1])


def _oracle_complex_scale(
    tower: _ExactTower,
    value: OracleComplex,
    scalar: OracleScalar,
) -> OracleComplex:
    return tower.multiply(value[0], scalar), tower.multiply(value[1], scalar)


def _oracle_complex(
    tower: _ExactTower,
    real: Fraction | int = 0,
    imaginary: Fraction | int = 0,
) -> OracleComplex:
    return tower.rational(real), tower.rational(imaginary)


def _oracle_vector_add(
    tower: _ExactTower,
    left: OracleVector,
    right: OracleVector,
) -> OracleVector:
    return (
        _oracle_complex_add(tower, left[0], right[0]),
        _oracle_complex_add(tower, left[1], right[1]),
        _oracle_complex_add(tower, left[2], right[2]),
    )


def _oracle_vector_scale(
    tower: _ExactTower,
    value: OracleVector,
    scalar: OracleScalar,
) -> OracleVector:
    return (
        _oracle_complex_scale(tower, value[0], scalar),
        _oracle_complex_scale(tower, value[1], scalar),
        _oracle_complex_scale(tower, value[2], scalar),
    )


def _oracle_vector_multiply(
    tower: _ExactTower,
    value: OracleVector,
    scalar: OracleComplex,
) -> OracleVector:
    return (
        _oracle_complex_multiply(tower, value[0], scalar),
        _oracle_complex_multiply(tower, value[1], scalar),
        _oracle_complex_multiply(tower, value[2], scalar),
    )


def _oracle_vector_cross(
    tower: _ExactTower,
    left: OracleVector,
    right: OracleVector,
) -> OracleVector:
    return (
        _oracle_complex_subtract(
            tower,
            _oracle_complex_multiply(tower, left[1], right[2]),
            _oracle_complex_multiply(tower, left[2], right[1]),
        ),
        _oracle_complex_subtract(
            tower,
            _oracle_complex_multiply(tower, left[2], right[0]),
            _oracle_complex_multiply(tower, left[0], right[2]),
        ),
        _oracle_complex_subtract(
            tower,
            _oracle_complex_multiply(tower, left[0], right[1]),
            _oracle_complex_multiply(tower, left[1], right[0]),
        ),
    )


def _oracle_wave_cross(
    tower: _ExactTower,
    mode: Mode,
    value: OracleVector,
) -> OracleVector:
    return (
        _oracle_complex_subtract(
            tower,
            _oracle_complex_scale(tower, value[2], tower.rational(mode[1])),
            _oracle_complex_scale(tower, value[1], tower.rational(mode[2])),
        ),
        _oracle_complex_subtract(
            tower,
            _oracle_complex_scale(tower, value[0], tower.rational(mode[2])),
            _oracle_complex_scale(tower, value[2], tower.rational(mode[0])),
        ),
        _oracle_complex_subtract(
            tower,
            _oracle_complex_scale(tower, value[1], tower.rational(mode[0])),
            _oracle_complex_scale(tower, value[0], tower.rational(mode[1])),
        ),
    )


def _oracle_curl(tower: _ExactTower, field: OracleSparseField) -> OracleSparseField:
    imaginary = _oracle_complex(tower, imaginary=1)
    return {
        mode: _oracle_vector_multiply(tower, _oracle_wave_cross(tower, mode, value), imaginary)
        for mode, value in field.items()
    }


def _oracle_project(
    tower: _ExactTower,
    mode: Mode,
    value: OracleVector,
) -> OracleVector:
    zero = _oracle_complex(tower)
    if mode == (0, 0, 0):
        return zero, zero, zero
    square = sum(component**2 for component in mode)
    dot = zero
    for component, wave_component in zip(value, mode, strict=True):
        dot = _oracle_complex_add(
            tower,
            dot,
            _oracle_complex_scale(tower, component, tower.rational(wave_component)),
        )
    return (
        _oracle_complex_subtract(
            tower,
            value[0],
            _oracle_complex_scale(tower, dot, tower.rational(Fraction(mode[0], square))),
        ),
        _oracle_complex_subtract(
            tower,
            value[1],
            _oracle_complex_scale(tower, dot, tower.rational(Fraction(mode[1], square))),
        ),
        _oracle_complex_subtract(
            tower,
            value[2],
            _oracle_complex_scale(tower, dot, tower.rational(Fraction(mode[2], square))),
        ),
    )


def _oracle_zero_vector(tower: _ExactTower) -> OracleVector:
    zero = _oracle_complex(tower)
    return zero, zero, zero


def _oracle_field_add(
    tower: _ExactTower,
    left: OracleSparseField,
    right: OracleSparseField,
) -> OracleSparseField:
    result = dict(left)
    zero = _oracle_zero_vector(tower)
    for mode, value in right.items():
        result[mode] = _oracle_vector_add(tower, result.get(mode, zero), value)
    return {mode: value for mode, value in result.items() if value != zero}


def _oracle_field_scale(
    tower: _ExactTower,
    field: OracleSparseField,
    scalar: OracleScalar,
) -> OracleSparseField:
    return {mode: _oracle_vector_scale(tower, value, scalar) for mode, value in field.items()}


def _oracle_laplacian(tower: _ExactTower, field: OracleSparseField) -> OracleSparseField:
    return {
        mode: _oracle_vector_scale(
            tower,
            value,
            tower.rational(sum(component**2 for component in mode)),
        )
        for mode, value in field.items()
    }


def _oracle_mode_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _oracle_bilinear(
    tower: _ExactTower,
    left: OracleSparseField,
    right: OracleSparseField,
) -> OracleSparseField:
    right_curl = _oracle_curl(tower, right)
    accumulated: OracleSparseField = {}
    zero = _oracle_zero_vector(tower)
    for left_mode, left_value in left.items():
        for right_mode, right_value in right_curl.items():
            mode = _oracle_mode_add(left_mode, right_mode)
            contribution = _oracle_vector_cross(tower, left_value, right_value)
            accumulated[mode] = _oracle_vector_add(
                tower,
                accumulated.get(mode, zero),
                contribution,
            )
    projected = {mode: _oracle_project(tower, mode, value) for mode, value in accumulated.items()}
    return {mode: value for mode, value in projected.items() if value != zero}


def _oracle_nonlinear(
    tower: _ExactTower,
    field: OracleSparseField,
) -> OracleSparseField:
    return _oracle_bilinear(tower, field, field)


def _oracle_linearized_nonlinear(
    tower: _ExactTower,
    field: OracleSparseField,
    direction: OracleSparseField,
) -> OracleSparseField:
    return _oracle_field_add(
        tower,
        _oracle_bilinear(tower, direction, field),
        _oracle_bilinear(tower, field, direction),
    )


def _oracle_rhs(tower: _ExactTower, field: OracleSparseField) -> OracleSparseField:
    return _oracle_field_add(
        tower,
        _oracle_nonlinear(tower, field),
        _oracle_field_scale(tower, _oracle_laplacian(tower, field), tower.rational(-1)),
    )


def _oracle_enstrophy_inner(
    tower: _ExactTower,
    left: OracleSparseField,
    right: OracleSparseField,
) -> OracleScalar:
    left_curl = _oracle_curl(tower, left)
    right_curl = _oracle_curl(tower, right)
    real = tower.zero
    imaginary = tower.zero
    for mode in left_curl.keys() & right_curl.keys():
        for left_component, right_component in zip(
            left_curl[mode],
            right_curl[mode],
            strict=True,
        ):
            value = _oracle_complex_multiply(
                tower,
                _oracle_complex_conjugate(tower, left_component),
                right_component,
            )
            real = tower.add(real, value[0])
            imaginary = tower.add(imaginary, value[1])
    assert imaginary == tower.zero
    return real


def _oracle_material_values(
    tower: _ExactTower,
    velocity: OracleSparseField,
) -> OracleMaterialValues:
    first_material = _oracle_rhs(tower, velocity)
    second_material = _oracle_field_add(
        tower,
        _oracle_linearized_nonlinear(tower, velocity, first_material),
        _oracle_field_scale(
            tower,
            _oracle_laplacian(tower, first_material),
            tower.rational(-1),
        ),
    )
    third_material = _oracle_field_add(
        tower,
        _oracle_field_scale(
            tower,
            _oracle_nonlinear(tower, first_material),
            tower.rational(2),
        ),
        _oracle_field_add(
            tower,
            _oracle_linearized_nonlinear(tower, velocity, second_material),
            _oracle_field_scale(
                tower,
                _oracle_laplacian(tower, second_material),
                tower.rational(-1),
            ),
        ),
    )
    enstrophy = tower.scale(_oracle_enstrophy_inner(tower, velocity, velocity), Fraction(1, 2))
    production = _oracle_enstrophy_inner(tower, velocity, first_material)
    second_derivative = tower.add(
        _oracle_enstrophy_inner(tower, first_material, first_material),
        _oracle_enstrophy_inner(tower, velocity, second_material),
    )
    three_first_second = tower.scale(
        _oracle_enstrophy_inner(tower, first_material, second_material),
        3,
    )
    velocity_third = _oracle_enstrophy_inner(tower, velocity, third_material)
    third_derivative = tower.add(three_first_second, velocity_third)
    return (
        tower.quadratic(enstrophy),
        tower.quadratic(production),
        tower.quadratic(second_derivative),
        tower.quadratic(three_first_second),
        tower.quadratic(velocity_third),
        tower.quadratic(third_derivative),
    )


def _oracle_conjugate_mode(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _oracle_hermitian_complete(
    tower: _ExactTower,
    representatives: OracleSparseField,
) -> OracleSparseField:
    field = dict(representatives)
    for mode, value in representatives.items():
        field[_oracle_conjugate_mode(mode)] = (
            _oracle_complex_conjugate(tower, value[0]),
            _oracle_complex_conjugate(tower, value[1]),
            _oracle_complex_conjugate(tower, value[2]),
        )
    return field


def _oracle_heterochiral_modal_shape() -> tuple[_ExactTower, OracleSparseField, OracleScalar]:
    modal_ratio: Quadratic = (Fraction(-1, 8), Fraction(1, 8))
    tower = _ExactTower(17, modal_ratio)
    zero = _oracle_complex(tower)
    inverse_root_two = tower.scale(tower.root_two, Fraction(1, 2))
    half_nested_root = tower.scale(tower.nested_root, Fraction(1, 2))
    nested_over_root_two = tower.multiply(tower.nested_root, inverse_root_two)
    representatives: OracleSparseField = {
        (1, 0, 0): (
            zero,
            (inverse_root_two, tower.zero),
            (tower.zero, inverse_root_two),
        ),
        (0, 1, 0): (
            (inverse_root_two, tower.zero),
            zero,
            (tower.zero, inverse_root_two),
        ),
        (-1, -1, 0): (
            (tower.zero, half_nested_root),
            (tower.zero, tower.negate(half_nested_root)),
            (nested_over_root_two, tower.zero),
        ),
    }
    ratio = tower.add(tower.rational(modal_ratio[0]), tower.scale(tower.root, modal_ratio[1]))
    inverse_ratio = tower.scale(
        tower.add(tower.rational(modal_ratio[0]), tower.scale(tower.root, -modal_ratio[1])),
        Fraction(1, modal_ratio[0] ** 2 - 17 * modal_ratio[1] ** 2),
    )
    inverse_nested_root = tower.multiply(tower.nested_root, inverse_ratio)
    saturation = tower.scale(
        tower.multiply(
            tower.multiply(tower.root_two, tower.add(tower.one, tower.scale(ratio, 2))),
            inverse_nested_root,
        ),
        Fraction(8, 3),
    )
    return tower, _oracle_hermitian_complete(tower, representatives), saturation


def _oracle_rank_three_helical_shape() -> tuple[_ExactTower, OracleSparseField, OracleScalar]:
    tower = _ExactTower(2, (Fraction(1), Fraction(0)))
    zero = _oracle_complex(tower)
    inverse_root_two = tower.scale(tower.root, Fraction(1, 2))
    half = tower.rational(Fraction(1, 2))
    representatives: OracleSparseField = {
        (1, 0, 0): (
            zero,
            (inverse_root_two, tower.zero),
            (tower.zero, inverse_root_two),
        ),
        (0, 1, 0): (
            (tower.zero, inverse_root_two),
            zero,
            (inverse_root_two, tower.zero),
        ),
        (-1, -1, 0): (
            (tower.zero, tower.negate(half)),
            (tower.zero, half),
            (inverse_root_two, tower.zero),
        ),
        (0, 0, 1): (
            (inverse_root_two, tower.zero),
            (tower.zero, tower.negate(inverse_root_two)),
            zero,
        ),
        (-1, 0, -1): (
            (half, tower.zero),
            (tower.zero, inverse_root_two),
            (tower.negate(half), tower.zero),
        ),
    }
    saturation = tower.scale(tower.root, Fraction(44, 3))
    return tower, _oracle_hermitian_complete(tower, representatives), saturation


def _quadratic_add(left: Quadratic, right: Quadratic) -> Quadratic:
    return left[0] + right[0], left[1] + right[1]


def _quadratic_negate(value: Quadratic) -> Quadratic:
    return -value[0], -value[1]


def _quadratic_subtract(left: Quadratic, right: Quadratic) -> Quadratic:
    return _quadratic_add(left, _quadratic_negate(right))


def _quadratic_multiply(
    left: Quadratic,
    right: Quadratic,
    radicand: int,
) -> Quadratic:
    return (
        left[0] * right[0] + radicand * left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _quadratic_scale(value: Quadratic, scalar: Fraction | int) -> Quadratic:
    return Fraction(scalar) * value[0], Fraction(scalar) * value[1]


def _quadratic_divide(
    numerator: Quadratic,
    denominator: Quadratic,
    radicand: int,
) -> Quadratic:
    norm = denominator[0] ** 2 - radicand * denominator[1] ** 2
    inverse = denominator[0] / norm, -denominator[1] / norm
    return _quadratic_multiply(numerator, inverse, radicand)


def _quadratic_square(value: Quadratic, radicand: int) -> Quadratic:
    return _quadratic_multiply(value, value, radicand)


def _material_quantities(
    enstrophy: Quadratic,
    production: Quadratic,
    second_derivative: Quadratic,
    third_derivative: Quadratic,
    radicand: int,
) -> tuple[Quadratic, Quadratic, Quadratic, Quadratic]:
    second_over_first = _quadratic_divide(
        second_derivative,
        production,
        radicand,
    )
    first_over_enstrophy = _quadratic_divide(production, enstrophy, radicand)
    first_log_derivative = _quadratic_subtract(
        second_over_first,
        _quadratic_scale(first_over_enstrophy, 3),
    )
    curvature = _quadratic_add(
        _quadratic_subtract(
            _quadratic_subtract(
                _quadratic_divide(third_derivative, production, radicand),
                _quadratic_square(second_over_first, radicand),
            ),
            _quadratic_scale(
                _quadratic_divide(second_derivative, enstrophy, radicand),
                3,
            ),
        ),
        _quadratic_scale(_quadratic_square(first_over_enstrophy, radicand), 3),
    )
    q_over_production_squared = _quadratic_subtract(
        _quadratic_divide(
            _quadratic_multiply(enstrophy, second_derivative, radicand),
            _quadratic_square(production, radicand),
            radicand,
        ),
        (Fraction(2), Fraction(0)),
    )
    stationary_reduction = _quadratic_subtract(
        _quadratic_divide(third_derivative, production, radicand),
        _quadratic_scale(
            _quadratic_divide(second_derivative, enstrophy, radicand),
            5,
        ),
    )
    return (
        first_log_derivative,
        curvature,
        q_over_production_squared,
        stationary_reduction,
    )


def _dot(left: RationalVector, right: RationalVector) -> Fraction:
    return sum(
        (first * second for first, second in zip(left, right, strict=True)),
        start=Fraction(0),
    )


def _minkowski_sum(left: Support, right: Support) -> Support:
    return frozenset(
        (
            first[0] + second[0],
            first[1] + second[1],
            first[2] + second[2],
        )
        for first in left
        for second in right
    )


def _bandwidth(support: Support) -> int:
    return max(abs(component) for mode in support for component in mode)


def test_complete_third_derivative_has_the_exact_product_rule_coefficients() -> None:
    velocity = (Fraction(2), Fraction(3), Fraction(5))
    first_material = (Fraction(7), Fraction(11), Fraction(13))
    second_material = (Fraction(17), Fraction(19), Fraction(23))
    third_material = (Fraction(29), Fraction(31), Fraction(37))
    cubic_taylor_coefficient = (
        _dot(velocity, third_material) / 6 + _dot(first_material, second_material) / 2
    )

    assert 6 * cubic_taylor_coefficient == (
        3 * _dot(first_material, second_material) + _dot(velocity, third_material)
    )


def test_general_curvature_differs_from_stationary_reduction_by_exact_factor() -> None:
    enstrophy = (Fraction(2), Fraction(0))
    production = (Fraction(3), Fraction(0))
    second_derivative = (Fraction(11), Fraction(0))
    third_derivative = (Fraction(17), Fraction(0))
    slope, curvature, _, stationary_reduction = _material_quantities(
        enstrophy,
        production,
        second_derivative,
        third_derivative,
        2,
    )
    error_second_factor = _quadratic_add(
        _quadratic_divide(second_derivative, production, 2),
        _quadratic_divide(production, enstrophy, 2),
    )

    assert curvature == _quadratic_subtract(
        stationary_reduction,
        _quadratic_multiply(slope, error_second_factor, 2),
    )
    assert curvature != stationary_reduction

    stationary_second_derivative = (Fraction(27, 2), Fraction(0))
    stationary_slope, stationary_curvature, q_ratio, stationary_formula = _material_quantities(
        enstrophy,
        production,
        stationary_second_derivative,
        third_derivative,
        2,
    )
    assert stationary_slope == (Fraction(0), Fraction(0))
    assert q_ratio == (Fraction(1), Fraction(0))
    assert stationary_curvature == stationary_formula


def test_material_support_growth_requires_grid_size_strictly_above_twelve_bandwidths() -> None:
    representatives = (
        (1, 0, 0),
        (0, 1, 0),
        (-1, -1, 0),
        (0, 0, 1),
        (-1, 0, -1),
    )
    initial_support = frozenset((*representatives, *((-a, -b, -c) for a, b, c in representatives)))
    first_material_support = initial_support | _minkowski_sum(
        initial_support,
        initial_support,
    )
    second_material_support = first_material_support | _minkowski_sum(
        initial_support,
        first_material_support,
    )
    third_material_support = (
        second_material_support
        | _minkowski_sum(first_material_support, first_material_support)
        | _minkowski_sum(initial_support, second_material_support)
    )

    assert tuple(
        _bandwidth(support)
        for support in (
            initial_support,
            first_material_support,
            second_material_support,
            third_material_support,
        )
    ) == (1, 2, 3, 4)
    assert all(3 * _bandwidth(third_material_support) < size for size in (14, 26, 38))
    assert not 3 * _bandwidth(third_material_support) < 12


def test_theta_first_variation_has_amplitude_and_translation_degeneracies() -> None:
    enstrophy = Fraction(7)
    stretching = Fraction(5)
    dissipation = Fraction(11)
    radial_variation = (
        4 * (3 * stretching) / stretching
        - 3 * (2 * enstrophy) / enstrophy
        - 3 * (2 * dissipation) / dissipation
    )
    closed_triads = (
        ((1, 0, 0), (0, 1, 0), (-1, -1, 0)),
        ((1, 0, 0), (0, 0, 1), (-1, 0, -1)),
    )

    assert radial_variation == 0
    for triad in closed_triads:
        for axis in range(3):
            assert sum(mode[axis] for mode in triad) == 0


def test_exact_sparse_oracle_replays_heterochiral_material_derivatives() -> None:
    tower, shape, saturation = _oracle_heterochiral_modal_shape()
    nonlinearity = _oracle_nonlinear(tower, shape)
    stretching = _oracle_enstrophy_inner(tower, shape, nonlinearity)
    dissipation = _oracle_enstrophy_inner(tower, shape, _oracle_laplacian(tower, shape))

    assert tower.scale(tower.multiply(stretching, saturation), 3) == tower.scale(
        dissipation,
        4,
    )

    values = _oracle_material_values(tower, _oracle_field_scale(tower, shape, saturation))

    assert values == (
        (Fraction(160), Fraction(352, 9)),
        (Fraction(3712, 27), Fraction(896, 27)),
        (Fraction(2_657_792, 81), Fraction(644_608, 81)),
        (Fraction(-2_115_584, 3), Fraction(-69_285_376, 405)),
        (Fraction(86_153_216, 1215), Fraction(20_904_448, 1215)),
        (Fraction(-770_658_304, 1215), Fraction(-37_390_336, 243)),
    )


def test_exact_sparse_oracle_replays_rank_three_material_derivatives() -> None:
    tower, shape, saturation = _oracle_rank_three_helical_shape()
    nonlinearity = _oracle_nonlinear(tower, shape)
    stretching = _oracle_enstrophy_inner(tower, shape, nonlinearity)
    dissipation = _oracle_enstrophy_inner(tower, shape, _oracle_laplacian(tower, shape))

    assert tower.scale(tower.multiply(stretching, saturation), 3) == tower.scale(
        dissipation,
        4,
    )

    values = _oracle_material_values(tower, _oracle_field_scale(tower, shape, saturation))

    assert values == (
        (Fraction(27_104, 9), Fraction(0)),
        (Fraction(85_184, 27), Fraction(0)),
        (Fraction(562_136_960, 81), Fraction(419_786_752, 405)),
        (Fraction(-40_814_310_592, 135), Fraction(-20_344_665_088, 405)),
        (Fraction(283_893_638_336, 2187), Fraction(304_330_402_816, 10_935)),
        (Fraction(-1_886_490_966_272, 10_935), Fraction(-48_995_110_912, 2187)),
    )


def test_exact_sparse_oracle_derives_five_mode_tangent() -> None:
    tower, shape, _ = _oracle_rank_three_helical_shape()
    mode_a = (1, 0, 0)
    mode_b = (0, 1, 0)
    direction_a = {
        mode_a: shape[mode_a],
        _oracle_conjugate_mode(mode_a): shape[_oracle_conjugate_mode(mode_a)],
    }
    direction_b = {
        mode_b: shape[mode_b],
        _oracle_conjugate_mode(mode_b): shape[_oracle_conjugate_mode(mode_b)],
    }
    direction = _oracle_field_add(
        tower,
        direction_a,
        _oracle_field_scale(tower, direction_b, tower.rational(-1)),
    )
    nonlinearity = _oracle_nonlinear(tower, shape)
    stretching = _oracle_enstrophy_inner(tower, shape, nonlinearity)
    stretching_derivative = tower.add(
        _oracle_enstrophy_inner(tower, direction, nonlinearity),
        _oracle_enstrophy_inner(
            tower,
            shape,
            _oracle_linearized_nonlinear(tower, shape, direction),
        ),
    )
    enstrophy = tower.scale(_oracle_enstrophy_inner(tower, shape, shape), Fraction(1, 2))
    enstrophy_derivative = _oracle_enstrophy_inner(tower, shape, direction)
    laplacian = _oracle_laplacian(tower, shape)
    dissipation = _oracle_enstrophy_inner(tower, shape, laplacian)
    dissipation_derivative = tower.add(
        _oracle_enstrophy_inner(tower, direction, laplacian),
        _oracle_enstrophy_inner(
            tower,
            shape,
            _oracle_laplacian(tower, direction),
        ),
    )

    assert stretching_derivative == stretching
    assert enstrophy_derivative == tower.zero
    assert dissipation_derivative == tower.zero
    stretching_fractional_variation = _quadratic_divide(
        tower.quadratic(stretching_derivative),
        tower.quadratic(stretching),
        2,
    )
    enstrophy_fractional_variation = _quadratic_divide(
        tower.quadratic(enstrophy_derivative),
        tower.quadratic(enstrophy),
        2,
    )
    dissipation_fractional_variation = _quadratic_divide(
        tower.quadratic(dissipation_derivative),
        tower.quadratic(dissipation),
        2,
    )
    derivative = _quadratic_subtract(
        _quadratic_subtract(
            _quadratic_scale(stretching_fractional_variation, 4),
            _quadratic_scale(enstrophy_fractional_variation, 3),
        ),
        _quadratic_scale(dissipation_fractional_variation, 3),
    )

    assert stretching_fractional_variation == (Fraction(1), Fraction(0))
    assert derivative == (Fraction(4), Fraction(0))


def test_heterochiral_values_and_nonstationarity_are_exact_in_q_sqrt_17() -> None:
    enstrophy: Quadratic = (Fraction(160), Fraction(352, 9))
    production: Quadratic = (Fraction(3712, 27), Fraction(896, 27))
    second_derivative: Quadratic = (
        Fraction(2_657_792, 81),
        Fraction(644_608, 81),
    )
    three_first_second: Quadratic = (
        Fraction(-2_115_584, 3),
        Fraction(-69_285_376, 405),
    )
    velocity_third: Quadratic = (
        Fraction(86_153_216, 1215),
        Fraction(20_904_448, 1215),
    )
    third_derivative = _quadratic_add(three_first_second, velocity_third)
    assert third_derivative == (
        Fraction(-770_658_304, 1215),
        Fraction(-37_390_336, 243),
    )
    slope, curvature, q_ratio, _ = _material_quantities(
        enstrophy,
        production,
        second_derivative,
        third_derivative,
        17,
    )

    assert slope == (Fraction(715, 6), Fraction(57, 2))
    assert curvature == (Fraction(-933_961, 30), Fraction(-228_017, 30))
    assert q_ratio == (Fraction(138), Fraction(34))
    assert slope != (Fraction(0), Fraction(0))
    assert q_ratio != (Fraction(1), Fraction(0))
    assert curvature[0] < 0 and curvature[1] < 0


def test_rank_three_values_and_nonstationarity_are_exact_in_q_sqrt_2() -> None:
    enstrophy: Quadratic = (Fraction(27_104, 9), Fraction(0))
    production: Quadratic = (Fraction(85_184, 27), Fraction(0))
    second_derivative: Quadratic = (
        Fraction(562_136_960, 81),
        Fraction(419_786_752, 405),
    )
    three_first_second: Quadratic = (
        Fraction(-40_814_310_592, 135),
        Fraction(-20_344_665_088, 405),
    )
    velocity_third: Quadratic = (
        Fraction(283_893_638_336, 2187),
        Fraction(304_330_402_816, 10_935),
    )
    third_derivative = _quadratic_add(three_first_second, velocity_third)
    assert third_derivative == (
        Fraction(-1_886_490_966_272, 10_935),
        Fraction(-48_995_110_912, 2187),
    )
    slope, curvature, q_ratio, _ = _material_quantities(
        enstrophy,
        production,
        second_derivative,
        third_derivative,
        2,
    )

    assert slope == (Fraction(507_404, 231), Fraction(4928, 15))
    assert curvature == (
        Fraction(-61_425_369_007_808, 12_006_225),
        Fraction(-588_659_776, 405),
    )
    assert q_ratio == (Fraction(253_823, 121), Fraction(1568, 5))
    assert slope != (Fraction(0), Fraction(0))
    assert q_ratio != (Fraction(1), Fraction(0))
    assert curvature[0] < 0 and curvature[1] < 0


def test_restricted_triad_stationary_point_is_not_full_material_stationarity() -> None:
    modal_ratio: Quadratic = (Fraction(-3, 16), Fraction(1, 16))
    one: Quadratic = (Fraction(1), Fraction(0))
    numerator = _quadratic_subtract(
        _quadratic_subtract(
            (Fraction(2), Fraction(0)),
            _quadratic_scale(modal_ratio, 3),
        ),
        _quadratic_scale(_quadratic_square(modal_ratio, 73), 8),
    )
    derivative_of_numerator = _quadratic_subtract(
        (Fraction(-3), Fraction(0)),
        _quadratic_scale(modal_ratio, 16),
    )
    denominator = _quadratic_multiply(
        _quadratic_multiply(
            modal_ratio,
            _quadratic_add(one, modal_ratio),
            73,
        ),
        _quadratic_add(one, _quadratic_scale(modal_ratio, 2)),
        73,
    )

    assert numerator == (Fraction(0), Fraction(0))
    assert derivative_of_numerator == (Fraction(0), Fraction(-1))
    assert denominator[0] > 0 and denominator[1] > 0

    enstrophy: Quadratic = (Fraction(472, 3), Fraction(56, 3))
    production: Quadratic = (Fraction(3616, 27), Fraction(416, 27))
    second_derivative: Quadratic = (
        Fraction(893_056, 27),
        Fraction(104_576, 27),
    )
    third_derivative: Quadratic = (
        Fraction(-761_080_832, 1215),
        Fraction(-89_196_544, 1215),
    )
    slope, curvature, q_ratio, _ = _material_quantities(
        enstrophy,
        production,
        second_derivative,
        third_derivative,
        73,
    )

    assert slope == (Fraction(364, 3), Fraction(44, 3))
    assert curvature == (Fraction(-906_268, 27), Fraction(-535_012, 135))
    assert q_ratio == (Fraction(150), Fraction(17))
    assert slope[0] > 0 and slope[1] > 0
    assert curvature[0] < 0 and curvature[1] < 0


def test_known_triad_and_five_mode_shapes_have_explicit_nonstationary_tangents() -> None:
    known_modal_ratio: Quadratic = (Fraction(-1, 8), Fraction(1, 8))
    one: Quadratic = (Fraction(1), Fraction(0))
    triad_derivative = _quadratic_divide(
        _quadratic_subtract(
            _quadratic_subtract(
                (Fraction(2), Fraction(0)),
                _quadratic_scale(known_modal_ratio, 3),
            ),
            _quadratic_scale(_quadratic_square(known_modal_ratio, 17), 8),
        ),
        _quadratic_multiply(
            _quadratic_multiply(
                known_modal_ratio,
                _quadratic_add(one, known_modal_ratio),
                17,
            ),
            _quadratic_add(one, _quadratic_scale(known_modal_ratio, 2)),
            17,
        ),
        17,
    )

    assert triad_derivative == (Fraction(19, 4), Fraction(-5, 4))
    assert 25 * 17 > 19**2

    enstrophy_variation = Fraction(2) - Fraction(2)
    dissipation_variation = Fraction(4) - Fraction(4)
    stretching_fractional_variation = Fraction(1)
    five_mode_derivative = (
        4 * stretching_fractional_variation
        - 3 * enstrophy_variation / Fraction(7)
        - 3 * dissipation_variation / Fraction(22)
    )
    assert five_mode_derivative == 4


def test_proof_records_exact_scope_and_truth_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "G = N'_u[F] - nu Lambda F",
        "H = 2N(F) + N'_u[G] - nu Lambda G",
        "E''' = 3(F,G)_E + (u,H)_E",
        "N > 12b",
        "mathcal S union (mathcal S + mathcal S)",
        "D log Theta(v)[h]",
        "amplitude and translation directions",
        "quotient Hessian",
        "138 + 34 sqrt(17)",
        "253823/121 + (1568/5)sqrt(2)",
        "(-3 + sqrt(73))/16",
        "D log Theta[h_a-h_b] = 4",
        "does not establish full-space stationarity",
        "does not prove an unconditional regularity theorem",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "uniform immediate depletion is proved" not in proof
    assert "strict curvature follows from local maximality" not in proof
