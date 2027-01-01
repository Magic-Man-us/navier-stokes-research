from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.stationary_low_block import (
    FIXED_SCALE,
    B172ExactLowBlockCertificate,
    _write_direction_table,
)
from ns_persistence.certification.stationary_tail_coercivity import (
    B174TailCoercivityCertificate,
)
from ns_persistence.certification.stationary_tail_multiplier import Mode, radial_support

type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]
type DependencyRole = Literal[
    "b168_summary",
    "b168_certificate",
    "b170_summary",
    "b170_certificate",
    "b172_python_source",
    "b172_cpp_source",
    "b172_certificate",
    "b172_summary",
    "b174_python_source",
    "b174_certificate",
    "b174_summary",
    "b172_center_table",
    "b172_low_direction_table",
    "b172_scalar_table",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Field(min_length=1)]

LOW_RADIUS: Literal[12] = 12
HEAD_RADIUS: Literal[6] = 6
COLLAR_RADIUS: Literal[24] = 24
LOW_REPRESENTATIVES: Literal[3561] = 3561
HEAD_REPRESENTATIVES: Literal[447] = 447
COLLAR_REPRESENTATIVES: Literal[25312] = 25312
LOW_AMBIENT_COORDINATES: Literal[14244] = 14244
LOW_FREE_COORDINATES: Literal[14240] = 14240
COLLAR_COORDINATES: Literal[101248] = 101248
BOUND_SCALE: Literal[1152921504606846976] = 1_152_921_504_606_846_976
COLLAR_DIRECTION_ARTIFACT_PATH: Literal[
    "research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt"
] = "research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt"
COLLAR_DIRECTION_SHA256: Literal[
    "7266dea6bab2b15d18a87e90e244d5c14666688ac93de1a686b5f0cda6545f5c"
] = "7266dea6bab2b15d18a87e90e244d5c14666688ac93de1a686b5f0cda6545f5c"
LOW_SUPPORT_SHA256: Literal["2335f2ab3d4010548f4f1a857d2a820262ea64819c26771e862e7b9de7578796"] = (
    "2335f2ab3d4010548f4f1a857d2a820262ea64819c26771e862e7b9de7578796"
)
COLLAR_SUPPORT_SHA256: Literal[
    "6eadf117f18466e1a9f7e065bda6d2d762c6eb263f8f16ce927d40bb6993cdfa"
] = "6eadf117f18466e1a9f7e065bda6d2d762c6eb263f8f16ce927d40bb6993cdfa"

HEAD_CROSS_CAP = Fraction(29, 200)
TAIL_CROSS_CAP = Fraction(1, 250)
RANK_ONE_CAP = Fraction(1, 1000)
TOTAL_CROSS_CAP = Fraction(3, 20)
MIDPOINT_SHIFT = Fraction(1, 10)
MIDPOINT_NORM_CAP = Fraction(101, 1000)
INPUT_OPERATOR_ALLOWANCE = Fraction(11, 250)
SCHUR_ERROR_GATE = Fraction(201, 100000)

SEMANTIC_FIXED_COORDINATES: tuple[tuple[Mode, Literal[0, 1, 2, 3], int], ...] = (
    ((0, 0, 1), 0, 0),
    ((0, 1, 0), 2, 90),
    ((1, 0, 0), 1, 1745),
    ((1, 0, 0), 0, 1744),
)

PROMOTED_ARTIFACT_PATHS: tuple[str, ...] = (
    "src/ns_persistence/certification/stationary_low_collar.py",
    "proofs/b173-exact-low-collar-cross.md",
    "research/runs/b173-exact-low-collar/README.md",
    "research/runs/b173-exact-low-collar/b173-direct-low-collar.cpp",
    "research/runs/b173-exact-low-collar/b173-directed-low-collar.json",
    "research/runs/b173-exact-low-collar/b173-environment.json",
    "research/runs/b173-exact-low-collar/b173-exact-input.json",
    "research/runs/b173-exact-low-collar/b173-exact-low-collar-cross.json",
    "research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt",
    "research/runs/b173-exact-low-collar/b173-resource-measurements.json",
)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b168_summary",
        "research/runs/b168-directed-tail/b168-summary.json",
        "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e",
    ),
    (
        "b168_certificate",
        "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json",
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7",
    ),
    (
        "b170_summary",
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
    ),
    (
        "b170_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "b172_python_source",
        "src/ns_persistence/certification/stationary_low_block.py",
        "ef668240294471e326d0c90b863b07459f18eee60f249c8545609ce40eb2cae4",
    ),
    (
        "b172_cpp_source",
        "research/runs/b172-exact-low-block/b172-direct-low-block.cpp",
        "b29f775fb77157674782cadc3c7206b2956f8399b98c02dd1940fe2df6bb550a",
    ),
    (
        "b172_certificate",
        "research/runs/b172-exact-low-block/b172-exact-low-block-coercivity.json",
        "ffdd4a71f83ce854ab0ce4b321bcd7d690ff6c7c6a110e7743a19d55c2a99251",
    ),
    (
        "b172_summary",
        "research/runs/b172-exact-low-block/b172-summary.json",
        "4456a7d9cad37a2d2bd3a14bcec06c0fea17ace9d4220fe5c728505d926c89ed",
    ),
    (
        "b174_python_source",
        "src/ns_persistence/certification/stationary_tail_coercivity.py",
        "a6baa3abb509fc0850180b0a6b61c4558e4f14e14c67d021f74dc13971eb7a50",
    ),
    (
        "b174_certificate",
        "research/runs/b174-exact-tail-coercivity/b174-exact-tail-coercivity.json",
        "d6e4fa060bb8d0657f7e09cf665e3f5fcf09513fca590fd7b43657e3366ca405",
    ),
    (
        "b174_summary",
        "research/runs/b174-exact-tail-coercivity/b174-summary.json",
        "98866419ab9eb64b9929c80e30eedb0ebb0252795dfb53223e8b3667433563d4",
    ),
    (
        "b172_center_table",
        "research/runs/b172-exact-low-block/b172-fixed-center.txt",
        "407e68edc98dc936d45a02de690592b8d4d3c60d11fe1ca49e0029e09655bb24",
    ),
    (
        "b172_low_direction_table",
        "research/runs/b172-exact-low-block/b172-fixed-directions.txt",
        "e35be72a06b73cf08885bd4ad457f4d7f24033534a4ec3e2c9bd157dafc67a3e",
    ),
    (
        "b172_scalar_table",
        "research/runs/b172-exact-low-block/b172-fixed-scalars.txt",
        "d57598b11da06c7c2eca74edce154ebb8199d22ced9d51814647b0b259814790",
    ),
)


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
    )


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class DependencyArtifact(StrictCertificateModel):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SemanticCoordinate(StrictCertificateModel):
    mode: tuple[SignedInteger, SignedInteger, SignedInteger]
    component: Literal[0, 1, 2, 3]
    rho12_coordinate: NonnegativeInteger


class PreparedInput(StrictCertificateModel):
    schema_version: Literal["b173-exact-low-collar-input-v1"]
    low_radius: Literal[12]
    head_radius: Literal[6]
    collar_radius: Literal[24]
    low_representatives: Literal[3561]
    head_representatives: Literal[447]
    collar_representatives: Literal[25312]
    low_ambient_coordinates: Literal[14244]
    low_free_coordinates: Literal[14240]
    collar_coordinates: Literal[101248]
    fixed_scale: Literal[4503599627370496]
    bound_scale: Literal[1152921504606846976]
    semantic_fixed_coordinates: tuple[
        SemanticCoordinate,
        SemanticCoordinate,
        SemanticCoordinate,
        SemanticCoordinate,
    ]
    dependencies: tuple[DependencyArtifact, ...]
    collar_direction_table_path: ArtifactPath
    collar_direction_table_sha256: Sha256Digest
    low_support_sha256: Sha256Digest
    collar_support_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_census_and_dependencies_hold(self) -> Self:
        observed_semantics = tuple(
            (row.mode, row.component, row.rho12_coordinate)
            for row in self.semantic_fixed_coordinates
        )
        if observed_semantics != SEMANTIC_FIXED_COORDINATES:
            raise ValueError("the B173 semantic fixed-coordinate map drifted")
        observed_dependencies = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed_dependencies != EXPECTED_DEPENDENCIES:
            raise ValueError("the B173 dependency closure drifted")
        observed_support = (
            self.collar_direction_table_path,
            self.collar_direction_table_sha256,
            self.low_support_sha256,
            self.collar_support_sha256,
        )
        expected_support = (
            COLLAR_DIRECTION_ARTIFACT_PATH,
            COLLAR_DIRECTION_SHA256,
            LOW_SUPPORT_SHA256,
            COLLAR_SUPPORT_SHA256,
        )
        if observed_support != expected_support:
            raise ValueError("the exact v12 low/collar support closure drifted")
        return self


class DirectedCrossScan(StrictCertificateModel):
    schema_version: Literal["b173-directed-low-collar-v1"]
    method: Literal["sparse_cross_dense_low_schur_of_augmented_shifted_cholesky"]
    no_fft: Literal[True]
    no_blas: Literal[True]
    long_double_mantissa_bits: Literal[64]
    binary64_radix: Literal[2]
    threads: Literal[32]
    gram_shards: Literal[8]
    low_free_coordinates: Literal[14240]
    collar_coordinates: Literal[101248]
    head_signed_modes: Literal[894]
    semantic_fixed_coordinates_verified: Literal[True]
    candidate_mode_pairs: Literal[885033]
    nonzero_interval_entries: Literal[14160528]
    maximum_column_occupancy: Literal[1424]
    bound_scale: Literal[1152921504606846976]
    shift_numerator: Literal[1]
    shift_denominator: Literal[10]
    interval_row_radius_upper_units: NonnegativeInteger
    interval_column_radius_upper_units: NonnegativeInteger
    interval_operator_error_upper_units: NonnegativeInteger
    interval_operator_allowance_numerator: Literal[11]
    interval_operator_allowance_denominator: Literal[250]
    schur_assembly_error_upper_units: NonnegativeInteger
    cholesky_backward_error_upper_units: NonnegativeInteger
    total_schur_error_upper_units: NonnegativeInteger
    schur_error_gate_numerator: Literal[201]
    schur_error_gate_denominator: Literal[100000]
    positive_pivots: Literal[True]
    minimum_diagonal_lower_units: PositiveInteger
    midpoint_norm_upper_numerator: Literal[101]
    midpoint_norm_upper_denominator: Literal[1000]
    rank_one_operator_upper_units: NonnegativeInteger
    rank_one_gate_numerator: Literal[1]
    rank_one_gate_denominator: Literal[1000]
    cholesky_theorem: Literal["|Delta|<=gamma_(n+1)*|L|*|L|^T;gamma_m=m*u/(1-m*u);u=2^-53"]
    gram_roundoff_theorem: Literal["|fl(C*C^T)-C*C^T|<=gamma_(2*collar_coordinates+6)*|C|*|C|^T"]
    cross_formula: Literal["C_head=-4*D2S(v_<6)_LT/S"]
    rank_formula: Literal["R_LT=4*DS_L_tensor_DS_T/S^2"]
    hermitian_signed_modes_counted_once: Literal[True]
    x_orthonormal_direction_weights: Literal[True]

    @model_validator(mode="after")
    def directed_gates_close(self) -> Self:
        if self.interval_operator_error_upper_units**2 < (
            self.interval_row_radius_upper_units * self.interval_column_radius_upper_units
        ):
            raise ValueError("the interval operator norm is not a directed Schur bound")
        if Fraction(self.interval_operator_error_upper_units, self.bound_scale) >= (
            INPUT_OPERATOR_ALLOWANCE
        ):
            raise ValueError("the B173 interval-operator allowance failed")
        if self.total_schur_error_upper_units != (
            self.schur_assembly_error_upper_units + self.cholesky_backward_error_upper_units
        ):
            raise ValueError("the B173 Schur error sum does not reconstruct")
        if Fraction(self.total_schur_error_upper_units, self.bound_scale) >= SCHUR_ERROR_GATE:
            raise ValueError("the B173 shifted-Schur Cholesky gate failed")
        if Fraction(self.rank_one_operator_upper_units, self.bound_scale) >= RANK_ONE_CAP:
            raise ValueError("the B173 retained rank-one gate failed")
        return self


class SourceLedger(StrictCertificateModel):
    dependencies: tuple[DependencyArtifact, ...]
    prepared_input_path: ArtifactPath
    prepared_input_sha256: Sha256Digest
    collar_direction_table_path: ArtifactPath
    collar_direction_table_sha256: Sha256Digest
    cpp_verifier_path: ArtifactPath
    cpp_verifier_sha256: Sha256Digest
    scan_path: ArtifactPath
    scan_sha256: Sha256Digest
    dependencies_reconstructed_from_frozen_bytes: Literal[True]

    @model_validator(mode="after")
    def dependencies_are_exact(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed != EXPECTED_DEPENDENCIES:
            raise ValueError("the B173 source ledger dependency closure drifted")
        return self


class HeadCrossLedger(StrictCertificateModel):
    split: Literal["center_head=|k|<6"]
    cross_formula: Literal["C_head=-4*D2S(v_<6)_LT/S"]
    augmented_shift: ExactRational
    schur_complement: Literal["(1/10)I-10*C0*C0^T"]
    positive_pivots_certify: Literal["computed_rounded_schur_witness_only"]
    exact_schur_error_transfer: Literal["K0>=-delta*I_after_assembly_plus_cholesky_errors"]
    exact_schur_lower_error_upper: ExactRational
    exact_augmented_positivity_certified: Literal[False]
    numerical_schur_error_gate: ExactRational
    midpoint_operator_upper: ExactRational
    interval_operator_allowance: ExactRational
    head_cross_upper: ExactRational
    head_cross_gate_proved: Literal[True]

    @model_validator(mode="after")
    def exact_head_implication_holds(self) -> Self:
        if self.augmented_shift.as_fraction() != MIDPOINT_SHIFT:
            raise ValueError("the B173 augmented shift drifted")
        if self.numerical_schur_error_gate.as_fraction() != SCHUR_ERROR_GATE:
            raise ValueError("the B173 Schur error gate drifted")
        if not (Fraction(0) < self.exact_schur_lower_error_upper.as_fraction() < SCHUR_ERROR_GATE):
            raise ValueError("the B173 exact Schur lower-error bound failed")
        if self.midpoint_operator_upper.as_fraction() != MIDPOINT_NORM_CAP:
            raise ValueError("the B173 midpoint norm cap drifted")
        if self.interval_operator_allowance.as_fraction() != INPUT_OPERATOR_ALLOWANCE:
            raise ValueError("the B173 interval allowance drifted")
        if self.head_cross_upper.as_fraction() != HEAD_CROSS_CAP:
            raise ValueError("the B173 head-cross cap drifted")
        if MIDPOINT_SHIFT**2 + MIDPOINT_SHIFT * SCHUR_ERROR_GATE != MIDPOINT_NORM_CAP**2:
            raise ValueError("the B173 shifted-Schur norm implication failed")
        if MIDPOINT_NORM_CAP + INPUT_OPERATOR_ALLOWANCE != HEAD_CROSS_CAP:
            raise ValueError("the B173 head-cross arithmetic failed")
        return self


class TailCrossLedger(StrictCertificateModel):
    split: Literal["center_tail=6<=|k|<12;collar=|k|>=12"]
    b172_tail_a1_upper: ExactRational
    b172_stretching_lower: ExactRational
    b172_a1_gate: ExactRational
    polarized_wiener_bound: Literal["abs(D2S(w)[l,t])<=6*A1(w)*||l||_X*||t||_E"]
    collar_weight: Literal["||t||_E<=||t||_X/12"]
    cross_formula: Literal["||-4*D2S(w)_LT/S||<=2*A1(w)/S"]
    tail_cross_upper: ExactRational
    tail_cross_gate_proved: Literal[True]

    @model_validator(mode="after")
    def exact_tail_implication_holds(self) -> Self:
        a1 = self.b172_tail_a1_upper.as_fraction()
        stretching = self.b172_stretching_lower.as_fraction()
        if self.b172_a1_gate.as_fraction() != Fraction(1, 500):
            raise ValueError("the imported B172 A1 gate drifted")
        if not a1 < stretching / 500:
            raise ValueError("the imported B172 A1 inequality failed")
        if not 2 * a1 / stretching < TAIL_CROSS_CAP:
            raise ValueError("the B173 collar-weighted tail gate failed")
        if self.tail_cross_upper.as_fraction() != TAIL_CROSS_CAP:
            raise ValueError("the B173 tail-cross cap drifted")
        return self


class RankOneLedger(StrictCertificateModel):
    retained_term: Literal["4*DS_L_tensor_DS_T/S^2"]
    directed_operator_upper: ExactRational
    rank_one_cap: ExactRational
    rank_one_gate_proved: Literal[True]

    @model_validator(mode="after")
    def exact_rank_gate_holds(self) -> Self:
        if self.rank_one_cap.as_fraction() != RANK_ONE_CAP:
            raise ValueError("the B173 rank-one cap drifted")
        if not self.directed_operator_upper.as_fraction() < RANK_ONE_CAP:
            raise ValueError("the B173 rank-one scan misses its gate")
        return self


class TotalCrossLedger(StrictCertificateModel):
    head_cross_upper: ExactRational
    tail_cross_upper: ExactRational
    rank_one_upper: ExactRational
    total_cross_upper: ExactRational
    exact_sum: Literal["29/200+1/250+1/1000=3/20"]
    requested_gate: ExactRational
    exact_low_collar_cross_bound_certified: Literal[True]

    @model_validator(mode="after")
    def exact_total_reconstructs(self) -> Self:
        observed = (
            self.head_cross_upper.as_fraction(),
            self.tail_cross_upper.as_fraction(),
            self.rank_one_upper.as_fraction(),
            self.total_cross_upper.as_fraction(),
            self.requested_gate.as_fraction(),
        )
        expected = (
            HEAD_CROSS_CAP,
            TAIL_CROSS_CAP,
            RANK_ONE_CAP,
            TOTAL_CROSS_CAP,
            TOTAL_CROSS_CAP,
        )
        if observed != expected or sum(observed[:3], start=Fraction(0)) != observed[3]:
            raise ValueError("the B173 total cross ledger drifted")
        return self


class TruthBoundary(StrictCertificateModel):
    exact_low_collar_cross_bound_certified: Literal[True]
    exact_low_block_coercivity_certified: Literal[True]
    exact_pure_tail_coercivity_certified: Literal[True]
    exact_restricted_residual_certified: Literal[False]
    stationary_root_certified: Literal[False]
    local_maximality_certified: Literal[False]
    global_maximality_certified: Literal[False]
    ward_multiplier_elimination_certified: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_V12_LOW_COLLAR_CROSS_ONLY"]


class B173ExactLowCollarCertificate(StrictCertificateModel):
    schema_version: Literal["b173-exact-low-collar-cross-v1"]
    source: SourceLedger
    scan: DirectedCrossScan
    head: HeadCrossLedger
    tail: TailCrossLedger
    rank_one: RankOneLedger
    total: TotalCrossLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        if self.head.exact_schur_lower_error_upper.as_fraction() != Fraction(
            self.scan.total_schur_error_upper_units, self.scan.bound_scale
        ):
            raise ValueError("the B173 exact Schur error transfer drifted")
        expected = _mathematical_digest(
            self.source,
            self.scan,
            self.head,
            self.tail,
            self.rank_one,
            self.total,
            self.truth,
        )
        if self.mathematical_sha256 != expected:
            raise ValueError("the B173 mathematical digest drifted")
        return self


class B173HostEvidence(StrictCertificateModel):
    kernel: Literal["Linux 7.0.0-28-generic x86_64"]
    cpu: Literal["AMD Ryzen 9 9950X 16-Core Processor"]
    logical_cpus: Literal[32]
    memory_gibibytes: Literal[123]


class B173ToolchainEvidence(StrictCertificateModel):
    compiler: Literal["g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"]
    python: Literal["3.14.3"]
    numpy: Literal["2.4.3"]
    pydantic: Literal["2.12.5"]
    glibc: Literal["2.39"]


class B173ArithmeticContract(StrictCertificateModel):
    double_bytes: Literal[8]
    binary64_radix: Literal[2]
    binary64_mantissa_bits: Literal[53]
    long_double_mantissa_bits: Literal[64]
    compiler_contraction_disabled: Literal[True]
    fast_math_disabled: Literal[True]
    verifier_checks_host_contract_at_startup: Literal[True]
    interval_operations_rounded_outward: Literal[True]
    gram_roundoff_uses_product_and_sum_count: Literal[True]


class B173EnvironmentEvidence(StrictCertificateModel):
    schema_version: Literal["b173-environment-v1"]
    host: B173HostEvidence
    toolchain: B173ToolchainEvidence
    arithmetic_contract: B173ArithmeticContract
    release_compile: ArtifactPath
    ubsan_compile: ArtifactPath
    environment_is_provenance_not_a_mathematical_premise: Literal[True]


class B173ResourceMeasurements(StrictCertificateModel):
    schema_version: Literal["b173-resource-measurements-v1"]
    command: ArtifactPath
    release_wall_seconds: PositiveScalar
    release_user_seconds: PositiveScalar
    release_system_seconds: PositiveScalar
    release_cpu_percent: PositiveInteger
    release_maximum_resident_kibibytes: PositiveInteger
    ubsan_wall_seconds: PositiveScalar
    ubsan_user_seconds: PositiveScalar
    ubsan_system_seconds: PositiveScalar
    ubsan_cpu_percent: PositiveInteger
    ubsan_maximum_resident_kibibytes: PositiveInteger
    release_and_ubsan_stdout_byte_identical: Literal[True]
    positive_pivots_persisted: Literal[True]
    threads: Literal[32]
    gram_shards: Literal[8]
    measurement_is_not_a_mathematical_premise: Literal[True]


class EvidenceArtifact(StrictCertificateModel):
    path: ArtifactPath
    sha256: Sha256Digest


class B173EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b173-exact-low-collar-summary-v1"]
    scope: Literal["exact_v12_low_collar_cross_only"]
    artifacts: Annotated[
        tuple[EvidenceArtifact, ...],
        Field(
            min_length=len(PROMOTED_ARTIFACT_PATHS),
            max_length=len(PROMOTED_ARTIFACT_PATHS),
        ),
    ]
    mathematical_sha256: Sha256Digest
    exact_cross_ledger: Literal["29/200+1/250+1/1000=3/20"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def exact_artifact_set_holds(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B173 artifact set drifted")
        return self


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _support_digest(modes: tuple[Mode, ...]) -> str:
    return hashlib.sha256(json.dumps(modes, separators=(",", ":")).encode()).hexdigest()


def _mathematical_digest(
    source: SourceLedger,
    scan: DirectedCrossScan,
    head: HeadCrossLedger,
    tail: TailCrossLedger,
    rank_one: RankOneLedger,
    total: TotalCrossLedger,
    truth: TruthBoundary,
) -> str:
    payload: JsonValue = {
        "source": source.model_dump(mode="json"),
        "scan": scan.model_dump(mode="json"),
        "head": head.model_dump(mode="json"),
        "tail": tail.model_dump(mode="json"),
        "rank_one": rank_one.model_dump(mode="json"),
        "total": total.model_dump(mode="json"),
        "truth": truth.model_dump(mode="json"),
    }
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256(root / path))
        for role, path, _ in EXPECTED_DEPENDENCIES
    )
    observed = tuple((row.role, row.path, row.sha256) for row in rows)
    if observed != EXPECTED_DEPENDENCIES:
        raise ValueError("the B168/B170/B172/B174 frozen dependency bytes drifted")
    return rows


def _semantic_fixed_rows() -> tuple[
    SemanticCoordinate,
    SemanticCoordinate,
    SemanticCoordinate,
    SemanticCoordinate,
]:
    support = radial_support(LOW_RADIUS)
    index = {mode: position for position, mode in enumerate(support)}
    rows = tuple(
        SemanticCoordinate(
            mode=mode,
            component=component,
            rho12_coordinate=4 * index[mode] + component,
        )
        for mode, component, _ in SEMANTIC_FIXED_COORDINATES
    )
    return rows[0], rows[1], rows[2], rows[3]


def prepare_inputs(root: Path, output_directory: Path) -> PreparedInput:
    output_directory.mkdir(parents=True, exist_ok=True)
    low_support = radial_support(LOW_RADIUS)
    head_support = radial_support(HEAD_RADIUS)
    collar_support = tuple(
        mode
        for mode in radial_support(COLLAR_RADIUS)
        if sum(component * component for component in mode) >= LOW_RADIUS**2
    )
    if (len(low_support), len(head_support), len(collar_support)) != (
        LOW_REPRESENTATIVES,
        HEAD_REPRESENTATIVES,
        COLLAR_REPRESENTATIVES,
    ):
        raise ValueError("the B173 radial support census drifted")
    collar_table = output_directory / "b173-fixed-collar-directions.txt"
    _write_direction_table(collar_table, collar_support)
    prepared = PreparedInput(
        schema_version="b173-exact-low-collar-input-v1",
        low_radius=LOW_RADIUS,
        head_radius=HEAD_RADIUS,
        collar_radius=COLLAR_RADIUS,
        low_representatives=LOW_REPRESENTATIVES,
        head_representatives=HEAD_REPRESENTATIVES,
        collar_representatives=COLLAR_REPRESENTATIVES,
        low_ambient_coordinates=LOW_AMBIENT_COORDINATES,
        low_free_coordinates=LOW_FREE_COORDINATES,
        collar_coordinates=COLLAR_COORDINATES,
        fixed_scale=FIXED_SCALE,
        bound_scale=BOUND_SCALE,
        semantic_fixed_coordinates=_semantic_fixed_rows(),
        dependencies=dependency_artifacts(root),
        collar_direction_table_path=COLLAR_DIRECTION_ARTIFACT_PATH,
        collar_direction_table_sha256=sha256(collar_table),
        low_support_sha256=_support_digest(low_support),
        collar_support_sha256=_support_digest(collar_support),
    )
    input_path = output_directory / "b173-exact-input.json"
    input_path.write_text(prepared.model_dump_json(indent=2) + "\n")
    return prepared


def build_certificate(
    root: Path,
    prepared_input_path: Path,
    collar_direction_table_path: Path,
    cpp_verifier_path: Path,
    scan_path: Path,
) -> B173ExactLowCollarCertificate:
    prepared = PreparedInput.model_validate_json(prepared_input_path.read_text(), strict=True)
    dependencies = dependency_artifacts(root)
    if prepared.dependencies != dependencies:
        raise ValueError("the B173 prepared dependency bytes drifted")
    if prepared.collar_direction_table_sha256 != sha256(collar_direction_table_path):
        raise ValueError("the B173 collar direction table drifted")
    scan = DirectedCrossScan.model_validate_json(scan_path.read_text(), strict=True)
    b172_path = root / EXPECTED_DEPENDENCIES[6][1]
    b174_path = root / EXPECTED_DEPENDENCIES[9][1]
    b172 = B172ExactLowBlockCertificate.model_validate_json(b172_path.read_text(), strict=True)
    b174 = B174TailCoercivityCertificate.model_validate_json(b174_path.read_text(), strict=True)
    if b172.truth.exact_low_block_coercivity_certified is not True:
        raise ValueError("the B172 low block is not certified")
    if b174.truth.analytic_pure_tail_coercivity_at_v12_certified is not True:
        raise ValueError("the B174 pure tail is not certified")
    source = SourceLedger(
        dependencies=dependencies,
        prepared_input_path=_relative(prepared_input_path, root),
        prepared_input_sha256=sha256(prepared_input_path),
        collar_direction_table_path=_relative(collar_direction_table_path, root),
        collar_direction_table_sha256=sha256(collar_direction_table_path),
        cpp_verifier_path=_relative(cpp_verifier_path, root),
        cpp_verifier_sha256=sha256(cpp_verifier_path),
        scan_path=_relative(scan_path, root),
        scan_sha256=sha256(scan_path),
        dependencies_reconstructed_from_frozen_bytes=True,
    )
    head = HeadCrossLedger(
        split="center_head=|k|<6",
        cross_formula="C_head=-4*D2S(v_<6)_LT/S",
        augmented_shift=ExactRational.from_fraction(MIDPOINT_SHIFT),
        schur_complement="(1/10)I-10*C0*C0^T",
        positive_pivots_certify="computed_rounded_schur_witness_only",
        exact_schur_error_transfer=("K0>=-delta*I_after_assembly_plus_cholesky_errors"),
        exact_schur_lower_error_upper=ExactRational.from_fraction(
            Fraction(scan.total_schur_error_upper_units, scan.bound_scale)
        ),
        exact_augmented_positivity_certified=False,
        numerical_schur_error_gate=ExactRational.from_fraction(SCHUR_ERROR_GATE),
        midpoint_operator_upper=ExactRational.from_fraction(MIDPOINT_NORM_CAP),
        interval_operator_allowance=ExactRational.from_fraction(INPUT_OPERATOR_ALLOWANCE),
        head_cross_upper=ExactRational.from_fraction(HEAD_CROSS_CAP),
        head_cross_gate_proved=True,
    )
    tail = TailCrossLedger(
        split="center_tail=6<=|k|<12;collar=|k|>=12",
        b172_tail_a1_upper=ExactRational.from_fraction(b172.tail.tail_a1_upper.as_fraction()),
        b172_stretching_lower=ExactRational.from_fraction(b172.tail.stretching_lower.as_fraction()),
        b172_a1_gate=ExactRational.from_fraction(b172.tail.a1_gate.as_fraction()),
        polarized_wiener_bound=("abs(D2S(w)[l,t])<=6*A1(w)*||l||_X*||t||_E"),
        collar_weight="||t||_E<=||t||_X/12",
        cross_formula="||-4*D2S(w)_LT/S||<=2*A1(w)/S",
        tail_cross_upper=ExactRational.from_fraction(TAIL_CROSS_CAP),
        tail_cross_gate_proved=True,
    )
    rank_upper = Fraction(scan.rank_one_operator_upper_units, scan.bound_scale)
    rank_one = RankOneLedger(
        retained_term="4*DS_L_tensor_DS_T/S^2",
        directed_operator_upper=ExactRational.from_fraction(rank_upper),
        rank_one_cap=ExactRational.from_fraction(RANK_ONE_CAP),
        rank_one_gate_proved=True,
    )
    total = TotalCrossLedger(
        head_cross_upper=ExactRational.from_fraction(HEAD_CROSS_CAP),
        tail_cross_upper=ExactRational.from_fraction(TAIL_CROSS_CAP),
        rank_one_upper=ExactRational.from_fraction(RANK_ONE_CAP),
        total_cross_upper=ExactRational.from_fraction(TOTAL_CROSS_CAP),
        exact_sum="29/200+1/250+1/1000=3/20",
        requested_gate=ExactRational.from_fraction(TOTAL_CROSS_CAP),
        exact_low_collar_cross_bound_certified=True,
    )
    truth = TruthBoundary(
        exact_low_collar_cross_bound_certified=True,
        exact_low_block_coercivity_certified=True,
        exact_pure_tail_coercivity_certified=True,
        exact_restricted_residual_certified=False,
        stationary_root_certified=False,
        local_maximality_certified=False,
        global_maximality_certified=False,
        ward_multiplier_elimination_certified=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="EXACT_V12_LOW_COLLAR_CROSS_ONLY",
    )
    digest = _mathematical_digest(source, scan, head, tail, rank_one, total, truth)
    certificate = B173ExactLowCollarCertificate(
        schema_version="b173-exact-low-collar-cross-v1",
        source=source,
        scan=scan,
        head=head,
        tail=tail,
        rank_one=rank_one,
        total=total,
        truth=truth,
        mathematical_sha256=digest,
    )
    return B173ExactLowCollarCertificate.model_validate(certificate.model_dump(), strict=True)


def build_summary(
    root: Path,
    certificate_path: Path,
) -> B173EvidenceSummary:
    certificate = B173ExactLowCollarCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    artifacts = tuple(
        EvidenceArtifact(path=path, sha256=sha256(root / path)) for path in PROMOTED_ARTIFACT_PATHS
    )
    return B173EvidenceSummary(
        schema_version="b173-exact-low-collar-summary-v1",
        scope="exact_v12_low_collar_cross_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        exact_cross_ledger="29/200+1/250+1/1000=3/20",
        truth_boundary=certificate.truth,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument("root", type=Path)
    prepare_parser.add_argument("output_directory", type=Path)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("prepared_input", type=Path)
    build_parser.add_argument("collar_directions", type=Path)
    build_parser.add_argument("cpp_verifier", type=Path)
    build_parser.add_argument("scan", type=Path)
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "prepare":
        prepare_inputs(arguments.root, arguments.output_directory)
        return
    if arguments.command == "build":
        certificate = build_certificate(
            arguments.root,
            arguments.prepared_input,
            arguments.collar_directions,
            arguments.cpp_verifier,
            arguments.scan,
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_summary(
        arguments.root,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
