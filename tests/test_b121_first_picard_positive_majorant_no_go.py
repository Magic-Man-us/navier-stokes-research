from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from decimal import ROUND_FLOOR, Context, Decimal, localcontext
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
import test_b116_first_picard_defect_support as b116  # noqa: E402

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Rational = Fraction
type Mode = b96.Mode
type Interval = tuple[Decimal, Decimal]
type HorizonName = Literal["T35", "T4"]

SCHEMA_VERSION: Literal["b121-first-picard-positive-majorant-no-go-v1"] = (
    "b121-first-picard-positive-majorant-no-go-v1"
)
PROOF_PATH = REPOSITORY_ROOT / "proofs/b121-first-picard-positive-majorant-no-go.md"
T35 = Fraction(7, 20_000_000)
T4 = Fraction(1, 2_500_000)
WITNESS_MODE: Mode = (6_591, 2_197, 0)
WITNESS_RATE = 48_268_090
WITNESS_SQUARE = Fraction(
    2_844_142_236_729_382_973_782_454_276_669_287_715_256_250,
    15_835_395_825_780_528_276_922_761_279_529,
)
T35_CLAIMED_LOWER = Fraction(85_018, 1_000)
T4_CLAIMED_LOWER = Fraction(85_171, 1_000)
T35_B106_CAP = Fraction(97, 25)
T4_B106_CAP = Fraction(213, 50)
DEFECT_ROW_COUNT = 246_460
DEFECT_MODE_COUNT = 48_828
DEFECT_ROW_DIGEST: Digest = "c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b"
DEFECT_BOUND = Fraction(
    4_143_909_277_726_303_653_631_818_826_006_184_552_416_011,
    1_562_500_000_000_000_000_000_000,
)
DEFECT_BOUND_DIGEST: Digest = "dcf72e1b5fc24bc8b4813a10635ae23fd287f8899d8d8d3141475661e77f1822"
SCOUT_REPORT_DIGEST: Digest = "3aaaa4bdcd4ce3efe1130050daed1711ba20230d5eedd00796bb07845d492d73"
SCOUT_CHECKER_DIGEST: Digest = "bc2b707047ed2462a51906c080862004bb1d57b8ca4019fa359ab4cd5f6949d1"
EXPECTED_B116_MATHEMATICAL_DIGEST: Digest = (
    "56f314407f41326a7d79d53be8c8ee596d4af9479656723e70d8af1257b79594"
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "e8aeef5d025a9ab98b964f8e47fcfd0c0ea4a6e47e42b86de7e6de1805797a70"
)
DOWNWARD = Context(prec=b96.DECIMAL_PRECISION, rounding=ROUND_FLOOR)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b121-first-picard-positive-majorant-no-go.md",
        "0aa2860133723ea3407dbaf60058a54c6223ddb625f0a62821d8eb9889dd4867",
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
        "proofs/b106-intermediate-handoff-frontier.md",
        "22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea",
    ),
    (
        "tests/test_b106_intermediate_handoff_frontier.py",
        "994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6",
    ),
    (
        "proofs/b116-first-picard-defect-support.md",
        "eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266",
    ),
    (
        "tests/test_b116_first_picard_defect_support.py",
        "983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d",
    ),
    (
        "proofs/b120-low-grade-source-entry-ladder.md",
        "46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab",
    ),
    (
        "tests/test_b120_low_grade_source_entry_ladder.py",
        "06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no lower bound on the actual signed nonlinear remainder",
    "no exclusion of signed cancellations",
    "no exclusion of non-diagonal or mode-resolved metrics",
    "no exclusion of the 2D3C-plus-shear center or any other center",
    "no B106 endpoint box or B95 entry",
    "no trajectory, continuation, arbitrary-data, singularity, maximality, or Clay claim",
)

T35_RESPONSE_VALUES = (
    Decimal(
        "1.28804482544103535661125572322743249631200275705290727040907022871789663838710429678416145E-11"
    ),
    Decimal(
        "1.28804482544103535661125572322743249631200275705290727040907022871789663838710429678416187E-11"
    ),
    Decimal(
        "1.89418322368388520482965303714656483047327376798268634556174514365126066228759929415468833E-11"
    ),
    Decimal(
        "1.89418322368388520482965303714656483047327376798268634556174514365126066228759929415468895E-11"
    ),
    Decimal(
        "15048.2231172958225580272638423532164252444894877414355110707811598419170477632227757109137"
    ),
    Decimal(
        "15048.2231172958225580272638423532164252444894877414355110707811598419170477632227757133656"
    ),
    "ce8eebdb7baa2e408ae39879ca5d3a069c1e5e86dedb9de0b84821551c5ccb86",
    Decimal(
        "1694.36120408606493305499548334222725996936139947188219076936982181498618402551965544895294"
    ),
)
T4_RESPONSE_VALUES = (
    Decimal(
        "1.28804467011804732328218712375959548215756316559795869364980828787622114668934797519013717E-11"
    ),
    Decimal(
        "1.28804467011804732328218712375959548215756316559795869364980828787622114668934797519013760E-11"
    ),
    Decimal(
        "1.89418294713322964569777146650564815890750884561425405079891718088361857233291332019546547E-11"
    ),
    Decimal(
        "1.89418294713322964569777146650564815890750884561425405079891718088361857233291332019546610E-11"
    ),
    Decimal(
        "12317.8763110399203969721019458444834016220572768055258143293290996246796281250880375867606"
    ),
    Decimal(
        "12317.8763110399203969721019458444834016220572768055258143293290996246796281250880375891720"
    ),
    "0873edc4abb4ad999d67d48593869d5c40364d629e046121f3874f40c0293ab6",
    Decimal(
        "1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014050"
    ),
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class KatoNoGoLedger(FrozenModel):
    horizon_name: HorizonName
    horizon: Rational
    witness_mode: Mode
    witness_rate: PositiveInteger
    witness_square: Rational
    witness_d1_rate_group_count: Literal[0]
    integral_lower: Rational
    linear_gain_squared_lower: Rational
    claimed_linear_gain_lower: Rational
    threshold_squared: Rational
    threshold_margin: Rational
    heat_only_witness: Literal[True]
    actual_linear_gain_strictly_above_one: Literal[True]
    scalar_closure_requires_linear_gain_below_one: Literal[True]
    positive_scalar_closure_impossible: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_witness(self) -> Self:
        horizon = T35 if self.horizon_name == "T35" else T4
        claimed_lower = T35_CLAIMED_LOWER if self.horizon_name == "T35" else T4_CLAIMED_LOWER
        integral_lower = WITNESS_SQUARE * horizon / (1 + 2 * WITNESS_RATE * horizon)
        gain_squared = 4 * integral_lower
        threshold_squared = claimed_lower**2
        expected = (
            horizon,
            WITNESS_MODE,
            WITNESS_RATE,
            WITNESS_SQUARE,
            integral_lower,
            gain_squared,
            claimed_lower,
            threshold_squared,
            gain_squared - threshold_squared,
        )
        observed = (
            self.horizon,
            self.witness_mode,
            self.witness_rate,
            self.witness_square,
            self.integral_lower,
            self.linear_gain_squared_lower,
            self.claimed_linear_gain_lower,
            self.threshold_squared,
            self.threshold_margin,
        )
        if observed != expected:
            raise ValueError("the exact heat-only Kato witness drifted")
        if self.threshold_margin <= 0 or self.linear_gain_squared_lower <= 1:
            raise ValueError("the strict scalar no-go margin was not reconstructed")
        return self


class HeatResponseLedger(FrozenModel):
    horizon_name: HorizonName
    horizon: Rational
    response_mode_count: Literal[48_828]
    exponential_count: Literal[14_443]
    a_lower: Decimal
    a_upper: Decimal
    d_lower: Decimal
    d_upper: Decimal
    r_lower: Decimal
    r_upper: Decimal
    component_interval_digest: Digest
    largest_mode: Mode
    largest_mode_lower: Decimal
    b106_balanced_r_cap: Rational
    interval_ordered: Literal[True]
    response_exceeds_cap: Literal[True]
    one_mode_exceeds_cap: Literal[True]
    cancellation_preserving_aggregation: Literal[True]

    @model_validator(mode="after")
    def reconstructs_directed_response(self) -> Self:
        if self.horizon_name == "T35":
            horizon = T35
            cap = T35_B106_CAP
            values = T35_RESPONSE_VALUES
        else:
            horizon = T4
            cap = T4_B106_CAP
            values = T4_RESPONSE_VALUES
        expected = (
            horizon,
            *values[:6],
            values[6],
            (-338, 1_690, 0),
            values[7],
            cap,
        )
        observed = (
            self.horizon,
            self.a_lower,
            self.a_upper,
            self.d_lower,
            self.d_upper,
            self.r_lower,
            self.r_upper,
            self.component_interval_digest,
            self.largest_mode,
            self.largest_mode_lower,
            self.b106_balanced_r_cap,
        )
        if observed != expected:
            raise ValueError(f"the directed heat-response enclosure drifted to {observed!r}")
        if not (
            self.a_lower <= self.a_upper
            and self.d_lower <= self.d_upper
            and self.r_lower <= self.r_upper
        ):
            raise ValueError("a heat-response interval is reversed")
        cap_decimal = b96._decimal_fraction_exact(cap)
        if self.r_lower <= cap_decimal or self.largest_mode_lower <= cap_decimal:
            raise ValueError("a strict B106-cap comparison failed")
        return self


class UniformDefectLedger(FrozenModel):
    horizon: Rational
    symbolic_row_count: Literal[246_460]
    exact_bound: Rational
    exact_bound_digest: Digest
    upward_decimal_bound: Decimal
    coefficient_power_cap: Literal[19]
    physical_parseval_multiplier_cap: Literal[16]
    physical_power_cap: Literal[20]
    b120_factor_power: Literal[-15_507]
    conditional_coefficient_tail_power: Literal[-15_488]
    conditional_physical_tail_power: Literal[-15_487]
    coefficient_cap_strict: Literal[True]
    physical_cap_strict: Literal[True]
    b120_tail_consequence_conditional: Literal[True]
    b120_hypotheses_reconstructed_here: Literal[False]

    @model_validator(mode="after")
    def reconstructs_uniform_cap_and_conditional_exponents(self) -> Self:
        expected_decimal = _decimal_up(DEFECT_BOUND)
        observed = (
            self.horizon,
            self.exact_bound,
            self.exact_bound_digest,
            self.upward_decimal_bound,
            self.conditional_coefficient_tail_power,
            self.conditional_physical_tail_power,
        )
        expected = (
            T4,
            DEFECT_BOUND,
            DEFECT_BOUND_DIGEST,
            expected_decimal,
            self.coefficient_power_cap + self.b120_factor_power,
            self.physical_power_cap + self.b120_factor_power,
        )
        if observed != expected:
            raise ValueError("the uniform defect or conditional exponent drifted")
        if not DEFECT_BOUND < 10**self.coefficient_power_cap:
            raise ValueError("the coefficient defect cap is no longer strict")
        if not self.physical_parseval_multiplier_cap * DEFECT_BOUND < 10**20:
            raise ValueError("the physical defect cap is no longer strict")
        return self


class TruthBoundaryLedger(FrozenModel):
    actual_signed_nonlinear_remainder_lower_bounded: Literal[False]
    signed_cancellations_ruled_out: Literal[False]
    other_centers_ruled_out: Literal[False]
    mode_resolved_metrics_ruled_out: Literal[False]
    b106_endpoint_box_proved: Literal[False]
    b95_entry_proved: Literal[False]
    trajectory_proved: Literal[False]
    continuation_proved: Literal[False]
    clay_claimed: Literal[False]


class B121Facts(FrozenModel):
    schema_version: Literal["b121-first-picard-positive-majorant-no-go-v1"]
    source_lock_count: PositiveInteger
    source_lock_digest: Digest
    scout_report_digest: Digest
    scout_checker_digest: Digest
    launch_count: Literal[44]
    launch_digest: Digest
    rate_group_count: Literal[630]
    rate_group_digest: Digest
    center_symbolic_row_count: Literal[1_128]
    defect_symbolic_row_count: Literal[246_460]
    defect_spatial_mode_count: Literal[48_828]
    defect_row_digest: Digest
    predecessor_mathematical_digest: Digest
    kato_ledgers: tuple[KatoNoGoLedger, KatoNoGoLedger]
    response_ledgers: tuple[HeatResponseLedger, HeatResponseLedger]
    uniform_defect: UniformDefectLedger
    truth_boundary: TruthBoundaryLedger
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def reconstructs_packet_invariants(self) -> Self:
        expected = (
            len(SOURCE_LOCKS),
            _canonical_digest(SOURCE_LOCKS),
            SCOUT_REPORT_DIGEST,
            SCOUT_CHECKER_DIGEST,
            b96.LAUNCH_FIELD_DIGEST,
            b96.RATE_GROUP_DIGEST,
            DEFECT_ROW_DIGEST,
            EXPECTED_B116_MATHEMATICAL_DIGEST,
            ("T35", "T4"),
            ("T35", "T4"),
            NONCLAIMS,
        )
        observed = (
            self.source_lock_count,
            self.source_lock_digest,
            self.scout_report_digest,
            self.scout_checker_digest,
            self.launch_digest,
            self.rate_group_digest,
            self.defect_row_digest,
            self.predecessor_mathematical_digest,
            tuple(ledger.horizon_name for ledger in self.kato_ledgers),
            tuple(ledger.horizon_name for ledger in self.response_ledgers),
            self.nonclaims,
        )
        if observed != expected:
            raise ValueError("a B121 packet invariant drifted")
        return self


class B121Certificate(B121Facts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self) -> Self:
        if self.mathematical_digest != _mathematical_digest(self):
            raise ValueError("the B121 mathematical digest does not match its payload")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B121 mathematical digest drifted: {self.mathematical_digest}"
            )
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_digest(value: object) -> Digest:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode()
    ).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _decimal_up(value: Rational) -> Decimal:
    with localcontext(b96.UPWARD):
        return Decimal(value.numerator) / Decimal(value.denominator)


def _fraction_interval(value: Rational) -> Interval:
    return (
        DOWNWARD.divide(Decimal(value.numerator), Decimal(value.denominator)),
        b96.UPWARD.divide(Decimal(value.numerator), Decimal(value.denominator)),
    )


def _interval_add(left: Interval, right: Interval) -> Interval:
    return DOWNWARD.add(left[0], right[0]), b96.UPWARD.add(left[1], right[1])


def _interval_multiply(left: Interval, right: Interval) -> Interval:
    downward_products = tuple(
        DOWNWARD.multiply(left_value, right_value) for left_value in left for right_value in right
    )
    upward_products = tuple(
        b96.UPWARD.multiply(left_value, right_value) for left_value in left for right_value in right
    )
    return min(downward_products), max(upward_products)


def _interval_scale(value: Interval, scalar: Rational) -> Interval:
    return _interval_multiply(value, _fraction_interval(scalar))


def _exponential_interval(
    rate: int, horizon_decimal: Decimal, exponential_cache: dict[int, Interval]
) -> Interval:
    result = exponential_cache.get(rate)
    if result is None:
        result = b96._exp_outward(
            b96.NEAREST.multiply(Decimal(rate).copy_negate(), horizon_decimal)
        )
        exponential_cache[rate] = result
    return result


def _exact_forcing_kernel_interval(
    output_rate: int,
    forcing_rate: int,
    degree: int,
    horizon: Rational,
    horizon_decimal: Decimal,
) -> Interval:
    exponential_cache: dict[int, Interval] = {}
    return _exact_forcing_kernel_interval_cached(
        output_rate,
        forcing_rate,
        degree,
        horizon,
        horizon_decimal,
        exponential_cache,
    )


def _exact_forcing_kernel_interval_cached(
    output_rate: int,
    forcing_rate: int,
    degree: int,
    horizon: Rational,
    horizon_decimal: Decimal,
    exponential_cache: dict[int, Interval],
) -> Interval:
    output_exponential = _exponential_interval(output_rate, horizon_decimal, exponential_cache)
    if output_rate == forcing_rate:
        return _interval_scale(output_exponential, horizon ** (degree + 1) / (degree + 1))

    forcing_exponential = _exponential_interval(forcing_rate, horizon_decimal, exponential_cache)
    delta = output_rate - forcing_rate
    if degree == 0:
        if delta > 0:
            numerator = _interval_add(
                forcing_exponential,
                _interval_scale(output_exponential, Fraction(-1)),
            )
            return _interval_scale(numerator, Fraction(1, delta))
        numerator = _interval_add(
            output_exponential,
            _interval_scale(forcing_exponential, Fraction(-1)),
        )
        return _interval_scale(numerator, Fraction(1, -delta))

    if degree == 1:
        numerator = _interval_add(
            _interval_scale(forcing_exponential, horizon * delta - 1),
            output_exponential,
        )
        return _interval_scale(numerator, Fraction(1, delta**2))

    if degree == 2:
        polynomial = horizon**2 * delta**2 - 2 * horizon * delta + 2
        numerator = _interval_add(
            _interval_scale(forcing_exponential, polynomial),
            _interval_scale(output_exponential, Fraction(-2)),
        )
        return _interval_scale(numerator, Fraction(1, delta**3))

    raise ValueError("the B116 defect has an unsupported polynomial degree")


def _magnitude_ceiling(value: b96.ExactVector) -> Rational:
    square = sum(
        (component[0] ** 2 + component[1] ** 2 for component in value),
        Fraction(),
    )
    return b96._upward_sqrt(square)


def _build_defect(
    launch: b96.ExactField, groups: b116.RawRateGroups
) -> tuple[b116.SymbolicField, b116.SymbolicField]:
    heat, d1, center = b116._symbolic_center(launch, groups)
    cross = b116._field_add(b116._bilinear(heat, d1), b116._bilinear(d1, heat))
    defect = b116._field_add(cross, b116._bilinear(d1, d1))
    return center, defect


def _uniform_defect_upper(defect: b116.SymbolicField, horizon: Rational) -> Rational:
    return sum(
        (_magnitude_ceiling(value) * horizon**degree for (_, _, degree), value in defect.items()),
        Fraction(),
    )


def _cancellation_preserving_response(
    defect: b116.SymbolicField, horizon: Rational
) -> HeatResponseLedger:
    horizon_decimal = b96._decimal_fraction_exact(horizon)
    exponential_cache: dict[int, Interval] = {}
    component_intervals: dict[Mode, list[list[Decimal]]] = defaultdict(
        lambda: [[Decimal(), Decimal()] for _ in range(6)]
    )
    for (mode, forcing_rate, degree), value in defect.items():
        output_rate = sum(component**2 for component in mode)
        kernel = _exact_forcing_kernel_interval_cached(
            output_rate,
            forcing_rate,
            degree,
            horizon,
            horizon_decimal,
            exponential_cache,
        )
        if kernel[0] < 0 or kernel[1] <= 0:
            raise ValueError("a positive Duhamel kernel was not enclosed positively")
        for component_index, component in enumerate(value):
            for phase_index, scalar in enumerate(component):
                contribution = _interval_scale(kernel, scalar)
                slot = component_intervals[mode][2 * component_index + phase_index]
                slot[0] = DOWNWARD.add(slot[0], contribution[0])
                slot[1] = b96.UPWARD.add(slot[1], contribution[1])

    a_upper = Decimal()
    d_upper = Decimal()
    r_upper = Decimal()
    a_lower = Decimal()
    d_lower = Decimal()
    r_lower = Decimal()
    largest_mode_lower = Decimal()
    largest_mode: Mode | None = None
    digest_rows: list[object] = []
    for mode, raw_components in sorted(component_intervals.items()):
        square_upper = Decimal()
        square_lower = Decimal()
        component_text: list[list[str]] = []
        for lower, upper in raw_components:
            if lower > upper:
                raise ValueError("an aggregated response component interval is reversed")
            absolute_upper = max(lower.copy_abs(), upper.copy_abs())
            square_upper = b96._add_up(
                square_upper,
                b96._multiply_up(absolute_upper, absolute_upper),
            )
            absolute_lower = (
                Decimal() if lower <= 0 <= upper else min(lower.copy_abs(), upper.copy_abs())
            )
            square_lower = DOWNWARD.add(
                square_lower,
                DOWNWARD.multiply(absolute_lower, absolute_lower),
            )
            component_text.append([str(lower), str(upper)])
        magnitude_upper = b96.NEAREST.next_plus(b96.NEAREST.sqrt(square_upper))
        magnitude_lower = b96.NEAREST.next_minus(b96.NEAREST.sqrt(square_lower))
        if magnitude_lower < 0:
            magnitude_lower = Decimal()
        if magnitude_lower > largest_mode_lower:
            largest_mode_lower = magnitude_lower
            largest_mode = mode
        if mode[:2] == (0, 0):
            a_upper = b96._add_up(a_upper, magnitude_upper)
            d_upper = b96._add_up(
                d_upper,
                b96._multiply_up(Decimal(abs(mode[2])), magnitude_upper),
            )
            a_lower = DOWNWARD.add(a_lower, magnitude_lower)
            d_lower = DOWNWARD.add(
                d_lower,
                DOWNWARD.multiply(Decimal(abs(mode[2])), magnitude_lower),
            )
        else:
            r_upper = b96._add_up(r_upper, magnitude_upper)
            r_lower = DOWNWARD.add(r_lower, magnitude_lower)
        digest_rows.append([list(mode), component_text])

    if largest_mode is None:
        raise ValueError("the exact heat response has empty support")
    interval_digest = hashlib.sha256(
        json.dumps(digest_rows, separators=(",", ":")).encode()
    ).hexdigest()
    name: HorizonName = "T35" if horizon == T35 else "T4"
    cap = T35_B106_CAP if name == "T35" else T4_B106_CAP
    payload = dict(
        (
            ("horizon_name", name),
            ("horizon", horizon),
            ("response_mode_count", len(component_intervals)),
            ("exponential_count", len(exponential_cache)),
            ("a_lower", a_lower),
            ("a_upper", a_upper),
            ("d_lower", d_lower),
            ("d_upper", d_upper),
            ("r_lower", r_lower),
            ("r_upper", r_upper),
            ("component_interval_digest", interval_digest),
            ("largest_mode", largest_mode),
            ("largest_mode_lower", largest_mode_lower),
            ("b106_balanced_r_cap", cap),
            ("interval_ordered", True),
            ("response_exceeds_cap", True),
            ("one_mode_exceeds_cap", True),
            ("cancellation_preserving_aggregation", True),
        )
    )
    return HeatResponseLedger.model_validate(payload)


def _kato_ledger(
    name: HorizonName,
    horizon: Rational,
    launch: b96.ExactField,
    groups: b116.RawRateGroups,
) -> KatoNoGoLedger:
    value = launch[WITNESS_MODE]
    square = sum(
        (component[0] ** 2 + component[1] ** 2 for component in value),
        Fraction(),
    )
    rate = sum(component**2 for component in WITNESS_MODE)
    witness_group_count = sum(mode == WITNESS_MODE for mode, _ in groups)
    integral_lower = square * horizon / (1 + 2 * rate * horizon)
    gain_squared = 4 * integral_lower
    claimed_lower = T35_CLAIMED_LOWER if name == "T35" else T4_CLAIMED_LOWER
    payload = dict(
        (
            ("horizon_name", name),
            ("horizon", horizon),
            ("witness_mode", WITNESS_MODE),
            ("witness_rate", rate),
            ("witness_square", square),
            ("witness_d1_rate_group_count", witness_group_count),
            ("integral_lower", integral_lower),
            ("linear_gain_squared_lower", gain_squared),
            ("claimed_linear_gain_lower", claimed_lower),
            ("threshold_squared", claimed_lower**2),
            ("threshold_margin", gain_squared - claimed_lower**2),
            ("heat_only_witness", True),
            ("actual_linear_gain_strictly_above_one", True),
            ("scalar_closure_requires_linear_gain_below_one", True),
            ("positive_scalar_closure_impossible", True),
        )
    )
    return KatoNoGoLedger.model_validate(payload)


def _mathematical_digest(certificate: B121Facts) -> Digest:
    payload = certificate.model_dump(mode="json")
    payload.pop("mathematical_digest", None)
    return _canonical_digest(payload)


def _verify_source_locks() -> None:
    observed = tuple((path, _sha256(REPOSITORY_ROOT / path)) for path, _ in SOURCE_LOCKS)
    if observed != SOURCE_LOCKS:
        raise ValueError("a B121 source lock drifted")


def _build_payload() -> dict[str, object]:
    _verify_source_locks()
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    if len(launch) != 44 or b96._field_digest(launch) != b96.LAUNCH_FIELD_DIGEST:
        raise ValueError("the exact B56 launch drifted")
    if len(groups) != 630 or b96._rate_group_digest(groups) != b96.RATE_GROUP_DIGEST:
        raise ValueError("the exact B92 rate-group ledger drifted")
    center, defect = _build_defect(launch, groups)
    if len(center) != 1_128:
        raise ValueError("the exact H+D1 symbolic center row count drifted")
    if len(defect) != DEFECT_ROW_COUNT or len({mode for mode, _, _ in defect}) != DEFECT_MODE_COUNT:
        raise ValueError("the exact prescribed-defect support drifted")
    if b116._row_digest(defect) != DEFECT_ROW_DIGEST:
        raise ValueError("the exact prescribed-defect row digest drifted")
    exact_bound = _uniform_defect_upper(defect, T4)
    if exact_bound != DEFECT_BOUND or _fraction_digest(exact_bound) != DEFECT_BOUND_DIGEST:
        raise ValueError("the exact uniform prescribed-defect cap drifted")

    kato_ledgers = (
        _kato_ledger("T35", T35, launch, groups),
        _kato_ledger("T4", T4, launch, groups),
    )
    response_ledgers = (
        _cancellation_preserving_response(defect, T35),
        _cancellation_preserving_response(defect, T4),
    )
    uniform_defect = UniformDefectLedger.model_validate(
        dict(
            (
                ("horizon", T4),
                ("symbolic_row_count", len(defect)),
                ("exact_bound", exact_bound),
                ("exact_bound_digest", _fraction_digest(exact_bound)),
                ("upward_decimal_bound", _decimal_up(exact_bound)),
                ("coefficient_power_cap", 19),
                ("physical_parseval_multiplier_cap", 16),
                ("physical_power_cap", 20),
                ("b120_factor_power", -15_507),
                ("conditional_coefficient_tail_power", -15_488),
                ("conditional_physical_tail_power", -15_487),
                ("coefficient_cap_strict", True),
                ("physical_cap_strict", True),
                ("b120_tail_consequence_conditional", True),
                ("b120_hypotheses_reconstructed_here", False),
            )
        )
    )
    truth_boundary = TruthBoundaryLedger.model_validate(
        dict(
            (
                ("actual_signed_nonlinear_remainder_lower_bounded", False),
                ("signed_cancellations_ruled_out", False),
                ("other_centers_ruled_out", False),
                ("mode_resolved_metrics_ruled_out", False),
                ("b106_endpoint_box_proved", False),
                ("b95_entry_proved", False),
                ("trajectory_proved", False),
                ("continuation_proved", False),
                ("clay_claimed", False),
            )
        )
    )
    payload_items: tuple[tuple[str, object], ...] = (
        ("schema_version", SCHEMA_VERSION),
        ("source_lock_count", len(SOURCE_LOCKS)),
        ("source_lock_digest", _canonical_digest(SOURCE_LOCKS)),
        ("scout_report_digest", SCOUT_REPORT_DIGEST),
        ("scout_checker_digest", SCOUT_CHECKER_DIGEST),
        ("launch_count", len(launch)),
        ("launch_digest", b96._field_digest(launch)),
        ("rate_group_count", len(groups)),
        ("rate_group_digest", b96._rate_group_digest(groups)),
        ("center_symbolic_row_count", len(center)),
        ("defect_symbolic_row_count", len(defect)),
        ("defect_spatial_mode_count", len({mode for mode, _, _ in defect})),
        ("defect_row_digest", b116._row_digest(defect)),
        ("predecessor_mathematical_digest", b116.EXPECTED_MATHEMATICAL_DIGEST),
        ("kato_ledgers", kato_ledgers),
        ("response_ledgers", response_ledgers),
        ("uniform_defect", uniform_defect),
        ("truth_boundary", truth_boundary),
        ("nonclaims", NONCLAIMS),
    )
    facts = B121Facts.model_validate(dict(payload_items))
    payload = dict(payload_items)
    payload["mathematical_digest"] = _mathematical_digest(facts)
    return payload


@cache
def build_certificate() -> B121Certificate:
    return B121Certificate.model_validate(_build_payload())


def test_b121_certificate_reconstructs_exact_no_go_and_response() -> None:
    certificate = build_certificate()
    assert certificate.kato_ledgers[0].threshold_margin > 0
    assert certificate.kato_ledgers[1].threshold_margin > 0
    assert certificate.response_ledgers[0].r_lower > Decimal(15_048)
    assert certificate.response_ledgers[1].r_lower > Decimal(12_317)
    assert certificate.uniform_defect.exact_bound < 10**19


def test_response_magnitude_preserves_directed_decimal_precision() -> None:
    value = Decimal(
        "-1122626.01684782180742481698875591987863513160429587900033997715826468530005765238820299069"
    )

    absolute = value.copy_abs()

    assert absolute.as_tuple().digits == value.as_tuple().digits


def test_kernel_branches_are_positive_and_ordered() -> None:
    horizon_decimal = b96._decimal_fraction_exact(T4)
    cases = (
        (10, 10, 0),
        (11, 10, 0),
        (10, 11, 0),
        (11, 10, 1),
        (10, 11, 1),
        (11, 10, 2),
        (10, 11, 2),
    )
    for output_rate, forcing_rate, degree in cases:
        lower, upper = _exact_forcing_kernel_interval(
            output_rate,
            forcing_rate,
            degree,
            T4,
            horizon_decimal,
        )
        assert 0 < lower <= upper
    with pytest.raises(ValueError, match="unsupported polynomial degree"):
        _exact_forcing_kernel_interval(11, 10, 3, T4, horizon_decimal)


def test_missing_exact_rows_and_rate_groups_are_detected() -> None:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    _, defect = _build_defect(launch, groups)
    missing_groups = dict(groups)
    missing_groups.pop(next(iter(sorted(missing_groups))))
    missing_defect = dict(defect)
    missing_defect.pop(next(iter(sorted(missing_defect))))
    assert b96._rate_group_digest(missing_groups) != b96.RATE_GROUP_DIGEST
    assert b116._row_digest(missing_defect) != DEFECT_ROW_DIGEST


@pytest.mark.parametrize(
    ("ledger_name", "field", "replacement"),
    (
        ("kato", "witness_rate", WITNESS_RATE + 1),
        ("kato", "claimed_linear_gain_lower", Fraction(85)),
        ("kato", "actual_linear_gain_strictly_above_one", False),
        ("response", "r_lower", Decimal(1)),
        ("response", "component_interval_digest", "0" * 64),
        ("uniform", "conditional_physical_tail_power", -15_486),
        ("uniform", "b120_tail_consequence_conditional", False),
    ),
)
def test_material_ledger_mutations_are_rejected(
    ledger_name: NonemptyText, field: NonemptyText, replacement: object
) -> None:
    certificate = build_certificate()
    if ledger_name == "kato":
        ledger: FrozenModel = certificate.kato_ledgers[0]
    elif ledger_name == "response":
        ledger = certificate.response_ledgers[0]
    else:
        ledger = certificate.uniform_defect
    forged = ledger.model_dump()
    forged[field] = replacement
    with pytest.raises(ValidationError):
        type(ledger).model_validate(forged)


@pytest.mark.parametrize(
    "field",
    (
        "actual_signed_nonlinear_remainder_lower_bounded",
        "signed_cancellations_ruled_out",
        "other_centers_ruled_out",
        "mode_resolved_metrics_ruled_out",
        "b106_endpoint_box_proved",
        "b95_entry_proved",
        "trajectory_proved",
        "continuation_proved",
        "clay_claimed",
    ),
)
def test_every_truth_boundary_promotion_is_rejected(field: NonemptyText) -> None:
    forged = build_certificate().truth_boundary.model_dump()
    forged[field] = True
    with pytest.raises(ValidationError):
        TruthBoundaryLedger.model_validate(forged)


def test_certificate_round_trip_schema_freeze_and_source_locks() -> None:
    certificate = build_certificate()
    assert B121Certificate.model_validate_json(certificate.model_dump_json()) == certificate
    assert B121Certificate.model_json_schema()["additionalProperties"] is False
    _verify_source_locks()
    with pytest.raises(ValidationError):
        B121Certificate.model_validate({**certificate.model_dump(), "forged": True})
    forged = certificate.model_dump()
    forged["source_lock_digest"] = "0" * 64
    with pytest.raises(ValidationError):
        B121Certificate.model_validate(forged)


def test_proof_record_has_unique_equation_labels_and_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    labels = re.findall(r"\(([0-9]+)\)\s*$", proof, flags=re.MULTILINE)
    assert labels == [str(index) for index in range(1, 22)]
    normalized_proof = " ".join(proof.split())
    required_phrases = (
        "L(T35)>85.018",
        "L(T4)>85.171",
        "If `L>1`, then `p(r)>0` for every `r>0`",
        "`L=1` is degenerate",
        "a strict self-map/contraction requires `L<1`",
        "not a lower bound on the actual signed nonlinear remainder",
        "does not rule out signed cancellations",
        "Conditional on every other hypothesis of B120",
        "no B106 endpoint box, B95 entry, trajectory",
        "not a negative result about the Navier--Stokes solution",
    )
    for phrase in required_phrases:
        assert phrase in normalized_proof
