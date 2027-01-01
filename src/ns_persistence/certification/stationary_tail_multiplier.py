from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from functools import cache
from pathlib import Path

type Mode = tuple[int, int, int]
type RationalInterval = tuple[Fraction, Fraction]
type FixedInterval = tuple[int, int]
type FixedCoefficient = tuple[
    FixedInterval,
    FixedInterval,
    FixedInterval,
    FixedInterval,
    FixedInterval,
    FixedInterval,
]
type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]

RADIUS = 12
ROOT_ORDER = 24
COEFFICIENT_SCALE = 1 << 72
ROOT_SCALE = 1 << 56
SQRT_STEPS = 280
COEFFICIENT_RADIUS_GATE = Fraction(1, 1 << 59)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(mode: Mode) -> bool:
    return next(component for component in mode if component != 0) > 0


def radial_support(radius: int) -> tuple[Mode, ...]:
    return tuple(
        mode
        for mode in (
            (first, second, third)
            for first in range(-radius + 1, radius)
            for second in range(-radius + 1, radius)
            for third in range(-radius + 1, radius)
            if (first, second, third) != (0, 0, 0)
            and first * first + second * second + third * third < radius * radius
        )
        if canonical(mode)
    )


def add(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return left[0] + right[0], left[1] + right[1]


def multiply(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    products = tuple(left_value * right_value for left_value in left for right_value in right)
    return min(products), max(products)


def scale_interval(value: RationalInterval, factor: Fraction) -> RationalInterval:
    if factor >= 0:
        return value[0] * factor, value[1] * factor
    return value[1] * factor, value[0] * factor


def sqrt_interval(value: RationalInterval) -> RationalInterval:
    if value[0] <= 0:
        raise ValueError("square-root intervals must be strictly positive")
    lower_floor = Fraction(0)
    lower_ceiling = max(Fraction(1), value[0])
    upper_floor = Fraction(0)
    upper_ceiling = max(Fraction(1), value[1])
    for _ in range(SQRT_STEPS):
        midpoint = (lower_floor + lower_ceiling) / 2
        if midpoint * midpoint <= value[0]:
            lower_floor = midpoint
        else:
            lower_ceiling = midpoint
        midpoint = (upper_floor + upper_ceiling) / 2
        if midpoint * midpoint >= value[1]:
            upper_ceiling = midpoint
        else:
            upper_floor = midpoint
    return lower_floor, upper_ceiling


def inverse_sqrt_interval(value: RationalInterval) -> RationalInterval:
    square_root = sqrt_interval(value)
    return 1 / square_root[1], 1 / square_root[0]


@cache
def inverse_sqrt_integer(value: int) -> RationalInterval:
    return inverse_sqrt_interval((Fraction(value), Fraction(value)))


def _arctangent_bounds(reciprocal: int, term_count: int) -> RationalInterval:
    partial_sum = Fraction(0)
    for term_index in range(term_count):
        sign = 1 if term_index % 2 == 0 else -1
        denominator = (2 * term_index + 1) * reciprocal ** (2 * term_index + 1)
        partial_sum += Fraction(sign, denominator)
    next_sign = 1 if term_count % 2 == 0 else -1
    next_denominator = (2 * term_count + 1) * reciprocal ** (2 * term_count + 1)
    next_partial_sum = partial_sum + Fraction(next_sign, next_denominator)
    return min(partial_sum, next_partial_sum), max(partial_sum, next_partial_sum)


def machin_pi_bounds() -> RationalInterval:
    arctangent_fifth = _arctangent_bounds(5, 48)
    arctangent_two_hundred_thirty_ninth = _arctangent_bounds(239, 14)
    lower = 16 * arctangent_fifth[0] - 4 * arctangent_two_hundred_thirty_ninth[1]
    upper = 16 * arctangent_fifth[1] - 4 * arctangent_two_hundred_thirty_ninth[0]
    if not Fraction(333, 106) < lower < upper < Fraction(355, 113):
        raise ValueError("the Machin pi enclosure failed")
    return lower, upper


def _dyadic_token(token: str) -> Fraction:
    return Fraction.from_float(float(token))


def load_binary64_dyadics(path: Path) -> tuple[Fraction, ...]:
    raw: object = json.loads(path.read_text(), parse_float=_dyadic_token, parse_int=Fraction)
    if not isinstance(raw, list):
        raise ValueError("the canonical parameter artifact must be a JSON array")
    values: list[Fraction] = []
    for value in raw:
        if not isinstance(value, Fraction):
            raise ValueError("every canonical parameter must be a binary64 number")
        values.append(value)
    return tuple(values)


def _rational_digest(values: tuple[Fraction, ...]) -> str:
    payload = [[value.numerator, value.denominator] for value in values]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def _support_digest(modes: tuple[Mode, ...]) -> str:
    return hashlib.sha256(json.dumps(modes, separators=(",", ":")).encode()).hexdigest()


def _interval_payload(value: RationalInterval) -> dict[str, JsonValue]:
    return {
        "lower_numerator": value[0].numerator,
        "lower_denominator": value[0].denominator,
        "upper_numerator": value[1].numerator,
        "upper_denominator": value[1].denominator,
    }


def rho12_raw_parameters(source: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    source_modes = radial_support(16)
    if len(source) != 4 * len(source_modes):
        raise ValueError("the canonical rho16 parameter census drifted")
    source_rows = {
        mode: source[4 * index : 4 * index + 4] for index, mode in enumerate(source_modes)
    }
    return tuple(value for mode in radial_support(RADIUS) for value in source_rows[mode])


def _transverse_basis(
    mode: Mode,
) -> tuple[tuple[RationalInterval, ...], tuple[RationalInterval, ...]]:
    reference = min(range(3), key=lambda index: abs(mode[index]))
    squared_length = sum(component * component for component in mode)
    transverse_squared = squared_length - mode[reference] ** 2
    first_numerator = (
        (0, -mode[2], mode[1]),
        (mode[2], 0, -mode[0]),
        (-mode[1], mode[0], 0),
    )[reference]
    first_inverse = inverse_sqrt_integer(transverse_squared)
    first = tuple(
        scale_interval(first_inverse, Fraction(component)) for component in first_numerator
    )
    second_numerator = tuple(
        (squared_length if index == reference else 0) - mode[index] * mode[reference]
        for index in range(3)
    )
    second_inverse = inverse_sqrt_integer(squared_length * transverse_squared)
    second = tuple(
        scale_interval(second_inverse, Fraction(component)) for component in second_numerator
    )
    return first, second


def _floor_scaled(value: Fraction, scale: int) -> int:
    return value.numerator * scale // value.denominator


def _ceil_scaled(value: Fraction, scale: int) -> int:
    return -((-value.numerator * scale) // value.denominator)


def fixed_interval(value: RationalInterval, scale: int) -> FixedInterval:
    return _floor_scaled(value[0], scale), _ceil_scaled(value[1], scale)


def _coefficient_rows(
    raw_parameters: tuple[Fraction, ...],
) -> tuple[tuple[Mode, FixedCoefficient], ...]:
    norm_squared = sum((value * value for value in raw_parameters), start=Fraction(0))
    normalization = inverse_sqrt_interval((norm_squared, norm_squared))
    pi = machin_pi_bounds()
    volume = ((2 * pi[0]) ** 3, (2 * pi[1]) ** 3)
    common_factor = multiply(normalization, inverse_sqrt_interval(volume))
    rows: list[tuple[Mode, FixedCoefficient]] = []
    for index, mode in enumerate(radial_support(RADIUS)):
        first, second = _transverse_basis(mode)
        parameters = raw_parameters[4 * index : 4 * index + 4]
        components: list[FixedInterval] = []
        for component in range(3):
            real = add(
                scale_interval(first[component], parameters[0]),
                scale_interval(second[component], parameters[2]),
            )
            imaginary = add(
                scale_interval(first[component], parameters[1]),
                scale_interval(second[component], parameters[3]),
            )
            components.extend(
                (
                    fixed_interval(multiply(real, common_factor), COEFFICIENT_SCALE),
                    fixed_interval(multiply(imaginary, common_factor), COEFFICIENT_SCALE),
                )
            )
        if len(components) != 6:
            raise ValueError("a physical coefficient must have six real components")
        fixed_coefficient: FixedCoefficient = (
            components[0],
            components[1],
            components[2],
            components[3],
            components[4],
            components[5],
        )
        rows.append((mode, fixed_coefficient))
    return tuple(rows)


def _fixed_multiply(left: FixedInterval, right: FixedInterval, scale: int) -> FixedInterval:
    products = tuple(left_value * right_value for left_value in left for right_value in right)
    return min(products) // scale, -((-max(products)) // scale)


def _fixed_add(left: FixedInterval, right: FixedInterval) -> FixedInterval:
    return left[0] + right[0], left[1] + right[1]


def _fixed_subtract(left: FixedInterval, right: FixedInterval) -> FixedInterval:
    return left[0] - right[1], left[1] - right[0]


def root24_table() -> tuple[tuple[FixedInterval, FixedInterval], ...]:
    sqrt_two = sqrt_interval((Fraction(2), Fraction(2)))
    sqrt_three = sqrt_interval((Fraction(3), Fraction(3)))
    sqrt_six = multiply(sqrt_two, sqrt_three)
    root_cosine = fixed_interval(
        ((sqrt_six[0] + sqrt_two[0]) / 4, (sqrt_six[1] + sqrt_two[1]) / 4),
        ROOT_SCALE,
    )
    root_sine = fixed_interval(
        ((sqrt_six[0] - sqrt_two[1]) / 4, (sqrt_six[1] - sqrt_two[0]) / 4),
        ROOT_SCALE,
    )
    cosine = (ROOT_SCALE, ROOT_SCALE)
    sine = (0, 0)
    table: list[tuple[FixedInterval, FixedInterval]] = []
    for _ in range(ROOT_ORDER):
        table.append((cosine, sine))
        cosine, sine = (
            _fixed_subtract(
                _fixed_multiply(cosine, root_cosine, ROOT_SCALE),
                _fixed_multiply(sine, root_sine, ROOT_SCALE),
            ),
            _fixed_add(
                _fixed_multiply(sine, root_cosine, ROOT_SCALE),
                _fixed_multiply(cosine, root_sine, ROOT_SCALE),
            ),
        )
    if not (cosine[0] <= ROOT_SCALE <= cosine[1] and sine[0] <= 0 <= sine[1]):
        raise ValueError("the directed root recurrence does not close after 24 steps")
    return tuple(table)


def _integer_sqrt_ceiling(value: int) -> int:
    if value < 0:
        raise ValueError("integer square roots require nonnegative input")
    if value < 2:
        return value
    lower = 1 << ((value.bit_length() - 1) // 2)
    upper = 1 << ((value.bit_length() + 1) // 2 + 1)
    while lower + 1 < upper:
        midpoint = (lower + upper) // 2
        if midpoint * midpoint < value:
            lower = midpoint
        else:
            upper = midpoint
    return upper if lower * lower < value else lower


def coefficient_statistics(rows: tuple[tuple[Mode, FixedCoefficient], ...]) -> dict[str, JsonValue]:
    maximum_radius = 0
    a_two_numerator = 0
    maximum_endpoint = 0
    for mode, coefficient in rows:
        squared_magnitude = 0
        for interval in coefficient:
            center = (interval[0] + interval[1]) // 2
            maximum_radius = max(maximum_radius, center - interval[0], interval[1] - center)
            maximum_endpoint = max(maximum_endpoint, abs(interval[0]), abs(interval[1]))
            squared_magnitude += max(abs(interval[0]), abs(interval[1])) ** 2
        magnitude_upper_units = _integer_sqrt_ceiling(squared_magnitude)
        squared_length = sum(component * component for component in mode)
        a_two_numerator += 2 * squared_length * magnitude_upper_units
    if Fraction(maximum_radius, COEFFICIENT_SCALE) > COEFFICIENT_RADIUS_GATE:
        raise ValueError("the fixed-point coefficient radius gate failed")
    return {
        "maximum_fixed_radius_units": maximum_radius,
        "maximum_fixed_radius_numerator": maximum_radius,
        "maximum_fixed_radius_denominator": COEFFICIENT_SCALE,
        "maximum_fixed_endpoint_units": maximum_endpoint,
        "a2_upper_numerator": a_two_numerator,
        "a2_upper_denominator": COEFFICIENT_SCALE,
    }


def _write_coefficient_table(path: Path, rows: tuple[tuple[Mode, FixedCoefficient], ...]) -> None:
    lines = [f"{COEFFICIENT_SCALE} {len(rows)}"]
    for mode, coefficient in rows:
        values = (*mode, *(endpoint for interval in coefficient for endpoint in interval))
        lines.append(" ".join(str(value) for value in values))
    path.write_text("\n".join(lines) + "\n")


def _write_root_table(path: Path, table: tuple[tuple[FixedInterval, FixedInterval], ...]) -> None:
    lines = [f"{ROOT_SCALE} {len(table)}"]
    for cosine, sine in table:
        lines.append(f"{cosine[0]} {cosine[1]} {sine[0]} {sine[1]}")
    path.write_text("\n".join(lines) + "\n")


def prepare(source: Path, output_directory: Path) -> None:
    output_directory.mkdir(parents=True, exist_ok=True)
    source_values = load_binary64_dyadics(source)
    raw_parameters = rho12_raw_parameters(source_values)
    modes = radial_support(RADIUS)
    rows = _coefficient_rows(raw_parameters)
    roots = root24_table()
    norm_squared = sum((value * value for value in raw_parameters), start=Fraction(0))
    normalization = inverse_sqrt_interval((norm_squared, norm_squared))
    pi = machin_pi_bounds()
    volume = ((2 * pi[0]) ** 3, (2 * pi[1]) ** 3)
    volume_inverse_sqrt = inverse_sqrt_interval(volume)
    coefficient_path = output_directory / "b168-rho12-fixed-coefficients.txt"
    root_path = output_directory / "b168-root24-table.txt"
    _write_coefficient_table(coefficient_path, rows)
    _write_root_table(root_path, roots)
    statistics = coefficient_statistics(rows)
    root_width = max(endpoint[1] - endpoint[0] for row in roots for endpoint in row)
    payload: dict[str, JsonValue] = {
        "schema_version": "b168-directed-input-v1",
        "source_path": source.as_posix(),
        "source_sha256": sha256(source),
        "source_binary64_dyadic_sha256": _rational_digest(source_values),
        "rho12_raw_dyadic_sha256": _rational_digest(raw_parameters),
        "support_sha256": _support_digest(modes),
        "rho16_representatives": len(radial_support(16)),
        "rho12_representatives": len(modes),
        "rho12_real_coordinates": len(raw_parameters),
        "normalization_interval": _interval_payload(normalization),
        "pi_interval": _interval_payload(pi),
        "volume_inverse_sqrt_interval": _interval_payload(volume_inverse_sqrt),
        "transverse_basis_formula": (
            "b1=cross(e_r,k)/sqrt(|k|^2-k_r^2);b2=(e_r|k|^2-k*k_r)/sqrt(|k|^2(|k|^2-k_r^2))"
        ),
        "coefficient_scale": COEFFICIENT_SCALE,
        "root_scale": ROOT_SCALE,
        "root_order": ROOT_ORDER,
        "maximum_root_width_units": root_width,
        "coefficient_table_sha256": sha256(coefficient_path),
        "root_table_sha256": sha256(root_path),
        **statistics,
    }
    (output_directory / "b168-directed-input.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output_directory", type=Path)
    arguments = parser.parse_args()
    prepare(arguments.source, arguments.output_directory)


if __name__ == "__main__":
    main()
