from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import test_bandwidth_two_nine_rank_three_obstruction as nine
import test_bandwidth_two_seven_support_obstruction as seven

type Gaussian = tuple[Fraction, Fraction]
type IntegerPolynomial = dict[Monomial, int]
type Mode = tuple[int, int, int]
type Monomial = tuple[int, ...]
type ParamMonomial = tuple[int, ...]
type ParamPolynomial = dict[ParamMonomial, Gaussian]
type Variable = tuple[Mode, int]

ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = ROOT / "proofs" / "bandwidth-two-nine-component-obstruction.md"
ZERO_MODE: Mode = (0, 0, 0)
PLANE_NORMAL: Mode = (1, 0, 0)
ZERO: Gaussian = (Fraction(0), Fraction(0))
ONE: Gaussian = (Fraction(1), Fraction(0))
IMAGINARY_UNIT: Gaussian = (Fraction(0), Fraction(1))
SUPPORT: tuple[Mode, ...] = (
    (0, 0, 1),
    (0, 0, 2),
    (0, 1, -2),
    (0, 1, -1),
    (0, 1, 0),
    (0, 1, 1),
    (0, 2, -2),
    (0, 2, -1),
    (0, 2, 0),
)
FORCED_PLANAR = frozenset(
    {
        (0, 0, 2),
        (0, 1, -2),
        (0, 1, 1),
        (0, 2, -2),
        (0, 2, -1),
        (0, 2, 0),
    }
)
COORDINATE_NAMES = dict(
    (
        ((0, 0, 1), ("p", "a")),
        ((0, 0, 2), ("b", "B")),
        ((0, 1, -2), ("c", "C")),
        ((0, 1, -1), ("d", "n")),
        ((0, 1, 0), ("e", "m")),
        ((0, 1, 1), ("f", "F")),
        ((0, 2, -2), ("g", "G")),
        ((0, 2, -1), ("h", "H")),
        ((0, 2, 0), ("ell", "L")),
    )
)
PARAMETERS = (
    "a",
    "abar",
    "n",
    "nbar",
    "m",
    "mbar",
    "p",
    "pbar",
    "d",
    "dbar",
    "e",
    "ebar",
    "tau",
)


def _gadd(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def _gmul(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gconjugate(value: Gaussian) -> Gaussian:
    return value[0], -value[1]


def _gscale(value: Gaussian, scalar: Fraction | int) -> Gaussian:
    return value[0] * scalar, value[1] * scalar


def _positive(mode: Mode) -> bool:
    return mode > ZERO_MODE


def _basis(mode: Mode) -> tuple[Mode, Mode]:
    return seven._cross(PLANE_NORMAL, seven._canonical(mode)), PLANE_NORMAL


def _variables(restricted: bool) -> tuple[tuple[Variable, ...], dict[Variable, Mode]]:
    variables: list[Variable] = []
    vectors: dict[Variable, Mode] = {}
    for mode in sorted(seven._signed_support(SUPPORT)):
        representative = seven._canonical(mode)
        for polarization, vector in enumerate(_basis(mode)):
            if restricted and representative in FORCED_PLANAR and polarization == 1:
                continue
            variable = mode, polarization
            variables.append(variable)
            vectors[variable] = vector
    return tuple(variables), vectors


def _label(index: int, variables: tuple[Variable, ...]) -> str:
    mode, polarization = variables[index]
    name = COORDINATE_NAMES[seven._canonical(mode)][polarization]
    return name if _positive(mode) else f"bar({name})"


def _positive_outer_rows(
    variables: tuple[Variable, ...], vectors: dict[Variable, Mode]
) -> tuple[tuple[Mode, int, IntegerPolynomial], ...]:
    rows: list[tuple[Mode, int, IntegerPolynomial]] = []
    absent = seven._absent_set(seven._signed_support(SUPPORT))
    for output in sorted(mode for mode in absent if _positive(mode)):
        for polarization, vector in enumerate(_basis(output)):
            polynomial = seven._derivative_polynomial(output, vector, variables, vectors)
            if polynomial:
                rows.append((output, polarization, polynomial))
    return tuple(rows)


def _labeled_rows() -> tuple[tuple[Mode, int, tuple[tuple[int, str, str], ...]], ...]:
    variables, vectors = _variables(restricted=True)
    return tuple(
        (
            output,
            polarization,
            tuple(
                (coefficient, _label(left, variables), _label(right, variables))
                for (left, right), coefficient in sorted(polynomial.items())
            ),
        )
        for output, polarization, polynomial in _positive_outer_rows(variables, vectors)
    )


def _exponent(**powers: int) -> ParamMonomial:
    return tuple(powers.get(parameter, 0) for parameter in PARAMETERS)


def _term(coefficient: Gaussian, **powers: int) -> ParamPolynomial:
    return {_exponent(**powers): coefficient}


def _add_param(left: ParamPolynomial, right: ParamPolynomial) -> ParamPolynomial:
    result: defaultdict[ParamMonomial, Gaussian] = defaultdict(lambda: ZERO)
    for polynomial in (left, right):
        for monomial, coefficient in polynomial.items():
            result[monomial] = _gadd(result[monomial], coefficient)
    return {
        monomial: coefficient
        for monomial, coefficient in result.items()
        if coefficient != ZERO
    }


def _multiply_param(left: ParamPolynomial, right: ParamPolynomial) -> ParamPolynomial:
    result: defaultdict[ParamMonomial, Gaussian] = defaultdict(lambda: ZERO)
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial = tuple(
                first + second
                for first, second in zip(left_monomial, right_monomial, strict=True)
            )
            result[monomial] = _gadd(
                result[monomial], _gmul(left_coefficient, right_coefficient)
            )
    return {
        monomial: coefficient
        for monomial, coefficient in result.items()
        if coefficient != ZERO
    }


def _scale_param(polynomial: ParamPolynomial, coefficient: Gaussian) -> ParamPolynomial:
    return {
        monomial: _gmul(coefficient, value)
        for monomial, value in polynomial.items()
        if _gmul(coefficient, value) != ZERO
    }


def _conjugate_param(polynomial: ParamPolynomial) -> ParamPolynomial:
    swap = dict(
        (
            ("a", "abar"),
            ("abar", "a"),
            ("n", "nbar"),
            ("nbar", "n"),
            ("m", "mbar"),
            ("mbar", "m"),
            ("p", "pbar"),
            ("pbar", "p"),
            ("d", "dbar"),
            ("dbar", "d"),
            ("e", "ebar"),
            ("ebar", "e"),
            ("tau", "tau"),
        )
    )
    result: ParamPolynomial = {}
    for monomial, coefficient in polynomial.items():
        powers = {
            swap[parameter]: monomial[index]
            for index, parameter in enumerate(PARAMETERS)
            if monomial[index]
        }
        result[_exponent(**powers)] = _gconjugate(coefficient)
    return result


def _component_coordinates() -> dict[str, ParamPolynomial]:
    return dict(
        (
            ("p", _term(ONE, p=1)),
            ("a", _term(ONE, a=1)),
            ("b", _term(IMAGINARY_UNIT, tau=1, a=2)),
            ("B", {}),
            ("c", _term(_gscale(IMAGINARY_UNIT, Fraction(16, 9)), tau=1, n=1, abar=1)),
            ("C", {}),
            ("d", _term(ONE, d=1)),
            ("n", _term(ONE, n=1)),
            ("e", _term(ONE, e=1)),
            ("m", _term(ONE, m=1)),
            ("f", _term(_gscale(IMAGINARY_UNIT, 2), tau=1, m=1, a=1)),
            ("F", {}),
            ("g", _term(_gscale(IMAGINARY_UNIT, Fraction(22, 27)), tau=1, n=2)),
            ("G", {}),
            ("h", _term(_gscale(IMAGINARY_UNIT, Fraction(16, 9)), tau=1, m=1, n=1)),
            ("H", {}),
            ("ell", _term(IMAGINARY_UNIT, tau=1, m=2)),
            ("L", {}),
        )
    )


def _component_substitution(variables: tuple[Variable, ...]) -> tuple[ParamPolynomial, ...]:
    coordinates = _component_coordinates()
    result: list[ParamPolynomial] = []
    for mode, polarization in variables:
        polynomial = coordinates[COORDINATE_NAMES[seven._canonical(mode)][polarization]]
        result.append(polynomial if _positive(mode) else _conjugate_param(polynomial))
    return tuple(result)


def _substitute(
    polynomial: dict[Monomial, int] | dict[Monomial, Fraction],
    substitutions: tuple[ParamPolynomial, ...],
) -> ParamPolynomial:
    total: ParamPolynomial = {}
    for monomial, coefficient in polynomial.items():
        term = _term((Fraction(coefficient), Fraction(0)))
        for index in monomial:
            term = _multiply_param(term, substitutions[index])
        total = _add_param(total, term)
    return total


def _parameter_values() -> tuple[Gaussian, ...]:
    values = dict(
        (
            ("a", (Fraction(351), Fraction(0))),
            ("abar", (Fraction(351), Fraction(0))),
            ("n", (Fraction(702), Fraction(0))),
            ("nbar", (Fraction(702), Fraction(0))),
            ("m", (Fraction(351), Fraction(0))),
            ("mbar", (Fraction(351), Fraction(0))),
            ("p", ZERO),
            ("pbar", ZERO),
            ("d", ZERO),
            ("dbar", ZERO),
            ("e", (Fraction(0), Fraction(351))),
            ("ebar", (Fraction(0), Fraction(-351))),
            ("tau", (Fraction(1, 351), Fraction(0))),
        )
    )
    return tuple(values[parameter] for parameter in PARAMETERS)


def _evaluate_param(polynomial: ParamPolynomial, values: tuple[Gaussian, ...]) -> Gaussian:
    total = ZERO
    for monomial, coefficient in polynomial.items():
        term = coefficient
        for index, exponent in enumerate(monomial):
            for _ in range(exponent):
                term = _gmul(term, values[index])
        total = _gadd(total, term)
    return total


def _evaluate_integer(polynomial: IntegerPolynomial, values: tuple[Gaussian, ...]) -> Gaussian:
    total = ZERO
    for monomial, coefficient in polynomial.items():
        term = (Fraction(coefficient), Fraction(0))
        for index in monomial:
            term = _gmul(term, values[index])
        total = _gadd(total, term)
    return total


def _real_jacobian(
    rows: tuple[IntegerPolynomial, ...],
    variables: tuple[Variable, ...],
    values: tuple[Gaussian, ...],
) -> list[list[Fraction]]:
    positive_variables = tuple(variable for variable in variables if _positive(variable[0]))
    signed_index = {variable: index for index, variable in enumerate(variables)}
    matrix: list[list[Fraction]] = []
    for polynomial in rows:
        complex_columns: list[Gaussian] = []
        for mode, polarization in positive_variables:
            positive_index = signed_index[(mode, polarization)]
            negative_index = signed_index[(seven._negate(mode), polarization)]
            for quadrature in range(2):
                derivative = ZERO
                for monomial, coefficient in polynomial.items():
                    for position, index in enumerate(monomial):
                        if index not in (positive_index, negative_index):
                            continue
                        factor = (
                            ONE
                            if quadrature == 0
                            else IMAGINARY_UNIT
                            if index == positive_index
                            else _gconjugate(IMAGINARY_UNIT)
                        )
                        term = _gscale(factor, coefficient)
                        for other_position, other_index in enumerate(monomial):
                            if other_position != position:
                                term = _gmul(term, values[other_index])
                        derivative = _gadd(derivative, term)
                complex_columns.append(derivative)
        matrix.append([value[0] for value in complex_columns])
        matrix.append([value[1] for value in complex_columns])
    return matrix


def _rational_rank(matrix: list[list[Fraction]]) -> int:
    work = [row[:] for row in matrix if any(row)]
    if not work:
        return 0
    pivot_row = 0
    for column in range(len(work[0])):
        pivot = next((row for row in range(pivot_row, len(work)) if work[row][column]), None)
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        scale = work[pivot_row][column]
        work[pivot_row] = [value / scale for value in work[pivot_row]]
        for row in range(len(work)):
            if row == pivot_row or not work[row][column]:
                continue
            multiple = work[row][column]
            work[row] = [
                value - multiple * pivot_value
                for value, pivot_value in zip(work[row], work[pivot_row], strict=True)
            ]
        pivot_row += 1
        if pivot_row == len(work):
            break
    return pivot_row


def _expected_physical_stretching() -> ParamPolynomial:
    result: ParamPolynomial = {}
    for coefficient, powers in (
        (_gconjugate(IMAGINARY_UNIT), {"n": 1, "a": 1, "ebar": 1}),
        (IMAGINARY_UNIT, {"nbar": 1, "abar": 1, "e": 1}),
        (_gconjugate(IMAGINARY_UNIT), {"n": 1, "p": 1, "mbar": 1}),
        (IMAGINARY_UNIT, {"nbar": 1, "pbar": 1, "m": 1}),
        ((Fraction(32, 9), Fraction(0)), {"tau": 1, "n": 1, "nbar": 1, "a": 1, "abar": 1}),
        (
            (Fraction(-32, 9), Fraction(0)),
            {"tau": 1, "n": 1, "nbar": 1, "m": 1, "mbar": 1},
        ),
    ):
        result = _add_param(result, _term(coefficient, **powers))
    return result


def test_outer_component_has_exact_six_binomials_and_dimension_thirteen() -> None:
    forced, _, _ = nine._restriction_data(SUPPORT)
    assert forced == tuple(sorted(FORCED_PLANAR))
    assert len(seven._absent_set(seven._signed_support(SUPPORT))) == 42
    assert _labeled_rows() == (
        ((0, 1, -3), 1, ((-16, "bar(n)", "b"), (-9, "bar(c)", "a"))),
        ((0, 1, 2), 1, ((4, "bar(f)", "bar(a)"), (-8, "bar(m)", "bar(b)"))),
        ((0, 2, -3), 1, ((-24, "bar(g)", "a"), (11, "bar(n)", "bar(c)"))),
        ((0, 2, 1), 1, ((8, "bar(ell)", "bar(a)"), (-4, "bar(f)", "bar(m)"))),
        ((0, 3, -2), 1, ((-11, "bar(h)", "bar(n)"), (24, "bar(g)", "bar(m)"))),
        ((0, 3, -1), 1, ((-16, "bar(ell)", "bar(n)"), (9, "bar(h)", "bar(m)"))),
    )

    variables, vectors = _variables(restricted=False)
    rows = _positive_outer_rows(variables, vectors)
    assert len(rows) == 34
    substitutions = _component_substitution(variables)
    assert all(_substitute(polynomial, substitutions) == {} for _, _, polynomial in rows)

    parameter_values = _parameter_values()
    values = tuple(_evaluate_param(polynomial, parameter_values) for polynomial in substitutions)
    assert all(_evaluate_integer(polynomial, values) == ZERO for _, _, polynomial in rows)
    jacobian = _real_jacobian(tuple(polynomial for _, _, polynomial in rows), variables, values)
    assert _rational_rank(jacobian) == 23
    assert 36 - _rational_rank(jacobian) == 13


def test_physical_stretching_and_occupied_normal_obstruction_are_exact() -> None:
    variables, vectors = _variables(restricted=False)
    substitutions = _component_substitution(variables)
    stripped_stretching = seven._stretching_polynomial(variables, vectors)
    physical_stretching = _scale_param(
        _substitute(stripped_stretching, substitutions), IMAGINARY_UNIT
    )
    assert physical_stretching == _expected_physical_stretching()

    occupied_mode = (0, 0, 2)
    positive_covector = seven._derivative_polynomial(
        occupied_mode, PLANE_NORMAL, variables, vectors
    )
    negative_covector = seven._derivative_polynomial(
        seven._negate(occupied_mode), PLANE_NORMAL, variables, vectors
    )
    expected_covector = _term(
        _gscale(IMAGINARY_UNIT, Fraction(8, 3)), tau=1, mbar=1, n=1, abar=1
    )
    assert _substitute(positive_covector, substitutions) == expected_covector

    parameter_values = _parameter_values()
    values = tuple(_evaluate_param(polynomial, parameter_values) for polynomial in substitutions)
    positive_value = _evaluate_integer(positive_covector, values)
    negative_value = _evaluate_integer(negative_covector, values)
    assert positive_value == negative_value == (Fraction(0), Fraction(657_072))
    assert _gmul(IMAGINARY_UNIT, _gadd(positive_value, negative_value)) == (
        Fraction(-1_314_144),
        Fraction(0),
    )

    field = nine._hermitian_field()
    direction = nine._hermitian_direction(occupied_mode, PLANE_NORMAL, 0)
    assert nine._real_inner(nine._curl(field), nine._curl(direction)) == ZERO
    assert nine._gscale(
        nine._real_inner(nine._curl(direction), nine._curl(nine._laplacian(field))), 2
    ) == ZERO
    assert nine._physical_derivative(field, direction) == (
        Fraction(-1_314_144),
        Fraction(0),
    )


def test_component_proof_records_family_specific_non_clay_scope() -> None:
    text = PROOF_PATH.read_text()
    assert "13-dimensional" in text
    assert "(8 i tau/3) conj(m)n conj(a)" in text
    assert "50 positive off-plane representatives" in text
    assert "2D3C" in text
    assert "not a proof of the Clay problem" in text
