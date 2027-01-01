from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.stationary_restricted_residual import (
    load_binary64_dyadics,
    radial_support,
)

type Mode = tuple[int, int, int]
type CoordinateComponent = Literal[0, 1, 2, 3]
type ArtifactRole = Literal[
    "rho32_parameters",
    "rho32_parser_support_source",
    "b170_normalization_certificate",
    "b175_python_source",
    "b175_proof",
    "b175_certificate",
    "b175_summary",
]
type EvidenceRole = Literal["python_source", "proof", "evidence_readme", "certificate"]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Field(min_length=1)]

RHO32_REPRESENTATIVES: Literal[68529] = 68_529
RHO32_REAL_COORDINATES: Literal[274116] = 274_116
COORDINATE_THRESHOLD = Fraction(1, 5)
ROOT_RADIUS = Fraction(3, 250_000_000_000)
ROOT_RADIUS_SQUARED = ROOT_RADIUS * ROOT_RADIUS
EXPECTED_Q32_SQUARED = Fraction(
    29_642_774_844_752_954_338_955_356_253_820_983_185_345_824_295_425_556_144_311_814_361_545_006_984_820_689,
    29_642_774_844_752_946_028_434_172_162_224_104_410_437_116_074_403_984_394_101_141_506_025_761_187_823_616,
)
EXPECTED_WITNESS_DATA: tuple[
    tuple[Mode, CoordinateComponent, int, int, int, int, Fraction, Fraction],
    tuple[Mode, CoordinateComponent, int, int, int, int, Fraction, Fraction],
] = (
    (
        (1, 0, 0),
        0,
        1,
        3_204,
        12_816,
        1_744,
        Fraction(-8_170_148_654_762_897, 18_014_398_509_481_984),
        Fraction(
            12_194_647_085_915_529_972_112_297_056_702_449_492_752_917_332_430_840_642_855_596_508_121_007_598_338_048,
            29_642_774_844_752_954_338_955_356_253_820_983_185_345_824_295_425_556_144_311_814_361_545_006_984_820_689,
        ),
    ),
    (
        (1, -1, 0),
        2,
        2,
        3_141,
        12_566,
        1_654,
        Fraction(-6_012_134_070_615_551, 36_028_797_018_963_968),
        Fraction(
            6_603_385_212_243_781_095_590_539_122_293_653_540_118_390_887_450_122_565_449_285_740_989_120_168_067_072,
            29_642_774_844_752_954_338_955_356_253_820_983_185_345_824_295_425_556_144_311_814_361_545_006_984_820_689,
        ),
    ),
)

EXPECTED_ARTIFACTS: tuple[tuple[ArtifactRole, str, str], ...] = (
    (
        "rho32_parameters",
        "research/runs/b166-radial-newton/b166_rho32_parameters.json",
        "78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56",
    ),
    (
        "rho32_parser_support_source",
        "src/ns_persistence/certification/stationary_restricted_residual.py",
        "9141e44a228c8ac8aaae3b3195813fda4d3925d958ba8962aa57ce0d2ca552bb",
    ),
    (
        "b170_normalization_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "b175_python_source",
        "src/ns_persistence/certification/stationary_shape_root.py",
        "db9c90de462679ae5303eab88db86f9253195eb00420ac7616f1f29eb019da30",
    ),
    (
        "b175_proof",
        "proofs/b175-exact-stationary-shape-root.md",
        "4f72c75c0669def53741ee7a3f2b1517962e1e667a2658c53e914ca988675953",
    ),
    (
        "b175_certificate",
        "research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json",
        "03ed25ef00ad8c0a8c6e9c9aca96808e1849cb4b2dc2026d259fb4735f69b1f7",
    ),
    (
        "b175_summary",
        "research/runs/b175-exact-stationary-shape-root/b175-summary.json",
        "a184e1334c87de67daad676e3006208ae9b7aff84b9ca5b3a0c09fa9f104e4f9",
    ),
)


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
    )


class DependencyProjectionModel(BaseModel):
    model_config = ConfigDict(
        extra="ignore",
        frozen=True,
        strict=True,
        revalidate_instances="always",
    )


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_canonical(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class ArtifactRecord(StrictCertificateModel):
    role: ArtifactRole
    path: ArtifactPath
    sha256: Sha256Digest


type ArtifactTuple = tuple[
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
]


class SourceLedger(StrictCertificateModel):
    artifacts: ArtifactTuple
    b175_sealed_commit: Literal["657983b"]
    rho32_schema: Literal["canonical_binary64_parameter_array"]
    parser_support_source_locked_before_replay: Literal[True]
    b170_normalization_reconstructed: Literal[True]
    b175_root_radius_reconstructed: Literal[True]
    dependencies_revalidated_from_frozen_bytes: Literal[True]

    @model_validator(mode="after")
    def artifacts_are_exact(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.artifacts)
        if observed != EXPECTED_ARTIFACTS:
            raise ValueError("the B177 dependency closure drifted")
        return self


class ProjectedNSELedger(StrictCertificateModel):
    torus: Literal["T3=(R/(2*pi*Z))^3"]
    fundamental_wave_number: Literal[1]
    field_class: Literal["nonzero_real_mean_zero_divergence_free_H2"]
    equation: Literal["u_t=N(u)-nu*Lambda*u"]
    nonlinearity: Literal["N(u)=P(u_cross_curl_u)"]
    laplacian: Literal["Lambda=-Delta"]
    pressure_handling: Literal["Leray_projection_removes_pressure_not_energy_dissipation"]
    forcing: Literal["none"]
    viscosity: Literal["nu>0"]
    interval: Literal["nondegenerate"]
    ansatz: Literal["u(t,x)=a(t)*w(x-q(t))"]
    amplitude: Literal["a_is_positive_C1"]
    translation: Literal["q_is_C1_R3_valued"]
    ansatz_derivative: Literal["u_t=a_prime*w-a*q_prime_dot_grad_w"]
    translated_homogeneity: Literal["N(a*tau_q*w)=a^2*tau_q*N(w)"]
    divided_ansatz_equation: Literal["a*N(w)-nu*Lambda*w=(a_prime/a)*w-q_prime_dot_grad_w"]
    kinetic_skew: Literal["L2_pair(w,N(w))=0"]
    translation_skew: Literal["L2_pair(w,q_prime_dot_grad_w)=0"]
    q_prime_may_vary: Literal[True]


class FixedShapeTheoremLedger(StrictCertificateModel):
    kinetic_ratio: Literal["lambda=||grad*w||_2^2/||w||_2^2"]
    poincare_sign: Literal["lambda>0_for_nonzero_mean_zero_w"]
    amplitude_identity: Literal["a_prime/a=-nu*lambda"]
    amplitude_solution: Literal["a(t)=a(t0)*exp(-nu*lambda*(t-t0))"]
    amplitude_is_nonconstant: Literal[True]
    comparison_uses_two_distinct_times: Literal[True]
    comparison_does_not_assume_constant_q_prime: Literal[True]
    euler_relative_equilibrium: Literal["N(w)=-b_dot_grad_w_for_some_b_in_R3"]
    residual_translation_identity: Literal["nu*(Lambda-lambda)*w=(q_prime-a*b)_dot_grad_w"]
    fourier_identity: Literal["nu*(|k|^2-lambda)*w_hat_k=i*((q_prime-a*b)_dot_k)*w_hat_k"]
    real_imaginary_split: Literal["w_hat_k!=0_implies_|k|^2=lambda_and_(q_prime-a*b)_dot_k=0"]
    conclusion: Literal["all_occupied_modes_lie_on_one_Laplacian_shell"]
    constant_positive_amplitude_impossible: Literal[True]
    pressure_or_leray_term_not_dropped_before_projection: Literal[True]


class NormalizationLedger(StrictCertificateModel):
    rho32_representatives: Literal[68529]
    rho32_real_coordinates: Literal[274116]
    rho32_support_sha256: Literal[
        "24bf90370017b5bd5c8a2821b79440d33822bd7927bde880c12f7cb1a6cda656"
    ]
    raw_norm_squared: ExactRational
    normalized_parameter: Literal["p_(k,j)=q_(k,j)/sqrt(Q32)"]
    x_coordinate: Literal["x_(k,j)=sqrt(2)*|k|^2*p_(k,j)"]
    x_coordinate_square: Literal["x_(k,j)^2=2*|k|^4*q_(k,j)^2/Q32"]
    hermitian_real_coordinate_factor: Literal[2]
    side_length: Literal["2*pi"]
    volume_cancels_from_normalized_X_coordinates: Literal[True]
    rho32_is_exact_rho16_embedding: Literal[True]
    rho32_outer_coordinates_are_zero: Literal[True]

    @model_validator(mode="after")
    def normalization_is_exact(self) -> Self:
        if self.raw_norm_squared.as_fraction() != EXPECTED_Q32_SQUARED:
            raise ValueError("the exact rho32 normalization drifted")
        return self


class ModeWitness(StrictCertificateModel):
    mode: Mode
    component: CoordinateComponent
    shell_squared: PositiveInteger
    rho32_representative_index: SignedInteger
    rho32_parameter_index: SignedInteger
    rho12_parameter_index: SignedInteger
    raw_dyadic_coordinate: ExactRational
    normalized_x_coordinate_squared: ExactRational
    threshold: ExactRational
    strict_margin: ExactRational
    coordinate_square_above_threshold: Literal[True]
    semantic_mode_lookup_used: Literal[True]
    rho12_index_rejected_for_rho32_lookup: Literal[True]


class RootRadiusLedger(StrictCertificateModel):
    x_distance_statement: Literal["||w-v32||_X<r0"]
    root_radius: ExactRational
    root_radius_squared: ExactRational
    threshold: ExactRational
    strict_margin_below_threshold: ExactRational
    root_radius_square_below_threshold: Literal[True]
    coordinate_functional_bound: Literal["abs(x_(k,j)(h))<=||h||_X"]

    @model_validator(mode="after")
    def radius_is_exact(self) -> Self:
        expected = (
            ROOT_RADIUS,
            ROOT_RADIUS_SQUARED,
            COORDINATE_THRESHOLD,
            COORDINATE_THRESHOLD - ROOT_RADIUS_SQUARED,
        )
        observed = (
            self.root_radius.as_fraction(),
            self.root_radius_squared.as_fraction(),
            self.threshold.as_fraction(),
            self.strict_margin_below_threshold.as_fraction(),
        )
        if observed != expected or ROOT_RADIUS_SQUARED >= COORDINATE_THRESHOLD:
            raise ValueError("the B175 root-radius separation drifted")
        return self


class ShellContradictionLedger(StrictCertificateModel):
    witnesses: tuple[ModeWitness, ModeWitness]
    root_radius: RootRadiusLedger
    witness_shells: tuple[Literal[1], Literal[2]]
    distinct_shells: Literal[True]
    each_center_coordinate_square_above_one_fifth: Literal[True]
    root_radius_square_below_one_fifth: Literal[True]
    both_actual_root_coordinates_nonzero: Literal[True]
    actual_root_has_two_occupied_shells: Literal[True]
    contradicts_fixed_shape_one_shell_necessity: Literal[True]
    fixed_shape_nse_trajectory_through_b175_root_excluded: Literal[True]

    @model_validator(mode="after")
    def witnesses_are_exact(self) -> Self:
        expected_witnesses = tuple(_mode_witness(row) for row in EXPECTED_WITNESS_DATA)
        if self.witnesses != expected_witnesses:
            raise ValueError("a B177 semantic mode witness drifted")
        if self.witnesses[0].shell_squared == self.witnesses[1].shell_squared:
            raise ValueError("the B177 witnesses must lie on distinct shells")
        return self


class TruthBoundary(StrictCertificateModel):
    b175_exact_stationary_shape_root_used: Literal[True]
    amplitude_translation_fixed_shape_nse_trajectory_excluded: Literal[True]
    one_shell_necessity_certified: Literal[True]
    euler_relative_equilibrium_necessity_certified: Literal[True]
    unforced_viscous_side_2pi_projected_nse_only: Literal[True]
    nu_zero_case_excluded: Literal[False]
    forced_nse_case_excluded: Literal[False]
    zero_field_case_excluded: Literal[False]
    nonzero_constant_mean_case_excluded: Literal[False]
    general_nse_trajectories_excluded: Literal[False]
    navier_stokes_stationary_solution_constructed: Literal[False]
    blowup_proved: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_B175_FIXED_SHAPE_NSE_NO_GO_ONLY"]


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    projected_nse: ProjectedNSELedger
    fixed_shape_theorem: FixedShapeTheoremLedger
    normalization: NormalizationLedger
    contradiction: ShellContradictionLedger
    truth: TruthBoundary


class B177FixedShapeNSENoGoCertificate(StrictCertificateModel):
    schema_version: Literal["b177-fixed-shape-nse-no-go-v1"]
    source: SourceLedger
    projected_nse: ProjectedNSELedger
    fixed_shape_theorem: FixedShapeTheoremLedger
    normalization: NormalizationLedger
    contradiction: ShellContradictionLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            projected_nse=self.projected_nse,
            fixed_shape_theorem=self.fixed_shape_theorem,
            normalization=self.normalization,
            contradiction=self.contradiction,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B177 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B177EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b177-fixed-shape-nse-no-go-summary-v1"]
    scope: Literal["amplitude_translation_fixed_shape_nse_no_go_through_b175_root_only"]
    artifacts: tuple[EvidenceArtifact, EvidenceArtifact, EvidenceArtifact, EvidenceArtifact]
    mathematical_sha256: Sha256Digest
    witness_modes: Literal["(1,0,0):component0;(1,-1,0):component2"]
    witness_shells: Literal["1,2"]
    coordinate_square_target: Literal["1/5"]
    root_radius: Literal["3/250000000000"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def evidence_roles_are_exact(self) -> Self:
        expected = (
            (
                "python_source",
                "src/ns_persistence/certification/stationary_shape_nse_no_go.py",
            ),
            ("proof", "proofs/b177-fixed-shape-nse-no-go.md"),
            (
                "evidence_readme",
                "research/runs/b177-fixed-shape-nse-no-go/README.md",
            ),
            (
                "certificate",
                "research/runs/b177-fixed-shape-nse-no-go/b177-fixed-shape-nse-no-go.json",
            ),
        )
        if tuple((row.role, row.path) for row in self.artifacts) != expected:
            raise ValueError("the B177 evidence artifact set drifted")
        return self


class B177DependencyPaths(StrictCertificateModel):
    rho32_parameters: Path
    rho32_parser_support_source: Path
    b170_normalization_certificate: Path
    b175_python_source: Path
    b175_proof: Path
    b175_certificate: Path
    b175_summary: Path


class _B170Source(DependencyProjectionModel):
    rho32_path: Literal["research/runs/b166-radial-newton/b166_rho32_parameters.json"]
    rho32_sha256: Literal["78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56"]
    rho32_support_sha256: Literal[
        "24bf90370017b5bd5c8a2821b79440d33822bd7927bde880c12f7cb1a6cda656"
    ]
    rho32_representatives: Literal[68529]
    rho32_is_exact_rho16_embedding: Literal[True]
    rho32_outer_coordinates_are_zero: Literal[True]
    exact_algebraic_normalization_for_both_centers: Literal[True]


class _B170Quadratic(DependencyProjectionModel):
    q32_squared: ExactRational


class _B170Certificate(DependencyProjectionModel):
    schema_version: Literal["b170-canonical-center-bridge-v1"]
    source: _B170Source
    quadratic: _B170Quadratic


class _B175Radii(DependencyProjectionModel):
    root_upper: ExactRational
    fixed_slice_root_exists: Literal[True]
    fixed_slice_root_unique_in_ball: Literal[True]


class _B175Truth(DependencyProjectionModel):
    exact_stationary_shape_exists: Literal[True]
    full_stationary_shape_equation_certified: Literal[True]
    navier_stokes_stationary_solution_certified: Literal[False]
    navier_stokes_trajectory_theorem_proved: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["ONE_EXACT_FULL_STATIONARY_SHAPE_ROOT"]


class _B175Certificate(DependencyProjectionModel):
    schema_version: Literal["b175-exact-stationary-shape-root-v1"]
    radii: _B175Radii
    truth: _B175Truth
    mathematical_sha256: Literal["43fb042749017f833315b72e89af28150ba2bb8916047263378108d429a934c7"]


class _B175SummaryTruth(DependencyProjectionModel):
    exact_stationary_shape_exists: Literal[True]
    full_stationary_shape_equation_certified: Literal[True]
    navier_stokes_trajectory_theorem_proved: Literal[False]
    clay_problem_solved: Literal[False]


class _B175Summary(DependencyProjectionModel):
    schema_version: Literal["b175-exact-stationary-shape-root-summary-v1"]
    mathematical_sha256: Literal["43fb042749017f833315b72e89af28150ba2bb8916047263378108d429a934c7"]
    root_radius: Literal["3/250000000000"]
    truth_boundary: _B175SummaryTruth


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_dependency_paths() -> B177DependencyPaths:
    return B177DependencyPaths(
        rho32_parameters=Path(EXPECTED_ARTIFACTS[0][1]),
        rho32_parser_support_source=Path(EXPECTED_ARTIFACTS[1][1]),
        b170_normalization_certificate=Path(EXPECTED_ARTIFACTS[2][1]),
        b175_python_source=Path(EXPECTED_ARTIFACTS[3][1]),
        b175_proof=Path(EXPECTED_ARTIFACTS[4][1]),
        b175_certificate=Path(EXPECTED_ARTIFACTS[5][1]),
        b175_summary=Path(EXPECTED_ARTIFACTS[6][1]),
    )


def normalized_x_coordinate_square(
    raw_coordinate: Fraction,
    raw_norm_squared: Fraction,
    shell_squared: PositiveInteger,
) -> Fraction:
    if raw_norm_squared <= 0:
        raise ValueError("the raw parameter norm must be positive")
    if shell_squared <= 0:
        raise ValueError("the Fourier shell must be positive")
    return Fraction(2 * shell_squared * shell_squared, 1) * raw_coordinate**2 / raw_norm_squared


def _mode_witness(
    row: tuple[Mode, CoordinateComponent, int, int, int, int, Fraction, Fraction],
) -> ModeWitness:
    mode, component, shell, rho32_rep, rho32_index, rho12_index, coordinate, square = row
    return ModeWitness(
        mode=mode,
        component=component,
        shell_squared=shell,
        rho32_representative_index=rho32_rep,
        rho32_parameter_index=rho32_index,
        rho12_parameter_index=rho12_index,
        raw_dyadic_coordinate=ExactRational.from_fraction(coordinate),
        normalized_x_coordinate_squared=ExactRational.from_fraction(square),
        threshold=ExactRational.from_fraction(COORDINATE_THRESHOLD),
        strict_margin=ExactRational.from_fraction(square - COORDINATE_THRESHOLD),
        coordinate_square_above_threshold=True,
        semantic_mode_lookup_used=True,
        rho12_index_rejected_for_rho32_lookup=True,
    )


def _artifact_records(paths: B177DependencyPaths) -> ArtifactTuple:
    ordered_paths = (
        paths.rho32_parameters,
        paths.rho32_parser_support_source,
        paths.b170_normalization_certificate,
        paths.b175_python_source,
        paths.b175_proof,
        paths.b175_certificate,
        paths.b175_summary,
    )
    records = tuple(
        ArtifactRecord(role=role, path=path.as_posix(), sha256=sha256(path))
        for (role, _, _), path in zip(EXPECTED_ARTIFACTS, ordered_paths, strict=True)
    )
    return (
        records[0],
        records[1],
        records[2],
        records[3],
        records[4],
        records[5],
        records[6],
    )


def _projected_nse_ledger() -> ProjectedNSELedger:
    return ProjectedNSELedger(
        torus="T3=(R/(2*pi*Z))^3",
        fundamental_wave_number=1,
        field_class="nonzero_real_mean_zero_divergence_free_H2",
        equation="u_t=N(u)-nu*Lambda*u",
        nonlinearity="N(u)=P(u_cross_curl_u)",
        laplacian="Lambda=-Delta",
        pressure_handling="Leray_projection_removes_pressure_not_energy_dissipation",
        forcing="none",
        viscosity="nu>0",
        interval="nondegenerate",
        ansatz="u(t,x)=a(t)*w(x-q(t))",
        amplitude="a_is_positive_C1",
        translation="q_is_C1_R3_valued",
        ansatz_derivative="u_t=a_prime*w-a*q_prime_dot_grad_w",
        translated_homogeneity="N(a*tau_q*w)=a^2*tau_q*N(w)",
        divided_ansatz_equation=("a*N(w)-nu*Lambda*w=(a_prime/a)*w-q_prime_dot_grad_w"),
        kinetic_skew="L2_pair(w,N(w))=0",
        translation_skew="L2_pair(w,q_prime_dot_grad_w)=0",
        q_prime_may_vary=True,
    )


def _fixed_shape_theorem_ledger() -> FixedShapeTheoremLedger:
    return FixedShapeTheoremLedger(
        kinetic_ratio="lambda=||grad*w||_2^2/||w||_2^2",
        poincare_sign="lambda>0_for_nonzero_mean_zero_w",
        amplitude_identity="a_prime/a=-nu*lambda",
        amplitude_solution="a(t)=a(t0)*exp(-nu*lambda*(t-t0))",
        amplitude_is_nonconstant=True,
        comparison_uses_two_distinct_times=True,
        comparison_does_not_assume_constant_q_prime=True,
        euler_relative_equilibrium="N(w)=-b_dot_grad_w_for_some_b_in_R3",
        residual_translation_identity=("nu*(Lambda-lambda)*w=(q_prime-a*b)_dot_grad_w"),
        fourier_identity=("nu*(|k|^2-lambda)*w_hat_k=i*((q_prime-a*b)_dot_k)*w_hat_k"),
        real_imaginary_split=("w_hat_k!=0_implies_|k|^2=lambda_and_(q_prime-a*b)_dot_k=0"),
        conclusion="all_occupied_modes_lie_on_one_Laplacian_shell",
        constant_positive_amplitude_impossible=True,
        pressure_or_leray_term_not_dropped_before_projection=True,
    )


def _root_radius_ledger() -> RootRadiusLedger:
    return RootRadiusLedger(
        x_distance_statement="||w-v32||_X<r0",
        root_radius=ExactRational.from_fraction(ROOT_RADIUS),
        root_radius_squared=ExactRational.from_fraction(ROOT_RADIUS_SQUARED),
        threshold=ExactRational.from_fraction(COORDINATE_THRESHOLD),
        strict_margin_below_threshold=ExactRational.from_fraction(
            COORDINATE_THRESHOLD - ROOT_RADIUS_SQUARED
        ),
        root_radius_square_below_threshold=True,
        coordinate_functional_bound="abs(x_(k,j)(h))<=||h||_X",
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        b175_exact_stationary_shape_root_used=True,
        amplitude_translation_fixed_shape_nse_trajectory_excluded=True,
        one_shell_necessity_certified=True,
        euler_relative_equilibrium_necessity_certified=True,
        unforced_viscous_side_2pi_projected_nse_only=True,
        nu_zero_case_excluded=False,
        forced_nse_case_excluded=False,
        zero_field_case_excluded=False,
        nonzero_constant_mean_case_excluded=False,
        general_nse_trajectories_excluded=False,
        navier_stokes_stationary_solution_constructed=False,
        blowup_proved=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="EXACT_B175_FIXED_SHAPE_NSE_NO_GO_ONLY",
    )


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_b177_fixed_shape_nse_no_go(
    dependencies: B177DependencyPaths,
) -> B177FixedShapeNSENoGoCertificate:
    artifacts = _artifact_records(dependencies)
    source = SourceLedger(
        artifacts=artifacts,
        b175_sealed_commit="657983b",
        rho32_schema="canonical_binary64_parameter_array",
        parser_support_source_locked_before_replay=True,
        b170_normalization_reconstructed=True,
        b175_root_radius_reconstructed=True,
        dependencies_revalidated_from_frozen_bytes=True,
    )

    b170 = _B170Certificate.model_validate_json(
        dependencies.b170_normalization_certificate.read_text(),
        strict=True,
    )
    b175 = _B175Certificate.model_validate_json(
        dependencies.b175_certificate.read_text(),
        strict=True,
    )
    b175_summary = _B175Summary.model_validate_json(
        dependencies.b175_summary.read_text(),
        strict=True,
    )
    values = load_binary64_dyadics(dependencies.rho32_parameters)
    support32 = radial_support(32)
    support12 = radial_support(12)
    if len(support32) != RHO32_REPRESENTATIVES or len(values) != RHO32_REAL_COORDINATES:
        raise ValueError("the rho32 parameter census drifted")
    raw_norm_squared = sum((value * value for value in values), start=Fraction(0))
    if raw_norm_squared != EXPECTED_Q32_SQUARED:
        raise ValueError("the exact rho32 raw norm drifted")
    if b170.quadratic.q32_squared.as_fraction() != raw_norm_squared:
        raise ValueError("B170 does not match the reconstructed rho32 normalization")
    if b175.radii.root_upper.as_fraction() != ROOT_RADIUS:
        raise ValueError("B175 does not match the reconstructed root radius")
    if b175.mathematical_sha256 != b175_summary.mathematical_sha256:
        raise ValueError("the B175 certificate and summary mathematical hashes disagree")

    witnesses: list[ModeWitness] = []
    for expected in EXPECTED_WITNESS_DATA:
        mode, component, shell, rho32_rep, rho32_index, rho12_index, coordinate, square = expected
        observed_rho32_rep = support32.index(mode)
        observed_rho12_rep = support12.index(mode)
        if observed_rho32_rep != rho32_rep or 4 * observed_rho32_rep + component != rho32_index:
            raise ValueError("a semantic rho32 witness index drifted")
        if 4 * observed_rho12_rep + component != rho12_index or rho12_index == rho32_index:
            raise ValueError("the rho12/rho32 witness index distinction drifted")
        observed_coordinate = values[rho32_index]
        observed_square = normalized_x_coordinate_square(
            observed_coordinate,
            raw_norm_squared,
            shell,
        )
        if observed_coordinate != coordinate or observed_square != square:
            raise ValueError("a B177 exact witness coordinate drifted")
        if observed_square <= COORDINATE_THRESHOLD:
            raise ValueError("a B177 center witness missed the coordinate threshold")
        witnesses.append(_mode_witness(expected))

    normalization = NormalizationLedger(
        rho32_representatives=RHO32_REPRESENTATIVES,
        rho32_real_coordinates=RHO32_REAL_COORDINATES,
        rho32_support_sha256=b170.source.rho32_support_sha256,
        raw_norm_squared=ExactRational.from_fraction(raw_norm_squared),
        normalized_parameter="p_(k,j)=q_(k,j)/sqrt(Q32)",
        x_coordinate="x_(k,j)=sqrt(2)*|k|^2*p_(k,j)",
        x_coordinate_square="x_(k,j)^2=2*|k|^4*q_(k,j)^2/Q32",
        hermitian_real_coordinate_factor=2,
        side_length="2*pi",
        volume_cancels_from_normalized_X_coordinates=True,
        rho32_is_exact_rho16_embedding=b170.source.rho32_is_exact_rho16_embedding,
        rho32_outer_coordinates_are_zero=b170.source.rho32_outer_coordinates_are_zero,
    )
    contradiction = ShellContradictionLedger(
        witnesses=(witnesses[0], witnesses[1]),
        root_radius=_root_radius_ledger(),
        witness_shells=(1, 2),
        distinct_shells=True,
        each_center_coordinate_square_above_one_fifth=True,
        root_radius_square_below_one_fifth=True,
        both_actual_root_coordinates_nonzero=True,
        actual_root_has_two_occupied_shells=True,
        contradicts_fixed_shape_one_shell_necessity=True,
        fixed_shape_nse_trajectory_through_b175_root_excluded=True,
    )
    payload = MathematicalPayload(
        source=source,
        projected_nse=_projected_nse_ledger(),
        fixed_shape_theorem=_fixed_shape_theorem_ledger(),
        normalization=normalization,
        contradiction=contradiction,
        truth=_truth_boundary(),
    )
    return B177FixedShapeNSENoGoCertificate(
        schema_version="b177-fixed-shape-nse-no-go-v1",
        source=payload.source,
        projected_nse=payload.projected_nse,
        fixed_shape_theorem=payload.fixed_shape_theorem,
        normalization=payload.normalization,
        contradiction=payload.contradiction,
        truth=payload.truth,
        mathematical_sha256=_mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b177_summary(
    root: Path,
    proof_path: Path,
    evidence_readme_path: Path,
    certificate_path: Path,
) -> B177EvidenceSummary:
    certificate = B177FixedShapeNSENoGoCertificate.model_validate_json(
        certificate_path.read_text(),
        strict=True,
    )
    module_path = Path(__file__).resolve()
    artifacts = (
        EvidenceArtifact(
            role="python_source",
            path=_relative(module_path, root),
            sha256=sha256(module_path),
        ),
        EvidenceArtifact(
            role="proof",
            path=_relative(proof_path, root),
            sha256=sha256(proof_path),
        ),
        EvidenceArtifact(
            role="evidence_readme",
            path=_relative(evidence_readme_path, root),
            sha256=sha256(evidence_readme_path),
        ),
        EvidenceArtifact(
            role="certificate",
            path=_relative(certificate_path, root),
            sha256=sha256(certificate_path),
        ),
    )
    return B177EvidenceSummary(
        schema_version="b177-fixed-shape-nse-no-go-summary-v1",
        scope="amplitude_translation_fixed_shape_nse_no_go_through_b175_root_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        witness_modes="(1,0,0):component0;(1,-1,0):component2",
        witness_shells="1,2",
        coordinate_square_target="1/5",
        root_radius="3/250000000000",
        truth_boundary=certificate.truth,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b177_fixed_shape_nse_no_go(canonical_dependency_paths())
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b177_summary(
        arguments.root,
        arguments.proof,
        arguments.evidence_readme,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
