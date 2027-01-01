from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.stationary_center_bridge import (
    B170CanonicalCenterBridgeCertificate,
)
from ns_persistence.certification.stationary_restricted_residual import (
    load_binary64_dyadics,
    radial_support,
)
from ns_persistence.certification.stationary_shape_root import (
    B175StationaryShapeRootCertificate,
)

type Mode = tuple[int, int, int]
type RationalInterval = tuple[Fraction, Fraction]
type IntervalRow = tuple[RationalIntervalEvidence, ...]
type IntervalMatrix = tuple[IntervalRow, ...]
type DependencyRole = Literal[
    "rho32_parameters",
    "rho32_parser_support_source",
    "b170_normalization_source",
    "b170_normalization_certificate",
    "b170_normalization_summary",
    "b175_python_source",
    "b175_proof",
    "b175_certificate",
    "b175_summary",
    "direct_verifier_source",
    "direct_verifier_result",
]
type EvidenceRole = Literal[
    "python_source",
    "proof",
    "evidence_readme",
    "direct_verifier_source",
    "direct_verifier_result",
    "certificate",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
Sha256Digest = Annotated[
    str,
    Strict(),
    Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$"),
]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B175_COMMIT: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"] = (
    "657983bcaf029b6f60d7ec0c91be2832775b5388"
)
ROOT_RADIUS = Fraction(3, 250_000_000_000)
GRAM_SHIFT = Fraction(1, 625)
CENTRAL_SIGMA_LOWER = Fraction(1, 25)
TRANSVERSALITY_TARGET = Fraction(1, 26)
FULL_MATRIX_DRIFT_MULTIPLIER = Fraction(27)
A4_LATTICE_BOUND = Fraction(2023, 72)
A4_INTEGER_TARGET = Fraction(49)
A4_SQRT_BOUND = Fraction(27, 5)
CENTER_X_NORM_BOUND = Fraction(183, 100)
NONLINEAR_DRIFT_MULTIPLIER = Fraction(20)
LINEAR_BLOCK_DRIFT_MULTIPLIER = Fraction(2)
COMBINED_DRIFT_MULTIPLIER = Fraction(22)
EXPECTED_Q32_SQUARED = Fraction(
    29_642_774_844_752_954_338_955_356_253_820_983_185_345_824_295_425_556_144_311_814_361_545_006_984_820_689,
    29_642_774_844_752_946_028_434_172_162_224_104_410_437_116_074_403_984_394_101_141_506_025_761_187_823_616,
)
EXPECTED_CENTER_X_NORM_SQUARED = Fraction(
    98_797_360_539_877_691_172_078_308_192_562_724_255_096_301_975_232_625_553_554_978_108_865_443_467_947_144,
    29_642_774_844_752_954_338_955_356_253_820_983_185_345_824_295_425_556_144_311_814_361_545_006_984_820_689,
)
EXPECTED_RHO32_DYADIC_SHA256: Literal[
    "9cf25e9bb30138e786e75ea0ec582dd554520218fd3e450389cf57aa64ca7900"
] = "9cf25e9bb30138e786e75ea0ec582dd554520218fd3e450389cf57aa64ca7900"
EXPECTED_SOURCE_SUPPORT_SHA256: Literal[
    "c042ca29368ec61bd0e10a12f3c29f880baeda64c6c35f69a15fc6aaa75c00a1"
] = "c042ca29368ec61bd0e10a12f3c29f880baeda64c6c35f69a15fc6aaa75c00a1"
EXPECTED_SEMANTIC_ROWS: tuple[tuple[Mode, int, str, str, int, int, int, int], ...] = (
    ((0, 0, 1), 0, "b1", "Re", 0, 0, 1, 16_276),
    ((0, 1, 0), 2, "b2", "Re", 62, 250, 1, 16_276),
    ((1, 0, 0), 1, "b1", "Im", 3_204, 12_817, 1, 16_276),
    ((1, 0, 0), 0, "b1", "Re", 3_204, 12_816, 1, 16_276),
    ((0, 1, -1), 3, "b2", "Im", 61, 247, 2, 15_946),
    ((2, 0, 1), 2, "b2", "Re", 6_406, 25_626, 5, 15_288),
)
EXPECTED_MATRIX_COLUMNS = (
    "Nhat(vtilde_hat)",
    "vtilde_hat",
    "i*k1*vtilde_hat",
    "i*k2*vtilde_hat",
    "i*k3*vtilde_hat",
    "|k|^2*vtilde_hat",
)
EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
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
        "b170_normalization_source",
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "b170_normalization_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "b170_normalization_summary",
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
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
    (
        "direct_verifier_source",
        "research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.py",
        "f763c6f367ff2065d7d2be388f698740de5a53ca3fd65ef49dac1bec94835aad",
    ),
    (
        "direct_verifier_result",
        "research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.json",
        "1e1208737a5962b28ebc39a478f8c29b6ad437f0d7b675e39866092498656827",
    ),
)
PROMOTED_ARTIFACT_PATHS = (
    "src/ns_persistence/certification/stationary_shape_nse_transversality.py",
    "proofs/b178-instantaneous-nse-transversality.md",
    "research/runs/b178-instantaneous-nse-transversality/README.md",
    "research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.py",
    "research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.json",
    "research/runs/b178-instantaneous-nse-transversality/b178-instantaneous-nse-transversality.json",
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


class RationalIntervalEvidence(StrictCertificateModel):
    lower: ExactRational
    upper: ExactRational

    @model_validator(mode="after")
    def is_ordered(self) -> Self:
        if self.lower.as_fraction() > self.upper.as_fraction():
            raise ValueError("the rational interval is reversed")
        return self

    @classmethod
    def from_interval(cls, value: RationalInterval) -> RationalIntervalEvidence:
        return cls(
            lower=ExactRational.from_fraction(value[0]),
            upper=ExactRational.from_fraction(value[1]),
        )

    def as_interval(self) -> RationalInterval:
        return self.lower.as_fraction(), self.upper.as_fraction()


class DependencyArtifact(StrictCertificateModel):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class DirectRow(StrictCertificateModel):
    mode: Mode
    component: Literal[0, 1, 2, 3]
    basis: Literal["b1", "b2"]
    phase: Literal["Re", "Im"]
    rho32_representative_index: NonnegativeInteger
    rho32_parameter_index: NonnegativeInteger
    shell_squared: PositiveInteger
    ordered_signed_pair_count: PositiveInteger
    entries: IntervalRow

    @model_validator(mode="after")
    def has_six_entries(self) -> Self:
        if len(self.entries) != 6:
            raise ValueError("a direct matrix row must have six entries")
        return self


class DirectPrecision(StrictCertificateModel):
    precision_bits: Literal[128, 160, 192]
    rows: tuple[DirectRow, ...]
    gram_shift: IntervalMatrix
    ldl_lower: IntervalMatrix
    ldl_pivots: tuple[RationalIntervalEvidence, ...]
    every_shifted_ldl_pivot_positive: Literal[True]

    @model_validator(mode="after")
    def exact_census_holds(self) -> Self:
        if len(self.rows) != 6 or len(self.ldl_pivots) != 6:
            raise ValueError("the direct precision census drifted")
        for matrix in (self.gram_shift, self.ldl_lower):
            if len(matrix) != 6 or any(len(row) != 6 for row in matrix):
                raise ValueError("a direct six-by-six matrix census drifted")
        return self


class DirectVerifierResult(StrictCertificateModel):
    schema_version: Literal["b178-direct-transversality-v1"]
    method: Literal["direct_selected_signed_convolution_exact_dyadic_intervals"]
    deterministic_static_precision_workers: Literal[3]
    driver_sha256: Literal["f763c6f367ff2065d7d2be388f698740de5a53ca3fd65ef49dac1bec94835aad"]
    rho32_sha256: Literal["78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56"]
    rho32_dyadic_sha256: Literal["9cf25e9bb30138e786e75ea0ec582dd554520218fd3e450389cf57aa64ca7900"]
    source_support_sha256: Literal[
        "c042ca29368ec61bd0e10a12f3c29f880baeda64c6c35f69a15fc6aaa75c00a1"
    ]
    source_representatives: Literal[8535]
    source_signed_modes: Literal[17070]
    container_representatives: Literal[68529]
    container_real_coordinates: Literal[274116]
    strict_source_support: Literal["|k|<16"]
    raw_q_squared: ExactRational
    normalized_x_norm_squared: ExactRational
    normalization: Literal["vtilde_hat=sqrt(V)*v32_hat=c/sqrt(Q32)"]
    matrix_columns: tuple[str, ...]
    row_functional: Literal["ell=sqrt(2)*Re_or_Im(selected_transverse_coefficient)"]
    component_convention: Literal["0=b1_Re;1=b1_Im;2=b2_Re;3=b2_Im"]
    nonlinearity: Literal["N(u)=P(u_cross_curl(u))"]
    direct_pair_formula: Literal["c_p_cross_(i*l_cross_c_l)=i*(l*(c_p_dot_c_l)-c_l*(c_p_dot_l))"]
    outer_leray_removed_only_after_transverse_pairing: Literal[True]
    hermitian_negative_mode: Literal["c_-k=conjugate(c_k)"]
    hermitian_row_factor: Literal["sqrt(2)"]
    extra_hermitian_factor_applied: Literal[False]
    derivative_formula: Literal["partial_j_hat=i*k_j*c_k"]
    laplacian_formula: Literal["Lambda_hat=|k|^2*c_k"]
    gram_shift: Literal["M^T*M-(1/625)*I6"]
    precisions: tuple[DirectPrecision, ...]
    p160_matrix_nested_in_p128: Literal[True]
    p192_matrix_nested_in_p160: Literal[True]
    final_shifted_gram_positive_definite: Literal[True]
    final_sigma_min_strict_lower: Literal["1/25"]

    @model_validator(mode="after")
    def direct_replay_is_exact(self) -> Self:
        if self.raw_q_squared.as_fraction() != EXPECTED_Q32_SQUARED:
            raise ValueError("the direct rho32 norm drifted")
        if self.normalized_x_norm_squared.as_fraction() != EXPECTED_CENTER_X_NORM_SQUARED:
            raise ValueError("the direct rho32 X norm drifted")
        if self.matrix_columns != EXPECTED_MATRIX_COLUMNS:
            raise ValueError("the direct matrix-column order drifted")
        if tuple(row.precision_bits for row in self.precisions) != (128, 160, 192):
            raise ValueError("the direct precision ladder drifted")
        matrices: list[tuple[tuple[RationalInterval, ...], ...]] = []
        for precision in self.precisions:
            observed_rows = tuple(
                (
                    row.mode,
                    row.component,
                    row.basis,
                    row.phase,
                    row.rho32_representative_index,
                    row.rho32_parameter_index,
                    row.shell_squared,
                    row.ordered_signed_pair_count,
                )
                for row in precision.rows
            )
            if observed_rows != EXPECTED_SEMANTIC_ROWS:
                raise ValueError("a direct semantic row or pair census drifted")
            matrix = tuple(
                tuple(entry.as_interval() for entry in row.entries) for row in precision.rows
            )
            matrices.append(matrix)
            expected_gram = _gram_shift(matrix, precision.precision_bits)
            observed_gram = _evidence_matrix(precision.gram_shift)
            if observed_gram != expected_gram:
                raise ValueError("the directed shifted Gram reconstruction drifted")
            expected_lower, expected_pivots = _interval_ldl(expected_gram, precision.precision_bits)
            if _evidence_matrix(precision.ldl_lower) != expected_lower:
                raise ValueError("the directed LDL lower factor drifted")
            if tuple(row.as_interval() for row in precision.ldl_pivots) != expected_pivots:
                raise ValueError("the directed LDL pivots drifted")
            if min(pivot[0] for pivot in expected_pivots) <= 0:
                raise ValueError("a directed LDL pivot is not positive")
        if not _nested(matrices[1], matrices[0]) or not _nested(matrices[2], matrices[1]):
            raise ValueError("the directed precision matrices are not nested")
        return self


class SourceLedger(StrictCertificateModel):
    sealed_b175_commit: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"]
    dependencies: tuple[DependencyArtifact, ...]
    every_dependency_hash_revalidated: Literal[True]
    rho32_parser_and_support_replayed: Literal[True]
    b170_normalization_reparsed: Literal[True]
    b175_root_radius_and_truth_reparsed: Literal[True]
    direct_result_strictly_reparsed: Literal[True]

    @model_validator(mode="after")
    def dependency_closure_is_exact(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed != EXPECTED_DEPENDENCIES:
            raise ValueError("the B178 dependency closure drifted")
        return self


class FormulaLedger(StrictCertificateModel):
    torus: Literal["T3=(R/(2*pi*Z))^3"]
    x_space: Literal["X=real_mean_zero_divergence_free_dot_H2"]
    volume: Literal["V=(2*pi)^3"]
    sequence_l2_norm: Literal["||c||ell2_seq^2=sum_(k!=0)|c_k|^2"]
    sequence_x_norm: Literal["||c||X_seq^2=sum_(k!=0)|k|^4*|c_k|^2"]
    scaled_center: Literal["vtilde_hat=sqrt(V)*v32_hat=c/sqrt(Q32)"]
    scaled_root: Literal["wtilde_hat=sqrt(V)*w_hat"]
    parseval_identity: Literal["||sqrt(V)*field_hat||ell2_seq=||field||L2_physical"]
    radius_transfer_identity: Literal["||sqrt(V)*(w_hat-v32_hat)||X_seq=||w-v32||X_physical<r0"]
    nonlinearity: Literal["N(u)=P(u_cross_curl(u))"]
    selected_matrix: Literal["M_seq(c)=[Nhat(c),c,i*k1*c,i*k2*c,i*k3*c,|k|^2*c]"]
    selected_row: Literal["ell=sqrt(2)*Re_or_Im(transverse_coefficient)"]
    selected_rows_are_ell2_seq_orthonormal_coordinates: Literal[True]
    derivative_sign: Literal["partial_j_hat=i*k_j*c_k"]
    laplacian_weight: Literal["Lambda_hat=|k|^2*c_k"]
    cross_product_convention: Literal[
        "c_p_cross_(i*l_cross_c_l)=i*(l*(c_p_dot_c_l)-c_l*(c_p_dot_l))"
    ]
    leray_convention: Literal[
        "P_is_retained_in_N_and_removed_only_when_paired_with_a_transverse_output_row"
    ]
    hermitian_convention: Literal[
        "c_-k=conjugate(c_k)_and_real_coordinate_row_has_exact_sqrt(2)_factor"
    ]
    gram_target: Literal["M_seq(vtilde_hat)^T*M_seq(vtilde_hat)-(1/625)*I6_positive_definite"]


class GramLedger(StrictCertificateModel):
    final_precision_bits: Literal[192]
    semantic_rows: tuple[DirectRow, ...]
    matrix_columns: tuple[str, ...]
    shifted_gram: IntervalMatrix
    ldl_lower: IntervalMatrix
    ldl_pivots: tuple[RationalIntervalEvidence, ...]
    shift: ExactRational
    every_ldl_pivot_positive: Literal[True]
    positive_definite_shift_proved: Literal[True]
    determinant_substitute_used: Literal[False]
    incorrect_one_over_25_matrix_shift_used: Literal[False]
    selected_sigma_min_strict_lower: ExactRational

    @model_validator(mode="after")
    def gram_gate_is_exact(self) -> Self:
        if self.final_precision_bits != 192:
            raise ValueError("the B178 final precision drifted")
        if self.matrix_columns != EXPECTED_MATRIX_COLUMNS:
            raise ValueError("the B178 matrix columns drifted")
        if self.shift.as_fraction() != GRAM_SHIFT:
            raise ValueError("the B178 Gram shift is not 1/625")
        if self.selected_sigma_min_strict_lower.as_fraction() != CENTRAL_SIGMA_LOWER:
            raise ValueError("the B178 center singular-value bound drifted")
        matrix = tuple(
            tuple(entry.as_interval() for entry in row.entries) for row in self.semantic_rows
        )
        expected_gram = _gram_shift(matrix, self.final_precision_bits)
        if _evidence_matrix(self.shifted_gram) != expected_gram:
            raise ValueError("the B178 certificate Gram drifted")
        expected_lower, expected_pivots = _interval_ldl(expected_gram, self.final_precision_bits)
        if _evidence_matrix(self.ldl_lower) != expected_lower:
            raise ValueError("the B178 certificate LDL factor drifted")
        if tuple(row.as_interval() for row in self.ldl_pivots) != expected_pivots:
            raise ValueError("the B178 certificate LDL pivots drifted")
        if min(pivot[0] for pivot in expected_pivots) <= 0:
            raise ValueError("the B178 certificate has a nonpositive LDL pivot")
        return self


class DriftLedger(StrictCertificateModel):
    root_distance: ExactRational
    a4_definition: Literal["A4=sum_(k_in_Z3_nonzero)|k|^(-4)"]
    a4_shell_one_exact: ExactRational
    a4_tail_count: Literal["max_shell_n_has_24*n^2+2_lattice_points"]
    a4_tail_sums: Literal["sum_n>=2_n^-2<3/4_and_sum_n>=2_n^-4<5/48"]
    a4_upper: ExactRational
    a4_below_49: Literal[True]
    sqrt_a4_upper: ExactRational
    center_x_norm_squared: ExactRational
    center_x_norm_upper: ExactRational
    nonlinear_lipschitz_formula: Literal[
        "||Nhat(vtilde_hat+z)-Nhat(vtilde_hat)||ell2_seq<=sqrt(A4)*(2*||vtilde_hat||X_seq+||z||X_seq)*||z||X_seq"
    ]
    nonlinear_multiplier_upper: ExactRational
    nonlinear_drift_below_26r: Literal[True]
    linear_block_formula: Literal[
        "||(z,i*k*z,|k|^2*z)||seq_matrix_operator<=sqrt(3)*||z||X_seq<2*||z||X_seq"
    ]
    linear_multiplier_upper: ExactRational
    combined_multiplier_upper: ExactRational
    full_matrix_drift_target: ExactRational
    full_matrix_drift_below_27r: Literal[True]
    perturbed_sigma_lower: ExactRational
    target_sigma_lower: ExactRational
    strict_target_gap: ExactRational
    one_over_25_minus_27r_above_one_over_26: Literal[True]

    @model_validator(mode="after")
    def drift_chain_is_exact(self) -> Self:
        expected_nonlinear = A4_SQRT_BOUND * (2 * CENTER_X_NORM_BOUND + ROOT_RADIUS)
        expected_gap = CENTRAL_SIGMA_LOWER - FULL_MATRIX_DRIFT_MULTIPLIER * ROOT_RADIUS
        observed = (
            self.root_distance.as_fraction(),
            self.a4_shell_one_exact.as_fraction(),
            self.a4_upper.as_fraction(),
            self.sqrt_a4_upper.as_fraction(),
            self.center_x_norm_squared.as_fraction(),
            self.center_x_norm_upper.as_fraction(),
            self.nonlinear_multiplier_upper.as_fraction(),
            self.linear_multiplier_upper.as_fraction(),
            self.combined_multiplier_upper.as_fraction(),
            self.full_matrix_drift_target.as_fraction(),
            self.perturbed_sigma_lower.as_fraction(),
            self.target_sigma_lower.as_fraction(),
            self.strict_target_gap.as_fraction(),
        )
        expected = (
            ROOT_RADIUS,
            Fraction(89, 9),
            A4_LATTICE_BOUND,
            A4_SQRT_BOUND,
            EXPECTED_CENTER_X_NORM_SQUARED,
            CENTER_X_NORM_BOUND,
            expected_nonlinear,
            LINEAR_BLOCK_DRIFT_MULTIPLIER,
            COMBINED_DRIFT_MULTIPLIER,
            FULL_MATRIX_DRIFT_MULTIPLIER,
            expected_gap,
            TRANSVERSALITY_TARGET,
            expected_gap - TRANSVERSALITY_TARGET,
        )
        if observed != expected:
            raise ValueError("the B178 exact drift chain drifted")
        if not (
            A4_LATTICE_BOUND < 29 < A4_INTEGER_TARGET
            and A4_LATTICE_BOUND < A4_SQRT_BOUND**2
            and EXPECTED_CENTER_X_NORM_SQUARED < CENTER_X_NORM_BOUND**2
            and expected_nonlinear < NONLINEAR_DRIFT_MULTIPLIER < 26
            and LINEAR_BLOCK_DRIFT_MULTIPLIER**2 > 3
            and NONLINEAR_DRIFT_MULTIPLIER + LINEAR_BLOCK_DRIFT_MULTIPLIER
            == COMBINED_DRIFT_MULTIPLIER
            and COMBINED_DRIFT_MULTIPLIER < FULL_MATRIX_DRIFT_MULTIPLIER
            and expected_gap > TRANSVERSALITY_TARGET
        ):
            raise ValueError("the B178 transversality implication failed")
        return self


class TheoremLedger(StrictCertificateModel):
    viscosity: Literal["nu>0"]
    coefficients: Literal["a,alpha_in_R_and_c_in_R3"]
    residual: Literal["a*N(w)-nu*Lambda*w-alpha*w+c_dot_grad*w"]
    scaled_coefficient_vector: Literal["(a/sqrt(V),-alpha,c1,c2,c3,-nu)"]
    residual_sequence_identity: Literal[
        "M_seq(wtilde_hat)*(a/sqrt(V),-alpha,c1,c2,c3,-nu)=sqrt(V)*R_hat"
    ]
    final_parseval_conversion: Literal["||sqrt(V)*R_hat||ell2_seq=||R||L2_physical"]
    coefficient_norm_lower: Literal["||scaled_coefficient_vector||2>=nu"]
    selected_rows_contract_ell2_seq: Literal[True]
    theorem: Literal[
        "inf_(a,alpha_in_R,c_in_R3)||a*N(w)-nu*Lambda*w-alpha*w+c_dot_grad*w||L2>nu/26"
    ]
    instantaneous_nse_vector_field_not_amplitude_translation_tangent: Literal[True]


class TruthBoundary(StrictCertificateModel):
    b175_exact_stationary_shape_root_used: Literal[True]
    exact_instantaneous_nse_transversality_certified: Literal[True]
    amplitude_translation_tangency_excluded_at_b175_root: Literal[True]
    fixed_shape_trajectory_result_from_b177_reproved: Literal[False]
    short_time_nse_trajectory_control_proved: Literal[False]
    general_nse_trajectory_excluded: Literal[False]
    blowup_proved: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_INSTANTANEOUS_NSE_TRANSVERSALITY_ONLY"]


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    formula: FormulaLedger
    gram: GramLedger
    drift: DriftLedger
    theorem: TheoremLedger
    truth: TruthBoundary


class B178InstantaneousNSETransversalityCertificate(StrictCertificateModel):
    schema_version: Literal["b178-instantaneous-nse-transversality-v1"]
    source: SourceLedger
    formula: FormulaLedger
    gram: GramLedger
    drift: DriftLedger
    theorem: TheoremLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_is_exact(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            formula=self.formula,
            gram=self.gram,
            drift=self.drift,
            theorem=self.theorem,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B178 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B178EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b178-instantaneous-nse-transversality-summary-v1"]
    scope: Literal["instantaneous_nse_transversality_at_b175_root_only"]
    artifacts: tuple[EvidenceArtifact, ...]
    mathematical_sha256: Sha256Digest
    central_sigma_lower: Literal["1/25"]
    full_matrix_drift: Literal["<27r"]
    final_transversality_lower: Literal[">1/26"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def artifact_set_is_exact(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B178 artifact set drifted")
        return self


class B178DependencyPaths(StrictCertificateModel):
    root: Path
    direct_result: Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _point(value: Fraction | int) -> RationalInterval:
    rational = Fraction(value)
    return rational, rational


def _subtract(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return left[0] - right[1], left[1] - right[0]


def _multiply(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


def _divide(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    if right[0] <= 0:
        raise ValueError("directed division requires a positive denominator")
    return _multiply(left, (1 / right[1], 1 / right[0]))


def _fixed(value: RationalInterval, precision: int) -> RationalInterval:
    scale = 1 << precision
    lower = value[0].numerator * scale // value[0].denominator
    upper = -((-value[1].numerator * scale) // value[1].denominator)
    return Fraction(lower, scale), Fraction(upper, scale)


def _gram_shift(
    matrix: tuple[tuple[RationalInterval, ...], ...], precision: int
) -> tuple[tuple[RationalInterval, ...], ...]:
    rows: list[tuple[RationalInterval, ...]] = []
    for left in range(6):
        row: list[RationalInterval] = []
        for right in range(6):
            value = _point(0)
            for matrix_row in matrix:
                product = _multiply(matrix_row[left], matrix_row[right])
                value = value[0] + product[0], value[1] + product[1]
            if left == right:
                value = _subtract(value, _point(GRAM_SHIFT))
            row.append(_fixed(value, precision))
        rows.append(tuple(row))
    return tuple(rows)


def _interval_ldl(
    matrix: tuple[tuple[RationalInterval, ...], ...], precision: int
) -> tuple[tuple[tuple[RationalInterval, ...], ...], tuple[RationalInterval, ...]]:
    lower: list[list[RationalInterval]] = [[_point(0) for _ in range(6)] for _ in range(6)]
    diagonal: list[RationalInterval] = []
    for column in range(6):
        lower[column][column] = _point(1)
        pivot = matrix[column][column]
        for inner in range(column):
            correction = _multiply(
                _multiply(lower[column][inner], lower[column][inner]), diagonal[inner]
            )
            pivot = _fixed(_subtract(pivot, correction), precision)
        if pivot[0] <= 0:
            raise ValueError("a directed LDL pivot is not strictly positive")
        diagonal.append(pivot)
        for row in range(column + 1, 6):
            numerator = matrix[row][column]
            for inner in range(column):
                correction = _multiply(
                    _multiply(lower[row][inner], lower[column][inner]), diagonal[inner]
                )
                numerator = _fixed(_subtract(numerator, correction), precision)
            lower[row][column] = _fixed(_divide(numerator, pivot), precision)
    return tuple(tuple(row) for row in lower), tuple(diagonal)


def _evidence_matrix(matrix: IntervalMatrix) -> tuple[tuple[RationalInterval, ...], ...]:
    return tuple(tuple(value.as_interval() for value in row) for row in matrix)


def _nested(
    inner: tuple[tuple[RationalInterval, ...], ...],
    outer: tuple[tuple[RationalInterval, ...], ...],
) -> bool:
    return all(
        outer_value[0] <= inner_value[0] <= inner_value[1] <= outer_value[1]
        for inner_row, outer_row in zip(inner, outer, strict=True)
        for inner_value, outer_value in zip(inner_row, outer_row, strict=True)
    )


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def canonical_dependency_paths(root: Path) -> B178DependencyPaths:
    return B178DependencyPaths(
        root=root,
        direct_result=root / EXPECTED_DEPENDENCIES[-1][1],
    )


def _dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows: list[DependencyArtifact] = []
    for role, relative_path, expected_hash in EXPECTED_DEPENDENCIES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"required B178 dependency is missing: {relative_path}")
        observed_hash = sha256(path)
        if observed_hash != expected_hash:
            raise ValueError(f"required B178 dependency drifted: {relative_path}")
        rows.append(DependencyArtifact(role=role, path=relative_path, sha256=observed_hash))
    return tuple(rows)


def _reconstruct_center(root: Path) -> tuple[Fraction, Fraction]:
    source_path = root / EXPECTED_DEPENDENCIES[0][1]
    values = load_binary64_dyadics(source_path)
    support = radial_support(32)
    if len(values) != 274_116 or len(support) != 68_529:
        raise ValueError("the reconstructed rho32 census drifted")
    q_squared = sum((value * value for value in values), start=Fraction(0))
    x_squared = (
        sum(
            (
                2
                * sum(component * component for component in mode) ** 2
                * sum(value * value for value in values[4 * index : 4 * index + 4])
                for index, mode in enumerate(support)
            ),
            start=Fraction(0),
        )
        / q_squared
    )
    if q_squared != EXPECTED_Q32_SQUARED or x_squared != EXPECTED_CENTER_X_NORM_SQUARED:
        raise ValueError("the exact rho32 center reconstruction drifted")
    return q_squared, x_squared


def _formula_ledger() -> FormulaLedger:
    return FormulaLedger(
        torus="T3=(R/(2*pi*Z))^3",
        x_space="X=real_mean_zero_divergence_free_dot_H2",
        volume="V=(2*pi)^3",
        sequence_l2_norm="||c||ell2_seq^2=sum_(k!=0)|c_k|^2",
        sequence_x_norm="||c||X_seq^2=sum_(k!=0)|k|^4*|c_k|^2",
        scaled_center="vtilde_hat=sqrt(V)*v32_hat=c/sqrt(Q32)",
        scaled_root="wtilde_hat=sqrt(V)*w_hat",
        parseval_identity="||sqrt(V)*field_hat||ell2_seq=||field||L2_physical",
        radius_transfer_identity=("||sqrt(V)*(w_hat-v32_hat)||X_seq=||w-v32||X_physical<r0"),
        nonlinearity="N(u)=P(u_cross_curl(u))",
        selected_matrix="M_seq(c)=[Nhat(c),c,i*k1*c,i*k2*c,i*k3*c,|k|^2*c]",
        selected_row="ell=sqrt(2)*Re_or_Im(transverse_coefficient)",
        selected_rows_are_ell2_seq_orthonormal_coordinates=True,
        derivative_sign="partial_j_hat=i*k_j*c_k",
        laplacian_weight="Lambda_hat=|k|^2*c_k",
        cross_product_convention=("c_p_cross_(i*l_cross_c_l)=i*(l*(c_p_dot_c_l)-c_l*(c_p_dot_l))"),
        leray_convention=(
            "P_is_retained_in_N_and_removed_only_when_paired_with_a_transverse_output_row"
        ),
        hermitian_convention=(
            "c_-k=conjugate(c_k)_and_real_coordinate_row_has_exact_sqrt(2)_factor"
        ),
        gram_target=("M_seq(vtilde_hat)^T*M_seq(vtilde_hat)-(1/625)*I6_positive_definite"),
    )


def _drift_ledger() -> DriftLedger:
    nonlinear = A4_SQRT_BOUND * (2 * CENTER_X_NORM_BOUND + ROOT_RADIUS)
    perturbed = CENTRAL_SIGMA_LOWER - FULL_MATRIX_DRIFT_MULTIPLIER * ROOT_RADIUS
    return DriftLedger(
        root_distance=ExactRational.from_fraction(ROOT_RADIUS),
        a4_definition="A4=sum_(k_in_Z3_nonzero)|k|^(-4)",
        a4_shell_one_exact=ExactRational.from_fraction(Fraction(89, 9)),
        a4_tail_count="max_shell_n_has_24*n^2+2_lattice_points",
        a4_tail_sums="sum_n>=2_n^-2<3/4_and_sum_n>=2_n^-4<5/48",
        a4_upper=ExactRational.from_fraction(A4_LATTICE_BOUND),
        a4_below_49=True,
        sqrt_a4_upper=ExactRational.from_fraction(A4_SQRT_BOUND),
        center_x_norm_squared=ExactRational.from_fraction(EXPECTED_CENTER_X_NORM_SQUARED),
        center_x_norm_upper=ExactRational.from_fraction(CENTER_X_NORM_BOUND),
        nonlinear_lipschitz_formula=(
            "||Nhat(vtilde_hat+z)-Nhat(vtilde_hat)||ell2_seq"
            "<=sqrt(A4)*(2*||vtilde_hat||X_seq+||z||X_seq)*||z||X_seq"
        ),
        nonlinear_multiplier_upper=ExactRational.from_fraction(nonlinear),
        nonlinear_drift_below_26r=True,
        linear_block_formula=(
            "||(z,i*k*z,|k|^2*z)||seq_matrix_operator<=sqrt(3)*||z||X_seq<2*||z||X_seq"
        ),
        linear_multiplier_upper=ExactRational.from_fraction(LINEAR_BLOCK_DRIFT_MULTIPLIER),
        combined_multiplier_upper=ExactRational.from_fraction(COMBINED_DRIFT_MULTIPLIER),
        full_matrix_drift_target=ExactRational.from_fraction(FULL_MATRIX_DRIFT_MULTIPLIER),
        full_matrix_drift_below_27r=True,
        perturbed_sigma_lower=ExactRational.from_fraction(perturbed),
        target_sigma_lower=ExactRational.from_fraction(TRANSVERSALITY_TARGET),
        strict_target_gap=ExactRational.from_fraction(perturbed - TRANSVERSALITY_TARGET),
        one_over_25_minus_27r_above_one_over_26=True,
    )


def _theorem_ledger() -> TheoremLedger:
    return TheoremLedger(
        viscosity="nu>0",
        coefficients="a,alpha_in_R_and_c_in_R3",
        residual="a*N(w)-nu*Lambda*w-alpha*w+c_dot_grad*w",
        scaled_coefficient_vector="(a/sqrt(V),-alpha,c1,c2,c3,-nu)",
        residual_sequence_identity=(
            "M_seq(wtilde_hat)*(a/sqrt(V),-alpha,c1,c2,c3,-nu)=sqrt(V)*R_hat"
        ),
        final_parseval_conversion=("||sqrt(V)*R_hat||ell2_seq=||R||L2_physical"),
        coefficient_norm_lower="||scaled_coefficient_vector||2>=nu",
        selected_rows_contract_ell2_seq=True,
        theorem=("inf_(a,alpha_in_R,c_in_R3)||a*N(w)-nu*Lambda*w-alpha*w+c_dot_grad*w||L2>nu/26"),
        instantaneous_nse_vector_field_not_amplitude_translation_tangent=True,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        b175_exact_stationary_shape_root_used=True,
        exact_instantaneous_nse_transversality_certified=True,
        amplitude_translation_tangency_excluded_at_b175_root=True,
        fixed_shape_trajectory_result_from_b177_reproved=False,
        short_time_nse_trajectory_control_proved=False,
        general_nse_trajectory_excluded=False,
        blowup_proved=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="EXACT_INSTANTANEOUS_NSE_TRANSVERSALITY_ONLY",
    )


def certified_transversality_gap() -> Fraction:
    return CENTRAL_SIGMA_LOWER - FULL_MATRIX_DRIFT_MULTIPLIER * ROOT_RADIUS


def build_b178_instantaneous_nse_transversality(
    paths: B178DependencyPaths,
) -> B178InstantaneousNSETransversalityCertificate:
    dependencies = _dependency_artifacts(paths.root)
    direct = DirectVerifierResult.model_validate_json(paths.direct_result.read_text(), strict=True)
    b170 = B170CanonicalCenterBridgeCertificate.model_validate_json(
        (paths.root / EXPECTED_DEPENDENCIES[3][1]).read_text(), strict=True
    )
    b175 = B175StationaryShapeRootCertificate.model_validate_json(
        (paths.root / EXPECTED_DEPENDENCIES[7][1]).read_text(), strict=True
    )
    q_squared, x_squared = _reconstruct_center(paths.root)
    if b170.quadratic.q32_squared.as_fraction() != q_squared:
        raise ValueError("B170 normalization disagrees with the exact rho32 replay")
    if b175.radii.root_upper.as_fraction() != ROOT_RADIUS:
        raise ValueError("B175 root radius disagrees with the B178 perturbation radius")
    if not (
        b175.truth.exact_stationary_shape_exists
        and b175.truth.full_stationary_shape_equation_certified
        and not b175.truth.navier_stokes_trajectory_theorem_proved
    ):
        raise ValueError("the sealed B175 truth boundary drifted")
    if direct.raw_q_squared.as_fraction() != q_squared:
        raise ValueError("the direct verifier rho32 norm disagrees with reconstruction")
    if direct.normalized_x_norm_squared.as_fraction() != x_squared:
        raise ValueError("the direct verifier X norm disagrees with reconstruction")
    final = direct.precisions[-1]
    source = SourceLedger(
        sealed_b175_commit=SEALED_B175_COMMIT,
        dependencies=dependencies,
        every_dependency_hash_revalidated=True,
        rho32_parser_and_support_replayed=True,
        b170_normalization_reparsed=True,
        b175_root_radius_and_truth_reparsed=True,
        direct_result_strictly_reparsed=True,
    )
    gram = GramLedger(
        final_precision_bits=192,
        semantic_rows=final.rows,
        matrix_columns=direct.matrix_columns,
        shifted_gram=final.gram_shift,
        ldl_lower=final.ldl_lower,
        ldl_pivots=final.ldl_pivots,
        shift=ExactRational.from_fraction(GRAM_SHIFT),
        every_ldl_pivot_positive=True,
        positive_definite_shift_proved=True,
        determinant_substitute_used=False,
        incorrect_one_over_25_matrix_shift_used=False,
        selected_sigma_min_strict_lower=ExactRational.from_fraction(CENTRAL_SIGMA_LOWER),
    )
    payload = MathematicalPayload(
        source=source,
        formula=_formula_ledger(),
        gram=gram,
        drift=_drift_ledger(),
        theorem=_theorem_ledger(),
        truth=_truth_boundary(),
    )
    return B178InstantaneousNSETransversalityCertificate(
        schema_version="b178-instantaneous-nse-transversality-v1",
        **payload.model_dump(),
        mathematical_sha256=_mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b178_summary(
    root: Path,
    proof_path: Path,
    evidence_readme_path: Path,
    direct_source_path: Path,
    direct_result_path: Path,
    certificate_path: Path,
) -> B178EvidenceSummary:
    certificate = B178InstantaneousNSETransversalityCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    paths = (
        Path(__file__).resolve(),
        proof_path,
        evidence_readme_path,
        direct_source_path,
        direct_result_path,
        certificate_path,
    )
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "evidence_readme",
        "direct_verifier_source",
        "direct_verifier_result",
        "certificate",
    )
    artifacts = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, paths, strict=True)
    )
    return B178EvidenceSummary(
        schema_version="b178-instantaneous-nse-transversality-summary-v1",
        scope="instantaneous_nse_transversality_at_b175_root_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        central_sigma_lower="1/25",
        full_matrix_drift="<27r",
        final_transversality_lower=">1/26",
        truth_boundary=certificate.truth,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("direct_result", type=Path)
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("direct_source", type=Path)
    summary_parser.add_argument("direct_result", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b178_instantaneous_nse_transversality(
            B178DependencyPaths(root=arguments.root, direct_result=arguments.direct_result)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b178_summary(
        arguments.root,
        arguments.proof,
        arguments.evidence_readme,
        arguments.direct_source,
        arguments.direct_result,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
