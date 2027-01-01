from __future__ import annotations

import hashlib
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierHeatRate,
    FourierMode,
    GaussianRationalCoefficient,
    HeatPhaseMismatch,
    InteractionRowCount,
    PositiveExactRational,
    PositiveInteger,
    Sha256Digest,
    VerticalFourierGrade,
)

EXPECTED_LAUNCH_DIGEST = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_PLANAR_ROW_DIGEST = "36515055d7492b64f0b6ec20ac31943152318d3d0d7e8958cc477b3c31b881ec"
EXPECTED_FULL_ROW_DIGEST = "c5c709316e2450daeeea19cf88299b8945233afdbeaef974c78b92ba1aef1c67"
EXPECTED_RESONANT_ROW_DIGEST = "6032aa469b7d904231328f92b8cadf325faa3f164591699293401b44defa9cd0"
EXPECTED_RESONANT_FIELD_DIGEST = "7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2"
EXPECTED_SOURCE_JET_ROW_DIGEST = "39a0c0e054d014779efe2e6e333b9ceb494a4876a04a77d287659d670cbca9d0"
EXPECTED_SOURCE_JET_FIELD_DIGEST = (
    "e6ece0845ad482790abf20775a0219a223bb907b7254db0d9ae765cc0ecf9f68"
)
EXPECTED_MATHEMATICAL_DIGEST = "23e32c05cbffaa3eac41cc4659a8a66e4b7c40e2305e4e6dd9bb194097180d86"
EXPECTED_GRADE_DIGESTS: tuple[tuple[VerticalFourierGrade, Sha256Digest], ...] = (
    (-2, "2b049f3aa215b4800ca48760a0fa976e8ceff206d17b72adc38ccb6b9859f27d"),
    (-1, "7bf9900173728124450535985648b192f02e0dc8ea8fa9e1127b90cb03ce14fe"),
    (1, "ddcd744d739f50ae3df073c508a3648750af9e274765019533b788c3c2119c26"),
    (2, "1d9e516553030b79e9bb06910639ed658367272f8df6972262fbf2a067aa9b29"),
)
EXPECTED_SIGNED_MISMATCH_COUNTS: tuple[tuple[HeatPhaseMismatch, PositiveInteger], ...] = (
    (-8, 80),
    (-4, 160),
    (-2, 80),
    (2, 80),
    (4, 160),
    (8, 80),
)
EXPECTED_ABSOLUTE_MISMATCH_COUNTS: tuple[tuple[PositiveInteger, PositiveInteger], ...] = (
    (2, 160),
    (4, 320),
    (8, 160),
)
EXPECTED_MINIMUM_HORIZONTAL_RATES: tuple[tuple[PositiveInteger, PositiveInteger], ...] = (
    (2, 48_268_090),
    (4, 48_268_090),
    (8, 48_268_090),
)
EXPECTED_SOURCE_WITNESS_DIGEST = "ab1a70e8523e416772fefb36ed80904dfd51aadc5718596255aa78cc940bc383"
HORIZONTAL_BASIS: tuple[FourierMode, FourierMode] = ((-46, 9, 0), (9, 46, 0))
B122_VERTICAL_GRADES: tuple[Literal[-2], Literal[-1], Literal[1], Literal[2]] = (
    -2,
    -1,
    1,
    2,
)
T4 = Fraction(1, 2_500_000)

type InteractionRows = tuple["InteractionRow", ...]
type MismatchCounts = tuple[tuple[HeatPhaseMismatch, PositiveInteger], ...]
type AbsoluteMismatchCounts = tuple[tuple[PositiveInteger, PositiveInteger], ...]

ZERO = Fraction()
ZERO_GAUSSIAN: GaussianRationalCoefficient = ZERO, ZERO
IMAGINARY_UNIT: GaussianRationalCoefficient = ZERO, Fraction(1)
ZERO_VECTOR: ExactGaussianFourierVector = (
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
)


class ResonanceBoundaryError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class InteractionRow(_FrozenCertificateModel):
    left_mode: FourierMode
    right_mode: FourierMode
    output_mode: FourierMode
    left_rate: FourierHeatRate
    right_rate: FourierHeatRate
    output_rate: FourierHeatRate
    mismatch: HeatPhaseMismatch
    coefficient: ExactGaussianFourierVector

    @model_validator(mode="after")
    def reconstructs_rates(self: Self) -> Self:
        if self.output_mode != _add_modes(self.left_mode, self.right_mode):
            raise ValueError("an interaction output mode is inconsistent")
        expected_rates = (
            _mode_squared(self.left_mode),
            _mode_squared(self.right_mode),
            _mode_squared(self.output_mode),
        )
        if (self.left_rate, self.right_rate, self.output_rate) != expected_rates:
            raise ValueError("an interaction heat rate is inconsistent")
        if self.mismatch != self.output_rate - self.left_rate - self.right_rate:
            raise ValueError("an interaction heat mismatch is inconsistent")
        if self.coefficient == ZERO_VECTOR:
            raise ValueError("a canonical interaction row cannot be zero")
        return self


class QuadraticFieldLedger(_FrozenCertificateModel):
    support_count: PositiveInteger
    nonzero_row_count: PositiveInteger
    resonant_row_count: InteractionRowCount
    minimum_nonzero_absolute_mismatch: PositiveInteger
    minimum_mismatch_row_count: PositiveInteger
    payload_byte_count: PositiveInteger
    payload_digest: Sha256Digest


class InteractionSubsetLedger(_FrozenCertificateModel):
    nonzero_row_count: PositiveInteger
    payload_byte_count: PositiveInteger
    payload_digest: Sha256Digest


class GradeDigest(_FrozenCertificateModel):
    grade: VerticalFourierGrade
    digest: Sha256Digest


class LaunchResonanceLedger(_FrozenCertificateModel):
    planar: QuadraticFieldLedger
    full: QuadraticFieldLedger
    resonant: InteractionSubsetLedger
    nonresonant: InteractionSubsetLedger
    nonresonant_payload_equals_planar: Literal[True]
    resonances_are_exactly_planar_shear: Literal[True]
    resonant_outputs_are_unique: Literal[True]
    resonant_aggregate_support_count: PositiveInteger
    resonant_aggregate_digest: Sha256Digest
    grade_digests: tuple[GradeDigest, GradeDigest, GradeDigest, GradeDigest]

    @model_validator(mode="after")
    def reconstructs_launch_boundary(self: Self) -> Self:
        if self.planar != _expected_planar_ledger():
            raise ValueError("the planar launch row ledger drifted")
        if self.full != _expected_full_ledger():
            raise ValueError("the full launch row ledger drifted")
        expected_resonant = InteractionSubsetLedger(
            nonzero_row_count=160,
            payload_byte_count=23_524,
            payload_digest=EXPECTED_RESONANT_ROW_DIGEST,
        )
        expected_nonresonant = InteractionSubsetLedger(
            nonzero_row_count=480,
            payload_byte_count=75_198,
            payload_digest=EXPECTED_PLANAR_ROW_DIGEST,
        )
        if self.resonant != expected_resonant or self.nonresonant != expected_nonresonant:
            raise ValueError("the launch resonance split drifted")
        if (
            self.resonant_aggregate_support_count,
            self.resonant_aggregate_digest,
        ) != (160, EXPECTED_RESONANT_FIELD_DIGEST):
            raise ValueError("the launch resonant aggregate drifted")
        if tuple((row.grade, row.digest) for row in self.grade_digests) != (EXPECTED_GRADE_DIGESTS):
            raise ValueError("the B122 grade digests drifted")
        return self


class InteractionWitness(_FrozenCertificateModel):
    left_mode: FourierMode
    right_mode: FourierMode
    output_mode: FourierMode
    left_rate: FourierHeatRate
    right_rate: FourierHeatRate
    output_rate: FourierHeatRate
    mismatch: HeatPhaseMismatch
    coefficient: ExactGaussianFourierVector
    payload_byte_count: PositiveInteger
    payload_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_row_payload(self: Self) -> Self:
        row = InteractionRow(
            left_mode=self.left_mode,
            right_mode=self.right_mode,
            output_mode=self.output_mode,
            left_rate=self.left_rate,
            right_rate=self.right_rate,
            output_rate=self.output_rate,
            mismatch=self.mismatch,
            coefficient=self.coefficient,
        )
        payload = _encode_rows((row,))
        if self.payload_byte_count != len(payload):
            raise ValueError("an interaction witness byte count drifted")
        if self.payload_digest != hashlib.sha256(payload).hexdigest():
            raise ValueError("an interaction witness digest drifted")
        return self


class GammaMismatchLedger(_FrozenCertificateModel):
    horizontal_basis: tuple[FourierMode, FourierMode]
    horizontal_basis_norm_square: PositiveInteger
    horizontal_basis_dot_product: Literal[0]
    b122_vertical_grades: tuple[Literal[-2], Literal[-1], Literal[1], Literal[2]]
    minimum_nonzero_absolute_mismatch: PositiveInteger
    b122_grade_pairs_are_nonresonant: Literal[True]
    minimum_is_sharp: Literal[True]
    witness: InteractionWitness

    @model_validator(mode="after")
    def reconstructs_gamma_theorem(self: Self) -> Self:
        if self.horizontal_basis != HORIZONTAL_BASIS:
            raise ValueError("the Gamma basis drifted")
        first, second = self.horizontal_basis
        if (
            self.horizontal_basis_norm_square,
            self.horizontal_basis_dot_product,
        ) != (_mode_squared(first), _mode_dot(first, second)):
            raise ValueError("the Gamma basis geometry drifted")
        if _mode_squared(first) != _mode_squared(second) or _mode_squared(first) != 2_197:
            raise ValueError("the Gamma heat scale drifted")
        if self.b122_vertical_grades != B122_VERTICAL_GRADES:
            raise ValueError("the B122 vertical grades drifted")
        if self.minimum_nonzero_absolute_mismatch != 2:
            raise ValueError("the sharp Gamma mismatch floor drifted")
        if self.witness != _structural_gamma_witness():
            raise ValueError("the sharp Gamma witness drifted")
        return self


class SourceJetLedger(_FrozenCertificateModel):
    shear_support_count: PositiveInteger
    generated_linearization_support_count: PositiveInteger
    b_time_derivative_support_count: PositiveInteger
    nonzero_row_count: PositiveInteger
    payload_byte_count: PositiveInteger
    payload_digest: Sha256Digest
    signed_mismatch_counts: MismatchCounts
    absolute_mismatch_counts: AbsoluteMismatchCounts
    minimum_horizontal_rate_by_absolute_mismatch: AbsoluteMismatchCounts
    aggregate_support_count: PositiveInteger
    aggregate_digest: Sha256Digest
    aggregate_equals_dn_s0_dn_p0_s0: Literal[True]
    launch_gap_survives: Literal[False]
    mismatch_two_witness: InteractionWitness

    @model_validator(mode="after")
    def reconstructs_source_jet_boundary(self: Self) -> Self:
        expected_scalars = (
            self.shear_support_count,
            self.generated_linearization_support_count,
            self.b_time_derivative_support_count,
            self.nonzero_row_count,
            self.payload_byte_count,
            self.payload_digest,
            self.signed_mismatch_counts,
            self.absolute_mismatch_counts,
            self.minimum_horizontal_rate_by_absolute_mismatch,
            self.aggregate_support_count,
            self.aggregate_digest,
        )
        if expected_scalars != (
            4,
            160,
            164,
            640,
            112_768,
            EXPECTED_SOURCE_JET_ROW_DIGEST,
            EXPECTED_SIGNED_MISMATCH_COUNTS,
            EXPECTED_ABSOLUTE_MISMATCH_COUNTS,
            EXPECTED_MINIMUM_HORIZONTAL_RATES,
            360,
            EXPECTED_SOURCE_JET_FIELD_DIGEST,
        ):
            raise ValueError("the B122 source-jet ledger drifted")
        if self.mismatch_two_witness.payload_digest != EXPECTED_SOURCE_WITNESS_DIGEST:
            raise ValueError("the B122 mismatch-two witness drifted")
        return self


class ParabolicKernelLedger(_FrozenCertificateModel):
    horizon: PositiveExactRational
    launch_gap_time: PositiveExactRational
    generated_gap_time: PositiveExactRational
    source_jet_witness_minimum_heat_rate: PositiveInteger
    source_jet_witness_output_frequency_strict_upper: PositiveInteger
    exponential_constant_strict_lower: PositiveExactRational
    pure_heat_derivative_kernel_strict_upper: PositiveExactRational
    confluent_formula_certified: Literal[True]
    inverse_maximum_rate_bound_certified: Literal[True]
    inverse_e_minimum_rate_bound_certified: Literal[True]

    @model_validator(mode="after")
    def reconstructs_kernel_boundary(self: Self) -> Self:
        if self.horizon != T4:
            raise ValueError("the B106 target horizon drifted")
        if self.launch_gap_time != 48_268_090 * self.horizon:
            raise ValueError("the launch phase-time scale drifted")
        if self.generated_gap_time != 2 * self.horizon:
            raise ValueError("the generated phase-time scale drifted")
        if self.source_jet_witness_minimum_heat_rate != 48_268_092:
            raise ValueError("the source-jet witness heat floor drifted")
        if self.source_jet_witness_output_frequency_strict_upper != 6_948:
            raise ValueError("the source-jet witness frequency ceiling drifted")
        if self.exponential_constant_strict_lower != Fraction(27, 10):
            raise ValueError("the rational lower bound for e drifted")
        expected_derivative_gain = Fraction(
            self.source_jet_witness_output_frequency_strict_upper,
            1,
        ) / (self.exponential_constant_strict_lower * self.source_jet_witness_minimum_heat_rate)
        if self.pure_heat_derivative_kernel_strict_upper != expected_derivative_gain:
            raise ValueError("the pure-heat derivative kernel bound drifted")
        if self.pure_heat_derivative_kernel_strict_upper >= Fraction(1_333, 25_000_000):
            raise ValueError("the pure-heat derivative kernel ceiling failed")
        return self


class NormalFormLedger(_FrozenCertificateModel):
    left_coefficient: Literal[1]
    quadratic_coefficient: Literal[1]
    first_cubic_coefficient: Literal[1]
    second_cubic_coefficient: Literal[1]
    solved_first_cubic_coefficient: Literal[-1]
    solved_second_cubic_coefficient: Literal[-1]
    cubic_terms_retained: Literal[True]
    interval_remainder_bound_proved: Literal[False]


class ResonanceBoundaryLedger(_FrozenCertificateModel):
    launch_digest: Sha256Digest
    launch: LaunchResonanceLedger
    gamma: GammaMismatchLedger
    source_jet: SourceJetLedger
    parabolic_kernel: ParabolicKernelLedger
    normal_form: NormalFormLedger

    @model_validator(mode="after")
    def cross_links_launch_source_and_kernel(self: Self) -> Self:
        witness = self.source_jet.mismatch_two_witness
        kernel = self.parabolic_kernel
        witness_input_rate = witness.left_rate + witness.right_rate
        if kernel.source_jet_witness_minimum_heat_rate != min(
            witness.output_rate,
            witness_input_rate,
        ):
            raise ValueError("the source witness and kernel heat floor differ")
        frequency_ceiling = kernel.source_jet_witness_output_frequency_strict_upper
        if not (frequency_ceiling - 1) ** 2 < witness.output_rate < frequency_ceiling**2:
            raise ValueError("the source witness frequency ceiling is not sharp")
        if kernel.generated_gap_time != abs(witness.mismatch) * kernel.horizon:
            raise ValueError("the source witness and generated phase scale differ")
        expected_launch_scale = (
            self.launch.planar.minimum_nonzero_absolute_mismatch * kernel.horizon
        )
        if kernel.launch_gap_time != expected_launch_scale:
            raise ValueError("the planar launch and kernel phase scale differ")
        return self


class B143ResonanceBoundaryCertificate(_FrozenCertificateModel):
    ledger: ResonanceBoundaryLedger
    mathematical_digest: Sha256Digest
    t4_existence_proved: Literal[False]
    b95_entry_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]

    @property
    def launch(self: Self) -> LaunchResonanceLedger:
        return self.ledger.launch

    @property
    def gamma(self: Self) -> GammaMismatchLedger:
        return self.ledger.gamma

    @property
    def source_jet(self: Self) -> SourceJetLedger:
        return self.ledger.source_jet

    @property
    def parabolic_kernel(self: Self) -> ParabolicKernelLedger:
        return self.ledger.parabolic_kernel

    @property
    def normal_form(self: Self) -> NormalFormLedger:
        return self.ledger.normal_form

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        if self.ledger.launch_digest != EXPECTED_LAUNCH_DIGEST:
            raise ValueError("the frozen B56 launch digest drifted")
        actual = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != actual:
            raise ValueError("the B143 mathematical digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B143 mathematical payload drifted")
        return self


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


def _add_modes(left: FourierMode, right: FourierMode) -> FourierMode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_squared(mode: FourierMode) -> FourierHeatRate:
    return mode[0] ** 2 + mode[1] ** 2 + mode[2] ** 2


def _mode_dot(left: FourierMode, right: FourierMode) -> HeatPhaseMismatch:
    return sum(
        left_value * right_value for left_value, right_value in zip(left, right, strict=True)
    )


def _mode_vector(mode: FourierMode) -> ExactGaussianFourierVector:
    return (
        (Fraction(mode[0]), ZERO),
        (Fraction(mode[1]), ZERO),
        (Fraction(mode[2]), ZERO),
    )


def _curl_coefficient(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    return _vector_scale(_vector_cross(_mode_vector(mode), value), IMAGINARY_UNIT)


def _project_mode(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    if mode == (0, 0, 0):
        return value
    longitudinal = _vector_dot(_mode_vector(mode), value)
    mode_squared = _mode_squared(mode)
    correction: ExactGaussianFourierVector = (
        _gaussian_scale(longitudinal, Fraction(mode[0], mode_squared)),
        _gaussian_scale(longitudinal, Fraction(mode[1], mode_squared)),
        _gaussian_scale(longitudinal, Fraction(mode[2], mode_squared)),
    )
    return _vector_subtract(value, correction)


def _field_add_mode(
    field: ExactGaussianFourierField,
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> None:
    combined = _vector_add(field.get(mode, ZERO_VECTOR), value)
    if combined == ZERO_VECTOR:
        field.pop(mode, None)
    else:
        field[mode] = combined


def _field_digest(field: ExactGaussianFourierField) -> Sha256Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for component in value:
            digest.update((_gaussian_text(component) + ";").encode())
    return digest.hexdigest()


def _field_is_hermitian(field: ExactGaussianFourierField) -> bool:
    for mode, value in field.items():
        negative = -mode[0], -mode[1], -mode[2]
        conjugate: ExactGaussianFourierVector = (
            (value[0][0], -value[0][1]),
            (value[1][0], -value[1][1]),
            (value[2][0], -value[2][1]),
        )
        if field.get(negative) != conjugate:
            return False
    return True


def _field_is_transverse(field: ExactGaussianFourierField) -> bool:
    return all(
        _vector_dot(_mode_vector(mode), value) == ZERO_GAUSSIAN for mode, value in field.items()
    )


def _build_interaction_row(
    left_mode: FourierMode,
    left_value: ExactGaussianFourierVector,
    right_mode: FourierMode,
    right_value: ExactGaussianFourierVector,
    include_reverse: bool,
) -> InteractionRow | None:
    output_mode = _add_modes(left_mode, right_mode)
    value = _vector_cross(left_value, _curl_coefficient(right_mode, right_value))
    if include_reverse:
        value = _vector_add(
            value,
            _vector_cross(right_value, _curl_coefficient(left_mode, left_value)),
        )
    coefficient = _project_mode(output_mode, value)
    if coefficient == ZERO_VECTOR:
        return None
    left_rate = _mode_squared(left_mode)
    right_rate = _mode_squared(right_mode)
    output_rate = _mode_squared(output_mode)
    return InteractionRow(
        left_mode=left_mode,
        right_mode=right_mode,
        output_mode=output_mode,
        left_rate=left_rate,
        right_rate=right_rate,
        output_rate=output_rate,
        mismatch=output_rate - left_rate - right_rate,
        coefficient=coefficient,
    )


def _quadratic_rows(field: ExactGaussianFourierField) -> InteractionRows:
    rows: list[InteractionRow] = []
    for left_mode, right_mode in combinations_with_replacement(sorted(field), 2):
        row = _build_interaction_row(
            left_mode,
            field[left_mode],
            right_mode,
            field[right_mode],
            left_mode != right_mode,
        )
        if row is not None:
            rows.append(row)
    return tuple(rows)


def _paired_rows(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
) -> InteractionRows:
    rows: list[InteractionRow] = []
    for left_mode in sorted(left):
        for right_mode in sorted(right):
            row = _build_interaction_row(
                left_mode,
                left[left_mode],
                right_mode,
                right[right_mode],
                True,
            )
            if row is not None:
                rows.append(row)
    return tuple(rows)


def _aggregate_rows(rows: InteractionRows) -> ExactGaussianFourierField:
    field: ExactGaussianFourierField = {}
    for row in rows:
        _field_add_mode(field, row.output_mode, row.coefficient)
    return field


def _linearized_nonlinear(
    field: ExactGaussianFourierField,
    direction: ExactGaussianFourierField,
) -> ExactGaussianFourierField:
    return _aggregate_rows(_paired_rows(field, direction))


def _laplacian(field: ExactGaussianFourierField) -> ExactGaussianFourierField:
    return {
        mode: _vector_scale(value, (Fraction(-_mode_squared(mode)), ZERO))
        for mode, value in field.items()
    }


def _field_add(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
) -> ExactGaussianFourierField:
    result = dict(left)
    for mode, value in right.items():
        _field_add_mode(result, mode, value)
    return result


def _gaussian_text(value: GaussianRationalCoefficient) -> str:
    real, imaginary = value
    return f"{real.numerator}/{real.denominator},{imaginary.numerator}/{imaginary.denominator}"


def _mode_text(mode: FourierMode) -> str:
    return f"{mode[0]},{mode[1]},{mode[2]}"


def _row_text(row: InteractionRow) -> str:
    vector = ";".join(_gaussian_text(component) for component in row.coefficient)
    return (
        f"{_mode_text(row.left_mode)}|{_mode_text(row.right_mode)}|"
        f"{_mode_text(row.output_mode)}|{row.left_rate}|{row.right_rate}|"
        f"{row.output_rate}|{row.mismatch}|{vector}\n"
    )


def _encode_rows(rows: InteractionRows) -> bytes:
    return "".join(_row_text(row) for row in rows).encode()


def _row_subset_ledger(rows: InteractionRows) -> InteractionSubsetLedger:
    payload = _encode_rows(rows)
    return InteractionSubsetLedger(
        nonzero_row_count=len(rows),
        payload_byte_count=len(payload),
        payload_digest=hashlib.sha256(payload).hexdigest(),
    )


def _quadratic_field_ledger(
    field: ExactGaussianFourierField,
    rows: InteractionRows,
) -> QuadraticFieldLedger:
    nonzero_mismatches = tuple(abs(row.mismatch) for row in rows if row.mismatch)
    minimum = min(nonzero_mismatches)
    payload = _encode_rows(rows)
    return QuadraticFieldLedger(
        support_count=len(field),
        nonzero_row_count=len(rows),
        resonant_row_count=sum(row.mismatch == 0 for row in rows),
        minimum_nonzero_absolute_mismatch=minimum,
        minimum_mismatch_row_count=sum(value == minimum for value in nonzero_mismatches),
        payload_byte_count=len(payload),
        payload_digest=hashlib.sha256(payload).hexdigest(),
    )


def _expected_planar_ledger() -> QuadraticFieldLedger:
    return QuadraticFieldLedger(
        support_count=40,
        nonzero_row_count=480,
        resonant_row_count=0,
        minimum_nonzero_absolute_mismatch=48_268_090,
        minimum_mismatch_row_count=12,
        payload_byte_count=75_198,
        payload_digest=EXPECTED_PLANAR_ROW_DIGEST,
    )


def _expected_full_ledger() -> QuadraticFieldLedger:
    return QuadraticFieldLedger(
        support_count=44,
        nonzero_row_count=640,
        resonant_row_count=160,
        minimum_nonzero_absolute_mismatch=48_268_090,
        minimum_mismatch_row_count=12,
        payload_byte_count=98_722,
        payload_digest=EXPECTED_FULL_ROW_DIGEST,
    )


def _interaction_witness(row: InteractionRow) -> InteractionWitness:
    payload = _encode_rows((row,))
    return InteractionWitness(
        left_mode=row.left_mode,
        right_mode=row.right_mode,
        output_mode=row.output_mode,
        left_rate=row.left_rate,
        right_rate=row.right_rate,
        output_rate=row.output_rate,
        mismatch=row.mismatch,
        coefficient=row.coefficient,
        payload_byte_count=len(payload),
        payload_digest=hashlib.sha256(payload).hexdigest(),
    )


def _structural_gamma_witness() -> InteractionWitness:
    left_mode: FourierMode = -46, 9, 1
    right_mode: FourierMode = 9, 46, 1
    left_value: ExactGaussianFourierVector = (
        (Fraction(-9), ZERO),
        (Fraction(-46), ZERO),
        ZERO_GAUSSIAN,
    )
    right_value: ExactGaussianFourierVector = (
        (Fraction(-46), ZERO),
        (Fraction(9), ZERO),
        ZERO_GAUSSIAN,
    )
    row = _build_interaction_row(
        left_mode,
        left_value,
        right_mode,
        right_value,
        True,
    )
    if row is None:
        raise ResonanceBoundaryError("the structural Gamma witness vanished")
    return _interaction_witness(row)


def _launch_ledger(
    planar: ExactGaussianFourierField,
    shear: ExactGaussianFourierField,
) -> LaunchResonanceLedger:
    full = _field_add(planar, shear)
    planar_rows = _quadratic_rows(planar)
    full_rows = _quadratic_rows(full)
    resonant_rows = tuple(row for row in full_rows if row.mismatch == 0)
    nonresonant_rows = tuple(row for row in full_rows if row.mismatch != 0)
    resonant_aggregate = _aggregate_rows(resonant_rows)
    linearized_shear = _linearized_nonlinear(planar, shear)
    resonances_are_cross = all(
        (row.left_mode in planar) != (row.right_mode in planar) for row in resonant_rows
    )
    if resonant_aggregate != linearized_shear:
        raise ResonanceBoundaryError("the launch resonances do not reconstruct DN(P0)S0")
    if not resonances_are_cross:
        raise ResonanceBoundaryError("a launch resonance is not planar-shear")
    if len({row.output_mode for row in resonant_rows}) != len(resonant_rows):
        raise ResonanceBoundaryError("two launch resonances share an output")
    planar_payload = _encode_rows(planar_rows)
    nonresonant_payload = _encode_rows(nonresonant_rows)
    if nonresonant_payload != planar_payload:
        raise ResonanceBoundaryError("the nonresonant launch rows differ from P0 rows")
    grade_digests = tuple(
        GradeDigest(
            grade=grade,
            digest=_field_digest(
                {mode: value for mode, value in resonant_aggregate.items() if mode[2] == grade}
            ),
        )
        for grade in B122_VERTICAL_GRADES
    )
    return LaunchResonanceLedger(
        planar=_quadratic_field_ledger(planar, planar_rows),
        full=_quadratic_field_ledger(full, full_rows),
        resonant=_row_subset_ledger(resonant_rows),
        nonresonant=_row_subset_ledger(nonresonant_rows),
        nonresonant_payload_equals_planar=True,
        resonances_are_exactly_planar_shear=True,
        resonant_outputs_are_unique=True,
        resonant_aggregate_support_count=len(resonant_aggregate),
        resonant_aggregate_digest=_field_digest(resonant_aggregate),
        grade_digests=(
            grade_digests[0],
            grade_digests[1],
            grade_digests[2],
            grade_digests[3],
        ),
    )


def _mismatch_counts(rows: InteractionRows) -> MismatchCounts:
    counts = Counter(row.mismatch for row in rows)
    return tuple(sorted(counts.items()))


def _absolute_mismatch_counts(rows: InteractionRows) -> AbsoluteMismatchCounts:
    counts = Counter(abs(row.mismatch) for row in rows)
    return tuple(sorted(counts.items()))


def _minimum_horizontal_rates(rows: InteractionRows) -> AbsoluteMismatchCounts:
    mismatch_classes = sorted({abs(row.mismatch) for row in rows})
    return tuple(
        (
            mismatch,
            min(
                row.right_mode[0] ** 2 + row.right_mode[1] ** 2
                for row in rows
                if abs(row.mismatch) == mismatch
            ),
        )
        for mismatch in mismatch_classes
    )


def _source_jet_ledger(
    planar: ExactGaussianFourierField,
    shear: ExactGaussianFourierField,
) -> SourceJetLedger:
    generated = _linearized_nonlinear(planar, shear)
    b_time_derivative = _field_add(_laplacian(shear), generated)
    shear_laplacian_interaction = _linearized_nonlinear(shear, _laplacian(shear))
    if shear_laplacian_interaction:
        raise ResonanceBoundaryError("DN(S0)Delta S0 did not vanish")
    rows = _paired_rows(shear, generated)
    aggregate = _aggregate_rows(rows)
    independently_evaluated = _linearized_nonlinear(shear, generated)
    if aggregate != independently_evaluated:
        raise ResonanceBoundaryError("the source-jet rows do not aggregate exactly")
    witness_rows = tuple(
        row for row in rows if row.left_mode == (0, 0, -1) and row.right_mode == (-6_929, -507, -1)
    )
    if len(witness_rows) != 1:
        raise ResonanceBoundaryError("the source-jet mismatch-two witness is not unique")
    payload = _encode_rows(rows)
    return SourceJetLedger(
        shear_support_count=len(shear),
        generated_linearization_support_count=len(generated),
        b_time_derivative_support_count=len(b_time_derivative),
        nonzero_row_count=len(rows),
        payload_byte_count=len(payload),
        payload_digest=hashlib.sha256(payload).hexdigest(),
        signed_mismatch_counts=_mismatch_counts(rows),
        absolute_mismatch_counts=_absolute_mismatch_counts(rows),
        minimum_horizontal_rate_by_absolute_mismatch=_minimum_horizontal_rates(rows),
        aggregate_support_count=len(aggregate),
        aggregate_digest=_field_digest(aggregate),
        aggregate_equals_dn_s0_dn_p0_s0=True,
        launch_gap_survives=False,
        mismatch_two_witness=_interaction_witness(witness_rows[0]),
    )


def _gamma_ledger() -> GammaMismatchLedger:
    return GammaMismatchLedger(
        horizontal_basis=HORIZONTAL_BASIS,
        horizontal_basis_norm_square=2_197,
        horizontal_basis_dot_product=0,
        b122_vertical_grades=B122_VERTICAL_GRADES,
        minimum_nonzero_absolute_mismatch=2,
        b122_grade_pairs_are_nonresonant=True,
        minimum_is_sharp=True,
        witness=_structural_gamma_witness(),
    )


def _kernel_ledger() -> ParabolicKernelLedger:
    return ParabolicKernelLedger(
        horizon=T4,
        launch_gap_time=48_268_090 * T4,
        generated_gap_time=2 * T4,
        source_jet_witness_minimum_heat_rate=48_268_092,
        source_jet_witness_output_frequency_strict_upper=6_948,
        exponential_constant_strict_lower=Fraction(27, 10),
        pure_heat_derivative_kernel_strict_upper=Fraction(1_930, 36_201_069),
        confluent_formula_certified=True,
        inverse_maximum_rate_bound_certified=True,
        inverse_e_minimum_rate_bound_certified=True,
    )


def _normal_form_ledger() -> NormalFormLedger:
    return NormalFormLedger(
        left_coefficient=1,
        quadratic_coefficient=1,
        first_cubic_coefficient=1,
        second_cubic_coefficient=1,
        solved_first_cubic_coefficient=-1,
        solved_second_cubic_coefficient=-1,
        cubic_terms_retained=True,
        interval_remainder_bound_proved=False,
    )


def _build_ledger(launch: ExactGaussianFourierField) -> ResonanceBoundaryLedger:
    if len(launch) != 44 or (0, 0, 0) in launch:
        raise ResonanceBoundaryError("the B56 launch support is invalid")
    if _field_digest(launch) != EXPECTED_LAUNCH_DIGEST:
        raise ResonanceBoundaryError("the B56 launch digest drifted")
    if not _field_is_hermitian(launch) or not _field_is_transverse(launch):
        raise ResonanceBoundaryError("the B56 launch structure is invalid")
    planar = {mode: value for mode, value in launch.items() if mode[2] == 0}
    shear = {mode: value for mode, value in launch.items() if mode[2] != 0}
    return ResonanceBoundaryLedger(
        launch_digest=_field_digest(launch),
        launch=_launch_ledger(planar, shear),
        gamma=_gamma_ledger(),
        source_jet=_source_jet_ledger(planar, shear),
        parabolic_kernel=_kernel_ledger(),
        normal_form=_normal_form_ledger(),
    )


def build_b143_resonance_boundary_certificate(
    launch: ExactGaussianFourierField,
) -> B143ResonanceBoundaryCertificate:
    ledger = _build_ledger(launch)
    return B143ResonanceBoundaryCertificate(
        ledger=ledger,
        mathematical_digest=hashlib.sha256(ledger.model_dump_json().encode()).hexdigest(),
        t4_existence_proved=False,
        b95_entry_proved=False,
        global_regularity_proved=False,
        clay_solution_proved=False,
    )
