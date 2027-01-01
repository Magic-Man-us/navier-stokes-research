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
import test_b60_hilbert_stretching_transfer_window as b60
import test_b63_affine_stretching_two_cutoff_window as b63
import test_balanced_multiseed_second_jet_obstruction as b42
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type ExactField = exact.ExactField
type ExactVector = exact.ExactVector
type Mode = exact.Mode
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ChartName = Literal["high", "low"]
type FieldItems = tuple[tuple[Mode, ExactVector], ...]
type CurlFields = tuple[ExactField, ExactField, ExactField]
type SelfPairs = tuple[tuple[int, int], ...]
type ContractionData = tuple[FieldItems, FieldItems, FieldItems, CurlFields, SelfPairs]
type IndexedRange = tuple[int, int, int]
type WorkerResult = tuple[int, ExactField, ExactVector]
type InputFields = tuple[ExactField, ExactField, ExactField]

sys.set_int_max_str_digits(0)
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B63_PROOF_PATH = REPOSITORY_ROOT / "proofs/b63-affine-stretching-two-cutoff-window.md"
SOURCE_B63_TEST_PATH = REPOSITORY_ROOT / "tests/test_b63_affine_stretching_two_cutoff_window.py"
SOURCE_B57_GENERATOR_PATH = REPOSITORY_ROOT / "tests/b57_two_scale_p4_generator.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b64-quadratic-stretching-two-cutoff-window.md"
SOURCE_B63_PROOF_DIGEST = "3ae3ca456b62e1e4f05c1a9fbb57d1ef18c0ab7f0446e55cf8a6634b90241b72"
SOURCE_B63_TEST_DIGEST = "9c391384890758bae49a419e0eed5da63f46723a733db41f57102b87847b9203"
SOURCE_B57_GENERATOR_DIGEST = "edbfd33ccf3dfa48ae5c52c65aabac87886058c19617fe6017e53bdd00a4a2a7"
EXPECTED_FIELD_SUPPORTS = (44, 658, 7_478)
EXPECTED_FIELD_DIGESTS = (
    "2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608",
    "d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df",
    "1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555",
)
EXPECTED_REPRESENTATIVE_COUNT = 39_855
EXPECTED_DIRECTION_COUNT = 4 * EXPECTED_REPRESENTATIVE_COUNT
EXPECTED_MIXED_PAIR_COUNT = 329_032
EXPECTED_SELF_PAIR_COUNT = 216_811
EXPECTED_ZERO_PAIR_COUNT = 373
EXPECTED_GRADIENT_SUPPORT = 76_722
EXPECTED_GRADIENT_DIGEST = "091cc687022fdcb49773e4ed8427cf834006596596cb55382ab933dbb27a2f07"
EXPECTED_K2_SQUARED_DIGEST = "055c1a55fb3a8a4b23b35f8fbf05fb6d8ef80bdd53921701967afcbbc51f468c"
EXPECTED_K2_NUMERATOR_DIGEST = "d5ab9d85aa983212f0ad99050a6f81790a3db921e227107324bf81c94fcf427d"
EXPECTED_K2_DENOMINATOR_DIGEST = "065ed55d311463c3e1ade570157c53e5923636215cc8552cb385854e702763ac"
EXPECTED_K2_NUMERATOR_BITS = 416_602
EXPECTED_K2_DENOMINATOR_BITS = 416_482
K2_UPPER = 1_204_482_949_799_544_753
PRIMARY_TASK_COUNT = 128
REPLAY_TASK_COUNT = 191
WORKER_COUNT = min(32, os.cpu_count() or 1)
EXPECTED_WITNESS_SUPPORT = 106
EXPECTED_WITNESS_DIGEST = "9ba3f93d26993b48a2c1a9ea564a702f0ea21b7dda428268c1af3f5847e66897"
EXPECTED_SAMPLE_MODES: tuple[Mode, ...] = (
    (0, 0, 1),
    (0, 0, 2),
    (8_913, 44_823, 0),
    (18_304, -429, 1),
    (28_951, 1_261, -4),
    (105_456, 13_182, 2),
)
EXPECTED_SAMPLE_ACTION_DIGEST = "e35e7ce604b0d352005ba5f19e66cc322bd996e88cd400e8515d7433a2c88a41"
PICOSECOND = Fraction(1, 1_000_000_000_000)
EXTENSION_SLABS: tuple[Interval, ...] = (
    (2_147_184 * PICOSECOND, 2_155_076 * PICOSECOND),
    (2_155_076 * PICOSECOND, 2_157_356 * PICOSECOND),
    (2_157_356 * PICOSECOND, 2_158_014 * PICOSECOND),
    (2_158_014 * PICOSECOND, 2_158_205 * PICOSECOND),
    (2_158_205 * PICOSECOND, 2_158_260 * PICOSECOND),
    (2_158_260 * PICOSECOND, 2_158_276 * PICOSECOND),
    (2_158_276 * PICOSECOND, 2_158_281 * PICOSECOND),
    (2_158_281 * PICOSECOND, 2_158_282 * PICOSECOND),
)
EXTENSION_WINDOW = (2_147_184 * PICOSECOND, 2_158_282 * PICOSECOND)
COMMON_WINDOW = (2_000 * PICOSECOND, 2_158_282 * PICOSECOND)
REJECTED_EXTENSION = (2_158_282 * PICOSECOND, 2_158_283 * PICOSECOND)
NONCLAIMS = (
    "no Gamma crossing theorem",
    "no recurrence theorem",
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no statement beyond the certified slab union",
    "the rejected extension is enclosure insufficiency, not an opposite-sign theorem",
    "no sub-picosecond optimality claim",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)

_WORKER_DATA: ContractionData | None = None


class _SourceLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b63_proof_digest: Digest
    b63_test_digest: Digest
    b57_generator_digest: Digest
    b62_proof_digest: Digest
    b62_test_digest: Digest
    b57_diagnostics_digest: Digest
    b57_tail_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B57/B62/B63 source bytes changed")
        return self


class _QuadraticGradientValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    c0_support: PositiveInteger
    c1_support: PositiveInteger
    c2_support: PositiveInteger
    c0_digest: Digest
    c1_digest: Digest
    c2_digest: Digest
    representative_count: PositiveInteger
    direction_count: PositiveInteger
    mixed_pair_count: PositiveInteger
    self_unordered_pair_count: PositiveInteger
    zero_pair_count: PositiveInteger
    gradient_support: PositiveInteger
    gradient_digest: Digest
    k2_squared: PositiveRational
    k2_squared_digest: Digest
    k2_numerator_digest: Digest
    k2_denominator_digest: Digest
    k2_numerator_bits: PositiveInteger
    k2_denominator_bits: PositiveInteger
    k2_upper: PositiveInteger
    zero_mode_vanishes: bool
    hermitian: bool
    divergence_free: bool
    support_inside_complete_envelope: bool
    replay_task_count: PositiveInteger
    replay_support: PositiveInteger
    replay_digest: Digest
    replay_exact_equality: bool
    small_witness_support: PositiveInteger
    small_witness_digest: Digest
    small_witness_full_equality: bool
    sample_modes: tuple[Mode, ...]
    sample_direction_count: PositiveInteger
    sample_action_digest: Digest
    lookup_stock_pairing_equal: bool
    literal_stock_guard_equal: bool


class QuadraticGradientLedger(_QuadraticGradientValues):
    @model_validator(mode="after")
    def reconstructs_quadratic_gradient(self) -> Self:
        if self.model_dump() != _quadratic_gradient_values().model_dump():
            raise ValueError("the exact quadratic stretching-gradient ledger must be reconstructed")
        return self


class QuadraticStretchingTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    a0: PositiveRational
    z1: PositiveRational
    z_ge2: PositiveRational
    z_ge3: PositiveRational
    z: PositiveRational
    y: PositiveRational
    expansion_remainder: PositiveRational
    linear_stretching_transfer: PositiveRational
    nonlinear_stretching_transfer: PositiveRational
    total_stretching_transfer: PositiveRational
    affine_stretching_transfer: PositiveRational

    @model_validator(mode="after")
    def reconstructs_quadratic_transfer(self) -> Self:
        if self != _quadratic_transfer(self.horizon):
            raise ValueError("the quadratic Hilbert stretching transfer must be reconstructed")
        return self


class BoundaryImprovementLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    domain: Interval
    old_t_lowers: tuple[Rational, Rational]
    new_t_lowers: tuple[PositiveRational, PositiveRational]
    old_stretching_transfer: PositiveRational
    new_stretching_transfer: PositiveRational

    @model_validator(mode="after")
    def reconstructs_old_boundary_improvement(self) -> Self:
        if self != _boundary_improvement():
            raise ValueError("the exact B63-boundary improvement must be reconstructed")
        if not (
            max(self.old_t_lowers) <= 0 < min(self.new_t_lowers)
            and self.new_stretching_transfer < self.old_stretching_transfer
        ):
            raise ValueError("the B63 rejected boundary did not become strictly certified")
        return self


class AdaptiveSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    stretching_transfer: QuadraticStretchingTransferLedger
    enclosure: diagnostics.DiagnosticSlab

    @model_validator(mode="after")
    def reconstructs_local_slab(self) -> Self:
        if not (Fraction() < self.domain[0] < self.domain[1]):
            raise ValueError("the quadratic stretching slab must be positive and ordered")
        if self.stretching_transfer.horizon != self.domain[1]:
            raise ValueError("each quadratic stretching slab must use its right endpoint")
        if self != _adaptive_slab(self.source_name, self.domain):
            raise ValueError("the quadratic stretching slab must be independently reconstructed")
        return self


type SlabSequence = tuple[AdaptiveSlab, ...]


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    slabs: SlabSequence

    @model_validator(mode="after")
    def reconstructs_positive_chart(self) -> Self:
        if self.cutoff != b59._source_chart(self.source_name).cutoff:
            raise ValueError("the quadratic chart cutoff changed")
        if tuple(slab.domain for slab in self.slabs) != EXTENSION_SLABS:
            raise ValueError("the exact quadratic slab schedule changed")
        expected = tuple(_adaptive_slab(self.source_name, domain) for domain in EXTENSION_SLABS)
        if self.slabs != expected:
            raise ValueError("every quadratic chart slab must be reconstructed")
        if not all(_slab_is_positive(slab.enclosure) for slab in self.slabs):
            raise ValueError("an accepted quadratic chart slab lost a required sign")
        return self


class _CertificateValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    boundary_improvement: BoundaryImprovementLedger
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_slabs: tuple[AdaptiveSlab, AdaptiveSlab]


class QuadraticStretchingTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    quadratic_gradient: QuadraticGradientLedger
    boundary_improvement: BoundaryImprovementLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_domain: Interval
    rejected_slabs: tuple[AdaptiveSlab, AdaptiveSlab]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_quadratic_stretching_window(self) -> Self:
        source = _source_b63_certificate()
        expected = _certificate_values()
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the quadratic theorem source locks changed")
        if self.quadratic_gradient.model_dump() != _quadratic_gradient_values().model_dump():
            raise ValueError("the quadratic theorem gradient ledger changed")
        if (
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
            self.rejected_domain,
        ) != (
            source.common_window,
            EXTENSION_SLABS,
            EXTENSION_WINDOW,
            COMMON_WINDOW,
            REJECTED_EXTENSION,
        ):
            raise ValueError("the quadratic comparison, schedule, or boundary changed")
        if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
            raise ValueError("the quadratic extension slabs must be contiguous")
        if (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1]) != EXTENSION_WINDOW:
            raise ValueError("the quadratic extension slab union changed")
        if self.previous_window[1] != self.extension_window[0]:
            raise ValueError("the B63/B64 join must be gap-free")
        if (self.boundary_improvement, self.charts, self.rejected_slabs) != (
            expected.boundary_improvement,
            expected.charts,
            expected.rejected_slabs,
        ):
            raise ValueError("the quadratic two-cutoff certificate changed")
        if tuple(chart.source_name for chart in self.charts) != ("high", "low"):
            raise ValueError("the accepted high and low quadratic charts changed order")
        if tuple(slab.source_name for slab in self.rejected_slabs) != ("high", "low"):
            raise ValueError("the rejected high and low quadratic slabs changed order")
        if not _rejection_has_only_high_h_failure(
            self.rejected_slabs[0].enclosure,
            self.rejected_slabs[1].enclosure,
        ):
            raise ValueError("the rejected slabs changed their exact high-H_gamma-only boundary")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the quadratic theorem boundary changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _integer_digest(value: int) -> Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


@cache
def _source_lock_values() -> _SourceLockValues:
    b63_proof_digest = _sha256(SOURCE_B63_PROOF_PATH)
    b63_test_digest = _sha256(SOURCE_B63_TEST_PATH)
    b57_generator_digest = _sha256(SOURCE_B57_GENERATOR_PATH)
    if (b63_proof_digest, b63_test_digest, b57_generator_digest) != (
        SOURCE_B63_PROOF_DIGEST,
        SOURCE_B63_TEST_DIGEST,
        SOURCE_B57_GENERATOR_DIGEST,
    ):
        raise ValueError("the sealed B57/B63 source bytes changed")
    source = b63._certificate()
    diagnostics._tail_certificate()
    return _SourceLockValues(
        b63_proof_digest=b63_proof_digest,
        b63_test_digest=b63_test_digest,
        b57_generator_digest=b57_generator_digest,
        b62_proof_digest=source.source_locks.b62_proof_digest,
        b62_test_digest=source.source_locks.b62_test_digest,
        b57_diagnostics_digest=source.source_locks.b57_diagnostics_digest,
        b57_tail_digest=tail_generator.EXPECTED_CERTIFICATE_DIGEST,
    )


@cache
def _source_b63_certificate() -> b63.AffineStretchingTwoCutoffCertificate:
    _source_lock_values()
    return b63._certificate()


@cache
def _input_fields() -> InputFields:
    fields = tail_generator._low_order_coefficients()
    supports = tuple(len(field) for field in fields)
    digests = tuple(tail_generator._field_digest(field) for field in fields)
    source_tail = diagnostics._tail_certificate()
    if (
        supports != EXPECTED_FIELD_SUPPORTS
        or digests != EXPECTED_FIELD_DIGESTS
        or source_tail.field_digests[:3] != EXPECTED_FIELD_DIGESTS
    ):
        raise ValueError("the sealed c0/c1/c2 prefix changed")
    return cast(InputFields, fields)


def _contraction_data(fields: InputFields) -> ContractionData:
    c0, c1, c2 = fields
    c0_items = tuple(sorted(c0.items()))
    c1_items = tuple(sorted(c1.items()))
    c2_items = tuple(sorted(c2.items()))
    curls = cast(CurlFields, tuple(exact._field_curl(field) for field in fields))
    self_pairs = tuple(
        (left, right) for left in range(len(c1_items)) for right in range(left, len(c1_items))
    )
    if len(c0_items) * len(c2_items) != EXPECTED_MIXED_PAIR_COUNT:
        raise ValueError("the mixed interaction count changed")
    if len(self_pairs) != EXPECTED_SELF_PAIR_COUNT:
        raise ValueError("the unordered self-interaction count changed")
    return c0_items, c1_items, c2_items, curls, self_pairs


def _scale(vector: ExactVector, factor: Rational | int) -> ExactVector:
    return exact._vector_scale(vector, (Fraction(factor), Fraction()))


def _pair_contribution(
    left: tuple[Mode, ExactVector, ExactVector],
    right: tuple[Mode, ExactVector, ExactVector],
) -> tuple[Mode, ExactVector]:
    left_mode, left_value, left_curl = left
    right_mode, right_value, right_curl = right
    mode = exact._add_modes(left_mode, right_mode)
    mode_squared = exact._mode_squared(mode)
    left_squared = exact._mode_squared(left_mode)
    right_squared = exact._mode_squared(right_mode)
    first = exact._vector_cross(right_value, left_curl)
    second = exact._vector_cross(left_value, right_curl)
    product = exact._vector_cross(left_value, right_value)
    product_curl = exact._vector_scale(
        exact._vector_cross(exact._mode_vector(mode), product),
        exact.IMAGINARY_UNIT,
    )
    contribution = exact._vector_add(
        exact._vector_add(
            _scale(first, mode_squared - right_squared),
            _scale(second, mode_squared - left_squared),
        ),
        _scale(product_curl, left_squared - right_squared),
    )
    return mode, contribution


def _diagonal_contribution(
    mode: Mode,
    value: ExactVector,
    curl: ExactVector,
) -> tuple[Mode, ExactVector]:
    return exact._add_modes(mode, mode), _scale(
        exact._vector_cross(value, curl),
        3 * exact._mode_squared(mode),
    )


def _include_mode(mode: Mode) -> bool:
    return mode == exact.ZERO_MODE or exact._is_representative(mode)


def _contract_range(data: ContractionData, indexed_range: IndexedRange) -> WorkerResult:
    c0_items, c1_items, c2_items, curls, self_pairs = data
    task_index, start, stop = indexed_range
    mixed_count = len(c0_items) * len(c2_items)
    partial: ExactField = {}
    for flat_index in range(start, stop):
        if flat_index < mixed_count:
            left_index, right_index = divmod(flat_index, len(c2_items))
            left_mode, left_value = c0_items[left_index]
            right_mode, right_value = c2_items[right_index]
            mode = exact._add_modes(left_mode, right_mode)
            if not _include_mode(mode):
                continue
            output_mode, contribution = _pair_contribution(
                (left_mode, left_value, curls[0][left_mode]),
                (right_mode, right_value, curls[2][right_mode]),
            )
        else:
            left_index, right_index = self_pairs[flat_index - mixed_count]
            left_mode, left_value = c1_items[left_index]
            right_mode, right_value = c1_items[right_index]
            mode = exact._add_modes(left_mode, right_mode)
            if not _include_mode(mode):
                continue
            if left_index == right_index:
                output_mode, contribution = _diagonal_contribution(
                    left_mode,
                    left_value,
                    curls[1][left_mode],
                )
            else:
                output_mode, contribution = _pair_contribution(
                    (left_mode, left_value, curls[1][left_mode]),
                    (right_mode, right_value, curls[1][right_mode]),
                )
        exact._field_add_mode(partial, output_mode, contribution)
    zero_value = partial.pop(exact.ZERO_MODE, exact.ZERO_VECTOR)
    projected: ExactField = {}
    for mode, value in partial.items():
        transverse = exact._project_mode(mode, value)
        if transverse != exact.ZERO_VECTOR:
            projected[mode] = transverse
    return task_index, projected, zero_value


def _initialize_worker(data: ContractionData) -> None:
    global _WORKER_DATA
    _WORKER_DATA = data


def _worker(indexed_range: IndexedRange) -> WorkerResult:
    if _WORKER_DATA is None:
        raise RuntimeError("worker contraction data was not initialized")
    return _contract_range(_WORKER_DATA, indexed_range)


def _ranges(length: PositiveInteger, task_count: PositiveInteger) -> tuple[IndexedRange, ...]:
    chunk_size = (length + task_count - 1) // task_count
    return tuple(
        (index, start, min(start + chunk_size, length))
        for index, start in enumerate(range(0, length, chunk_size))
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


def _build_covector(
    data: ContractionData,
    task_count: PositiveInteger,
) -> tuple[ExactField, ExactVector]:
    c0_items, _, c2_items, _, self_pairs = data
    length = len(c0_items) * len(c2_items) + len(self_pairs)
    representatives: ExactField = {}
    zero = exact.ZERO_VECTOR
    context = mp.get_context("fork")
    with context.Pool(
        processes=WORKER_COUNT,
        initializer=_initialize_worker,
        initargs=(data,),
    ) as pool:
        for _, partial, partial_zero in pool.imap(
            _worker,
            _ranges(length, task_count),
            chunksize=1,
        ):
            _merge_partial(representatives, partial)
            zero = exact._vector_add(zero, partial_zero)
    return _full_hermitian(representatives), zero


def _balanced_sum(values: list[Rational]) -> Rational:
    if not values:
        return Fraction()
    current = values
    while len(current) > 1:
        current = [
            current[index] + current[index + 1] if index + 1 < len(current) else current[index]
            for index in range(0, len(current), 2)
        ]
    return current[0]


def _k2_squared(gradient: ExactField) -> Rational:
    dilation = tail_generator.COMMON_DILATION
    terms: list[Rational] = []
    for mode, value in gradient.items():
        if not exact._is_representative(mode):
            continue
        weighted = exact._vector_scale(
            value,
            (Fraction(dilation**2, dilation**2 + exact._mode_squared(mode)), Fraction()),
        )
        norm = moving._real(exact._vector_dot(exact._vector_conjugate(weighted), weighted))
        terms.append(2 * norm)
    return _balanced_sum(terms)


def _strict_upper(value: Rational) -> PositiveInteger:
    floor = math.isqrt(value.numerator // value.denominator)
    upper = floor if floor**2 * value.denominator == value.numerator else floor + 1
    if not ((upper - 1) ** 2 < value < upper**2):
        raise ValueError("the exact Hilbert ceiling did not strictly bracket the norm")
    return upper


def _support_envelope(fields: InputFields) -> set[Mode]:
    c0, c1, c2 = fields
    mixed = {exact._add_modes(left, right) for left in c0 for right in c2}
    self_sum = {exact._add_modes(left, right) for left in c1 for right in c1}
    if not self_sum <= mixed:
        raise ValueError("the c1+c1 support escaped c0+c2")
    envelope = mixed - {exact.ZERO_MODE}
    representatives = sum(1 for mode in envelope if exact._is_representative(mode))
    if representatives != EXPECTED_REPRESENTATIVE_COUNT:
        raise ValueError("the exact g2 interaction envelope changed")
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


@cache
def _quadratic_gradient_with_zero() -> tuple[ExactField, ExactVector]:
    return _build_covector(_contraction_data(_input_fields()), PRIMARY_TASK_COUNT)


def _contraction_data_unchecked(fields: InputFields) -> ContractionData:
    c0, c1, c2 = fields
    c0_items = tuple(sorted(c0.items()))
    c1_items = tuple(sorted(c1.items()))
    c2_items = tuple(sorted(c2.items()))
    curls = cast(CurlFields, tuple(exact._field_curl(field) for field in fields))
    self_pairs = tuple(
        (left, right) for left in range(len(c1_items)) for right in range(left, len(c1_items))
    )
    return c0_items, c1_items, c2_items, curls, self_pairs


def _serial_covector(data: ContractionData) -> tuple[ExactField, ExactVector]:
    c0_items, _, c2_items, _, self_pairs = data
    length = len(c0_items) * len(c2_items) + len(self_pairs)
    _, representatives, zero = _contract_range(data, (0, 0, length))
    return _full_hermitian(representatives), zero


def _small_witness_validation() -> tuple[ExactField, bool]:
    c0 = exact._witness_field()
    c1 = b42._actual_first(c0)
    c2 = moving._lambda(c0)
    candidate, zero = _serial_covector(_contraction_data_unchecked((c0, c1, c2)))
    expected = moving._lambda(
        moving._add(
            moving._stretching_gradient_derivative(c0, c2),
            moving._stretching_gradient(c1),
        )
    )
    return candidate, zero == exact.ZERO_VECTOR and candidate == expected


def _lookup_action(direction: ExactField, fields: InputFields) -> Rational:
    c0, c1, c2 = fields
    return sum(
        (
            b63._affine_hessian_action(direction, c0, c2),
            b63._targeted_triad_inner(direction, c1, c1),
            b63._targeted_triad_inner(c1, direction, c1),
            b63._targeted_triad_inner(c1, c1, direction),
        ),
        start=Fraction(),
    )


def _cached_stock_action(
    direction: ExactField,
    fields: InputFields,
    fixed: tuple[ExactField, ExactField],
) -> Rational:
    c0, c1, c2 = fields
    linearized02, nonlinear11 = fixed
    return sum(
        (
            moving._inner(c2, exact._linearized_nonlinear(c0, direction)),
            moving._inner(direction, linearized02),
            moving._inner(c0, exact._linearized_nonlinear(c2, direction)),
            moving._inner(direction, nonlinear11),
            moving._inner(c1, exact._linearized_nonlinear(c1, direction)),
        ),
        start=Fraction(),
    )


def _large_sample_validation(
    fields: InputFields,
    gradient: ExactField,
) -> tuple[tuple[Mode, ...], int, Digest, bool, bool]:
    c0, c1, c2 = fields
    modes = moving._directional_complete_modes(c0, c2)
    indices = (
        0,
        1,
        len(modes) // 5,
        2 * len(modes) // 5,
        3 * len(modes) // 5,
        len(modes) - 1,
    )
    sample_modes = tuple(modes[index] for index in indices)
    if sample_modes != EXPECTED_SAMPLE_MODES:
        raise ValueError("the exact large-field sample modes changed")
    directions = moving._directions(sample_modes)
    fixed = exact._linearized_nonlinear(c0, c2), exact._nonlinear(c1)
    digest = hashlib.sha256()
    equal = True
    for direction in directions:
        lookup = _lookup_action(direction, fields)
        stock = _cached_stock_action(direction, fields, fixed)
        pairing = jet._l2_inner(gradient, direction)
        equal = equal and lookup == stock == pairing
        digest.update(f"{lookup.numerator}/{lookup.denominator};".encode())
    first = directions[0]
    literal = moving._stretching_second_derivative(
        c0,
        c2,
        first,
    ) + moving._stretching_derivative(c1, first)
    literal_equal = literal == _lookup_action(first, fields) == jet._l2_inner(gradient, first)
    return sample_modes, len(directions), digest.hexdigest(), equal, literal_equal


def _zero_pair_count(fields: InputFields) -> int:
    mixed = sum(
        1
        for left in fields[0]
        for right in fields[2]
        if exact._add_modes(left, right) == exact.ZERO_MODE
    )
    c1_modes = sorted(fields[1])
    self_pairs = sum(
        1
        for left_index, left in enumerate(c1_modes)
        for right in c1_modes[left_index:]
        if exact._add_modes(left, right) == exact.ZERO_MODE
    )
    return mixed + self_pairs


@cache
def _quadratic_gradient_values() -> _QuadraticGradientValues:
    _source_b63_certificate()
    fields = _input_fields()
    data = _contraction_data(fields)
    envelope = _support_envelope(fields)
    gradient, zero = _quadratic_gradient_with_zero()
    hermitian, divergence_free, support_inside = _field_checks(gradient, envelope)
    gradient_digest = tail_generator._field_digest(gradient)
    k2_squared = _k2_squared(gradient)
    k2_upper = _strict_upper(k2_squared)
    replay, replay_zero = _build_covector(data, REPLAY_TASK_COUNT)
    replay_digest = tail_generator._field_digest(replay)
    replay_equal = replay_zero == exact.ZERO_VECTOR and replay == gradient
    witness, witness_equal = _small_witness_validation()
    sample_modes, sample_count, sample_digest, sample_equal, literal_equal = (
        _large_sample_validation(fields, gradient)
    )
    zero_pairs = _zero_pair_count(fields)
    fingerprint = (
        len(gradient),
        gradient_digest,
        _fraction_digest(k2_squared),
        _integer_digest(k2_squared.numerator),
        _integer_digest(k2_squared.denominator),
        k2_squared.numerator.bit_length(),
        k2_squared.denominator.bit_length(),
        k2_upper,
        zero_pairs,
        tail_generator._field_digest(witness),
        sample_count,
        sample_digest,
        replay_digest,
    )
    expected = (
        EXPECTED_GRADIENT_SUPPORT,
        EXPECTED_GRADIENT_DIGEST,
        EXPECTED_K2_SQUARED_DIGEST,
        EXPECTED_K2_NUMERATOR_DIGEST,
        EXPECTED_K2_DENOMINATOR_DIGEST,
        EXPECTED_K2_NUMERATOR_BITS,
        EXPECTED_K2_DENOMINATOR_BITS,
        K2_UPPER,
        EXPECTED_ZERO_PAIR_COUNT,
        EXPECTED_WITNESS_DIGEST,
        24,
        EXPECTED_SAMPLE_ACTION_DIGEST,
        EXPECTED_GRADIENT_DIGEST,
    )
    if fingerprint != expected:
        raise ValueError("the frozen exact quadratic gradient constants changed")
    if not all(
        (
            zero == exact.ZERO_VECTOR,
            hermitian,
            divergence_free,
            support_inside,
            replay_equal,
            witness_equal,
            sample_equal,
            literal_equal,
        )
    ):
        raise ValueError("an exact quadratic gradient validation failed")
    return _QuadraticGradientValues.model_construct(
        c0_support=len(fields[0]),
        c1_support=len(fields[1]),
        c2_support=len(fields[2]),
        c0_digest=EXPECTED_FIELD_DIGESTS[0],
        c1_digest=EXPECTED_FIELD_DIGESTS[1],
        c2_digest=EXPECTED_FIELD_DIGESTS[2],
        representative_count=EXPECTED_REPRESENTATIVE_COUNT,
        direction_count=EXPECTED_DIRECTION_COUNT,
        mixed_pair_count=EXPECTED_MIXED_PAIR_COUNT,
        self_unordered_pair_count=EXPECTED_SELF_PAIR_COUNT,
        zero_pair_count=zero_pairs,
        gradient_support=len(gradient),
        gradient_digest=gradient_digest,
        k2_squared=k2_squared,
        k2_squared_digest=_fraction_digest(k2_squared),
        k2_numerator_digest=_integer_digest(k2_squared.numerator),
        k2_denominator_digest=_integer_digest(k2_squared.denominator),
        k2_numerator_bits=k2_squared.numerator.bit_length(),
        k2_denominator_bits=k2_squared.denominator.bit_length(),
        k2_upper=k2_upper,
        zero_mode_vanishes=zero == exact.ZERO_VECTOR,
        hermitian=hermitian,
        divergence_free=divergence_free,
        support_inside_complete_envelope=support_inside,
        replay_task_count=REPLAY_TASK_COUNT,
        replay_support=len(replay),
        replay_digest=replay_digest,
        replay_exact_equality=replay_equal,
        small_witness_support=len(witness),
        small_witness_digest=tail_generator._field_digest(witness),
        small_witness_full_equality=witness_equal,
        sample_modes=sample_modes,
        sample_direction_count=sample_count,
        sample_action_digest=sample_digest,
        lookup_stock_pairing_equal=sample_equal,
        literal_stock_guard_equal=literal_equal,
    )


@cache
def _quadratic_transfer(horizon: PositiveRational) -> QuadraticStretchingTransferLedger:
    _source_b63_certificate()
    source_tail = diagnostics._tail_certificate()
    dynamic_tail = b59._dynamic_tail(horizon)
    terms = tuple(source_tail.wiener[2][degree] * horizon**degree for degree in range(1, 5))
    a0 = source_tail.wiener[2][0]
    z1 = terms[0]
    z_ge2 = sum(terms[1:], start=Fraction())
    z_ge3 = sum(terms[2:], start=Fraction())
    z = z1 + z_ge2
    y = dynamic_tail.normalized_tail
    expansion_remainder = (
        6 * a0 * z_ge3 * y + 6 * z1 * z_ge2 * y + 3 * z_ge2**2 * y + 3 * (a0 + z) * y**2 + y**3
    )
    dilation = source_tail.common_dilation
    linear_transfer = (
        dilation**3 * (b60.K_S_UPPER + horizon * b63.K1_UPPER + horizon**2 * K2_UPPER) * y
    )
    nonlinear_transfer = dilation**6 * source_tail.lattice_constant * expansion_remainder
    return QuadraticStretchingTransferLedger.model_construct(
        horizon=horizon,
        a0=a0,
        z1=z1,
        z_ge2=z_ge2,
        z_ge3=z_ge3,
        z=z,
        y=y,
        expansion_remainder=expansion_remainder,
        linear_stretching_transfer=linear_transfer,
        nonlinear_stretching_transfer=nonlinear_transfer,
        total_stretching_transfer=linear_transfer + nonlinear_transfer,
        affine_stretching_transfer=b63._affine_transfer(horizon).total_stretching_transfer,
    )


def _transfer_errors(name: ChartName, time: PositiveRational) -> ErrorQuintet:
    previous = b63._transfer_errors(name, time)
    return (
        previous[0],
        previous[1],
        previous[2],
        _quadratic_transfer(time).total_stretching_transfer,
        previous[4],
    )


def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    physical_series = b59._physical_primitive_series(source.normalized_primitives)
    high = b59._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
    values = tuple(
        b59._add_intervals(
            b59._add_intervals(
                b59._polynomial_interval(series, domain),
                (-high_error, high_error),
            ),
            (-transfer_error, transfer_error),
        )
        for series, high_error, transfer_error in zip(
            physical_series,
            high,
            transfer,
            strict=True,
        )
    )
    return cast(PrimitiveIntervals, values)


def _diagnostic_slab(name: ChartName, domain: Interval) -> diagnostics.DiagnosticSlab:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, gamma = b59._diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=domain,
        high_remainders=b59._high_remainders(domain[1]),
        transfer_errors=_transfer_errors(name, domain[1]),
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=b59._p2_interval(primitives, source.cutoff),
    )


def _slab_is_positive(slab: diagnostics.DiagnosticSlab) -> bool:
    return all(
        (
            slab.primitives[1][0] > 0,
            slab.primitives[2][0] > 0,
            slab.primitives[3][0] > 0,
            slab.signal[0] > 0,
            slab.gamma[0] > 0,
            slab.p2[0] > 0,
        )
    )


def _rejection_has_only_high_h_failure(
    high: diagnostics.DiagnosticSlab,
    low: diagnostics.DiagnosticSlab,
) -> bool:
    high_other_signs = (
        high.primitives[1][0],
        high.primitives[2][0],
        high.primitives[3][0],
        high.signal[0],
        high.p2[0],
    )
    return all(value > 0 for value in high_other_signs) and (
        high.gamma[0] <= 0 < high.gamma[1] and _slab_is_positive(low)
    )


def _adaptive_slab(name: ChartName, domain: Interval) -> AdaptiveSlab:
    return AdaptiveSlab.model_construct(
        source_name=name,
        domain=domain,
        stretching_transfer=_quadratic_transfer(domain[1]),
        enclosure=_diagnostic_slab(name, domain),
    )


def _adaptive_chart(name: ChartName) -> AdaptiveChart:
    return AdaptiveChart(
        source_name=name,
        cutoff=b59._source_chart(name).cutoff,
        slabs=tuple(_adaptive_slab(name, domain) for domain in EXTENSION_SLABS),
    )


@cache
def _boundary_improvement() -> BoundaryImprovementLedger:
    source = _source_b63_certificate()
    domain = source.rejected_domain
    new_slabs = tuple(_adaptive_slab(name, domain) for name in CHART_NAMES)
    return BoundaryImprovementLedger.model_construct(
        domain=domain,
        old_t_lowers=cast(
            tuple[Rational, Rational],
            tuple(slab.enclosure.primitives[3][0] for slab in source.rejected_slabs),
        ),
        new_t_lowers=cast(
            tuple[PositiveRational, PositiveRational],
            tuple(slab.enclosure.primitives[3][0] for slab in new_slabs),
        ),
        old_stretching_transfer=source.rejected_slabs[
            0
        ].stretching_transfer.total_stretching_transfer,
        new_stretching_transfer=new_slabs[0].stretching_transfer.total_stretching_transfer,
    )


@cache
def _certificate_values() -> _CertificateValues:
    return _CertificateValues(
        boundary_improvement=_boundary_improvement(),
        charts=(_adaptive_chart("high"), _adaptive_chart("low")),
        rejected_slabs=(
            _adaptive_slab("high", REJECTED_EXTENSION),
            _adaptive_slab("low", REJECTED_EXTENSION),
        ),
    )


@cache
def _certificate() -> QuadraticStretchingTwoCutoffCertificate:
    source = _source_b63_certificate()
    values = _certificate_values()
    return QuadraticStretchingTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        quadratic_gradient=QuadraticGradientLedger.model_validate(
            _quadratic_gradient_values().model_dump()
        ),
        boundary_improvement=values.boundary_improvement,
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=values.charts,
        rejected_domain=REJECTED_EXTENSION,
        rejected_slabs=values.rejected_slabs,
        nonclaims=NONCLAIMS,
    )


def test_sealed_sources_and_full_exact_quadratic_covector_are_reconstructed() -> None:
    certificate = _certificate()
    ledger = certificate.quadratic_gradient

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert (ledger.c0_support, ledger.c1_support, ledger.c2_support) == EXPECTED_FIELD_SUPPORTS
    assert (ledger.c0_digest, ledger.c1_digest, ledger.c2_digest) == EXPECTED_FIELD_DIGESTS
    assert ledger.representative_count == EXPECTED_REPRESENTATIVE_COUNT
    assert ledger.direction_count == EXPECTED_DIRECTION_COUNT
    assert (ledger.mixed_pair_count, ledger.self_unordered_pair_count, ledger.zero_pair_count) == (
        EXPECTED_MIXED_PAIR_COUNT,
        EXPECTED_SELF_PAIR_COUNT,
        EXPECTED_ZERO_PAIR_COUNT,
    )
    assert (ledger.gradient_support, ledger.gradient_digest) == (
        EXPECTED_GRADIENT_SUPPORT,
        EXPECTED_GRADIENT_DIGEST,
    )
    assert ledger.k2_squared_digest == EXPECTED_K2_SQUARED_DIGEST
    assert ledger.k2_numerator_digest == EXPECTED_K2_NUMERATOR_DIGEST
    assert ledger.k2_denominator_digest == EXPECTED_K2_DENOMINATOR_DIGEST
    assert (ledger.k2_numerator_bits, ledger.k2_denominator_bits) == (
        EXPECTED_K2_NUMERATOR_BITS,
        EXPECTED_K2_DENOMINATOR_BITS,
    )
    assert ledger.k2_upper == K2_UPPER
    assert (K2_UPPER - 1) ** 2 < ledger.k2_squared < K2_UPPER**2
    assert all(
        (
            ledger.zero_mode_vanishes,
            ledger.hermitian,
            ledger.divergence_free,
            ledger.support_inside_complete_envelope,
        )
    )


def test_small_witness_replay_and_large_stock_actions_validate_direct_l2_covector() -> None:
    ledger = _quadratic_gradient_values()
    gradient, zero = _quadratic_gradient_with_zero()
    fields = _input_fields()
    directions = moving._directions(EXPECTED_SAMPLE_MODES)

    assert zero == exact.ZERO_VECTOR
    assert (ledger.replay_task_count, ledger.replay_support, ledger.replay_digest) == (
        REPLAY_TASK_COUNT,
        EXPECTED_GRADIENT_SUPPORT,
        EXPECTED_GRADIENT_DIGEST,
    )
    assert ledger.replay_exact_equality
    assert (ledger.small_witness_support, ledger.small_witness_digest) == (
        EXPECTED_WITNESS_SUPPORT,
        EXPECTED_WITNESS_DIGEST,
    )
    assert ledger.small_witness_full_equality
    assert ledger.sample_modes == EXPECTED_SAMPLE_MODES
    assert ledger.sample_direction_count == len(directions) == 24
    assert ledger.sample_action_digest == EXPECTED_SAMPLE_ACTION_DIGEST
    assert ledger.lookup_stock_pairing_equal
    assert ledger.literal_stock_guard_equal
    for direction in directions:
        action = _lookup_action(direction, fields)
        assert action == jet._l2_inner(gradient, direction)
        hilbert_direction = {
            mode: exact._vector_scale(
                value,
                (
                    1 + Fraction(exact._mode_squared(mode), tail_generator.COMMON_DILATION**2),
                    Fraction(),
                ),
            )
            for mode, value in direction.items()
        }
        assert action**2 <= ledger.k2_squared * jet._l2_inner(
            hilbert_direction,
            hilbert_direction,
        )


def test_quadratic_transfer_extracts_order_two_and_retains_b63_other_transfers() -> None:
    source_tail = diagnostics._tail_certificate()
    for domain in (*EXTENSION_SLABS, REJECTED_EXTENSION):
        transfer = _quadratic_transfer(domain[1])
        expected_remainder = (
            6 * transfer.a0 * transfer.z_ge3 * transfer.y
            + 6 * transfer.z1 * transfer.z_ge2 * transfer.y
            + 3 * transfer.z_ge2**2 * transfer.y
            + 3 * (transfer.a0 + transfer.z) * transfer.y**2
            + transfer.y**3
        )
        assert transfer.expansion_remainder == expected_remainder
        assert (
            transfer.linear_stretching_transfer
            == source_tail.common_dilation**3
            * (b60.K_S_UPPER + domain[1] * b63.K1_UPPER + domain[1] ** 2 * K2_UPPER)
            * transfer.y
        )
        assert transfer.nonlinear_stretching_transfer == (
            source_tail.common_dilation**6 * source_tail.lattice_constant * expected_remainder
        )
        assert transfer.total_stretching_transfer < transfer.affine_stretching_transfer
        for name in ("high", "low"):
            previous = b63._transfer_errors(name, domain[1])
            refined = _transfer_errors(name, domain[1])
            assert refined[:3] == previous[:3]
            assert refined[4] == previous[4]
            assert refined[3] == transfer.total_stretching_transfer


def test_old_boundary_improves_and_eight_slabs_join_b63_with_positive_margins() -> None:
    certificate = _certificate()

    assert max(certificate.boundary_improvement.old_t_lowers) <= 0
    assert min(certificate.boundary_improvement.new_t_lowers) > 0
    assert certificate.boundary_improvement.new_stretching_transfer < (
        certificate.boundary_improvement.old_stretching_transfer
    )
    assert certificate.previous_window == _source_b63_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert all(left[1] == right[0] for left, right in pairwise(EXTENSION_SLABS))
    assert certificate.common_window == COMMON_WINDOW
    for chart in certificate.charts:
        for slab in chart.slabs:
            assert slab.enclosure == _diagnostic_slab(chart.source_name, slab.domain)
            assert _slab_is_positive(slab.enclosure)
        final = chart.slabs[-1].enclosure
        assert all(
            value > 0
            for value in (
                final.primitives[1][0],
                final.primitives[2][0],
                final.primitives[3][0],
                final.signal[0],
                final.gamma[0],
                final.p2[0],
            )
        )


def test_rejected_extension_has_only_high_h_gamma_enclosure_failure() -> None:
    certificate = _certificate()
    high, low = certificate.rejected_slabs

    assert high.domain == low.domain == REJECTED_EXTENSION
    assert _rejection_has_only_high_h_failure(high.enclosure, low.enclosure)
    assert high.enclosure.gamma[0] <= 0 < high.enclosure.gamma[1]
    assert _slab_is_positive(low.enclosure)
    assert "the rejected extension is enclosure insufficiency, not an opposite-sign theorem" in (
        certificate.nonclaims
    )
    assert "no sub-picosecond optimality claim" in certificate.nonclaims


def test_synchronized_source_gradient_transfer_schedule_slab_and_scope_forgeries_fail() -> None:
    certificate = _certificate()

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b63_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        QuadraticStretchingTwoCutoffCertificate.model_validate(source_forgery)

    gradient_forgery = certificate.quadratic_gradient.model_dump()
    gradient_forgery["k2_squared"] = certificate.quadratic_gradient.k2_squared + Fraction(1)
    gradient_forgery["k2_squared_digest"] = _fraction_digest(gradient_forgery["k2_squared"])
    gradient_forgery["k2_numerator_digest"] = _integer_digest(
        gradient_forgery["k2_squared"].numerator
    )
    gradient_forgery["k2_denominator_digest"] = _integer_digest(
        gradient_forgery["k2_squared"].denominator
    )
    with pytest.raises(ValidationError, match="gradient ledger"):
        QuadraticGradientLedger.model_validate(gradient_forgery)

    transfer_forgery = certificate.charts[0].slabs[0].stretching_transfer.model_dump()
    transfer_forgery["linear_stretching_transfer"] = certificate.charts[0].slabs[
        0
    ].stretching_transfer.linear_stretching_transfer + Fraction(1)
    transfer_forgery["total_stretching_transfer"] = certificate.charts[0].slabs[
        0
    ].stretching_transfer.total_stretching_transfer + Fraction(1)
    with pytest.raises(ValidationError, match="stretching transfer"):
        QuadraticStretchingTransferLedger.model_validate(transfer_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = (
        *certificate.extension_slabs[:-1],
        (certificate.extension_slabs[-1][0], 2_158_283 * PICOSECOND),
    )
    schedule_forgery["extension_window"] = (
        certificate.extension_window[0],
        2_158_283 * PICOSECOND,
    )
    schedule_forgery["common_window"] = (
        certificate.common_window[0],
        2_158_283 * PICOSECOND,
    )
    with pytest.raises(ValidationError, match="schedule, or boundary"):
        QuadraticStretchingTwoCutoffCertificate.model_validate(schedule_forgery)

    slab_forgery = certificate.model_dump()
    forged_chart = certificate.charts[0].model_dump()
    forged_slab = certificate.charts[0].slabs[-1].model_dump()
    forged_enclosure = certificate.charts[0].slabs[-1].enclosure.model_dump()
    forged_primitives = list(certificate.charts[0].slabs[-1].enclosure.primitives)
    forged_primitives[3] = (
        forged_primitives[3][0] + Fraction(1),
        forged_primitives[3][1] + Fraction(1),
    )
    forged_enclosure["primitives"] = tuple(forged_primitives)
    forged_enclosure["signal"], forged_enclosure["gamma"] = b59._diagnostic_intervals(
        cast(PrimitiveIntervals, tuple(forged_primitives))
    )
    forged_enclosure["p2"] = b59._p2_interval(
        cast(PrimitiveIntervals, tuple(forged_primitives)),
        certificate.charts[0].cutoff,
    )
    forged_slab["enclosure"] = forged_enclosure
    forged_chart["slabs"] = (*forged_chart["slabs"][:-1], forged_slab)
    slab_forgery["charts"] = (forged_chart, certificate.charts[1].model_dump())
    with pytest.raises(ValidationError, match="independently reconstructed"):
        QuadraticStretchingTwoCutoffCertificate.model_validate(slab_forgery)

    rejection_forgery = certificate.model_dump()
    forged_rejection = certificate.rejected_slabs[0].model_dump()
    forged_rejection_enclosure = certificate.rejected_slabs[0].enclosure.model_dump()
    forged_rejection_primitives = list(certificate.rejected_slabs[0].enclosure.primitives)
    forged_rejection_primitives[4] = (
        forged_rejection_primitives[4][0] + Fraction(1),
        forged_rejection_primitives[4][1] + Fraction(1),
    )
    forged_rejection_enclosure["primitives"] = tuple(forged_rejection_primitives)
    forged_rejection_enclosure["signal"], forged_rejection_enclosure["gamma"] = (
        b59._diagnostic_intervals(cast(PrimitiveIntervals, tuple(forged_rejection_primitives)))
    )
    forged_rejection_enclosure["p2"] = b59._p2_interval(
        cast(PrimitiveIntervals, tuple(forged_rejection_primitives)),
        certificate.rejected_slabs[0].enclosure.cutoff,
    )
    forged_rejection["enclosure"] = forged_rejection_enclosure
    rejection_forgery["rejected_slabs"] = (
        forged_rejection,
        certificate.rejected_slabs[1].model_dump(),
    )
    with pytest.raises(ValidationError, match="independently reconstructed"):
        QuadraticStretchingTwoCutoffCertificate.model_validate(rejection_forgery)

    scope_forgery = certificate.model_dump()
    scope_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="theorem boundary"):
        QuadraticStretchingTwoCutoffCertificate.model_validate(scope_forgery)


def test_proof_records_quadratic_stretching_result_and_exact_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "direct L2 covector",
        "76,722 signed nonzero modes",
        "091cc687022fdcb49773e4ed8427cf834006596596cb55382ab933dbb27a2f07",
        "055c1a55fb3a8a4b23b35f8fbf05fb6d8ef80bdd53921701967afcbbc51f468c",
        "1,204,482,949,799,544,753",
        "191-task second partition",
        "24 large-field directions",
        "[2e-9,2.158282e-6]",
        "both cutoffs",
        "`X`, `P`, `T`, `G`, `H_gamma`, and P2",
        "Only the high-cutoff `H_gamma`",
        "enclosure insufficiency",
        "not an opposite-sign theorem",
        "no `Gamma=1` crossing",
        "no recurrence",
        "no open-ball theorem",
        "no P1 estimate",
        "no arbitrary-data continuation",
        "no sub-picosecond optimality",
        "no global regularity",
        "Clay problem",
    )

    for phrase in required_phrases:
        assert phrase in proof, phrase
