from __future__ import annotations

import hashlib
import math
import multiprocessing as mp
import os
import sys
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b62_hilbert_flux_two_cutoff_window as b62
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b66_affine_flux_two_cutoff_window as b66
import test_b69_mixed_hilbert_tail_two_cutoff_window as b69
import test_b70_sharp_tail_two_cutoff_window as b70
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as low_projection
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type ExactField = exact.ExactField
type ExactVector = exact.ExactVector
type Mode = exact.Mode
type FieldItems = tuple[tuple[Mode, ExactVector], ...]
type InputFields = tuple[ExactField, ExactField, ExactField]
type SelfPairs = tuple[tuple[int, int], ...]
type ContractionData = tuple[FieldItems, FieldItems, FieldItems, SelfPairs]
type WorkerRange = tuple[int, int, int]
type WorkerResult = tuple[int, ExactField, ExactField, ExactVector, ExactVector]
type ChartName = Literal["high", "low"]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type GateMargins = tuple[
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
]

sys.set_int_max_str_digits(0)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B70_PROOF_PATH = REPOSITORY_ROOT / "proofs/b70-sharp-tail-two-cutoff-window.md"
SOURCE_B70_TEST_PATH = REPOSITORY_ROOT / "tests/test_b70_sharp_tail_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b71-quadratic-flux-two-cutoff-window.md"
SOURCE_B70_PROOF_DIGEST: Digest = "20f4ba2f5dfa8cdd111251b04e7a4f30c65881ad5f7ea6c7bdb91b97a4b774bf"
SOURCE_B70_TEST_DIGEST: Digest = "16f26be68445ddb63250e505fe38875503bc94c1d06a3c3af9176f7f0378f9f5"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
CUTOFFS: tuple[PositiveInteger, PositiveInteger] = (17_576, 8_788)
EXPECTED_FIELD_SUPPORTS = (44, 658, 7_478)
EXPECTED_FIELD_DIGESTS: tuple[Digest, Digest, Digest] = (
    "2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608",
    "d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df",
    "1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555",
)
EXPECTED_MIXED_PAIR_COUNT = 329_032
EXPECTED_SELF_PAIR_COUNT = 216_811
EXPECTED_REPRESENTATIVE_COUNT = 39_855
EXPECTED_DIRECTION_COUNT = 4 * EXPECTED_REPRESENTATIVE_COUNT
EXPECTED_GRADIENT_SUPPORTS = (56_926, 41_726)
EXPECTED_GRADIENT_DIGESTS: tuple[Digest, Digest] = (
    "eb6272a01330db640ae597764ec2082305199e96a3ea284fd5c3194a92faca95",
    "528aa732ba5a63d969a0ffa41794fe044fda8e70cae03624bc336ab666037fa4",
)
EXPECTED_K2_SQUARED_DIGESTS: tuple[Digest, Digest] = (
    "f4cc2848be3386756c34dc1bd955e2d7bf161d0ab0a52837b88df98a27ed5908",
    "4524c6ead0653c48a9501095aa9d181a0ec9a284a870fefacda521a469dedc23",
)
EXPECTED_K2_NUMERATOR_DIGESTS: tuple[Digest, Digest] = (
    "6bd9e0517f97a73b93d94701805ea2d21ff2850f829fbb052680e262d7139f42",
    "442878a1acc8c746f91de675c1a8db8ea93fdef75bcb9579d5e50a618b3bb405",
)
EXPECTED_K2_DENOMINATOR_DIGESTS: tuple[Digest, Digest] = (
    "f8961dc83e589244b5107a7e931c2400b7c12912cc90b301d810eb7115ab0bd8",
    "4dd54dcf9e242f5311fe47a7cc845d39236ae872d9619ca306e8379a4ca2549b",
)
EXPECTED_K2_BITS = ((350_739, 350_669), (282_018, 281_945))
K_F2_UPPERS: tuple[PositiveInteger, PositiveInteger] = (35_901_329_212, 99_004_916_149)
EXPECTED_EQUALITY_SHELL_COUNTS = (4, 6)
PRIMARY_TASK_COUNT = 128
REPLAY_TASK_COUNT = 191
WORKER_COUNT = min(16, os.cpu_count() or 1)
SMALL_WITNESS_CUTOFF: Literal[2] = 2
EXPECTED_WITNESS_SUPPORT = 24
EXPECTED_WITNESS_DIGEST: Digest = "1ca94c4494d3047b6a6aa1ca73b536ff6d9485b450e5f6b227540c58c1cb80d6"
EXPECTED_WITNESS_ACTION_DIGEST: Digest = (
    "b05ded2680bcd3683193def628e586a3309d0025328df5697f6072e4ecfa11d2"
)
EXPECTED_SAMPLE_MODES: tuple[Mode, ...] = (
    (0, 0, 1),
    (0, 0, 2),
    (23_741, 7_343, 0),
    (105_456, 13_182, 2),
    (0, 17_576, 0),
    (0, 8_788, 0),
)
EXPECTED_SAMPLE_ACTION_DIGEST: Digest = (
    "6babb1c0404b1ce8606d2eae3f57cec5446f45e1d2dda2957961f17851d840d9"
)
EXPECTED_OUTSIDE_MODE: Mode = (1, 2, 4)
GRID_STEP: PositiveRational = Fraction(1, 10**21)
ENDPOINT_HORIZON: PositiveRational = Fraction(11_230_100_968_053_876, 10**21)
FIRST_REJECTED_HORIZON: PositiveRational = ENDPOINT_HORIZON + GRID_STEP
EXTENSION_SLABS: tuple[Interval, ...] = ((b70.COMMON_WINDOW[1], ENDPOINT_HORIZON),)
EXTENSION_WINDOW: Interval = (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1])
COMMON_WINDOW: Interval = (b70.COMMON_WINDOW[0], ENDPOINT_HORIZON)
ENDPOINT_DOMAIN: Interval = (ENDPOINT_HORIZON, ENDPOINT_HORIZON)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "9357d57b8f3f4c7593399b72404e364ba47e3ffd260dd919ecfa7d7721f3916c"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "f22c61a44c301bc4d4f0ad8ddab5085ed802a02417b607b181e0d09b88c1d18b"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "c38dc73ae31a38bc1714788c401e2e862fdb6d8bca487a51cc02dd9cef030885"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "2046befa9618bb8c3ca27bb8ca121455c7b6a9727c04af4455989b5dc895b7f6"
)
EXPECTED_ENDPOINT_RADIUS_DIGEST: Digest = (
    "7f0b1345dd63c1c2af0f6914b48d507b0a02665624fd19caee61b869462ba3d5"
)
EXPECTED_REJECTED_CAP_POLYNOMIAL_DIGEST: Digest = (
    "a95c6d3d397b656bf5e4152fb186db7c4204f1fb486022d0cda3f8af0aec22c4"
)
NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the adjacent radius-cap failure is not an opposite-sign diagnostic theorem",
    "no continuum-optimal endpoint or result beyond the frozen grid is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)

_WORKER_DATA: ContractionData | None = None


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b70_proof_digest: Digest
    b70_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B70 source bytes changed")
        return self


class QuadraticFluxGradientLedger(_StrictModel):
    source_name: ChartName
    cutoff: PositiveInteger
    c0_support: PositiveInteger
    c1_support: PositiveInteger
    c2_support: PositiveInteger
    c0_digest: Digest
    c1_digest: Digest
    c2_digest: Digest
    mixed_pair_count: PositiveInteger
    self_unordered_pair_count: PositiveInteger
    representative_count: PositiveInteger
    direction_count: PositiveInteger
    primary_task_count: PositiveInteger
    replay_task_count: PositiveInteger
    gradient_support: PositiveInteger
    gradient_digest: Digest
    equality_shell_count: NonnegativeInteger
    k_f2_squared: PositiveRational
    k_f2_squared_digest: Digest
    numerator_digest: Digest
    denominator_digest: Digest
    numerator_bits: PositiveInteger
    denominator_bits: PositiveInteger
    k_f2_upper: PositiveInteger
    zero_mode_cancelled: bool
    hermitian: bool
    divergence_free: bool
    support_inside_complete_envelope: bool
    primary_partition_complete: bool
    replay_partition_complete: bool
    replay_exact: bool
    equality_projection_included: bool
    exterior_projection_excluded: bool

    @model_validator(mode="after")
    def reconstructs_exact_quadratic_flux_covector(self) -> Self:
        if self != _gradient_values(self.source_name):
            raise ValueError("the exact quadratic cutoff-flux covector changed")
        return self


class WitnessLedger(_StrictModel):
    cutoff: Literal[2]
    support: PositiveInteger
    field_digest: Digest
    action_digest: Digest
    direction_count: PositiveInteger
    polynomial_stock_pairing_equal: bool
    half_self_factor_required: bool
    equality_projection_included: bool
    exterior_projection_excluded: bool
    zero_mode_cancelled: bool

    @model_validator(mode="after")
    def reconstructs_t_squared_witness(self) -> Self:
        if self != _witness_values():
            raise ValueError("the exact t-squared cutoff-flux witness changed")
        return self


class ActionValidationLedger(_StrictModel):
    sample_modes: tuple[Mode, ...]
    sample_direction_count: PositiveInteger
    sample_action_digest: Digest
    stock_pairing_equal: bool
    outside_mode: Mode
    outside_direction_count: PositiveInteger
    outside_actions_zero: bool

    @model_validator(mode="after")
    def reconstructs_stock_action_samples(self) -> Self:
        if self != _action_validation_values():
            raise ValueError("the exact stock-action samples changed")
        return self


class QuadraticFluxTransferLedger(_StrictModel):
    source_name: ChartName
    cutoff: PositiveInteger
    horizon: PositiveRational
    a0: PositiveRational
    z1: PositiveRational
    z2: PositiveRational
    z_ge3: PositiveRational
    z: PositiveRational
    radius: PositiveRational
    old_remainder: PositiveRational
    revised_remainder: PositiveRational
    removed_lattice_one_tail: PositiveRational
    inserted_quadratic_transfer: PositiveRational
    old_flux_transfer: PositiveRational
    total_flux_transfer: PositiveRational
    improvement: PositiveRational
    exact_old_new_identity: bool

    @model_validator(mode="after")
    def reconstructs_quadratic_flux_transfer(self) -> Self:
        if self != _flux_transfer(self.source_name, self.horizon):
            raise ValueError("the exact quadratic cutoff-flux transfer changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    radius_digest: Digest
    transfer: QuadraticFluxTransferLedger
    primitives: PrimitiveIntervals
    margins: GateMargins
    sign_h_gamma_lower: PositiveRational
    margin_digest: Digest
    corner_digest: Digest
    all_32_corners_positive: bool
    all_required_gates_positive: bool

    @model_validator(mode="after")
    def reconstructs_accepted_slab(self) -> Self:
        if self != _slab_values(self.source_name, self.domain):
            raise ValueError("the exact B71 slab changed")
        return self


class ScheduleLedger(_StrictModel):
    slabs: tuple[SlabLedger, ...]
    margin_digest: Digest
    corner_digest: Digest

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the exact B71 schedule changed")
        return self


class BoundaryLedger(_StrictModel):
    endpoint: tuple[SlabLedger, SlabLedger]
    endpoint_radius_digest: Digest
    first_rejected_horizon: PositiveRational
    radius_cap: PositiveRational
    integrated_mixing_below_one: bool
    vertex_polynomial_negative: bool
    cap_polynomial: PositiveRational
    cap_polynomial_digest: Digest
    failure_kind: Literal["positive_dissipation_radius_cap"]
    diagnostics_evaluated_at_rejected_point: Literal[False]
    grid_maximal_only: Literal[True]
    continuum_optimal_claimed: Literal[False]
    opposite_sign_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_grid_boundary(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the exact B71 radius-cap boundary changed")
        return self


class QuadraticFluxTwoCutoffCertificate(_StrictModel):
    source_locks: SourceLocks
    gradients: tuple[QuadraticFluxGradientLedger, QuadraticFluxGradientLedger]
    witness: WitnessLedger
    actions: ActionValidationLedger
    comparison_transfers: tuple[QuadraticFluxTransferLedger, QuadraticFluxTransferLedger]
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_quadratic_flux_window(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B71 theorem certificate changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _integer_digest(value: int) -> Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


def _fractions_digest(values: tuple[Rational, ...]) -> Digest:
    digest = hashlib.sha256()
    for value in values:
        digest.update(f"{value.numerator}/{value.denominator};".encode())
    return digest.hexdigest()


@cache
def _source_lock_values() -> SourceLocks:
    proof_digest = _sha256(SOURCE_B70_PROOF_PATH)
    test_digest = _sha256(SOURCE_B70_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B70_PROOF_DIGEST, SOURCE_B70_TEST_DIGEST):
        raise ValueError("the sealed B70 source bytes changed")
    return SourceLocks.model_construct(
        b70_proof_digest=proof_digest,
        b70_test_digest=test_digest,
    )


@cache
def _input_fields() -> InputFields:
    fields = tail_generator._low_order_coefficients()
    supports = tuple(len(field) for field in fields[:3])
    digests = tuple(tail_generator._field_digest(field) for field in fields[:3])
    source = diagnostics._tail_certificate()
    if (
        supports != EXPECTED_FIELD_SUPPORTS
        or digests != EXPECTED_FIELD_DIGESTS
        or source.field_digests[:3] != EXPECTED_FIELD_DIGESTS
    ):
        raise ValueError("the sealed c0/c1/c2 prefix changed")
    return cast(InputFields, fields[:3])


def _contraction_data(fields: InputFields, *, checked: bool) -> ContractionData:
    c0, c1, c2 = fields
    c0_items = tuple(sorted(c0.items()))
    c1_items = tuple(sorted(c1.items()))
    c2_items = tuple(sorted(c2.items()))
    self_pairs = tuple(
        (left, right) for left in range(len(c1_items)) for right in range(left, len(c1_items))
    )
    if checked and (
        len(c0_items) * len(c2_items) != EXPECTED_MIXED_PAIR_COUNT
        or len(self_pairs) != EXPECTED_SELF_PAIR_COUNT
    ):
        raise ValueError("the complete quadratic interaction count changed")
    return c0_items, c1_items, c2_items, self_pairs


def _scale_vector(value: ExactVector, factor: Rational | int) -> ExactVector:
    return exact._vector_scale(value, (Fraction(factor), Fraction()))


def _cutoff_mask(mode: Mode, cutoff: PositiveInteger) -> int:
    return int(exact._mode_squared(mode) <= cutoff**2)


def _curl_value(mode: Mode, value: ExactVector) -> ExactVector:
    return exact._vector_scale(
        exact._vector_cross(exact._mode_vector(mode), value),
        exact.IMAGINARY_UNIT,
    )


def _closed_mask_pair(
    left: tuple[Mode, ExactVector],
    right: tuple[Mode, ExactVector],
    cutoff: PositiveInteger,
) -> tuple[Mode, ExactVector]:
    left_mode, left_value = left
    right_mode, right_value = right
    output_mode = exact._add_modes(left_mode, right_mode)
    left_mask = _cutoff_mask(left_mode, cutoff)
    right_mask = _cutoff_mask(right_mode, cutoff)
    output_mask = _cutoff_mask(output_mode, cutoff)
    first = _scale_vector(
        exact._vector_cross(right_value, _curl_value(left_mode, left_value)),
        output_mask - right_mask,
    )
    second = _scale_vector(
        exact._vector_cross(left_value, _curl_value(right_mode, right_value)),
        output_mask - left_mask,
    )
    third = _scale_vector(
        _curl_value(output_mode, exact._vector_cross(left_value, right_value)),
        left_mask - right_mask,
    )
    return output_mode, exact._vector_add(exact._vector_add(first, second), third)


def _self_pair(
    left: tuple[Mode, ExactVector],
    right: tuple[Mode, ExactVector],
    cutoff: PositiveInteger,
    *,
    diagonal: bool,
) -> tuple[Mode, ExactVector]:
    mode, forward = _closed_mask_pair(left, right, cutoff)
    if diagonal:
        return mode, _scale_vector(forward, Fraction(1, 2))
    reverse_mode, reverse = _closed_mask_pair(right, left, cutoff)
    if reverse_mode != mode:
        raise ValueError("the symmetric self interaction changed its output mode")
    return mode, _scale_vector(exact._vector_add(forward, reverse), Fraction(1, 2))


def _include_mode(mode: Mode) -> bool:
    return mode == exact.ZERO_MODE or exact._is_representative(mode)


def _contract_range(data: ContractionData, indexed_range: WorkerRange) -> WorkerResult:
    c0_items, c1_items, c2_items, self_pairs = data
    task_index, start, stop = indexed_range
    mixed_count = len(c0_items) * len(c2_items)
    partials: tuple[ExactField, ExactField] = ({}, {})
    for flat_index in range(start, stop):
        if flat_index < mixed_count:
            left_index, right_index = divmod(flat_index, len(c2_items))
            left = c0_items[left_index]
            right = c2_items[right_index]
            output_mode = exact._add_modes(left[0], right[0])
            if not _include_mode(output_mode):
                continue
            contributions = tuple(_closed_mask_pair(left, right, cutoff)[1] for cutoff in CUTOFFS)
        else:
            left_index, right_index = self_pairs[flat_index - mixed_count]
            left = c1_items[left_index]
            right = c1_items[right_index]
            output_mode = exact._add_modes(left[0], right[0])
            if not _include_mode(output_mode):
                continue
            contributions = tuple(
                _self_pair(
                    left,
                    right,
                    cutoff,
                    diagonal=left_index == right_index,
                )[1]
                for cutoff in CUTOFFS
            )
        for partial, contribution in zip(partials, contributions, strict=True):
            exact._field_add_mode(partial, output_mode, contribution)
    zero_values = tuple(partial.pop(exact.ZERO_MODE, exact.ZERO_VECTOR) for partial in partials)
    projected = tuple(
        {
            mode: transverse
            for mode, value in partial.items()
            if (transverse := exact._project_mode(mode, value)) != exact.ZERO_VECTOR
        }
        for partial in partials
    )
    return task_index, projected[0], projected[1], zero_values[0], zero_values[1]


def _initialize_worker(data: ContractionData) -> None:
    global _WORKER_DATA
    _WORKER_DATA = data


def _worker(indexed_range: WorkerRange) -> WorkerResult:
    if _WORKER_DATA is None:
        raise RuntimeError("worker contraction data was not initialized")
    return _contract_range(_WORKER_DATA, indexed_range)


def _ranges(length: PositiveInteger, task_count: PositiveInteger) -> tuple[WorkerRange, ...]:
    chunk = (length + task_count - 1) // task_count
    return tuple(
        (index, start, min(start + chunk, length))
        for index, start in enumerate(range(0, length, chunk))
    )


def _partition_complete(ranges: tuple[WorkerRange, ...], length: PositiveInteger) -> bool:
    return bool(
        ranges
        and ranges[0][1] == 0
        and ranges[-1][2] == length
        and all(left[2] == right[1] for left, right in pairwise(ranges))
    )


def _merge_partial(target: ExactField, partial: ExactField) -> None:
    for mode, value in partial.items():
        exact._field_add_mode(target, mode, value)


def _full_hermitian(representatives: ExactField) -> ExactField:
    full: ExactField = {}
    for mode, value in representatives.items():
        if not exact._is_representative(mode):
            raise ValueError("a partial covector escaped the representative half-space")
        exact._set_hermitian_mode(full, mode, value)
    return full


def _build_covectors(
    data: ContractionData,
    task_count: PositiveInteger,
    *,
    parallel: bool,
) -> tuple[tuple[ExactField, ExactField], tuple[ExactVector, ExactVector], bool]:
    c0_items, _, c2_items, self_pairs = data
    length = len(c0_items) * len(c2_items) + len(self_pairs)
    ranges = _ranges(length, task_count)
    representatives: tuple[ExactField, ExactField] = ({}, {})
    zero_values: tuple[ExactVector, ExactVector] = (exact.ZERO_VECTOR, exact.ZERO_VECTOR)
    if parallel:
        context = mp.get_context("fork")
        with context.Pool(
            processes=WORKER_COUNT,
            initializer=_initialize_worker,
            initargs=(data,),
        ) as pool:
            results = pool.imap(_worker, ranges, chunksize=1)
            for _, high, low, high_zero, low_zero in results:
                for target, partial in zip(representatives, (high, low), strict=True):
                    _merge_partial(target, partial)
                zero_values = (
                    exact._vector_add(zero_values[0], high_zero),
                    exact._vector_add(zero_values[1], low_zero),
                )
    else:
        for indexed_range in ranges:
            _, high, low, high_zero, low_zero = _contract_range(data, indexed_range)
            for target, partial in zip(representatives, (high, low), strict=True):
                _merge_partial(target, partial)
            zero_values = (
                exact._vector_add(zero_values[0], high_zero),
                exact._vector_add(zero_values[1], low_zero),
            )
    return (
        (_full_hermitian(representatives[0]), _full_hermitian(representatives[1])),
        zero_values,
        _partition_complete(ranges, length),
    )


def _support_envelope(fields: InputFields) -> set[Mode]:
    c0, c1, c2 = fields
    mixed = {exact._add_modes(left, right) for left in c0 for right in c2}
    self_sum = {exact._add_modes(left, right) for left in c1 for right in c1}
    if not self_sum <= mixed:
        raise ValueError("the c1+c1 support escaped c0+c2")
    envelope = mixed - {exact.ZERO_MODE}
    if sum(exact._is_representative(mode) for mode in envelope) != EXPECTED_REPRESENTATIVE_COUNT:
        raise ValueError("the complete quadratic interaction envelope changed")
    return envelope


def _field_checks(gradient: ExactField, envelope: set[Mode]) -> tuple[bool, bool, bool]:
    hermitian = all(
        gradient.get(exact._negate_mode(mode)) == exact._vector_conjugate(value)
        for mode, value in gradient.items()
    )
    divergence_free = all(
        exact._vector_dot(exact._mode_vector(mode), value) == exact.ZERO_GAUSSIAN
        for mode, value in gradient.items()
    )
    return hermitian, divergence_free, set(gradient) <= envelope


def _weighted_gradient(gradient: ExactField) -> ExactField:
    dilation = tail_generator.COMMON_DILATION
    return {
        mode: exact._vector_scale(
            value,
            (Fraction(dilation**2, dilation**2 + exact._mode_squared(mode)), Fraction()),
        )
        for mode, value in gradient.items()
    }


def _strict_ceiling(square: PositiveRational) -> PositiveInteger:
    upper = math.isqrt(square.numerator // square.denominator) + 1
    if not (Fraction((upper - 1) ** 2) < square < Fraction(upper**2)):
        raise ValueError("the quadratic cutoff-flux Hilbert ceiling is not strict")
    return upper


@cache
def _raw_gradient_values() -> tuple[QuadraticFluxGradientLedger, QuadraticFluxGradientLedger]:
    _source_lock_values()
    fields = _input_fields()
    data = _contraction_data(fields, checked=True)
    envelope = _support_envelope(fields)
    primary, primary_zero, primary_complete = _build_covectors(
        data, PRIMARY_TASK_COUNT, parallel=True
    )
    replay, replay_zero, replay_complete = _build_covectors(data, REPLAY_TASK_COUNT, parallel=True)
    ledgers: list[QuadraticFluxGradientLedger] = []
    for index, name in enumerate(CHART_NAMES):
        gradient = primary[index]
        weighted = _weighted_gradient(gradient)
        square = jet._l2_inner(weighted, weighted)
        hermitian, divergence_free, support_inside = _field_checks(gradient, envelope)
        equality = exact._direction_field(
            (CUTOFFS[index], 0, 0),
            exact._integer_transverse_basis((CUTOFFS[index], 0, 0))[0],
            exact.ONE_GAUSSIAN,
        )
        exterior = exact._direction_field(
            (CUTOFFS[index], 1, 0),
            exact._integer_transverse_basis((CUTOFFS[index], 1, 0))[0],
            exact.ONE_GAUSSIAN,
        )
        ledgers.append(
            QuadraticFluxGradientLedger.model_construct(
                source_name=name,
                cutoff=CUTOFFS[index],
                c0_support=len(fields[0]),
                c1_support=len(fields[1]),
                c2_support=len(fields[2]),
                c0_digest=EXPECTED_FIELD_DIGESTS[0],
                c1_digest=EXPECTED_FIELD_DIGESTS[1],
                c2_digest=EXPECTED_FIELD_DIGESTS[2],
                mixed_pair_count=EXPECTED_MIXED_PAIR_COUNT,
                self_unordered_pair_count=EXPECTED_SELF_PAIR_COUNT,
                representative_count=EXPECTED_REPRESENTATIVE_COUNT,
                direction_count=EXPECTED_DIRECTION_COUNT,
                primary_task_count=PRIMARY_TASK_COUNT,
                replay_task_count=REPLAY_TASK_COUNT,
                gradient_support=len(gradient),
                gradient_digest=tail_generator._field_digest(gradient),
                equality_shell_count=sum(
                    exact._mode_squared(mode) == CUTOFFS[index] ** 2 for mode in gradient
                ),
                k_f2_squared=square,
                k_f2_squared_digest=_fraction_digest(square),
                numerator_digest=_integer_digest(square.numerator),
                denominator_digest=_integer_digest(square.denominator),
                numerator_bits=square.numerator.bit_length(),
                denominator_bits=square.denominator.bit_length(),
                k_f2_upper=_strict_ceiling(square),
                zero_mode_cancelled=primary_zero[index] == exact.ZERO_VECTOR,
                hermitian=hermitian,
                divergence_free=divergence_free,
                support_inside_complete_envelope=support_inside,
                primary_partition_complete=primary_complete,
                replay_partition_complete=replay_complete,
                replay_exact=(
                    replay_zero[index] == exact.ZERO_VECTOR and replay[index] == gradient
                ),
                equality_projection_included=(
                    low_projection._sharp_low(moving._add(equality, exterior), CUTOFFS[index])
                    == equality
                ),
                exterior_projection_excluded=(
                    low_projection._sharp_low(exterior, CUTOFFS[index]) == {}
                ),
            )
        )
    return cast(tuple[QuadraticFluxGradientLedger, QuadraticFluxGradientLedger], tuple(ledgers))


@cache
def _gradient_values(name: ChartName) -> QuadraticFluxGradientLedger:
    index = CHART_NAMES.index(name)
    ledger = _raw_gradient_values()[index]
    fingerprint = (
        ledger.gradient_support,
        ledger.gradient_digest,
        ledger.k_f2_squared_digest,
        ledger.numerator_digest,
        ledger.denominator_digest,
        ledger.numerator_bits,
        ledger.denominator_bits,
        ledger.k_f2_upper,
        ledger.equality_shell_count,
    )
    expected = (
        EXPECTED_GRADIENT_SUPPORTS[index],
        EXPECTED_GRADIENT_DIGESTS[index],
        EXPECTED_K2_SQUARED_DIGESTS[index],
        EXPECTED_K2_NUMERATOR_DIGESTS[index],
        EXPECTED_K2_DENOMINATOR_DIGESTS[index],
        *EXPECTED_K2_BITS[index],
        K_F2_UPPERS[index],
        EXPECTED_EQUALITY_SHELL_COUNTS[index],
    )
    checks = (
        ledger.zero_mode_cancelled,
        ledger.hermitian,
        ledger.divergence_free,
        ledger.support_inside_complete_envelope,
        ledger.primary_partition_complete,
        ledger.replay_partition_complete,
        ledger.replay_exact,
        ledger.equality_projection_included,
        ledger.exterior_projection_excluded,
    )
    if fingerprint != expected or not all(checks):
        raise ValueError(f"the frozen exact quadratic flux constants changed: {fingerprint!r}")
    return ledger


def _witness_field(specification: tuple[tuple[Mode, int, exact.Gaussian], ...]) -> ExactField:
    return moving._add(
        *(
            exact._direction_field(
                mode,
                exact._integer_transverse_basis(mode)[basis_index],
                phase,
            )
            for mode, basis_index, phase in specification
        )
    )


def _support_envelope_unchecked(fields: InputFields) -> set[Mode]:
    c0, c1, c2 = fields
    return (
        {exact._add_modes(left, right) for left in c0 for right in c2}
        | {exact._add_modes(left, right) for left in c1 for right in c1}
    ) - {exact.ZERO_MODE}


def _t_squared_coefficient(
    c0: ExactField,
    c1: ExactField,
    c2: ExactField,
    direction: ExactField,
    cutoff: PositiveInteger,
) -> Rational:
    values: dict[int, Rational] = {}
    for parameter in (-2, -1, 0, 1, 2):
        center = moving._add(
            c0,
            tail_generator._scale(c1, Fraction(parameter)),
            tail_generator._scale(c2, Fraction(parameter**2)),
        )
        values[parameter] = b62._flux_derivative(center, direction, cutoff)
    second_one = values[1] + values[-1] - 2 * values[0]
    second_two = values[2] + values[-2] - 2 * values[0]
    return (16 * second_one - second_two) / 24


@cache
def _raw_witness_values() -> WitnessLedger:
    c0 = _witness_field(
        (
            ((2, 0, 0), 0, exact.ONE_GAUSSIAN),
            ((0, 1, 1), 1, exact.IMAGINARY_UNIT),
            ((0, 0, 3), 0, exact.ONE_GAUSSIAN),
        )
    )
    c1 = _witness_field(
        (
            ((0, 2, 0), 1, exact.IMAGINARY_UNIT),
            ((1, 0, 1), 0, exact.ONE_GAUSSIAN),
            ((3, 0, 0), 1, exact.IMAGINARY_UNIT),
        )
    )
    c2 = _witness_field(
        (
            ((1, 1, 0), 0, exact.IMAGINARY_UNIT),
            ((0, 0, 2), 1, exact.ONE_GAUSSIAN),
            ((3, 1, 0), 0, exact.IMAGINARY_UNIT),
        )
    )
    mixed, mixed_zero = b66._direct_witness_covector(c0, c2, SMALL_WITNESS_CUTOFF)
    self_covector, self_zero = b66._direct_witness_covector(c1, c1, SMALL_WITNESS_CUTOFF)
    candidate = moving._add(mixed, tail_generator._scale(self_covector, Fraction(1, 2)))
    envelope = _support_envelope_unchecked((c0, c1, c2))
    modes = tuple(sorted(mode for mode in envelope if exact._is_representative(mode)))
    directions = moving._directions(modes)
    digest = hashlib.sha256()
    equal = True
    for direction in directions:
        polynomial = _t_squared_coefficient(c0, c1, c2, direction, SMALL_WITNESS_CUTOFF)
        stock = b66._stock_action(c0, c2, direction, SMALL_WITNESS_CUTOFF) + Fraction(
            1, 2
        ) * b66._stock_action(c1, c1, direction, SMALL_WITNESS_CUTOFF)
        pairing = jet._l2_inner(candidate, direction)
        equal = equal and polynomial == stock == pairing
        digest.update(f"{polynomial.numerator}/{polynomial.denominator};".encode())
    wrong_factor = moving._add(mixed, self_covector)
    equality = _witness_field((((2, 0, 0), 0, exact.ONE_GAUSSIAN),))
    exterior = _witness_field((((2, 0, 1), 0, exact.ONE_GAUSSIAN),))
    return WitnessLedger.model_construct(
        cutoff=SMALL_WITNESS_CUTOFF,
        support=len(candidate),
        field_digest=tail_generator._field_digest(candidate),
        action_digest=digest.hexdigest(),
        direction_count=len(directions),
        polynomial_stock_pairing_equal=equal,
        half_self_factor_required=wrong_factor != candidate,
        equality_projection_included=(
            low_projection._sharp_low(moving._add(equality, exterior), SMALL_WITNESS_CUTOFF)
            == equality
        ),
        exterior_projection_excluded=(
            low_projection._sharp_low(exterior, SMALL_WITNESS_CUTOFF) == {}
        ),
        zero_mode_cancelled=(mixed_zero == exact.ZERO_VECTOR and self_zero == exact.ZERO_VECTOR),
    )


@cache
def _witness_values() -> WitnessLedger:
    ledger = _raw_witness_values()
    expected = (
        EXPECTED_WITNESS_SUPPORT,
        EXPECTED_WITNESS_DIGEST,
        EXPECTED_WITNESS_ACTION_DIGEST,
    )
    observed = (ledger.support, ledger.field_digest, ledger.action_digest)
    checks = (
        ledger.polynomial_stock_pairing_equal,
        ledger.half_self_factor_required,
        ledger.equality_projection_included,
        ledger.exterior_projection_excluded,
        ledger.zero_mode_cancelled,
    )
    if observed != expected or not all(checks):
        raise ValueError(f"the frozen t-squared witness changed: {observed!r}")
    return ledger


def _sample_modes() -> tuple[Mode, ...]:
    envelope = tuple(
        sorted(
            mode for mode in _support_envelope(_input_fields()) if exact._is_representative(mode)
        )
    )
    equality = tuple(
        next(mode for mode in envelope if exact._mode_squared(mode) == cutoff**2)
        for cutoff in CUTOFFS
    )
    return (
        envelope[0],
        envelope[1],
        envelope[len(envelope) // 2],
        envelope[-1],
        *equality,
    )


def _cached_stock_action(
    direction: ExactField,
    fields: InputFields,
    cutoff: PositiveInteger,
    fixed: tuple[ExactField, ExactField],
) -> Rational:
    c0, c1, c2 = fields
    mixed02, nonlinear11 = fixed
    low_direction = low_projection._sharp_low(direction, cutoff)
    return sum(
        (
            jet._l2_inner(low_direction, low_projection._sharp_low(mixed02, cutoff)),
            jet._l2_inner(
                low_projection._sharp_low(c2, cutoff),
                low_projection._sharp_low(exact._linearized_nonlinear(c0, direction), cutoff),
            ),
            jet._l2_inner(
                low_projection._sharp_low(c0, cutoff),
                low_projection._sharp_low(exact._linearized_nonlinear(c2, direction), cutoff),
            ),
            jet._l2_inner(low_direction, low_projection._sharp_low(nonlinear11, cutoff)),
            jet._l2_inner(
                low_projection._sharp_low(c1, cutoff),
                low_projection._sharp_low(exact._linearized_nonlinear(c1, direction), cutoff),
            ),
        ),
        start=Fraction(),
    )


@cache
def _raw_action_validation_values() -> ActionValidationLedger:
    fields = _input_fields()
    if EXPECTED_OUTSIDE_MODE in _support_envelope(fields):
        raise ValueError("the frozen outside-support witness entered the envelope")
    gradients, _, _ = _build_covectors(
        _contraction_data(fields, checked=True),
        PRIMARY_TASK_COUNT,
        parallel=True,
    )
    directions = moving._directions(EXPECTED_SAMPLE_MODES)
    fixed = (
        exact._linearized_nonlinear(fields[0], fields[2]),
        exact._nonlinear(fields[1]),
    )
    digest = hashlib.sha256()
    equal = True
    for direction_index, direction in enumerate(directions):
        stock = tuple(_cached_stock_action(direction, fields, cutoff, fixed) for cutoff in CUTOFFS)
        pairings = tuple(jet._l2_inner(gradient, direction) for gradient in gradients)
        equal = equal and stock == pairings
        if direction_index == 0:
            literal = tuple(
                b66._stock_action(fields[0], fields[2], direction, cutoff)
                + Fraction(1, 2) * b66._stock_action(fields[1], fields[1], direction, cutoff)
                for cutoff in CUTOFFS
            )
            equal = equal and literal == stock
        for value in stock:
            digest.update(f"{value.numerator}/{value.denominator};".encode())
    outside_directions = moving._directions((EXPECTED_OUTSIDE_MODE,))
    outside_actions = tuple(
        tuple(_cached_stock_action(direction, fields, cutoff, fixed) for cutoff in CUTOFFS)
        for direction in outside_directions
    )
    outside_pairings = tuple(
        tuple(jet._l2_inner(gradient, direction) for gradient in gradients)
        for direction in outside_directions
    )
    return ActionValidationLedger.model_construct(
        sample_modes=EXPECTED_SAMPLE_MODES,
        sample_direction_count=len(directions),
        sample_action_digest=digest.hexdigest(),
        stock_pairing_equal=equal,
        outside_mode=EXPECTED_OUTSIDE_MODE,
        outside_direction_count=len(outside_directions),
        outside_actions_zero=(
            all(action == (Fraction(), Fraction()) for action in outside_actions)
            and all(pairing == (Fraction(), Fraction()) for pairing in outside_pairings)
        ),
    )


@cache
def _action_validation_values() -> ActionValidationLedger:
    ledger = _raw_action_validation_values()
    if (
        ledger.sample_modes != EXPECTED_SAMPLE_MODES
        or ledger.sample_action_digest != EXPECTED_SAMPLE_ACTION_DIGEST
        or not ledger.stock_pairing_equal
        or not ledger.outside_actions_zero
    ):
        raise ValueError(
            f"the frozen stock-action validation changed: {ledger.sample_action_digest!r}"
        )
    return ledger


def _flux_transfer(name: ChartName, horizon: PositiveRational) -> QuadraticFluxTransferLedger:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    radius = b70._radius_values(horizon).radius
    moments = source.wiener[2]
    terms = tuple(moments[degree] * horizon**degree for degree in range(1, 5))
    z1, z2 = terms[:2]
    z_ge3 = sum(terms[2:], start=Fraction())
    z = sum(terms, start=Fraction())
    old_remainder = (
        6 * moments[0] * (z2 + z_ge3) * radius
        + 3 * z**2 * radius
        + 3 * (moments[0] + z) * radius**2
        + radius**3
    )
    revised_remainder = (
        6 * moments[0] * z_ge3 * radius
        + 3 * (z**2 - z1**2) * radius
        + 3 * (moments[0] + z) * radius**2
        + radius**3
    )
    index = CHART_NAMES.index(name)
    affine = (
        dilation**3 * (b62.EXPECTED_K_F_UPPER[index] + horizon * b66.K_F1_UPPERS[index]) * radius
    )
    inserted = dilation**3 * horizon**2 * K_F2_UPPERS[index] * radius
    old_total = affine + dilation**4 * source.lattice_constant * old_remainder
    total = inserted + affine + dilation**4 * source.lattice_constant * revised_remainder
    removed = dilation**4 * source.lattice_constant * (6 * moments[0] * z2 + 3 * z1**2) * radius
    improvement = old_total - total
    return QuadraticFluxTransferLedger.model_construct(
        source_name=name,
        cutoff=CUTOFFS[index],
        horizon=horizon,
        a0=moments[0],
        z1=z1,
        z2=z2,
        z_ge3=z_ge3,
        z=z,
        radius=radius,
        old_remainder=old_remainder,
        revised_remainder=revised_remainder,
        removed_lattice_one_tail=removed,
        inserted_quadratic_transfer=inserted,
        old_flux_transfer=old_total,
        total_flux_transfer=total,
        improvement=improvement,
        exact_old_new_identity=(
            old_remainder - revised_remainder == (6 * moments[0] * z2 + 3 * z1**2) * radius
            and improvement == removed - inserted
        ),
    )


def _transfer_errors(name: ChartName, horizon: PositiveRational) -> ErrorQuintet:
    previous = b70._transfer_errors(name, horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        previous[3],
        _flux_transfer(name, horizon).total_flux_transfer,
    )


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b70._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
    return cast(
        PrimitiveIntervals,
        tuple(
            b59._add_intervals(
                b59._add_intervals(
                    b59._polynomial_interval(row, domain),
                    (-high_error, high_error),
                ),
                (-transfer_error, transfer_error),
            )
            for row, high_error, transfer_error in zip(series, high, transfer, strict=True)
        ),
    )


def _gate_values(name: ChartName, domain: Interval) -> tuple[GateMargins, PositiveRational]:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, _ = b59._diagnostic_intervals(primitives)
    kinetic_gap = 2 * primitives[0][0] * primitives[2][0] - primitives[1][1] ** 2
    sign_h_gamma = primitives[3][0] * kinetic_gap
    corners = b65._corner_values(primitives)
    margins: GateMargins = (
        primitives[1][0],
        primitives[2][0],
        primitives[3][0],
        signal[0],
        min(corners),
        b59._p2_interval(primitives, source.cutoff)[0],
        kinetic_gap,
        -primitives[4][1],
    )
    if not (
        all(value > 0 for value in margins) and sign_h_gamma > 0 and min(corners) >= sign_h_gamma
    ):
        raise ValueError("the proposed B71 slab failed a sign-cone or diagnostic gate")
    return margins, sign_h_gamma


@cache
def _slab_values(name: ChartName, domain: Interval) -> SlabLedger:
    primitives = _primitive_intervals(name, domain)
    margins, sign_h_gamma = _gate_values(name, domain)
    corners = b65._corner_values(primitives)
    radius = b70._radius_values(domain[1])
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        radius_digest=radius.radius_digest,
        transfer=_flux_transfer(name, domain[1]),
        primitives=primitives,
        margins=margins,
        sign_h_gamma_lower=sign_h_gamma,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
        all_32_corners_positive=all(value > 0 for value in corners),
        all_required_gates_positive=all(value > 0 for value in margins),
    )


@cache
def _raw_schedule_values() -> ScheduleLedger:
    slabs = tuple(_slab_values(name, domain) for domain in EXTENSION_SLABS for name in CHART_NAMES)
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))
    return ScheduleLedger.model_construct(
        slabs=slabs,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
    )


@cache
def _schedule_values() -> ScheduleLedger:
    ledger = _raw_schedule_values()
    if (
        ledger.margin_digest,
        ledger.corner_digest,
    ) != (EXPECTED_SCHEDULE_MARGIN_DIGEST, EXPECTED_SCHEDULE_CORNER_DIGEST):
        raise ValueError(
            "the frozen B71 schedule fingerprints changed: "
            f"{(ledger.margin_digest, ledger.corner_digest)!r}"
        )
    return ledger


@cache
def _raw_boundary_values() -> BoundaryLedger:
    endpoint = cast(
        tuple[SlabLedger, SlabLedger],
        tuple(_slab_values(name, ENDPOINT_DOMAIN) for name in CHART_NAMES),
    )
    endpoint_radius = b70._radius_values(ENDPOINT_HORIZON)
    source = diagnostics._tail_certificate()
    radius_cap = Fraction(2, source.nonlinear_constant)
    integrated = b70._integrated_mixing(FIRST_REJECTED_HORIZON)
    vertex = (1 - integrated) / (2 * source.nonlinear_constant * FIRST_REJECTED_HORIZON)
    vertex_polynomial = b70._radius_polynomial(FIRST_REJECTED_HORIZON, vertex)
    cap_polynomial = b70._radius_polynomial(FIRST_REJECTED_HORIZON, radius_cap)
    if not (integrated < 1 and vertex_polynomial < 0 < cap_polynomial and radius_cap < vertex):
        raise ValueError("the adjacent radius-cap classification changed")
    with pytest.raises(ValueError, match="low-root bracket or dissipation gate"):
        b70._radius_values(FIRST_REJECTED_HORIZON)
    return BoundaryLedger.model_construct(
        endpoint=endpoint,
        endpoint_radius_digest=endpoint_radius.radius_digest,
        first_rejected_horizon=FIRST_REJECTED_HORIZON,
        radius_cap=radius_cap,
        integrated_mixing_below_one=integrated < 1,
        vertex_polynomial_negative=vertex_polynomial < 0,
        cap_polynomial=cap_polynomial,
        cap_polynomial_digest=_fraction_digest(cap_polynomial),
        failure_kind="positive_dissipation_radius_cap",
        diagnostics_evaluated_at_rejected_point=False,
        grid_maximal_only=True,
        continuum_optimal_claimed=False,
        opposite_sign_claimed=False,
    )


@cache
def _boundary_values() -> BoundaryLedger:
    ledger = _raw_boundary_values()
    endpoint_margins = tuple(value for slab in ledger.endpoint for value in slab.margins)
    endpoint_corners = tuple(
        value for slab in ledger.endpoint for value in b65._corner_values(slab.primitives)
    )
    observed = (
        _fractions_digest(endpoint_margins),
        _fractions_digest(endpoint_corners),
        ledger.endpoint_radius_digest,
        ledger.cap_polynomial_digest,
    )
    expected = (
        EXPECTED_ENDPOINT_MARGIN_DIGEST,
        EXPECTED_ENDPOINT_CORNER_DIGEST,
        EXPECTED_ENDPOINT_RADIUS_DIGEST,
        EXPECTED_REJECTED_CAP_POLYNOMIAL_DIGEST,
    )
    if observed != expected:
        raise ValueError(f"the frozen B71 boundary fingerprints changed: {observed!r}")
    return ledger


@cache
def _certificate_values() -> QuadraticFluxTwoCutoffCertificate:
    if EXTENSION_WINDOW[0] != b70.COMMON_WINDOW[1]:
        raise ValueError("the B70/B71 join changed")
    if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
        raise ValueError("the B71 extension schedule is not gap-free")
    return QuadraticFluxTwoCutoffCertificate.model_construct(
        source_locks=_source_lock_values(),
        gradients=cast(
            tuple[QuadraticFluxGradientLedger, QuadraticFluxGradientLedger],
            tuple(_gradient_values(name) for name in CHART_NAMES),
        ),
        witness=_witness_values(),
        actions=_action_validation_values(),
        comparison_transfers=cast(
            tuple[QuadraticFluxTransferLedger, QuadraticFluxTransferLedger],
            tuple(_flux_transfer(name, b70.FIRST_REJECTED_HORIZON) for name in CHART_NAMES),
        ),
        previous_window=b70.COMMON_WINDOW,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b70_bytes_and_exact_quadratic_flux_covectors() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    ledgers = tuple(
        QuadraticFluxGradientLedger.model_validate(_gradient_values(name).model_dump())
        for name in CHART_NAMES
    )
    assert locks.b70_proof_digest == SOURCE_B70_PROOF_DIGEST
    assert locks.b70_test_digest == SOURCE_B70_TEST_DIGEST
    assert tuple(ledger.k_f2_upper for ledger in ledgers) == K_F2_UPPERS
    assert all(
        (ledger.k_f2_upper - 1) ** 2 < ledger.k_f2_squared < ledger.k_f2_upper**2
        for ledger in ledgers
    )


def test_small_witness_and_large_stock_actions_fix_the_half_self_factor() -> None:
    witness = WitnessLedger.model_validate(_witness_values().model_dump())
    actions = ActionValidationLedger.model_validate(_action_validation_values().model_dump())
    assert witness.polynomial_stock_pairing_equal
    assert witness.half_self_factor_required
    assert actions.stock_pairing_equal and actions.outside_actions_zero


def test_revised_remainder_and_physical_transfer_have_exact_old_new_identity() -> None:
    for name in CHART_NAMES:
        transfer = QuadraticFluxTransferLedger.model_validate(
            _flux_transfer(name, b70.FIRST_REJECTED_HORIZON).model_dump()
        )
        assert transfer.exact_old_new_identity
        assert transfer.improvement > 0
        assert transfer.total_flux_transfer < transfer.old_flux_transfer


def test_gap_free_schedule_certifies_both_cutoffs_and_terminal_point() -> None:
    certificate = QuadraticFluxTwoCutoffCertificate.model_validate(
        _certificate_values().model_dump()
    )
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert certificate.common_window[1] == ENDPOINT_HORIZON
    assert len(certificate.extension_slabs) == 1
    assert all(slab.all_required_gates_positive for slab in certificate.schedule.slabs)
    assert all(slab.all_32_corners_positive for slab in certificate.schedule.slabs)
    assert all(value > 0 for slab in certificate.boundary.endpoint for value in slab.margins)


def test_adjacent_grid_point_fails_only_the_positive_dissipation_radius_cap() -> None:
    boundary = BoundaryLedger.model_validate(_boundary_values().model_dump())
    assert boundary.first_rejected_horizon == ENDPOINT_HORIZON + GRID_STEP
    assert boundary.cap_polynomial > 0
    assert boundary.failure_kind == "positive_dissipation_radius_cap"
    assert not boundary.diagnostics_evaluated_at_rejected_point
    assert boundary.grid_maximal_only
    assert not boundary.continuum_optimal_claimed
    assert not boundary.opposite_sign_claimed


def test_fail_closed_models_reject_covector_transfer_schedule_and_boundary_forgeries() -> None:
    certificate = _certificate_values()
    source_forgery = certificate.source_locks.model_dump()
    source_forgery["b70_proof_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B70 source bytes changed"):
        SourceLocks.model_validate(source_forgery)

    gradient_forgery = certificate.gradients[0].model_dump()
    gradient_forgery["k_f2_upper"] += 1
    with pytest.raises(ValidationError, match="covector changed"):
        QuadraticFluxGradientLedger.model_validate(gradient_forgery)

    transfer_forgery = certificate.comparison_transfers[0].model_dump()
    transfer_forgery["inserted_quadratic_transfer"] = (
        certificate.comparison_transfers[0].inserted_quadratic_transfer + 1
    )
    with pytest.raises(ValidationError, match="transfer changed"):
        QuadraticFluxTransferLedger.model_validate(transfer_forgery)

    schedule_forgery = certificate.schedule.model_dump()
    schedule_forgery["margin_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="schedule changed"):
        ScheduleLedger.model_validate(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump()
    boundary_forgery["opposite_sign_claimed"] = True
    with pytest.raises(ValidationError):
        BoundaryLedger.model_validate(boundary_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["nonclaims"] = certificate_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="theorem certificate changed"):
        QuadraticFluxTwoCutoffCertificate.model_validate(certificate_forgery)


def test_proof_records_quadratic_flux_theorem_and_exact_scope() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "g_(F,2,q)[e]=D^3F_q[c_0,c_2,e]+(1/2)D^3F_q[c_1,c_1,e]",
        "R_2=6A_0Z_ge3Y+3(Z^2-z_1^2)Y+3(A_0+Z)Y^2+Y^3",
        "L_c^3(Kbar_(F,0,q)+bKbar_(F,1,q)+b^2Kbar_(F,2,q))Y",
        "F_q^+<0",
        "T_-(2E_-P_--X_+^2)",
        "0.000011230100968053876",
        "positive-dissipation radius cap",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    assert all(fragment in text for fragment in required)


def test_deferred_full_b70_transitive_source_certificate() -> None:
    locks = b70._source_lock_values()
    assert locks.b69_proof_digest == b70.SOURCE_B69_PROOF_DIGEST
    assert locks.b69_test_digest == b70.SOURCE_B69_TEST_DIGEST
    source = b69._certificate()
    assert source.common_window == b69.COMMON_WINDOW
    assert source.source_locks.b68_proof_digest == b69.SOURCE_B68_PROOF_DIGEST
    assert source.source_locks.b68_test_digest == b69.SOURCE_B68_TEST_DIGEST
