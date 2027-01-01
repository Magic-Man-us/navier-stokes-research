from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN, Context, Decimal
from fractions import Fraction
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.types import (
    DirectedDecimalInterval,
    DirectedFourierComponentIntervals,
    ExactGaussianFourierVector,
    ExactRational,
    ExactSymbolicHeatField,
    ExactSymbolicHeatKey,
    FourierHeatRate,
    FourierMode,
    GaussianRationalCoefficient,
    InteractionRowCount,
    PositiveInteger,
    Sha256Digest,
    SymbolicTimeDegree,
)

SCHEMA_VERSION: Literal["b144-first-feedback-v1"] = "b144-first-feedback-v1"
SIGN_CONVENTION: Literal["w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w)"] = (
    "w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w)"
)
T4 = Fraction(1, 2_500_000)
TARGET_MODE: FourierMode = (-338, 1_690, 0)
NEGATIVE_TARGET_MODE: FourierMode = (338, -1_690, 0)
B106_PAIR_CAP = Fraction(213, 50)
PER_HERMITIAN_MODE_CAP = B106_PAIR_CAP / 2
DECIMAL_PRECISION = 90
DIRECT_PRECISION = 150

EXPECTED_CENTER_ROW_COUNT = 1_128
EXPECTED_CENTER_DIGEST = "8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d"
EXPECTED_DEFECT_ROW_COUNT = 246_460
EXPECTED_DEFECT_DIGEST = "c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b"
EXPECTED_ANCESTOR_MODE_COUNT = 491
EXPECTED_LINEAR_SOURCE_ROW_COUNT = 369
EXPECTED_LINEAR_SOURCE_DIGEST = "2dd544b839feca559510c0a00c12c6fcb9ce143e3e493ba2469e32448f110192"
EXPECTED_FIRST_FEEDBACK_ROW_COUNT = 487
EXPECTED_MATHEMATICAL_DIGEST = "51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8"

ZERO = Fraction()
ZERO_GAUSSIAN: GaussianRationalCoefficient = ZERO, ZERO
IMAGINARY_UNIT: GaussianRationalCoefficient = ZERO, Fraction(1)
ZERO_VECTOR: ExactGaussianFourierVector = (
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
)
DOWNWARD = Context(prec=DECIMAL_PRECISION, rounding=ROUND_FLOOR)
UPWARD = Context(prec=DECIMAL_PRECISION, rounding=ROUND_CEILING)
NEAREST = Context(prec=DECIMAL_PRECISION, rounding=ROUND_HALF_EVEN)
DIRECT = Context(prec=DIRECT_PRECISION, rounding=ROUND_HALF_EVEN)

type EndpointName = Literal["free", "first_feedback", "first_prefix"]
type InteractionSide = Literal["a_y", "y_a"]
type SymbolicRowsByMode = dict[
    FourierMode,
    list[tuple[ExactSymbolicHeatKey, ExactGaussianFourierVector]],
]
type DecimalComponents = tuple[Decimal, Decimal, Decimal, Decimal, Decimal, Decimal]


class FirstFeedbackError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class InputLedger(_FrozenCertificateModel):
    center_row_count: PositiveInteger
    center_digest: Sha256Digest
    defect_row_count: PositiveInteger
    defect_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_frozen_inputs(self: Self) -> Self:
        if (self.center_row_count, self.center_digest) != (
            EXPECTED_CENTER_ROW_COUNT,
            EXPECTED_CENTER_DIGEST,
        ):
            raise ValueError("the exact B96 center input drifted")
        if (self.defect_row_count, self.defect_digest) != (
            EXPECTED_DEFECT_ROW_COUNT,
            EXPECTED_DEFECT_DIGEST,
        ):
            raise ValueError("the exact B116 defect input drifted")
        return self


class AncestryLedger(_FrozenCertificateModel):
    target_mode: FourierMode
    target_rate: FourierHeatRate
    ancestor_mode_count: PositiveInteger
    ancestor_mode_digest: Sha256Digest
    source_core_row_count: PositiveInteger
    source_core_digest: Sha256Digest
    free_core_row_count: PositiveInteger
    free_core_digest: Sha256Digest
    active_center_row_count: PositiveInteger
    active_center_digest: Sha256Digest
    active_free_row_count: PositiveInteger
    active_free_digest: Sha256Digest
    raw_nonzero_ordered_interaction_count: InteractionRowCount
    raw_interaction_digest: Sha256Digest
    linear_source_row_count: PositiveInteger
    linear_source_digest: Sha256Digest
    first_feedback_row_count: PositiveInteger
    first_feedback_digest: Sha256Digest
    every_field_is_transverse: Literal[True]
    every_field_is_hermitian: Literal[True]

    @model_validator(mode="after")
    def reconstructs_target_and_material_counts(self: Self) -> Self:
        if self.target_mode != TARGET_MODE or self.target_rate != _mode_squared(TARGET_MODE):
            raise ValueError("the B121 critical target drifted")
        if self.ancestor_mode_count != EXPECTED_ANCESTOR_MODE_COUNT:
            raise ValueError("the reverse target ancestry drifted")
        if (
            self.linear_source_row_count,
            self.linear_source_digest,
            self.first_feedback_row_count,
        ) != (
            EXPECTED_LINEAR_SOURCE_ROW_COUNT,
            EXPECTED_LINEAR_SOURCE_DIGEST,
            EXPECTED_FIRST_FEEDBACK_ROW_COUNT,
        ):
            raise ValueError("the first signed feedback rows drifted")
        if self.raw_nonzero_ordered_interaction_count < self.linear_source_row_count:
            raise ValueError("raw target interactions cannot be fewer than aggregated rows")
        return self


class EndpointResponseLedger(_FrozenCertificateModel):
    name: EndpointName
    forcing_row_count: PositiveInteger
    forcing_digest: Sha256Digest
    response_row_count: PositiveInteger
    response_digest: Sha256Digest
    component_intervals: DirectedFourierComponentIntervals
    component_interval_digest: Sha256Digest
    magnitude: DirectedDecimalInterval
    exponential_count: PositiveInteger
    direct_kernel_values: DecimalComponents
    direct_values_inside_intervals: Literal[True]

    @model_validator(mode="after")
    def reconstructs_directed_endpoint(self: Self) -> Self:
        if self.magnitude[0] <= 0:
            raise ValueError("the endpoint magnitude must be strictly positive")
        if self.component_interval_digest != _canonical_digest(
            [[str(lower), str(upper)] for lower, upper in self.component_intervals]
        ):
            raise ValueError("the directed component intervals drifted")
        if not _direct_values_inside(self.direct_kernel_values, self.component_intervals):
            raise ValueError("the independent direct-kernel values escaped the enclosure")
        return self


class TruthBoundaryLedger(_FrozenCertificateModel):
    higher_linear_chains_enclosed: Literal[False]
    omitted_linear_tail_bounded: Literal[False]
    nonlinear_remainder_bounded: Literal[False]
    complete_b106_endpoint_box_proved: Literal[False]
    trajectory_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B144FirstFeedbackLedger(_FrozenCertificateModel):
    sign_convention: Literal["w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w)"]
    horizon: ExactRational
    inputs: InputLedger
    ancestry: AncestryLedger
    free_response: EndpointResponseLedger
    first_feedback: EndpointResponseLedger
    first_prefix: EndpointResponseLedger
    b106_pair_cap: ExactRational
    per_hermitian_mode_cap: ExactRational
    necessary_omitted_cancellation: DirectedDecimalInterval
    first_feedback_reduces_critical_magnitude: Literal[False]
    first_prefix_exceeds_free_response: Literal[True]
    first_prefix_exceeds_per_pair_cap: Literal[True]
    truth_boundary: TruthBoundaryLedger

    @model_validator(mode="after")
    def reconstructs_exact_scope(self: Self) -> Self:
        if self.sign_convention != SIGN_CONVENTION or self.horizon != T4:
            raise ValueError("the B144 equation or horizon drifted")
        if (self.b106_pair_cap, self.per_hermitian_mode_cap) != (
            B106_PAIR_CAP,
            PER_HERMITIAN_MODE_CAP,
        ):
            raise ValueError("the Hermitian-pair endpoint budget drifted")
        cap = _decimal_fraction_exact(self.per_hermitian_mode_cap)
        expected_cancellation = (
            DOWNWARD.subtract(self.first_prefix.magnitude[0], cap),
            UPWARD.subtract(self.first_prefix.magnitude[1], cap),
        )
        if self.necessary_omitted_cancellation != expected_cancellation:
            raise ValueError("the necessary omitted cancellation interval drifted")
        if self.first_prefix.magnitude[0] <= self.free_response.magnitude[1]:
            raise ValueError("the first signed prefix no longer exceeds the free response")
        if self.first_prefix.magnitude[0] <= cap:
            raise ValueError("the first signed prefix no longer exceeds the per-pair cap")
        return self


class B144FirstFeedbackCertificate(_FrozenCertificateModel):
    schema_version: Literal["b144-first-feedback-v1"]
    ledger: B144FirstFeedbackLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        observed = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != observed:
            raise ValueError("the B144 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B144 mathematical digest drifted to {self.mathematical_digest}"
            )
        return self


class _RawInteractionRow(_FrozenCertificateModel):
    side: InteractionSide
    center_key: ExactSymbolicHeatKey
    free_key: ExactSymbolicHeatKey
    result_key: ExactSymbolicHeatKey
    coefficient: ExactGaussianFourierVector


class _FirstFeedbackCore(_FrozenCertificateModel):
    ancestor_modes: frozenset[FourierMode]
    source_core: ExactSymbolicHeatField
    free_core: ExactSymbolicHeatField
    active_center: ExactSymbolicHeatField
    active_free: ExactSymbolicHeatField
    raw_rows: tuple[_RawInteractionRow, ...]
    linear_source: ExactSymbolicHeatField
    first_feedback: ExactSymbolicHeatField


def _gaussian_add(
    left: GaussianRationalCoefficient,
    right: GaussianRationalCoefficient,
) -> GaussianRationalCoefficient:
    return left[0] + right[0], left[1] + right[1]


def _gaussian_subtract(
    left: GaussianRationalCoefficient,
    right: GaussianRationalCoefficient,
) -> GaussianRationalCoefficient:
    return left[0] - right[0], left[1] - right[1]


def _gaussian_multiply(
    left: GaussianRationalCoefficient,
    right: GaussianRationalCoefficient,
) -> GaussianRationalCoefficient:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gaussian_scale(
    value: GaussianRationalCoefficient,
    scalar: ExactRational,
) -> GaussianRationalCoefficient:
    return scalar * value[0], scalar * value[1]


def _gaussian_conjugate(
    value: GaussianRationalCoefficient,
) -> GaussianRationalCoefficient:
    return value[0], -value[1]


def _vector_add(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    return (
        _gaussian_add(left[0], right[0]),
        _gaussian_add(left[1], right[1]),
        _gaussian_add(left[2], right[2]),
    )


def _vector_subtract(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    return (
        _gaussian_subtract(left[0], right[0]),
        _gaussian_subtract(left[1], right[1]),
        _gaussian_subtract(left[2], right[2]),
    )


def _vector_scale(
    value: ExactGaussianFourierVector,
    scalar: GaussianRationalCoefficient,
) -> ExactGaussianFourierVector:
    return (
        _gaussian_multiply(scalar, value[0]),
        _gaussian_multiply(scalar, value[1]),
        _gaussian_multiply(scalar, value[2]),
    )


def _vector_rational_scale(
    value: ExactGaussianFourierVector,
    scalar: ExactRational,
) -> ExactGaussianFourierVector:
    return (
        _gaussian_scale(value[0], scalar),
        _gaussian_scale(value[1], scalar),
        _gaussian_scale(value[2], scalar),
    )


def _vector_conjugate(value: ExactGaussianFourierVector) -> ExactGaussianFourierVector:
    return (
        _gaussian_conjugate(value[0]),
        _gaussian_conjugate(value[1]),
        _gaussian_conjugate(value[2]),
    )


def _vector_cross(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    return (
        _gaussian_subtract(
            _gaussian_multiply(left[1], right[2]),
            _gaussian_multiply(left[2], right[1]),
        ),
        _gaussian_subtract(
            _gaussian_multiply(left[2], right[0]),
            _gaussian_multiply(left[0], right[2]),
        ),
        _gaussian_subtract(
            _gaussian_multiply(left[0], right[1]),
            _gaussian_multiply(left[1], right[0]),
        ),
    )


def _vector_dot(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> GaussianRationalCoefficient:
    result = ZERO_GAUSSIAN
    for left_component, right_component in zip(left, right, strict=True):
        result = _gaussian_add(result, _gaussian_multiply(left_component, right_component))
    return result


def _mode_vector(mode: FourierMode) -> ExactGaussianFourierVector:
    return (
        (Fraction(mode[0]), ZERO),
        (Fraction(mode[1]), ZERO),
        (Fraction(mode[2]), ZERO),
    )


def _mode_squared(mode: FourierMode) -> FourierHeatRate:
    return sum(component * component for component in mode)


def _add_modes(left: FourierMode, right: FourierMode) -> FourierMode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _subtract_modes(left: FourierMode, right: FourierMode) -> FourierMode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


def _negate_mode(mode: FourierMode) -> FourierMode:
    return -mode[0], -mode[1], -mode[2]


def _project_mode(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    if mode == (0, 0, 0):
        return value
    longitudinal = _vector_dot(_mode_vector(mode), value)
    mode_squared = _mode_squared(mode)
    correction = (
        _gaussian_scale(longitudinal, Fraction(mode[0], mode_squared)),
        _gaussian_scale(longitudinal, Fraction(mode[1], mode_squared)),
        _gaussian_scale(longitudinal, Fraction(mode[2], mode_squared)),
    )
    return _vector_subtract(value, correction)


def _add_symbolic(
    field: ExactSymbolicHeatField,
    key: ExactSymbolicHeatKey,
    value: ExactGaussianFourierVector,
) -> None:
    combined = _vector_add(field.get(key, ZERO_VECTOR), value)
    if combined == ZERO_VECTOR:
        field.pop(key, None)
    else:
        field[key] = combined


def _field_add(
    left: ExactSymbolicHeatField,
    right: ExactSymbolicHeatField,
) -> ExactSymbolicHeatField:
    result = dict(left)
    for key, value in right.items():
        _add_symbolic(result, key, value)
    return result


def _duhamel(field: ExactSymbolicHeatField) -> ExactSymbolicHeatField:
    result: ExactSymbolicHeatField = {}
    for (mode, forcing_rate, degree), value in sorted(field.items()):
        output_rate = _mode_squared(mode)
        if output_rate == forcing_rate:
            _add_symbolic(
                result,
                (mode, output_rate, degree + 1),
                _vector_rational_scale(value, Fraction(1, degree + 1)),
            )
            continue
        delta = output_rate - forcing_rate
        coefficients: dict[SymbolicTimeDegree, ExactRational] = {degree: Fraction(1, delta)}
        for power in range(degree, 0, -1):
            coefficients[power - 1] = -power * coefficients[power] / delta
        for power, scalar in sorted(coefficients.items()):
            _add_symbolic(
                result,
                (mode, forcing_rate, power),
                _vector_rational_scale(value, scalar),
            )
        _add_symbolic(
            result,
            (mode, output_rate, 0),
            _vector_rational_scale(value, -coefficients[0]),
        )
    return result


def _rows_by_mode(field: ExactSymbolicHeatField) -> SymbolicRowsByMode:
    result: SymbolicRowsByMode = defaultdict(list)
    for key, value in sorted(field.items()):
        result[key[0]].append((key, value))
    return dict(result)


def _bilinear_value(
    left_mode: FourierMode,
    left_value: ExactGaussianFourierVector,
    right_mode: FourierMode,
    right_value: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    output_mode = _add_modes(left_mode, right_mode)
    right_curl = _vector_scale(
        _vector_cross(_mode_vector(right_mode), right_value),
        IMAGINARY_UNIT,
    )
    return _project_mode(output_mode, _vector_cross(left_value, right_curl))


def _first_feedback_core(
    center: ExactSymbolicHeatField,
    defect: ExactSymbolicHeatField,
    target: FourierMode,
) -> _FirstFeedbackCore:
    center_index = _rows_by_mode(center)
    defect_index = _rows_by_mode(defect)
    ancestor_modes = frozenset(
        source_mode
        for center_mode in center_index
        if (source_mode := _subtract_modes(target, center_mode)) in defect_index
    )
    source_core = {key: value for key, value in defect.items() if key[0] in ancestor_modes}
    free_core = _duhamel(source_core)
    free_index = _rows_by_mode(free_core)
    linear_source: ExactSymbolicHeatField = {}
    raw_rows: list[_RawInteractionRow] = []
    active_center_keys: set[ExactSymbolicHeatKey] = set()
    active_free_keys: set[ExactSymbolicHeatKey] = set()

    for center_mode, center_rows in sorted(center_index.items()):
        free_mode = _subtract_modes(target, center_mode)
        for center_key, center_value in center_rows:
            for free_key, free_value in free_index.get(free_mode, ()):
                interactions: tuple[
                    tuple[InteractionSide, ExactGaussianFourierVector],
                    tuple[InteractionSide, ExactGaussianFourierVector],
                ] = (
                    ("a_y", _bilinear_value(center_mode, center_value, free_mode, free_value)),
                    ("y_a", _bilinear_value(free_mode, free_value, center_mode, center_value)),
                )
                for side, value in interactions:
                    if value == ZERO_VECTOR:
                        continue
                    active_center_keys.add(center_key)
                    active_free_keys.add(free_key)
                    result_key = (
                        target,
                        center_key[1] + free_key[1],
                        center_key[2] + free_key[2],
                    )
                    _add_symbolic(linear_source, result_key, value)
                    raw_rows.append(
                        _RawInteractionRow(
                            side=side,
                            center_key=center_key,
                            free_key=free_key,
                            result_key=result_key,
                            coefficient=value,
                        )
                    )

    raw_rows.sort(key=lambda row: row.model_dump_json())
    return _FirstFeedbackCore(
        ancestor_modes=ancestor_modes,
        source_core=source_core,
        free_core=free_core,
        active_center={key: center[key] for key in active_center_keys},
        active_free={key: free_core[key] for key in active_free_keys},
        raw_rows=tuple(raw_rows),
        linear_source=linear_source,
        first_feedback=_duhamel(linear_source),
    )


def _canonical_digest(value: object) -> Sha256Digest:
    return hashlib.sha256(
        json.dumps(value, separators=(",", ":"), sort_keys=False).encode()
    ).hexdigest()


def _vector_payload(value: ExactGaussianFourierVector) -> list[object]:
    return [
        [
            [component[0].numerator, component[0].denominator],
            [component[1].numerator, component[1].denominator],
        ]
        for component in value
    ]


def _row_digest(field: ExactSymbolicHeatField) -> Sha256Digest:
    rows: list[object] = []
    for (mode, rate, degree), value in sorted(field.items()):
        rows.append([list(mode), rate, degree, _vector_payload(value)])
    return _canonical_digest(rows)


def _support_digest(modes: frozenset[FourierMode]) -> Sha256Digest:
    return _canonical_digest([list(mode) for mode in sorted(modes)])


def _raw_interaction_digest(rows: tuple[_RawInteractionRow, ...]) -> Sha256Digest:
    payload: list[object] = []
    for row in rows:
        payload.append(
            [
                row.side,
                [list(row.center_key[0]), row.center_key[1], row.center_key[2]],
                [list(row.free_key[0]), row.free_key[1], row.free_key[2]],
                [list(row.result_key[0]), row.result_key[1], row.result_key[2]],
                _vector_payload(row.coefficient),
            ]
        )
    return _canonical_digest(payload)


def _fraction_interval(value: ExactRational) -> DirectedDecimalInterval:
    return (
        DOWNWARD.divide(Decimal(value.numerator), Decimal(value.denominator)),
        UPWARD.divide(Decimal(value.numerator), Decimal(value.denominator)),
    )


def _decimal_fraction_exact(value: ExactRational) -> Decimal:
    result = NEAREST.divide(Decimal(value.numerator), Decimal(value.denominator))
    if Fraction(result) != value:
        raise FirstFeedbackError("a required terminating Decimal did not terminate exactly")
    return result


def _exponential_interval(negative_argument: Decimal) -> DirectedDecimalInterval:
    if negative_argument > 0:
        raise FirstFeedbackError("the exponential argument must be nonpositive")
    nearest = NEAREST.exp(negative_argument)
    return NEAREST.next_minus(nearest), NEAREST.next_plus(nearest)


def _context_free_decimal_abs(value: Decimal) -> Decimal:
    return value.copy_abs()


def _interval_multiply(
    left: DirectedDecimalInterval,
    right: DirectedDecimalInterval,
) -> DirectedDecimalInterval:
    return (
        min(DOWNWARD.multiply(a, b) for a in left for b in right),
        max(UPWARD.multiply(a, b) for a in left for b in right),
    )


def _evaluate_mode(
    field: ExactSymbolicHeatField,
    mode: FourierMode,
    horizon: ExactRational,
) -> tuple[DirectedFourierComponentIntervals, DirectedDecimalInterval, PositiveInteger]:
    horizon_decimal = _decimal_fraction_exact(horizon)
    mutable_components = [[Decimal(), Decimal()] for _ in range(6)]
    exponential_cache: dict[FourierHeatRate, DirectedDecimalInterval] = {}
    for (row_mode, rate, degree), value in sorted(field.items()):
        if row_mode != mode:
            continue
        exponential = exponential_cache.get(rate)
        if exponential is None:
            exponential = _exponential_interval(
                NEAREST.multiply(Decimal(rate).copy_negate(), horizon_decimal)
            )
            exponential_cache[rate] = exponential
        for component_index, component in enumerate(value):
            for phase_index, scalar in enumerate(component):
                term = _interval_multiply(
                    _fraction_interval(scalar * horizon**degree),
                    exponential,
                )
                slot = mutable_components[2 * component_index + phase_index]
                slot[0] = DOWNWARD.add(slot[0], term[0])
                slot[1] = UPWARD.add(slot[1], term[1])

    components: DirectedFourierComponentIntervals = tuple(
        (lower, upper) for lower, upper in mutable_components
    )  # type: ignore[assignment]
    square_lower = Decimal()
    square_upper = Decimal()
    for lower, upper in components:
        absolute_upper = max(
            _context_free_decimal_abs(lower),
            _context_free_decimal_abs(upper),
        )
        absolute_lower = (
            Decimal()
            if lower <= 0 <= upper
            else min(
                _context_free_decimal_abs(lower),
                _context_free_decimal_abs(upper),
            )
        )
        square_lower = DOWNWARD.add(
            square_lower,
            DOWNWARD.multiply(absolute_lower, absolute_lower),
        )
        square_upper = UPWARD.add(
            square_upper,
            UPWARD.multiply(absolute_upper, absolute_upper),
        )
    magnitude = (
        NEAREST.next_minus(NEAREST.sqrt(square_lower)),
        NEAREST.next_plus(NEAREST.sqrt(square_upper)),
    )
    if not exponential_cache:
        raise FirstFeedbackError("the requested endpoint response is empty")
    return components, magnitude, len(exponential_cache)


def _direct_fraction(value: ExactRational) -> Decimal:
    return DIRECT.divide(Decimal(value.numerator), Decimal(value.denominator))


def _direct_kernel_decimal(
    output_rate: FourierHeatRate,
    forcing_rate: FourierHeatRate,
    degree: SymbolicTimeDegree,
    horizon: ExactRational,
) -> Decimal:
    horizon_decimal = _direct_fraction(horizon)
    if output_rate == forcing_rate:
        return DIRECT.divide(
            DIRECT.multiply(
                DIRECT.exp(DIRECT.multiply(Decimal(-output_rate), horizon_decimal)),
                DIRECT.power(horizon_decimal, degree + 1),
            ),
            Decimal(degree + 1),
        )
    delta = output_rate - forcing_rate
    coefficients: dict[SymbolicTimeDegree, Decimal] = {
        degree: DIRECT.divide(Decimal(1), Decimal(delta))
    }
    for power in range(degree, 0, -1):
        coefficients[power - 1] = DIRECT.divide(
            DIRECT.multiply(Decimal(-power), coefficients[power]),
            Decimal(delta),
        )
    polynomial = Decimal()
    for power, coefficient in coefficients.items():
        polynomial = DIRECT.add(
            polynomial,
            DIRECT.multiply(coefficient, DIRECT.power(horizon_decimal, power)),
        )
    return DIRECT.subtract(
        DIRECT.multiply(
            DIRECT.exp(DIRECT.multiply(Decimal(-forcing_rate), horizon_decimal)),
            polynomial,
        ),
        DIRECT.multiply(
            coefficients[0],
            DIRECT.exp(DIRECT.multiply(Decimal(-output_rate), horizon_decimal)),
        ),
    )


def _evaluate_forcing_direct_decimal(
    field: ExactSymbolicHeatField,
    mode: FourierMode,
    horizon: ExactRational,
) -> DecimalComponents:
    mutable_result = [Decimal() for _ in range(6)]
    output_rate = _mode_squared(mode)
    kernel_cache: dict[tuple[FourierHeatRate, SymbolicTimeDegree], Decimal] = {}
    for (row_mode, forcing_rate, degree), value in sorted(field.items()):
        if row_mode != mode:
            continue
        cache_key = forcing_rate, degree
        kernel = kernel_cache.get(cache_key)
        if kernel is None:
            kernel = _direct_kernel_decimal(output_rate, forcing_rate, degree, horizon)
            kernel_cache[cache_key] = kernel
        for component_index, component in enumerate(value):
            for phase_index, scalar in enumerate(component):
                slot = 2 * component_index + phase_index
                mutable_result[slot] = DIRECT.add(
                    mutable_result[slot],
                    DIRECT.multiply(_direct_fraction(scalar), kernel),
                )
    return tuple(mutable_result)  # type: ignore[return-value]


def _direct_values_inside(
    values: DecimalComponents,
    intervals: DirectedFourierComponentIntervals,
) -> bool:
    return all(
        lower < value < upper if lower != upper else value == lower
        for value, (lower, upper) in zip(values, intervals, strict=True)
    )


def _is_transverse(field: ExactSymbolicHeatField) -> bool:
    return all(
        _vector_dot(_mode_vector(mode), value) == ZERO_GAUSSIAN
        for (mode, _, _), value in field.items()
    )


def _is_hermitian_pair(
    positive: ExactSymbolicHeatField,
    negative: ExactSymbolicHeatField,
) -> bool:
    if len(positive) != len(negative):
        return False
    return all(
        negative.get((_negate_mode(mode), rate, degree)) == _vector_conjugate(value)
        for (mode, rate, degree), value in positive.items()
    )


def _endpoint_ledger(
    name: EndpointName,
    forcing: ExactSymbolicHeatField,
    response: ExactSymbolicHeatField,
) -> EndpointResponseLedger:
    components, magnitude, exponential_count = _evaluate_mode(response, TARGET_MODE, T4)
    direct_values = _evaluate_forcing_direct_decimal(forcing, TARGET_MODE, T4)
    component_payload = [[str(lower), str(upper)] for lower, upper in components]
    if not _direct_values_inside(direct_values, components):
        raise FirstFeedbackError("the direct-kernel cross-check escaped its interval")
    direct_values_inside_intervals: Literal[True] = True
    return EndpointResponseLedger(
        name=name,
        forcing_row_count=len(forcing),
        forcing_digest=_row_digest(forcing),
        response_row_count=len(response),
        response_digest=_row_digest(response),
        component_intervals=components,
        component_interval_digest=_canonical_digest(component_payload),
        magnitude=magnitude,
        exponential_count=exponential_count,
        direct_kernel_values=direct_values,
        direct_values_inside_intervals=direct_values_inside_intervals,
    )


def build_b144_first_feedback_certificate(
    center: ExactSymbolicHeatField,
    defect: ExactSymbolicHeatField,
) -> B144FirstFeedbackCertificate:
    positive = _first_feedback_core(center, defect, TARGET_MODE)
    negative = _first_feedback_core(center, defect, NEGATIVE_TARGET_MODE)
    target_source = {key: value for key, value in defect.items() if key[0] == TARGET_MODE}
    negative_target_source = {
        key: value for key, value in defect.items() if key[0] == NEGATIVE_TARGET_MODE
    }
    free_target = _duhamel(target_source)
    negative_free_target = _duhamel(negative_target_source)
    prefix_forcing = _field_add(target_source, positive.linear_source)
    prefix_response = _field_add(free_target, positive.first_feedback)

    transverse_fields = (
        positive.source_core,
        positive.free_core,
        positive.linear_source,
        positive.first_feedback,
    )
    hermitian_pairs = (
        (positive.source_core, negative.source_core),
        (positive.free_core, negative.free_core),
        (positive.linear_source, negative.linear_source),
        (positive.first_feedback, negative.first_feedback),
        (target_source, negative_target_source),
        (free_target, negative_free_target),
    )
    every_field_is_transverse: Literal[True] = True
    every_field_is_hermitian: Literal[True] = True
    if not all(_is_transverse(field) for field in transverse_fields):
        raise FirstFeedbackError("a first-feedback field lost transversality")
    if not all(_is_hermitian_pair(*pair) for pair in hermitian_pairs):
        raise FirstFeedbackError("the target replay lost Hermitian symmetry")

    free_response = _endpoint_ledger("free", target_source, free_target)
    first_feedback = _endpoint_ledger(
        "first_feedback",
        positive.linear_source,
        positive.first_feedback,
    )
    first_prefix = _endpoint_ledger("first_prefix", prefix_forcing, prefix_response)
    cap_decimal = _decimal_fraction_exact(PER_HERMITIAN_MODE_CAP)
    necessary_cancellation = (
        DOWNWARD.subtract(first_prefix.magnitude[0], cap_decimal),
        UPWARD.subtract(first_prefix.magnitude[1], cap_decimal),
    )

    ledger = B144FirstFeedbackLedger(
        sign_convention=SIGN_CONVENTION,
        horizon=T4,
        inputs=InputLedger(
            center_row_count=len(center),
            center_digest=_row_digest(center),
            defect_row_count=len(defect),
            defect_digest=_row_digest(defect),
        ),
        ancestry=AncestryLedger(
            target_mode=TARGET_MODE,
            target_rate=_mode_squared(TARGET_MODE),
            ancestor_mode_count=len(positive.ancestor_modes),
            ancestor_mode_digest=_support_digest(positive.ancestor_modes),
            source_core_row_count=len(positive.source_core),
            source_core_digest=_row_digest(positive.source_core),
            free_core_row_count=len(positive.free_core),
            free_core_digest=_row_digest(positive.free_core),
            active_center_row_count=len(positive.active_center),
            active_center_digest=_row_digest(positive.active_center),
            active_free_row_count=len(positive.active_free),
            active_free_digest=_row_digest(positive.active_free),
            raw_nonzero_ordered_interaction_count=len(positive.raw_rows),
            raw_interaction_digest=_raw_interaction_digest(positive.raw_rows),
            linear_source_row_count=len(positive.linear_source),
            linear_source_digest=_row_digest(positive.linear_source),
            first_feedback_row_count=len(positive.first_feedback),
            first_feedback_digest=_row_digest(positive.first_feedback),
            every_field_is_transverse=every_field_is_transverse,
            every_field_is_hermitian=every_field_is_hermitian,
        ),
        free_response=free_response,
        first_feedback=first_feedback,
        first_prefix=first_prefix,
        b106_pair_cap=B106_PAIR_CAP,
        per_hermitian_mode_cap=PER_HERMITIAN_MODE_CAP,
        necessary_omitted_cancellation=necessary_cancellation,
        first_feedback_reduces_critical_magnitude=False,
        first_prefix_exceeds_free_response=True,
        first_prefix_exceeds_per_pair_cap=True,
        truth_boundary=TruthBoundaryLedger(
            higher_linear_chains_enclosed=False,
            omitted_linear_tail_bounded=False,
            nonlinear_remainder_bounded=False,
            complete_b106_endpoint_box_proved=False,
            trajectory_through_t4_proved=False,
            b95_entry_proved=False,
            global_regularity_proved=False,
            clay_solution_proved=False,
        ),
    )
    return B144FirstFeedbackCertificate(
        schema_version=SCHEMA_VERSION,
        ledger=ledger,
        mathematical_digest=hashlib.sha256(ledger.model_dump_json().encode()).hexdigest(),
    )
