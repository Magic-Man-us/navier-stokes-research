from __future__ import annotations

import hashlib
import logging
import os
import sys
from collections.abc import Callable, Iterable
from fractions import Fraction
from math import factorial
from multiprocessing import get_context
from pathlib import Path
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.set_int_max_str_digits(0)
sys.path.insert(0, str(REPOSITORY_ROOT / "tests"))
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

import test_b46_genuinely_3d_sign_reversal_neighborhood as b53  # noqa: E402
import test_b46_sixth_order_h2_tail_residence as b51  # noqa: E402
import test_balanced_multiseed_second_jet_obstruction as b42  # noqa: E402
import test_dilated_phase_balanced_depth_three_launch as b46  # noqa: E402
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402
import test_h1_compact_h2_bounded_p1_neighborhood as b37  # noqa: E402
import test_moving_normal_residual_sign_obstruction as moving  # noqa: E402

type Rational = Fraction
type ExactField = exact.ExactField
type FieldSeries = tuple[ExactField, ...]
type IndexedRange = tuple[int, int]
type ScalarSeries = tuple[Rational, ...]
type Interval = tuple[Rational, Rational]
type Pairing = Callable[[ExactField, ExactField], Rational]
type WienerTable = tuple[tuple[Rational, ...], ...]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type SlabName = Annotated[str, Field(pattern=r"^(left|right|bridge)$")]

AMPLITUDE = Fraction(1)
HORIZON = Fraction(19, 20_000_000_000)
WORKER_COUNT = min(32, os.cpu_count() or 1)
TASK_MULTIPLIER = 4
NONLINEAR_CONSTANT = Fraction(5 * 582_583, 2)
BOOTSTRAP_THRESHOLD = Fraction(1, 4 * NONLINEAR_CONSTANT)
ROUND_SCALE = 10**40
LEFT_TIME = Fraction(1, 2_000_000_000)
RIGHT_TIME = Fraction(13, 16_000_000_000)
CERTIFICATE_PATH = REPOSITORY_ROOT / "proofs" / "b46-fixed-center-p6-certificate.json"
CERTIFICATE_WRITE_FLAG = "--write"
SCHEMA_VERSION = "b46-fixed-center-p6-v1"
EXPECTED_SUPPORT_COUNTS = (22, 154, 970, 4912, 20246, 70040, 209004)
NONCLAIMS = (
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)


class DiagnosticSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: SlabName
    domain: Interval
    high_remainders: tuple[Rational, Rational, Rational, Rational, Rational]
    transfer_errors: tuple[Rational, Rational, Rational, Rational, Rational]
    primitives: tuple[Interval, Interval, Interval, Interval, Interval]
    signal: Interval
    gamma: Interval
    p2: Interval

    @model_validator(mode="after")
    def reconstructs_products_and_orders_every_interval(self) -> Self:
        if not (Fraction() <= self.domain[0] <= self.domain[1]):
            raise ValueError("the slab domain must be ordered and nonnegative")
        intervals = (*self.primitives, self.signal, self.gamma, self.p2)
        if any(lower > upper for lower, upper in intervals):
            raise ValueError("every certified interval must be ordered")
        if any(value < 0 for value in (*self.high_remainders, *self.transfer_errors)):
            raise ValueError("every enclosure component must be nonnegative")
        expected_signal, expected_gamma = _diagnostic_intervals(self.primitives)
        if (self.signal, self.gamma, self.p2) != (
            expected_signal,
            expected_gamma,
            _p2_interval(self.primitives),
        ):
            raise ValueError("the diagnostic products must be reconstructed from primitives")
        return self


class FixedCenterPassageCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Annotated[str, Field(pattern=r"^b46-fixed-center-p6-v1$")]
    amplitude: PositiveRational
    dilation: PositiveInteger
    cutoff: PositiveInteger
    horizon: PositiveRational
    round_scale: PositiveInteger
    support_counts: tuple[PositiveInteger, ...]
    field_digests: tuple[Digest, ...]
    wiener: WienerTable
    mixing_cap: PositiveRational
    residual_moments: tuple[PositiveRational, ...]
    forcing: PositiveRational
    normalized_tail: PositiveRational
    physical_tail: PositiveRational
    physical_center_cap: PositiveRational
    physical_primitive_series: tuple[
        ScalarSeries,
        ScalarSeries,
        ScalarSeries,
        ScalarSeries,
        ScalarSeries,
    ]
    slabs: tuple[DiagnosticSlab, DiagnosticSlab, DiagnosticSlab]
    promoted_exponent: NonnegativeInteger
    physical_target: PositiveRational
    beta: PositiveRational
    stability_rate: PositiveRational
    stability_denominator: PositiveRational
    initial_radius: PositiveRational
    nonclaims: tuple[str, ...]

    @model_validator(mode="after")
    def reconstructs_the_complete_scalar_ledger(self) -> Self:
        if (
            self.schema_version,
            self.amplitude,
            self.dilation,
            self.cutoff,
            self.horizon,
            self.round_scale,
        ) != (
            SCHEMA_VERSION,
            AMPLITUDE,
            b46.DILATION,
            b46.CUTOFF,
            HORIZON,
            ROUND_SCALE,
        ):
            raise ValueError("the frozen run fingerprint changed")
        if self.support_counts != EXPECTED_SUPPORT_COUNTS:
            raise ValueError("the exact Taylor support sequence changed")
        if len(self.field_digests) != 7 or tuple(len(row) for row in self.wiener) != (7,) * 5:
            raise ValueError("the field or Wiener ledger is incomplete")
        if self.residual_moments != _residual_moments(self.wiener):
            raise ValueError("the residual moments must be reconstructed from Wiener moments")
        expected_forcing = sum(
            (
                moment * self.horizon ** (degree + 1) / (degree + 1)
                for degree, moment in enumerate(self.residual_moments, start=6)
            ),
            start=Fraction(),
        )
        denominator = 1 - (self.mixing_cap + Fraction(1, 4)) * self.horizon
        if denominator <= 0:
            raise ValueError("the finite-center Gronwall denominator failed")
        if (
            self.forcing,
            self.normalized_tail,
            self.physical_tail,
        ) != (
            expected_forcing,
            expected_forcing / denominator,
            self.dilation * expected_forcing / denominator,
        ):
            raise ValueError("the exact H2 tail ledger is inconsistent")
        if self.normalized_tail >= BOOTSTRAP_THRESHOLD:
            raise ValueError("the nonlinear H2 bootstrap failed")
        expected_center_cap = self.dilation * sum(
            (moment * self.horizon**order for order, moment in enumerate(self.wiener[2])),
            start=Fraction(),
        )
        if self.physical_center_cap != expected_center_cap:
            raise ValueError("the physical center cap must be reconstructed")
        if tuple(slab.name for slab in self.slabs) != ("left", "right", "bridge"):
            raise ValueError("the three diagnostic slabs changed order")
        if tuple(slab.domain for slab in self.slabs) != (
            (LEFT_TIME, LEFT_TIME),
            (RIGHT_TIME, RIGHT_TIME),
            (LEFT_TIME, RIGHT_TIME),
        ):
            raise ValueError("the promoted point and bridge domains changed")
        self._validate_slab_primitives()
        self._validate_open_ball()
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the theorem boundary changed")
        return self

    def _validate_slab_primitives(self) -> None:
        for slab in self.slabs:
            expected_high = _physical_high_remainders(self.wiener, slab.domain[1])
            expected_transfer = _physical_transfer_errors(
                self.physical_tail,
                self.physical_center_cap,
            )
            expected_primitives = tuple(
                b51._add_intervals(
                    b51._add_intervals(
                        b51._polynomial_interval(series, slab.domain),
                        _symmetric_error(high),
                    ),
                    _symmetric_error(transfer),
                )
                for series, high, transfer in zip(
                    self.physical_primitive_series,
                    expected_high,
                    expected_transfer,
                    strict=True,
                )
            )
            if (
                slab.high_remainders,
                slab.transfer_errors,
                slab.primitives,
            ) != (expected_high, expected_transfer, expected_primitives):
                raise ValueError("every slab primitive must be reconstructed")
        left, right, bridge = self.slabs
        signs = (
            left.gamma[0] > 0,
            right.gamma[1] < 0,
            bridge.primitives[1][0] > 0,
            bridge.primitives[2][0] > 0,
            bridge.primitives[3][0] > 0,
            bridge.signal[0] > 0,
            bridge.p2[0] > 0,
        )
        if not all(signs):
            raise ValueError("the endpoint orientation or positive bridge failed")

    def _target_passes(self, physical_target: Rational) -> bool:
        inflated = tuple(
            _inflate_primitive_intervals(
                slab.primitives,
                self.physical_tail,
                physical_target,
                self.physical_center_cap,
            )
            for slab in self.slabs
        )
        left, right, bridge = inflated
        bridge_signal, _ = _diagnostic_intervals(bridge)
        _, left_gamma = _diagnostic_intervals(left)
        _, right_gamma = _diagnostic_intervals(right)
        return all(
            (
                left_gamma[0] > 0,
                right_gamma[1] < 0,
                bridge[1][0] > 0,
                bridge[2][0] > 0,
                bridge[3][0] > 0,
                bridge_signal[0] > 0,
                _p2_interval(bridge)[0] > 0,
            )
        )

    def _validate_open_ball(self) -> None:
        expected_target = Fraction(1, 2**self.promoted_exponent)
        if self.physical_target != expected_target or not self._target_passes(expected_target):
            raise ValueError("the promoted diagnostic target did not close")
        if self.promoted_exponent > 0 and self._target_passes(2 * expected_target):
            raise ValueError("the largest dyadic diagnostic target was not selected")
        expected_beta = NONLINEAR_CONSTANT * self.normalized_tail
        self_rate = NONLINEAR_CONSTANT * expected_target / self.dilation
        if self_rate >= 2 * (1 - expected_beta):
            raise ValueError("the open-ball self-error absorption failed")
        expected_rate = self.mixing_cap + 2 * expected_beta + self_rate
        expected_denominator = 1 - expected_rate * self.horizon
        if expected_denominator <= 0:
            raise ValueError("the open-ball Gronwall denominator failed")
        if (
            self.beta,
            self.stability_rate,
            self.stability_denominator,
            self.initial_radius,
        ) != (
            expected_beta,
            expected_rate,
            expected_denominator,
            expected_target * expected_denominator,
        ):
            raise ValueError("the open-ball stability ledger is inconsistent")
        if self.initial_radius >= 1:
            raise ValueError("the open ball exceeded the exact planar clearance")


_LEFT_ITEMS: tuple[tuple[exact.Mode, exact.ExactVector], ...] = ()
_RIGHT: ExactField = {}
_RIGHT_CURL: ExactField = {}
_LINEARIZED = False


def _worker(indexed_range: IndexedRange) -> ExactField:
    start, stop = indexed_range
    left = dict(_LEFT_ITEMS[start:stop])
    raw = exact._cross_convolution(left, _RIGHT_CURL)
    if _LINEARIZED:
        raw = exact._field_add(
            raw,
            exact._cross_convolution(_RIGHT, exact._field_curl(left)),
        )
    return exact._project_field(raw)


def _ranges(length: int) -> tuple[IndexedRange, ...]:
    if length <= 0:
        return ()
    task_count = min(length, WORKER_COUNT * TASK_MULTIPLIER)
    chunk_size = (length + task_count - 1) // task_count
    return tuple((start, min(start + chunk_size, length)) for start in range(0, length, chunk_size))


def _parallel_bilinear(
    left: ExactField,
    right: ExactField,
    *,
    linearized: bool,
) -> ExactField:
    global _LEFT_ITEMS, _RIGHT, _RIGHT_CURL, _LINEARIZED
    _LEFT_ITEMS = tuple(left.items())
    _RIGHT = right
    _RIGHT_CURL = exact._field_curl(right)
    _LINEARIZED = linearized
    ranges = _ranges(len(_LEFT_ITEMS))
    if not ranges:
        return {}
    with get_context("fork").Pool(processes=min(WORKER_COUNT, len(ranges))) as pool:
        partials = pool.map(_worker, ranges)
    result: ExactField = {}
    for partial in partials:
        result = moving._add(result, partial)
    return result


def _parallel_linearized(left: ExactField, right: ExactField) -> ExactField:
    return _parallel_bilinear(left, right, linearized=True)


def _parallel_nonlinear(field: ExactField) -> ExactField:
    return _parallel_bilinear(field, field, linearized=False)


def _scale(field: ExactField, factor: Rational) -> ExactField:
    return moving._scale(field, factor)


def _field_digest(field: ExactField) -> Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for real, imaginary in value:
            digest.update(
                (
                    f"{real.numerator}/{real.denominator},"
                    f"{imaginary.numerator}/{imaginary.denominator};"
                ).encode()
            )
    return digest.hexdigest()


def _initial() -> ExactField:
    return moving._add(
        _scale(b46._shape_base(), Fraction(b46.STRENGTH)),
        b46._scalar_field(Fraction(20)),
        _scale(b53._unit_shear(), AMPLITUDE),
    )


def _derivatives() -> FieldSeries:
    initial = _initial()
    first = b42._actual_first(initial)
    logging.info("derivative 1 support=%s", len(first))
    second = b42._actual_second(initial, first)
    logging.info("derivative 2 support=%s", len(second))
    third = moving._add(
        exact._linearized_nonlinear(first, first),
        exact._linearized_nonlinear(initial, second),
        _scale(moving._lambda(second), Fraction(-1)),
    )
    logging.info("derivative 3 support=%s", len(third))
    fourth = moving._add(
        _scale(_parallel_linearized(first, second), Fraction(3)),
        _parallel_linearized(initial, third),
        _scale(moving._lambda(third), Fraction(-1)),
    )
    logging.info("derivative 4 support=%s", len(fourth))
    fifth = moving._add(
        _parallel_linearized(initial, fourth),
        _scale(_parallel_linearized(first, third), Fraction(4)),
        _scale(_parallel_nonlinear(second), Fraction(6)),
        _scale(moving._lambda(fourth), Fraction(-1)),
    )
    logging.info("derivative 5 support=%s", len(fifth))
    sixth = moving._add(
        _parallel_linearized(initial, fifth),
        _scale(_parallel_linearized(first, fourth), Fraction(5)),
        _scale(_parallel_linearized(second, third), Fraction(10)),
        _scale(moving._lambda(fifth), Fraction(-1)),
    )
    logging.info("derivative 6 support=%s", len(sixth))
    return initial, first, second, third, fourth, fifth, sixth


def _coefficients(derivatives: FieldSeries) -> FieldSeries:
    return tuple(
        _scale(
            derivative,
            Fraction(1, b46.DILATION ** (2 * order + 1) * factorial(order)),
        )
        for order, derivative in enumerate(derivatives)
    )


def _vector_box_norm(value: exact.ExactVector) -> Rational:
    return sum(
        (abs(component[0]) + abs(component[1]) for component in value),
        start=Fraction(),
    )


def _upper_sum(values: Iterable[Rational]) -> Rational:
    total = 0
    for value in values:
        if not isinstance(value, Fraction) or value < 0:
            raise TypeError("upper-sum terms must be nonnegative Fractions")
        quotient, remainder = divmod(value.numerator * ROUND_SCALE, value.denominator)
        total += quotient + int(remainder != 0)
    return Fraction(total, ROUND_SCALE)


def _wiener(field: ExactField, power: int) -> Rational:
    return _upper_sum(
        (
            (
                1
                + Fraction(
                    sum(map(abs, mode)),
                    b46.DILATION,
                )
            )
            ** power
            * _vector_box_norm(value)
            for mode, value in field.items()
        )
    )


def _wiener_table(coefficients: FieldSeries) -> WienerTable:
    return tuple(tuple(_wiener(field, power) for field in coefficients) for power in range(5))


def _mixing_cap(coefficients: FieldSeries) -> Rational:
    return _upper_sum(
        _vector_box_norm(value)
        * HORIZON**order
        * (
            Fraction(exact._mode_squared(mode), 2 * b46.DILATION**2)
            + 2 * Fraction(sum(map(abs, mode)), b46.DILATION)
            + 2
            * Fraction(sum(map(abs, mode)), b46.DILATION)
            * (1 + Fraction(exact._mode_squared(mode), b46.DILATION**2))
        )
        for order, coefficient in enumerate(coefficients)
        for mode, value in coefficient.items()
    )


def _residual_moments(wiener: WienerTable) -> tuple[Rational, ...]:
    wiener_two = wiener[2]
    wiener_three = wiener[3]
    moments: list[Rational] = []
    for degree in range(6, 13):
        value = wiener[4][6] if degree == 6 else Fraction()
        value += 3 * sum(
            (
                wiener_two[left] * wiener_three[degree - left]
                for left in range(7)
                if 0 <= degree - left < 7
            ),
            start=Fraction(),
        )
        moments.append(value)
    return tuple(moments)


def _normalized_heat(field: ExactField) -> ExactField:
    return _scale(moving._lambda(field), Fraction(1, b46.DILATION**2))


def _nonlinear_coefficients(coefficients: FieldSeries) -> FieldSeries:
    return tuple(
        moving._add(
            _scale(coefficients[degree + 1], Fraction(degree + 1)),
            _normalized_heat(coefficients[degree]),
        )
        for degree in range(6)
    )


def _series_pair(
    left: FieldSeries,
    right: FieldSeries,
    pairing: Pairing,
) -> ScalarSeries:
    return tuple(
        sum(
            (
                pairing(left[left_degree], right[degree - left_degree])
                for left_degree in range(len(left))
                if 0 <= degree - left_degree < len(right)
            ),
            start=Fraction(),
        )
        for degree in range(min(7, len(left) + len(right) - 1))
    )


def _weighted_inner(
    left: ExactField,
    right: ExactField,
    power: int,
) -> Rational:
    total = exact.ZERO_GAUSSIAN
    for mode, left_value in left.items():
        right_value = right.get(mode)
        if right_value is None:
            continue
        contribution = exact._vector_dot(
            exact._vector_conjugate(left_value),
            right_value,
        )
        total = exact._gaussian_add(
            total,
            exact._gaussian_scale(
                contribution,
                Fraction(exact._mode_squared(mode) ** power),
            ),
        )
    return moving._real(total)


def _subtract_mode(left: exact.Mode, right: exact.Mode) -> exact.Mode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


def _q_target_pair(
    target: ExactField,
    left: ExactField,
    right: ExactField,
    *,
    enstrophy: bool,
) -> Rational:
    total = exact.ZERO_GAUSSIAN
    for target_mode, target_value in target.items():
        paired_target = (
            exact._vector_scale(
                target_value,
                (Fraction(exact._mode_squared(target_mode)), Fraction()),
            )
            if enstrophy
            else target_value
        )
        conjugate = exact._vector_conjugate(paired_target)
        for left_mode, left_value in left.items():
            right_mode = _subtract_mode(target_mode, left_mode)
            right_value = right.get(right_mode)
            if right_value is None:
                continue
            curl = exact._vector_scale(
                exact._vector_cross(exact._mode_vector(right_mode), right_value),
                exact.IMAGINARY_UNIT,
            )
            contribution = exact._vector_cross(left_value, curl)
            total = exact._gaussian_add(
                total,
                exact._vector_dot(conjugate, contribution),
            )
    return moving._real(exact._gaussian_scale(total, Fraction(1, b46.DILATION)))


def _sixth_nonlinear_pair(
    target: ExactField,
    coefficients: FieldSeries,
    *,
    enstrophy: bool,
) -> Rational:
    return sum(
        (
            _q_target_pair(
                target,
                coefficients[left_degree],
                coefficients[6 - left_degree],
                enstrophy=enstrophy,
            )
            for left_degree in range(7)
        ),
        start=Fraction(),
    )


def _primitive_series(
    coefficients: FieldSeries,
) -> tuple[ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries]:
    nonlinear = _nonlinear_coefficients(coefficients)
    low = tuple(b37._sharp_low(field, b46.CUTOFF) for field in coefficients)
    energy = tuple(
        value / 2
        for value in _series_pair(low, low, lambda left, right: _weighted_inner(left, right, 0))
    )
    enstrophy = _series_pair(
        coefficients,
        coefficients,
        lambda left, right: _weighted_inner(left, right, 1),
    )
    palinstrophy = _series_pair(
        coefficients,
        coefficients,
        lambda left, right: _weighted_inner(left, right, 2),
    )
    stretching_values: list[Rational] = []
    flux_values: list[Rational] = []
    for degree in range(7):
        stretching = sum(
            (
                _weighted_inner(
                    coefficients[left_degree],
                    nonlinear[degree - left_degree],
                    1,
                )
                for left_degree in range(degree + 1)
                if degree - left_degree < len(nonlinear)
            ),
            start=Fraction(),
        )
        flux = sum(
            (
                _weighted_inner(
                    low[left_degree],
                    nonlinear[degree - left_degree],
                    0,
                )
                for left_degree in range(degree + 1)
                if degree - left_degree < len(nonlinear)
            ),
            start=Fraction(),
        )
        if degree == 6:
            stretching += _sixth_nonlinear_pair(
                coefficients[0],
                coefficients,
                enstrophy=True,
            )
            flux += _sixth_nonlinear_pair(
                low[0],
                coefficients,
                enstrophy=False,
            )
        stretching_values.append(stretching)
        flux_values.append(flux)
    return (
        energy,
        enstrophy,
        palinstrophy,
        tuple(stretching_values),
        tuple(flux_values),
    )


def _high_cubic_remainder(wiener: WienerTable, time: Rational) -> Rational:
    wiener_two = wiener[2]
    wiener_three = wiener[3]
    return 3 * sum(
        (
            wiener_two[first]
            * wiener_two[second]
            * wiener_three[third]
            * time ** (first + second + third)
            for first in range(7)
            for second in range(7)
            for third in range(7)
            if first + second + third >= 7
        ),
        start=Fraction(),
    )


def _high_quadratic_remainders(
    wiener: WienerTable,
    time: Rational,
) -> tuple[Rational, Rational, Rational]:
    wiener_zero = wiener[0]
    wiener_two = wiener[2]
    energy = sum(
        (
            wiener_zero[first] * wiener_zero[second] * time ** (first + second)
            for first in range(7)
            for second in range(7)
            if first + second >= 7
        ),
        start=Fraction(),
    )
    enstrophy = sum(
        (
            wiener_two[first] * wiener_zero[second] * time ** (first + second)
            for first in range(7)
            for second in range(7)
            if first + second >= 7
        ),
        start=Fraction(),
    )
    palinstrophy = sum(
        (
            wiener_two[first] * wiener_two[second] * time ** (first + second)
            for first in range(7)
            for second in range(7)
            if first + second >= 7
        ),
        start=Fraction(),
    )
    return (
        b46.DILATION**2 * energy / 2,
        b46.DILATION**4 * enstrophy,
        b46.DILATION**6 * palinstrophy,
    )


def _physical_high_remainders(
    wiener: WienerTable,
    time: Rational,
) -> tuple[Rational, Rational, Rational, Rational, Rational]:
    energy, enstrophy, palinstrophy = _high_quadratic_remainders(wiener, time)
    cubic = _high_cubic_remainder(wiener, time)
    return (
        energy,
        enstrophy,
        palinstrophy,
        b46.DILATION**6 * cubic,
        b46.DILATION**4 * cubic,
    )


def _scale_series(series: ScalarSeries, factor: Rational) -> ScalarSeries:
    return tuple(factor * value for value in series)


def _physical_primitive_series(
    primitives: tuple[ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries],
) -> tuple[ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries]:
    energy, enstrophy, palinstrophy, stretching, flux = primitives
    return (
        _scale_series(energy, Fraction(b46.DILATION**2)),
        _scale_series(enstrophy, Fraction(b46.DILATION**2)),
        _scale_series(palinstrophy, Fraction(b46.DILATION**2)),
        _scale_series(stretching, Fraction(b46.DILATION**4)),
        _scale_series(flux, Fraction(b46.DILATION**4)),
    )


def _symmetric_error(value: Rational) -> Interval:
    if value < 0:
        raise ValueError("an enclosure radius must be nonnegative")
    return -value, value


def _primitive_intervals(
    primitives: tuple[ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries],
    wiener: WienerTable,
    domain: Interval,
    physical_state_error: Rational,
    physical_center_cap: Rational,
) -> tuple[Interval, Interval, Interval, Interval, Interval]:
    if physical_state_error < 0 or physical_center_cap < 0:
        raise ValueError("physical error and center caps must be nonnegative")
    if not (Fraction() <= domain[0] <= domain[1]):
        raise ValueError("the diagnostic domain must be ordered and nonnegative")
    physical_series = _physical_primitive_series(primitives)
    high_remainders = _physical_high_remainders(wiener, domain[1])
    center = (
        b51._add_intervals(
            b51._polynomial_interval(physical_series[0], domain),
            _symmetric_error(high_remainders[0]),
        ),
        b51._add_intervals(
            b51._polynomial_interval(physical_series[1], domain),
            _symmetric_error(high_remainders[1]),
        ),
        b51._add_intervals(
            b51._polynomial_interval(physical_series[2], domain),
            _symmetric_error(high_remainders[2]),
        ),
        b51._add_intervals(
            b51._polynomial_interval(physical_series[3], domain),
            _symmetric_error(high_remainders[3]),
        ),
        b51._add_intervals(
            b51._polynomial_interval(physical_series[4], domain),
            _symmetric_error(high_remainders[4]),
        ),
    )
    errors = _physical_transfer_errors(physical_state_error, physical_center_cap)
    return (
        b51._add_intervals(center[0], _symmetric_error(errors[0])),
        b51._add_intervals(center[1], _symmetric_error(errors[1])),
        b51._add_intervals(center[2], _symmetric_error(errors[2])),
        b51._add_intervals(center[3], _symmetric_error(errors[3])),
        b51._add_intervals(center[4], _symmetric_error(errors[4])),
    )


def _physical_transfer_errors(
    physical_state_error: Rational,
    physical_center_cap: Rational,
) -> tuple[Rational, Rational, Rational, Rational, Rational]:
    if physical_state_error < 0 or physical_center_cap < 0:
        raise ValueError("physical error and center caps must be nonnegative")
    quadratic = 2 * physical_center_cap * physical_state_error + physical_state_error**2
    cubic = (
        3 * physical_center_cap**2 * physical_state_error
        + 3 * physical_center_cap * physical_state_error**2
        + physical_state_error**3
    )
    return (
        quadratic / 2,
        b46.DILATION**2 * quadratic,
        b46.DILATION**4 * quadratic,
        b46.DILATION**3 * 582_583 * cubic,
        b46.DILATION * 582_583 * cubic,
    )


def _inflate_primitive_intervals(
    primitives: tuple[Interval, Interval, Interval, Interval, Interval],
    physical_tail: Rational,
    physical_target: Rational,
    physical_center_cap: Rational,
) -> tuple[Interval, Interval, Interval, Interval, Interval]:
    old_errors = _physical_transfer_errors(physical_tail, physical_center_cap)
    new_errors = _physical_transfer_errors(
        physical_tail + physical_target,
        physical_center_cap,
    )
    return (
        b51._add_intervals(primitives[0], _symmetric_error(new_errors[0] - old_errors[0])),
        b51._add_intervals(primitives[1], _symmetric_error(new_errors[1] - old_errors[1])),
        b51._add_intervals(primitives[2], _symmetric_error(new_errors[2] - old_errors[2])),
        b51._add_intervals(primitives[3], _symmetric_error(new_errors[3] - old_errors[3])),
        b51._add_intervals(primitives[4], _symmetric_error(new_errors[4] - old_errors[4])),
    )


def _diagnostic_intervals(
    primitives: tuple[Interval, Interval, Interval, Interval, Interval],
) -> tuple[Interval, Interval]:
    energy, enstrophy, palinstrophy, stretching, flux = primitives
    signal = b51._subtract_intervals(
        b51._scale_interval(
            b51._multiply_intervals(stretching, energy),
            Fraction(2),
        ),
        b51._multiply_intervals(flux, enstrophy),
    )
    gamma = b51._subtract_intervals(
        b51._multiply_intervals(palinstrophy, signal),
        b51._multiply_intervals(
            b51._square_interval(enstrophy),
            stretching,
        ),
    )
    return signal, gamma


def _p2_interval(primitives: tuple[Interval, Interval, Interval, Interval, Interval]) -> Interval:
    enstrophy = primitives[1]
    palinstrophy = primitives[2]
    return b51._subtract_intervals(
        b51._scale_interval(enstrophy, Fraction(b46.CUTOFF**2)),
        palinstrophy,
    )


def _slab_certificate(
    name: SlabName,
    domain: Interval,
    primitives: tuple[Interval, Interval, Interval, Interval, Interval],
    wiener: WienerTable,
    physical_tail: Rational,
    physical_center_cap: Rational,
) -> DiagnosticSlab:
    signal, gamma = _diagnostic_intervals(primitives)
    return DiagnosticSlab(
        name=name,
        domain=domain,
        high_remainders=_physical_high_remainders(wiener, domain[1]),
        transfer_errors=_physical_transfer_errors(physical_tail, physical_center_cap),
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=_p2_interval(primitives),
    )


def _build_certificate() -> FixedCenterPassageCertificate:
    derivatives = _derivatives()
    coefficients = _coefficients(derivatives)
    logging.info("coefficient supports=%s", tuple(len(field) for field in coefficients))
    wiener = _wiener_table(coefficients)
    wiener_one = wiener[1]
    logging.info("W1=%s", tuple(float(value) for value in wiener_one))
    mixing_cap = _mixing_cap(coefficients)
    residual = _residual_moments(wiener)
    forcing = sum(
        (
            moment * HORIZON ** (degree + 1) / (degree + 1)
            for degree, moment in enumerate(residual, start=6)
        ),
        start=Fraction(),
    )
    rate = mixing_cap + Fraction(1, 4)
    denominator = 1 - rate * HORIZON
    if denominator <= 0:
        raise ValueError("the finite-center Gronwall denominator did not close")
    tail = forcing / denominator
    if not (Fraction() <= tail < BOOTSTRAP_THRESHOLD):
        raise ValueError("the nonlinear H2 bootstrap did not close")
    physical_tail = b46.DILATION * tail
    logging.info("Cmix=%s rate_times_horizon=%s", float(mixing_cap), float(rate * HORIZON))
    logging.info("residual=%s", tuple(float(value) for value in residual))
    logging.info("forcing=%s tail=%s", float(forcing), float(tail))
    logging.info("physical_tail=%s", float(physical_tail))
    logging.info(
        "bootstrap=%s diagnostic_2^-101=%s",
        tail < BOOTSTRAP_THRESHOLD,
        physical_tail < Fraction(1, 2**101),
    )
    logging.info(
        "physical_tail_over_2^-101=%s",
        float(physical_tail * 2**101),
    )
    normalized_center_cap = sum(
        (moment * HORIZON**order for order, moment in enumerate(wiener[2])),
        start=Fraction(),
    )
    physical_center_cap = b46.DILATION * normalized_center_cap
    primitives = _primitive_series(coefficients)
    physical_series = _physical_primitive_series(primitives)
    logging.info(
        "primitive_low_degrees T=%s F=%s",
        tuple(float(value) for value in primitives[3]),
        tuple(float(value) for value in primitives[4]),
    )
    left_primitives = _primitive_intervals(
        primitives,
        wiener,
        (LEFT_TIME, LEFT_TIME),
        physical_tail,
        physical_center_cap,
    )
    right_primitives = _primitive_intervals(
        primitives,
        wiener,
        (RIGHT_TIME, RIGHT_TIME),
        physical_tail,
        physical_center_cap,
    )
    bridge_primitives = _primitive_intervals(
        primitives,
        wiener,
        (LEFT_TIME, RIGHT_TIME),
        physical_tail,
        physical_center_cap,
    )
    left_signal, left_gamma = _diagnostic_intervals(left_primitives)
    right_signal, right_gamma = _diagnostic_intervals(right_primitives)
    bridge_signal, _ = _diagnostic_intervals(bridge_primitives)
    left_p2 = _p2_interval(left_primitives)
    right_p2 = _p2_interval(right_primitives)
    bridge_p2 = _p2_interval(bridge_primitives)
    logging.info(
        "left X=%s P=%s T=%s G=%s H=%s P2=%s",
        tuple(float(value) for value in left_primitives[1]),
        tuple(float(value) for value in left_primitives[2]),
        tuple(float(value) for value in left_primitives[3]),
        tuple(float(value) for value in left_signal),
        tuple(float(value) for value in left_gamma),
        tuple(float(value) for value in left_p2),
    )
    logging.info(
        "right X=%s P=%s T=%s G=%s H=%s P2=%s",
        tuple(float(value) for value in right_primitives[1]),
        tuple(float(value) for value in right_primitives[2]),
        tuple(float(value) for value in right_primitives[3]),
        tuple(float(value) for value in right_signal),
        tuple(float(value) for value in right_gamma),
        tuple(float(value) for value in right_p2),
    )
    logging.info(
        "bridge X=%s P=%s T=%s G=%s P2=%s",
        tuple(float(value) for value in bridge_primitives[1]),
        tuple(float(value) for value in bridge_primitives[2]),
        tuple(float(value) for value in bridge_primitives[3]),
        tuple(float(value) for value in bridge_signal),
        tuple(float(value) for value in bridge_p2),
    )
    signs = (
        left_gamma[0] > 0,
        right_gamma[1] < 0,
        bridge_primitives[1][0] > 0,
        bridge_primitives[2][0] > 0,
        bridge_primitives[3][0] > 0,
        bridge_signal[0] > 0,
        bridge_p2[0] > 0,
    )
    if not all(signs):
        raise ValueError("the endpoint orientation or denominator-positive bridge failed")
    logging.info("certified signs=%s", signs)
    promoted_exponent: int | None = None
    for exponent in range(401):
        physical_target = Fraction(1, 2**exponent)
        inflated_left = _inflate_primitive_intervals(
            left_primitives,
            physical_tail,
            physical_target,
            physical_center_cap,
        )
        inflated_right = _inflate_primitive_intervals(
            right_primitives,
            physical_tail,
            physical_target,
            physical_center_cap,
        )
        inflated_bridge = _inflate_primitive_intervals(
            bridge_primitives,
            physical_tail,
            physical_target,
            physical_center_cap,
        )
        inflated_left_signal, inflated_left_gamma = _diagnostic_intervals(inflated_left)
        inflated_right_signal, inflated_right_gamma = _diagnostic_intervals(inflated_right)
        inflated_bridge_signal, _ = _diagnostic_intervals(inflated_bridge)
        inflated_signs = (
            inflated_left_gamma[0] > 0,
            inflated_right_gamma[1] < 0,
            inflated_bridge[1][0] > 0,
            inflated_bridge[2][0] > 0,
            inflated_bridge[3][0] > 0,
            inflated_bridge_signal[0] > 0,
            _p2_interval(inflated_bridge)[0] > 0,
            inflated_left_signal[0] > 0,
            inflated_right_signal[0] > 0,
        )
        if all(inflated_signs):
            promoted_exponent = exponent
            break
    if promoted_exponent is None:
        raise ValueError("no dyadic diagnostic stability radius closed")
    physical_target = Fraction(1, 2**promoted_exponent)
    beta = NONLINEAR_CONSTANT * tail
    normalized_target = physical_target / b46.DILATION
    self_rate = NONLINEAR_CONSTANT * normalized_target
    if self_rate >= 2 * (1 - beta):
        raise ValueError("the open-ball self-error absorption did not close")
    stability_rate = mixing_cap + 2 * beta + self_rate
    stability_denominator = 1 - stability_rate * HORIZON
    if stability_denominator <= 0:
        raise ValueError("the open-ball Gronwall denominator did not close")
    initial_radius = physical_target * stability_denominator
    if initial_radius >= 1:
        raise ValueError("the open ball must remain inside the exact planar clearance")
    logging.info(
        "open_ball exponent=%s target=%s rate_horizon=%s initial_radius=%s",
        promoted_exponent,
        float(physical_target),
        float(stability_rate * HORIZON),
        float(initial_radius),
    )
    slabs = (
        _slab_certificate(
            "left",
            (LEFT_TIME, LEFT_TIME),
            left_primitives,
            wiener,
            physical_tail,
            physical_center_cap,
        ),
        _slab_certificate(
            "right",
            (RIGHT_TIME, RIGHT_TIME),
            right_primitives,
            wiener,
            physical_tail,
            physical_center_cap,
        ),
        _slab_certificate(
            "bridge",
            (LEFT_TIME, RIGHT_TIME),
            bridge_primitives,
            wiener,
            physical_tail,
            physical_center_cap,
        ),
    )
    return FixedCenterPassageCertificate(
        schema_version=SCHEMA_VERSION,
        amplitude=AMPLITUDE,
        dilation=b46.DILATION,
        cutoff=b46.CUTOFF,
        horizon=HORIZON,
        round_scale=ROUND_SCALE,
        support_counts=tuple(len(field) for field in coefficients),
        field_digests=tuple(_field_digest(field) for field in coefficients),
        wiener=wiener,
        mixing_cap=mixing_cap,
        residual_moments=residual,
        forcing=forcing,
        normalized_tail=tail,
        physical_tail=physical_tail,
        physical_center_cap=physical_center_cap,
        physical_primitive_series=physical_series,
        slabs=slabs,
        promoted_exponent=promoted_exponent,
        physical_target=physical_target,
        beta=beta,
        stability_rate=stability_rate,
        stability_denominator=stability_denominator,
        initial_radius=initial_radius,
        nonclaims=NONCLAIMS,
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    unexpected = tuple(argument for argument in sys.argv[1:] if argument != CERTIFICATE_WRITE_FLAG)
    if unexpected or sys.argv[1:].count(CERTIFICATE_WRITE_FLAG) > 1:
        raise ValueError("the generator accepts only one optional --write flag")
    certificate = _build_certificate()
    serialized = certificate.model_dump_json(indent=2) + "\n"
    if CERTIFICATE_WRITE_FLAG in sys.argv[1:]:
        CERTIFICATE_PATH.write_text(serialized)
        logging.info("wrote certificate %s", CERTIFICATE_PATH)
    elif CERTIFICATE_PATH.read_text() != serialized:
        raise ValueError("the committed certificate differs from the exact full replay")
    logging.info("certificate_sha256=%s", hashlib.sha256(serialized.encode()).hexdigest())


if __name__ == "__main__":
    main()
