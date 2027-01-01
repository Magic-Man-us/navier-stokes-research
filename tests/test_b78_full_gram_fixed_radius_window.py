from __future__ import annotations

import hashlib
import math
import sys
from collections import deque
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b64_quadratic_stretching_two_cutoff_window as b64
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b67_cubic_stretching_two_cutoff_window as b67
import test_b75_local_tube_window as b75
import test_b76_mean_zero_multiplier_gap_window as b76
import test_b77_full_gram_one_tick_window as b77
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NegativeRational = Annotated[Fraction, Field(lt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type UnitInterval = tuple[int, int]
type QuinticCoefficients = b77.QuinticCoefficients
type ChartName = b75.ChartName
type PrimitiveIntervals = b75.PrimitiveIntervals
type ErrorQuintet = b75.ErrorQuintet
type GateMargins = b75.GateMargins

sys.set_int_max_str_digits(0)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b78-full-gram-fixed-radius-window.md"
SOURCE_B77_PROOF_PATH = REPOSITORY_ROOT / "proofs/b77-full-gram-one-tick-window.md"
SOURCE_B77_TEST_PATH = REPOSITORY_ROOT / "tests/test_b77_full_gram_one_tick_window.py"

SOURCE_B77_PROOF_DIGEST: Digest = "bffcef57a970752ca6826aa45f32faf4e33d7822fb73decd1e7f736ae7f07b8c"
SOURCE_B77_TEST_DIGEST: Digest = "0d4cf284e51aff26e3aca9b8680792d8ccceabe642f6c1975be650db94716065"

GRID_SCALE: PositiveInteger = 10**21
START_UNITS: PositiveInteger = 12_281_092_071_034_951
TARGET_UNITS: PositiveInteger = 12_281_092_098_032_386
START_HORIZON: PositiveRational = Fraction(START_UNITS, GRID_SCALE)
TARGET_HORIZON: PositiveRational = Fraction(TARGET_UNITS, GRID_SCALE)
COMMON_WINDOW: Interval = (START_HORIZON, TARGET_HORIZON)
GEOMETRIC_DIVISOR: PositiveInteger = 5
MAX_EXACT_SLAB_EVALUATIONS: PositiveInteger = 256
GLOBAL_MONOTONICITY_DOMAIN: Interval = (Fraction(1, 500_000_000), Fraction(13, 1_000_000))

EXPECTED_GLOBAL_BERNSTEIN_DIGEST: Digest = (
    "9ed20507a56f1005825b84a0fd46ad828c3f9e8831ffffe4375f037211d1db59"
)
EXPECTED_TERMINAL_RADIUS_DIGEST: Digest = (
    "b5a92f42fbfc86b33811fa39ad7b65a939045db348ae6aae57215e2f680bf66a"
)
EXPECTED_TUBE_ROW_DIGEST: Digest = (
    "7492c51b9345dd2332939c668cbfaa3220c9932be6d31205ea81163d07f7f1f3"
)
EXPECTED_TUBE_ROW_MARGIN_DIGEST: Digest = (
    "c04eaca033537d0a235239b5d394c13acc53b0dfc39cafd7f2ecef6d052bee48"
)
EXPECTED_TUBE_SLOPE_MARGIN_DIGEST: Digest = (
    "544391d68131a4f2bfa22a31b82a1f20a7d99397cc016e7eb05271812d0de791"
)
EXPECTED_TUBE_PARAMETER_DIGEST: Digest = (
    "7c5db67b02b27815bdb71ec4b8de8efdbb797dcba972e1a075e57da824024048"
)
EXPECTED_TUBE_BRANCH_DIGEST: Digest = (
    "fcde657510dc3f0b7c7e38e664b3d6a05f0e58e33a7d633d7c36d6d4496f2336"
)
EXPECTED_TUBE_MINIMUM_MARGIN_DIGEST: Digest = (
    "042e0fa7de4d4a54efaa36adfc766361bfbccd3374f66e2a5c1b33feb42d980f"
)

EXPECTED_ACCEPTED_UNIT_DOMAINS: tuple[UnitInterval, ...] = (
    (12_281_092_071_034_951, 12_281_092_092_632_899),
    (12_281_092_092_632_899, 12_281_092_096_952_489),
    (12_281_092_096_952_489, 12_281_092_097_816_407),
    (12_281_092_097_816_407, 12_281_092_097_989_191),
    (12_281_092_097_989_191, 12_281_092_098_023_747),
    (12_281_092_098_023_747, 12_281_092_098_030_659),
    (12_281_092_098_030_659, 12_281_092_098_032_041),
    (12_281_092_098_032_041, 12_281_092_098_032_317),
    (12_281_092_098_032_317, 12_281_092_098_032_345),
    (12_281_092_098_032_345, 12_281_092_098_032_373),
    (12_281_092_098_032_373, 12_281_092_098_032_378),
    (12_281_092_098_032_378, 12_281_092_098_032_384),
    (12_281_092_098_032_384, 12_281_092_098_032_385),
    (12_281_092_098_032_385, 12_281_092_098_032_386),
)
EXPECTED_REJECTED_UNIT_DOMAINS: tuple[UnitInterval, UnitInterval, UnitInterval] = (
    (12_281_092_098_032_317, 12_281_092_098_032_373),
    (12_281_092_098_032_373, 12_281_092_098_032_384),
    (12_281_092_098_032_384, 12_281_092_098_032_386),
)
EXPECTED_REJECTED_HIGH_T_DIGESTS: tuple[Digest, Digest, Digest] = (
    "3dc834ab12d3068718468acf72a296cb6d08e60b8492249f5c93c074d1d47a95",
    "de44296cbbb3a20d06c5b0fa83f57ebffba85e89533b120085e3b7fec0c2a886",
    "006dfe07e08260c8446746441fd10cead75367bd382876f33f41ba24cce9265b",
)
EXPECTED_TERMINAL_CHILD_MINIMUM_DIGESTS: tuple[Digest, Digest] = (
    "c9259a3cc4cd91cba76a31719761b5d0002309f349b237810a3437cb10b4baaf",
    "23f72a3887a6d984b5d020636bcc4f8e8bf8191a79c48d7f8186741a326c9df1",
)
EXPECTED_SCHEDULE_DOMAIN_DIGEST: Digest = (
    "8c18bcaf7694c3da5da4a27fb0c9761af724cd72f1d40929b603586b4961f432"
)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "5d5bc9c28f47c229612fbfb4b0dcff2d1cafdd0c7b77efbac74314effd96c4a1"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "a491b4f7b875b4d2acbc8f3aec55c0324b4f7834ddce07b9c8d69acd1659ff8d"
)
EXPECTED_SCHEDULE_TRANSFER_DIGEST: Digest = (
    "4af536bf00e4ceb4ddc7942604d73a85b674fdcca919e3985ef0175b08719273"
)
EXPECTED_SCHEDULE_HIGH_DIGEST: Digest = (
    "fe5e87846c28d0c7fcf9a845abb1b1137b9e61e6fded22f08e70cd69f30d7aa1"
)
EXPECTED_SCHEDULE_GRAM_CEILING_DIGEST: Digest = (
    "0b0ac4d921227ab812f26f56ca9e96c40dd65fcd786c9ff0b202523c2a1a0163"
)
EXPECTED_SCHEDULE_GRAM_CEILINGS: tuple[PositiveInteger, ...] = (
    7_096_044_103_136,
    7_096_044_103_130,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
    7_096_044_103_128,
)
EXPECTED_SCHEDULE_MINIMUM_DIGEST: Digest = (
    "23f72a3887a6d984b5d020636bcc4f8e8bf8191a79c48d7f8186741a326c9df1"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "fe2a8e50af267fcdc9de1c98dd6c6feede702d4feb7e260bc41918cf45156f36"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "08b915c019a1317ada924a49b28456d14fa884a35ad1bc81d06f4669c8dc7f99"
)
EXPECTED_ENDPOINT_MINIMUM_DIGEST: Digest = (
    "23cf5bbb6fbe19d888e4768628849cb2cea99c6ec04d0afc8f2161d30ce1b7c3"
)
EXPECTED_ADJACENT_T_PAIR_DIGEST: Digest = (
    "7ca6b7f535a72711c76cceec2c4ddf586314b8fc2279bb62417d63dd02da7891"
)
EXPECTED_ADJACENT_T_SINGLE_DIGEST: Digest = (
    "0b8118dc56e06da58d9233a7a659612b00209353838aa6c6cdf4c1c189a5ef1a"
)
EXPECTED_ADJACENT_RADIUS_DIGEST: Digest = (
    "969c689d5578ec50e9fe39182961b479919abb5489389770163fa44a340feb1e"
)
EXPECTED_ADJACENT_ROW_DIGEST: Digest = (
    "ccd4cf412514a0020504cd73609a3bb8b4f840d45a18804bc6605c06b75a1441"
)
EXPECTED_ADJACENT_ROW_MARGIN_DIGEST: Digest = (
    "4b6de66ccbe233a46ef6c2f289f0b1ffcc720cae8cd49d97c9656ed6bba9106b"
)
EXPECTED_ADJACENT_SLOPE_MARGIN_DIGEST: Digest = (
    "1c5249e4fc32cef626f2b50e1c8e8a555f92cb23cc78aea8d4b284fda816fc33"
)
EXPECTED_ADJACENT_PARAMETER_DIGEST: Digest = (
    "ef44a49c7568e21df543b809469f3d60767a6952670e140a145e3dedacb2063c"
)
EXPECTED_ADJACENT_BRANCH_DIGEST: Digest = EXPECTED_TUBE_BRANCH_DIGEST
EXPECTED_ADJACENT_MINIMUM_ROW_MARGIN_DIGEST: Digest = (
    "9f640eb0701f6d379b45ee548dece0afae4fcaf3510289bc267c2aa2415a63d7"
)

NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the certificate proves only the stated fixed-datum fixed-radius extension",
    "a failed parent box is only a failed interval enclosure and not a point failure",
    "no endpoint maximality or continuum-optimal endpoint is claimed",
    "no global point monotonicity or exclusion of later reentry is claimed",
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
    b77_proof_digest: Digest
    b77_test_digest: Digest
    b77_certificate_reconstructed: Literal[True]

    @model_validator(mode="after")
    def matches_sealed_b77(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B77 proof, executable, or certificate changed")
        return self


class GlobalMonotonicityLedger(_StrictModel):
    domain: Interval
    derivative_coefficients: QuinticCoefficients
    derivative_bernstein: QuinticCoefficients
    bernstein_digest: Digest
    all_coefficients_strictly_negative: Literal[True]
    contains_every_schedule_domain: Literal[True]

    @model_validator(mode="after")
    def reconstructs_global_gram_monotonicity(self) -> Self:
        if self != _global_monotonicity_values(GLOBAL_MONOTONICITY_DOMAIN):
            raise ValueError("the exact global Gram monotonicity certificate changed")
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
    minimum_row_margin_digest: Digest
    all_root_brackets_strict: Literal[True]
    all_branches_locked: Literal[True]
    all_slopes_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_target_tube(self) -> Self:
        if self != _tube_summary_values(TARGET_HORIZON):
            raise ValueError("the exact B78 target 256-row tube changed")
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
    minimum_margin_or_corner: Rational
    minimum_digest: Digest
    all_eight_gates_positive: Literal[True]
    all_32_corners_positive: Literal[True]
    only_full_linear_stretching_replaced: Literal[True]

    @model_validator(mode="after")
    def reconstructs_fixed_radius_slab(self) -> Self:
        expected = _slab_values(
            self.source_name,
            self.domain,
            _tube_summary_values(TARGET_HORIZON).terminal_radius,
        )
        if self != expected:
            raise ValueError("an exact B78 fixed-radius diagnostic slab changed")
        return self


class AcceptedDomainLedger(_StrictModel):
    status: Literal["accepted"]
    domain: Interval
    high_chart_t_lower: PositiveRational
    high_chart_t_digest: Digest
    slabs: tuple[SlabLedger, SlabLedger]
    margin_count: Literal[16]
    corner_count: Literal[64]
    margin_digest: Digest
    corner_digest: Digest
    minimum_margin_or_corner: PositiveRational
    minimum_digest: Digest
    h_gamma_and_corners_assessed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_accepted_domain(self) -> Self:
        expected = _domain_evaluation_values(
            self.domain,
            _tube_summary_values(TARGET_HORIZON).terminal_radius,
        )
        if self != expected:
            raise ValueError("an exact B78 accepted-domain evaluation changed")
        return self


class RejectedHighTDomainLedger(_StrictModel):
    status: Literal["rejected_high_t"]
    domain: Interval
    high_chart_t_lower: NegativeRational
    high_chart_t_digest: Digest
    rejection_source_name: Literal["high"]
    rejection_gate_name: Literal["T"]
    flattened_rejection_gate_index: Literal[2]
    h_gamma_and_corners_unassessed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_rejected_high_t_domain(self) -> Self:
        expected = _domain_evaluation_values(
            self.domain,
            _tube_summary_values(TARGET_HORIZON).terminal_radius,
        )
        if self != expected:
            raise ValueError("an exact B78 rejected-high-T evaluation changed")
        return self


type DomainEvaluation = Annotated[
    AcceptedDomainLedger | RejectedHighTDomainLedger,
    Field(discriminator="status"),
]


class RefinementLedger(_StrictModel):
    start_units: PositiveInteger
    target_units: PositiveInteger
    geometric_divisor: Literal[5]
    maximum_evaluations: Literal[256]
    initial_domains: tuple[Interval, ...]
    evaluations: tuple[DomainEvaluation, ...]
    accepted_domains: tuple[Interval, ...]
    rejected_domains: tuple[Interval, Interval, Interval]
    evaluation_count: Literal[17]
    accepted_count: Literal[14]
    rejected_count: Literal[3]
    margin_count: Literal[224]
    corner_count: Literal[896]
    transfer_value_count: Literal[140]
    b76_high_value_count: Literal[70]
    domain_digest: Digest
    margin_digest: Digest
    corner_digest: Digest
    transfer_digest: Digest
    b76_high_digest: Digest
    gram_ceiling_digest: Digest
    gram_ceilings: tuple[PositiveInteger, ...]
    minimum_margin_or_corner: PositiveRational
    minimum_digest: Digest
    rejected_high_t_digests: tuple[Digest, Digest, Digest]
    rejected_source_names: tuple[Literal["high"], Literal["high"], Literal["high"]]
    rejected_gate_names: tuple[Literal["T"], Literal["T"], Literal["T"]]
    rejected_flattened_gate_indices: tuple[Literal[2], Literal[2], Literal[2]]
    rejected_h_gamma_and_corners_unassessed: Literal[True]
    accepted_domains_only_carry_h_gamma_corner_positivity: Literal[True]
    gap_free: Literal[True]
    deterministic_midpoint_refinement: Literal[True]
    fixed_target_tube_reused: Literal[True]

    @model_validator(mode="after")
    def reconstructs_fail_closed_schedule(self) -> Self:
        expected = _refinement_values(
            self.start_units,
            self.target_units,
            _tube_summary_values(TARGET_HORIZON).terminal_radius,
        )
        if self != expected:
            raise ValueError("the exact B78 fail-closed refinement schedule changed")
        return self


class BoundaryLedger(_StrictModel):
    endpoint: AcceptedDomainLedger
    endpoint_margin_digest: Digest
    endpoint_corner_digest: Digest
    endpoint_minimum: PositiveRational
    endpoint_minimum_digest: Digest
    terminal_parent: RejectedHighTDomainLedger
    terminal_children: tuple[AcceptedDomainLedger, AcceptedDomainLedger]
    terminal_parent_failed_enclosure: Literal[True]
    terminal_children_both_pass: Literal[True]
    same_fixed_target_tube: Literal[True]
    parent_point_failure_inferred: Literal[False]
    endpoint_maximality_claimed: Literal[False]
    point_monotonicity_claimed: Literal[False]
    later_reentry_excluded: Literal[False]

    @model_validator(mode="after")
    def reconstructs_terminal_enclosure_semantics(self) -> Self:
        if self != _boundary_values(_tube_summary_values(TARGET_HORIZON).terminal_radius):
            raise ValueError("the exact B78 terminal enclosure semantics changed")
        return self


class AdjacentPointLedger(_StrictModel):
    horizon: PositiveRational
    tube_terminal_radius_digest: Digest
    tube_row_digest: Digest
    tube_row_margin_digest: Digest
    tube_slope_margin_digest: Digest
    tube_parameter_digest: Digest
    tube_branch_digest: Digest
    tube_minimum_row_margin_digest: Digest
    t_lower_enclosures: tuple[NegativeRational, NegativeRational]
    t_pair_digest: Digest
    t_single_digest: Digest
    two_chart_t_values_equal: Literal[True]
    assessed_gate_names: tuple[tuple[ChartName, Literal["T"]], ...]
    all_other_gates_unassessed: Literal[True]
    h_gamma_and_corners_unassessed: Literal[True]
    adjacent_tube_rebuilt_independently: Literal[True]
    endpoint_maximality_claimed: Literal[False]
    point_monotonicity_claimed: Literal[False]
    later_reentry_excluded: Literal[False]

    @model_validator(mode="after")
    def reconstructs_adjacent_t_only_assessment(self) -> Self:
        if self != _adjacent_point_values(TARGET_HORIZON + Fraction(1, GRID_SCALE)):
            raise ValueError("the exact B78 adjacent T-only assessment changed")
        return self


class FullGramFixedRadiusCertificate(_StrictModel):
    source_locks: SourceLocks
    global_monotonicity: GlobalMonotonicityLedger
    tube: TubeSummaryLedger
    previous_endpoint: PositiveRational
    common_window: Interval
    refinement: RefinementLedger
    boundary: BoundaryLedger
    adjacent_point: AdjacentPointLedger
    joined_to_b77: Literal[True]
    one_fixed_terminal_radius_for_every_domain: Literal[True]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_b78_certificate(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B78 full-Gram fixed-radius certificate changed")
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


def _domain(unit_interval: UnitInterval) -> Interval:
    return (
        Fraction(unit_interval[0], GRID_SCALE),
        Fraction(unit_interval[1], GRID_SCALE),
    )


def _unit_domain(domain: Interval) -> UnitInterval:
    values = tuple(value * GRID_SCALE for value in domain)
    if any(value.denominator != 1 for value in values):
        raise ValueError("a B78 domain escaped the exact 10^-21 grid")
    return cast(UnitInterval, tuple(value.numerator for value in values))


def _polynomial(coefficients: tuple[Rational, ...], value: Rational) -> Rational:
    result = Fraction()
    for coefficient in reversed(coefficients):
        result = result * value + coefficient
    return result


def _ceil_square_root(value: PositiveRational) -> PositiveInteger:
    floor = math.isqrt(value.numerator // value.denominator)
    ceiling = floor if floor**2 * value.denominator == value.numerator else floor + 1
    if not ((ceiling - 1) ** 2 < value <= ceiling**2):
        raise ValueError("the exact B78 square-root ceiling failed")
    return ceiling


@cache
def _source_lock_values() -> SourceLocks:
    proof_digest = _sha256(SOURCE_B77_PROOF_PATH)
    test_digest = _sha256(SOURCE_B77_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B77_PROOF_DIGEST, SOURCE_B77_TEST_DIGEST):
        raise ValueError("a frozen B77 source artifact changed")
    b77._certificate_values()
    return SourceLocks.model_construct(
        b77_proof_digest=proof_digest,
        b77_test_digest=test_digest,
        b77_certificate_reconstructed=True,
    )


@cache
def _global_monotonicity_values(domain: Interval) -> GlobalMonotonicityLedger:
    coefficients = b77._full_gram_values().sextic_coefficients
    derivative = cast(
        QuinticCoefficients,
        tuple((degree + 1) * coefficients[degree + 1] for degree in range(6)),
    )
    bernstein = b77._bernstein_coefficients(derivative, domain)
    digest = _fractions_digest(bernstein)
    if not all(value < 0 for value in bernstein):
        raise ValueError("the B78 Gram sextic derivative lost strict negativity")
    if not domain[0] <= START_HORIZON <= TARGET_HORIZON <= domain[1]:
        raise ValueError("the global B78 Gram monotonicity slab stopped containing the schedule")
    if digest != EXPECTED_GLOBAL_BERNSTEIN_DIGEST:
        raise ValueError(f"the frozen B78 global Bernstein fingerprint changed: {digest}")
    return GlobalMonotonicityLedger.model_construct(
        domain=domain,
        derivative_coefficients=derivative,
        derivative_bernstein=bernstein,
        bernstein_digest=digest,
        all_coefficients_strictly_negative=True,
        contains_every_schedule_domain=True,
    )


def _gram_ceiling(domain: Interval) -> PositiveInteger:
    global_ledger = _global_monotonicity_values(GLOBAL_MONOTONICITY_DOMAIN)
    if not global_ledger.domain[0] <= domain[0] <= domain[1] <= global_ledger.domain[1]:
        raise ValueError("a B78 Gram ceiling domain escaped the global Bernstein enclosure")
    coefficients = b77._full_gram_values().sextic_coefficients
    return _ceil_square_root(_polynomial(coefficients, domain[0]))


@cache
def _tube_summary_values(horizon: PositiveRational) -> TubeSummaryLedger:
    tube = b75._tube_values(horizon)
    observed = (
        tube.terminal_radius_digest,
        tube.row_digest,
        tube.row_margin_digest,
        tube.slope_margin_digest,
        tube.parameter_digest,
        tube.branch_digest,
        tube.minimum_row_margin_digest,
    )
    expected = (
        EXPECTED_TERMINAL_RADIUS_DIGEST,
        EXPECTED_TUBE_ROW_DIGEST,
        EXPECTED_TUBE_ROW_MARGIN_DIGEST,
        EXPECTED_TUBE_SLOPE_MARGIN_DIGEST,
        EXPECTED_TUBE_PARAMETER_DIGEST,
        EXPECTED_TUBE_BRANCH_DIGEST,
        EXPECTED_TUBE_MINIMUM_MARGIN_DIGEST,
    )
    if horizon != TARGET_HORIZON or observed != expected:
        raise ValueError(f"the frozen B78 target-tube fingerprints changed: {observed!r}")
    return TubeSummaryLedger.model_construct(
        horizon=horizon,
        row_count=256,
        terminal_radius=tube.terminal_radius,
        terminal_radius_digest=tube.terminal_radius_digest,
        row_digest=tube.row_digest,
        row_margin_digest=tube.row_margin_digest,
        slope_margin_digest=tube.slope_margin_digest,
        parameter_digest=tube.parameter_digest,
        branch_digest=tube.branch_digest,
        minimum_row_margin=tube.minimum_row_margin,
        minimum_row_margin_digest=tube.minimum_row_margin_digest,
        all_root_brackets_strict=tube.all_root_brackets_strict,
        all_branches_locked=tube.all_branches_locked,
        all_slopes_positive=tube.all_slopes_positive,
    )


def _transfer_errors(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> ErrorQuintet:
    previous = b75._transfer_errors(name, domain, radius)
    old_ceiling = (
        b75._joint_ceiling(domain) + domain[1] ** 2 * b64.K2_UPPER + domain[1] ** 3 * b67.K3_UPPER
    )
    new_ceiling = _gram_ceiling(domain)
    improvement = tail_generator.COMMON_DILATION**3 * radius * (old_ceiling - new_ceiling)
    if not (0 < improvement < previous[3]):
        raise ValueError("the B78 full-Gram transfer improvement changed sign or scale")
    return previous[0], previous[1], previous[2], previous[3] - improvement, previous[4]


def _primitive_intervals(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b76._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain, radius)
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
    if len(corners) != 32:
        raise ValueError("a B78 chart stopped producing exactly 32 B65 corners")
    return margins, corners


@cache
def _slab_values(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> SlabLedger:
    primitives = _primitive_intervals(name, domain, radius)
    margins, corners = _gate_values(name, primitives)
    old_ceiling = (
        b75._joint_ceiling(domain) + domain[1] ** 2 * b64.K2_UPPER + domain[1] ** 3 * b67.K3_UPPER
    )
    new_ceiling = _gram_ceiling(domain)
    improvement = tail_generator.COMMON_DILATION**3 * radius * (old_ceiling - new_ceiling)
    minimum = min((*margins, *corners))
    if not all(value > 0 for value in (*margins, *corners)):
        raise ValueError("an accepted B78 chart slab lost a gate or B65 corner")
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        terminal_radius=radius,
        full_gram_ceiling=new_ceiling,
        old_linear_ceiling=old_ceiling,
        linear_improvement=improvement,
        primitives=primitives,
        margins=margins,
        corner_count=32,
        corner_digest=_fractions_digest(corners),
        minimum_margin_or_corner=minimum,
        minimum_digest=_fraction_digest(minimum),
        all_eight_gates_positive=True,
        all_32_corners_positive=True,
        only_full_linear_stretching_replaced=True,
    )


@cache
def _domain_evaluation_values(
    domain: Interval,
    radius: PositiveRational,
) -> DomainEvaluation:
    high_primitives = _primitive_intervals("high", domain, radius)
    high_t_lower = high_primitives[3][0]
    high_t_digest = _fraction_digest(high_t_lower)
    if high_t_lower <= 0:
        return RejectedHighTDomainLedger.model_construct(
            status="rejected_high_t",
            domain=domain,
            high_chart_t_lower=high_t_lower,
            high_chart_t_digest=high_t_digest,
            rejection_source_name="high",
            rejection_gate_name="T",
            flattened_rejection_gate_index=2,
            h_gamma_and_corners_unassessed=True,
        )
    slabs = cast(
        tuple[SlabLedger, SlabLedger],
        tuple(_slab_values(name, domain, radius) for name in b75.CHART_NAMES),
    )
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))
    minimum = min((*margins, *corners))
    accepted = all(value > 0 for value in (*margins, *corners))
    if not accepted:
        raise ValueError("a B78 domain passed high-chart T but failed a later certified gate")
    return AcceptedDomainLedger.model_construct(
        status="accepted",
        domain=domain,
        high_chart_t_lower=high_t_lower,
        high_chart_t_digest=high_t_digest,
        slabs=slabs,
        margin_count=16,
        corner_count=64,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
        minimum_margin_or_corner=minimum,
        minimum_digest=_fraction_digest(minimum),
        h_gamma_and_corners_assessed=True,
    )


def _initial_geometric_schedule(start_units: int, target_units: int) -> tuple[UnitInterval, ...]:
    rows: list[UnitInterval] = []
    left = start_units
    while left < target_units:
        remaining = target_units - left
        right = target_units - remaining // GEOMETRIC_DIVISOR
        if not left < right <= target_units:
            raise ValueError("the deterministic B78 geometric schedule stopped advancing")
        rows.append((left, right))
        left = right
    return tuple(rows)


@cache
def _refinement_values(
    start_units: int,
    target_units: int,
    radius: PositiveRational,
) -> RefinementLedger:
    initial_unit_domains = _initial_geometric_schedule(start_units, target_units)
    pending = deque(initial_unit_domains)
    evaluations: list[DomainEvaluation] = []
    accepted: list[AcceptedDomainLedger] = []
    rejected: list[RejectedHighTDomainLedger] = []
    while pending:
        if len(evaluations) >= MAX_EXACT_SLAB_EVALUATIONS:
            raise ValueError("the B78 exact midpoint-refinement budget was exhausted")
        units = pending.popleft()
        evaluation = _domain_evaluation_values(_domain(units), radius)
        evaluations.append(evaluation)
        if evaluation.status == "accepted":
            accepted.append(evaluation)
            continue
        rejected.append(evaluation)
        left, right = units
        if right - left == 1:
            raise ValueError(f"the B78 schedule contains a failing one-tick slab: {units!r}")
        midpoint = (left + right) // 2
        if not left < midpoint < right:
            raise ValueError("the exact B78 midpoint subdivision stopped advancing")
        pending.appendleft((midpoint, right))
        pending.appendleft((left, midpoint))

    accepted_domains = tuple(row.domain for row in accepted)
    rejected_domains = cast(
        tuple[Interval, Interval, Interval], tuple(row.domain for row in rejected)
    )
    accepted_units = tuple(_unit_domain(domain) for domain in accepted_domains)
    rejected_units = tuple(_unit_domain(domain) for domain in rejected_domains)
    if accepted_units != EXPECTED_ACCEPTED_UNIT_DOMAINS:
        raise ValueError(f"the exact B78 accepted schedule changed: {accepted_units!r}")
    if rejected_units != EXPECTED_REJECTED_UNIT_DOMAINS:
        raise ValueError(f"the exact B78 rejected proposals changed: {rejected_units!r}")
    if (
        accepted_units[0][0] != start_units
        or accepted_units[-1][1] != target_units
        or any(left[1] != right[0] for left, right in pairwise(accepted_units))
    ):
        raise ValueError("the refined exact B78 schedule is not gap-free")

    accepted_slabs = tuple(slab for row in accepted for slab in row.slabs)
    if len(accepted_slabs) != 28:
        raise ValueError("an accepted B78 domain lacks its two certified chart slabs")
    margins = tuple(value for slab in accepted_slabs for value in slab.margins)
    corners = tuple(
        value for slab in accepted_slabs for value in b65._corner_values(slab.primitives)
    )
    transfers = tuple(
        value
        for domain in accepted_domains
        for name in b75.CHART_NAMES
        for value in _transfer_errors(name, domain, radius)
    )
    high = tuple(value for domain in accepted_domains for value in b76._high_remainders(domain[1]))
    ceilings = tuple(_gram_ceiling(domain) for domain in accepted_domains)
    flattened_domains = tuple(value for domain in accepted_domains for value in domain)
    minimum = min((*margins, *corners))
    observed = (
        _fractions_digest(flattened_domains),
        _fractions_digest(margins),
        _fractions_digest(corners),
        _fractions_digest(transfers),
        _fractions_digest(high),
        _fractions_digest(tuple(Fraction(value) for value in ceilings)),
        _fraction_digest(minimum),
        tuple(row.high_chart_t_digest for row in rejected),
    )
    expected = (
        EXPECTED_SCHEDULE_DOMAIN_DIGEST,
        EXPECTED_SCHEDULE_MARGIN_DIGEST,
        EXPECTED_SCHEDULE_CORNER_DIGEST,
        EXPECTED_SCHEDULE_TRANSFER_DIGEST,
        EXPECTED_SCHEDULE_HIGH_DIGEST,
        EXPECTED_SCHEDULE_GRAM_CEILING_DIGEST,
        EXPECTED_SCHEDULE_MINIMUM_DIGEST,
        EXPECTED_REJECTED_HIGH_T_DIGESTS,
    )
    if observed != expected:
        raise ValueError(f"the frozen B78 schedule fingerprints changed: {observed!r}")
    if not (
        len(evaluations) == 17
        and len(accepted) == 14
        and len(rejected) == 3
        and len(margins) == 224
        and len(corners) == 896
        and len(transfers) == 140
        and len(high) == 70
        and all(value > 0 for value in (*margins, *corners))
        and ceilings == EXPECTED_SCHEDULE_GRAM_CEILINGS
        and all(
            row.rejection_source_name == "high"
            and row.rejection_gate_name == "T"
            and row.flattened_rejection_gate_index == 2
            and row.h_gamma_and_corners_unassessed
            for row in rejected
        )
        and all(row.h_gamma_and_corners_assessed for row in accepted)
    ):
        raise ValueError("the B78 schedule count, positivity, or Gram-ceiling ledger changed")
    return RefinementLedger.model_construct(
        start_units=start_units,
        target_units=target_units,
        geometric_divisor=5,
        maximum_evaluations=256,
        initial_domains=tuple(_domain(units) for units in initial_unit_domains),
        evaluations=tuple(evaluations),
        accepted_domains=accepted_domains,
        rejected_domains=rejected_domains,
        evaluation_count=17,
        accepted_count=14,
        rejected_count=3,
        margin_count=224,
        corner_count=896,
        transfer_value_count=140,
        b76_high_value_count=70,
        domain_digest=observed[0],
        margin_digest=observed[1],
        corner_digest=observed[2],
        transfer_digest=observed[3],
        b76_high_digest=observed[4],
        gram_ceiling_digest=observed[5],
        gram_ceilings=ceilings,
        minimum_margin_or_corner=minimum,
        minimum_digest=observed[6],
        rejected_high_t_digests=cast(
            tuple[Digest, Digest, Digest],
            observed[7],
        ),
        rejected_source_names=("high", "high", "high"),
        rejected_gate_names=("T", "T", "T"),
        rejected_flattened_gate_indices=(2, 2, 2),
        rejected_h_gamma_and_corners_unassessed=True,
        accepted_domains_only_carry_h_gamma_corner_positivity=True,
        gap_free=True,
        deterministic_midpoint_refinement=True,
        fixed_target_tube_reused=True,
    )


@cache
def _boundary_values(radius: PositiveRational) -> BoundaryLedger:
    endpoint = _domain_evaluation_values((TARGET_HORIZON, TARGET_HORIZON), radius)
    terminal_parent = _domain_evaluation_values(_domain((TARGET_UNITS - 2, TARGET_UNITS)), radius)
    terminal_children = (
        _domain_evaluation_values(_domain((TARGET_UNITS - 2, TARGET_UNITS - 1)), radius),
        _domain_evaluation_values(_domain((TARGET_UNITS - 1, TARGET_UNITS)), radius),
    )
    if not (
        endpoint.status == "accepted"
        and terminal_parent.status == "rejected_high_t"
        and all(row.status == "accepted" for row in terminal_children)
    ):
        raise ValueError("the B78 endpoint or terminal parent-child types changed")
    accepted_endpoint = endpoint
    rejected_parent = terminal_parent
    accepted_children = cast(
        tuple[AcceptedDomainLedger, AcceptedDomainLedger],
        terminal_children,
    )
    child_digests = tuple(row.minimum_digest for row in accepted_children)
    if not (
        accepted_endpoint.margin_digest == EXPECTED_ENDPOINT_MARGIN_DIGEST
        and accepted_endpoint.corner_digest == EXPECTED_ENDPOINT_CORNER_DIGEST
        and accepted_endpoint.minimum_digest == EXPECTED_ENDPOINT_MINIMUM_DIGEST
        and rejected_parent.high_chart_t_digest == EXPECTED_REJECTED_HIGH_T_DIGESTS[-1]
        and child_digests == EXPECTED_TERMINAL_CHILD_MINIMUM_DIGESTS
    ):
        raise ValueError("the B78 endpoint or terminal parent-child enclosure changed")
    return BoundaryLedger.model_construct(
        endpoint=accepted_endpoint,
        endpoint_margin_digest=accepted_endpoint.margin_digest,
        endpoint_corner_digest=accepted_endpoint.corner_digest,
        endpoint_minimum=accepted_endpoint.minimum_margin_or_corner,
        endpoint_minimum_digest=accepted_endpoint.minimum_digest,
        terminal_parent=rejected_parent,
        terminal_children=accepted_children,
        terminal_parent_failed_enclosure=True,
        terminal_children_both_pass=True,
        same_fixed_target_tube=True,
        parent_point_failure_inferred=False,
        endpoint_maximality_claimed=False,
        point_monotonicity_claimed=False,
        later_reentry_excluded=False,
    )


@cache
def _adjacent_point_values(horizon: PositiveRational) -> AdjacentPointLedger:
    expected_horizon = TARGET_HORIZON + Fraction(1, GRID_SCALE)
    if horizon != expected_horizon:
        raise ValueError("the B78 adjacent T-only horizon changed")
    tube = b75._tube_values(horizon)
    expected_radius = Fraction(543_950_198_937_717_750_802_674_700_375_141, 10**39)
    tube_observed = (
        tube.terminal_radius_digest,
        tube.row_digest,
        tube.row_margin_digest,
        tube.slope_margin_digest,
        tube.parameter_digest,
        tube.branch_digest,
        tube.minimum_row_margin_digest,
    )
    tube_expected = (
        EXPECTED_ADJACENT_RADIUS_DIGEST,
        EXPECTED_ADJACENT_ROW_DIGEST,
        EXPECTED_ADJACENT_ROW_MARGIN_DIGEST,
        EXPECTED_ADJACENT_SLOPE_MARGIN_DIGEST,
        EXPECTED_ADJACENT_PARAMETER_DIGEST,
        EXPECTED_ADJACENT_BRANCH_DIGEST,
        EXPECTED_ADJACENT_MINIMUM_ROW_MARGIN_DIGEST,
    )
    if tube.terminal_radius != expected_radius or tube_observed != tube_expected:
        raise ValueError(f"the independently rebuilt adjacent B78 tube changed: {tube_observed!r}")
    point_domain = (horizon, horizon)
    t_values = cast(
        tuple[NegativeRational, NegativeRational],
        tuple(
            _primitive_intervals(name, point_domain, tube.terminal_radius)[3][0]
            for name in b75.CHART_NAMES
        ),
    )
    pair_digest = _fractions_digest(t_values)
    single_digest = _fraction_digest(t_values[0])
    if not (
        t_values[0] == t_values[1] < 0
        and pair_digest == EXPECTED_ADJACENT_T_PAIR_DIGEST
        and single_digest == EXPECTED_ADJACENT_T_SINGLE_DIGEST
    ):
        raise ValueError("the B78 adjacent two-chart T-only classification changed")
    return AdjacentPointLedger.model_construct(
        horizon=horizon,
        tube_terminal_radius_digest=tube.terminal_radius_digest,
        tube_row_digest=tube.row_digest,
        tube_row_margin_digest=tube.row_margin_digest,
        tube_slope_margin_digest=tube.slope_margin_digest,
        tube_parameter_digest=tube.parameter_digest,
        tube_branch_digest=tube.branch_digest,
        tube_minimum_row_margin_digest=tube.minimum_row_margin_digest,
        t_lower_enclosures=t_values,
        t_pair_digest=pair_digest,
        t_single_digest=single_digest,
        two_chart_t_values_equal=True,
        assessed_gate_names=(("high", "T"), ("low", "T")),
        all_other_gates_unassessed=True,
        h_gamma_and_corners_unassessed=True,
        adjacent_tube_rebuilt_independently=True,
        endpoint_maximality_claimed=False,
        point_monotonicity_claimed=False,
        later_reentry_excluded=False,
    )


@cache
def _certificate_values() -> FullGramFixedRadiusCertificate:
    if START_HORIZON != b77.RIGHT_HORIZON:
        raise ValueError("the B77/B78 exact endpoint join changed")
    source_locks = _source_lock_values()
    global_monotonicity = _global_monotonicity_values(GLOBAL_MONOTONICITY_DOMAIN)
    tube = _tube_summary_values(TARGET_HORIZON)
    refinement = _refinement_values(START_UNITS, TARGET_UNITS, tube.terminal_radius)
    boundary = _boundary_values(tube.terminal_radius)
    adjacent_point = _adjacent_point_values(TARGET_HORIZON + Fraction(1, GRID_SCALE))
    return FullGramFixedRadiusCertificate.model_construct(
        source_locks=source_locks,
        global_monotonicity=global_monotonicity,
        tube=tube,
        previous_endpoint=START_HORIZON,
        common_window=COMMON_WINDOW,
        refinement=refinement,
        boundary=boundary,
        adjacent_point=adjacent_point,
        joined_to_b77=True,
        one_fixed_terminal_radius_for_every_domain=True,
        nonclaims=NONCLAIMS,
    )


def test_sealed_b77_source_and_global_gram_monotonicity() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    ledger = GlobalMonotonicityLedger.model_validate(
        _global_monotonicity_values(GLOBAL_MONOTONICITY_DOMAIN).model_dump()
    )
    assert locks.b77_certificate_reconstructed
    assert ledger.domain == GLOBAL_MONOTONICITY_DOMAIN
    assert ledger.bernstein_digest == EXPECTED_GLOBAL_BERNSTEIN_DIGEST
    assert all(value < 0 for value in ledger.derivative_bernstein)
    assert ledger.contains_every_schedule_domain


def test_canonical_target_tube_and_fail_closed_fixed_radius_schedule() -> None:
    tube = TubeSummaryLedger.model_validate(_tube_summary_values(TARGET_HORIZON).model_dump())
    schedule = RefinementLedger.model_validate(
        _refinement_values(START_UNITS, TARGET_UNITS, tube.terminal_radius).model_dump()
    )
    assert tube.horizon == TARGET_HORIZON and tube.row_count == 256
    assert tube.terminal_radius_digest == EXPECTED_TERMINAL_RADIUS_DIGEST
    assert tube.row_digest == EXPECTED_TUBE_ROW_DIGEST
    assert tube.row_margin_digest == EXPECTED_TUBE_ROW_MARGIN_DIGEST
    assert tube.slope_margin_digest == EXPECTED_TUBE_SLOPE_MARGIN_DIGEST
    assert tube.parameter_digest == EXPECTED_TUBE_PARAMETER_DIGEST
    assert tube.branch_digest == EXPECTED_TUBE_BRANCH_DIGEST
    assert tube.minimum_row_margin_digest == EXPECTED_TUBE_MINIMUM_MARGIN_DIGEST
    assert schedule.evaluation_count == 17
    assert schedule.accepted_count == 14 and schedule.rejected_count == 3
    assert schedule.margin_count == 224 and schedule.corner_count == 896
    assert schedule.transfer_value_count == 140 and schedule.b76_high_value_count == 70
    assert schedule.domain_digest == EXPECTED_SCHEDULE_DOMAIN_DIGEST
    assert schedule.margin_digest == EXPECTED_SCHEDULE_MARGIN_DIGEST
    assert schedule.corner_digest == EXPECTED_SCHEDULE_CORNER_DIGEST
    assert schedule.transfer_digest == EXPECTED_SCHEDULE_TRANSFER_DIGEST
    assert schedule.b76_high_digest == EXPECTED_SCHEDULE_HIGH_DIGEST
    assert schedule.gram_ceiling_digest == EXPECTED_SCHEDULE_GRAM_CEILING_DIGEST
    assert schedule.minimum_digest == EXPECTED_SCHEDULE_MINIMUM_DIGEST
    assert schedule.gap_free and schedule.fixed_target_tube_reused
    assert schedule.rejected_source_names == ("high", "high", "high")
    assert schedule.rejected_gate_names == ("T", "T", "T")
    assert schedule.rejected_flattened_gate_indices == (2, 2, 2)
    assert schedule.rejected_high_t_digests == EXPECTED_REJECTED_HIGH_T_DIGESTS
    assert schedule.rejected_h_gamma_and_corners_unassessed
    assert schedule.accepted_domains_only_carry_h_gamma_corner_positivity


def test_endpoint_and_terminal_parent_child_enclosure_semantics() -> None:
    boundary = BoundaryLedger.model_validate(
        _boundary_values(_tube_summary_values(TARGET_HORIZON).terminal_radius).model_dump()
    )
    assert boundary.endpoint.status == "accepted"
    assert boundary.endpoint_margin_digest == EXPECTED_ENDPOINT_MARGIN_DIGEST
    assert boundary.endpoint_corner_digest == EXPECTED_ENDPOINT_CORNER_DIGEST
    assert boundary.endpoint_minimum_digest == EXPECTED_ENDPOINT_MINIMUM_DIGEST
    assert boundary.terminal_parent.status == "rejected_high_t"
    assert boundary.terminal_parent.high_chart_t_digest == EXPECTED_REJECTED_HIGH_T_DIGESTS[-1]
    assert boundary.terminal_parent.flattened_rejection_gate_index == 2
    assert boundary.terminal_parent.h_gamma_and_corners_unassessed
    assert tuple(row.minimum_digest for row in boundary.terminal_children) == (
        EXPECTED_TERMINAL_CHILD_MINIMUM_DIGESTS
    )
    assert boundary.terminal_children_both_pass and boundary.same_fixed_target_tube
    assert not boundary.parent_point_failure_inferred
    assert not boundary.endpoint_maximality_claimed
    assert not boundary.point_monotonicity_claimed
    assert not boundary.later_reentry_excluded


def test_adjacent_point_rebuild_assesses_only_two_chart_t_lower_enclosures() -> None:
    adjacent = AdjacentPointLedger.model_validate(
        _adjacent_point_values(TARGET_HORIZON + Fraction(1, GRID_SCALE)).model_dump()
    )
    assert adjacent.tube_terminal_radius_digest == EXPECTED_ADJACENT_RADIUS_DIGEST
    assert adjacent.tube_row_digest == EXPECTED_ADJACENT_ROW_DIGEST
    assert adjacent.tube_row_margin_digest == EXPECTED_ADJACENT_ROW_MARGIN_DIGEST
    assert adjacent.tube_slope_margin_digest == EXPECTED_ADJACENT_SLOPE_MARGIN_DIGEST
    assert adjacent.tube_parameter_digest == EXPECTED_ADJACENT_PARAMETER_DIGEST
    assert adjacent.tube_branch_digest == EXPECTED_ADJACENT_BRANCH_DIGEST
    assert adjacent.tube_minimum_row_margin_digest == EXPECTED_ADJACENT_MINIMUM_ROW_MARGIN_DIGEST
    assert adjacent.t_lower_enclosures[0] == adjacent.t_lower_enclosures[1] < 0
    assert adjacent.t_pair_digest == EXPECTED_ADJACENT_T_PAIR_DIGEST
    assert adjacent.t_single_digest == EXPECTED_ADJACENT_T_SINGLE_DIGEST
    assert adjacent.assessed_gate_names == (("high", "T"), ("low", "T"))
    assert adjacent.all_other_gates_unassessed and adjacent.h_gamma_and_corners_unassessed
    assert not adjacent.endpoint_maximality_claimed
    assert not adjacent.point_monotonicity_claimed
    assert not adjacent.later_reentry_excluded


def test_only_full_linear_stretching_bracket_changes_on_every_accepted_slab() -> None:
    certificate = _certificate_values()
    radius = certificate.tube.terminal_radius
    for evaluation in certificate.refinement.evaluations:
        if evaluation.status == "rejected_high_t":
            continue
        for slab in evaluation.slabs:
            old = b75._transfer_errors(slab.source_name, slab.domain, radius)
            new = _transfer_errors(slab.source_name, slab.domain, radius)
            assert old[:3] == new[:3] and old[4] == new[4]
            assert new[3] == old[3] - slab.linear_improvement > 0
            assert slab.old_linear_ceiling > slab.full_gram_ceiling
            assert slab.only_full_linear_stretching_replaced


def test_fail_closed_models_reject_source_tube_schedule_boundary_and_scope_forgery() -> None:
    certificate = _certificate_values()

    source_forgery = certificate.source_locks.model_dump()
    source_forgery["b77_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B77"):
        SourceLocks.model_validate(source_forgery)

    monotonicity_forgery = certificate.global_monotonicity.model_dump()
    monotonicity_forgery["bernstein_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="global Gram"):
        GlobalMonotonicityLedger.model_validate(monotonicity_forgery)

    tube_forgery = certificate.tube.model_dump()
    tube_forgery["terminal_radius_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="target 256-row tube"):
        TubeSummaryLedger.model_validate(tube_forgery)

    first_evaluation = certificate.refinement.evaluations[0]
    assert first_evaluation.status == "accepted"
    first_slabs = first_evaluation.slabs
    slab_forgery = first_slabs[0].model_dump()
    slab_forgery["full_gram_ceiling"] += 1
    with pytest.raises(ValidationError, match="fixed-radius diagnostic slab"):
        SlabLedger.model_validate(slab_forgery)

    evaluation_forgery = first_evaluation.model_dump()
    evaluation_forgery["margin_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="accepted-domain evaluation"):
        AcceptedDomainLedger.model_validate(evaluation_forgery)

    rejected_evaluation = next(
        row for row in certificate.refinement.evaluations if row.status == "rejected_high_t"
    )
    rejected_forgery = rejected_evaluation.model_dump()
    rejected_forgery["flattened_rejection_gate_index"] = 3
    with pytest.raises(ValidationError):
        RejectedHighTDomainLedger.model_validate(rejected_forgery)

    schedule_forgery = certificate.refinement.model_dump()
    schedule_forgery["evaluation_count"] = 16
    with pytest.raises(ValidationError):
        RefinementLedger.model_validate(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump()
    boundary_forgery["endpoint_maximality_claimed"] = True
    with pytest.raises(ValidationError):
        BoundaryLedger.model_validate(boundary_forgery)

    adjacent_forgery = certificate.adjacent_point.model_dump()
    adjacent_forgery["all_other_gates_unassessed"] = False
    with pytest.raises(ValidationError):
        AdjacentPointLedger.model_validate(adjacent_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["nonclaims"] = certificate_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="B78 full-Gram"):
        FullGramFixedRadiusCertificate.model_validate(certificate_forgery)

    extra_forgery = certificate.tube.model_dump()
    extra_forgery["unexpected"] = True
    with pytest.raises(ValidationError):
        TubeSummaryLedger.model_validate(extra_forgery)


def test_proof_records_schedule_counts_enclosure_semantics_and_nonclaims() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "bffcef57a970752ca6826aa45f32faf4e33d7822fb73decd1e7f736ae7f07b8c",
        "0d4cf284e51aff26e3aca9b8680792d8ccceabe642f6c1975be650db94716065",
        "[1/500,000,000, 13/1,000,000]",
        "fourteen accepted domains",
        "seventeen exact evaluations",
        "224 ordered gate margins",
        "896 B65 corner values",
        "140 transfer values",
        "70 B76-high values",
        "failed interval enclosure",
        "two passing one-tick children",
        "flattened gate index 2",
        "H_gamma` values and corners are unassessed",
        "Only the two chart `T` lower enclosures are assessed",
        "not an endpoint-maximality theorem",
        "no global point-monotonicity theorem",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    for phrase in required_phrases:
        assert phrase in proof, phrase


def test_deferred_full_b77_transitive_source_certificate() -> None:
    source = b77._certificate_values()
    assert source.domain[1] == START_HORIZON
    assert source.source_locks.b76_test_digest == b77.SOURCE_B76_TEST_DIGEST
    b77.test_deferred_full_b76_transitive_source_certificate()
    b77.test_deferred_six_independent_cross_action_replays()
