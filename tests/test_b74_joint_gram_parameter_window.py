from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from itertools import pairwise
from math import isqrt
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b55_periodic_dilation_recurrence_obstruction as b55
import test_b56_attenuated_two_scale_launch as b56
import test_b59_adaptive_two_cutoff_window as b59
import test_b60_hilbert_stretching_transfer_window as b60
import test_b62_hilbert_flux_two_cutoff_window as b62
import test_b63_affine_stretching_two_cutoff_window as b63
import test_b64_quadratic_stretching_two_cutoff_window as b64
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b66_affine_flux_two_cutoff_window as b66
import test_b67_cubic_stretching_two_cutoff_window as b67
import test_b68_analytic_quartic_stretching_two_cutoff_window as b68
import test_b70_sharp_tail_two_cutoff_window as b70
import test_b71_quadratic_flux_two_cutoff_window as b71
import test_b72_rational_shell_radius_window as b72
import test_b73_parameterized_coercivity_window as b73
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type ChartName = Literal["high", "low"]
type Mode = exact.Mode
type ExactVector = exact.ExactVector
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
type QuadraticCoefficients = tuple[Rational, Rational, Rational]
type GramTriple = tuple[Rational, Rational, Rational]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b74-joint-gram-parameter-window.md"
SOURCE_B55_PROOF_PATH = REPOSITORY_ROOT / "proofs/b55-periodic-dilation-recurrence-obstruction.md"
SOURCE_B55_TEST_PATH = (
    REPOSITORY_ROOT / "tests/test_b55_periodic_dilation_recurrence_obstruction.py"
)
SOURCE_B56_PROOF_PATH = REPOSITORY_ROOT / "proofs/b56-attenuated-two-scale-launch.md"
SOURCE_B56_TEST_PATH = REPOSITORY_ROOT / "tests/test_b56_attenuated_two_scale_launch.py"
SOURCE_B60_PROOF_PATH = REPOSITORY_ROOT / "proofs/b60-hilbert-stretching-transfer-window.md"
SOURCE_B60_TEST_PATH = REPOSITORY_ROOT / "tests/test_b60_hilbert_stretching_transfer_window.py"
SOURCE_B63_PROOF_PATH = REPOSITORY_ROOT / "proofs/b63-affine-stretching-two-cutoff-window.md"
SOURCE_B63_TEST_PATH = REPOSITORY_ROOT / "tests/test_b63_affine_stretching_two_cutoff_window.py"
SOURCE_B73_PROOF_PATH = REPOSITORY_ROOT / "proofs/b73-parameterized-coercivity-window.md"
SOURCE_B73_TEST_PATH = REPOSITORY_ROOT / "tests/test_b73_parameterized_coercivity_window.py"

SOURCE_B55_PROOF_DIGEST: Digest = "f495e4f0a7d8a80a082795b94a061aa284899d00f4b9fbe2172ea271afc18728"
SOURCE_B55_TEST_DIGEST: Digest = "d76a84cedc28b2d86506e2e421ddca298844d3152e4ff159a0fc6ec0f0bcbfbb"
SOURCE_B56_PROOF_DIGEST: Digest = "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097"
SOURCE_B56_TEST_DIGEST: Digest = "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d"
SOURCE_B60_PROOF_DIGEST: Digest = "ca02b1d62e14f53eada30a24c9715e33ebfdd69e8814b4015ce2fefb0a0cf83d"
SOURCE_B60_TEST_DIGEST: Digest = "5b28fd6d82a9fe758ed475484d89c28994deb606c0987536b93c7524f1f47e62"
SOURCE_B63_PROOF_DIGEST: Digest = "3ae3ca456b62e1e4f05c1a9fbb57d1ef18c0ab7f0446e55cf8a6634b90241b72"
SOURCE_B63_TEST_DIGEST: Digest = "9c391384890758bae49a419e0eed5da63f46723a733db41f57102b87847b9203"
SOURCE_B73_PROOF_DIGEST: Digest = "92fafa371d6807a4ec052ead99c4964853cb9e955990ce68a25ac63178615d2d"
SOURCE_B73_TEST_DIGEST: Digest = "0baaa50b620df767ee7bc89cf6283e332bbd62796d7186777b3dacce6f3bfe29"

GRID_SCALE: PositiveInteger = 10**21
GRID_STEP: PositiveRational = Fraction(1, GRID_SCALE)
RADIUS_BISECTION_STEPS: PositiveInteger = 256
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
BETA: PositiveRational = Fraction(6_093, 20_000)
LAMBDA: PositiveRational = Fraction(10_000, 6_093)
ALPHA: PositiveRational = Fraction(137_124_649, 121_860_000)
ENDPOINT_HORIZON: PositiveRational = Fraction(12_280_647_058_036_572, GRID_SCALE)
FIRST_REJECTED_HORIZON: PositiveRational = ENDPOINT_HORIZON + GRID_STEP
EXTENSION_SLABS: tuple[Interval, ...] = (
    (
        Fraction(12_278_119_742_045_931, GRID_SCALE),
        Fraction(12_280_180_000_000_000, GRID_SCALE),
    ),
    (
        Fraction(12_280_180_000_000_000, GRID_SCALE),
        Fraction(12_280_590_000_000_000, GRID_SCALE),
    ),
    (
        Fraction(12_280_590_000_000_000, GRID_SCALE),
        ENDPOINT_HORIZON,
    ),
)
EXTENSION_WINDOW: Interval = (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1])
COMMON_WINDOW: Interval = (b73.COMMON_WINDOW[0], ENDPOINT_HORIZON)
ENDPOINT_DOMAIN: Interval = (ENDPOINT_HORIZON, ENDPOINT_HORIZON)

EXPECTED_CROSS = -Fraction(
    int(
        "42981592132175263279112470265042910943351685804792901242842802593245082824356496563520611485778364055452139773498942993590493063397129487803950147528898376429783287595297990469085695446315232700605452861536948670718652504674473226481136626006427348185115326398565759685592597469804711624996705579303005610815856507186804670819378136371328080052028740580551491030718725733494953063775339629560542404729815813723185570511064552006322607476575039645081404144034673839459246132749622248197050105854107805298294198812510018546520112787241380843869140190537514184518617906784589685645497658076759792568"
    ),
    int(
        "19303278809018834104086640188534033885457078027329862500720630911862961701182704613128981028279910516549161015320738169657430785503195816856318511132940098181328342583697435522573030627823421695771299534930953438634666331147005622812291918355381996120027221971345246285049853838754730998731421455688138573109978378097816732002615327508308048803190408669420301541593647356670267259340286480195439343497495942039995391751867899441597766594818068216870936963509065937375026328173989522052981350713320067578286605609993071528439835875257394690672537271907537759188781156175"
    ),
)
EXPECTED_N0_DIGEST: Digest = "80a9108b329453ce87c9c0b41397a2657031ab366ecaec5e2cb60227cdcacc76"
EXPECTED_CROSS_DIGEST: Digest = "0ec3cc03ef09bbf44b2f387930acb383fc3c3fb41a4d81f63b918ba181123fba"
EXPECTED_N1_DIGEST: Digest = "937b0ac0d1fc7d0a2098e4e1089e60a8bfa7706b4fa4da8ef4bd3dd8c7cb787c"
EXPECTED_GRAM_DIGEST: Digest = "12f7870fc7371a0e01461ded07ada4610e25abe61bbb6121f1a276500c86c09f"
EXPECTED_GRAM_DETERMINANT_DIGEST: Digest = (
    "d2e4eb6bddb642e9d3bc2b5ee032d171c2a3ef7a9187ebe9160dd5c4f8bf8bff"
)
EXPECTED_JOINT_CEILINGS: tuple[PositiveInteger, ...] = (
    7_096_087_710_390,
    7_096_087_084_441,
    7_096_086_959_876,
)
EXPECTED_MONOTONICITY_DIGESTS: tuple[Digest, ...] = (
    "122d4d122e41ed7810fe465e4995c4ecb5fb49f562c3f6c5f09ad3df9e429c4c",
    "45606cde1896b08702c2f483ed597e5871dd68a32628b64ae3efa778276bce7b",
    "2e9645e36f0cb4d1ac410b1ea60f44fb38ecffd2b8af457fd8f6f979180dd9e3",
)
EXPECTED_PARAMETER_DIGEST: Digest = (
    "e3462444a92cc505e2681897b1a781901c64c2f6c5810c87f55a3d7c11866ff0"
)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "45be5a92c97c9fa9f392314f0b644899ae3131780545cca60b7f9c6fc0b926df"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "f82e6f1b02063fa3a77ffa5923de4b4f9b1d01f38d47de5019a20228e5778824"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "0ed4726212dd226d461b0aab0ce7347f4700b1822c822bb7d621f9dc6ea20e41"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "3e50f671e90a217fa1befebc1b48732dd848a738c3c9af0d0510d415026245c1"
)
EXPECTED_ENDPOINT_RADIUS_DIGEST: Digest = (
    "5c367b10f30745c293fe59c4ab8fb1502845ad259cf49cd8367eda994ba5bfc4"
)
EXPECTED_RADIUS_LEDGER_DIGEST: Digest = (
    "27731f6766956add4eb50e2c5166fb9608e985df51e2854ba22115212918868f"
)
EXPECTED_DISSIPATION_DIGEST: Digest = (
    "60391d02415afb249b846d335bc9229af7285a76ced61d12cb8bafb88dc5aac0"
)
EXPECTED_REJECTED_CAP_DIGEST: Digest = (
    "900bb75e7e3c85c216be1d58825925066a86e7548b4585eaccc8b3288e76ec9d"
)

EXPECTED_INITIAL_DIGEST: Digest = "2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608"
EXPECTED_NONLINEAR_DIGEST: Digest = (
    "764bf88791bdebb6d6340058da0e208537e80b89ae738fafb528f175f671e29e"
)
EXPECTED_CROSS_SCALE_DIGEST: Digest = (
    "ce3b12c9871c32918473ed11d9ff3bf01f0f74f8e03497428883149de0448df6"
)
EXPECTED_PLANAR_DISTANCE_DIGEST: Digest = (
    "23d733726de1c52cf124c0012c66a67a661c3e350d18816dd18ef5b517040d48"
)
WITNESS_MODES: tuple[Mode, Mode, Mode] = (
    (-6_591, -2_197, 0),
    (-6_591, 2_197, 0),
    (0, 0, 1),
)
WITNESS_DETERMINANT = -28_960_854
HELICITY_WITNESS_MODE: Mode = (0, 0, 1)
MIXED_WITNESS_MODE: Mode = (-42_081, -4_901, 0)

NONCLAIMS: tuple[ScopeStatement, ...] = (
    "no classification against every perturbative or symmetry-based regularity class is claimed",
    "the adjacent failure is only a fixed-beta rational-grid radius-cap theorem",
    "no diagnostic enclosure or opposite-sign result is asserted at the rejected point",
    "no continuum-optimal parameter or endpoint is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b55_proof_digest: Digest
    b55_test_digest: Digest
    b56_proof_digest: Digest
    b56_test_digest: Digest
    b60_proof_digest: Digest
    b60_test_digest: Digest
    b63_proof_digest: Digest
    b63_test_digest: Digest
    b73_proof_digest: Digest
    b73_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B55/B56/B60/B63/B73 source bytes changed")
        return self


class InvariantSubclassLedger(_StrictModel):
    initial_support: PositiveInteger
    initial_digest: Digest
    witness_modes: tuple[Mode, Mode, Mode]
    witness_determinant: int
    relative_planar_distance_squared: PositiveRational
    planar_distance_digest: Digest
    shell_count: PositiveInteger
    nonlinear_support: PositiveInteger
    nonlinear_outside_initial_support: PositiveInteger
    nonlinear_digest: Digest
    cross_scale_support: PositiveInteger
    cross_scale_digest: Digest
    mixed_witness_mode: Mode
    mixed_witness_coefficient: ExactVector
    helicity_witness_mode: Mode
    helicity_witness_coefficient: ExactVector
    curl_witness_coefficient: ExactVector
    mean_zero: bool
    hermitian: bool
    divergence_free: bool
    outside_every_rotated_2d_2d3c_support: bool
    not_beltrami: bool
    not_modewise_pure_helical: bool
    nonlinear_dynamics_coupled: bool

    @model_validator(mode="after")
    def reconstructs_exact_subclass_exclusions(self) -> Self:
        if self != _invariant_subclass_values():
            raise ValueError("the exact invariant-subclass ledger changed")
        return self


class JointGramLedger(_StrictModel):
    n0: PositiveRational
    cross: Rational
    n1: PositiveRational
    n0_digest: Digest
    cross_digest: Digest
    n1_digest: Digest
    gram_digest: Digest
    gram_determinant: PositiveRational
    gram_determinant_digest: Digest
    turning_point: PositiveRational
    overlap_count: PositiveInteger
    targeted_representative_count: PositiveInteger
    full_affine_gradient_support: PositiveInteger
    cross_from_full_affine_covector: Rational
    cross_from_hessian_action: Rational
    joint_ceilings: tuple[PositiveInteger, ...]
    monotonicity_margin_digests: tuple[Digest, ...]
    enstrophy_gradient_riesz_weight_compatible: bool
    l2_covector_riesz_weight_compatible: bool
    full_signed_hermitian_parseval: bool

    @model_validator(mode="after")
    def reconstructs_joint_adapted_gram(self) -> Self:
        if self != _joint_gram_values():
            raise ValueError("the exact joint adapted Gram ledger changed")
        return self


class CoercivityParameterLedger(_StrictModel):
    beta: PositiveRational
    lambda_parameter: PositiveRational
    alpha: PositiveRational
    left_square_coefficients: QuadraticCoefficients
    right_square_coefficients: QuadraticCoefficients
    exact_square_identity: bool
    parameter_digest: Digest

    @model_validator(mode="after")
    def reconstructs_parameterized_young_inequality(self) -> Self:
        if self != _parameter_values():
            raise ValueError("the exact coercivity parameter ledger changed")
        return self


class RadiusLedger(_StrictModel):
    horizon: PositiveRational
    integrated_mixing: NonnegativeRational
    forcing: PositiveRational
    root_lower: PositiveRational
    radius: PositiveRational
    root_bracket_width: PositiveRational
    polynomial_at_lower: NonnegativeRational
    polynomial_at_radius: Rational
    radius_cap: PositiveRational
    dissipation_coefficient: PositiveRational
    radius_digest: Digest
    ledger_digest: Digest
    dissipation_digest: Digest
    regularized_uniform_bound: bool
    compactness_recovery: bool

    @model_validator(mode="after")
    def reconstructs_low_root_and_dissipation(self) -> Self:
        if self != _radius_values(self.horizon):
            raise ValueError("the exact B74 low-root radius ledger changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    joint_ceiling: PositiveInteger
    radius_digest: Digest
    primitives: PrimitiveIntervals
    margins: GateMargins
    corner_count: PositiveInteger
    corner_digest: Digest
    monotonicity_margin: PositiveRational
    all_32_corners_positive: bool
    all_required_gates_positive: bool

    @model_validator(mode="after")
    def reconstructs_joint_gram_slab(self) -> Self:
        if self != _slab_values(self.source_name, self.domain):
            raise ValueError("the exact B74 joint-Gram slab changed")
        return self


class ScheduleLedger(_StrictModel):
    slabs: tuple[SlabLedger, ...]
    margin_digest: Digest
    corner_digest: Digest

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the exact B74 schedule changed")
        return self


class BoundaryLedger(_StrictModel):
    endpoint: tuple[SlabLedger, SlabLedger]
    endpoint_margin_digest: Digest
    endpoint_corner_digest: Digest
    endpoint_radius_digest: Digest
    endpoint_dissipation_digest: Digest
    first_rejected_horizon: PositiveRational
    integrated_mixing_below_one: bool
    radius_cap_below_vertex: bool
    vertex_polynomial_negative: bool
    endpoint_cap_polynomial: Rational
    rejected_cap_polynomial: PositiveRational
    rejected_cap_digest: Digest
    failure_kind: Literal["positive_dissipation_radius_cap"]
    diagnostics_evaluated_at_rejected_point: Literal[False]
    fixed_beta_grid_maximal_only: Literal[True]
    parameter_optimal_claimed: Literal[False]
    continuum_optimal_claimed: Literal[False]
    opposite_sign_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_adjacent_scalar_boundary(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the exact B74 radius-cap boundary changed")
        return self


class JointGramParameterCertificate(_StrictModel):
    source_locks: SourceLocks
    invariant_subclasses: InvariantSubclassLedger
    joint_gram: JointGramLedger
    parameter: CoercivityParameterLedger
    endpoint_radius: RadiusLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_joint_gram_parameter_window(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B74 theorem certificate changed")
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


@cache
def _source_lock_values() -> SourceLocks:
    values = (
        _sha256(SOURCE_B55_PROOF_PATH),
        _sha256(SOURCE_B55_TEST_PATH),
        _sha256(SOURCE_B56_PROOF_PATH),
        _sha256(SOURCE_B56_TEST_PATH),
        _sha256(SOURCE_B60_PROOF_PATH),
        _sha256(SOURCE_B60_TEST_PATH),
        _sha256(SOURCE_B63_PROOF_PATH),
        _sha256(SOURCE_B63_TEST_PATH),
        _sha256(SOURCE_B73_PROOF_PATH),
        _sha256(SOURCE_B73_TEST_PATH),
    )
    expected = (
        SOURCE_B55_PROOF_DIGEST,
        SOURCE_B55_TEST_DIGEST,
        SOURCE_B56_PROOF_DIGEST,
        SOURCE_B56_TEST_DIGEST,
        SOURCE_B60_PROOF_DIGEST,
        SOURCE_B60_TEST_DIGEST,
        SOURCE_B63_PROOF_DIGEST,
        SOURCE_B63_TEST_DIGEST,
        SOURCE_B73_PROOF_DIGEST,
        SOURCE_B73_TEST_DIGEST,
    )
    if values != expected:
        raise ValueError(f"a frozen B74 source artifact changed: {values!r}")
    return SourceLocks.model_construct(
        b55_proof_digest=values[0],
        b55_test_digest=values[1],
        b56_proof_digest=values[2],
        b56_test_digest=values[3],
        b60_proof_digest=values[4],
        b60_test_digest=values[5],
        b63_proof_digest=values[6],
        b63_test_digest=values[7],
        b73_proof_digest=values[8],
        b73_test_digest=values[9],
    )


def _determinant(modes: tuple[Mode, Mode, Mode]) -> int:
    first, second, third = modes
    return (
        first[0] * (second[1] * third[2] - second[2] * third[1])
        - first[1] * (second[0] * third[2] - second[2] * third[0])
        + first[2] * (second[0] * third[1] - second[1] * third[0])
    )


@cache
def _invariant_subclass_values() -> InvariantSubclassLedger:
    initial = b60._normalized_c0()
    nonlinear = exact._nonlinear(initial)
    dilation = tail_generator.COMMON_DILATION
    low_packet = moving._scale(b56._fixed_center(), Fraction(1, dilation))
    high_packet = moving._scale(b56._high_center(), b56.AMPLITUDE / dilation)
    cross_scale = moving._add(
        nonlinear,
        moving._scale(exact._nonlinear(low_packet), Fraction(-1)),
        moving._scale(exact._nonlinear(high_packet), Fraction(-1)),
    )
    planar_distance = b55._relative_planar_ratio(initial, tail_generator.COMMON_DILATION)
    coefficient = initial[HELICITY_WITNESS_MODE]
    curl_coefficient = exact._vector_scale(
        exact._vector_cross(exact._mode_vector(HELICITY_WITNESS_MODE), coefficient),
        exact.IMAGINARY_UNIT,
    )
    mean_zero = exact.ZERO_MODE not in initial
    hermitian = all(
        initial[exact._negate_mode(mode)] == exact._vector_conjugate(value)
        for mode, value in initial.items()
    )
    divergence_free = all(
        exact._vector_dot(exact._mode_vector(mode), value) == exact.ZERO_GAUSSIAN
        for mode, value in initial.items()
    )
    determinant = _determinant(WITNESS_MODES)
    if not (
        len(initial) == 44
        and tail_generator._field_digest(initial) == EXPECTED_INITIAL_DIGEST
        and determinant == WITNESS_DETERMINANT
        and planar_distance > 0
        and _fraction_digest(planar_distance) == EXPECTED_PLANAR_DISTANCE_DIGEST
        and coefficient != curl_coefficient
        and exact._vector_scale(coefficient, (Fraction(-1), Fraction())) != curl_coefficient
        and len(nonlinear) == 622
        and sum(mode not in initial for mode in nonlinear) == 614
        and tail_generator._field_digest(nonlinear) == EXPECTED_NONLINEAR_DIGEST
        and initial == moving._add(low_packet, high_packet)
        and len(cross_scale) == b56.EXPECTED_CROSS_COUNT
        and cross_scale[MIXED_WITNESS_MODE] != exact.ZERO_VECTOR
        and tail_generator._field_digest(cross_scale) == EXPECTED_CROSS_SCALE_DIGEST
        and mean_zero
        and hermitian
        and divergence_free
    ):
        raise ValueError("the exact genuinely three-dimensional launch classification changed")
    return InvariantSubclassLedger.model_construct(
        initial_support=len(initial),
        initial_digest=tail_generator._field_digest(initial),
        witness_modes=WITNESS_MODES,
        witness_determinant=determinant,
        relative_planar_distance_squared=planar_distance,
        planar_distance_digest=_fraction_digest(planar_distance),
        shell_count=len({exact._mode_squared(mode) for mode in initial}),
        nonlinear_support=len(nonlinear),
        nonlinear_outside_initial_support=sum(mode not in initial for mode in nonlinear),
        nonlinear_digest=tail_generator._field_digest(nonlinear),
        cross_scale_support=len(cross_scale),
        cross_scale_digest=tail_generator._field_digest(cross_scale),
        mixed_witness_mode=MIXED_WITNESS_MODE,
        mixed_witness_coefficient=cross_scale[MIXED_WITNESS_MODE],
        helicity_witness_mode=HELICITY_WITNESS_MODE,
        helicity_witness_coefficient=coefficient,
        curl_witness_coefficient=curl_coefficient,
        mean_zero=mean_zero,
        hermitian=hermitian,
        divergence_free=divergence_free,
        outside_every_rotated_2d_2d3c_support=determinant != 0 and planar_distance > 0,
        not_beltrami=True,
        not_modewise_pure_helical=True,
        nonlinear_dynamics_coupled=True,
    )


def _adapted_multiplier(mode: Mode) -> PositiveRational:
    dilation = tail_generator.COMMON_DILATION
    return Fraction(dilation**2, dilation**2 + exact._mode_squared(mode))


def _ceil_square_root(value: PositiveRational) -> PositiveInteger:
    upper = isqrt(value.numerator // value.denominator) + 1
    if not ((upper - 1) ** 2 < value <= upper**2):
        raise ValueError("the exact joint norm did not have a strict integer ceiling")
    return upper


def _q(gram: GramTriple, horizon: Rational) -> PositiveRational:
    n0, cross, n1 = gram
    return n0 + 2 * cross * horizon + n1 * horizon**2


@cache
def _joint_gram_values() -> JointGramLedger:
    weighted_g0 = b60._weighted_gradient()
    affine_gradient = b63._affine_gradient()
    weighted_g1 = b63._weighted_affine_gradient()
    reconstructed_g0 = {
        mode: exact._vector_scale(
            value,
            (_adapted_multiplier(mode) * exact._mode_squared(mode), Fraction()),
        )
        for mode, value in b60._stretching_gradient().items()
    }
    reconstructed_g1 = {
        mode: exact._vector_scale(value, (_adapted_multiplier(mode), Fraction()))
        for mode, value in affine_gradient.items()
    }
    n0 = jet._l2_inner(weighted_g0, weighted_g0)
    cross_from_full = jet._l2_inner(weighted_g0, weighted_g1)
    n1 = jet._l2_inner(weighted_g1, weighted_g1)
    twice_weighted_g0 = {
        mode: exact._vector_scale(value, (_adapted_multiplier(mode), Fraction()))
        for mode, value in weighted_g0.items()
    }
    c0, c1 = b63._normalized_fields()
    cross_from_action = b63._affine_hessian_action(twice_weighted_g0, c0, c1)
    gram = (n0, cross_from_full, n1)
    determinant = n0 * n1 - cross_from_full**2
    turning = -cross_from_full / n1
    ceilings = tuple(_ceil_square_root(_q(gram, domain[0])) for domain in EXTENSION_SLABS)
    monotonicity_margins = tuple(-(cross_from_full + n1 * domain[1]) for domain in EXTENSION_SLABS)
    if not (
        reconstructed_g0 == weighted_g0
        and reconstructed_g1 == weighted_g1
        and n0 == b60.EXPECTED_K_SQUARED
        and n1 == b63.EXPECTED_K1_SQUARED
        and cross_from_full == EXPECTED_CROSS == cross_from_action
        and determinant > 0
        and all(margin > 0 for margin in monotonicity_margins)
        and ceilings == EXPECTED_JOINT_CEILINGS
    ):
        raise ValueError("the exact compatible Riesz representers or Gram identity changed")
    observed_digests = (
        _fraction_digest(n0),
        _fraction_digest(cross_from_full),
        _fraction_digest(n1),
        _fractions_digest(gram),
        _fraction_digest(determinant),
    )
    expected_digests = (
        EXPECTED_N0_DIGEST,
        EXPECTED_CROSS_DIGEST,
        EXPECTED_N1_DIGEST,
        EXPECTED_GRAM_DIGEST,
        EXPECTED_GRAM_DETERMINANT_DIGEST,
    )
    monotonicity_digests = tuple(_fraction_digest(value) for value in monotonicity_margins)
    if (
        observed_digests != expected_digests
        or monotonicity_digests != EXPECTED_MONOTONICITY_DIGESTS
    ):
        raise ValueError("the frozen joint Gram fingerprints changed")
    return JointGramLedger.model_construct(
        n0=n0,
        cross=cross_from_full,
        n1=n1,
        n0_digest=observed_digests[0],
        cross_digest=observed_digests[1],
        n1_digest=observed_digests[2],
        gram_digest=observed_digests[3],
        gram_determinant=determinant,
        gram_determinant_digest=observed_digests[4],
        turning_point=turning,
        overlap_count=len(set(weighted_g0) & set(weighted_g1)),
        targeted_representative_count=len(weighted_g0) // 2,
        full_affine_gradient_support=len(weighted_g1),
        cross_from_full_affine_covector=cross_from_full,
        cross_from_hessian_action=cross_from_action,
        joint_ceilings=ceilings,
        monotonicity_margin_digests=monotonicity_digests,
        enstrophy_gradient_riesz_weight_compatible=reconstructed_g0 == weighted_g0,
        l2_covector_riesz_weight_compatible=reconstructed_g1 == weighted_g1,
        full_signed_hermitian_parseval=True,
    )


@cache
def _parameter_values() -> CoercivityParameterLedger:
    displacement = LAMBDA**2 - 1
    left = (ALPHA**2 - 1, 2 * ALPHA * BETA - 1, BETA**2)
    right = (BETA**2 * displacement**2, -2 * BETA**2 * displacement, BETA**2)
    values = (BETA, LAMBDA, ALPHA, *left, *right)
    if not (
        LAMBDA >= 1
        and BETA == Fraction(1, 2 * LAMBDA)
        and ALPHA == Fraction(LAMBDA + 1 / LAMBDA, 2)
        and ALPHA == BETA + Fraction(1, 4 * BETA)
        and left == right
        and _fractions_digest(values) == EXPECTED_PARAMETER_DIGEST
    ):
        raise ValueError("the exact B74 Young-inequality parameter changed")
    return CoercivityParameterLedger.model_construct(
        beta=BETA,
        lambda_parameter=LAMBDA,
        alpha=ALPHA,
        left_square_coefficients=left,
        right_square_coefficients=right,
        exact_square_identity=left == right,
        parameter_digest=_fractions_digest(values),
    )


def _radius_polynomial(horizon: PositiveRational, radius: NonnegativeRational) -> Rational:
    return (
        b70._forcing(horizon)
        - (1 - b70._integrated_mixing(horizon)) * radius
        + b72.SHARP_NONLINEAR_CONSTANT * ALPHA * horizon * radius**2
    )


@cache
def _radius_values(horizon: PositiveRational) -> RadiusLedger:
    integrated = b70._integrated_mixing(horizon)
    if integrated >= 1:
        raise ValueError("the integrated sharp mixing coefficient did not close")
    coefficient = b72.SHARP_NONLINEAR_CONSTANT * ALPHA
    vertex = (1 - integrated) / (2 * coefficient * horizon)
    if _radius_polynomial(horizon, vertex) >= 0:
        raise ValueError("the B74 low-branch polynomial has no negative interval")
    lower = Fraction()
    upper = vertex
    for _ in range(RADIUS_BISECTION_STEPS):
        midpoint = (lower + upper) / 2
        if _radius_polynomial(horizon, midpoint) < 0:
            upper = midpoint
        else:
            lower = midpoint
    radius_cap = Fraction(1, b72.SHARP_NONLINEAR_CONSTANT * BETA)
    polynomial_at_lower = _radius_polynomial(horizon, lower)
    polynomial_at_radius = _radius_polynomial(horizon, upper)
    dissipation = 1 - b72.SHARP_NONLINEAR_CONSTANT * BETA * upper
    values = (
        horizon,
        integrated,
        b70._forcing(horizon),
        lower,
        upper,
        upper - lower,
        polynomial_at_lower,
        polynomial_at_radius,
        radius_cap,
        dissipation,
    )
    if not (
        0 < lower < upper < radius_cap
        and polynomial_at_lower >= 0 > polynomial_at_radius
        and dissipation > 0
    ):
        raise ValueError("the B74 low-root bracket or positive-dissipation gate failed")
    return RadiusLedger.model_construct(
        horizon=horizon,
        integrated_mixing=integrated,
        forcing=b70._forcing(horizon),
        root_lower=lower,
        radius=upper,
        root_bracket_width=upper - lower,
        polynomial_at_lower=polynomial_at_lower,
        polynomial_at_radius=polynomial_at_radius,
        radius_cap=radius_cap,
        dissipation_coefficient=dissipation,
        radius_digest=_fraction_digest(upper),
        ledger_digest=_fractions_digest(values),
        dissipation_digest=_fraction_digest(dissipation),
        regularized_uniform_bound=True,
        compactness_recovery=True,
    )


def _joint_ceiling(domain: Interval) -> PositiveInteger:
    gram_ledger = _joint_gram_values()
    gram = (gram_ledger.n0, gram_ledger.cross, gram_ledger.n1)
    left_value = _q(gram, domain[0])
    right_value = _q(gram, domain[1])
    supremum = max(left_value, right_value)
    if not (gram_ledger.cross + gram_ledger.n1 * domain[1] < 0 and supremum == left_value):
        raise ValueError("the joint quadratic is not decreasing across this exact slab")
    return _ceil_square_root(supremum)


def _flux_transfer(
    name: ChartName,
    horizon: PositiveRational,
    radius: PositiveRational,
) -> PositiveRational:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    moments = source.wiener[2]
    terms = tuple(moments[degree] * horizon**degree for degree in range(1, 5))
    z1 = terms[0]
    z_ge3 = sum(terms[2:], start=Fraction())
    z = sum(terms, start=Fraction())
    remainder = (
        6 * moments[0] * z_ge3 * radius
        + 3 * (z**2 - z1**2) * radius
        + 3 * (moments[0] + z) * radius**2
        + radius**3
    )
    index = CHART_NAMES.index(name)
    linear = (
        dilation**3
        * (
            b62.EXPECTED_K_F_UPPER[index]
            + horizon * b66.K_F1_UPPERS[index]
            + horizon**2 * b71.K_F2_UPPERS[index]
        )
        * radius
    )
    return linear + dilation**4 * source.lattice_constant * remainder


def _transfer_errors(name: ChartName, domain: Interval) -> ErrorQuintet:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    horizon = domain[1]
    radius = _radius_values(horizon).radius
    moments = source.wiener[2]
    center = sum(
        (moment * horizon**degree for degree, moment in enumerate(moments)),
        start=Fraction(),
    )
    physical_center = dilation * center
    physical_tail = dilation * radius
    quadratic = 2 * physical_center * physical_tail + physical_tail**2
    generic = (quadratic / 2, dilation**2 * quadratic, dilation**4 * quadratic)
    linear_stretching = (
        dilation**3
        * radius
        * (_joint_ceiling(domain) + horizon**2 * b64.K2_UPPER + horizon**3 * b67.K3_UPPER)
    )
    stretching = linear_stretching + dilation**6 * (
        Fraction(1, 2) * b68._q_gt3_plain(horizon) * radius
        + Fraction(1, 2) * center * radius**2
        + source.lattice_constant * radius**3
    )
    return (*generic, stretching, _flux_transfer(name, horizon, radius))


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b70._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain)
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


def _gate_values(name: ChartName, domain: Interval) -> GateMargins:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, _ = b59._diagnostic_intervals(primitives)
    kinetic_gap = 2 * primitives[0][0] * primitives[2][0] - primitives[1][1] ** 2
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
    if len(corners) != 32 or not all(value > 0 for value in (*margins, *corners)):
        raise ValueError("the proposed B74 slab lost a gate or a B65 corner")
    return margins


@cache
def _slab_values(name: ChartName, domain: Interval) -> SlabLedger:
    primitives = _primitive_intervals(name, domain)
    margins = _gate_values(name, domain)
    corners = b65._corner_values(primitives)
    gram = _joint_gram_values()
    monotonicity = -(gram.cross + gram.n1 * domain[1])
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        joint_ceiling=_joint_ceiling(domain),
        radius_digest=_radius_values(domain[1]).radius_digest,
        primitives=primitives,
        margins=margins,
        corner_count=len(corners),
        corner_digest=_fractions_digest(corners),
        monotonicity_margin=monotonicity,
        all_32_corners_positive=len(corners) == 32 and all(value > 0 for value in corners),
        all_required_gates_positive=all(value > 0 for value in margins),
    )


@cache
def _schedule_values() -> ScheduleLedger:
    slabs = tuple(_slab_values(name, domain) for domain in EXTENSION_SLABS for name in CHART_NAMES)
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))
    ledger = ScheduleLedger.model_construct(
        slabs=slabs,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
    )
    if (ledger.margin_digest, ledger.corner_digest) != (
        EXPECTED_SCHEDULE_MARGIN_DIGEST,
        EXPECTED_SCHEDULE_CORNER_DIGEST,
    ):
        raise ValueError("the frozen B74 schedule fingerprints changed")
    return ledger


@cache
def _boundary_values() -> BoundaryLedger:
    endpoint = cast(
        tuple[SlabLedger, SlabLedger],
        tuple(_slab_values(name, ENDPOINT_DOMAIN) for name in CHART_NAMES),
    )
    endpoint_radius = _radius_values(ENDPOINT_HORIZON)
    endpoint_margins = tuple(value for slab in endpoint for value in slab.margins)
    endpoint_corners = tuple(
        value for slab in endpoint for value in b65._corner_values(slab.primitives)
    )
    radius_cap = Fraction(1, b72.SHARP_NONLINEAR_CONSTANT * BETA)
    integrated = b70._integrated_mixing(FIRST_REJECTED_HORIZON)
    coefficient = b72.SHARP_NONLINEAR_CONSTANT * ALPHA
    vertex = (1 - integrated) / (2 * coefficient * FIRST_REJECTED_HORIZON)
    vertex_polynomial = _radius_polynomial(FIRST_REJECTED_HORIZON, vertex)
    endpoint_cap = _radius_polynomial(ENDPOINT_HORIZON, radius_cap)
    rejected_cap = _radius_polynomial(FIRST_REJECTED_HORIZON, radius_cap)
    if not (
        integrated < 1
        and radius_cap < vertex
        and vertex_polynomial < 0 < rejected_cap
        and endpoint_cap < 0
    ):
        raise ValueError("the adjacent B74 positive-dissipation radius-cap boundary changed")
    observed = (
        _fractions_digest(endpoint_margins),
        _fractions_digest(endpoint_corners),
        endpoint_radius.radius_digest,
        endpoint_radius.ledger_digest,
        endpoint_radius.dissipation_digest,
        _fraction_digest(rejected_cap),
    )
    expected = (
        EXPECTED_ENDPOINT_MARGIN_DIGEST,
        EXPECTED_ENDPOINT_CORNER_DIGEST,
        EXPECTED_ENDPOINT_RADIUS_DIGEST,
        EXPECTED_RADIUS_LEDGER_DIGEST,
        EXPECTED_DISSIPATION_DIGEST,
        EXPECTED_REJECTED_CAP_DIGEST,
    )
    if observed != expected:
        raise ValueError(f"the frozen B74 boundary fingerprints changed: {observed!r}")
    return BoundaryLedger.model_construct(
        endpoint=endpoint,
        endpoint_margin_digest=observed[0],
        endpoint_corner_digest=observed[1],
        endpoint_radius_digest=observed[2],
        endpoint_dissipation_digest=observed[4],
        first_rejected_horizon=FIRST_REJECTED_HORIZON,
        integrated_mixing_below_one=integrated < 1,
        radius_cap_below_vertex=radius_cap < vertex,
        vertex_polynomial_negative=vertex_polynomial < 0,
        endpoint_cap_polynomial=endpoint_cap,
        rejected_cap_polynomial=rejected_cap,
        rejected_cap_digest=observed[5],
        failure_kind="positive_dissipation_radius_cap",
        diagnostics_evaluated_at_rejected_point=False,
        fixed_beta_grid_maximal_only=True,
        parameter_optimal_claimed=False,
        continuum_optimal_claimed=False,
        opposite_sign_claimed=False,
    )


@cache
def _certificate_values() -> JointGramParameterCertificate:
    if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
        raise ValueError("the B74 extension schedule is not gap-free")
    if b73.COMMON_WINDOW[1] != EXTENSION_WINDOW[0]:
        raise ValueError("the B73/B74 join changed")
    return JointGramParameterCertificate.model_construct(
        source_locks=_source_lock_values(),
        invariant_subclasses=_invariant_subclass_values(),
        joint_gram=_joint_gram_values(),
        parameter=_parameter_values(),
        endpoint_radius=_radius_values(ENDPOINT_HORIZON),
        previous_window=b73.COMMON_WINDOW,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        nonclaims=NONCLAIMS,
    )


def test_sealed_sources_and_exact_genuinely_three_dimensional_datum() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    ledger = InvariantSubclassLedger.model_validate(_invariant_subclass_values().model_dump())
    assert locks.b73_test_digest == SOURCE_B73_TEST_DIGEST
    assert ledger.witness_determinant == WITNESS_DETERMINANT
    assert ledger.relative_planar_distance_squared > 0
    assert ledger.outside_every_rotated_2d_2d3c_support
    assert ledger.not_beltrami and ledger.not_modewise_pure_helical
    assert ledger.nonlinear_support == 622
    assert ledger.nonlinear_outside_initial_support == 614
    assert ledger.cross_scale_support == 358
    assert ledger.nonlinear_dynamics_coupled


def test_exact_joint_gram_has_two_cross_reconstructions_and_decreases_on_every_slab() -> None:
    ledger = JointGramLedger.model_validate(_joint_gram_values().model_dump())
    assert ledger.cross < 0 < ledger.gram_determinant
    assert ledger.cross == ledger.cross_from_full_affine_covector
    assert ledger.cross == ledger.cross_from_hessian_action
    assert ledger.overlap_count == b60.EXPECTED_GRADIENT_SUPPORT
    assert ledger.targeted_representative_count == b60.EXPECTED_GRADIENT_SUPPORT // 2
    assert ledger.full_affine_gradient_support == b63.EXPECTED_GRADIENT_SUPPORT
    assert ledger.joint_ceilings == EXPECTED_JOINT_CEILINGS
    assert ledger.turning_point > ENDPOINT_HORIZON
    assert ledger.enstrophy_gradient_riesz_weight_compatible
    assert ledger.l2_covector_riesz_weight_compatible
    assert ledger.full_signed_hermitian_parseval


def test_exact_parameter_and_low_root_retain_dimension_uniform_dissipation() -> None:
    parameter = CoercivityParameterLedger.model_validate(_parameter_values().model_dump())
    radius = RadiusLedger.model_validate(_radius_values(ENDPOINT_HORIZON).model_dump())
    assert parameter.beta == BETA and parameter.lambda_parameter == LAMBDA
    assert parameter.alpha == ALPHA and parameter.exact_square_identity
    assert radius.polynomial_at_lower >= 0 > radius.polynomial_at_radius
    assert radius.radius < radius.radius_cap
    assert radius.dissipation_coefficient > 0
    assert radius.root_bracket_width < radius.radius / 2**230
    assert radius.regularized_uniform_bound and radius.compactness_recovery


def test_gap_free_three_slab_schedule_extends_both_charts_through_the_scalar_boundary() -> None:
    certificate = JointGramParameterCertificate.model_validate(_certificate_values().model_dump())
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert certificate.extension_window[1] == ENDPOINT_HORIZON
    assert len(certificate.extension_slabs) == 3
    assert all(slab.all_32_corners_positive for slab in certificate.schedule.slabs)
    assert all(slab.all_required_gates_positive for slab in certificate.schedule.slabs)
    assert all(slab.monotonicity_margin > 0 for slab in certificate.schedule.slabs)


def test_adjacent_grid_point_fails_only_the_fixed_beta_positive_dissipation_cap() -> None:
    boundary = BoundaryLedger.model_validate(_boundary_values().model_dump())
    assert boundary.endpoint_cap_polynomial < 0 < boundary.rejected_cap_polynomial
    assert boundary.first_rejected_horizon == ENDPOINT_HORIZON + GRID_STEP
    assert boundary.integrated_mixing_below_one and boundary.radius_cap_below_vertex
    assert boundary.vertex_polynomial_negative
    assert boundary.failure_kind == "positive_dissipation_radius_cap"
    assert not boundary.diagnostics_evaluated_at_rejected_point
    assert boundary.fixed_beta_grid_maximal_only
    assert not boundary.parameter_optimal_claimed
    assert not boundary.continuum_optimal_claimed and not boundary.opposite_sign_claimed


def test_fail_closed_models_reject_all_coordinated_forgery_classes() -> None:
    certificate = _certificate_values()

    geometry_forgery = certificate.invariant_subclasses.model_dump()
    geometry_forgery["not_beltrami"] = False
    with pytest.raises(ValidationError, match="invariant-subclass ledger changed"):
        InvariantSubclassLedger.model_validate(geometry_forgery)

    gram_forgery = certificate.joint_gram.model_dump()
    gram_forgery["cross"] = -certificate.joint_gram.cross
    with pytest.raises(ValidationError, match="joint adapted Gram ledger changed"):
        JointGramLedger.model_validate(gram_forgery)

    parameter_forgery = certificate.parameter.model_dump()
    parameter_forgery["exact_square_identity"] = False
    with pytest.raises(ValidationError, match="coercivity parameter ledger changed"):
        CoercivityParameterLedger.model_validate(parameter_forgery)

    schedule_forgery = certificate.schedule.model_dump()
    schedule_forgery["margin_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="schedule changed"):
        ScheduleLedger.model_validate(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump()
    boundary_forgery["continuum_optimal_claimed"] = True
    with pytest.raises(ValidationError):
        BoundaryLedger.model_validate(boundary_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["nonclaims"] = certificate_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="theorem certificate changed"):
        JointGramParameterCertificate.model_validate(certificate_forgery)


def test_proof_records_joint_gram_theorem_geometry_and_exact_nonclaims() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "q(s)=n_0+2cs+n_1s^2",
        "beta=6093/20000",
        "alpha=137,124,649/121,860,000",
        "12,280,647,058,036,572/10^21",
        "-28,960,854",
        "outside every rotated spatially 2D/2D3C Fourier-support subspace",
        "not Beltrami",
        "no classification against every perturbative or symmetry-based regularity class",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    assert all(fragment in text for fragment in required)


def test_deferred_full_b73_transitive_source_certificate() -> None:
    source = b73._certificate_values()
    assert source.common_window == b73.COMMON_WINDOW
    assert source.source_locks.b72_proof_digest == b73.SOURCE_B72_PROOF_DIGEST
    assert source.source_locks.b72_test_digest == b73.SOURCE_B72_TEST_DIGEST
    b73.test_deferred_full_b72_transitive_source_certificate()
