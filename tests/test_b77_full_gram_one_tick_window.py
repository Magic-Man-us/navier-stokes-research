from __future__ import annotations

import hashlib
import math
import multiprocessing as mp
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b60_hilbert_stretching_transfer_window as b60
import test_b63_affine_stretching_two_cutoff_window as b63
import test_b64_quadratic_stretching_two_cutoff_window as b64
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b67_cubic_stretching_two_cutoff_window as b67
import test_b75_local_tube_window as b75
import test_b76_mean_zero_multiplier_gap_window as b76
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NegativeRational = Annotated[Fraction, Field(lt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type GramRow = tuple[Rational, Rational, Rational, Rational]
type GramMatrix = tuple[GramRow, GramRow, GramRow, GramRow]
type GramUpper = tuple[
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
]
type SexticCoefficients = tuple[
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
]
type QuinticCoefficients = tuple[
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
]
type ChartName = b75.ChartName
type PrimitiveIntervals = b75.PrimitiveIntervals
type ErrorQuintet = b75.ErrorQuintet
type GateMargins = b75.GateMargins
type ExactField = exact.ExactField
type ActionIndex = Annotated[int, Field(ge=0, lt=6)]
type FieldKey = Literal["c0", "c1", "c2", "c3", "d0", "d1", "d2"]
type ActionPlacement = tuple[ActionIndex, FieldKey, FieldKey, FieldKey]
type ActionWorkerResult = tuple[ActionIndex, Rational]

sys.set_int_max_str_digits(0)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b77-full-gram-one-tick-window.md"
SOURCE_B76_PROOF_PATH = REPOSITORY_ROOT / "proofs/b76-mean-zero-multiplier-gap-window.md"
SOURCE_B76_TEST_PATH = REPOSITORY_ROOT / "tests/test_b76_mean_zero_multiplier_gap_window.py"

SOURCE_B76_PROOF_DIGEST: Digest = "c5ae9717fdc0f62b6f0d72d83d91a0d9ff92025e69670dbf01225aba8f643f19"
SOURCE_B76_TEST_DIGEST: Digest = "23fb116ef5cf31be5df62718f994f5693752e5a17954dd0f7be5a2f40b7b9014"

GRID_SCALE: PositiveInteger = 10**21
LEFT_HORIZON: PositiveRational = Fraction(12_281_092_071_034_950, GRID_SCALE)
RIGHT_HORIZON: PositiveRational = Fraction(12_281_092_071_034_951, GRID_SCALE)
ONE_TICK_DOMAIN: Interval = (LEFT_HORIZON, RIGHT_HORIZON)
CHART_NAMES: tuple[ChartName, ChartName] = b75.CHART_NAMES
EXPECTED_SUPPORTS: tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger] = (
    606,
    9_634,
    76_722,
    430_358,
)
EXPECTED_RAW_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "1adbab064ffac9242d8dc1347442af6e81db2b61cd2c053ff6cb7fcf60898277",
    "a1ecf9e457bed3c74ead028eeb3ec457cf42e8a5a9c852c91e5f7b1dd4ceadd8",
    "091cc687022fdcb49773e4ed8427cf834006596596cb55382ab933dbb27a2f07",
    "6b17c51418c27df7842d512d2d374bb368260b9554152717e56ce6bc610c30bb",
)
EXPECTED_GRAM_DIGEST: Digest = "0afec5ddea7922ba87b6e88071f296c25fa47cf07e253d00c9c032cf6271af07"
EXPECTED_SEXTIC_DIGEST: Digest = "e9eec1ed2f6ecf696075c5b033cdc9af3fc31ae6ba53e42d4978c008cbbf28cc"
EXPECTED_CROSS_ACTION_DIGESTS: tuple[Digest, Digest, Digest, Digest, Digest, Digest] = (
    "0ec3cc03ef09bbf44b2f387930acb383fc3c3fb41a4d81f63b918ba181123fba",
    "2005cbf0a3af4c8e3430dc6b8a82b068ba3d5bab17b51b854ff0ba9fa1d6a8bb",
    "64afb897ba67a02688ed37fa32d33adbf8d717e668ad1602aaa130460e311fbf",
    "b3976832067fab6672fff43b5fced61c5c40360241b07a04c6c4e511279bfa10",
    "38d0c88e73e258ab71bc62825387cd45c417cfd9ca64f9aaffc385bbcc49d6a1",
    "199002474c3e0d46ae4c753fa40508d933579f1dae24cc0278e57ad127fb49e5",
)
EXPECTED_BERNSTEIN_DIGEST: Digest = (
    "cb855f54260272b53cafdf488a2bbeeb28c834ae42649730d0d60b4fc42349a3"
)
EXPECTED_Q_LEFT_DIGEST: Digest = "ace10043dd19ced9a6a4b5bd9373018722a62c5bb71de83c51f3c231ad6369fa"
EXPECTED_FULL_GRAM_CEILING: PositiveInteger = 7_096_044_103_136
ACTION_WORKER_COUNT: PositiveInteger = 32
EXPECTED_RADIUS_DIGEST: Digest = "49fdd747c90a0cf83a4f98b7eb3ca763585baed31c71bbeea9774117af2e842f"
EXPECTED_ROW_DIGEST: Digest = "e916dc951c083680307a9769064b5cf8b2a985171bf36a3c94aa85f612d01617"
EXPECTED_ROW_MARGIN_DIGEST: Digest = (
    "6f939264ee8a7894069de300cb2082ef9f1f1a8e459018a6c6dfdd4146f9030d"
)
EXPECTED_SLOPE_MARGIN_DIGEST: Digest = (
    "670f9d5bd5c4d58d7f5cae741c28bb9f5d5d3126cf928e9db441ec3359eade6d"
)
EXPECTED_PARAMETER_DIGEST: Digest = (
    "4e2d24c3075e8f88de7c52940cbc5087b4cf40b5a0fdd712ef5ba90ac887ed84"
)
EXPECTED_BRANCH_DIGEST: Digest = "fcde657510dc3f0b7c7e38e664b3d6a05f0e58e33a7d633d7c36d6d4496f2336"
EXPECTED_MARGIN_DIGEST: Digest = "4fa51192ebe9cc66dfc90ae8fdb103a4a57f2d8e7c2a434ad1f1dc81140611c4"
EXPECTED_CORNER_DIGEST: Digest = "003ca434c6a2f58814a6ba76a1499ab1697b9fabd3d61e3a1b0e3676d5623872"
EXPECTED_MINIMUM_DIGEST: Digest = "6cbe0d4767294d34bf7b08db46983ba85941b48e4cc265a9b7213a971cc4ab88"
EXPECTED_B76_HIGH_DIGEST: Digest = (
    "3034293e6501d383d590945f98595b09a853c76397171781aea025f4b3c2ff76"
)

NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the certificate proves only the stated one-tick fixed-datum extension",
    "no maximality or continuum-optimal endpoint is claimed",
    "only the full g0 through g3 linear stretching bracket is replaced",
    (
        "the Q greater than 3, two-tail, three-tail, flux, generic, B76 high, "
        "and tube terms are unchanged"
    ),
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b76_proof_digest: Digest
    b76_test_digest: Digest
    b76_certificate_reconstructed: Literal[True]

    @model_validator(mode="after")
    def matches_sealed_b76(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B76 proof, executable, or certificate changed")
        return self


class FullGramLedger(_StrictModel):
    raw_supports: tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger]
    raw_digests: tuple[Digest, Digest, Digest, Digest]
    gram_upper: GramUpper
    gram_digest: Digest
    sextic_coefficients: SexticCoefficients
    sextic_digest: Digest
    cross_action_digests: tuple[Digest, Digest, Digest, Digest, Digest, Digest]
    diagonal_checks_exact: Literal[True]
    cross_action_identity_count: Literal[6]
    deferred_cross_action_worker_count: Literal[32]
    deferred_cross_action_replay_required: Literal[True]
    higher_zero_outputs_removed: Literal[True]
    hermitian_representative_factor: Literal[2]
    g0_enstrophy_pairing_converted: Literal[True]
    g1_g2_g3_direct_l2_covectors: Literal[True]
    adapted_weighted_representers: Literal[True]

    @model_validator(mode="after")
    def reconstructs_full_gram(self) -> Self:
        if self != _full_gram_values():
            raise ValueError("the exact B77 full Gram ledger changed")
        return self


class BernsteinLedger(_StrictModel):
    domain: Interval
    derivative_coefficients: QuinticCoefficients
    derivative_bernstein: QuinticCoefficients
    bernstein_digest: Digest
    all_derivative_bernstein_coefficients_negative: Literal[True]
    q_left: PositiveRational
    q_left_digest: Digest
    full_gram_ceiling: PositiveInteger
    strict_square_root_ceiling: Literal[True]

    @model_validator(mode="after")
    def reconstructs_sextic_certificate(self) -> Self:
        if self != _bernstein_values():
            raise ValueError("the exact B77 sextic Bernstein certificate changed")
        return self


class TubeSummaryLedger(_StrictModel):
    horizon: PositiveRational
    row_count: Literal[256]
    terminal_radius: PositiveRational
    terminal_radius_digest: Digest
    row_digest: Digest
    row_margin_digest: Digest
    slope_margin_digest: Digest
    parameter_digest: Digest
    branch_digest: Digest
    minimum_row_margin: PositiveRational
    all_root_brackets_strict: Literal[True]
    all_branches_locked: Literal[True]
    all_slopes_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_adjacent_tube(self) -> Self:
        if self != _tube_summary_values():
            raise ValueError("the exact B77 adjacent 256-row tube changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    terminal_radius: PositiveRational
    full_gram_ceiling: PositiveInteger
    old_linear_ceiling: PositiveRational
    linear_improvement: PositiveRational
    primitives: PrimitiveIntervals
    margins: GateMargins
    corner_count: Literal[32]
    corner_digest: Digest
    transfer_digest: Digest
    b76_high_digest: Digest
    all_eight_gates_positive: Literal[True]
    all_32_corners_positive: Literal[True]
    only_full_linear_stretching_replaced: Literal[True]

    @model_validator(mode="after")
    def reconstructs_one_tick_slab(self) -> Self:
        if self != _slab_values(self.source_name):
            raise ValueError("the exact B77 one-tick diagnostic slab changed")
        return self


class FullGramOneTickCertificate(_StrictModel):
    source_locks: SourceLocks
    full_gram: FullGramLedger
    bernstein: BernsteinLedger
    tube: TubeSummaryLedger
    domain: Interval
    slabs: tuple[SlabLedger, SlabLedger]
    chart_count: Literal[2]
    margin_count: Literal[16]
    corner_count: Literal[64]
    margin_digest: Digest
    corner_digest: Digest
    minimum_margin_or_corner: PositiveRational
    minimum_digest: Digest
    joined_to_b76: Literal[True]
    one_positive_width_grid_tick: Literal[True]
    endpoint_maximality_claimed: Literal[False]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_b77_certificate(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B77 full-Gram one-tick certificate changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _fractions_digest(values: tuple[Rational, ...]) -> Digest:
    digest = hashlib.sha256()
    for value in values:
        digest.update(f"{value.numerator}/{value.denominator};".encode())
    return digest.hexdigest()


def _balanced_sum(values: list[Rational]) -> Rational:
    current = values
    while len(current) > 1:
        current = [
            current[index] + current[index + 1] if index + 1 < len(current) else current[index]
            for index in range(0, len(current), 2)
        ]
    return current[0] if current else Fraction()


def _l2_inner(left: ExactField, right: ExactField) -> Rational:
    if len(left) > len(right):
        left, right = right, left
    terms: list[Rational] = []
    for mode, left_value in left.items():
        right_value = right.get(mode)
        if right_value is None or not exact._is_representative(mode):
            continue
        product = exact._vector_dot(exact._vector_conjugate(left_value), right_value)
        terms.append(2 * product[0])
    return _balanced_sum(terms)


def _direct_weight(field: ExactField) -> ExactField:
    dilation = tail_generator.COMMON_DILATION
    return {
        mode: exact._vector_scale(
            value,
            (
                Fraction(dilation**2, dilation**2 + exact._mode_squared(mode)),
                Fraction(),
            ),
        )
        for mode, value in field.items()
    }


_ACTION_FIELDS: dict[FieldKey, ExactField] = {}


def _affine_action_placements(
    action_index: ActionIndex,
    direction: FieldKey,
    left: FieldKey,
    right: FieldKey,
) -> tuple[
    ActionPlacement,
    ActionPlacement,
    ActionPlacement,
    ActionPlacement,
    ActionPlacement,
    ActionPlacement,
]:
    return (
        (action_index, right, direction, left),
        (action_index, right, left, direction),
        (action_index, direction, right, left),
        (action_index, direction, left, right),
        (action_index, left, direction, right),
        (action_index, left, right, direction),
    )


def _evaluate_action_placement(placement: ActionPlacement) -> ActionWorkerResult:
    action_index, target, left, right = placement
    return action_index, b63._targeted_triad_inner(
        _ACTION_FIELDS[target],
        _ACTION_FIELDS[left],
        _ACTION_FIELDS[right],
    )


def _polynomial(coefficients: tuple[Rational, ...], value: Rational) -> Rational:
    result = Fraction()
    for coefficient in reversed(coefficients):
        result = result * value + coefficient
    return result


def _ceil_square_root(value: PositiveRational) -> PositiveInteger:
    floor = math.isqrt(value.numerator // value.denominator)
    ceiling = floor if floor**2 * value.denominator == value.numerator else floor + 1
    if not ((ceiling - 1) ** 2 < value <= ceiling**2):
        raise ValueError("the exact B77 square-root ceiling failed")
    return ceiling


def _bernstein_coefficients(
    coefficients: QuinticCoefficients,
    domain: Interval,
) -> QuinticCoefficients:
    degree = len(coefficients) - 1
    left, right = domain
    width = right - left
    shifted = tuple(
        width**power
        * sum(
            (
                coefficients[source] * math.comb(source, power) * left ** (source - power)
                for source in range(power, degree + 1)
            ),
            start=Fraction(),
        )
        for power in range(degree + 1)
    )
    result = cast(
        QuinticCoefficients,
        tuple(
            sum(
                (
                    shifted[power] * Fraction(math.comb(index, power), math.comb(degree, power))
                    for power in range(index + 1)
                ),
                start=Fraction(),
            )
            for index in range(degree + 1)
        ),
    )
    if result[0] != _polynomial(coefficients, left) or result[-1] != _polynomial(
        coefficients, right
    ):
        raise ValueError("the exact quintic Bernstein endpoint conversion failed")
    return result


@cache
def _source_lock_values() -> SourceLocks:
    proof_digest = _sha256(SOURCE_B76_PROOF_PATH)
    test_digest = _sha256(SOURCE_B76_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B76_PROOF_DIGEST, SOURCE_B76_TEST_DIGEST):
        raise ValueError("a frozen B76 source artifact changed")
    b76._certificate_values()
    return SourceLocks.model_construct(
        b76_proof_digest=proof_digest,
        b76_test_digest=test_digest,
        b76_certificate_reconstructed=True,
    )


@cache
def _full_gram_values() -> FullGramLedger:
    raw_g0 = b60._stretching_gradient()
    raw_g1 = b63._affine_gradient()
    raw_g2, zero_g2 = b64._quadratic_gradient_with_zero()
    raw_g3, zero_g3 = b67._build_gradient(b67.PRIMARY_TASK_COUNT)
    raw_fields = (raw_g0, raw_g1, raw_g2, raw_g3)
    raw_supports = cast(
        tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger],
        tuple(len(field) for field in raw_fields),
    )
    raw_digests = cast(
        tuple[Digest, Digest, Digest, Digest],
        tuple(tail_generator._field_digest(field) for field in raw_fields),
    )
    if not (
        raw_supports == EXPECTED_SUPPORTS
        and raw_digests == EXPECTED_RAW_DIGESTS
        and zero_g2 == exact.ZERO_VECTOR
        and zero_g3 == exact.ZERO_VECTOR
    ):
        raise ValueError("a frozen B77 raw covector changed")
    representers = (
        b60._weighted_gradient(),
        b63._weighted_affine_gradient(),
        _direct_weight(raw_g2),
        _direct_weight(raw_g3),
    )
    mutable = [[Fraction() for _ in range(4)] for _ in range(4)]
    for left in range(4):
        for right in range(left, 4):
            entry = _l2_inner(representers[left], representers[right])
            mutable[left][right] = mutable[right][left] = entry
    gram = cast(GramMatrix, tuple(tuple(row) for row in mutable))
    gram_upper = cast(
        GramUpper,
        tuple(gram[left][right] for left in range(4) for right in range(left, 4)),
    )
    diagonals = (
        b60.EXPECTED_K_SQUARED,
        b63.EXPECTED_K1_SQUARED,
        b64._k2_squared(raw_g2),
        b67._k3_squared(raw_g3),
    )
    if tuple(gram[index][index] for index in range(4)) != diagonals:
        raise ValueError("a B77 full-Gram diagonal identity changed")
    cross_action_digests = cast(
        tuple[Digest, Digest, Digest, Digest, Digest, Digest],
        tuple(
            _fraction_digest(gram[left][right]) for left in range(3) for right in range(left + 1, 4)
        ),
    )
    if cross_action_digests != EXPECTED_CROSS_ACTION_DIGESTS:
        raise ValueError("a frozen B77 cross-action target changed")
    coefficients: SexticCoefficients = (
        gram[0][0],
        2 * gram[0][1],
        gram[1][1] + 2 * gram[0][2],
        2 * (gram[0][3] + gram[1][2]),
        gram[2][2] + 2 * gram[1][3],
        2 * gram[2][3],
        gram[3][3],
    )
    observed = (_fractions_digest(gram_upper), _fractions_digest(coefficients))
    if observed != (EXPECTED_GRAM_DIGEST, EXPECTED_SEXTIC_DIGEST):
        raise ValueError(f"the frozen B77 Gram fingerprints changed: {observed!r}")
    return FullGramLedger.model_construct(
        raw_supports=raw_supports,
        raw_digests=raw_digests,
        gram_upper=gram_upper,
        gram_digest=observed[0],
        sextic_coefficients=coefficients,
        sextic_digest=observed[1],
        cross_action_digests=cross_action_digests,
        diagonal_checks_exact=True,
        cross_action_identity_count=6,
        deferred_cross_action_worker_count=32,
        deferred_cross_action_replay_required=True,
        higher_zero_outputs_removed=True,
        hermitian_representative_factor=2,
        g0_enstrophy_pairing_converted=True,
        g1_g2_g3_direct_l2_covectors=True,
        adapted_weighted_representers=True,
    )


@cache
def _replay_cross_actions() -> tuple[Digest, Digest, Digest, Digest, Digest, Digest]:
    fields = b67._input_fields()
    raw_g2 = b64._quadratic_gradient_with_zero()[0]
    raw_g3 = b67._build_gradient(b67.PRIMARY_TASK_COUNT)[0]
    representers = (
        b60._weighted_gradient(),
        b63._weighted_affine_gradient(),
        _direct_weight(raw_g2),
        _direct_weight(raw_g3),
    )
    gram = _full_gram_values().gram_upper
    targets = (gram[1], gram[2], gram[3], gram[5], gram[6], gram[8])
    _ACTION_FIELDS.clear()
    for index, field in enumerate(fields):
        _ACTION_FIELDS[cast(FieldKey, f"c{index}")] = field
    for index, representer in enumerate(representers[:3]):
        _ACTION_FIELDS[cast(FieldKey, f"d{index}")] = _direct_weight(representer)
    placements = cast(
        tuple[ActionPlacement, ...],
        (
            *_affine_action_placements(0, "d0", "c0", "c1"),
            *_affine_action_placements(1, "d0", "c0", "c2"),
            (1, "d0", "c1", "c1"),
            (1, "c1", "d0", "c1"),
            (1, "c1", "c1", "d0"),
            *_affine_action_placements(2, "d0", "c0", "c3"),
            *_affine_action_placements(2, "d0", "c1", "c2"),
            *_affine_action_placements(3, "d1", "c0", "c2"),
            (3, "d1", "c1", "c1"),
            (3, "c1", "d1", "c1"),
            (3, "c1", "c1", "d1"),
            *_affine_action_placements(4, "d1", "c0", "c3"),
            *_affine_action_placements(4, "d1", "c1", "c2"),
            *_affine_action_placements(5, "d2", "c0", "c3"),
            *_affine_action_placements(5, "d2", "c1", "c2"),
        ),
    )
    context = mp.get_context("fork")
    with context.Pool(processes=ACTION_WORKER_COUNT) as pool:
        results = pool.map(_evaluate_action_placement, placements, chunksize=1)
    actions = tuple(
        sum((value for index, value in results if index == action_index), start=Fraction())
        for action_index in range(6)
    )
    if actions != targets:
        raise ValueError("an independent B77 cross-action identity changed")
    digests = cast(
        tuple[Digest, Digest, Digest, Digest, Digest, Digest],
        tuple(_fraction_digest(value) for value in actions),
    )
    if digests != EXPECTED_CROSS_ACTION_DIGESTS:
        raise ValueError("the frozen B77 cross-action fingerprints changed")
    return digests


@cache
def _bernstein_values() -> BernsteinLedger:
    coefficients = _full_gram_values().sextic_coefficients
    derivative = cast(
        QuinticCoefficients,
        tuple((degree + 1) * coefficients[degree + 1] for degree in range(6)),
    )
    bernstein = _bernstein_coefficients(derivative, ONE_TICK_DOMAIN)
    q_left = _polynomial(coefficients, LEFT_HORIZON)
    ceiling = _ceil_square_root(q_left)
    observed = (
        _fractions_digest(bernstein),
        _fraction_digest(q_left),
        ceiling,
    )
    if not all(value < 0 for value in bernstein):
        raise ValueError("the B77 Gram sextic derivative lost its negative slab enclosure")
    if observed != (
        EXPECTED_BERNSTEIN_DIGEST,
        EXPECTED_Q_LEFT_DIGEST,
        EXPECTED_FULL_GRAM_CEILING,
    ):
        raise ValueError(f"the frozen B77 Bernstein fingerprints changed: {observed!r}")
    return BernsteinLedger.model_construct(
        domain=ONE_TICK_DOMAIN,
        derivative_coefficients=derivative,
        derivative_bernstein=bernstein,
        bernstein_digest=observed[0],
        all_derivative_bernstein_coefficients_negative=True,
        q_left=q_left,
        q_left_digest=observed[1],
        full_gram_ceiling=ceiling,
        strict_square_root_ceiling=True,
    )


@cache
def _tube_summary_values() -> TubeSummaryLedger:
    tube = b75._tube_values(RIGHT_HORIZON)
    observed = (
        tube.terminal_radius_digest,
        tube.row_digest,
        tube.row_margin_digest,
        tube.slope_margin_digest,
        tube.parameter_digest,
        tube.branch_digest,
    )
    expected = (
        EXPECTED_RADIUS_DIGEST,
        EXPECTED_ROW_DIGEST,
        EXPECTED_ROW_MARGIN_DIGEST,
        EXPECTED_SLOPE_MARGIN_DIGEST,
        EXPECTED_PARAMETER_DIGEST,
        EXPECTED_BRANCH_DIGEST,
    )
    if observed != expected:
        raise ValueError(f"the frozen B77 adjacent tube fingerprints changed: {observed!r}")
    return TubeSummaryLedger.model_construct(
        horizon=RIGHT_HORIZON,
        row_count=256,
        terminal_radius=tube.terminal_radius,
        terminal_radius_digest=tube.terminal_radius_digest,
        row_digest=tube.row_digest,
        row_margin_digest=tube.row_margin_digest,
        slope_margin_digest=tube.slope_margin_digest,
        parameter_digest=tube.parameter_digest,
        branch_digest=tube.branch_digest,
        minimum_row_margin=tube.minimum_row_margin,
        all_root_brackets_strict=tube.all_root_brackets_strict,
        all_branches_locked=tube.all_branches_locked,
        all_slopes_positive=tube.all_slopes_positive,
    )


def _transfer_errors(
    name: ChartName,
    radius: PositiveRational,
) -> ErrorQuintet:
    previous = b75._transfer_errors(name, ONE_TICK_DOMAIN, radius)
    old_ceiling = (
        b75._joint_ceiling(ONE_TICK_DOMAIN)
        + RIGHT_HORIZON**2 * b64.K2_UPPER
        + RIGHT_HORIZON**3 * b67.K3_UPPER
    )
    new_ceiling = _bernstein_values().full_gram_ceiling
    improvement = tail_generator.COMMON_DILATION**3 * radius * (old_ceiling - new_ceiling)
    if not (0 < improvement < previous[3]):
        raise ValueError("the B77 full-Gram transfer improvement changed sign or scale")
    return previous[0], previous[1], previous[2], previous[3] - improvement, previous[4]


def _primitive_intervals(
    name: ChartName,
    radius: PositiveRational,
) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b76._high_remainders(RIGHT_HORIZON)
    transfer = _transfer_errors(name, radius)
    return cast(
        PrimitiveIntervals,
        tuple(
            b59._add_intervals(
                b59._add_intervals(
                    b59._polynomial_interval(row, ONE_TICK_DOMAIN),
                    (-high_error, high_error),
                ),
                (-transfer_error, transfer_error),
            )
            for row, high_error, transfer_error in zip(series, high, transfer, strict=True)
        ),
    )


def _gate_values(
    name: ChartName,
    primitives: PrimitiveIntervals,
) -> tuple[GateMargins, tuple[Rational, ...]]:
    source = b59._source_chart(name)
    signal, _ = b59._diagnostic_intervals(primitives)
    corners = b65._corner_values(primitives)
    margins: GateMargins = (
        primitives[1][0],
        primitives[2][0],
        primitives[3][0],
        signal[0],
        min(corners),
        b59._p2_interval(primitives, source.cutoff)[0],
        2 * primitives[0][0] * primitives[2][0] - primitives[1][1] ** 2,
        -primitives[4][1],
    )
    if len(corners) != 32 or not all(value > 0 for value in (*margins, *corners)):
        raise ValueError("the B77 one-tick slab lost a gate or B65 corner")
    return margins, corners


@cache
def _slab_values(name: ChartName) -> SlabLedger:
    radius = _tube_summary_values().terminal_radius
    primitives = _primitive_intervals(name, radius)
    margins, corners = _gate_values(name, primitives)
    old_ceiling = (
        b75._joint_ceiling(ONE_TICK_DOMAIN)
        + RIGHT_HORIZON**2 * b64.K2_UPPER
        + RIGHT_HORIZON**3 * b67.K3_UPPER
    )
    new_ceiling = _bernstein_values().full_gram_ceiling
    linear_improvement = tail_generator.COMMON_DILATION**3 * radius * (old_ceiling - new_ceiling)
    return SlabLedger.model_construct(
        source_name=name,
        domain=ONE_TICK_DOMAIN,
        terminal_radius=radius,
        full_gram_ceiling=new_ceiling,
        old_linear_ceiling=old_ceiling,
        linear_improvement=linear_improvement,
        primitives=primitives,
        margins=margins,
        corner_count=32,
        corner_digest=_fractions_digest(corners),
        transfer_digest=_fractions_digest(_transfer_errors(name, radius)),
        b76_high_digest=_fractions_digest(b76._high_remainders(RIGHT_HORIZON)),
        all_eight_gates_positive=True,
        all_32_corners_positive=True,
        only_full_linear_stretching_replaced=True,
    )


@cache
def _certificate_values() -> FullGramOneTickCertificate:
    if LEFT_HORIZON != b76.ENDPOINT_HORIZON or RIGHT_HORIZON - LEFT_HORIZON != Fraction(
        1, GRID_SCALE
    ):
        raise ValueError("the B76/B77 one-tick join changed")
    slabs = cast(
        tuple[SlabLedger, SlabLedger],
        tuple(_slab_values(name) for name in CHART_NAMES),
    )
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))
    minimum = min((*margins, *corners))
    observed = (
        _fractions_digest(margins),
        _fractions_digest(corners),
        _fraction_digest(minimum),
    )
    expected = (EXPECTED_MARGIN_DIGEST, EXPECTED_CORNER_DIGEST, EXPECTED_MINIMUM_DIGEST)
    if observed != expected:
        raise ValueError(f"the frozen B77 one-tick fingerprints changed: {observed!r}")
    return FullGramOneTickCertificate.model_construct(
        source_locks=_source_lock_values(),
        full_gram=_full_gram_values(),
        bernstein=_bernstein_values(),
        tube=_tube_summary_values(),
        domain=ONE_TICK_DOMAIN,
        slabs=slabs,
        chart_count=2,
        margin_count=16,
        corner_count=64,
        margin_digest=observed[0],
        corner_digest=observed[1],
        minimum_margin_or_corner=minimum,
        minimum_digest=observed[2],
        joined_to_b76=True,
        one_positive_width_grid_tick=True,
        endpoint_maximality_claimed=False,
        nonclaims=NONCLAIMS,
    )


def test_sealed_b76_source_and_full_gram_targets() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    gram = FullGramLedger.model_validate(_full_gram_values().model_dump())
    assert locks.b76_certificate_reconstructed
    assert gram.raw_supports == EXPECTED_SUPPORTS
    assert gram.raw_digests == EXPECTED_RAW_DIGESTS
    assert gram.gram_digest == EXPECTED_GRAM_DIGEST
    assert gram.sextic_digest == EXPECTED_SEXTIC_DIGEST
    assert gram.diagonal_checks_exact
    assert gram.cross_action_identity_count == 6
    assert gram.cross_action_digests == EXPECTED_CROSS_ACTION_DIGESTS
    assert gram.deferred_cross_action_worker_count == ACTION_WORKER_COUNT
    assert gram.deferred_cross_action_replay_required
    assert gram.higher_zero_outputs_removed and gram.hermitian_representative_factor == 2


def test_exact_sextic_bernstein_certificate_and_strict_ceiling() -> None:
    ledger = BernsteinLedger.model_validate(_bernstein_values().model_dump())
    assert ledger.domain == ONE_TICK_DOMAIN
    assert ledger.bernstein_digest == EXPECTED_BERNSTEIN_DIGEST
    assert all(value < 0 for value in ledger.derivative_bernstein)
    assert ledger.q_left_digest == EXPECTED_Q_LEFT_DIGEST
    assert ledger.full_gram_ceiling == EXPECTED_FULL_GRAM_CEILING
    assert (ledger.full_gram_ceiling - 1) ** 2 < ledger.q_left <= ledger.full_gram_ceiling**2


def test_rebuilt_adjacent_tube_and_one_tick_two_chart_certificate() -> None:
    tube = TubeSummaryLedger.model_validate(_tube_summary_values().model_dump())
    certificate = FullGramOneTickCertificate.model_validate(_certificate_values().model_dump())
    assert tube.horizon == RIGHT_HORIZON and tube.row_count == 256
    assert tube.terminal_radius_digest == EXPECTED_RADIUS_DIGEST
    assert tube.row_digest == EXPECTED_ROW_DIGEST
    assert tube.row_margin_digest == EXPECTED_ROW_MARGIN_DIGEST
    assert tube.slope_margin_digest == EXPECTED_SLOPE_MARGIN_DIGEST
    assert tube.parameter_digest == EXPECTED_PARAMETER_DIGEST
    assert tube.branch_digest == EXPECTED_BRANCH_DIGEST
    assert certificate.domain == ONE_TICK_DOMAIN
    assert certificate.chart_count == 2
    assert certificate.margin_count == 16 and certificate.corner_count == 64
    assert certificate.margin_digest == EXPECTED_MARGIN_DIGEST
    assert certificate.corner_digest == EXPECTED_CORNER_DIGEST
    assert certificate.minimum_digest == EXPECTED_MINIMUM_DIGEST
    assert all(slab.all_eight_gates_positive for slab in certificate.slabs)
    assert all(slab.all_32_corners_positive for slab in certificate.slabs)
    assert not certificate.endpoint_maximality_claimed


def test_only_full_linear_stretching_bracket_changes() -> None:
    radius = _tube_summary_values().terminal_radius
    for name in CHART_NAMES:
        old = b75._transfer_errors(name, ONE_TICK_DOMAIN, radius)
        new = _transfer_errors(name, radius)
        slab = _slab_values(name)
        assert old[:3] == new[:3] and old[4] == new[4]
        assert new[3] == old[3] - slab.linear_improvement > 0
        assert slab.old_linear_ceiling > slab.full_gram_ceiling
        assert slab.only_full_linear_stretching_replaced
        assert slab.b76_high_digest == EXPECTED_B76_HIGH_DIGEST


def test_fail_closed_models_reject_source_gram_tube_slab_and_scope_forgery() -> None:
    certificate = _certificate_values()

    source_forgery = certificate.source_locks.model_dump()
    source_forgery["b76_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B76"):
        SourceLocks.model_validate(source_forgery)

    gram_forgery = certificate.full_gram.model_dump()
    gram_forgery["gram_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="full Gram"):
        FullGramLedger.model_validate(gram_forgery)

    bernstein_forgery = certificate.bernstein.model_dump()
    bernstein_forgery["full_gram_ceiling"] += 1
    with pytest.raises(ValidationError, match="Bernstein"):
        BernsteinLedger.model_validate(bernstein_forgery)

    tube_forgery = certificate.tube.model_dump()
    tube_forgery["branch_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="256-row tube"):
        TubeSummaryLedger.model_validate(tube_forgery)

    slab_forgery = certificate.slabs[0].model_dump()
    slab_forgery["corner_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="one-tick diagnostic slab"):
        SlabLedger.model_validate(slab_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["endpoint_maximality_claimed"] = True
    with pytest.raises(ValidationError):
        FullGramOneTickCertificate.model_validate(certificate_forgery)

    scope_forgery = certificate.model_dump()
    scope_forgery["nonclaims"] = scope_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="B77 full-Gram"):
        FullGramOneTickCertificate.model_validate(scope_forgery)

    extra_forgery = certificate.source_locks.model_dump()
    extra_forgery["unexpected"] = True
    with pytest.raises(ValidationError):
        SourceLocks.model_validate(extra_forgery)


def test_proof_records_full_gram_algebra_one_tick_scope_and_nonclaims() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "U(s)=u_0+s u_1+s^2u_2+s^3u_3",
        "q(s)=||U(s)||_2^2",
        "degree-six polynomial",
        "quintic Bernstein coefficients",
        "7,096,044,103,136",
        "12,281,092,071,034,950/10^21",
        "12,281,092,071,034,951/10^21",
        "all sixteen gate margins",
        "all sixty-four B65 corner values",
        "not an endpoint-maximality theorem",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    for phrase in required_phrases:
        assert phrase in proof, phrase


def test_deferred_full_b76_transitive_source_certificate() -> None:
    source = b76._certificate_values()
    assert source.common_window[1] == LEFT_HORIZON
    assert source.source_locks.b75_test_digest == b76.SOURCE_B75_TEST_DIGEST
    b76.test_deferred_full_b75_transitive_source_certificate()


def test_deferred_six_independent_cross_action_replays() -> None:
    assert _replay_cross_actions() == EXPECTED_CROSS_ACTION_DIGESTS
