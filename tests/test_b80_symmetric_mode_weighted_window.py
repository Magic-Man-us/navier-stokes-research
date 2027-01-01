from __future__ import annotations

import hashlib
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
import test_b75_local_tube_window as b75
import test_b76_mean_zero_multiplier_gap_window as b76
import test_b78_full_gram_fixed_radius_window as b78
import test_b79_mode_weighted_high_window as b79
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NegativeRational = Annotated[Fraction, Field(lt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PlacementIndex = Annotated[int, Field(ge=0, le=2)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type UnitInterval = tuple[int, int]
type ChartName = b79.ChartName
type PrimitiveIntervals = b79.PrimitiveIntervals
type ErrorQuintet = b79.ErrorQuintet
type GateMargins = b79.GateMargins
type OrderedTriple = b79.OrderedTriple
type PlacementCandidates = tuple[PositiveRational, PositiveRational, PositiveRational]
type PositiveRationalOctet = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]

sys.set_int_max_str_digits(0)

REPOSITORY_ROOT = b79.REPOSITORY_ROOT
PROOF_PATH = REPOSITORY_ROOT / "proofs/b80-symmetric-mode-weighted-window.md"
SOURCE_B79_PROOF_PATH = REPOSITORY_ROOT / "proofs/b79-mode-weighted-high-window.md"
SOURCE_B79_TEST_PATH = REPOSITORY_ROOT / "tests/test_b79_mode_weighted_high_window.py"

SOURCE_B79_PROOF_DIGEST: Digest = "f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109"
SOURCE_B79_TEST_DIGEST: Digest = "8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a"

GRID_SCALE: PositiveInteger = 10**21
START_UNITS: PositiveInteger = b79.TARGET_UNITS
TARGET_UNITS: PositiveInteger = 12_877_599_369_500_853
NEXT_UNITS: PositiveInteger = TARGET_UNITS + 1
START_HORIZON: PositiveRational = Fraction(START_UNITS, GRID_SCALE)
TARGET_HORIZON: PositiveRational = Fraction(TARGET_UNITS, GRID_SCALE)
NEXT_HORIZON: PositiveRational = Fraction(NEXT_UNITS, GRID_SCALE)
COMMON_WINDOW: Interval = (START_HORIZON, TARGET_HORIZON)
GEOMETRIC_DIVISOR: PositiveInteger = 5
MAX_EXACT_SLAB_EVALUATIONS: PositiveInteger = 256

EXPECTED_RECORD_DIGEST: Digest = "3d7b10544a0c35a5f7c05d3e547a36fc08f67c836d3ca54075efe6de91072eb1"
EXPECTED_DEGREE_DIGEST: Digest = "6a9f07a88de2b2ba64f57c4cf4b278e19506890cb88045852f72a6ca7cffe54d"
EXPECTED_DEGREE_RECOVERY_DIGEST: Digest = (
    "47d849d98e15dc11b99e524bc1fdc5d249b8ae5ce04caf50100d846a56c2f5ed"
)
EXPECTED_SELECTION_DIGEST: Digest = (
    "4ec4218236f567f16f3dfb69fa92b12fad1aaccf9ce7ee269499bc48a894c719"
)
EXPECTED_ENDPOINT_OLD_DIGEST: Digest = (
    "44d3e0857cced404457a2000742383b14d07f3749e46441304954dca7a8247b2"
)
EXPECTED_ENDPOINT_NEW_DIGEST: Digest = (
    "52a6feb8d33cf01367c963942ef9e6def7cbe6fde12a599f3f0a24f34ea05436"
)
EXPECTED_ENDPOINT_RECOVERY_DIGEST: Digest = (
    "d490c9fa28b869ee93cecc925331fc4337e2959edecd7c08f3b1c1f746ca0dbb"
)
EXPECTED_ENDPOINT_RATIO_DIGEST: Digest = (
    "abc773fde48450535f5328d642ba1fd194a46287ebca7c6bc015210198f90541"
)
EXPECTED_PROBE_OLD_DIGEST: Digest = (
    "375fefdedfc49858b2e73b7ccfcee51b132c3a5a010354fa529293341248ba2c"
)
EXPECTED_PROBE_NEW_DIGEST: Digest = (
    "ea00352b464229ad60d5f182c59ff10297c8b45fabad613735571124369710b6"
)
EXPECTED_PROBE_RECOVERY_DIGEST: Digest = (
    "b58c92ae45011f4faec1718f7ad12e1e04f0d31ec440fbf56c949ebf348fced2"
)
EXPECTED_PROBE_T_PAIR_DIGEST: Digest = (
    "b1b7ac0fc1bcb34bf9a3019ac8848b2a2a55aed974b9fd9af05b69cf85689b1c"
)
EXPECTED_PROBE_T_SINGLE_DIGEST: Digest = (
    "cd4b21716b3ec5ceaac7138a2655c582909ed8d25becd5206ee6eebdb3f9ac67"
)

EXPECTED_TARGET_TUBE_DIGESTS: tuple[Digest, Digest, Digest, Digest, Digest, Digest, Digest] = (
    "a075087ce150179664fdf02e73efd79572de1dfdcba036af7db5b11c64682146",
    "1207db8e92fe060d81595bfeb05fa324c1d58bca8de3d6317dd6a7160c80e147",
    "170bc859d59beb73887361ece1e18b709162c31bc5f5bd56c7e7d145cb6b8581",
    "70f05516deae52adb39bd6b8da9d08ef7cf59dae7f190ef52766a9cffbf3c3ee",
    "280e65b5bae7d2d5d8c32f579320ef187b7d01e5fc25564cec1d60c55062e2d6",
    "5ccf6c0922ab80f1fd5a8067c2e128c7dee4f5293350594fe445a5e08c874683",
    "18ba471d1d0eef65c8dc03362bd20a86cc994a177004342be4a9a4e315ffc4d9",
)
EXPECTED_NEXT_TUBE_DIGESTS: tuple[Digest, Digest, Digest, Digest, Digest, Digest, Digest] = (
    "6095a2df39ec853b12febf10339b171a7b6d7da85fbb02caba454f8fb5c3f4ad",
    "2824a3c345eae422107cb47a529bc36f6ab5f927e5178963b94a1c220100c6b4",
    "e0b2baf4e17b72b467a5d5c221b50385ae8ae082d210b9f870d5345cd34898f0",
    "5afb10a767974962560b665698df735cc1f5a58873c94e2c826ab4f8f59acc02",
    "f2c391c66e4ad0ff5336d472c0a9b2a4642a437e375a30615238f8689628fcbf",
    "5ccf6c0922ab80f1fd5a8067c2e128c7dee4f5293350594fe445a5e08c874683",
    "64fdfd3fd9603322228410edc3ca2e86731bae4441bfe14bc715b0f68c480c39",
)

EXPECTED_INITIAL_UNIT_DOMAINS: tuple[UnitInterval, ...] = (
    (12_500_000_000_000_000, 12_802_079_495_600_683),
    (12_802_079_495_600_683, 12_862_495_394_720_819),
    (12_862_495_394_720_819, 12_874_578_574_544_847),
    (12_874_578_574_544_847, 12_876_995_210_509_652),
    (12_876_995_210_509_652, 12_877_478_537_702_613),
    (12_877_478_537_702_613, 12_877_575_203_141_205),
    (12_877_575_203_141_205, 12_877_594_536_228_924),
    (12_877_594_536_228_924, 12_877_598_402_846_468),
    (12_877_598_402_846_468, 12_877_599_176_169_976),
    (12_877_599_176_169_976, 12_877_599_330_834_678),
    (12_877_599_330_834_678, 12_877_599_361_767_618),
    (12_877_599_361_767_618, 12_877_599_367_954_206),
    (12_877_599_367_954_206, 12_877_599_369_191_524),
    (12_877_599_369_191_524, 12_877_599_369_438_988),
    (12_877_599_369_438_988, 12_877_599_369_488_480),
    (12_877_599_369_488_480, 12_877_599_369_498_379),
    (12_877_599_369_498_379, 12_877_599_369_500_359),
    (12_877_599_369_500_359, 12_877_599_369_500_755),
    (12_877_599_369_500_755, 12_877_599_369_500_834),
    (12_877_599_369_500_834, 12_877_599_369_500_850),
    (12_877_599_369_500_850, 12_877_599_369_500_853),
)
EXPECTED_ACCEPTED_UNIT_DOMAINS: tuple[UnitInterval, ...] = (
    (12_500_000_000_000_000, 12_651_039_747_800_341),
    (12_651_039_747_800_341, 12_802_079_495_600_683),
    (12_802_079_495_600_683, 12_832_287_445_160_751),
    (12_832_287_445_160_751, 12_862_495_394_720_819),
    *EXPECTED_INITIAL_UNIT_DOMAINS[2:],
)
EXPECTED_REJECTED_UNIT_DOMAINS: tuple[UnitInterval, UnitInterval] = (
    EXPECTED_INITIAL_UNIT_DOMAINS[0],
    EXPECTED_INITIAL_UNIT_DOMAINS[1],
)
EXPECTED_REJECTED_HIGH_T_DIGESTS: tuple[Digest, Digest] = (
    "f4b4d40e61ad54f2c519960acb531f8fabb78052d327bf7f1f59863d51e593e6",
    "66c5d447f673f8c3d2ee1b9a4f0a676c78f4879b083d4de1b91882b09dc157d8",
)
EXPECTED_REJECTED_HIGH_T_TUPLE_DIGEST: Digest = (
    "0d328b0c6c9cb65f794cf70751f32fbfbabfd89fdbda302efa4cf24e272ce4b5"
)
EXPECTED_INITIAL_DOMAIN_DIGEST: Digest = (
    "5dffe5d53b2b831ed15ba656ea74e5cb16956b217a08bba1951c20614b1a81aa"
)
EXPECTED_SCHEDULE_DIGESTS: tuple[Digest, Digest, Digest, Digest, Digest, Digest, Digest, Digest] = (
    "253c3ba48f0de0ade987d11abd042445d515a109694efe98d24c8a038cf5f05c",
    "ef106c10887812adf306a25d78fefaa4040b1655f90e5051ceea4aa419ee479f",
    "be59b8e71335eb1462ca618eb95e71e34ecc907ae1eba0fd0466655dc0d5a31a",
    "b73be77d65f883151b7d3818bc73a071943cb8bb799c7de0c07ec0980dc73bd6",
    "0f143791fb998c87d4ddc317ce9c5c67d011af3fd98d839a6c5b350585e3a711",
    "0dbe5d702512563da73f2664da609576eb4be9a4e22e3ba814c017e97e3c5031",
    "55d6729983cbc8b9d65525faa6ad01119baceec97f3cef1570a5679eae969eca",
    "b80e80f48f16535bec9efd2acb9e30f3b8e0497ea64f1cfc300554fbed3da87d",
)
EXPECTED_SCHEDULE_GRAM_CEILINGS: tuple[PositiveInteger, ...] = (
    7_095_976_079_532,
    7_095_929_151_887,
    7_095_882_229_595,
    7_095_872_845_778,
    7_095_863_462_176,
    7_095_859_708_796,
    7_095_858_958_124,
    7_095_858_807_989,
    7_095_858_777_962,
    7_095_858_771_957,
    7_095_858_770_756,
    7_095_858_770_516,
    7_095_858_770_468,
    7_095_858_770_458,
    7_095_858_770_456,
    7_095_858_770_456,
    7_095_858_770_456,
    7_095_858_770_456,
    7_095_858_770_456,
    7_095_858_770_456,
    7_095_858_770_456,
    7_095_858_770_456,
    7_095_858_770_456,
)

EXPECTED_TARGET_POINT_MARGIN_DIGEST: Digest = (
    "ab3a2b6bf631102c1fb54ddde9f5dbbbc7c0fb07872ec0c64b70a2b22b0195e3"
)
EXPECTED_TARGET_POINT_CORNER_DIGEST: Digest = (
    "bb56dc9ffda9ed1cd6bba6ed9e9c3093ad048e9e62547f6427bedd487276ef05"
)
EXPECTED_TARGET_POINT_MINIMUM_DIGEST: Digest = (
    "1901d19483605a14e1a3bb97b97ebb852cee80d996b687f0157c50452cab7611"
)
EXPECTED_TARGET_ONE_TICK_MINIMUM_DIGEST: Digest = (
    "b814c5e0cd6d8de7db63fd7affad1107ccf343d9aad8b214dea9ac3ba220f53b"
)
EXPECTED_TARGET_ONE_TICK_COMBINED_DIGEST: Digest = (
    "32b8d44d5f3f06739a4038dc4a4f367d9e849e29ffb7a92b1167a34c5e3c5d81"
)
EXPECTED_NEXT_POINT_COMBINED_DIGEST: Digest = (
    "fcce96a70d970c6e02ea213bb30c082ff85976fcc22aed8686caa9e7a0afbe42"
)
EXPECTED_NEXT_POINT_MINIMUM_DIGEST: Digest = (
    "3b1ec67d0155d9efa72380fd89825618a391c86f6505550675fbd694cbf1be23"
)
EXPECTED_NEXT_ONE_TICK_HIGH_T_DIGEST: Digest = (
    "d10d2c03ca3edbf0150ce7ca7966b874a79c519d24cba609454512f15313385f"
)

NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the fixed-datum local enclosure is not an arbitrary-data theorem",
    "the adjacent tested point and one-tick records do not prove maximality",
    "no point or enclosure monotonicity theorem is claimed",
    "later pass reentry is not excluded",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SourceLocks(_StrictModel):
    b79_proof_digest: Digest
    b79_test_digest: Digest
    b79_source_bytes_locked: Literal[True]
    b79_certificate_reconstructed_ordinarily: Literal[True]
    full_b79_transitive_replay_deferred: Literal[True]

    @model_validator(mode="after")
    def reconstructs_b79_source_locks(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B79 source or ordinary certificate changed")
        return self


class SymmetricHighLedger(_StrictModel):
    ordered_indices: tuple[OrderedTriple, ...]
    placement_candidates: tuple[PlacementCandidates, ...]
    selected_placements: tuple[PlacementIndex, ...]
    ordered_records: tuple[PositiveRational, ...]
    ordered_record_count: Literal[90]
    ordered_record_digest: Digest
    degree_coefficients: PositiveRationalOctet
    degree_coefficient_digest: Digest
    degree_recoveries: tuple[NonnegativeRational, ...]
    degree_recovery_digest: Digest
    strict_record_improvement_count: Literal[51]
    unchanged_record_count: Literal[39]
    minimum_tie_multiplicities: tuple[Literal[66], Literal[21], Literal[3]]
    canonical_selection_counts: tuple[Literal[39], Literal[29], Literal[22]]
    selection_digest: Digest
    first_degree: Literal[5]
    last_degree: Literal[12]
    sole_polarization_denominator: Literal[6]
    symmetric_trilinear_placement_identity_used: Literal[True]
    all_90_ordered_records_retained: Literal[True]
    no_extra_symmetry_factor: Literal[True]
    a4_uniform_kappa_m4_fallback_only: Literal[True]
    endpoint: PositiveRational
    endpoint_old_high: PositiveRational
    endpoint_new_high: PositiveRational
    endpoint_recovery: PositiveRational
    endpoint_old_digest: Digest
    endpoint_new_digest: Digest
    endpoint_recovery_digest: Digest
    endpoint_new_over_old: PositiveRational
    endpoint_ratio_digest: Digest
    probe_horizon: PositiveRational
    probe_old_high: PositiveRational
    probe_new_high: PositiveRational
    probe_recovery: PositiveRational
    probe_old_digest: Digest
    probe_new_digest: Digest
    probe_recovery_digest: Digest
    probe_t_lower_enclosures: tuple[NegativeRational, NegativeRational]
    probe_t_pair_digest: Digest
    probe_t_single_digest: Digest
    probe_remains_t_negative: Literal[True]

    @model_validator(mode="after")
    def reconstructs_symmetric_high(self) -> Self:
        if self != _symmetric_high_values():
            raise ValueError("the B80 exact symmetric ordered high polynomial changed")
        return self


class TubeLedger(_StrictModel):
    role: Literal["schedule_target", "next_point"]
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
    cubic_row_count: Literal[18]
    first_cubic_row: Literal[239]
    canonical_b75_row_constructor_reused: Literal[True]
    all_root_brackets_strict: Literal[True]
    all_branches_locked: Literal[True]
    all_slopes_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_parameterized_tube(self) -> Self:
        if self != _tube_values(self.horizon):
            raise ValueError("an exact B80 parameterized canonical tube changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    terminal_radius: PositiveRational
    primitives: PrimitiveIntervals
    margins: GateMargins
    corners: tuple[Rational, ...]
    full_gram_ceiling: PositiveInteger
    t_high: PositiveRational
    t_high_digest: Digest
    all_eight_gates_positive: Literal[True]
    all_32_corners_positive: Literal[True]
    high_t_checked_before_b65: Literal[True]
    transfer_unchanged_from_b78: Literal[True]
    only_t_high_changed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_accepted_slab(self) -> Self:
        if self != _slab_values(self.source_name, self.domain, self.terminal_radius):
            raise ValueError("an exact B80 accepted chart slab changed")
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
    combined_digest: Digest
    minimum_margin_or_corner: PositiveRational
    minimum_digest: Digest
    h_gamma_and_corners_assessed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_accepted_domain(self) -> Self:
        rebuilt = _domain_evaluation_values(self.domain, self.slabs[0].terminal_radius)
        if rebuilt.status != "accepted" or self != rebuilt:
            raise ValueError("an exact B80 accepted-domain evaluation changed")
        return self


class RejectedHighTDomainLedger(_StrictModel):
    status: Literal["rejected_high_t"]
    domain: Interval
    terminal_radius: PositiveRational
    high_chart_t_lower: NegativeRational
    high_chart_t_digest: Digest
    rejection_source_name: Literal["high"]
    rejection_gate_name: Literal["T"]
    flattened_rejection_gate_index: Literal[2]
    h_gamma_and_corners_unassessed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_rejected_high_t_domain(self) -> Self:
        rebuilt = _domain_evaluation_values(self.domain, self.terminal_radius)
        if rebuilt.status != "rejected_high_t" or self != rebuilt:
            raise ValueError("an exact B80 rejected high-T evaluation changed")
        return self


type DomainEvaluation = Annotated[
    AcceptedDomainLedger | RejectedHighTDomainLedger,
    Field(discriminator="status"),
]


class ScheduleLedger(_StrictModel):
    start_units: Literal[12500000000000000]
    target_units: Literal[12877599369500853]
    geometric_divisor: Literal[5]
    maximum_evaluations: Literal[256]
    initial_unit_domains: tuple[UnitInterval, ...]
    initial_domain_digest: Digest
    evaluations: tuple[DomainEvaluation, ...]
    accepted_domains: tuple[Interval, ...]
    rejected_domains: tuple[Interval, Interval]
    evaluation_count: Literal[25]
    accepted_count: Literal[23]
    rejected_count: Literal[2]
    margin_count: Literal[368]
    corner_count: Literal[1472]
    transfer_value_count: Literal[230]
    high_value_count: Literal[115]
    symmetric_stretching_high_count: Literal[23]
    gram_ceiling_count: Literal[23]
    domain_digest: Digest
    margin_digest: Digest
    corner_digest: Digest
    transfer_digest: Digest
    high_digest: Digest
    symmetric_stretching_high_digest: Digest
    gram_ceiling_digest: Digest
    gram_ceilings: tuple[PositiveInteger, ...]
    minimum_margin_or_corner: PositiveRational
    minimum_digest: Digest
    rejected_high_t_digests: tuple[Digest, Digest]
    rejected_high_t_tuple_digest: Digest
    rejected_source_names: tuple[Literal["high"], Literal["high"]]
    rejected_gate_names: tuple[Literal["T"], Literal["T"]]
    rejected_flattened_gate_indices: tuple[Literal[2], Literal[2]]
    rejected_h_gamma_and_corners_unassessed: Literal[True]
    accepted_domains_only_carry_h_gamma_corner_positivity: Literal[True]
    gap_free: Literal[True]
    deterministic_midpoint_refinement: Literal[True]
    fixed_target_tube_reused: Literal[True]

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the exact B80 fail-closed gap-free schedule changed")
        return self


class PointLedger(_StrictModel):
    role: Literal["schedule_endpoint", "next_point"]
    horizon: PositiveRational
    tube: TubeLedger
    margins: tuple[Rational, ...]
    corners: tuple[Rational, ...]
    margin_digest: Digest
    corner_digest: Digest
    combined_digest: Digest
    minimum_margin_or_corner: PositiveRational
    minimum_digest: Digest
    all_gates_and_corners_assessed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_point(self) -> Self:
        if self != _point_values(self.horizon):
            raise ValueError("an exact B80 degenerate point evaluation changed")
        return self


class BoundaryLedger(_StrictModel):
    schedule_endpoint_point: PointLedger
    target_one_tick: AcceptedDomainLedger
    next_point: PointLedger
    next_one_tick: RejectedHighTDomainLedger
    target_one_tick_minimum_digest: Digest
    target_one_tick_combined_digest: Digest
    next_point_minimum_digest: Digest
    next_point_combined_digest: Digest
    next_one_tick_high_t_digest: Digest
    point_and_enclosure_use_same_next_tube: Literal[True]
    next_point_passes_while_preceding_one_tick_enclosure_fails: Literal[True]
    failed_enclosure_does_not_imply_point_failure: Literal[True]
    endpoint_maximality_claimed: Literal[False]
    point_monotonicity_claimed: Literal[False]
    enclosure_monotonicity_claimed: Literal[False]
    later_reentry_excluded: Literal[False]

    @model_validator(mode="after")
    def reconstructs_boundary_semantics(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the exact B80 point/enclosure boundary semantics changed")
        return self


class SymmetricModeWeightedCertificate(_StrictModel):
    source_locks: SourceLocks
    symmetric_high: SymmetricHighLedger
    target_tube: TubeLedger
    next_tube: TubeLedger
    previous_endpoint: PositiveRational
    target_endpoint: PositiveRational
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    joined_to_b79: Literal[True]
    one_fixed_target_radius_for_every_schedule_domain: Literal[True]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_b80_certificate(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B80 symmetric-mode-weighted certificate changed")
        return self


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _fractions_digest(values: tuple[Rational, ...]) -> Digest:
    digest = hashlib.sha256()
    for value in values:
        digest.update(f"{value.numerator}/{value.denominator};".encode())
    return digest.hexdigest()


def _domain(units: UnitInterval) -> Interval:
    return Fraction(units[0], GRID_SCALE), Fraction(units[1], GRID_SCALE)


def _unit_domain(domain: Interval) -> UnitInterval:
    units = tuple(value * GRID_SCALE for value in domain)
    if any(value.denominator != 1 for value in units):
        raise ValueError("a B80 domain left the locked 10^-21 grid")
    return int(units[0]), int(units[1])


@cache
def _source_lock_values() -> SourceLocks:
    observed = _sha256(SOURCE_B79_PROOF_PATH), _sha256(SOURCE_B79_TEST_PATH)
    if observed != (SOURCE_B79_PROOF_DIGEST, SOURCE_B79_TEST_DIGEST):
        raise ValueError(f"the frozen B79 source bytes changed: {observed!r}")
    b79._certificate_values()
    return SourceLocks.model_construct(
        b79_proof_digest=observed[0],
        b79_test_digest=observed[1],
        b79_source_bytes_locked=True,
        b79_certificate_reconstructed_ordinarily=True,
        full_b79_transitive_replay_deferred=True,
    )


@cache
def _symmetric_high_values() -> SymmetricHighLedger:
    old = b79._one_sided_high_values()
    moments = b79._effective_moment_values()
    standard = moments.old_moments
    effective = moments.effective_moments_a
    dilation = tail_generator.COMMON_DILATION
    candidates = tuple(
        (
            effective[first] * standard[middle] * standard[right],
            effective[middle] * standard[first] * standard[right],
            effective[right] * standard[first] * standard[middle],
        )
        for first, middle, right in old.ordered_indices
    )
    selected = tuple(row.index(min(row)) for row in candidates)
    records = tuple(dilation**6 * min(row) / 6 for row in candidates)
    coefficients = cast(
        "PositiveRationalOctet",
        tuple(
            sum(
                (
                    value
                    for index, value in zip(old.ordered_indices, records, strict=True)
                    if sum(index) == degree
                ),
                start=Fraction(),
            )
            for degree in range(5, 13)
        ),
    )
    recoveries = tuple(
        old_value - new_value
        for old_value, new_value in zip(old.degree_coefficients, coefficients, strict=True)
    )
    strict_improvements = sum(
        new < old_value for new, old_value in zip(records, old.ordered_records, strict=True)
    )
    tie_multiplicities = tuple(
        sum(row.count(min(row)) == count for row in candidates) for count in (1, 2, 3)
    )
    selection_counts = tuple(selected.count(index) for index in range(3))
    endpoint_old = b79._weighted_high(START_HORIZON)
    endpoint_new = _symmetric_weighted_high_from_coefficients(coefficients, START_HORIZON)
    endpoint_recovery = endpoint_old - endpoint_new
    probe = b79._rejected_high_t_probe_values()
    probe_old = b79._weighted_high(b79.REJECTED_PROBE_HORIZON)
    probe_new = _symmetric_weighted_high_from_coefficients(
        coefficients,
        b79.REJECTED_PROBE_HORIZON,
    )
    probe_recovery = probe_old - probe_new
    probe_t = cast(
        "tuple[NegativeRational, NegativeRational]",
        tuple(value + probe_recovery for value in probe.t_lower_enclosures),
    )
    observed = (
        _fractions_digest(records),
        _fractions_digest(coefficients),
        _fractions_digest(recoveries),
        hashlib.sha256(bytes(selected)).hexdigest(),
        _fraction_digest(endpoint_old),
        _fraction_digest(endpoint_new),
        _fraction_digest(endpoint_recovery),
        _fraction_digest(endpoint_new / endpoint_old),
        _fraction_digest(probe_old),
        _fraction_digest(probe_new),
        _fraction_digest(probe_recovery),
        _fractions_digest(probe_t),
        _fraction_digest(probe_t[0]),
    )
    expected = (
        EXPECTED_RECORD_DIGEST,
        EXPECTED_DEGREE_DIGEST,
        EXPECTED_DEGREE_RECOVERY_DIGEST,
        EXPECTED_SELECTION_DIGEST,
        EXPECTED_ENDPOINT_OLD_DIGEST,
        EXPECTED_ENDPOINT_NEW_DIGEST,
        EXPECTED_ENDPOINT_RECOVERY_DIGEST,
        EXPECTED_ENDPOINT_RATIO_DIGEST,
        EXPECTED_PROBE_OLD_DIGEST,
        EXPECTED_PROBE_NEW_DIGEST,
        EXPECTED_PROBE_RECOVERY_DIGEST,
        EXPECTED_PROBE_T_PAIR_DIGEST,
        EXPECTED_PROBE_T_SINGLE_DIGEST,
    )
    if not (
        len(records) == len(candidates) == len(selected) == 90
        and observed == expected
        and strict_improvements == 51
        and tie_multiplicities == (66, 21, 3)
        and selection_counts == (39, 29, 22)
        and all(
            new <= old_value for new, old_value in zip(records, old.ordered_records, strict=True)
        )
        and all(value >= 0 for value in recoveries)
        and probe_t[0] == probe_t[1] < 0
    ):
        raise ValueError("the exact B80 symmetry, recovery, or selection ledger changed")
    return SymmetricHighLedger.model_construct(
        ordered_indices=old.ordered_indices,
        placement_candidates=candidates,
        selected_placements=selected,
        ordered_records=records,
        ordered_record_count=90,
        ordered_record_digest=observed[0],
        degree_coefficients=coefficients,
        degree_coefficient_digest=observed[1],
        degree_recoveries=recoveries,
        degree_recovery_digest=observed[2],
        strict_record_improvement_count=51,
        unchanged_record_count=39,
        minimum_tie_multiplicities=(66, 21, 3),
        canonical_selection_counts=(39, 29, 22),
        selection_digest=observed[3],
        first_degree=5,
        last_degree=12,
        sole_polarization_denominator=6,
        symmetric_trilinear_placement_identity_used=True,
        all_90_ordered_records_retained=True,
        no_extra_symmetry_factor=True,
        a4_uniform_kappa_m4_fallback_only=True,
        endpoint=START_HORIZON,
        endpoint_old_high=endpoint_old,
        endpoint_new_high=endpoint_new,
        endpoint_recovery=endpoint_recovery,
        endpoint_old_digest=observed[4],
        endpoint_new_digest=observed[5],
        endpoint_recovery_digest=observed[6],
        endpoint_new_over_old=endpoint_new / endpoint_old,
        endpoint_ratio_digest=observed[7],
        probe_horizon=b79.REJECTED_PROBE_HORIZON,
        probe_old_high=probe_old,
        probe_new_high=probe_new,
        probe_recovery=probe_recovery,
        probe_old_digest=observed[8],
        probe_new_digest=observed[9],
        probe_recovery_digest=observed[10],
        probe_t_lower_enclosures=probe_t,
        probe_t_pair_digest=observed[11],
        probe_t_single_digest=observed[12],
        probe_remains_t_negative=True,
    )


def _symmetric_weighted_high_from_coefficients(
    coefficients: tuple[Rational, ...],
    horizon: Rational,
) -> Rational:
    return sum(
        (coefficient * horizon**degree for degree, coefficient in enumerate(coefficients, start=5)),
        start=Fraction(),
    )


def _symmetric_weighted_high(horizon: PositiveRational) -> PositiveRational:
    return _symmetric_weighted_high_from_coefficients(
        _symmetric_high_values().degree_coefficients,
        horizon,
    )


def _high_remainders(horizon: PositiveRational) -> ErrorQuintet:
    old = b76._high_remainders(horizon)
    revised = _symmetric_weighted_high(horizon)
    if not 0 < revised < b79._weighted_high(horizon) < old[3]:
        raise ValueError("the B80 symmetric stretching high ordering changed")
    return old[0], old[1], old[2], revised, old[4]


def _tube_digests(rows: tuple[b75.TubeRowLedger, ...]) -> tuple[Digest, ...]:
    branches = tuple(row.branch == "cubic" for row in rows)
    minimum = min(row.residual_margin for row in rows)
    return (
        _fraction_digest(rows[-1].radius),
        b75._interleaved_row_digest(rows),
        _fractions_digest(tuple(row.residual_margin for row in rows)),
        _fractions_digest(tuple(row.slope_margin for row in rows)),
        _fractions_digest(tuple(value for row in rows for value in (row.beta, row.alpha))),
        hashlib.sha256(bytes(branches)).hexdigest(),
        _fraction_digest(minimum),
    )


@cache
def _tube_values(horizon: PositiveRational) -> TubeLedger:
    if horizon == TARGET_HORIZON:
        role: Literal["schedule_target", "next_point"] = "schedule_target"
        expected = EXPECTED_TARGET_TUBE_DIGESTS
    elif horizon == NEXT_HORIZON:
        role = "next_point"
        expected = EXPECTED_NEXT_TUBE_DIGESTS
    else:
        raise ValueError("B80 only seals the schedule-target and next-point canonical tubes")
    rows = b79._parameterized_tube_rows(horizon)
    branches = tuple(row.branch == "cubic" for row in rows)
    minimum = min(row.residual_margin for row in rows)
    observed = _tube_digests(rows)
    if not (
        len(rows) == b75.ROW_COUNT == 256
        and all(left.radius < right.radius for left, right in pairwise(rows))
        and all(row.lower_residual <= 0 < row.residual_margin for row in rows)
        and all(row.branch_margin > 0 and row.slope_margin > 0 for row in rows)
        and sum(branches) == 18
        and branches.index(True) + 1 == 239
        and observed == expected
    ):
        raise ValueError(f"the exact B80 parameterized canonical tube changed: {observed!r}")
    return TubeLedger.model_construct(
        role=role,
        horizon=horizon,
        row_count=256,
        terminal_radius=rows[-1].radius,
        terminal_radius_digest=observed[0],
        row_digest=observed[1],
        row_margin_digest=observed[2],
        slope_margin_digest=observed[3],
        parameter_digest=observed[4],
        branch_digest=observed[5],
        minimum_row_margin=minimum,
        minimum_row_margin_digest=observed[6],
        cubic_row_count=18,
        first_cubic_row=239,
        canonical_b75_row_constructor_reused=True,
        all_root_brackets_strict=True,
        all_branches_locked=True,
        all_slopes_positive=True,
    )


@cache
def _primitive_intervals(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = _high_remainders(domain[1])
    transfer = b78._transfer_errors(name, domain, radius)
    return cast(
        "PrimitiveIntervals",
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


@cache
def _slab_values(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> SlabLedger:
    primitives = _primitive_intervals(name, domain, radius)
    if primitives[3][0] <= 0:
        raise ValueError("a B80 proposal failed T before the B65 vertex step")
    margins, corners = b78._gate_values(name, primitives)
    if len(corners) != 32 or not all(value > 0 for value in (*margins, *corners)):
        raise ValueError("an accepted B80 slab lost a gate or B65 corner")
    old_high = b76._high_remainders(domain[1])
    new_high = _high_remainders(domain[1])
    if old_high[:3] != new_high[:3] or old_high[4] != new_high[4] or new_high[3] >= old_high[3]:
        raise ValueError("a non-T B80 high entry changed")
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        terminal_radius=radius,
        primitives=primitives,
        margins=margins,
        corners=corners,
        full_gram_ceiling=b78._gram_ceiling(domain),
        t_high=new_high[3],
        t_high_digest=_fraction_digest(new_high[3]),
        all_eight_gates_positive=True,
        all_32_corners_positive=True,
        high_t_checked_before_b65=True,
        transfer_unchanged_from_b78=True,
        only_t_high_changed=True,
    )


@cache
def _domain_evaluation_values(
    domain: Interval,
    radius: PositiveRational,
) -> DomainEvaluation:
    high_primitives = _primitive_intervals("high", domain, radius)
    high_t = high_primitives[3][0]
    high_t_digest = _fraction_digest(high_t)
    if high_t <= 0:
        return RejectedHighTDomainLedger.model_construct(
            status="rejected_high_t",
            domain=domain,
            terminal_radius=radius,
            high_chart_t_lower=high_t,
            high_chart_t_digest=high_t_digest,
            rejection_source_name="high",
            rejection_gate_name="T",
            flattened_rejection_gate_index=2,
            h_gamma_and_corners_unassessed=True,
        )
    slabs = cast(
        "tuple[SlabLedger, SlabLedger]",
        tuple(_slab_values(name, domain, radius) for name in b75.CHART_NAMES),
    )
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in slab.corners)
    combined = (*margins, *corners)
    minimum = min(combined)
    if not all(value > 0 for value in combined):
        raise ValueError("a B80 domain passed T but failed a later exact gate or corner")
    return AcceptedDomainLedger.model_construct(
        status="accepted",
        domain=domain,
        high_chart_t_lower=high_t,
        high_chart_t_digest=high_t_digest,
        slabs=slabs,
        margin_count=16,
        corner_count=64,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
        combined_digest=_fractions_digest(combined),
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
            raise ValueError("the deterministic B80 geometric schedule stopped advancing")
        rows.append((left, right))
        left = right
    return tuple(rows)


@cache
def _schedule_values() -> ScheduleLedger:
    initial_units = _initial_geometric_schedule(START_UNITS, TARGET_UNITS)
    if initial_units != EXPECTED_INITIAL_UNIT_DOMAINS:
        raise ValueError("the exact B80 initial geometric schedule changed")
    radius = _tube_values(TARGET_HORIZON).terminal_radius
    pending = deque(initial_units)
    evaluations: list[DomainEvaluation] = []
    accepted: list[AcceptedDomainLedger] = []
    rejected: list[RejectedHighTDomainLedger] = []
    while pending:
        if len(evaluations) >= MAX_EXACT_SLAB_EVALUATIONS:
            raise ValueError("the B80 exact midpoint-refinement budget was exhausted")
        units = pending.popleft()
        evaluation = _domain_evaluation_values(_domain(units), radius)
        evaluations.append(evaluation)
        if evaluation.status == "accepted":
            accepted.append(evaluation)
            continue
        rejected.append(evaluation)
        left, right = units
        if right - left == 1:
            raise ValueError(f"the B80 schedule contains a failing one-tick slab: {units!r}")
        midpoint = (left + right) // 2
        if not left < midpoint < right:
            raise ValueError("the exact B80 midpoint subdivision stopped advancing")
        pending.appendleft((midpoint, right))
        pending.appendleft((left, midpoint))

    accepted_domains = tuple(row.domain for row in accepted)
    rejected_domains = cast("tuple[Interval, Interval]", tuple(row.domain for row in rejected))
    accepted_units = tuple(_unit_domain(domain) for domain in accepted_domains)
    rejected_units = tuple(_unit_domain(domain) for domain in rejected_domains)
    if accepted_units != EXPECTED_ACCEPTED_UNIT_DOMAINS:
        raise ValueError(f"the exact B80 accepted schedule changed: {accepted_units!r}")
    if rejected_units != EXPECTED_REJECTED_UNIT_DOMAINS:
        raise ValueError(f"the exact B80 rejected proposals changed: {rejected_units!r}")
    if not (
        accepted_units[0][0] == START_UNITS
        and accepted_units[-1][1] == TARGET_UNITS
        and all(left[1] == right[0] for left, right in pairwise(accepted_units))
    ):
        raise ValueError("the refined exact B80 schedule is not gap-free")

    slabs = tuple(slab for row in accepted for slab in row.slabs)
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in slab.corners)
    transfers = tuple(
        value
        for domain in accepted_domains
        for name in b75.CHART_NAMES
        for value in b78._transfer_errors(name, domain, radius)
    )
    high = tuple(value for domain in accepted_domains for value in _high_remainders(domain[1]))
    stretching_high = high[3::5]
    ceilings = tuple(b78._gram_ceiling(domain) for domain in accepted_domains)
    flattened_domains = tuple(value for domain in accepted_domains for value in domain)
    minimum = min((*margins, *corners))
    rejected_high_t = tuple(row.high_chart_t_lower for row in rejected)
    observed = (
        _fractions_digest(tuple(Fraction(value) for row in initial_units for value in row)),
        _fractions_digest(flattened_domains),
        _fractions_digest(margins),
        _fractions_digest(corners),
        _fractions_digest(transfers),
        _fractions_digest(high),
        _fractions_digest(stretching_high),
        _fractions_digest(tuple(Fraction(value) for value in ceilings)),
        _fraction_digest(minimum),
        tuple(row.high_chart_t_digest for row in rejected),
        _fractions_digest(rejected_high_t),
    )
    expected = (
        EXPECTED_INITIAL_DOMAIN_DIGEST,
        *EXPECTED_SCHEDULE_DIGESTS,
        EXPECTED_REJECTED_HIGH_T_DIGESTS,
        EXPECTED_REJECTED_HIGH_T_TUPLE_DIGEST,
    )
    if not (
        observed == expected
        and len(evaluations) == 25
        and len(accepted) == 23
        and len(rejected) == 2
        and len(slabs) == 46
        and len(margins) == 368
        and len(corners) == 1_472
        and len(transfers) == 230
        and len(high) == 115
        and len(stretching_high) == 23
        and ceilings == EXPECTED_SCHEDULE_GRAM_CEILINGS
        and all(value > 0 for value in (*margins, *corners))
        and all(
            row.rejection_source_name == "high"
            and row.rejection_gate_name == "T"
            and row.flattened_rejection_gate_index == 2
            and row.h_gamma_and_corners_unassessed
            for row in rejected
        )
    ):
        raise ValueError("the exact B80 schedule fingerprint, count, or fail closure changed")
    return ScheduleLedger.model_construct(
        start_units=12_500_000_000_000_000,
        target_units=12_877_599_369_500_853,
        geometric_divisor=5,
        maximum_evaluations=256,
        initial_unit_domains=initial_units,
        initial_domain_digest=observed[0],
        evaluations=tuple(evaluations),
        accepted_domains=accepted_domains,
        rejected_domains=rejected_domains,
        evaluation_count=25,
        accepted_count=23,
        rejected_count=2,
        margin_count=368,
        corner_count=1_472,
        transfer_value_count=230,
        high_value_count=115,
        symmetric_stretching_high_count=23,
        gram_ceiling_count=23,
        domain_digest=observed[1],
        margin_digest=observed[2],
        corner_digest=observed[3],
        transfer_digest=observed[4],
        high_digest=observed[5],
        symmetric_stretching_high_digest=observed[6],
        gram_ceiling_digest=observed[7],
        gram_ceilings=ceilings,
        minimum_margin_or_corner=minimum,
        minimum_digest=observed[8],
        rejected_high_t_digests=cast("tuple[Digest, Digest]", observed[9]),
        rejected_high_t_tuple_digest=observed[10],
        rejected_source_names=("high", "high"),
        rejected_gate_names=("T", "T"),
        rejected_flattened_gate_indices=(2, 2),
        rejected_h_gamma_and_corners_unassessed=True,
        accepted_domains_only_carry_h_gamma_corner_positivity=True,
        gap_free=True,
        deterministic_midpoint_refinement=True,
        fixed_target_tube_reused=True,
    )


@cache
def _point_values(horizon: PositiveRational) -> PointLedger:
    if horizon == TARGET_HORIZON:
        role: Literal["schedule_endpoint", "next_point"] = "schedule_endpoint"
        expected_margin = EXPECTED_TARGET_POINT_MARGIN_DIGEST
        expected_corner = EXPECTED_TARGET_POINT_CORNER_DIGEST
        expected_combined: Digest | None = None
        expected_minimum = EXPECTED_TARGET_POINT_MINIMUM_DIGEST
    elif horizon == NEXT_HORIZON:
        role = "next_point"
        expected_margin = None
        expected_corner = None
        expected_combined = EXPECTED_NEXT_POINT_COMBINED_DIGEST
        expected_minimum = EXPECTED_NEXT_POINT_MINIMUM_DIGEST
    else:
        raise ValueError("B80 only seals its target and next degenerate point")
    tube = _tube_values(horizon)
    evaluation = _domain_evaluation_values((horizon, horizon), tube.terminal_radius)
    if evaluation.status != "accepted":
        raise ValueError("an exact B80 degenerate point stopped passing")
    margins = tuple(value for slab in evaluation.slabs for value in slab.margins)
    corners = tuple(value for slab in evaluation.slabs for value in slab.corners)
    combined = (*margins, *corners)
    margin_digest = _fractions_digest(margins)
    corner_digest = _fractions_digest(corners)
    combined_digest = _fractions_digest(combined)
    minimum = min(combined)
    if not (
        (expected_margin is None or margin_digest == expected_margin)
        and (expected_corner is None or corner_digest == expected_corner)
        and (expected_combined is None or combined_digest == expected_combined)
        and _fraction_digest(minimum) == expected_minimum
    ):
        raise ValueError("an exact B80 point fingerprint changed")
    return PointLedger.model_construct(
        role=role,
        horizon=horizon,
        tube=tube,
        margins=margins,
        corners=corners,
        margin_digest=margin_digest,
        corner_digest=corner_digest,
        combined_digest=combined_digest,
        minimum_margin_or_corner=minimum,
        minimum_digest=_fraction_digest(minimum),
        all_gates_and_corners_assessed=True,
    )


@cache
def _boundary_values() -> BoundaryLedger:
    target_tube = _tube_values(TARGET_HORIZON)
    next_tube = _tube_values(NEXT_HORIZON)
    target_point = _point_values(TARGET_HORIZON)
    target_one_tick = _domain_evaluation_values(
        _domain((TARGET_UNITS - 1, TARGET_UNITS)),
        target_tube.terminal_radius,
    )
    next_point = _point_values(NEXT_HORIZON)
    next_one_tick = _domain_evaluation_values(
        _domain((TARGET_UNITS, NEXT_UNITS)),
        next_tube.terminal_radius,
    )
    if not (
        target_one_tick.status == "accepted"
        and target_one_tick.minimum_digest == EXPECTED_TARGET_ONE_TICK_MINIMUM_DIGEST
        and target_one_tick.combined_digest == EXPECTED_TARGET_ONE_TICK_COMBINED_DIGEST
        and next_point.combined_digest == EXPECTED_NEXT_POINT_COMBINED_DIGEST
        and next_point.minimum_digest == EXPECTED_NEXT_POINT_MINIMUM_DIGEST
        and next_one_tick.status == "rejected_high_t"
        and next_one_tick.high_chart_t_digest == EXPECTED_NEXT_ONE_TICK_HIGH_T_DIGEST
        and next_one_tick.h_gamma_and_corners_unassessed
    ):
        raise ValueError("the exact B80 point-versus-enclosure boundary changed")
    return BoundaryLedger.model_construct(
        schedule_endpoint_point=target_point,
        target_one_tick=target_one_tick,
        next_point=next_point,
        next_one_tick=next_one_tick,
        target_one_tick_minimum_digest=target_one_tick.minimum_digest,
        target_one_tick_combined_digest=target_one_tick.combined_digest,
        next_point_minimum_digest=next_point.minimum_digest,
        next_point_combined_digest=next_point.combined_digest,
        next_one_tick_high_t_digest=next_one_tick.high_chart_t_digest,
        point_and_enclosure_use_same_next_tube=True,
        next_point_passes_while_preceding_one_tick_enclosure_fails=True,
        failed_enclosure_does_not_imply_point_failure=True,
        endpoint_maximality_claimed=False,
        point_monotonicity_claimed=False,
        enclosure_monotonicity_claimed=False,
        later_reentry_excluded=False,
    )


@cache
def _certificate_values() -> SymmetricModeWeightedCertificate:
    if START_HORIZON != b79.TARGET_HORIZON:
        raise ValueError("the B79/B80 exact endpoint join changed")
    return SymmetricModeWeightedCertificate.model_construct(
        source_locks=_source_lock_values(),
        symmetric_high=_symmetric_high_values(),
        target_tube=_tube_values(TARGET_HORIZON),
        next_tube=_tube_values(NEXT_HORIZON),
        previous_endpoint=START_HORIZON,
        target_endpoint=TARGET_HORIZON,
        common_window=COMMON_WINDOW,
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        joined_to_b79=True,
        one_fixed_target_radius_for_every_schedule_domain=True,
        nonclaims=NONCLAIMS,
    )


def test_sealed_b79_source_and_symmetric_ordered_high() -> None:
    locks = SourceLocks.model_validate_json(_source_lock_values().model_dump_json())
    high = SymmetricHighLedger.model_validate_json(_symmetric_high_values().model_dump_json())
    assert locks.b79_certificate_reconstructed_ordinarily
    assert high.ordered_record_count == 90
    assert high.ordered_record_digest == EXPECTED_RECORD_DIGEST
    assert high.degree_coefficient_digest == EXPECTED_DEGREE_DIGEST
    assert high.degree_recovery_digest == EXPECTED_DEGREE_RECOVERY_DIGEST
    assert high.selection_digest == EXPECTED_SELECTION_DIGEST
    assert high.sole_polarization_denominator == 6
    assert high.strict_record_improvement_count == 51
    assert high.minimum_tie_multiplicities == (66, 21, 3)
    assert high.canonical_selection_counts == (39, 29, 22)
    assert high.no_extra_symmetry_factor and high.all_90_ordered_records_retained
    assert high.endpoint_recovery_digest == EXPECTED_ENDPOINT_RECOVERY_DIGEST
    assert high.endpoint_ratio_digest == EXPECTED_ENDPOINT_RATIO_DIGEST
    assert high.probe_remains_t_negative


def test_parameterized_tubes_and_fail_closed_gap_free_schedule() -> None:
    target_tube = TubeLedger.model_validate_json(_tube_values(TARGET_HORIZON).model_dump_json())
    next_tube = TubeLedger.model_validate_json(_tube_values(NEXT_HORIZON).model_dump_json())
    schedule = ScheduleLedger.model_validate_json(_schedule_values().model_dump_json())
    assert target_tube.terminal_radius_digest == EXPECTED_TARGET_TUBE_DIGESTS[0]
    assert next_tube.terminal_radius_digest == EXPECTED_NEXT_TUBE_DIGESTS[0]
    assert target_tube.cubic_row_count == next_tube.cubic_row_count == 18
    assert schedule.evaluation_count == 25
    assert schedule.accepted_count == 23 and schedule.rejected_count == 2
    assert schedule.margin_count == 368 and schedule.corner_count == 1_472
    assert schedule.transfer_value_count == 230 and schedule.high_value_count == 115
    assert schedule.symmetric_stretching_high_count == 23
    assert schedule.domain_digest == EXPECTED_SCHEDULE_DIGESTS[0]
    assert schedule.minimum_digest == EXPECTED_SCHEDULE_DIGESTS[-1]
    assert schedule.rejected_high_t_digests == EXPECTED_REJECTED_HIGH_T_DIGESTS
    assert schedule.rejected_h_gamma_and_corners_unassessed
    assert schedule.accepted_domains_only_carry_h_gamma_corner_positivity
    assert schedule.gap_free and schedule.fixed_target_tube_reused


def test_point_and_one_tick_enclosure_semantics_are_distinct() -> None:
    boundary = BoundaryLedger.model_validate_json(_boundary_values().model_dump_json())
    assert boundary.schedule_endpoint_point.minimum_digest == EXPECTED_TARGET_POINT_MINIMUM_DIGEST
    assert boundary.target_one_tick.status == "accepted"
    assert boundary.target_one_tick_minimum_digest == EXPECTED_TARGET_ONE_TICK_MINIMUM_DIGEST
    assert boundary.next_point.minimum_digest == EXPECTED_NEXT_POINT_MINIMUM_DIGEST
    assert boundary.next_one_tick.status == "rejected_high_t"
    assert boundary.next_one_tick_high_t_digest == EXPECTED_NEXT_ONE_TICK_HIGH_T_DIGEST
    assert boundary.next_one_tick.h_gamma_and_corners_unassessed
    assert boundary.next_point_passes_while_preceding_one_tick_enclosure_fails
    assert boundary.failed_enclosure_does_not_imply_point_failure
    assert not boundary.endpoint_maximality_claimed
    assert not boundary.point_monotonicity_claimed
    assert not boundary.enclosure_monotonicity_claimed
    assert not boundary.later_reentry_excluded


def test_only_symmetric_stretching_high_changes_on_accepted_slabs() -> None:
    certificate = _certificate_values()
    radius = certificate.target_tube.terminal_radius
    for evaluation in certificate.schedule.evaluations:
        if evaluation.status == "rejected_high_t":
            continue
        for slab in evaluation.slabs:
            b79_primitives = b79._primitive_intervals(slab.source_name, slab.domain, radius)
            b80_primitives = slab.primitives
            old_high = b79._high_remainders(slab.domain[1])
            new_high = _high_remainders(slab.domain[1])
            assert old_high[:3] == new_high[:3] and old_high[4] == new_high[4]
            assert new_high[3] < old_high[3]
            assert b79_primitives[:3] == b80_primitives[:3]
            assert b79_primitives[4] == b80_primitives[4]


def test_proof_records_symmetry_normalization_enclosure_scope_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        SOURCE_B79_PROOF_DIGEST,
        SOURCE_B79_TEST_DIGEST,
        "D^2S(c_i)[c_j,c_k]=6 mathcal T(c_i,c_j,c_k)",
        "minimum of three upper bounds on the same scalar",
        "exactly 90 ordered records",
        "sole polarization factor `1/6`",
        "12877599369500853/10^21",
        "point passes while its preceding one-tick enclosure fails",
        "No `H_gamma` value or corner is assessed for a rejected high-`T` parent",
        "not a maximality theorem",
        "global regularity",
        "Clay Millennium",
    )
    assert all(phrase in proof for phrase in required_phrases)


def test_fail_closed_models_reject_symmetric_schedule_boundary_and_scope_forgery() -> None:
    certificate = _certificate_values()

    high_forgery = certificate.symmetric_high.model_dump_json().replace(
        f'"selection_digest":"{certificate.symmetric_high.selection_digest}"',
        f'"selection_digest":"{"0" * 64}"',
        1,
    )
    with pytest.raises(ValidationError, match="symmetric ordered high"):
        SymmetricHighLedger.model_validate_json(high_forgery)

    tube_forgery = certificate.target_tube.model_dump_json().replace(
        f'"terminal_radius_digest":"{certificate.target_tube.terminal_radius_digest}"',
        f'"terminal_radius_digest":"{"0" * 64}"',
        1,
    )
    with pytest.raises(ValidationError, match="parameterized canonical tube"):
        TubeLedger.model_validate_json(tube_forgery)

    accepted = next(row for row in certificate.schedule.evaluations if row.status == "accepted")
    accepted_forgery = accepted.model_dump_json().replace(
        f'"combined_digest":"{accepted.combined_digest}"',
        f'"combined_digest":"{"0" * 64}"',
        1,
    )
    with pytest.raises(ValidationError, match="accepted-domain evaluation"):
        AcceptedDomainLedger.model_validate_json(accepted_forgery)

    rejected = next(
        row for row in certificate.schedule.evaluations if row.status == "rejected_high_t"
    )
    rejected_forgery = rejected.model_dump_json().replace(
        '"flattened_rejection_gate_index":2',
        '"flattened_rejection_gate_index":3',
        1,
    )
    with pytest.raises(ValidationError):
        RejectedHighTDomainLedger.model_validate_json(rejected_forgery)

    schedule_forgery = certificate.schedule.model_dump_json().replace(
        '"accepted_count":23',
        '"accepted_count":22',
        1,
    )
    with pytest.raises(ValidationError):
        ScheduleLedger.model_validate_json(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump_json().replace(
        '"endpoint_maximality_claimed":false',
        '"endpoint_maximality_claimed":true',
        1,
    )
    with pytest.raises(ValidationError):
        BoundaryLedger.model_validate_json(boundary_forgery)

    scope_forgery = certificate.model_dump_json().replace(
        NONCLAIMS[-1],
        "a Clay solution is claimed",
        1,
    )
    with pytest.raises(ValidationError, match="B80 symmetric-mode-weighted certificate"):
        SymmetricModeWeightedCertificate.model_validate_json(scope_forgery)


def test_deferred_full_b79_transitive_source_certificate() -> None:
    source = b79._certificate_values()
    assert source.target_endpoint == START_HORIZON
    assert source.source_locks.b78_test_digest == b79.SOURCE_B78_TEST_DIGEST
    b79.test_deferred_full_b78_transitive_source_certificate()
