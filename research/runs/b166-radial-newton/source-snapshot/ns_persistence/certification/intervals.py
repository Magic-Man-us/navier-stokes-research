from __future__ import annotations

from fractions import Fraction

from pydantic import ConfigDict, validate_call

from ns_persistence.types import (
    ExactComplexInterval,
    ExactRational,
    ExactVectorInterval,
    RationalIntervalBounds,
)


class RationalIntervalError(ArithmeticError):
    pass


SQRT_BISECTION_STEPS = 160
INTERVAL_CALL_CONFIG = ConfigDict(strict=True)


def point_interval(value: ExactRational) -> RationalIntervalBounds:
    return value, value


@validate_call(config=INTERVAL_CALL_CONFIG)
def add_intervals(
    left: RationalIntervalBounds,
    right: RationalIntervalBounds,
) -> RationalIntervalBounds:
    return left[0] + right[0], left[1] + right[1]


@validate_call(config=INTERVAL_CALL_CONFIG)
def subtract_intervals(
    left: RationalIntervalBounds,
    right: RationalIntervalBounds,
) -> RationalIntervalBounds:
    return left[0] - right[1], left[1] - right[0]


@validate_call(config=INTERVAL_CALL_CONFIG)
def multiply_intervals(
    left: RationalIntervalBounds,
    right: RationalIntervalBounds,
) -> RationalIntervalBounds:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


@validate_call(config=INTERVAL_CALL_CONFIG)
def divide_intervals(
    numerator: RationalIntervalBounds,
    denominator: RationalIntervalBounds,
) -> RationalIntervalBounds:
    if denominator[0] <= 0 <= denominator[1]:
        raise RationalIntervalError("interval denominator must exclude zero")
    reciprocal = 1 / denominator[1], 1 / denominator[0]
    return multiply_intervals(numerator, reciprocal)


@validate_call(config=INTERVAL_CALL_CONFIG)
def square_interval(value: RationalIntervalBounds) -> RationalIntervalBounds:
    upper = max(abs(value[0]), abs(value[1])) ** 2
    if value[0] <= 0 <= value[1]:
        return Fraction(0), upper
    return min(value[0] ** 2, value[1] ** 2), upper


@validate_call(config=INTERVAL_CALL_CONFIG)
def sqrt_interval(value: RationalIntervalBounds) -> RationalIntervalBounds:
    if value[0] < 0:
        raise RationalIntervalError("square-root interval must be ordered and nonnegative")
    if value[1] == 0:
        return point_interval(Fraction(0))

    lower_floor = Fraction(0)
    lower_ceiling = max(Fraction(1), value[0])
    upper_floor = Fraction(0)
    upper_ceiling = max(Fraction(1), value[1])
    for _ in range(SQRT_BISECTION_STEPS):
        lower_midpoint = (lower_floor + lower_ceiling) / 2
        if lower_midpoint**2 <= value[0]:
            lower_floor = lower_midpoint
        else:
            lower_ceiling = lower_midpoint

        upper_midpoint = (upper_floor + upper_ceiling) / 2
        if upper_midpoint**2 >= value[1]:
            upper_ceiling = upper_midpoint
        else:
            upper_floor = upper_midpoint
    return lower_floor, upper_ceiling


@validate_call(config=INTERVAL_CALL_CONFIG)
def scale_interval(
    value: RationalIntervalBounds,
    scalar: ExactRational,
) -> RationalIntervalBounds:
    return multiply_intervals(value, point_interval(scalar))


@validate_call(config=INTERVAL_CALL_CONFIG)
def negate_interval(value: RationalIntervalBounds) -> RationalIntervalBounds:
    return -value[1], -value[0]


def complex_add(
    left: ExactComplexInterval,
    right: ExactComplexInterval,
) -> ExactComplexInterval:
    return add_intervals(left[0], right[0]), add_intervals(left[1], right[1])


def complex_subtract(
    left: ExactComplexInterval,
    right: ExactComplexInterval,
) -> ExactComplexInterval:
    return subtract_intervals(left[0], right[0]), subtract_intervals(left[1], right[1])


def complex_multiply(
    left: ExactComplexInterval,
    right: ExactComplexInterval,
) -> ExactComplexInterval:
    return (
        subtract_intervals(
            multiply_intervals(left[0], right[0]),
            multiply_intervals(left[1], right[1]),
        ),
        add_intervals(
            multiply_intervals(left[0], right[1]),
            multiply_intervals(left[1], right[0]),
        ),
    )


def complex_scale(
    value: ExactComplexInterval,
    scalar: RationalIntervalBounds,
) -> ExactComplexInterval:
    return multiply_intervals(value[0], scalar), multiply_intervals(value[1], scalar)


@validate_call(config=INTERVAL_CALL_CONFIG)
def complex_times_i(value: ExactComplexInterval) -> ExactComplexInterval:
    return negate_interval(value[1]), value[0]


@validate_call(config=INTERVAL_CALL_CONFIG)
def complex_conjugate(value: ExactComplexInterval) -> ExactComplexInterval:
    return value[0], negate_interval(value[1])


def complex_abs_squared(value: ExactComplexInterval) -> RationalIntervalBounds:
    return add_intervals(square_interval(value[0]), square_interval(value[1]))


def zero_complex_interval() -> ExactComplexInterval:
    zero = point_interval(Fraction(0))
    return zero, zero


def zero_vector_interval() -> ExactVectorInterval:
    zero = zero_complex_interval()
    return zero, zero, zero


def vector_add(
    left: ExactVectorInterval,
    right: ExactVectorInterval,
) -> ExactVectorInterval:
    return (
        complex_add(left[0], right[0]),
        complex_add(left[1], right[1]),
        complex_add(left[2], right[2]),
    )


def vector_scale(
    value: ExactVectorInterval,
    scalar: RationalIntervalBounds,
) -> ExactVectorInterval:
    return (
        complex_scale(value[0], scalar),
        complex_scale(value[1], scalar),
        complex_scale(value[2], scalar),
    )


def vector_cross(
    left: ExactVectorInterval,
    right: ExactVectorInterval,
) -> ExactVectorInterval:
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


def vector_abs_squared(value: ExactVectorInterval) -> RationalIntervalBounds:
    result = point_interval(Fraction(0))
    for component in value:
        result = add_intervals(result, complex_abs_squared(component))
    return result


def vector_real_inner_product(
    left: ExactVectorInterval,
    right: ExactVectorInterval,
) -> RationalIntervalBounds:
    result = point_interval(Fraction(0))
    for left_component, right_component in zip(left, right, strict=True):
        product = complex_multiply(complex_conjugate(left_component), right_component)
        result = add_intervals(result, product[0])
    return result
