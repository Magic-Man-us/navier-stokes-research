from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))

import test_b96_first_picard_entry_frontier as b96  # noqa: E402

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Rational = Fraction
type Mode = b96.Mode
type ExactVector = b96.ExactVector
type ExactField = b96.ExactField
type RawRateKey = tuple[Mode, int]
type RawRateGroups = dict[RawRateKey, ExactVector]
type SymbolicKey = tuple[Mode, int, int]
type SymbolicField = dict[SymbolicKey, ExactVector]
type GradeCounts = tuple[tuple[int, PositiveInteger], ...]
type DegreeCounts = tuple[tuple[NonnegativeInteger, PositiveInteger], ...]
type HorizontalShift = tuple[int, int]
type HorizontalShifts = tuple[HorizontalShift, ...]
type InitialField = dict[Mode, ExactVector]

exact = b96.exact  # type: ignore[attr-defined]

SCHEMA_VERSION: Literal["b116-first-picard-defect-support-v1"] = (
    "b116-first-picard-defect-support-v1"
)
TIME_HORIZON = Fraction(1, 2_500_000)
HORIZONTAL_CUTOFF = 77_910
HORIZONTAL_CUTOFF_SQUARED = HORIZONTAL_CUTOFF**2
REQUESTED_VERTICAL_CUTOFF = 448_292
EMPTY_FIELD_DIGEST: Digest = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "56f314407f41326a7d79d53be8c8ee596d4af9479656723e70d8af1257b79594"
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b116-first-picard-defect-support.md",
        "eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266",
    ),
    (
        "proofs/b96-first-picard-entry-frontier.md",
        "c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4",
    ),
    (
        "tests/test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    (
        "research/b96-final-certificate-review.md",
        "d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a",
    ),
    (
        "proofs/b106-intermediate-handoff-frontier.md",
        "22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea",
    ),
    (
        "tests/test_b106_intermediate_handoff_frontier.py",
        "994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6",
    ),
    (
        "research/b106-final-certificate-review.md",
        "b4b31467db9a0e913e28d8ecccac2d237fb8d9cd1db88ec2fe2004651210ae07",
    ),
    (
        "proofs/b114-anisotropic-vertical-portal.md",
        "d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf",
    ),
    (
        "tests/test_b114_anisotropic_vertical_portal.py",
        "2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6",
    ),
    (
        "research/b114-anisotropic-vertical-portal-review.md",
        "8fa933079ac10cd7f340c39366c9a33012d07eed5f86ef9d19dc10defc6f74c4",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no bound for the base shell E_448292",
    "no high-horizontal forward, return, or B109 memory bound",
    "no bound for the state-dependent nonlinear correction Q(w,w)",
    "no claim that every symbolic-support mode is nonzero at every individual time",
    "no B106 endpoint box, B95 entry, continuation, trajectory, or Clay claim",
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SupportLedger(FrozenModel):
    name: NonemptyText
    symbolic_row_count: PositiveInteger
    spatial_mode_count: PositiveInteger
    grade_counts: GradeCounts
    degree_counts: DegreeCounts
    distinct_rate_count: PositiveInteger
    minimum_rate: PositiveInteger
    maximum_rate: PositiveInteger
    horizontal_mode_count: PositiveInteger
    horizontal_mean_mode_count: NonnegativeInteger
    maximum_horizontal_squared: NonnegativeInteger
    support_digest: Digest
    row_digest: Digest

    @model_validator(mode="after")
    def reconstructs_internal_counts(self) -> Self:
        if sum(count for _, count in self.grade_counts) != self.spatial_mode_count:
            raise ValueError("the spatial grade partition drifted")
        if sum(count for _, count in self.degree_counts) != self.symbolic_row_count:
            raise ValueError("the polynomial-degree partition drifted")
        if self.minimum_rate > self.maximum_rate:
            raise ValueError("the exact rate interval is reversed")
        if self.horizontal_mean_mode_count > self.spatial_mode_count:
            raise ValueError("the horizontal-mean count exceeds spatial support")
        return self


EXPECTED_LEDGERS: tuple[SupportLedger, ...] = (
    SupportLedger(
        name="H",
        symbolic_row_count=44,
        spatial_mode_count=44,
        grade_counts=((-2, 1), (-1, 1), (0, 40), (1, 1), (2, 1)),
        degree_counts=((0, 44),),
        distinct_rate_count=6,
        minimum_rate=1,
        maximum_rate=1_254_970_340,
        horizontal_mode_count=41,
        horizontal_mean_mode_count=4,
        maximum_horizontal_squared=1_254_970_340,
        support_digest="a60f8e693bf1532e671de66dbffeebb9e551a759e828e7e1888b35842b911109",
        row_digest="e58e6df72b46765d6b68aad3933d59d0071ea11f95ab8e550ac78fb3ced73bc0",
    ),
    SupportLedger(
        name="D1",
        symbolic_row_count=1_092,
        spatial_mode_count=622,
        grade_counts=((-2, 40), (-1, 40), (0, 462), (1, 40), (2, 40)),
        degree_counts=((0, 932), (1, 160)),
        distinct_rate_count=135,
        minimum_rate=15_223_013,
        maximum_rate=2_431_226_564,
        horizontal_mode_count=494,
        horizontal_mean_mode_count=0,
        maximum_horizontal_squared=2_431_226_564,
        support_digest="01dcbdc6122de9a4234033bb61be89ed13636f7136b7e9a48efc014981a98b88",
        row_digest="9751bdb5a8b9d94cff23776b492464d9fc3e6b802ee92a5c1e0e7c9761f5af4e",
    ),
    SupportLedger(
        name="a=H+D1",
        symbolic_row_count=1_128,
        spatial_mode_count=658,
        grade_counts=((-2, 41), (-1, 41), (0, 494), (1, 41), (2, 41)),
        degree_counts=((0, 968), (1, 160)),
        distinct_rate_count=139,
        minimum_rate=1,
        maximum_rate=2_431_226_564,
        horizontal_mode_count=495,
        horizontal_mean_mode_count=4,
        maximum_horizontal_squared=2_431_226_564,
        support_digest="81457186c74cf927d150a41db8fa6ee09f415952eeac07ecd2abf499eef735cb",
        row_digest="8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d",
    ),
    SupportLedger(
        name="Q(H,D1)+Q(D1,H)",
        symbolic_row_count=22_348,
        spatial_mode_count=7_478,
        grade_counts=(
            (-4, 40),
            (-3, 40),
            (-2, 739),
            (-1, 739),
            (0, 4_362),
            (1, 739),
            (2, 739),
            (3, 40),
            (4, 40),
        ),
        degree_counts=((0, 18_956), (1, 3_392)),
        distinct_rate_count=552,
        minimum_rate=15_223_014,
        maximum_rate=2_624_298_924,
        horizontal_mode_count=4_517,
        horizontal_mean_mode_count=4,
        maximum_horizontal_squared=5_019_881_360,
        support_digest="fcb5f77d7940cfe90c95f54867371daaab98cb348497d53b00a3c26023f3346c",
        row_digest="fc6e9aa5a647e0c593bc71bfd3f02bf8ed62d8542b848859e9c55865d83113b8",
    ),
    SupportLedger(
        name="Q(D1,D1)",
        symbolic_row_count=227_010,
        spatial_mode_count=48_114,
        grade_counts=(
            (-4, 706),
            (-3, 722),
            (-2, 7_211),
            (-1, 7_217),
            (0, 16_402),
            (1, 7_217),
            (2, 7_211),
            (3, 722),
            (4, 706),
        ),
        degree_counts=((0, 113_614), (1, 106_152), (2, 7_244)),
        distinct_rate_count=2_672,
        minimum_rate=63_491_104,
        maximum_rate=3_686_196_908,
        horizontal_mode_count=19_465,
        horizontal_mean_mode_count=4,
        maximum_horizontal_squared=7_179_321_448,
        support_digest="6042108d2f9271d85e1415da7dbfefa191cd161e11289e436d689170befd0df5",
        row_digest="6bcbadaa28bab0022268c2baa20dd7a47040af6b36fa6fdb39f0f5d0b009089f",
    ),
    SupportLedger(
        name="g",
        symbolic_row_count=246_460,
        spatial_mode_count=48_828,
        grade_counts=(
            (-4, 728),
            (-3, 738),
            (-2, 7_217),
            (-1, 7_217),
            (0, 17_028),
            (1, 7_217),
            (2, 7_217),
            (3, 738),
            (4, 728),
        ),
        degree_counts=((0, 130_824), (1, 108_392), (2, 7_244)),
        distinct_rate_count=3_122,
        minimum_rate=15_223_014,
        maximum_rate=3_686_196_908,
        horizontal_mode_count=19_465,
        horizontal_mean_mode_count=4,
        maximum_horizontal_squared=7_179_321_448,
        support_digest="556caa8d0c7daa6fcddfdc7b506b04390cafced1ad0f69841b8de2bd7bf00903",
        row_digest="c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b",
    ),
    SupportLedger(
        name="P_low g",
        symbolic_row_count=245_652,
        spatial_mode_count=48_508,
        grade_counts=(
            (-4, 728),
            (-3, 738),
            (-2, 7_137),
            (-1, 7_137),
            (0, 17_028),
            (1, 7_137),
            (2, 7_137),
            (3, 738),
            (4, 728),
        ),
        degree_counts=((0, 130_824), (1, 107_584), (2, 7_244)),
        distinct_rate_count=3_122,
        minimum_rate=15_223_014,
        maximum_rate=3_686_196_908,
        horizontal_mode_count=19_385,
        horizontal_mean_mode_count=4,
        maximum_horizontal_squared=6_062_472_104,
        support_digest="d6eeef9f6df5c3d1af14ccad2524f5a799a47aaadfc104ceda3b8171f1f157dd",
        row_digest="30a5c4557911133add7164daf1232eb197d905ed0d2f77196175febff338e361",
    ),
    SupportLedger(
        name="P_high g",
        symbolic_row_count=808,
        spatial_mode_count=320,
        grade_counts=((-2, 80), (-1, 80), (1, 80), (2, 80)),
        degree_counts=((1, 808),),
        distinct_rate_count=28,
        minimum_rate=2_703_013_041,
        maximum_rate=3_686_196_908,
        horizontal_mode_count=80,
        horizontal_mean_mode_count=0,
        maximum_horizontal_squared=7_179_321_448,
        support_digest="2c52c9f78740daa6342e86d94e8fdc3d89d8b9a340dfc1512b77b58893dc1cf9",
        row_digest="87ddf821ed663729d02cce0d2d2252f3a7d1baa4b75a699ae79de5106f43861b",
    ),
)


class DefectSupportFacts(FrozenModel):
    schema_version: Literal["b116-first-picard-defect-support-v1"]
    source_lock_count: Literal[10]
    source_lock_digest: Digest
    time_horizon: Rational
    horizontal_cutoff: Literal[77_910]
    requested_vertical_cutoff: Literal[448_292]
    launch_count: Literal[44]
    launch_digest: Digest
    raw_rate_group_count: Literal[630]
    raw_rate_group_digest: Digest
    resonant_rate_group_count: Literal[160]
    ledgers: tuple[SupportLedger, ...]
    identity_remainder_row_count: Literal[0]
    d1_initial_mode_count: Literal[0]
    d1_initial_digest: Digest
    defect_initial_mode_count: Literal[0]
    defect_initial_digest: Digest
    q3_symbolically_nonempty: Literal[True]
    q3_spatial_mode_count: Literal[1_456]
    q4_symbolically_zero: Literal[True]
    q448292_symbolically_zero: Literal[True]
    center_all_low_horizontal: Literal[True]
    center_horizontal_shift_count: Literal[495]
    center_nonzero_horizontal_shift_count: Literal[494]
    center_horizontal_shift_digest: Digest
    center_nonzero_horizontal_shift_digest: Digest
    initial_mismatch_zero: Literal[True]
    quantization_source_present: Literal[False]
    time_enclosure_source_present: Literal[False]
    nonlinear_correction_is_prescribed: Literal[False]
    high_horizontal_portal_closed: Literal[False]
    nonclaims: tuple[NonemptyText, ...]


class DefectSupportCertificate(DefectSupportFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_exact_scope(self) -> Self:
        if self.source_lock_digest != _canonical_digest(SOURCE_LOCKS):
            raise ValueError("the source-lock ledger drifted")
        if self.time_horizon != TIME_HORIZON:
            raise ValueError("the B106 time horizon drifted")
        if self.launch_digest != b96.LAUNCH_FIELD_DIGEST:
            raise ValueError("the B96 launch digest drifted")
        if self.raw_rate_group_digest != b96.RATE_GROUP_DIGEST:
            raise ValueError("the B96 D1 rate-group digest drifted")
        if self.ledgers != EXPECTED_LEDGERS:
            raise ValueError("an exact symbolic support ledger drifted")
        if self.d1_initial_digest != EMPTY_FIELD_DIGEST:
            raise ValueError("D1 acquired a nonzero initial value")
        if self.defect_initial_digest != EMPTY_FIELD_DIGEST:
            raise ValueError("the center defect acquired a nonzero initial value")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B116 truth boundary drifted")
        if self.mathematical_digest != _mathematical_digest(self):
            raise ValueError("the mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B116 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_digest(value: object) -> Digest:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _verify_source_locks() -> None:
    observed = tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    )
    if observed != SOURCE_LOCKS:
        raise ValueError("one or more B116 source locks drifted")


def _fraction_text(value: Rational) -> str:
    return f"{value.numerator}/{value.denominator}"


def _vector_scale(value: ExactVector, scalar: Rational) -> ExactVector:
    return tuple(exact._gaussian_scale(component, scalar) for component in value)


def _add_symbolic(table: SymbolicField, key: SymbolicKey, value: ExactVector) -> None:
    combined = exact._vector_add(table.get(key, exact.ZERO_VECTOR), value)
    if combined == exact.ZERO_VECTOR:
        table.pop(key, None)
    else:
        table[key] = combined


def _add_initial(table: InitialField, mode: Mode, value: ExactVector) -> None:
    combined = exact._vector_add(table.get(mode, exact.ZERO_VECTOR), value)
    if combined == exact.ZERO_VECTOR:
        table.pop(mode, None)
    else:
        table[mode] = combined


def _symbolic_center(
    launch: ExactField, groups: RawRateGroups
) -> tuple[SymbolicField, SymbolicField, SymbolicField]:
    heat: SymbolicField = {}
    d1: SymbolicField = {}
    for mode, value in launch.items():
        _add_symbolic(heat, (mode, exact._mode_squared(mode), 0), value)
    for (mode, input_rate), value in groups.items():
        output_rate = exact._mode_squared(mode)
        if output_rate == input_rate:
            _add_symbolic(d1, (mode, output_rate, 1), value)
            continue
        factor = Fraction(1, output_rate - input_rate)
        _add_symbolic(d1, (mode, input_rate, 0), _vector_scale(value, factor))
        _add_symbolic(d1, (mode, output_rate, 0), _vector_scale(value, -factor))
    center = dict(heat)
    for key, value in d1.items():
        _add_symbolic(center, key, value)
    return heat, d1, center


def _bilinear(left: SymbolicField, right: SymbolicField) -> SymbolicField:
    result: SymbolicField = {}
    right_curl = {
        key: exact._vector_scale(
            exact._vector_cross(exact._mode_vector(key[0]), value),
            exact.IMAGINARY_UNIT,
        )
        for key, value in right.items()
    }
    for (left_mode, left_rate, left_degree), left_value in left.items():
        for (right_mode, right_rate, right_degree), right_value in right_curl.items():
            output_mode = exact._add_modes(left_mode, right_mode)
            projected = exact._project_mode(
                output_mode,
                exact._vector_cross(left_value, right_value),
            )
            if projected == exact.ZERO_VECTOR:
                continue
            _add_symbolic(
                result,
                (output_mode, left_rate + right_rate, left_degree + right_degree),
                projected,
            )
    return result


def _field_add(left: SymbolicField, right: SymbolicField) -> SymbolicField:
    result = dict(left)
    for key, value in right.items():
        _add_symbolic(result, key, value)
    return result


def _field_subtract(left: SymbolicField, right: SymbolicField) -> SymbolicField:
    result = dict(left)
    for key, value in right.items():
        _add_symbolic(result, key, _vector_scale(value, Fraction(-1)))
    return result


def _spatial_modes(field: SymbolicField) -> set[Mode]:
    return {mode for mode, _, _ in field}


def _row_digest(field: SymbolicField) -> Digest:
    rows: list[object] = []
    for (mode, rate, degree), value in sorted(field.items()):
        components = [
            [
                [component[0].numerator, component[0].denominator],
                [component[1].numerator, component[1].denominator],
            ]
            for component in value
        ]
        rows.append([list(mode), rate, degree, components])
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def _support_digest(field: SymbolicField) -> Digest:
    modes = [list(mode) for mode in sorted(_spatial_modes(field))]
    return hashlib.sha256(json.dumps(modes, separators=(",", ":")).encode()).hexdigest()


def _ledger(name: NonemptyText, field: SymbolicField) -> SupportLedger:
    modes = _spatial_modes(field)
    rates = {rate for _, rate, _ in field}
    horizontal_modes = Counter(mode[:2] for mode in modes)
    return SupportLedger(
        name=name,
        symbolic_row_count=len(field),
        spatial_mode_count=len(modes),
        grade_counts=tuple(sorted(Counter(mode[2] for mode in modes).items())),
        degree_counts=tuple(sorted(Counter(degree for _, _, degree in field).items())),
        distinct_rate_count=len(rates),
        minimum_rate=min(rates),
        maximum_rate=max(rates),
        horizontal_mode_count=len(horizontal_modes),
        horizontal_mean_mode_count=horizontal_modes.get((0, 0), 0),
        maximum_horizontal_squared=max(mode[0] ** 2 + mode[1] ** 2 for mode in modes),
        support_digest=_support_digest(field),
        row_digest=_row_digest(field),
    )


def _evaluate_at_zero(field: SymbolicField) -> InitialField:
    result: InitialField = {}
    for (mode, _, degree), value in field.items():
        if degree == 0:
            _add_initial(result, mode, value)
    return result


def _is_hermitian(field: SymbolicField) -> bool:
    for (mode, rate, degree), value in field.items():
        negative_mode = exact._negate_mode(mode)
        if field.get((negative_mode, rate, degree)) != exact._vector_conjugate(value):
            return False
    return True


def _is_transverse(field: SymbolicField) -> bool:
    return all(
        exact._vector_dot(exact._mode_vector(mode), value) == exact.ZERO_GAUSSIAN
        for (mode, _, _), value in field.items()
    )


def _horizontal_shift_digest(shifts: HorizontalShifts) -> Digest:
    return hashlib.sha256(json.dumps(shifts, separators=(",", ":")).encode()).hexdigest()


def _ledger_payload(ledger: SupportLedger) -> tuple[object, ...]:
    return (
        ledger.name,
        ledger.symbolic_row_count,
        ledger.spatial_mode_count,
        ledger.grade_counts,
        ledger.degree_counts,
        ledger.distinct_rate_count,
        ledger.minimum_rate,
        ledger.maximum_rate,
        ledger.horizontal_mode_count,
        ledger.horizontal_mean_mode_count,
        ledger.maximum_horizontal_squared,
        ledger.support_digest,
        ledger.row_digest,
    )


def _mathematical_digest(certificate: DefectSupportFacts) -> Digest:
    payload = (
        certificate.schema_version,
        certificate.source_lock_digest,
        _fraction_text(certificate.time_horizon),
        certificate.horizontal_cutoff,
        certificate.requested_vertical_cutoff,
        certificate.launch_count,
        certificate.launch_digest,
        certificate.raw_rate_group_count,
        certificate.raw_rate_group_digest,
        certificate.resonant_rate_group_count,
        tuple(_ledger_payload(ledger) for ledger in certificate.ledgers),
        certificate.identity_remainder_row_count,
        certificate.d1_initial_mode_count,
        certificate.d1_initial_digest,
        certificate.defect_initial_mode_count,
        certificate.defect_initial_digest,
        certificate.q3_symbolically_nonempty,
        certificate.q3_spatial_mode_count,
        certificate.q4_symbolically_zero,
        certificate.q448292_symbolically_zero,
        certificate.center_all_low_horizontal,
        certificate.center_horizontal_shift_count,
        certificate.center_nonzero_horizontal_shift_count,
        certificate.center_horizontal_shift_digest,
        certificate.center_nonzero_horizontal_shift_digest,
        certificate.initial_mismatch_zero,
        certificate.quantization_source_present,
        certificate.time_enclosure_source_present,
        certificate.nonlinear_correction_is_prescribed,
        certificate.high_horizontal_portal_closed,
        certificate.nonclaims,
    )
    return _canonical_digest(payload)


def _build_payload() -> dict[str, object]:
    _verify_source_locks()
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    if len(launch) != 44 or b96._field_digest(launch) != b96.LAUNCH_FIELD_DIGEST:
        raise ValueError("the B96 launch reconstruction drifted")
    if len(groups) != 630 or b96._rate_group_digest(groups) != b96.RATE_GROUP_DIGEST:
        raise ValueError("the B96 rate-group reconstruction drifted")

    resonant_count = sum(exact._mode_squared(mode) == input_rate for mode, input_rate in groups)
    heat, d1, center = _symbolic_center(launch, groups)
    heat_d1 = _bilinear(heat, d1)
    d1_heat = _bilinear(d1, heat)
    cross = _field_add(heat_d1, d1_heat)
    d1_d1 = _bilinear(d1, d1)
    defect = _field_add(cross, d1_d1)
    direct_defect = _field_subtract(_bilinear(center, center), _bilinear(heat, heat))
    identity_remainder = _field_subtract(direct_defect, defect)
    if identity_remainder:
        raise ValueError("the exact center-defect identity failed")
    if (0, 0, 0) in _spatial_modes(defect):
        raise ValueError("the center defect acquired a mean mode")
    if not _is_hermitian(defect) or not _is_transverse(defect):
        raise ValueError("the center defect lost its Fourier field invariants")

    defect_low = {
        key: value
        for key, value in defect.items()
        if key[0][0] ** 2 + key[0][1] ** 2 < HORIZONTAL_CUTOFF_SQUARED
    }
    defect_high = {
        key: value
        for key, value in defect.items()
        if key[0][0] ** 2 + key[0][1] ** 2 >= HORIZONTAL_CUTOFF_SQUARED
    }
    if _field_add(defect_low, defect_high) != defect:
        raise ValueError("the strict horizontal partition is not exhaustive")

    d1_initial = _evaluate_at_zero(d1)
    defect_initial = _evaluate_at_zero(defect)
    center_initial = _evaluate_at_zero(center)
    if d1_initial or defect_initial or center_initial != launch:
        raise ValueError("the zero-initial correction identity failed")

    q3 = {key: value for key, value in defect.items() if abs(key[0][2]) > 3}
    q4 = {key: value for key, value in defect.items() if abs(key[0][2]) > 4}
    q_requested = {
        key: value for key, value in defect.items() if abs(key[0][2]) > REQUESTED_VERTICAL_CUTOFF
    }
    if not q3 or q4 or q_requested:
        raise ValueError("the exact vertical support threshold drifted")

    center_modes = _spatial_modes(center)
    center_shifts = tuple(sorted({mode[:2] for mode in center_modes}))
    nonzero_center_shifts = tuple(shift for shift in center_shifts if shift != (0, 0))
    center_all_low = all(
        shift[0] ** 2 + shift[1] ** 2 < HORIZONTAL_CUTOFF_SQUARED for shift in center_shifts
    )
    ledgers = (
        _ledger("H", heat),
        _ledger("D1", d1),
        _ledger("a=H+D1", center),
        _ledger("Q(H,D1)+Q(D1,H)", cross),
        _ledger("Q(D1,D1)", d1_d1),
        _ledger("g", defect),
        _ledger("P_low g", defect_low),
        _ledger("P_high g", defect_high),
    )
    if ledgers != EXPECTED_LEDGERS:
        raise ValueError("one or more exact symbolic ledgers drifted")

    payload_items: tuple[tuple[str, object], ...] = (
        ("schema_version", SCHEMA_VERSION),
        ("source_lock_count", len(SOURCE_LOCKS)),
        ("source_lock_digest", _canonical_digest(SOURCE_LOCKS)),
        ("time_horizon", TIME_HORIZON),
        ("horizontal_cutoff", HORIZONTAL_CUTOFF),
        ("requested_vertical_cutoff", REQUESTED_VERTICAL_CUTOFF),
        ("launch_count", len(launch)),
        ("launch_digest", b96._field_digest(launch)),
        ("raw_rate_group_count", len(groups)),
        ("raw_rate_group_digest", b96._rate_group_digest(groups)),
        ("resonant_rate_group_count", resonant_count),
        ("ledgers", ledgers),
        ("identity_remainder_row_count", len(identity_remainder)),
        ("d1_initial_mode_count", len(d1_initial)),
        ("d1_initial_digest", b96._field_digest(d1_initial)),
        ("defect_initial_mode_count", len(defect_initial)),
        ("defect_initial_digest", b96._field_digest(defect_initial)),
        ("q3_symbolically_nonempty", bool(q3)),
        ("q3_spatial_mode_count", len(_spatial_modes(q3))),
        ("q4_symbolically_zero", not q4),
        ("q448292_symbolically_zero", not q_requested),
        ("center_all_low_horizontal", center_all_low),
        ("center_horizontal_shift_count", len(center_shifts)),
        ("center_nonzero_horizontal_shift_count", len(nonzero_center_shifts)),
        ("center_horizontal_shift_digest", _horizontal_shift_digest(center_shifts)),
        (
            "center_nonzero_horizontal_shift_digest",
            _horizontal_shift_digest(nonzero_center_shifts),
        ),
        ("initial_mismatch_zero", center_initial == launch),
        ("quantization_source_present", False),
        ("time_enclosure_source_present", False),
        ("nonlinear_correction_is_prescribed", False),
        ("high_horizontal_portal_closed", False),
        ("nonclaims", NONCLAIMS),
    )
    facts = DefectSupportFacts.model_validate(dict(payload_items))
    payload = dict(payload_items)
    payload["mathematical_digest"] = _mathematical_digest(facts)
    return payload


@cache
def build_certificate() -> DefectSupportCertificate:
    return DefectSupportCertificate.model_validate(_build_payload())


def test_exact_first_picard_defect_support_certificate_passes() -> None:
    certificate = build_certificate()
    assert certificate.q3_symbolically_nonempty
    assert certificate.q4_symbolically_zero
    assert certificate.q448292_symbolically_zero
    assert certificate.ledgers[5].grade_counts[0] == (-4, 728)
    assert certificate.ledgers[5].grade_counts[-1] == (4, 728)


def test_initial_and_horizontal_source_ownership_is_exact() -> None:
    certificate = build_certificate()
    assert certificate.initial_mismatch_zero
    assert not certificate.quantization_source_present
    assert not certificate.time_enclosure_source_present
    assert certificate.ledgers[7].spatial_mode_count == 320
    assert not certificate.high_horizontal_portal_closed
    assert not certificate.nonlinear_correction_is_prescribed


def test_resonant_branch_and_missing_group_forgery_are_detected() -> None:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    _, d1, _ = _symbolic_center(launch, groups)
    resonant_keys = {
        (mode, input_rate, 1)
        for mode, input_rate in groups
        if exact._mode_squared(mode) == input_rate
    }
    assert len(resonant_keys) == 160
    assert resonant_keys <= set(d1)

    forged_groups = dict(groups)
    forged_groups.pop(next(iter(sorted(forged_groups))))
    _, forged_d1, _ = _symbolic_center(launch, forged_groups)
    assert _row_digest(forged_d1) != EXPECTED_LEDGERS[1].row_digest


def test_certificate_round_trip_and_proof_lock() -> None:
    certificate = build_certificate()
    round_trip = DefectSupportCertificate.model_validate_json(certificate.model_dump_json())
    assert round_trip == certificate
    assert _sha256(REPOSITORY_ROOT / SOURCE_LOCKS[0][0]) == SOURCE_LOCKS[0][1]
    schema = DefectSupportCertificate.model_json_schema()
    assert schema["additionalProperties"] is False


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("source_lock_digest", "0" * 64),
        ("resonant_rate_group_count", 159),
        ("identity_remainder_row_count", 1),
        ("d1_initial_mode_count", 1),
        ("q3_symbolically_nonempty", False),
        ("q4_symbolically_zero", False),
        ("q448292_symbolically_zero", False),
        ("center_nonzero_horizontal_shift_count", 493),
        ("quantization_source_present", True),
        ("nonlinear_correction_is_prescribed", True),
        ("high_horizontal_portal_closed", True),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_top_level_mutations(field: str, replacement: object) -> None:
    payload = build_certificate().model_dump()
    payload[field] = replacement
    with pytest.raises(ValidationError):
        DefectSupportCertificate.model_validate(payload)


@pytest.mark.parametrize("ledger_index", range(len(EXPECTED_LEDGERS)))
def test_certificate_rejects_every_ledger_mutation(ledger_index: int) -> None:
    payload = build_certificate().model_dump()
    ledgers = list(payload["ledgers"])
    ledger = dict(ledgers[ledger_index])
    ledger["row_digest"] = "0" * 64
    ledgers[ledger_index] = ledger
    payload["ledgers"] = tuple(ledgers)
    with pytest.raises(ValidationError):
        DefectSupportCertificate.model_validate(payload)
