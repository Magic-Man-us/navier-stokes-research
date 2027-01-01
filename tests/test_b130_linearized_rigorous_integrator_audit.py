from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1, max_length=256)]
type Count = Annotated[int, Field(ge=0)]
type PositiveCount = Annotated[int, Field(gt=0)]
type ByteCount = Annotated[int, Field(ge=0)]
type Eigenvalue = Annotated[int, Field(ge=0)]
type CoordinateValue = int
type WaveNumber = int
type Decision = bool
type Depth = Annotated[int, Field(ge=1, le=10)]
type Mode = tuple[WaveNumber, WaveNumber, WaveNumber]
type HorizontalCoordinate = tuple[CoordinateValue, CoordinateValue]
type Coordinate = tuple[CoordinateValue, CoordinateValue, CoordinateValue]
type RationalPair = tuple[int, int]
type GaussianPair = tuple[RationalPair, RationalPair]
type LiteralVector = tuple[GaussianPair, GaussianPair, GaussianPair]
type Gaussian = tuple[Rational, Rational]
type ExactVector = tuple[Gaussian, Gaussian, Gaussian]
type ExactField = dict[Mode, ExactVector]
type SourceLock = tuple[NonemptyText, Digest]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
AUDIT_PATH = REPOSITORY_ROOT / "research" / "b130-linearized-rigorous-integrator-audit.md"
REVIEW_PATH = REPOSITORY_ROOT / "research" / "b130-linearized-rigorous-integrator-audit-review.md"
SCHEMA_VERSION: Literal["b130-linearized-rigorous-integrator-audit-v1"] = (
    "b130-linearized-rigorous-integrator-audit-v1"
)
EXPECTED_LAUNCH_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "a8f4eba998c7063bfefbb668a0bded7d722d2a4437701c799254018d89d723b5"
)

PRIMARY_SOURCE_HASHES: tuple[Digest, ...] = (
    "94b18969627c5ac286d5856619446604610309d55b83685ec1caa29ad39e1175",
    "4a0a3c63829660a404de7590ac06a5dfd0250b62a3e1866c10d8bd4946fa958a",
    "71eda97b4b93968db0db34f6389d5c5f257c8ee7d2049bf9a70d472b75bda903",
    "0633971711c1a1db4345766f6ebbfdc7211bb61c6f51b0c11ed9d56f542d5197",
    "a52dd8a34a12879dce83b8535088be28cee52644b8acf4c89d95d7d2fb2e35c9",
    "8172ee9ff6c325173a202e5b39784382bfaad062ef50a943ff91ee13348274e4",
    "97e81647e108b8d73122c5e0c9fdc11da3ed291abb724519eab7f9ad74a05d29",
    "a86f148d362f1c5c752cce954f98fd434ec44baff9af3a315e7d2ea07657c0ae",
    "6079cf21594fa1a9129463ce80c7f5163baf857f88fdf34dbbf6cea4fed886ce",
    "6384a5ca93c1a7e61fe605ee86553ee513780a6023ee0bceb83463a6a393cbd6",
)
SCRATCH_REPLAY_SHA256: Digest = "caa3b3154cf52c9d4d873a56f32d3d0b1fc07e54e5cf1b1502251595485b6df1"
SCRATCH_REPLAY_PAYLOAD_DIGEST: Digest = (
    "12b2e48eb252ef61cdadbc42b794911651e68f1e90717a1781388bccf5c918e2"
)
EXTRACTED_INTRODUCTION_SHA256: Digest = (
    "fba7ed6dddd2fae8e5cb77e17ba5f52e342578e15c12a3fe562f7f3c1179c0f3"
)

SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "research/b130-linearized-rigorous-integrator-audit.md",
        "21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943",
    ),
    (
        "research/b130-linearized-rigorous-integrator-audit-review.md",
        "900639094984e826737bec0bb6ad637ac580bc62d7b8315d81e8d7cf0caeec8c",
    ),
    (
        "proofs/b56-attenuated-two-scale-launch.md",
        "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097",
    ),
    (
        "tests/test_b56_attenuated_two_scale_launch.py",
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d",
    ),
    (
        "proofs/b95-lattice-shear-wiener-basin.md",
        "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e",
    ),
    (
        "proofs/b106-intermediate-handoff-frontier.md",
        "22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea",
    ),
    (
        "proofs/b113-exact-tail-wavepacket-growth.md",
        "b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde",
    ),
    (
        "tests/test_b113_exact_tail_wavepacket_growth.py",
        "bca9c15de65d749ebcdc2dadea62fef77569c36a6c49d972688b291b3dd3d446",
    ),
    (
        "tests/test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    (
        "research/b88-transformed-fft-preflight-report.md",
        "3859412290e04fa078297bbd3265bdc8d572b260aecebe45f7ffc32bf710aaad",
    ),
)

EXPECTED_WORD_COUNTS: tuple[PositiveCount, ...] = (40, 759, 8057, 54969, 261727, 933059)
EXPECTED_Q90: tuple[Eigenvalue, ...] = (
    1_254_970_340,
    2_413_404_500,
    3_909_715_290,
    5_862_830_714,
    8_444_059_650,
    11_739_999_050,
)
EXPECTED_PRIMITIVE_DEPTHS: tuple[tuple[HorizontalCoordinate, Depth], ...] = (
    ((-1, -1), 6),
    ((-1, 0), 10),
    ((-1, 1), 8),
    ((0, -1), 8),
    ((0, 1), 8),
    ((1, -1), 8),
    ((1, 0), 10),
    ((1, 1), 6),
)
EXPECTED_WIDTH_ROWS: tuple[tuple[Coordinate, Rational], ...] = (
    ((-754, 52, 0), Fraction(1_960_000, 81)),
    ((-52, -754, 0), Fraction(409_600, 81)),
    ((52, 754, 0), Fraction(409_600, 81)),
    ((754, -52, 0), Fraction(1_960_000, 81)),
)
EXPECTED_NORM_LOWER = Fraction(
    70_597_306_918_629_442_069_778,
    35_814_341_567_146_293,
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no interval residual for the B56 center",
    "no validated finite or infinite tail evolution bound",
    "no validated grade resolvent or radii inequality",
    "no proof that an adaptive DLT schedule passes",
    "no existence proof for the B56 solution through T35 or T4",
    "no strict endpoint error norm below three",
    "no complete B95 entry",
    "no global continuation of B56",
    "no proof that word reachability makes a coefficient nonzero",
    "no classification of implicit streamed factorized or hierarchical CL certificates",
    "no arbitrary-data three-dimensional regularity theorem",
    "no singularity or blowup theorem",
    "no Clay Millennium solution",
)

ZERO_GAUSSIAN: Gaussian = (Fraction(0), Fraction(0))


class FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class PrimarySourceLedger(FrozenCertificateModel):
    source_count: Literal[10]
    source_hashes: tuple[Digest, ...]
    source_manifest_digest: Digest
    extracted_introduction_digest: Digest
    scratch_replay_sha256: Digest
    scratch_replay_payload_digest: Digest
    all_sources_checked_during_hostile_review: Literal[True]
    permanent_test_requires_tmp_sources: Literal[False]

    @model_validator(mode="after")
    def freezes_reviewed_primary_provenance(self: Self) -> Self:
        if self.source_hashes != PRIMARY_SOURCE_HASHES:
            raise ValueError("the B130 primary-source hash ledger drifted")
        if self.source_manifest_digest != _manifest_digest(PRIMARY_SOURCE_HASHES):
            raise ValueError("the B130 primary-source manifest digest drifted")
        if self.extracted_introduction_digest != EXTRACTED_INTRODUCTION_SHA256:
            raise ValueError("the extracted 1902 introduction digest drifted")
        if self.scratch_replay_sha256 != SCRATCH_REPLAY_SHA256:
            raise ValueError("the independently reviewed replay digest drifted")
        if self.scratch_replay_payload_digest != SCRATCH_REPLAY_PAYLOAD_DIGEST:
            raise ValueError("the independently reviewed replay payload drifted")
        return self


class LaunchOracle(FrozenCertificateModel):
    support_count: Count
    horizontal_generator_count: Count
    hermitian: Decision
    mean_zero: Decision
    divergence_free: Decision
    launch_digest: Digest
    maximum_gamma_width: Count
    width_coefficient_rows: tuple[tuple[Coordinate, Rational], ...]
    physical_determinants: tuple[int, int]
    normalized_determinants: tuple[int, int]
    normalized_gcd: PositiveCount
    width_identity_coefficient: PositiveCount
    width_threshold_gap: PositiveCount
    rational_norm_lower: Rational


class LaunchLedger(FrozenCertificateModel):
    support_count: Literal[44]
    horizontal_generator_count: Literal[40]
    hermitian: Literal[True]
    mean_zero: Literal[True]
    divergence_free: Literal[True]
    launch_digest: Digest
    maximum_gamma_width: Literal[754]
    width_coefficient_rows: tuple[tuple[Coordinate, Rational], ...]
    physical_determinants: tuple[int, int]
    normalized_determinants: tuple[int, int]
    normalized_gcd: Literal[1]
    width_identity_coefficient: Literal[571220]
    width_threshold_gap: Literal[8422]
    rational_norm_lower: Rational

    @model_validator(mode="after")
    def reconstructs_literal_launch_and_width_witnesses(self: Self) -> Self:
        if self.model_dump() != _launch_oracle().model_dump():
            raise ValueError("the independent B56 launch reconstruction drifted")
        return self


class HeatRow(FrozenCertificateModel):
    depth: Depth
    set_count: PositiveCount
    nonzero_count: PositiveCount
    minimum_physical_lambda: PositiveCount
    canonical_minimizer: HorizontalCoordinate
    nearest_rank_median: PositiveCount
    nearest_rank_q90: PositiveCount
    maximum_physical_lambda: PositiveCount


class WordOracle(FrozenCertificateModel):
    rows: tuple[HeatRow, ...]
    primitive_depths: tuple[tuple[HorizontalCoordinate, Depth], ...]
    exact_depth_sets_contain_earlier_sets: Decision


class WordLedger(FrozenCertificateModel):
    rows: tuple[HeatRow, ...]
    primitive_depths: tuple[tuple[HorizontalCoordinate, Depth], ...]
    exact_depth_sets_contain_earlier_sets: Literal[True]
    reachability_proves_nonzero_coefficient: Literal[False]
    heat_quantiles_are_coefficient_bounds: Literal[False]

    @model_validator(mode="after")
    def reconstructs_word_support_and_heat_table(self: Self) -> Self:
        oracle = _word_oracle()
        if self.rows != oracle.rows:
            raise ValueError("the B130 word heat table drifted")
        if self.primitive_depths != oracle.primitive_depths:
            raise ValueError("the B130 primitive depths drifted")
        if self.exact_depth_sets_contain_earlier_sets != (
            oracle.exact_depth_sets_contain_earlier_sets
        ):
            raise ValueError("the exact-depth containment claim drifted")
        return self


class EndpointLedger(FrozenCertificateModel):
    target_error_radius: Literal[3]
    target_vertical_derivative_cap: Literal[10]
    t35_remainder_cap: Rational
    t4_remainder_cap: Rational
    full_norm_controls_a: Literal[True]
    full_norm_controls_d: Literal[True]
    full_norm_controls_r: Literal[True]
    endpoint_implication_is_conditional_on_existence: Literal[True]
    endpoint_bound_proved: Literal[False]


class DltLedger(FrozenCertificateModel):
    published_scalar_theorem: Literal[True]
    published_output_derivatives: Literal["q in {0,2}"]
    signed_complex_finite_fiber_q1_theorem_published: Literal[False]
    small_dense_core_independent_of_center_cutoff: Literal[True]
    q1_heat_constant: Literal["(2e xi)^(-1/2)"]
    retained_damping_exponent: Literal["-(1-xi)Lambda_* delta+C_infinity g(C_bar) pi sqrt(delta)"]
    rational_launch_norm_lower: Rational
    strict_integer_g_lower: Literal[3942398]
    rational_log10_lower_t35: Rational
    rational_log10_lower_t4: Rational
    certified_power_t35: Literal[1195]
    certified_power_t4: Literal[1276]
    published_simple_one_slab_constants_rejected: Literal[True]
    every_adaptive_schedule_rejected: Literal[False]
    retained_interior_minimum: Literal["pi^2 g(C_bar)^2/(2e Lambda_*)"]
    q1_extension_requires_new_theorem: Literal[True]

    @model_validator(mode="after")
    def reconstructs_rational_tail_obstruction(self: Self) -> Self:
        if self.rational_launch_norm_lower != EXPECTED_NORM_LOWER:
            raise ValueError("the DLT launch norm lower witness drifted")
        t35 = _rational_dlt_log_lower(Fraction(59, 100_000))
        t4 = _rational_dlt_log_lower(Fraction(63, 100_000))
        if (self.rational_log10_lower_t35, self.rational_log10_lower_t4) != (t35, t4):
            raise ValueError("the rational DLT logarithmic lower bounds drifted")
        if not (t35 > self.certified_power_t35 and t4 > self.certified_power_t4):
            raise ValueError("the displayed DLT powers are not strictly certified")
        return self


class ClLedger(FrozenCertificateModel):
    published_general_theorem_is_scalar: Literal[True]
    published_nse_application: Literal["scalar 2D vorticity"]
    exact_3d_velocity_theorem_published: Literal[False]
    asymptotic_constant: Rational
    asymptotic_mu_minimum: Literal[3000]
    first_slab_width_threshold: Literal[754]
    omitted_launch_coefficient_floor: Rational
    desired_radius: Literal[3]
    restart_operator_lower_formula: Literal["p_j>=1-Z_1"]
    scalar_full_ball_radius_nondecreasing: Literal[True]
    narrow_rectangle_scalar_ball_no_go: Literal[True]
    full_resident_wide_dense_no_go: Literal[True]
    implicit_wide_representation_classified: Literal[False]
    finite_fiber_extension_requires_new_theorem: Literal[True]

    @model_validator(mode="after")
    def reconstructs_narrow_rectangle_threshold(self: Self) -> Self:
        if self.omitted_launch_coefficient_floor != Fraction(640, 9):
            raise ValueError("the CL omitted-mode coefficient floor drifted")
        if not self.omitted_launch_coefficient_floor > self.desired_radius:
            raise ValueError("the CL first-slab radius obstruction no longer closes")
        if self.asymptotic_constant != Fraction(1571, 100):
            raise ValueError("the CL asymptotic source constant drifted")
        return self


class DenseResourceLedger(FrozenCertificateModel):
    horizontal_half_width: Literal[754]
    horizontal_sites: PositiveCount
    one_grade_dense_binary64_bytes: ByteCount
    one_grade_tib: Rational
    one_grade_host_ratio: Rational
    five_grade_sites: PositiveCount
    five_grade_dense_binary64_bytes: ByteCount
    five_grade_tib: Rational
    five_grade_pib: Rational
    five_grade_host_ratio: Rational
    word_depth_dense_tib: tuple[Rational, Rational, Rational, Rational]
    full_resident_full_array_rejected: Literal[True]
    streamed_factorized_hierarchical_implicit_rejected: Literal[False]
    result_name: Literal["DirectDenseCoreResourceNoGo"]

    @model_validator(mode="after")
    def reconstructs_exact_dense_arithmetic(self: Self) -> Self:
        expected = _dense_resource_values()
        observed = (
            self.horizontal_sites,
            self.one_grade_dense_binary64_bytes,
            self.one_grade_tib,
            self.one_grade_host_ratio,
            self.five_grade_sites,
            self.five_grade_dense_binary64_bytes,
            self.five_grade_tib,
            self.five_grade_pib,
            self.five_grade_host_ratio,
            self.word_depth_dense_tib,
        )
        if observed != expected:
            raise ValueError("the scoped B130 dense-resource arithmetic drifted")
        return self


class VolterraLedger(FrozenCertificateModel):
    error_identity: Literal["(I-K_c)e=g+B(e,e)"]
    bilinear_constant: Literal["beta_h=sqrt(2h/e)"]
    cross_kernel_constant: Literal["M=sqrt(2/e)C_c"]
    iterate_bound: Literal["[M Gamma(1/2)sqrt(h)]^n/Gamma(n/2+1)"]
    resolvent_finite_for_finite_center_and_slab: Literal[True]
    self_map_gate: Literal["Y+Zr^2<=r"]
    contraction_gate: Literal["2Zr<1"]
    uniqueness_scope: Literal["closed radius-r ball around the prescribed center"]
    interval_residual_certified: Literal[False]
    grade_resolvent_certified: Literal[False]
    theorem_packet_is_conditional: Literal[True]


class ScopeLedger(FrozenCertificateModel):
    source_applicability_audit: Literal[True]
    exact_algebraic_obstructions: Literal[True]
    conditional_volterra_packet: Literal[True]
    b56_trajectory_validated: Literal[False]
    b56_exists_through_t35_or_t4_proved: Literal[False]
    endpoint_error_below_three_proved: Literal[False]
    b95_entry_proved: Literal[False]
    b56_global_continuation_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    blowup_or_singularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class CertificateFacts(FrozenCertificateModel):
    schema_version: Literal["b130-linearized-rigorous-integrator-audit-v1"]
    source_lock_count: Literal[10]
    source_lock_digest: Digest
    primary_sources: PrimarySourceLedger
    launch: LaunchLedger
    words: WordLedger
    endpoint: EndpointLedger
    dlt: DltLedger
    cl: ClLedger
    dense_resources: DenseResourceLedger
    volterra: VolterraLedger
    scope: ScopeLedger
    nonclaims: tuple[NonemptyText, ...]


class RigorousIntegratorAuditCertificate(CertificateFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_all_material_claims(self: Self) -> Self:
        expected = _expected_facts()
        if self.model_dump(exclude={"mathematical_digest"}) != expected.model_dump():
            raise ValueError("the B130 certificate facts do not reconstruct")
        actual_digest = _mathematical_digest(expected)
        if self.mathematical_digest != actual_digest:
            raise ValueError("the B130 canonical mathematical digest does not reconstruct")
        if actual_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B130 mathematical digest drifted")
        return self


LAUNCH_LITERAL: dict[Mode, LiteralVector] = {
    (-35152, -4394, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((1400, 9), (0, 1))),
    (-35152, 4394, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((1400, 9), (0, 1))),
    (-30758, -17576, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((200, 9), (0, 1))),
    (-17576, -30758, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((280, 9), (0, 1))),
    (-17576, -2197, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((700, 1), (0, 1))),
    (-17576, 2197, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((700, 1), (0, 1))),
    (-15379, -8788, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((100, 1), (0, 1))),
    (-13858, -1014, 0): (
        ((-8200377792068800, 3979371285238477), (0, 1)),
        ((336215489474820800, 11938113855715431), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-13182, -4394, 0): (
        ((1066610001214948851050, 35814341567146293), (0, 1)),
        ((-1066610001214948851050, 11938113855715431), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-13182, 4394, 0): (((-268034, 9), (0, 1)), ((-268034, 3), (0, 1)), ((0, 1), (0, 1))),
    (-12402, -6266, 0): (
        ((-152022388299121600, 11938113855715431), (0, 1)),
        ((100296928379918400, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-9038, -10554, 0): (
        ((-85351861161236800, 3979371285238477), (0, 1)),
        ((219275190783188800, 11938113855715431), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-8788, -15379, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((140, 1), (0, 1))),
    (-6929, -507, 0): (
        ((-36901700064309600, 3979371285238477), (0, 1)),
        ((504323234212231200, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-6591, -2197, 0): (
        ((533305000607474425525, 3979371285238477), (0, 1)),
        ((-1599915001822423276575, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-6591, 2197, 0): (((-134017, 1), (0, 1)), ((-402051, 1), (0, 1)), ((0, 1), (0, 1))),
    (-6201, -3133, 0): (
        ((-228033582448682400, 3979371285238477), (0, 1)),
        ((451336177709632800, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-4519, -5277, 0): (
        ((-384083375225565600, 3979371285238477), (0, 1)),
        ((328912786174783200, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (-4394, -35152, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (-640, 9))),
    (-2197, -17576, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (-320, 1))),
    (0, 0, -2): (((2, 9), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (0, 1))),
    (0, 0, -1): (((1, 1), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (0, 1))),
    (0, 0, 1): (((1, 1), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (0, 1))),
    (0, 0, 2): (((2, 9), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (0, 1))),
    (2197, 17576, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (320, 1))),
    (4394, 35152, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((0, 1), (640, 9))),
    (4519, 5277, 0): (
        ((-384083375225565600, 3979371285238477), (0, 1)),
        ((328912786174783200, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (6201, 3133, 0): (
        ((-228033582448682400, 3979371285238477), (0, 1)),
        ((451336177709632800, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (6591, -2197, 0): (((-134017, 1), (0, 1)), ((-402051, 1), (0, 1)), ((0, 1), (0, 1))),
    (6591, 2197, 0): (
        ((533305000607474425525, 3979371285238477), (0, 1)),
        ((-1599915001822423276575, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (6929, 507, 0): (
        ((-36901700064309600, 3979371285238477), (0, 1)),
        ((504323234212231200, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (8788, 15379, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((140, 1), (0, 1))),
    (9038, 10554, 0): (
        ((-85351861161236800, 3979371285238477), (0, 1)),
        ((219275190783188800, 11938113855715431), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (12402, 6266, 0): (
        ((-152022388299121600, 11938113855715431), (0, 1)),
        ((100296928379918400, 3979371285238477), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (13182, -4394, 0): (((-268034, 9), (0, 1)), ((-268034, 3), (0, 1)), ((0, 1), (0, 1))),
    (13182, 4394, 0): (
        ((1066610001214948851050, 35814341567146293), (0, 1)),
        ((-1066610001214948851050, 11938113855715431), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (13858, 1014, 0): (
        ((-8200377792068800, 3979371285238477), (0, 1)),
        ((336215489474820800, 11938113855715431), (0, 1)),
        ((0, 1), (0, 1)),
    ),
    (15379, 8788, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((100, 1), (0, 1))),
    (17576, -2197, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((700, 1), (0, 1))),
    (17576, 2197, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((700, 1), (0, 1))),
    (17576, 30758, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((280, 9), (0, 1))),
    (30758, 17576, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((200, 9), (0, 1))),
    (35152, -4394, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((1400, 9), (0, 1))),
    (35152, 4394, 0): (((0, 1), (0, 1)), ((0, 1), (0, 1)), ((1400, 9), (0, 1))),
}


def _decode_gaussian(value: GaussianPair) -> Gaussian:
    return (
        Fraction(*value[0]),
        Fraction(*value[1]),
    )


def _decode_vector(value: LiteralVector) -> ExactVector:
    return (
        _decode_gaussian(value[0]),
        _decode_gaussian(value[1]),
        _decode_gaussian(value[2]),
    )


def _reconstruct_launch() -> ExactField:
    return {mode: _decode_vector(vector) for mode, vector in LAUNCH_LITERAL.items()}


def _field_digest(field: ExactField) -> Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update((str(mode[0]) + "," + str(mode[1]) + "," + str(mode[2]) + ":").encode())
        for real, imaginary in value:
            digest.update(
                (
                    str(real.numerator)
                    + "/"
                    + str(real.denominator)
                    + ","
                    + str(imaginary.numerator)
                    + "/"
                    + str(imaginary.denominator)
                    + ";"
                ).encode()
            )
    return digest.hexdigest()


def _gamma_coordinates(mode: Mode) -> Coordinate:
    x, y, z = mode
    numerator_a = -46 * x + 9 * y
    numerator_b = 9 * x + 46 * y
    if numerator_a % 2197 or numerator_b % 2197:
        raise ValueError("a literal launch mode escaped the Gamma lattice")
    return numerator_a // 2197, numerator_b // 2197, z


def _mode_neg(mode: Mode) -> Mode:
    return (-mode[0], -mode[1], -mode[2])


def _gaussian_conjugate(value: Gaussian) -> Gaussian:
    return value[0], -value[1]


def _is_hermitian(field: ExactField) -> Decision:
    for mode, vector in field.items():
        conjugate = (
            _gaussian_conjugate(vector[0]),
            _gaussian_conjugate(vector[1]),
            _gaussian_conjugate(vector[2]),
        )
        if field.get(_mode_neg(mode)) != conjugate:
            return False
    return True


def _is_divergence_free(field: ExactField) -> Decision:
    for mode, vector in field.items():
        real_dot = sum(Fraction(mode[index]) * vector[index][0] for index in range(3))
        imaginary_dot = sum(Fraction(mode[index]) * vector[index][1] for index in range(3))
        if real_dot or imaginary_dot:
            return False
    return True


def _vector_norm_squared(vector: ExactVector) -> Rational:
    return sum(
        (real * real + imaginary * imaginary for real, imaginary in vector),
        start=Fraction(0),
    )


def _determinant(left: HorizontalCoordinate, right: HorizontalCoordinate) -> int:
    return left[0] * right[1] - left[1] * right[0]


@cache
def _launch_oracle() -> LaunchOracle:
    field = _reconstruct_launch()
    coordinates = {mode: _gamma_coordinates(mode) for mode in field}
    horizontal = frozenset((a, b) for a, b, z in coordinates.values() if z == 0)
    physical_pairs = (
        ((-35152, -4394), (-9038, -10554)),
        ((-17576, -2197), (-15379, -8788)),
    )
    for pair in physical_pairs:
        for mode in pair:
            if (mode[0], mode[1], 0) not in field:
                raise ValueError("a determinant witness left the literal launch")
    first_determinant = abs(_determinant(*physical_pairs[0]))
    second_determinant = abs(_determinant(*physical_pairs[1]))
    physical_determinants = (first_determinant, second_determinant)
    normalized_determinants = (
        first_determinant // 2197,
        second_determinant // 2197,
    )
    coefficient_rows = tuple(
        sorted(
            (coordinate, _vector_norm_squared(field[mode]))
            for mode, coordinate in coordinates.items()
            if max(abs(coordinate[0]), abs(coordinate[1])) == 754
        )
    )
    norm_lower = sum(
        (
            max(max(abs(real), abs(imaginary)) for real, imaginary in vector)
            for vector in field.values()
        ),
        start=Fraction(0),
    )
    launch_digest = _field_digest(field)
    if launch_digest != EXPECTED_LAUNCH_DIGEST:
        raise ValueError("the literal launch digest drifted")
    if coefficient_rows != EXPECTED_WIDTH_ROWS:
        raise ValueError("the width-754 coefficient rows drifted")
    if norm_lower != EXPECTED_NORM_LOWER:
        raise ValueError("the rational launch norm witness drifted")
    return LaunchOracle(
        support_count=len(field),
        horizontal_generator_count=len(horizontal),
        hermitian=_is_hermitian(field),
        mean_zero=(0, 0, 0) not in field,
        divergence_free=_is_divergence_free(field),
        launch_digest=launch_digest,
        maximum_gamma_width=max(max(abs(a), abs(b)) for a, b in horizontal),
        width_coefficient_rows=coefficient_rows,
        physical_determinants=physical_determinants,
        normalized_determinants=normalized_determinants,
        normalized_gcd=math.gcd(*normalized_determinants),
        width_identity_coefficient=571_220,
        width_threshold_gap=2 * 571_220 - 2 * 753**2,
        rational_norm_lower=norm_lower,
    )


def _word_sets(
    generators: frozenset[HorizontalCoordinate],
) -> list[set[HorizontalCoordinate]]:
    result = [{(0, 0)}, set(generators)]
    for _depth in range(2, 7):
        previous = result[-1]
        result.append({(a + x, b + y) for a, b in previous for x, y in generators})
    return result


def _nearest_rank(
    values: list[Eigenvalue],
    numerator: PositiveCount,
    denominator: PositiveCount,
) -> Eigenvalue:
    index = (numerator * len(values) + denominator - 1) // denominator - 1
    return values[index]


def _first_word_depth(
    target: HorizontalCoordinate,
    sums: list[set[HorizontalCoordinate]],
    maximum_depth: Depth,
) -> Depth:
    for depth in range(1, maximum_depth + 1):
        left_depth = depth // 2
        right_depth = depth - left_depth
        if any((target[0] - a, target[1] - b) in sums[right_depth] for a, b in sums[left_depth]):
            return depth
    raise ValueError("a declared primitive target was not reachable")


@cache
def _word_oracle() -> WordOracle:
    launch = _reconstruct_launch()
    horizontal = frozenset(
        (a, b) for a, b, z in (_gamma_coordinates(mode) for mode in launch) if z == 0
    )
    sums = _word_sets(horizontal)
    rows: list[HeatRow] = []
    for depth in range(1, 7):
        points = sums[depth]
        squared = sorted(a * a + b * b for a, b in points if (a, b) != (0, 0))
        minimum_square = squared[0]
        minimizer = min((a, b) for a, b in points if a * a + b * b == minimum_square)
        rows.append(
            HeatRow(
                depth=depth,
                set_count=len(points),
                nonzero_count=len(squared),
                minimum_physical_lambda=2197 * minimum_square,
                canonical_minimizer=minimizer,
                nearest_rank_median=2197 * _nearest_rank(squared, 1, 2),
                nearest_rank_q90=2197 * _nearest_rank(squared, 9, 10),
                maximum_physical_lambda=2197 * squared[-1],
            )
        )
    counts = tuple(row.set_count for row in rows)
    q90_values = tuple(row.nearest_rank_q90 for row in rows)
    if counts != EXPECTED_WORD_COUNTS:
        raise ValueError("the exact word counts drifted")
    if q90_values != EXPECTED_Q90:
        raise ValueError("the conventional nearest-rank quantiles drifted")
    primitive_depths = tuple(
        (target, _first_word_depth(target, sums, 10))
        for target, _expected_depth in EXPECTED_PRIMITIVE_DEPTHS
    )
    if primitive_depths != EXPECTED_PRIMITIVE_DEPTHS:
        raise ValueError("the primitive word-depth ledger drifted")
    containment = all(
        all(sums[earlier] <= sums[depth] for earlier in range(depth)) for depth in range(2, 7)
    )
    return WordOracle(
        rows=tuple(rows),
        primitive_depths=primitive_depths,
        exact_depth_sets_contain_earlier_sets=containment,
    )


def _rational_dlt_log_lower(time_square_root_lower: Rational) -> Rational:
    logarithm_numerator_lower = -2 + Fraction(2, 5) * 3_942_398 * 3 * time_square_root_lower
    return logarithm_numerator_lower * Fraction(3, 7)


def _dense_resource_values() -> tuple[
    int,
    int,
    Rational,
    Rational,
    int,
    int,
    Rational,
    Rational,
    Rational,
    tuple[Rational, Rational, Rational, Rational],
]:
    horizontal_sites = (2 * 754 + 1) ** 2
    one_grade_bytes = 8 * horizontal_sites**2
    five_grade_sites = 5 * horizontal_sites
    five_grade_bytes = 8 * five_grade_sites**2
    word_dense_tib = tuple(
        Fraction(8 * (5 * count) ** 2, 2**40) for count in EXPECTED_WORD_COUNTS[2:6]
    )
    if len(word_dense_tib) != 4:
        raise ValueError("the word dense-resource ledger lost a depth")
    return (
        horizontal_sites,
        one_grade_bytes,
        Fraction(one_grade_bytes, 2**40),
        Fraction(one_grade_bytes, 128 * 2**30),
        five_grade_sites,
        five_grade_bytes,
        Fraction(five_grade_bytes, 2**40),
        Fraction(five_grade_bytes, 2**50),
        Fraction(five_grade_bytes, 128 * 2**30),
        (
            word_dense_tib[0],
            word_dense_tib[1],
            word_dense_tib[2],
            word_dense_tib[3],
        ),
    )


def _manifest_digest(values: tuple[Digest, ...]) -> Digest:
    digest = hashlib.sha256()
    for value in values:
        digest.update(value.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def _source_lock_digest(source_locks: tuple[SourceLock, ...]) -> Digest:
    digest = hashlib.sha256()
    for relative_path, expected_digest in source_locks:
        digest.update(relative_path.encode())
        digest.update(b"\0")
        digest.update(expected_digest.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_source_locks(source_locks: tuple[SourceLock, ...] = SOURCE_LOCKS) -> None:
    for relative_path, expected_digest in source_locks:
        actual_digest = _sha256(REPOSITORY_ROOT / relative_path)
        if actual_digest != expected_digest:
            raise ValueError("B130 source lock drifted: " + relative_path)


@cache
def _expected_facts() -> CertificateFacts:
    launch = _launch_oracle()
    words = _word_oracle()
    dense_values = _dense_resource_values()
    return CertificateFacts(
        schema_version=SCHEMA_VERSION,
        source_lock_count=10,
        source_lock_digest=_source_lock_digest(SOURCE_LOCKS),
        primary_sources=PrimarySourceLedger(
            source_count=10,
            source_hashes=PRIMARY_SOURCE_HASHES,
            source_manifest_digest=_manifest_digest(PRIMARY_SOURCE_HASHES),
            extracted_introduction_digest=EXTRACTED_INTRODUCTION_SHA256,
            scratch_replay_sha256=SCRATCH_REPLAY_SHA256,
            scratch_replay_payload_digest=SCRATCH_REPLAY_PAYLOAD_DIGEST,
            all_sources_checked_during_hostile_review=True,
            permanent_test_requires_tmp_sources=False,
        ),
        launch=LaunchLedger(
            support_count=44,
            horizontal_generator_count=40,
            hermitian=True,
            mean_zero=True,
            divergence_free=True,
            launch_digest=launch.launch_digest,
            maximum_gamma_width=754,
            width_coefficient_rows=launch.width_coefficient_rows,
            physical_determinants=launch.physical_determinants,
            normalized_determinants=launch.normalized_determinants,
            normalized_gcd=1,
            width_identity_coefficient=571_220,
            width_threshold_gap=8422,
            rational_norm_lower=launch.rational_norm_lower,
        ),
        words=WordLedger(
            rows=words.rows,
            primitive_depths=words.primitive_depths,
            exact_depth_sets_contain_earlier_sets=True,
            reachability_proves_nonzero_coefficient=False,
            heat_quantiles_are_coefficient_bounds=False,
        ),
        endpoint=EndpointLedger(
            target_error_radius=3,
            target_vertical_derivative_cap=10,
            t35_remainder_cap=Fraction(82, 25),
            t4_remainder_cap=Fraction(183, 50),
            full_norm_controls_a=True,
            full_norm_controls_d=True,
            full_norm_controls_r=True,
            endpoint_implication_is_conditional_on_existence=True,
            endpoint_bound_proved=False,
        ),
        dlt=DltLedger(
            published_scalar_theorem=True,
            published_output_derivatives="q in {0,2}",
            signed_complex_finite_fiber_q1_theorem_published=False,
            small_dense_core_independent_of_center_cutoff=True,
            q1_heat_constant="(2e xi)^(-1/2)",
            retained_damping_exponent=("-(1-xi)Lambda_* delta+C_infinity g(C_bar) pi sqrt(delta)"),
            rational_launch_norm_lower=EXPECTED_NORM_LOWER,
            strict_integer_g_lower=3_942_398,
            rational_log10_lower_t35=_rational_dlt_log_lower(Fraction(59, 100_000)),
            rational_log10_lower_t4=_rational_dlt_log_lower(Fraction(63, 100_000)),
            certified_power_t35=1195,
            certified_power_t4=1276,
            published_simple_one_slab_constants_rejected=True,
            every_adaptive_schedule_rejected=False,
            retained_interior_minimum="pi^2 g(C_bar)^2/(2e Lambda_*)",
            q1_extension_requires_new_theorem=True,
        ),
        cl=ClLedger(
            published_general_theorem_is_scalar=True,
            published_nse_application="scalar 2D vorticity",
            exact_3d_velocity_theorem_published=False,
            asymptotic_constant=Fraction(1571, 100),
            asymptotic_mu_minimum=3000,
            first_slab_width_threshold=754,
            omitted_launch_coefficient_floor=Fraction(640, 9),
            desired_radius=3,
            restart_operator_lower_formula="p_j>=1-Z_1",
            scalar_full_ball_radius_nondecreasing=True,
            narrow_rectangle_scalar_ball_no_go=True,
            full_resident_wide_dense_no_go=True,
            implicit_wide_representation_classified=False,
            finite_fiber_extension_requires_new_theorem=True,
        ),
        dense_resources=DenseResourceLedger(
            horizontal_half_width=754,
            horizontal_sites=dense_values[0],
            one_grade_dense_binary64_bytes=dense_values[1],
            one_grade_tib=dense_values[2],
            one_grade_host_ratio=dense_values[3],
            five_grade_sites=dense_values[4],
            five_grade_dense_binary64_bytes=dense_values[5],
            five_grade_tib=dense_values[6],
            five_grade_pib=dense_values[7],
            five_grade_host_ratio=dense_values[8],
            word_depth_dense_tib=dense_values[9],
            full_resident_full_array_rejected=True,
            streamed_factorized_hierarchical_implicit_rejected=False,
            result_name="DirectDenseCoreResourceNoGo",
        ),
        volterra=VolterraLedger(
            error_identity="(I-K_c)e=g+B(e,e)",
            bilinear_constant="beta_h=sqrt(2h/e)",
            cross_kernel_constant="M=sqrt(2/e)C_c",
            iterate_bound="[M Gamma(1/2)sqrt(h)]^n/Gamma(n/2+1)",
            resolvent_finite_for_finite_center_and_slab=True,
            self_map_gate="Y+Zr^2<=r",
            contraction_gate="2Zr<1",
            uniqueness_scope="closed radius-r ball around the prescribed center",
            interval_residual_certified=False,
            grade_resolvent_certified=False,
            theorem_packet_is_conditional=True,
        ),
        scope=ScopeLedger(
            source_applicability_audit=True,
            exact_algebraic_obstructions=True,
            conditional_volterra_packet=True,
            b56_trajectory_validated=False,
            b56_exists_through_t35_or_t4_proved=False,
            endpoint_error_below_three_proved=False,
            b95_entry_proved=False,
            b56_global_continuation_proved=False,
            arbitrary_data_regularity_proved=False,
            blowup_or_singularity_proved=False,
            clay_problem_solved=False,
        ),
        nonclaims=NONCLAIMS,
    )


def _canonical_json(value: object) -> NonemptyText:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _mathematical_digest(facts: CertificateFacts) -> Digest:
    payload = facts.model_dump(mode="json")
    return hashlib.sha256(_canonical_json(payload).encode()).hexdigest()


def build_certificate() -> RigorousIntegratorAuditCertificate:
    _verify_source_locks()
    facts = _expected_facts()
    return RigorousIntegratorAuditCertificate(
        schema_version=facts.schema_version,
        source_lock_count=facts.source_lock_count,
        source_lock_digest=facts.source_lock_digest,
        primary_sources=facts.primary_sources,
        launch=facts.launch,
        words=facts.words,
        endpoint=facts.endpoint,
        dlt=facts.dlt,
        cl=facts.cl,
        dense_resources=facts.dense_resources,
        volterra=facts.volterra,
        scope=facts.scope,
        nonclaims=facts.nonclaims,
        mathematical_digest=_mathematical_digest(facts),
    )


def test_independent_literal_launch_lattice_and_width_reconstruct() -> None:
    ledger = build_certificate().launch
    assert ledger.support_count == 44
    assert ledger.horizontal_generator_count == 40
    assert ledger.hermitian and ledger.mean_zero and ledger.divergence_free
    assert ledger.launch_digest == EXPECTED_LAUNCH_DIGEST
    assert ledger.maximum_gamma_width == 754
    assert ledger.normalized_determinants == (150_788, 54_925)
    assert ledger.normalized_gcd == 1
    assert ledger.width_threshold_gap == 8422
    assert ledger.width_coefficient_rows == EXPECTED_WIDTH_ROWS


def test_literal_launch_mutation_changes_the_frozen_digest() -> None:
    field = _reconstruct_launch()
    mode = min(field)
    vector = field[mode]
    field[mode] = (
        (vector[0][0] + 1, vector[0][1]),
        vector[1],
        vector[2],
    )
    assert _field_digest(field) != EXPECTED_LAUNCH_DIGEST


def test_word_counts_nearest_rank_heat_and_primitive_depths_reconstruct() -> None:
    ledger = build_certificate().words
    assert tuple(row.set_count for row in ledger.rows) == EXPECTED_WORD_COUNTS
    assert tuple(row.nearest_rank_q90 for row in ledger.rows) == EXPECTED_Q90
    assert ledger.rows[-1].minimum_physical_lambda == 4394
    assert ledger.rows[-1].maximum_physical_lambda == 45_178_932_240
    assert ledger.primitive_depths == EXPECTED_PRIMITIVE_DEPTHS
    assert ledger.exact_depth_sets_contain_earlier_sets
    assert not ledger.reachability_proves_nonzero_coefficient
    assert not ledger.heat_quantiles_are_coefficient_bounds


def test_dlt_rational_proof_bounds_and_scope_reconstruct() -> None:
    ledger = build_certificate().dlt
    assert ledger.rational_log10_lower_t35 == Fraction(1_045_956_669, 875_000)
    assert ledger.rational_log10_lower_t4 == Fraction(1_116_919_833, 875_000)
    assert ledger.rational_log10_lower_t35 > ledger.certified_power_t35
    assert ledger.rational_log10_lower_t4 > ledger.certified_power_t4
    assert ledger.published_simple_one_slab_constants_rejected
    assert not ledger.every_adaptive_schedule_rejected
    assert ledger.q1_extension_requires_new_theorem


@pytest.mark.parametrize(
    ("z_one", "old_radius"),
    (
        (Fraction(0), Fraction(640, 9)),
        (Fraction(1, 3), Fraction(71)),
        (Fraction(99, 100), Fraction(5)),
    ),
)
def test_cl_restart_lower_bound_forces_strict_radius_growth(
    z_one: Rational,
    old_radius: Rational,
) -> None:
    p_lower = 1 - z_one
    y_bound = p_lower * old_radius
    strict_new_numerator = y_bound + Fraction(1, 10_000)
    new_radius = strict_new_numerator / (1 - z_one)
    assert p_lower > 0
    assert (1 - z_one) * new_radius > y_bound
    assert new_radius > old_radius


def test_cl_and_endpoint_truth_scope_reconstruct() -> None:
    certificate = build_certificate()
    assert certificate.cl.omitted_launch_coefficient_floor == Fraction(640, 9)
    assert certificate.cl.omitted_launch_coefficient_floor > certificate.cl.desired_radius
    assert certificate.cl.scalar_full_ball_radius_nondecreasing
    assert not certificate.cl.implicit_wide_representation_classified
    assert not certificate.endpoint.endpoint_bound_proved
    assert certificate.endpoint.t35_remainder_cap == Fraction(82, 25)
    assert certificate.endpoint.t4_remainder_cap == Fraction(183, 50)


def test_exact_dense_resource_arithmetic_has_declared_scope() -> None:
    ledger = build_certificate().dense_resources
    assert ledger.horizontal_sites == 2_277_081
    assert ledger.one_grade_dense_binary64_bytes == 41_480_783_044_488
    assert ledger.one_grade_host_ratio == Fraction(
        41_480_783_044_488,
        128 * 2**30,
    )
    assert ledger.five_grade_dense_binary64_bytes == 1_037_019_576_112_200
    assert ledger.five_grade_pib == Fraction(1_037_019_576_112_200, 2**50)
    assert ledger.full_resident_full_array_rejected
    assert not ledger.streamed_factorized_hierarchical_implicit_rejected


def test_volterra_packet_remains_conditional() -> None:
    ledger = build_certificate().volterra
    assert ledger.error_identity == "(I-K_c)e=g+B(e,e)"
    assert ledger.iterate_bound == "[M Gamma(1/2)sqrt(h)]^n/Gamma(n/2+1)"
    assert ledger.resolvent_finite_for_finite_center_and_slab
    assert ledger.theorem_packet_is_conditional
    assert not ledger.interval_residual_certified
    assert not ledger.grade_resolvent_certified


@pytest.mark.parametrize(
    ("field_name", "forged_value"),
    (
        ("launch", None),
        ("words", None),
        ("dlt", None),
        ("cl", None),
        ("dense_resources", None),
        ("volterra", None),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_every_material_top_level_mutation(
    field_name: NonemptyText,
    forged_value: object,
) -> None:
    certificate = build_certificate()
    payload = certificate.model_dump()
    payload[field_name] = forged_value
    with pytest.raises(ValidationError):
        RigorousIntegratorAuditCertificate.model_validate(payload)


def test_certificate_rejects_nested_truth_boundary_mutations() -> None:
    certificate = build_certificate()
    forged_scope = certificate.scope.model_copy(update={"clay_problem_solved": True})
    payload = certificate.model_dump()
    payload["scope"] = forged_scope
    with pytest.raises(ValidationError):
        RigorousIntegratorAuditCertificate.model_validate(payload)

    forged_launch = certificate.launch.model_copy(update={"maximum_gamma_width": 753})
    payload = certificate.model_dump()
    payload["launch"] = forged_launch
    with pytest.raises(ValidationError):
        RigorousIntegratorAuditCertificate.model_validate(payload)


def test_source_lock_mutation_fails_closed() -> None:
    first_path, _first_digest = SOURCE_LOCKS[0]
    forged_locks = ((first_path, "0" * 64), *SOURCE_LOCKS[1:])
    with pytest.raises(ValueError, match="source lock drifted"):
        _verify_source_locks(forged_locks)


def test_strict_frozen_schema_roundtrip_and_canonical_digest() -> None:
    certificate = build_certificate()
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert (
        RigorousIntegratorAuditCertificate.model_validate_json(certificate.model_dump_json())
        == certificate
    )
    assert RigorousIntegratorAuditCertificate.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError):
        RigorousIntegratorAuditCertificate.model_validate(
            certificate.model_dump() | {"extra": True}
        )
    payload = certificate.model_dump()
    payload["source_lock_count"] = "10"
    with pytest.raises(ValidationError):
        RigorousIntegratorAuditCertificate.model_validate(payload)
    with pytest.raises(ValidationError):
        certificate.source_lock_count = 9  # type: ignore[misc,assignment]


def test_permanent_documents_preserve_go_and_strict_nonclaims() -> None:
    certificate = build_certificate()
    audit = AUDIT_PATH.read_text()
    normalized_audit = " ".join(audit.split())
    review = REVIEW_PATH.read_text()
    normalized_review = " ".join(review.split())
    required_audit_phrases = (
        "DirectDenseCoreResourceNoGo",
        "p=||A L^-1 J|| >=1-Z_1",
        "(I-K_c)e=g+B(e,e)",
        "does not certify a trajectory",
        "does not solve Navier--Stokes",
    )
    assert all(phrase in normalized_audit for phrase in required_audit_phrases)
    assert "**GO.**" in normalized_review
    assert "It is **not** a trajectory certificate." in normalized_review
    assert "no remaining source-algorithm no-go overclaim" in normalized_review
    assert certificate.nonclaims == NONCLAIMS
    assert not certificate.scope.b56_trajectory_validated
    assert not certificate.scope.b95_entry_proved
    assert not certificate.scope.clay_problem_solved
