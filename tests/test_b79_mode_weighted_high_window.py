from __future__ import annotations

import hashlib
import sys
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b67_cubic_stretching_two_cutoff_window as b67
import test_b68_analytic_quartic_stretching_two_cutoff_window as b68
import test_b75_local_tube_window as b75
import test_b76_mean_zero_multiplier_gap_window as b76
import test_b78_full_gram_fixed_radius_window as b78
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NegativeRational = Annotated[Fraction, Field(lt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type UnitInterval = tuple[int, int]
type ChartName = b75.ChartName
type PrimitiveIntervals = b75.PrimitiveIntervals
type ErrorQuintet = b75.ErrorQuintet
type GateMargins = b75.GateMargins
type ExactField = b67.ExactField
type OrderedTriple = tuple[NonnegativeInteger, NonnegativeInteger, NonnegativeInteger]
type PositiveRationalQuartet = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]
type PositiveRationalQuintet = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]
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

REPOSITORY_ROOT = b78.REPOSITORY_ROOT
PROOF_PATH = REPOSITORY_ROOT / "proofs/b79-mode-weighted-high-window.md"
SOURCE_B78_PROOF_PATH = REPOSITORY_ROOT / "proofs/b78-full-gram-fixed-radius-window.md"
SOURCE_B78_TEST_PATH = REPOSITORY_ROOT / "tests/test_b78_full_gram_fixed_radius_window.py"

SOURCE_B78_PROOF_DIGEST: Digest = "d374431fa4a70b7bc488ea11f1cc746ffa1e0af9d5e9e94be591af2355037c47"
SOURCE_B78_TEST_DIGEST: Digest = "378df244679296d9c7da1f1440d42f83b25da01d9d07877b0ca7f929edc54350"

GRID_SCALE: PositiveInteger = 10**21
START_UNITS: PositiveInteger = 12_281_092_098_032_386
TARGET_UNITS: PositiveInteger = 12_500_000_000_000_000
START_HORIZON: PositiveRational = Fraction(START_UNITS, GRID_SCALE)
TARGET_HORIZON: PositiveRational = Fraction(TARGET_UNITS, GRID_SCALE)
COMMON_WINDOW: Interval = (START_HORIZON, TARGET_HORIZON)
GEOMETRIC_DIVISOR: PositiveInteger = 5

EXPECTED_SUPPORTS: tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger] = (
    44,
    658,
    7_478,
    58_142,
)
EXPECTED_FIELD_DIGESTS: tuple[Digest, Digest, Digest, Digest] = b67.EXPECTED_DIGESTS
EXPECTED_C4_SUPPORT: PositiveInteger = b67.EXPECTED_C4_SUPPORT
EXPECTED_C4_DIGEST: Digest = b67.EXPECTED_C4_DIGEST
EXPECTED_OLD_MOMENT_DIGESTS: tuple[Digest, Digest, Digest, Digest, Digest] = (
    "1613fa9826861f82053a4c212c12dabe323e253476999a68fb4b606ebd30b2a6",
    "b60946a5003a8fd996fd2713b7fdb7744c2c40b332e3853993406152b2380ff6",
    "c49c96dbb37f61368666887df5239c1c9f5b158ff628cd6c71e382e3e69e3ab1",
    "fdbf18804b7b1065c9a3d1462c8556c60af3a5ff905249cde16687b6c3b84d7a",
    "e478ea7d89bd5cc42090c6a739d33a43de7bc19b6d67945af3c052d284d74355",
)
EXPECTED_PREFIX_WEIGHTED_MOMENT_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "6c342ba4f5b504518781bcc02ba0f567735622405a09044c17a6e55cd2b8e949",
    "8f15083d9221369e73c6747ec1cbe98643ec1cbde253eea33190e4c187f86240",
    "49dc30473b994f5f2ce49b8da15a0656cb07fe3d21eb7a51790dd30f60c2ed8a",
    "f982ac1024e080379ad5414dbed92d6aae7988b33dad48d01a2f9e7c65f64a23",
)
EXPECTED_EFFECTIVE_MOMENT_DIGESTS: tuple[Digest, Digest, Digest, Digest, Digest] = (
    *EXPECTED_PREFIX_WEIGHTED_MOMENT_DIGESTS,
    "3071b66b4fa793e56a36ef00f323444feb7bea37b0b021cd1554c987e478ed03",
)
EXPECTED_EFFECTIVE_MOMENT_TUPLE_DIGEST: Digest = (
    "020d24441871958880f40cf78479511ac90a1e15659b07c4a0be10d81aa51234"
)
EXPECTED_EXACT_STANDARD_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "6519a8ace39b751d6e99658e49b1233e827ddfaccc361fd3d59e87418c6f1c01",
    "ca8f9e2bc2193bc3f927c5d30cf4ddcae1bb632766f402986bfc56650e427b94",
    "d1334f903dc33d57489cbc6a735db46ddc3f43724c7c47e25a2923b7f0b050a9",
    "9d4f7fc40315d587849778b54aaa316274cf689fde2b2b94d230dc20c6685c8e",
)
EXPECTED_EXACT_WEIGHTED_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "38a278a00de9ae6d36384069a4cc7be6b5f580cf8dc76cf95082ec84e58ea2d3",
    "173f5a8c503b31699eb575c703c19a7980f950f6745f1b0105f9ff901d46adc3",
    "b19745b9ff2d0de7adb0ea5b93664fe74d45b496d577119232b36e34bc2c31f0",
    "be284a0beadecdc1523578eb92d8e00c5b51d52ddcb09a987be84f70c25cd020",
)
EXPECTED_STANDARD_ROUNDING_EXCESS_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "27d70040e581729e74ad3bd8b58eddafdf47e17fb77a2efdbf7cec92c27b30b1",
    "613768a4bd900ccedeb2c892ec4898d25fe57fa118900df02b2bd8414665d19c",
    "21ebf272f8f775a24e53166c0051f1508e6618f7101456662f101a53d377ebb5",
    "bf7f3ce636e82b6644dde9b8cf48fe1ad0ea798d1cef10a6c4ad1ec30abba57d",
)
EXPECTED_WEIGHTED_ROUNDING_EXCESS_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "4aa599169d641d0cbdd78039edeea4a61ab5aaa7d4265aa36eb004d7dbea7d0c",
    "dc0f7970b90daa6ce2deef33b47eabe60a5df5f5a7dedb11f3338df74b655999",
    "bbadabdc386cd64019abe0dba073927eef19efd6b5e4aea4d520dd1ab0500d0a",
    "ed17a1560eb1fd33ee75c7feaf3825980c62f6807eb4c2d56b336f3e1dfda844",
)
EXPECTED_RECORD_DIGEST: Digest = "1b9f59a543f1311ae0ef51a6b3586366a8400c1f6c4a122837eab7547f13b92b"
EXPECTED_DEGREE_DIGEST: Digest = "2d52d94979a932a1f07f78ca94cf574cd67e0c524bab6beffbb64cf259070d5c"

EXPECTED_TERMINAL_RADIUS_DIGEST: Digest = (
    "9bee1e9f2f96fd3d09d010cecbee6360c752d4e1e9c8c3146dce55a87a3af04e"
)
EXPECTED_TUBE_ROW_DIGEST: Digest = (
    "dbaabcef6280c39b266cd7cf683cb474e8e07086d951df361cffc321ed1b8059"
)
EXPECTED_TUBE_ROW_MARGIN_DIGEST: Digest = (
    "5c606f46a52eeadd744aef3d12c839d717c4ed48e63891e5acb0f73fa28f46a2"
)
EXPECTED_TUBE_SLOPE_DIGEST: Digest = (
    "f971179d8da5549bb50c7fadd223cbc30840d3e61ecbcf3f0203dcafc26e4aef"
)
EXPECTED_TUBE_PARAMETER_DIGEST: Digest = (
    "b4eff91f8382706531f6d7bb9e5002e220c7b4c88a8acb2cee30c1cd00189bb8"
)
EXPECTED_TUBE_BRANCH_DIGEST: Digest = (
    "b0e5c6a7c978a36c916edd86f09090f668f7cc09dd28546e2ca023b9a1581480"
)
EXPECTED_TUBE_MINIMUM_MARGIN_DIGEST: Digest = (
    "82f248998ae0be8d8b30b396d498a9a01f1b8b113fec75d4ec0677c848b15725"
)

REJECTED_PROBE_HORIZON: PositiveRational = Fraction(13, 1_000_000)
EXPECTED_PROBE_RADIUS_DIGEST: Digest = (
    "0b9cf9dca0929d17fe37c00421ebe8dca8eeb5f9fc9a2be3223d9b161128ff62"
)
EXPECTED_PROBE_ROW_DIGEST: Digest = (
    "427d58afc1dc6526b24232ce434892256015ff76c66309367204dacd816f37d0"
)
EXPECTED_PROBE_ROW_MARGIN_DIGEST: Digest = (
    "7bccec3279ec82f0649c694d25731073cbda9dffd30ae1bed1b8f7587f104427"
)
EXPECTED_PROBE_SLOPE_DIGEST: Digest = (
    "30fdd48806659021f7f5185ba2ae540951a62f68c405c17b355ad39110576274"
)
EXPECTED_PROBE_PARAMETER_DIGEST: Digest = (
    "d2c3f80534238b7b18b27a5d4c5e209aa625930816ed4b0c4deb2d905fc51121"
)
EXPECTED_PROBE_BRANCH_DIGEST: Digest = (
    "47843b242daa230dc3cca8140371e62eeb192aea963ba8c2bcc60c949ff81121"
)
EXPECTED_PROBE_T_DIGEST: Digest = "ea4408fb851bdc942256bf939fa4f36cee3441d9be5b1ed0484c9e5f13881258"
EXPECTED_PROBE_T_PAIR_DIGEST: Digest = (
    "d1ab6c27ddab9dc46cfa3d9d7efa1e9748906da9973bba9158e506dc0f3af53b"
)

EXPECTED_UNIT_DOMAINS: tuple[UnitInterval, ...] = (
    (12_281_092_098_032_386, 12_456_218_419_606_478),
    (12_456_218_419_606_478, 12_491_243_683_921_296),
    (12_491_243_683_921_296, 12_498_248_736_784_260),
    (12_498_248_736_784_260, 12_499_649_747_356_852),
    (12_499_649_747_356_852, 12_499_929_949_471_371),
    (12_499_929_949_471_371, 12_499_985_989_894_275),
    (12_499_985_989_894_275, 12_499_997_197_978_855),
    (12_499_997_197_978_855, 12_499_999_439_595_771),
    (12_499_999_439_595_771, 12_499_999_887_919_155),
    (12_499_999_887_919_155, 12_499_999_977_583_831),
    (12_499_999_977_583_831, 12_499_999_995_516_767),
    (12_499_999_995_516_767, 12_499_999_999_103_354),
    (12_499_999_999_103_354, 12_499_999_999_820_671),
    (12_499_999_999_820_671, 12_499_999_999_964_135),
    (12_499_999_999_964_135, 12_499_999_999_992_827),
    (12_499_999_999_992_827, 12_499_999_999_998_566),
    (12_499_999_999_998_566, 12_499_999_999_999_714),
    (12_499_999_999_999_714, 12_499_999_999_999_943),
    (12_499_999_999_999_943, 12_499_999_999_999_989),
    (12_499_999_999_999_989, 12_499_999_999_999_998),
    (12_499_999_999_999_998, 12_500_000_000_000_000),
)
EXPECTED_DOMAIN_DIGEST: Digest = "c006514a796e7a35571ac0be2a2ce1d60ba5841b3d9389a7d6f4e8606f56b8d7"
EXPECTED_MARGIN_DIGEST: Digest = "bff700cd451c3471604dbd45fac42d3fa9fc82c88b99799c3f027d3a1b35d007"
EXPECTED_CORNER_DIGEST: Digest = "67418c880b6aefbd22e12bc1b8091404dd8e26b0cf0a79af606b08fcee7b0af2"
EXPECTED_TRANSFER_DIGEST: Digest = (
    "254a48a3d0f073b42d473b49fcf0ab59caa723e9119f6adf02dbaa968d3d96c5"
)
EXPECTED_HIGH_ROW_DIGEST: Digest = (
    "8349efa773fb70a715cf0604ac1a89f2b92d405a03400c963bb0470658d956b8"
)
EXPECTED_STRETCHING_HIGH_DIGEST: Digest = (
    "791a152a9da3658299dbdd87fdd9d54061daed740f9ef191a7df0a6799730438"
)
EXPECTED_GRAM_CEILING_DIGEST: Digest = (
    "a2d01d86d437550aa5f723ec09a3eccba1d9a894a5266cc5bf798786c40a1266"
)
EXPECTED_GRAM_CEILINGS: tuple[PositiveInteger, ...] = (
    7_096_044_103_128,
    7_095_989_683_352,
    7_095_978_800_260,
    7_095_976_623_676,
    7_095_976_188_361,
    7_095_976_101_298,
    7_095_976_083_885,
    7_095_976_080_403,
    7_095_976_079_706,
    7_095_976_079_567,
    7_095_976_079_539,
    7_095_976_079_534,
    7_095_976_079_532,
    7_095_976_079_532,
    7_095_976_079_532,
    7_095_976_079_532,
    7_095_976_079_532,
    7_095_976_079_532,
    7_095_976_079_532,
    7_095_976_079_532,
    7_095_976_079_532,
)
EXPECTED_MINIMUM_DIGEST: Digest = "d2255718c154700a11dc59b7311599aa767925cd65d6aab70102737932c96776"

NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the certificate proves only the stated fixed-datum local interval",
    "only the finite-center degree-five-and-higher T high remainder changes",
    "the ordered one-sided A_i factor is used; the cubic-symmetric minimum is reserved for B80",
    "A_i equals rebuilt W_i only for i below 4, while A4 is the sealed kappa times M4 fallback",
    "all transfer, non-T high, full-Gram, flux, generic, and tube formulas are unchanged",
    "the adjacent one-tick point is unassessed",
    "at 13e-6 only the two equal negative T enclosures are assessed",
    "at 13e-6 all other gates, H_gamma, and corners are unassessed",
    "no endpoint maximality, point monotonicity, or exclusion of later reentry is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SourceLocks(_StrictModel):
    b78_proof_digest: Digest
    b78_test_digest: Digest
    b78_source_bytes_locked: Literal[True]
    b78_certificate_reconstructed: Literal[True]
    b78_transitive_replay_deferred: Literal[True]

    @model_validator(mode="after")
    def reconstructs_b78_source_locks(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B78 proof or executable changed")
        return self


class EffectiveMomentLedger(_StrictModel):
    common_dilation: Literal[4394]
    prefix_supports: tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger]
    prefix_field_digests: tuple[Digest, Digest, Digest, Digest]
    prefix_zero_modes_absent: Literal[True]
    c4_support: PositiveInteger
    c4_digest: Digest
    old_moments: PositiveRationalQuintet
    old_moment_digests: tuple[Digest, Digest, Digest, Digest, Digest]
    prefix_weighted_moments: PositiveRationalQuartet
    prefix_weighted_moment_digests: tuple[Digest, Digest, Digest, Digest]
    effective_moments_a: PositiveRationalQuintet
    effective_moment_digests: tuple[Digest, Digest, Digest, Digest, Digest]
    effective_moment_tuple_digest: Digest
    exact_standard_digests: tuple[Digest, Digest, Digest, Digest]
    exact_weighted_digests: tuple[Digest, Digest, Digest, Digest]
    standard_rounding_excess_digests: tuple[Digest, Digest, Digest, Digest]
    weighted_rounding_excess_digests: tuple[Digest, Digest, Digest, Digest]
    every_rounding_excess_nonnegative: Literal[True]
    sealed_component_box_magnitude_reused: Literal[True]
    sealed_per_positive_summand_rounding_reused: Literal[True]
    c4_direct_weighted_reconstruction: Literal[False]
    c4_mean_zero_locked_transitively: Literal[True]
    a_prefix_equals_rebuilt_w: Literal[True]
    a4_uniform_kappa_m4_fallback: Literal[True]
    a4_fallback_identity_exact: Literal[True]

    @model_validator(mode="after")
    def reconstructs_effective_moments(self) -> Self:
        if self != _effective_moment_values():
            raise ValueError("the B79 effective finite-center moments changed")
        return self


class OneSidedHighLedger(_StrictModel):
    ordered_indices: tuple[OrderedTriple, ...]
    ordered_records: tuple[PositiveRational, ...]
    ordered_record_count: Literal[90]
    ordered_record_digest: Digest
    degree_coefficients: PositiveRationalOctet
    degree_coefficient_digest: Digest
    first_degree: Literal[5]
    last_degree: Literal[12]
    sole_polarization_denominator: Literal[6]
    ordered_permutations_retained: Literal[True]
    one_sided_weighted_factor_only: Literal[True]
    symmetric_minimum_used: Literal[False]

    @model_validator(mode="after")
    def reconstructs_one_sided_high_polynomial(self) -> Self:
        if self != _one_sided_high_values():
            raise ValueError("the B79 ordered one-sided high polynomial changed")
        return self


class TubeLedger(_StrictModel):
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
    cubic_row_count: Literal[11]
    first_cubic_row: Literal[246]
    canonical_b75_row_constructor_reused: Literal[True]
    stale_b75_endpoint_branch_inventory_not_assumed: Literal[True]
    all_root_brackets_strict: Literal[True]
    all_branches_locked: Literal[True]
    all_slopes_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_parameterized_canonical_tube(self) -> Self:
        if self != _tube_values():
            raise ValueError("the B79 parameterized canonical endpoint tube changed")
        return self


class RejectedHighTProbeLedger(_StrictModel):
    horizon: PositiveRational
    row_count: Literal[256]
    terminal_radius: PositiveRational
    terminal_radius_digest: Digest
    row_digest: Digest
    row_margin_digest: Digest
    slope_margin_digest: Digest
    parameter_digest: Digest
    branch_digest: Digest
    cubic_row_count: Literal[20]
    first_cubic_row: Literal[237]
    t_lower_enclosures: tuple[NegativeRational, NegativeRational]
    t_single_digest: Digest
    t_pair_digest: Digest
    two_chart_t_values_equal: Literal[True]
    assessed_gate_names: tuple[tuple[ChartName, Literal["T"]], ...]
    all_other_gates_unassessed: Literal[True]
    h_gamma_and_corners_unassessed: Literal[True]
    independent_tube_rebuilt: Literal[True]
    all_root_brackets_strict: Literal[True]
    all_branches_locked: Literal[True]
    all_slopes_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_rejected_t_only_probe(self) -> Self:
        if self != _rejected_high_t_probe_values():
            raise ValueError("the exact B79 rejected T-only probe changed")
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
        if self != _slab_values(self.source_name, self.domain, _tube_values().terminal_radius):
            raise ValueError("an exact B79 accepted slab changed")
        return self


class ScheduleLedger(_StrictModel):
    unit_domains: tuple[UnitInterval, ...]
    domains: tuple[Interval, ...]
    slabs: tuple[SlabLedger, ...]
    domain_count: Literal[21]
    slab_count: Literal[42]
    margin_count: Literal[336]
    corner_count: Literal[1344]
    transfer_value_count: Literal[210]
    high_value_count: Literal[105]
    stretching_high_count: Literal[21]
    domain_digest: Digest
    margin_digest: Digest
    corner_digest: Digest
    transfer_digest: Digest
    high_digest: Digest
    stretching_high_digest: Digest
    gram_ceiling_digest: Digest
    gram_ceilings: tuple[PositiveInteger, ...]
    minimum_margin_or_corner: PositiveRational
    minimum_digest: Digest
    bottleneck_source_name: Literal["high"]
    bottleneck_gate_name: Literal["-F"]
    bottleneck_flattened_margin_index: Literal[7]
    generated_by_unmodified_geometric_recurrence: Literal[True]
    every_proposal_accepted_without_refinement: Literal[True]
    no_failed_parent_b65_claim: Literal[True]
    gap_free: Literal[True]
    one_fixed_endpoint_radius_reused: Literal[True]

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the B79 exact 21-domain schedule changed")
        return self


class WeightedHighWindowCertificate(_StrictModel):
    source_locks: SourceLocks
    effective_moments: EffectiveMomentLedger
    one_sided_high: OneSidedHighLedger
    tube: TubeLedger
    previous_endpoint: PositiveRational
    target_endpoint: PositiveRational
    common_window: Interval
    schedule: ScheduleLedger
    rejected_high_t_probe: RejectedHighTProbeLedger
    joined_to_b78: Literal[True]
    adjacent_point_assessed: Literal[False]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_b79_certificate(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the B79 weighted-high window certificate changed")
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


@cache
def _source_lock_values() -> SourceLocks:
    observed = _sha256(SOURCE_B78_PROOF_PATH), _sha256(SOURCE_B78_TEST_PATH)
    if observed != (SOURCE_B78_PROOF_DIGEST, SOURCE_B78_TEST_DIGEST):
        raise ValueError(f"the frozen B78 source bytes changed: {observed!r}")
    b78._certificate_values()
    return SourceLocks.model_construct(
        b78_proof_digest=observed[0],
        b78_test_digest=observed[1],
        b78_source_bytes_locked=True,
        b78_certificate_reconstructed=True,
        b78_transitive_replay_deferred=True,
    )


def _exact_standard_moment(field: ExactField) -> PositiveRational:
    return sum(
        (
            (1 + Fraction(sum(map(abs, mode)), tail_generator.COMMON_DILATION)) ** 2
            * tail_generator._vector_box_norm(value)
            for mode, value in field.items()
        ),
        start=Fraction(),
    )


def _exact_weighted_moment(field: ExactField) -> PositiveRational:
    dilation = tail_generator.COMMON_DILATION
    return sum(
        (
            (
                (1 + Fraction(sum(map(abs, mode)), dilation)) ** 2
                - Fraction(sum(map(abs, mode)) ** 2, 4 * dilation**2)
            )
            * tail_generator._vector_box_norm(value)
            for mode, value in field.items()
        ),
        start=Fraction(),
    )


def _rounded_weighted_moment(field: ExactField) -> PositiveRational:
    dilation = tail_generator.COMMON_DILATION
    return tail_generator._upper_sum(
        (
            (
                (1 + Fraction(sum(map(abs, mode)), dilation)) ** 2
                - Fraction(sum(map(abs, mode)) ** 2, 4 * dilation**2)
            )
            * tail_generator._vector_box_norm(value)
            for mode, value in field.items()
        )
    )


@cache
def _effective_moment_values() -> EffectiveMomentLedger:
    fields = b67._input_fields()
    multiplier_gap = b76._multiplier_gap_values()
    supports = cast(
        "tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger]",
        tuple(len(field) for field in fields),
    )
    field_digests = cast(
        "tuple[Digest, Digest, Digest, Digest]",
        tuple(tail_generator._field_digest(field) for field in fields),
    )
    old_moments = b68._q4_values().moments
    rebuilt_old = tuple(tail_generator._wiener(field, 2) for field in fields)
    exact_standard = tuple(_exact_standard_moment(field) for field in fields)
    exact_weighted = tuple(_exact_weighted_moment(field) for field in fields)
    prefix_weighted = cast(
        "PositiveRationalQuartet",
        tuple(_rounded_weighted_moment(field) for field in fields),
    )
    effective_moments = (*prefix_weighted, b76.MULTIPLIER * old_moments[4])
    old_digests = cast(
        "tuple[Digest, Digest, Digest, Digest, Digest]",
        tuple(_fraction_digest(value) for value in old_moments),
    )
    effective_digests = cast(
        "tuple[Digest, Digest, Digest, Digest, Digest]",
        tuple(_fraction_digest(value) for value in effective_moments),
    )
    standard_excess = tuple(
        rounded - exact for rounded, exact in zip(rebuilt_old, exact_standard, strict=True)
    )
    weighted_excess = tuple(
        rounded - exact for rounded, exact in zip(prefix_weighted, exact_weighted, strict=True)
    )
    exact_standard_digests = cast(
        "tuple[Digest, Digest, Digest, Digest]",
        tuple(_fraction_digest(value) for value in exact_standard),
    )
    exact_weighted_digests = cast(
        "tuple[Digest, Digest, Digest, Digest]",
        tuple(_fraction_digest(value) for value in exact_weighted),
    )
    standard_excess_digests = cast(
        "tuple[Digest, Digest, Digest, Digest]",
        tuple(_fraction_digest(value) for value in standard_excess),
    )
    weighted_excess_digests = cast(
        "tuple[Digest, Digest, Digest, Digest]",
        tuple(_fraction_digest(value) for value in weighted_excess),
    )
    observed = (
        supports,
        field_digests,
        old_digests,
        effective_digests,
        _fractions_digest(effective_moments),
        exact_standard_digests,
        exact_weighted_digests,
        standard_excess_digests,
        weighted_excess_digests,
    )
    expected = (
        EXPECTED_SUPPORTS,
        EXPECTED_FIELD_DIGESTS,
        EXPECTED_OLD_MOMENT_DIGESTS,
        EXPECTED_EFFECTIVE_MOMENT_DIGESTS,
        EXPECTED_EFFECTIVE_MOMENT_TUPLE_DIGEST,
        EXPECTED_EXACT_STANDARD_DIGESTS,
        EXPECTED_EXACT_WEIGHTED_DIGESTS,
        EXPECTED_STANDARD_ROUNDING_EXCESS_DIGESTS,
        EXPECTED_WEIGHTED_ROUNDING_EXCESS_DIGESTS,
    )
    if not (
        observed == expected
        and rebuilt_old == old_moments[:4]
        and multiplier_gap.multiplier == b76.MULTIPLIER
        and multiplier_gap.c4_mean_zero_locked_transitively
        and effective_moments[4] == b76.MULTIPLIER * old_moments[4]
        and all(excess >= 0 for excess in (*standard_excess, *weighted_excess))
        and all(
            refined < b76.MULTIPLIER * old
            for refined, old in zip(prefix_weighted, old_moments[:4], strict=True)
        )
        and all((0, 0, 0) not in field for field in fields)
    ):
        raise ValueError("the exact B79 effective-moment ledger changed")
    return EffectiveMomentLedger.model_construct(
        common_dilation=4394,
        prefix_supports=supports,
        prefix_field_digests=field_digests,
        prefix_zero_modes_absent=True,
        c4_support=EXPECTED_C4_SUPPORT,
        c4_digest=EXPECTED_C4_DIGEST,
        old_moments=old_moments,
        old_moment_digests=old_digests,
        prefix_weighted_moments=prefix_weighted,
        prefix_weighted_moment_digests=effective_digests[:4],
        effective_moments_a=effective_moments,
        effective_moment_digests=effective_digests,
        effective_moment_tuple_digest=observed[4],
        exact_standard_digests=observed[5],
        exact_weighted_digests=observed[6],
        standard_rounding_excess_digests=observed[7],
        weighted_rounding_excess_digests=observed[8],
        every_rounding_excess_nonnegative=True,
        sealed_component_box_magnitude_reused=True,
        sealed_per_positive_summand_rounding_reused=True,
        c4_direct_weighted_reconstruction=False,
        c4_mean_zero_locked_transitively=True,
        a_prefix_equals_rebuilt_w=True,
        a4_uniform_kappa_m4_fallback=True,
        a4_fallback_identity_exact=True,
    )


@cache
def _one_sided_high_values() -> OneSidedHighLedger:
    moments = _effective_moment_values()
    indices = tuple(
        (first, middle, right)
        for first in range(5)
        for middle in range(5)
        for right in range(5)
        if first + middle + right >= 5
    )
    dilation = tail_generator.COMMON_DILATION
    records = tuple(
        dilation**6
        * moments.effective_moments_a[first]
        * moments.old_moments[middle]
        * moments.old_moments[right]
        / 6
        for first, middle, right in indices
    )
    coefficients = cast(
        "PositiveRationalOctet",
        tuple(
            sum(
                (
                    value
                    for index, value in zip(indices, records, strict=True)
                    if sum(index) == degree
                ),
                start=Fraction(),
            )
            for degree in range(5, 13)
        ),
    )
    observed = _fractions_digest(records), _fractions_digest(coefficients)
    if len(indices) != 90 or observed != (EXPECTED_RECORD_DIGEST, EXPECTED_DEGREE_DIGEST):
        raise ValueError("the exact B79 one-sided ordered high polynomial changed")
    return OneSidedHighLedger.model_construct(
        ordered_indices=indices,
        ordered_records=records,
        ordered_record_count=90,
        ordered_record_digest=observed[0],
        degree_coefficients=coefficients,
        degree_coefficient_digest=observed[1],
        first_degree=5,
        last_degree=12,
        sole_polarization_denominator=6,
        ordered_permutations_retained=True,
        one_sided_weighted_factor_only=True,
        symmetric_minimum_used=False,
    )


def _weighted_high(horizon: PositiveRational) -> PositiveRational:
    return sum(
        (
            coefficient * horizon**degree
            for degree, coefficient in enumerate(
                _one_sided_high_values().degree_coefficients,
                start=5,
            )
        ),
        start=Fraction(),
    )


def _high_remainders(horizon: PositiveRational) -> ErrorQuintet:
    old = b76._high_remainders(horizon)
    revised = _weighted_high(horizon)
    if not 0 < revised < old[3]:
        raise ValueError("the B79 one-sided high remainder stopped improving B76")
    return old[0], old[1], old[2], revised, old[4]


def _parameterized_tube_rows(horizon: PositiveRational) -> tuple[b75.TubeRowLedger, ...]:
    step = horizon / b75.ROW_COUNT
    rows: list[b75.TubeRowLedger] = []
    previous = Fraction()
    for index in range(1, b75.ROW_COUNT + 1):
        row = b75._row_values(index, previous, step)
        rows.append(row)
        previous = row.radius
    return tuple(rows)


@cache
def _tube_values() -> TubeLedger:
    frozen = _parameterized_tube_rows(TARGET_HORIZON)
    branches = tuple(row.branch == "cubic" for row in frozen)
    terminal_radius = frozen[-1].radius
    minimum_margin = min(row.residual_margin for row in frozen)
    observed = (
        _fraction_digest(terminal_radius),
        b75._interleaved_row_digest(frozen),
        _fractions_digest(tuple(row.residual_margin for row in frozen)),
        _fractions_digest(tuple(row.slope_margin for row in frozen)),
        _fractions_digest(tuple(value for row in frozen for value in (row.beta, row.alpha))),
        hashlib.sha256(bytes(branches)).hexdigest(),
        _fraction_digest(minimum_margin),
    )
    expected = (
        EXPECTED_TERMINAL_RADIUS_DIGEST,
        EXPECTED_TUBE_ROW_DIGEST,
        EXPECTED_TUBE_ROW_MARGIN_DIGEST,
        EXPECTED_TUBE_SLOPE_DIGEST,
        EXPECTED_TUBE_PARAMETER_DIGEST,
        EXPECTED_TUBE_BRANCH_DIGEST,
        EXPECTED_TUBE_MINIMUM_MARGIN_DIGEST,
    )
    if not (
        len(frozen) == 256
        and all(left.radius < right.radius for left, right in pairwise(frozen))
        and all(row.lower_residual <= 0 < row.residual_margin for row in frozen)
        and all(row.branch_margin > 0 and row.slope_margin > 0 for row in frozen)
        and sum(branches) == 11
        and branches.index(True) + 1 == 246
        and observed == expected
    ):
        raise ValueError(f"the exact B79 parameterized canonical tube changed: {observed!r}")
    return TubeLedger.model_construct(
        horizon=TARGET_HORIZON,
        row_count=256,
        terminal_radius=terminal_radius,
        terminal_radius_digest=observed[0],
        row_digest=observed[1],
        row_margin_digest=observed[2],
        slope_margin_digest=observed[3],
        parameter_digest=observed[4],
        branch_digest=observed[5],
        minimum_row_margin=minimum_margin,
        minimum_row_margin_digest=observed[6],
        cubic_row_count=11,
        first_cubic_row=246,
        canonical_b75_row_constructor_reused=True,
        stale_b75_endpoint_branch_inventory_not_assumed=True,
        all_root_brackets_strict=True,
        all_branches_locked=True,
        all_slopes_positive=True,
    )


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
def _rejected_high_t_probe_values() -> RejectedHighTProbeLedger:
    rows = _parameterized_tube_rows(REJECTED_PROBE_HORIZON)
    branches = tuple(row.branch == "cubic" for row in rows)
    radius = rows[-1].radius
    observed_tube = (
        _fraction_digest(radius),
        b75._interleaved_row_digest(rows),
        _fractions_digest(tuple(row.residual_margin for row in rows)),
        _fractions_digest(tuple(row.slope_margin for row in rows)),
        _fractions_digest(tuple(value for row in rows for value in (row.beta, row.alpha))),
        hashlib.sha256(bytes(branches)).hexdigest(),
    )
    expected_tube = (
        EXPECTED_PROBE_RADIUS_DIGEST,
        EXPECTED_PROBE_ROW_DIGEST,
        EXPECTED_PROBE_ROW_MARGIN_DIGEST,
        EXPECTED_PROBE_SLOPE_DIGEST,
        EXPECTED_PROBE_PARAMETER_DIGEST,
        EXPECTED_PROBE_BRANCH_DIGEST,
    )
    domain = (REJECTED_PROBE_HORIZON, REJECTED_PROBE_HORIZON)
    t_values = cast(
        "tuple[NegativeRational, NegativeRational]",
        tuple(_primitive_intervals(name, domain, radius)[3][0] for name in b75.CHART_NAMES),
    )
    observed_t = _fraction_digest(t_values[0]), _fractions_digest(t_values)
    if not (
        len(rows) == b75.ROW_COUNT == 256
        and all(left.radius < right.radius for left, right in pairwise(rows))
        and all(row.lower_residual <= 0 < row.residual_margin for row in rows)
        and all(row.branch_margin > 0 and row.slope_margin > 0 for row in rows)
        and sum(branches) == 20
        and branches.index(True) + 1 == 237
        and observed_tube == expected_tube
        and t_values[0] == t_values[1] < 0
        and observed_t == (EXPECTED_PROBE_T_DIGEST, EXPECTED_PROBE_T_PAIR_DIGEST)
    ):
        raise ValueError("the exact B79 rejected T-only probe changed")
    return RejectedHighTProbeLedger.model_construct(
        horizon=REJECTED_PROBE_HORIZON,
        row_count=256,
        terminal_radius=radius,
        terminal_radius_digest=observed_tube[0],
        row_digest=observed_tube[1],
        row_margin_digest=observed_tube[2],
        slope_margin_digest=observed_tube[3],
        parameter_digest=observed_tube[4],
        branch_digest=observed_tube[5],
        cubic_row_count=20,
        first_cubic_row=237,
        t_lower_enclosures=t_values,
        t_single_digest=observed_t[0],
        t_pair_digest=observed_t[1],
        two_chart_t_values_equal=True,
        assessed_gate_names=(("high", "T"), ("low", "T")),
        all_other_gates_unassessed=True,
        h_gamma_and_corners_unassessed=True,
        independent_tube_rebuilt=True,
        all_root_brackets_strict=True,
        all_branches_locked=True,
        all_slopes_positive=True,
    )


@cache
def _slab_values(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> SlabLedger:
    primitives = _primitive_intervals(name, domain, radius)
    if primitives[3][0] <= 0:
        raise ValueError("a B79 proposal failed high-chart T before the B65 vertex step")
    margins, corners = b78._gate_values(name, primitives)
    if len(corners) != 32 or not all(value > 0 for value in (*margins, *corners)):
        raise ValueError("an exact B79 accepted slab lost a gate or B65 corner")
    old_high = b76._high_remainders(domain[1])
    new_high = _high_remainders(domain[1])
    if old_high[:3] != new_high[:3] or old_high[4] != new_high[4] or new_high[3] >= old_high[3]:
        raise ValueError("a non-T B79 high entry changed")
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


def _geometric_schedule(start_units: int, target_units: int) -> tuple[UnitInterval, ...]:
    domains: list[UnitInterval] = []
    left = start_units
    while left < target_units:
        remaining = target_units - left
        right = target_units - remaining // GEOMETRIC_DIVISOR
        if not left < right <= target_units:
            raise ValueError("the B79 geometric schedule stopped advancing")
        domains.append((left, right))
        left = right
    return tuple(domains)


@cache
def _schedule_values() -> ScheduleLedger:
    unit_domains = _geometric_schedule(START_UNITS, TARGET_UNITS)
    if unit_domains != EXPECTED_UNIT_DOMAINS:
        raise ValueError("the exact B79 natural geometric schedule changed")
    domains = tuple(_domain(units) for units in unit_domains)
    radius = _tube_values().terminal_radius
    slabs = tuple(
        _slab_values(name, domain, radius) for domain in domains for name in b75.CHART_NAMES
    )
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in slab.corners)
    transfers = tuple(
        value
        for domain in domains
        for name in b75.CHART_NAMES
        for value in b78._transfer_errors(name, domain, radius)
    )
    high_rows = tuple(value for domain in domains for value in _high_remainders(domain[1]))
    stretching_high = tuple(high_rows[index] for index in range(3, len(high_rows), 5))
    ceilings = tuple(slab.full_gram_ceiling for slab in slabs[::2])
    flattened_domains = tuple(value for domain in domains for value in domain)
    minimum = min((*margins, *corners))
    observed = (
        _fractions_digest(flattened_domains),
        _fractions_digest(margins),
        _fractions_digest(corners),
        _fractions_digest(transfers),
        _fractions_digest(high_rows),
        _fractions_digest(stretching_high),
        _fractions_digest(tuple(Fraction(value) for value in ceilings)),
        _fraction_digest(minimum),
    )
    expected = (
        EXPECTED_DOMAIN_DIGEST,
        EXPECTED_MARGIN_DIGEST,
        EXPECTED_CORNER_DIGEST,
        EXPECTED_TRANSFER_DIGEST,
        EXPECTED_HIGH_ROW_DIGEST,
        EXPECTED_STRETCHING_HIGH_DIGEST,
        EXPECTED_GRAM_CEILING_DIGEST,
        EXPECTED_MINIMUM_DIGEST,
    )
    if not (
        observed == expected
        and len(domains) == 21
        and len(slabs) == 42
        and len(margins) == 336
        and len(corners) == 1_344
        and len(transfers) == 210
        and len(high_rows) == 105
        and len(stretching_high) == 21
        and ceilings == EXPECTED_GRAM_CEILINGS
        and domains[0][0] == START_HORIZON
        and domains[-1][1] == TARGET_HORIZON
        and all(left[1] == right[0] for left, right in pairwise(domains))
        and all(value > 0 for value in (*margins, *corners))
        and margins.index(minimum) == 7
    ):
        raise ValueError(f"the exact B79 schedule fingerprints changed: {observed!r}")
    return ScheduleLedger.model_construct(
        unit_domains=unit_domains,
        domains=domains,
        slabs=slabs,
        domain_count=21,
        slab_count=42,
        margin_count=336,
        corner_count=1_344,
        transfer_value_count=210,
        high_value_count=105,
        stretching_high_count=21,
        domain_digest=observed[0],
        margin_digest=observed[1],
        corner_digest=observed[2],
        transfer_digest=observed[3],
        high_digest=observed[4],
        stretching_high_digest=observed[5],
        gram_ceiling_digest=observed[6],
        gram_ceilings=ceilings,
        minimum_margin_or_corner=minimum,
        minimum_digest=observed[7],
        bottleneck_source_name="high",
        bottleneck_gate_name="-F",
        bottleneck_flattened_margin_index=7,
        generated_by_unmodified_geometric_recurrence=True,
        every_proposal_accepted_without_refinement=True,
        no_failed_parent_b65_claim=True,
        gap_free=True,
        one_fixed_endpoint_radius_reused=True,
    )


@cache
def _certificate_values() -> WeightedHighWindowCertificate:
    if START_HORIZON != b78.TARGET_HORIZON:
        raise ValueError("the B78/B79 endpoint join changed")
    return WeightedHighWindowCertificate.model_construct(
        source_locks=_source_lock_values(),
        effective_moments=_effective_moment_values(),
        one_sided_high=_one_sided_high_values(),
        tube=_tube_values(),
        previous_endpoint=START_HORIZON,
        target_endpoint=TARGET_HORIZON,
        common_window=COMMON_WINDOW,
        schedule=_schedule_values(),
        rejected_high_t_probe=_rejected_high_t_probe_values(),
        joined_to_b78=True,
        adjacent_point_assessed=False,
        nonclaims=NONCLAIMS,
    )


def test_certificate_reconstructs_the_sealed_b78_source_and_b79_window() -> None:
    certificate = WeightedHighWindowCertificate.model_validate_json(
        _certificate_values().model_dump_json()
    )
    assert certificate.source_locks.b78_certificate_reconstructed
    assert certificate.schedule.domain_count == 21
    assert certificate.schedule.minimum_margin_or_corner > 0


def test_external_13e_minus_6_probe_stops_at_equal_negative_t() -> None:
    probe = RejectedHighTProbeLedger.model_validate_json(
        _rejected_high_t_probe_values().model_dump_json()
    )
    assert probe.t_lower_enclosures[0] == probe.t_lower_enclosures[1] < 0
    assert probe.assessed_gate_names == (("high", "T"), ("low", "T"))
    assert probe.all_other_gates_unassessed
    assert probe.h_gamma_and_corners_unassessed


def test_effective_moments_use_sealed_rounding_and_a4_fallback() -> None:
    ledger = EffectiveMomentLedger.model_validate_json(_effective_moment_values().model_dump_json())
    assert ledger.effective_moment_tuple_digest == EXPECTED_EFFECTIVE_MOMENT_TUPLE_DIGEST
    assert ledger.a_prefix_equals_rebuilt_w and not ledger.c4_direct_weighted_reconstruction
    assert ledger.c4_mean_zero_locked_transitively
    assert ledger.a4_uniform_kappa_m4_fallback
    assert ledger.effective_moments_a[4] == b76.MULTIPLIER * ledger.old_moments[4]


def test_one_sided_ordered_high_keeps_the_sole_polarization_factor() -> None:
    ledger = OneSidedHighLedger.model_validate_json(_one_sided_high_values().model_dump_json())
    assert ledger.ordered_record_count == 90
    assert ledger.sole_polarization_denominator == 6
    assert ledger.one_sided_weighted_factor_only and not ledger.symmetric_minimum_used


def test_schedule_is_gap_free_and_never_invokes_b65_on_a_failed_parent() -> None:
    schedule = ScheduleLedger.model_validate_json(_schedule_values().model_dump_json())
    assert schedule.every_proposal_accepted_without_refinement
    assert schedule.no_failed_parent_b65_claim
    assert schedule.bottleneck_gate_name == "-F"


def test_proof_records_one_sided_normalization_scope_and_t_only_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "d374431fa4a70b7bc488ea11f1cc746ffa1e0af9d5e9e94be591af2355037c47",
        "378df244679296d9c7da1f1440d42f83b25da01d9d07877b0ca7f929edc54350",
        "A_4=kappa M_4",
        "exactly the same sole factor `1/6`",
        "90 ordered records",
        "reserved for B80",
        "12500000000000000/10^21 = 1/80000",
        "No other gate, `H_gamma` value, or corner is assessed",
        "global regularity",
        "Clay Millennium",
    )
    assert all(phrase in proof for phrase in required_phrases)


def test_deferred_full_b78_transitive_source_certificate() -> None:
    _source_lock_values()
    source = b78._certificate_values()
    assert source.common_window[1] == START_HORIZON
    assert source.source_locks.b77_test_digest == b78.SOURCE_B77_TEST_DIGEST
    b78.test_deferred_full_b77_transitive_source_certificate()


def test_effective_moment_and_ordered_high_forgeries_fail_closed() -> None:
    moments = _effective_moment_values()
    forged_moments = moments.model_dump_json().replace(
        moments.effective_moment_digests[4],
        "0" * 64,
        1,
    )
    with pytest.raises(ValidationError, match="effective finite-center moments"):
        EffectiveMomentLedger.model_validate_json(forged_moments)

    high = _one_sided_high_values()
    forged_denominator = high.model_dump_json().replace(
        '"sole_polarization_denominator":6',
        '"sole_polarization_denominator":3',
        1,
    )
    with pytest.raises(ValidationError):
        OneSidedHighLedger.model_validate_json(forged_denominator)

    last_record = high.ordered_records[-1]
    forged_record = high.model_dump_json().replace(
        f'"{last_record}"',
        f'"{last_record + 1}"',
        1,
    )
    with pytest.raises(ValidationError, match="ordered one-sided high"):
        OneSidedHighLedger.model_validate_json(forged_record)

    extra = moments.model_dump_json()
    forged_extra = f'{extra[:-1]},"unproved_c4_direct_value":1}}'
    with pytest.raises(ValidationError):
        EffectiveMomentLedger.model_validate_json(forged_extra)


def test_source_tube_schedule_and_probe_forgeries_fail_closed() -> None:
    source_locks = _source_lock_values()
    forged_source = source_locks.model_dump_json().replace(
        source_locks.b78_test_digest,
        "0" * 64,
        1,
    )
    with pytest.raises(ValidationError, match="sealed B78 proof or executable"):
        SourceLocks.model_validate_json(forged_source)

    tube = _tube_values()
    forged_tube = tube.model_dump_json().replace(tube.row_digest, "0" * 64, 1)
    with pytest.raises(ValidationError, match="parameterized canonical endpoint tube"):
        TubeLedger.model_validate_json(forged_tube)

    schedule = _schedule_values()
    forged_schedule = schedule.model_dump_json().replace(
        "12456218419606478",
        "12456218419606479",
        1,
    )
    with pytest.raises(ValidationError, match="21-domain schedule"):
        ScheduleLedger.model_validate_json(forged_schedule)

    probe = _rejected_high_t_probe_values()
    forged_probe = probe.model_dump_json().replace(probe.t_single_digest, "0" * 64, 1)
    with pytest.raises(ValidationError, match="rejected T-only probe"):
        RejectedHighTProbeLedger.model_validate_json(forged_probe)
