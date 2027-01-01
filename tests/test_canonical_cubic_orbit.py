from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "canonical-cubic-orbit.md"

type Mode = tuple[int, int, int]
type Gaussian = tuple[Fraction, Fraction]
type Exponents = tuple[int, int]
type Polynomial = dict[Exponents, Gaussian]
type OracleVector = tuple[Polynomial, Polynomial, Polynomial]
type OracleField = dict[Mode, OracleVector]
type Quadratic73 = tuple[Fraction, Fraction]

ZERO_GAUSSIAN: Gaussian = (Fraction(0), Fraction(0))
ZERO_QUADRATIC: Quadratic73 = (Fraction(0), Fraction(0))
ROOT_73_SQUARED = 73


def _gaussian_add(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def _gaussian_negate(value: Gaussian) -> Gaussian:
    return -value[0], -value[1]


def _gaussian_multiply(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gaussian_conjugate(value: Gaussian) -> Gaussian:
    return value[0], -value[1]


def _polynomial(terms: dict[Exponents, Gaussian]) -> Polynomial:
    return {
        exponents: coefficient
        for exponents, coefficient in terms.items()
        if coefficient != ZERO_GAUSSIAN
    }


def _constant(real: Fraction | int = 0, imaginary: Fraction | int = 0) -> Polynomial:
    coefficient = Fraction(real), Fraction(imaginary)
    return {} if coefficient == ZERO_GAUSSIAN else {(0, 0): coefficient}


def _monomial(
    a_power: int,
    b_power: int,
    real: Fraction | int = 1,
    imaginary: Fraction | int = 0,
) -> Polynomial:
    coefficient = Fraction(real), Fraction(imaginary)
    return {} if coefficient == ZERO_GAUSSIAN else {(a_power, b_power): coefficient}


def _polynomial_add(left: Polynomial, right: Polynomial) -> Polynomial:
    result = dict(left)
    for exponents, coefficient in right.items():
        result[exponents] = _gaussian_add(
            result.get(exponents, ZERO_GAUSSIAN),
            coefficient,
        )
    return _polynomial(result)


def _polynomial_negate(value: Polynomial) -> Polynomial:
    return {exponents: _gaussian_negate(coefficient) for exponents, coefficient in value.items()}


def _polynomial_subtract(left: Polynomial, right: Polynomial) -> Polynomial:
    return _polynomial_add(left, _polynomial_negate(right))


def _polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_powers, left_coefficient in left.items():
        for right_powers, right_coefficient in right.items():
            powers = (
                left_powers[0] + right_powers[0],
                left_powers[1] + right_powers[1],
            )
            result[powers] = _gaussian_add(
                result.get(powers, ZERO_GAUSSIAN),
                _gaussian_multiply(left_coefficient, right_coefficient),
            )
    return _polynomial(result)


def _polynomial_scale(value: Polynomial, scalar: Fraction | int) -> Polynomial:
    factor = Fraction(scalar)
    return _polynomial(
        {
            exponents: (factor * coefficient[0], factor * coefficient[1])
            for exponents, coefficient in value.items()
        }
    )


def _polynomial_conjugate(value: Polynomial) -> Polynomial:
    return {exponents: _gaussian_conjugate(coefficient) for exponents, coefficient in value.items()}


def _polynomial_sum(values: tuple[Polynomial, ...]) -> Polynomial:
    total: Polynomial = {}
    for value in values:
        total = _polynomial_add(total, value)
    return total


def _vector_zero() -> OracleVector:
    return {}, {}, {}


def _vector_add(left: OracleVector, right: OracleVector) -> OracleVector:
    return (
        _polynomial_add(left[0], right[0]),
        _polynomial_add(left[1], right[1]),
        _polynomial_add(left[2], right[2]),
    )


def _vector_cross(left: OracleVector, right: OracleVector) -> OracleVector:
    return (
        _polynomial_subtract(
            _polynomial_multiply(left[1], right[2]),
            _polynomial_multiply(left[2], right[1]),
        ),
        _polynomial_subtract(
            _polynomial_multiply(left[2], right[0]),
            _polynomial_multiply(left[0], right[2]),
        ),
        _polynomial_subtract(
            _polynomial_multiply(left[0], right[1]),
            _polynomial_multiply(left[1], right[0]),
        ),
    )


def _vector_dot(left: OracleVector, right: OracleVector) -> Polynomial:
    return _polynomial_sum(
        (
            _polynomial_multiply(left[0], right[0]),
            _polynomial_multiply(left[1], right[1]),
            _polynomial_multiply(left[2], right[2]),
        )
    )


def _integer_vector(values: tuple[int, int, int], *, imaginary: bool = False) -> OracleVector:
    if imaginary:
        return tuple(_constant(imaginary=value) for value in values)  # type: ignore[return-value]
    return tuple(_constant(value) for value in values)  # type: ignore[return-value]


def _mode_cross(mode: Mode, value: OracleVector) -> OracleVector:
    mode_vector = _integer_vector(mode)
    crossed = _vector_cross(mode_vector, value)
    imaginary_unit = _constant(imaginary=1)
    return tuple(_polynomial_multiply(imaginary_unit, component) for component in crossed)  # type: ignore[return-value]


def _vector_conjugate(value: OracleVector) -> OracleVector:
    return tuple(_polynomial_conjugate(component) for component in value)  # type: ignore[return-value]


def _field_add_mode(field: OracleField, mode: Mode, value: OracleVector) -> None:
    combined = _vector_add(field.get(mode, _vector_zero()), value)
    if any(combined):
        field[mode] = combined
    elif mode in field:
        del field[mode]


def _set_hermitian_mode(field: OracleField, mode: Mode, value: OracleVector) -> None:
    field[mode] = value
    negative = -mode[0], -mode[1], -mode[2]
    field[negative] = _vector_conjugate(value)


def _field_add(left: OracleField, right: OracleField) -> OracleField:
    result = dict(left)
    for mode, value in right.items():
        _field_add_mode(result, mode, value)
    return result


def _field_curl(field: OracleField) -> OracleField:
    return {mode: _mode_cross(mode, value) for mode, value in field.items()}


def _field_cross_convolution(left: OracleField, right: OracleField) -> OracleField:
    result: OracleField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            mode: Mode = (
                left_mode[0] + right_mode[0],
                left_mode[1] + right_mode[1],
                left_mode[2] + right_mode[2],
            )
            _field_add_mode(result, mode, _vector_cross(left_value, right_value))
    return result


def _paired_inner(left: OracleField, right: OracleField) -> Polynomial:
    values: list[Polynomial] = []
    for mode, value in left.items():
        negative = -mode[0], -mode[1], -mode[2]
        if negative in right:
            values.append(_vector_dot(value, right[negative]))
    return _polynomial_sum(tuple(values))


def _canonical_field() -> OracleField:
    a = _monomial(1, 0)
    positive_imaginary_b = _monomial(0, 1, real=0, imaginary=1)
    negative_imaginary_b = _monomial(0, 1, real=0, imaginary=-1)
    zero: Polynomial = {}
    field: OracleField = {}
    _set_hermitian_mode(field, (0, 0, 1), (zero, a, zero))
    _set_hermitian_mode(field, (0, 1, 0), (a, zero, zero))
    _set_hermitian_mode(field, (1, 0, 0), (zero, zero, a))
    _set_hermitian_mode(field, (0, 1, -1), (negative_imaginary_b, zero, zero))
    _set_hermitian_mode(field, (0, 1, 1), (negative_imaginary_b, zero, zero))
    _set_hermitian_mode(field, (1, -1, 0), (zero, zero, negative_imaginary_b))
    _set_hermitian_mode(field, (1, 1, 0), (zero, zero, negative_imaginary_b))
    _set_hermitian_mode(field, (1, 0, -1), (zero, positive_imaginary_b, zero))
    _set_hermitian_mode(field, (1, 0, 1), (zero, negative_imaginary_b, zero))
    return field


def _kinetic_energy(field: OracleField) -> Polynomial:
    return _polynomial_scale(_paired_inner(field, field), Fraction(1, 2))


def _enstrophy(field: OracleField) -> Polynomial:
    vorticity = _field_curl(field)
    return _polynomial_scale(_paired_inner(vorticity, vorticity), Fraction(1, 2))


def _dissipation(field: OracleField) -> Polynomial:
    vorticity = _field_curl(field)
    weighted = {
        mode: tuple(
            _polynomial_scale(component, sum(value * value for value in mode))
            for component in vector
        )
        for mode, vector in vorticity.items()
    }
    return _paired_inner(vorticity, weighted)  # type: ignore[arg-type]


def _stretching(field: OracleField) -> Polynomial:
    vorticity = _field_curl(field)
    nonlinear_curl = _field_curl(_field_cross_convolution(field, vorticity))
    return _paired_inner(vorticity, nonlinear_curl)


def _quadratic_derivative(
    left: OracleField,
    right: OracleField,
    *,
    multiplier: int = 1,
) -> Polynomial:
    left_curl = _field_curl(left)
    right_curl = _field_curl(right)
    first = _paired_inner(left_curl, right_curl)
    second = _paired_inner(right_curl, left_curl)
    return _polynomial_scale(_polynomial_add(first, second), Fraction(multiplier, 2))


def _dissipation_derivative(field: OracleField, direction: OracleField) -> Polynomial:
    vorticity = _field_curl(field)
    direction_vorticity = _field_curl(direction)
    values: list[Polynomial] = []
    for mode, value in direction_vorticity.items():
        negative = -mode[0], -mode[1], -mode[2]
        if negative not in vorticity:
            continue
        wave_number_squared = sum(component * component for component in mode)
        values.append(
            _polynomial_scale(
                _vector_dot(value, vorticity[negative]),
                wave_number_squared,
            )
        )
    for mode, value in vorticity.items():
        negative = -mode[0], -mode[1], -mode[2]
        if negative not in direction_vorticity:
            continue
        wave_number_squared = sum(component * component for component in mode)
        values.append(
            _polynomial_scale(
                _vector_dot(value, direction_vorticity[negative]),
                wave_number_squared,
            )
        )
    return _polynomial_sum(tuple(values))


def _stretching_derivative(field: OracleField, direction: OracleField) -> Polynomial:
    vorticity = _field_curl(field)
    direction_vorticity = _field_curl(direction)
    nonlinear_curl = _field_curl(_field_cross_convolution(field, vorticity))
    nonlinear_variation = _field_add(
        _field_cross_convolution(direction, vorticity),
        _field_cross_convolution(field, direction_vorticity),
    )
    nonlinear_variation_curl = _field_curl(nonlinear_variation)
    return _polynomial_add(
        _paired_inner(direction_vorticity, nonlinear_curl),
        _paired_inner(vorticity, nonlinear_variation_curl),
    )


def _log_theta_derivative_numerator(field: OracleField, direction: OracleField) -> Polynomial:
    enstrophy = _enstrophy(field)
    stretching = _stretching(field)
    dissipation = _dissipation(field)
    enstrophy_derivative = _quadratic_derivative(field, direction)
    stretching_derivative = _stretching_derivative(field, direction)
    dissipation_derivative = _dissipation_derivative(field, direction)
    return _polynomial_sum(
        (
            _polynomial_scale(
                _polynomial_multiply(
                    stretching_derivative,
                    _polynomial_multiply(enstrophy, dissipation),
                ),
                4,
            ),
            _polynomial_scale(
                _polynomial_multiply(
                    enstrophy_derivative,
                    _polynomial_multiply(stretching, dissipation),
                ),
                -3,
            ),
            _polynomial_scale(
                _polynomial_multiply(
                    dissipation_derivative,
                    _polynomial_multiply(stretching, enstrophy),
                ),
                -3,
            ),
        )
    )


def _canonical_representative(mode: Mode) -> bool:
    return next(component for component in mode if component != 0) > 0


def _representative_cube_support(bandwidth: int) -> tuple[Mode, ...]:
    return tuple(
        (first, second, third)
        for first in range(-bandwidth, bandwidth + 1)
        for second in range(-bandwidth, bandwidth + 1)
        for third in range(-bandwidth, bandwidth + 1)
        if (first, second, third) != (0, 0, 0) and _canonical_representative((first, second, third))
    )


def _cross_integer(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _transverse_integer_basis(mode: Mode) -> tuple[Mode, Mode]:
    reference_index = min(range(3), key=lambda index: abs(mode[index]))
    reference = tuple(1 if index == reference_index else 0 for index in range(3))
    first = _cross_integer(reference, mode)  # type: ignore[arg-type]
    second = _cross_integer(mode, first)
    return first, second


def _direction_field(mode: Mode, vector: Mode, *, imaginary: bool) -> OracleField:
    direction: OracleField = {}
    _set_hermitian_mode(direction, mode, _integer_vector(vector, imaginary=imaginary))
    return direction


def _quadratic_add(left: Quadratic73, right: Quadratic73) -> Quadratic73:
    return left[0] + right[0], left[1] + right[1]


def _quadratic_multiply(left: Quadratic73, right: Quadratic73) -> Quadratic73:
    return (
        left[0] * right[0] + ROOT_73_SQUARED * left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _quadratic_scale(value: Quadratic73, scalar: Fraction | int) -> Quadratic73:
    factor = Fraction(scalar)
    return factor * value[0], factor * value[1]


def _quadratic_inverse(value: Quadratic73) -> Quadratic73:
    denominator = value[0] * value[0] - ROOT_73_SQUARED * value[1] * value[1]
    return value[0] / denominator, -value[1] / denominator


def _quadratic_divide(left: Quadratic73, right: Quadratic73) -> Quadratic73:
    return _quadratic_multiply(left, _quadratic_inverse(right))


def _quadratic_power(value: Quadratic73, exponent: int) -> Quadratic73:
    result: Quadratic73 = (Fraction(1), Fraction(0))
    for _ in range(exponent):
        result = _quadratic_multiply(result, value)
    return result


def _parity_reduction(value: Polynomial) -> dict[tuple[int, int], Quadratic73]:
    a_squared: Quadratic73 = (Fraction(29, 72), Fraction(-1, 72))
    b_squared: Quadratic73 = (Fraction(-5, 144), Fraction(1, 144))
    reduced: dict[tuple[int, int], Quadratic73] = {}
    for powers, coefficient in value.items():
        assert coefficient[1] == 0
        parity = powers[0] % 2, powers[1] % 2
        term = _quadratic_scale(
            _quadratic_multiply(
                _quadratic_power(a_squared, powers[0] // 2),
                _quadratic_power(b_squared, powers[1] // 2),
            ),
            coefficient[0],
        )
        reduced[parity] = _quadratic_add(reduced.get(parity, ZERO_QUADRATIC), term)
    return {
        parity: coefficient
        for parity, coefficient in reduced.items()
        if coefficient != ZERO_QUADRATIC
    }


def _even_polynomial_value(value: Polynomial) -> Quadratic73:
    reduced = _parity_reduction(value)
    assert set(reduced) <= {(0, 0)}
    return reduced.get((0, 0), ZERO_QUADRATIC)


def _mode_outer_residual_squared(field: OracleField, mode: Mode) -> Quadratic73:
    first, second = _transverse_integer_basis(mode)
    derivatives = tuple(
        _stretching_derivative(
            field,
            _direction_field(mode, vector, imaginary=imaginary),
        )
        for vector in (first, second)
        for imaginary in (False, True)
    )
    first_norm_squared = sum(component * component for component in first)
    second_norm_squared = sum(component * component for component in second)
    derivative_norm_squared = _polynomial_sum(
        (
            _polynomial_scale(
                _polynomial_multiply(derivatives[0], derivatives[0]),
                Fraction(1, first_norm_squared),
            ),
            _polynomial_scale(
                _polynomial_multiply(derivatives[1], derivatives[1]),
                Fraction(1, first_norm_squared),
            ),
            _polynomial_scale(
                _polynomial_multiply(derivatives[2], derivatives[2]),
                Fraction(1, second_norm_squared),
            ),
            _polynomial_scale(
                _polynomial_multiply(derivatives[3], derivatives[3]),
                Fraction(1, second_norm_squared),
            ),
        )
    )
    wave_number_squared = sum(component * component for component in mode)
    stretching_squared = _polynomial_multiply(_stretching(field), _stretching(field))
    return _quadratic_scale(
        _quadratic_divide(
            _even_polynomial_value(derivative_norm_squared),
            _even_polynomial_value(stretching_squared),
        ),
        Fraction(8, wave_number_squared),
    )


def _real_polynomial(terms: dict[Exponents, Fraction | int]) -> Polynomial:
    return {
        powers: (Fraction(coefficient), Fraction(0))
        for powers, coefficient in terms.items()
        if coefficient != 0
    }


def test_exact_sparse_oracle_recovers_the_canonical_invariants() -> None:
    field = _canonical_field()

    assert len(field) == 18
    assert _kinetic_energy(field) == _real_polynomial({(2, 0): 3, (0, 2): 6})
    assert _enstrophy(field) == _real_polynomial({(2, 0): 3, (0, 2): 12})
    assert _dissipation(field) == _real_polynomial({(2, 0): 6, (0, 2): 48})
    assert _stretching(field) == _real_polynomial({(2, 1): 12})


def test_unique_positive_two_amplitude_optimum_has_the_displayed_radicals() -> None:
    a_squared: Quadratic73 = (Fraction(29, 72), Fraction(-1, 72))
    b_squared: Quadratic73 = (Fraction(-5, 144), Fraction(1, 144))
    ratio_squared = _quadratic_divide(a_squared, b_squared)

    assert ratio_squared == (Fraction(3), Fraction(1))
    assert _quadratic_add(
        _quadratic_scale(a_squared, 3),
        _quadratic_scale(b_squared, 6),
    ) == (Fraction(1), Fraction(0))
    assert (
        _quadratic_add(
            _quadratic_multiply(ratio_squared, ratio_squared),
            _quadratic_add(
                _quadratic_scale(ratio_squared, -6),
                (Fraction(-64), Fraction(0)),
            ),
        )
        == ZERO_QUADRATIC
    )


def test_exact_first_variation_vanishes_on_all_52_bandwidth_one_coordinates() -> None:
    field = _canonical_field()
    tested_directions = 0
    for mode in _representative_cube_support(1):
        for vector in _transverse_integer_basis(mode):
            for imaginary in (False, True):
                numerator = _log_theta_derivative_numerator(
                    field,
                    _direction_field(mode, vector, imaginary=imaginary),
                )
                assert _parity_reduction(numerator) == {}
                tested_directions += 1

    assert tested_directions == 52


def test_exact_bandwidth_two_outer_residual_is_positive_and_algebraic() -> None:
    field = _canonical_field()
    active_support = frozenset(_representative_cube_support(1))
    contributions: dict[tuple[int, int, int], list[Quadratic73]] = {}
    total = ZERO_QUADRATIC
    nonzero_modes = 0
    for mode in _representative_cube_support(2):
        if mode in active_support:
            continue
        contribution = _mode_outer_residual_squared(field, mode)
        if contribution == ZERO_QUADRATIC:
            continue
        sorted_components = sorted(abs(component) for component in mode)
        mode_type: Mode = (
            sorted_components[0],
            sorted_components[1],
            sorted_components[2],
        )
        contributions.setdefault(mode_type, []).append(contribution)
        total = _quadratic_add(total, contribution)
        nonzero_modes += 1

    assert nonzero_modes == 24
    assert sorted(contributions) == [(0, 1, 2), (1, 1, 2)]
    assert contributions[(0, 1, 2)].count((Fraction(87, 80), Fraction(3, 80))) == 6
    assert contributions[(0, 1, 2)].count((Fraction(29, 1200), Fraction(1, 1200))) == 6
    assert contributions[(1, 1, 2)] == [(Fraction(-7, 432), Fraction(13, 432))] * 12
    assert total == (Fraction(1457, 225), Fraction(133, 225))


def test_float_bridge_matches_the_e1_cluster_values() -> None:
    root_73 = math.sqrt(73.0)
    a_squared = (29.0 - root_73) / 72.0
    b_squared = (root_73 - 5.0) / 144.0
    volume = (2.0 * math.pi) ** 3
    enstrophy = 3.0 * a_squared + 12.0 * b_squared
    dissipation = 6.0 * a_squared + 48.0 * b_squared
    stretching = 12.0 * a_squared * math.sqrt(b_squared) / math.sqrt(volume)
    theta = math.pi**4 * stretching**4 / (32.0 * enstrophy**3 * dissipation**3)
    residual_squared = (1457.0 + 133.0 * root_73) / 225.0

    assert math.log(theta) == -16.00993328460008
    assert math.isclose(
        math.sqrt(residual_squared),
        3.394997953281813,
        rel_tol=0.0,
        abs_tol=2.0e-15,
    )


def test_proof_records_the_exact_theorem_and_numerical_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())

    required = (
        "r^2=3+sqrt(73)",
        "a^2=(29-sqrt(73))/72",
        "b^2=(sqrt(73)-5)/144",
        "(1457+133sqrt(73))/225",
        "all 52 real bandwidth-one directions",
        "E1 numerical evidence",
        "does not prove uniqueness among all bandwidth-one fields",
        "is not a full-space stationary field",
        "does not prove global regularity",
        "does not solve the Clay Millennium problem",
    )
    for statement in required:
        assert statement in proof
