from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

type Mode = tuple[int, int, int]
type RationalInterval = tuple[Fraction, Fraction]
type ComplexInterval = tuple[RationalInterval, RationalInterval]
type ComplexVector = tuple[ComplexInterval, ComplexInterval, ComplexInterval]
type RealVector = tuple[RationalInterval, RationalInterval, RationalInterval]

SOURCE_RADIUS = 16
CONTAINER_RADIUS = 32
SOURCE_REPRESENTATIVES = 8_535
SOURCE_SIGNED_MODES = 17_070
CONTAINER_REPRESENTATIVES = 68_529
CONTAINER_REAL_COORDINATES = 274_116
PRECISIONS = (128, 160, 192)
SQRT_STEPS = 280
EXPECTED_RHO32_SHA256 = "78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56"
EXPECTED_PAIR_COUNTS = (16_276, 16_276, 16_276, 16_276, 15_946, 15_288)
SEMANTIC_ROWS = (
    ((0, 0, 1), 0, 0, 0),
    ((0, 1, 0), 2, 62, 250),
    ((1, 0, 0), 1, 3_204, 12_817),
    ((1, 0, 0), 0, 3_204, 12_816),
    ((0, 1, -1), 3, 61, 247),
    ((2, 0, 1), 2, 6_406, 25_626),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical(mode: Mode) -> bool:
    return next(component for component in mode if component != 0) > 0


def _radial_support(radius: int) -> tuple[Mode, ...]:
    modes: list[Mode] = []
    for first, second, third in itertools.product(range(-radius + 1, radius), repeat=3):
        mode = first, second, third
        if (
            mode != (0, 0, 0)
            and sum(component * component for component in mode) < radius * radius
            and _canonical(mode)
        ):
            modes.append(mode)
    return tuple(modes)


def _dyadic_token(token: str) -> Fraction:
    return Fraction.from_float(float(token))


def _load_dyadics(path: Path) -> tuple[Fraction, ...]:
    raw: object = json.loads(path.read_text(), parse_float=_dyadic_token, parse_int=Fraction)
    if not isinstance(raw, list) or not all(isinstance(value, Fraction) for value in raw):
        raise ValueError("rho32 must be a JSON array of binary64 numbers")
    return tuple(raw)


def _fraction(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def _interval(value: RationalInterval) -> dict[str, dict[str, int]]:
    return {"lower": _fraction(value[0]), "upper": _fraction(value[1])}


def _rational_digest(values: tuple[Fraction, ...]) -> str:
    payload = [[value.numerator, value.denominator] for value in values]
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def _support_digest(modes: tuple[Mode, ...]) -> str:
    encoded = json.dumps(modes, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def _point(value: Fraction | int) -> RationalInterval:
    rational = Fraction(value)
    return rational, rational


def _negate(value: RationalInterval) -> RationalInterval:
    return -value[1], -value[0]


def _add(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return left[0] + right[0], left[1] + right[1]


def _subtract(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return left[0] - right[1], left[1] - right[0]


def _multiply(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


def _scale(value: RationalInterval, factor: Fraction | int) -> RationalInterval:
    rational = Fraction(factor)
    if rational >= 0:
        return value[0] * rational, value[1] * rational
    return value[1] * rational, value[0] * rational


def _divide(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    if right[0] <= 0:
        raise ValueError("directed interval division requires a positive denominator")
    return _multiply(left, (1 / right[1], 1 / right[0]))


def _sqrt_interval(value: Fraction, steps: int = SQRT_STEPS) -> RationalInterval:
    if value <= 0:
        raise ValueError("square root input must be positive")
    lower = Fraction(0)
    upper = max(Fraction(1), value)
    for _ in range(steps):
        midpoint = (lower + upper) / 2
        if midpoint * midpoint <= value:
            lower = midpoint
        else:
            upper = midpoint
    return lower, upper


def _fixed(value: RationalInterval, precision: int) -> RationalInterval:
    scale = 1 << precision
    lower = value[0].numerator * scale // value[0].denominator
    upper = -((-value[1].numerator * scale) // value[1].denominator)
    return Fraction(lower, scale), Fraction(upper, scale)


def _inverse_sqrt(value: Fraction, precision: int) -> RationalInterval:
    square_root = _sqrt_interval(value)
    return _fixed((1 / square_root[1], 1 / square_root[0]), precision)


def _transverse_basis(mode: Mode, precision: int) -> tuple[RealVector, RealVector]:
    reference = min(range(3), key=lambda index: abs(mode[index]))
    squared_length = sum(component * component for component in mode)
    transverse_squared = squared_length - mode[reference] ** 2
    first_numerator = (
        (0, -mode[2], mode[1]),
        (mode[2], 0, -mode[0]),
        (-mode[1], mode[0], 0),
    )[reference]
    first_inverse = _inverse_sqrt(Fraction(transverse_squared), precision)
    first = tuple(_scale(first_inverse, component) for component in first_numerator)
    second_numerator = tuple(
        (squared_length if index == reference else 0) - mode[index] * mode[reference]
        for index in range(3)
    )
    second_inverse = _inverse_sqrt(Fraction(squared_length * transverse_squared), precision)
    second = tuple(_scale(second_inverse, component) for component in second_numerator)
    return first, second  # type: ignore[return-value]


def _complex_add(left: ComplexInterval, right: ComplexInterval) -> ComplexInterval:
    return _add(left[0], right[0]), _add(left[1], right[1])


def _complex_subtract(left: ComplexInterval, right: ComplexInterval) -> ComplexInterval:
    return _subtract(left[0], right[0]), _subtract(left[1], right[1])


def _complex_multiply(left: ComplexInterval, right: ComplexInterval) -> ComplexInterval:
    real = _subtract(_multiply(left[0], right[0]), _multiply(left[1], right[1]))
    imaginary = _add(_multiply(left[0], right[1]), _multiply(left[1], right[0]))
    return real, imaginary


def _complex_scale(value: ComplexInterval, factor: Fraction | int) -> ComplexInterval:
    return _scale(value[0], factor), _scale(value[1], factor)


def _multiply_by_i(value: ComplexInterval) -> ComplexInterval:
    return _negate(value[1]), value[0]


def _complex_dot(left: ComplexVector, right: ComplexVector) -> ComplexInterval:
    total = (_point(0), _point(0))
    for left_component, right_component in zip(left, right, strict=True):
        total = _complex_add(total, _complex_multiply(left_component, right_component))
    return total


def _complex_integer_dot(value: ComplexVector, vector: Mode) -> ComplexInterval:
    total = (_point(0), _point(0))
    for component, factor in zip(value, vector, strict=True):
        total = _complex_add(total, _complex_scale(component, factor))
    return total


def _real_complex_dot(value: RealVector, vector: ComplexVector) -> ComplexInterval:
    total = (_point(0), _point(0))
    for factor, component in zip(value, vector, strict=True):
        total = _complex_add(
            total,
            (_multiply(factor, component[0]), _multiply(factor, component[1])),
        )
    return total


def _coefficient_rows(
    values: tuple[Fraction, ...], precision: int
) -> tuple[dict[Mode, ComplexVector], tuple[Mode, ...], tuple[Mode, ...]]:
    source = _radial_support(SOURCE_RADIUS)
    container = _radial_support(CONTAINER_RADIUS)
    if len(source) != SOURCE_REPRESENTATIVES or len(container) != CONTAINER_REPRESENTATIVES:
        raise ValueError("radial support census drifted")
    if len(values) != 4 * len(container):
        raise ValueError("rho32 coordinate census drifted")
    by_mode = {mode: values[4 * index : 4 * index + 4] for index, mode in enumerate(container)}
    if any(
        coordinate
        for mode, row in by_mode.items()
        if sum(component * component for component in mode) >= SOURCE_RADIUS**2
        for coordinate in row
    ):
        raise ValueError("rho32 contains a nonzero coordinate outside strict rho16 support")
    coefficients: dict[Mode, ComplexVector] = {}
    for mode in source:
        first, second = _transverse_basis(mode, precision)
        q0, q1, q2, q3 = by_mode[mode]
        components: list[ComplexInterval] = []
        for index in range(3):
            real = _add(_scale(first[index], q0), _scale(second[index], q2))
            imaginary = _add(_scale(first[index], q1), _scale(second[index], q3))
            components.append((real, imaginary))
        positive = tuple(components)
        negative = tuple((component[0], _negate(component[1])) for component in positive)
        coefficients[mode] = positive  # type: ignore[assignment]
        coefficients[tuple(-component for component in mode)] = negative  # type: ignore[index,assignment]
    signed = tuple(sorted(coefficients))
    if len(signed) != SOURCE_SIGNED_MODES:
        raise ValueError("signed support census drifted")
    return coefficients, source, container


def _nonlinear_coordinate(
    mode: Mode,
    component: int,
    coefficients: dict[Mode, ComplexVector],
    q_squared: Fraction,
    precision: int,
) -> tuple[RationalInterval, int]:
    total: list[ComplexInterval] = [(_point(0), _point(0)) for _ in range(3)]
    pair_count = 0
    for left_mode, left in coefficients.items():
        right_mode = tuple(mode[index] - left_mode[index] for index in range(3))
        right = coefficients.get(right_mode)  # type: ignore[arg-type]
        if right is None:
            continue
        pair_count += 1
        scalar_a = _complex_dot(left, right)
        scalar_b = _complex_integer_dot(left, right_mode)  # type: ignore[arg-type]
        for index in range(3):
            inside = _complex_subtract(
                _complex_scale(scalar_a, right_mode[index]),
                _complex_multiply(right[index], scalar_b),
            )
            total[index] = _complex_add(total[index], _multiply_by_i(inside))
    basis = _transverse_basis(mode, precision)[component // 2]
    coordinate = _real_complex_dot(basis, tuple(total))  # type: ignore[arg-type]
    selected = coordinate[0] if component % 2 == 0 else coordinate[1]
    normalized = _scale(selected, 1 / q_squared)
    sqrt_two = _fixed(_sqrt_interval(Fraction(2)), precision)
    return _multiply(sqrt_two, normalized), pair_count


def _linear_coordinates(
    mode: Mode,
    component: int,
    parameter_index: int,
    values: tuple[Fraction, ...],
    q_squared: Fraction,
    precision: int,
) -> tuple[
    RationalInterval,
    RationalInterval,
    RationalInterval,
    RationalInterval,
    RationalInterval,
]:
    sqrt_two = _fixed(_sqrt_interval(Fraction(2)), precision)
    inverse_q = _inverse_sqrt(q_squared, precision)

    def normalized(index: int) -> RationalInterval:
        return _scale(_multiply(sqrt_two, inverse_q), values[index])

    value = normalized(parameter_index)
    if component % 2 == 0:
        opposite = normalized(parameter_index + 1)
        derivatives = tuple(_scale(opposite, -wave_number) for wave_number in mode)
    else:
        opposite = normalized(parameter_index - 1)
        derivatives = tuple(_scale(opposite, wave_number) for wave_number in mode)
    shell = sum(wave_number * wave_number for wave_number in mode)
    laplacian = _scale(value, shell)
    return value, derivatives[0], derivatives[1], derivatives[2], laplacian


def _gram_shift(
    matrix: tuple[tuple[RationalInterval, ...], ...],
    precision: int,
) -> tuple[tuple[RationalInterval, ...], ...]:
    rows: list[tuple[RationalInterval, ...]] = []
    for left in range(6):
        row: list[RationalInterval] = []
        for right in range(6):
            value = _point(0)
            for matrix_row in matrix:
                value = _add(value, _multiply(matrix_row[left], matrix_row[right]))
            if left == right:
                value = _subtract(value, _point(Fraction(1, 625)))
            row.append(_fixed(value, precision))
        rows.append(tuple(row))
    return tuple(rows)


def _interval_ldl(
    matrix: tuple[tuple[RationalInterval, ...], ...],
    precision: int,
) -> tuple[tuple[tuple[RationalInterval, ...], ...], tuple[RationalInterval, ...]]:
    lower: list[list[RationalInterval]] = [[_point(0) for _ in range(6)] for _ in range(6)]
    diagonal: list[RationalInterval] = []
    for column in range(6):
        lower[column][column] = _point(1)
        pivot = matrix[column][column]
        for inner in range(column):
            pivot = _fixed(
                _subtract(
                    pivot,
                    _multiply(
                        _multiply(lower[column][inner], lower[column][inner]), diagonal[inner]
                    ),
                ),
                precision,
            )
        if pivot[0] <= 0:
            raise ValueError(f"directed LDL pivot {column} is not strictly positive")
        diagonal.append(pivot)
        for row in range(column + 1, 6):
            numerator = matrix[row][column]
            for inner in range(column):
                numerator = _fixed(
                    _subtract(
                        numerator,
                        _multiply(
                            _multiply(lower[row][inner], lower[column][inner]), diagonal[inner]
                        ),
                    ),
                    precision,
                )
            lower[row][column] = _fixed(_divide(numerator, pivot), precision)
    return tuple(tuple(row) for row in lower), tuple(diagonal)


def _nested(
    inner: tuple[tuple[RationalInterval, ...], ...],
    outer: tuple[tuple[RationalInterval, ...], ...],
) -> bool:
    return all(
        outer_value[0] <= inner_value[0] <= inner_value[1] <= outer_value[1]
        for inner_row, outer_row in zip(inner, outer, strict=True)
        for inner_value, outer_value in zip(inner_row, outer_row, strict=True)
    )


def _precision_result(
    values: tuple[Fraction, ...], q_squared: Fraction, precision: int
) -> tuple[dict[str, object], tuple[tuple[RationalInterval, ...], ...]]:
    coefficients, _, container = _coefficient_rows(values, precision)
    rows: list[tuple[RationalInterval, ...]] = []
    row_evidence: list[dict[str, object]] = []
    for row_number, (mode, component, representative_index, parameter_index) in enumerate(
        SEMANTIC_ROWS
    ):
        if (
            container[representative_index] != mode
            or 4 * representative_index + component != parameter_index
        ):
            raise ValueError("semantic rho32 row mapping drifted")
        nonlinear, pair_count = _nonlinear_coordinate(
            mode, component, coefficients, q_squared, precision
        )
        if pair_count != EXPECTED_PAIR_COUNTS[row_number]:
            raise ValueError("selected direct-convolution pair count drifted")
        linear = _linear_coordinates(mode, component, parameter_index, values, q_squared, precision)
        matrix_row = (nonlinear, *linear)
        rows.append(matrix_row)
        row_evidence.append(
            {
                "mode": list(mode),
                "component": component,
                "basis": "b1" if component < 2 else "b2",
                "phase": "Re" if component % 2 == 0 else "Im",
                "rho32_representative_index": representative_index,
                "rho32_parameter_index": parameter_index,
                "shell_squared": sum(value * value for value in mode),
                "ordered_signed_pair_count": pair_count,
                "entries": [_interval(value) for value in matrix_row],
            }
        )
    matrix = tuple(rows)
    shifted = _gram_shift(matrix, precision)
    lower, pivots = _interval_ldl(shifted, precision)
    return (
        {
            "precision_bits": precision,
            "rows": row_evidence,
            "gram_shift": [[_interval(value) for value in row] for row in shifted],
            "ldl_lower": [[_interval(value) for value in row] for row in lower],
            "ldl_pivots": [_interval(value) for value in pivots],
            "every_shifted_ldl_pivot_positive": True,
        },
        matrix,
    )


def _precision_worker(
    arguments: tuple[Path, int],
) -> tuple[dict[str, object], tuple[tuple[RationalInterval, ...], ...]]:
    rho32_path, precision = arguments
    values = _load_dyadics(rho32_path)
    q_squared = sum((value * value for value in values), start=Fraction(0))
    return _precision_result(values, q_squared, precision)


def build_result(rho32_path: Path) -> dict[str, object]:
    if _sha256(rho32_path) != EXPECTED_RHO32_SHA256:
        raise ValueError("rho32 source hash drifted")
    values = _load_dyadics(rho32_path)
    if len(values) != CONTAINER_REAL_COORDINATES:
        raise ValueError("rho32 coordinate census drifted")
    source = _radial_support(SOURCE_RADIUS)
    q_squared = sum((value * value for value in values), start=Fraction(0))
    x_norm_squared = (
        sum(
            (
                2
                * sum(component * component for component in mode) ** 2
                * sum(value * value for value in values[4 * index : 4 * index + 4])
                for index, mode in enumerate(_radial_support(CONTAINER_RADIUS))
            ),
            start=Fraction(0),
        )
        / q_squared
    )
    if x_norm_squared >= Fraction(183, 100) ** 2:
        raise ValueError("the exact rho32 X norm misses 183/100")
    with ProcessPoolExecutor(
        max_workers=len(PRECISIONS), mp_context=multiprocessing.get_context("fork")
    ) as executor:
        results = tuple(
            executor.map(_precision_worker, ((rho32_path, precision) for precision in PRECISIONS))
        )
    precision_rows = [row for row, _ in results]
    matrices = [matrix for _, matrix in results]
    if not _nested(matrices[1], matrices[0]) or not _nested(matrices[2], matrices[1]):
        raise ValueError("the directed matrix precision ladder is not nested")
    return {
        "schema_version": "b178-direct-transversality-v1",
        "method": "direct_selected_signed_convolution_exact_dyadic_intervals",
        "deterministic_static_precision_workers": len(PRECISIONS),
        "driver_sha256": _sha256(Path(__file__)),
        "rho32_sha256": EXPECTED_RHO32_SHA256,
        "rho32_dyadic_sha256": _rational_digest(values),
        "source_support_sha256": _support_digest(source),
        "source_representatives": SOURCE_REPRESENTATIVES,
        "source_signed_modes": SOURCE_SIGNED_MODES,
        "container_representatives": CONTAINER_REPRESENTATIVES,
        "container_real_coordinates": CONTAINER_REAL_COORDINATES,
        "strict_source_support": "|k|<16",
        "raw_q_squared": _fraction(q_squared),
        "normalized_x_norm_squared": _fraction(x_norm_squared),
        "normalization": "vtilde_hat=sqrt(V)*v32_hat=c/sqrt(Q32)",
        "matrix_columns": [
            "Nhat(vtilde_hat)",
            "vtilde_hat",
            "i*k1*vtilde_hat",
            "i*k2*vtilde_hat",
            "i*k3*vtilde_hat",
            "|k|^2*vtilde_hat",
        ],
        "row_functional": "ell=sqrt(2)*Re_or_Im(selected_transverse_coefficient)",
        "component_convention": "0=b1_Re;1=b1_Im;2=b2_Re;3=b2_Im",
        "nonlinearity": "N(u)=P(u_cross_curl(u))",
        "direct_pair_formula": "c_p_cross_(i*l_cross_c_l)=i*(l*(c_p_dot_c_l)-c_l*(c_p_dot_l))",
        "outer_leray_removed_only_after_transverse_pairing": True,
        "hermitian_negative_mode": "c_-k=conjugate(c_k)",
        "hermitian_row_factor": "sqrt(2)",
        "extra_hermitian_factor_applied": False,
        "derivative_formula": "partial_j_hat=i*k_j*c_k",
        "laplacian_formula": "Lambda_hat=|k|^2*c_k",
        "gram_shift": "M^T*M-(1/625)*I6",
        "precisions": precision_rows,
        "p160_matrix_nested_in_p128": True,
        "p192_matrix_nested_in_p160": True,
        "final_shifted_gram_positive_definite": True,
        "final_sigma_min_strict_lower": "1/25",
    }


def main() -> None:
    sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser()
    parser.add_argument("rho32", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    result = build_result(arguments.rho32)
    arguments.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
