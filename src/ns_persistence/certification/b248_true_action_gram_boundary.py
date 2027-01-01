from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b247_normal_energy_variational as b247
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type ExactRow = tuple[ExactScalar, ...]
type ExactMatrix = tuple[ExactRow, ...]

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]

B239_SOURCE_SHA256: Sha256Digest = (
    "d25fc8e94829acd15a1e0d2f8c746eb6c09c6ec30e52c0e693b6ab8aa795f1d5"
)
B239_REPORT_SHA256: Sha256Digest = (
    "8a266eb3e633f86d091aa427a0367ec4fdb937bcd70c5f6bffe68a82e724ce6d"
)
B239_MATHEMATICAL_SHA256: Sha256Digest = (
    "117ae302762ee298395a4607ea50a86c13c5bfbcb9f44c54e1e4ea72cda394cb"
)
B242_SOURCE_SHA256: Sha256Digest = (
    "888bd8a602608ea0172f6116c59d45741e82031160c521e6e2a7152ebafd7db4"
)
B242_REPORT_SHA256: Sha256Digest = (
    "ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7"
)
B242_PAYLOAD_SHA256: Sha256Digest = (
    "2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5"
)
B247_SOURCE_SHA256: Sha256Digest = (
    "4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17"
)
B247_REPORT_SHA256: Sha256Digest = (
    "94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529"
)
B247_PAYLOAD_SHA256: Sha256Digest = (
    "b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61"
)
B247_PROOF_SHA256: Sha256Digest = "323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5"
PROOF_SHA256: Sha256Digest = "017b0ff8e1acc619429b06a7fd5222dfe84321a62aff632a7c625bf80bd40c9d"
PAYLOAD_SHA256: Sha256Digest = "3ae21a25e3c8701c4c990bed6ce1fc78a63c5afa9554504202018b6504a48ffa"
VERDICT: Literal["CYCLIC_TO_Z_GRAM_BOUNDARY_PROVED_FINITE_DFT_RECONNAISSANCE_NONDIRECTED"] = (
    "CYCLIC_TO_Z_GRAM_BOUNDARY_PROVED_FINITE_DFT_RECONNAISSANCE_NONDIRECTED"
)
ROOT = Path(__file__).resolve().parents[3]
LOGGER = logging.getLogger(__name__)


class _B248Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B248Model):
    b239_source_sha256: Sha256Digest
    b239_report_sha256: Sha256Digest
    b239_mathematical_sha256: Sha256Digest
    b242_source_sha256: Sha256Digest
    b242_report_sha256: Sha256Digest
    b242_payload_sha256: Sha256Digest
    b247_source_sha256: Sha256Digest
    b247_report_sha256: Sha256Digest
    b247_payload_sha256: Sha256Digest
    b247_proof_sha256: Sha256Digest
    proof_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        observed = (
            self.b239_source_sha256,
            self.b239_report_sha256,
            self.b239_mathematical_sha256,
            self.b242_source_sha256,
            self.b242_report_sha256,
            self.b242_payload_sha256,
            self.b247_source_sha256,
            self.b247_report_sha256,
            self.b247_payload_sha256,
            self.b247_proof_sha256,
            self.proof_sha256,
        )
        expected = (
            B239_SOURCE_SHA256,
            B239_REPORT_SHA256,
            B239_MATHEMATICAL_SHA256,
            B242_SOURCE_SHA256,
            B242_REPORT_SHA256,
            B242_PAYLOAD_SHA256,
            B247_SOURCE_SHA256,
            B247_REPORT_SHA256,
            B247_PAYLOAD_SHA256,
            B247_PROOF_SHA256,
            PROOF_SHA256,
        )
        if observed != expected:
            raise ValueError("the B248 sealed dependency identities drifted")

        paths = (
            ROOT / "src/ns_persistence/certification/b239_analytic_vertical_tail.py",
            ROOT / "research/runs/b239-analytic-vertical-tail/b239-certificate.json",
            ROOT / "src/ns_persistence/certification/b242_retained_grid_operator_enclosure.py",
            ROOT / "research/runs/b242-retained-grid-operator-enclosure/b242-certificate.json",
            ROOT / "src/ns_persistence/certification/b247_normal_energy_variational.py",
            ROOT / "research/runs/b247-normal-energy-variational/b247-report.json",
            ROOT / "proofs/drafts/b247-normal-energy-variational.md",
            ROOT / "proofs/drafts/b248-true-action-gram-boundary.md",
        )
        if tuple(_sha256(path) for path in paths) != (
            self.b239_source_sha256,
            self.b239_report_sha256,
            self.b242_source_sha256,
            self.b242_report_sha256,
            self.b247_source_sha256,
            self.b247_report_sha256,
            self.b247_proof_sha256,
            self.proof_sha256,
        ):
            raise ValueError("the B248 runtime dependency bytes drifted")
        if _sealed_b239_report().mathematical_sha256 != self.b239_mathematical_sha256:
            raise ValueError("B248 requires the sealed B239 mathematics")
        if _sealed_b242_report().payload_sha256 != self.b242_payload_sha256:
            raise ValueError("B248 requires the sealed B242 payload")
        if _sealed_b247_report().payload_sha256 != self.b247_payload_sha256:
            raise ValueError("B248 requires the sealed B247 payload")
        return self


class TrueActionGramTheorem(_B248Model):
    complex_inner_product: Literal["<x,y>=x_star*y_conjugate_linear_in_the_first_slot"]
    beta_assumption: Literal["beta>0"]
    normalized_transport_entry: Literal["+i*(m-(n/ell)*r)*hat_Q_p(r)/sqrt(d_out*d_in)"]
    adjoint_transport_relation: Literal["B233_L_beta_transport=-T_and_has_global_factor_-i"]
    vertical_grid: Literal["L=8192_and_S=[-4096,4095]"]
    trial_support: Literal["V=P_S*V_is_injective_and_finite_rank"]
    ideal_sample_alias: Literal["D_p_k=sum_a_in_Z_hat_Q_p(k+8192*a)"]
    cyclic_multiplier: Literal["k=wrap_8192(s-m)_including_+4096_to_-4096"]
    retained_entry_defect: Literal["m*(hat_Q_p(r)-D_p_k)-(n/ell)*(r*hat_Q_p(r)-k*D_p_k)"]
    action_decomposition: Literal["T_infinity*V=Y_cyclic+D_retained+W_exterior"]
    gram_decomposition: Literal["G_infinity=Yc_star*Yc+Yc_star*D+D_star*Yc+D_star*D+W_star*W"]
    retained_correction_sign: Literal["Yc_star*D+D_star*Yc+D_star*D_is_indefinite_in_general"]
    exterior_gram_sign: Literal["W_star*W_is_positive_semidefinite"]
    true_retained_order: Literal["G_infinity=(P_S*T_infinity*V)_star*(P_S*T_infinity*V)+W_star*W"]
    cyclic_loewner_order_available: Literal[False]
    resolved_boundary_obstruction: Literal[
        "m=4095_and_profile_shift_1_exits_to_4096_but_cyclic_action_wraps_to_-4096"
    ]
    expanded_window: Literal["S_R=[-4096-R,4095+R]"]
    expanded_gram_split: Literal["G_infinity=Y_R_star*Y_R+W_R_star*W_R"]
    analytic_tail_upper: Literal["norm(W_R)<=epsilon_R_implies_0<=W_R_star*W_R<=epsilon_R^2*I"]
    exact_trial_metric_definition: Literal[
        "M_infinity=beta^2*V_star*V+(T_infinity*V)_star*(T_infinity*V)"
    ]
    metric_bracket: Literal["M_minus<=M_infinity<=M_plus=M_minus+epsilon_R^2*I"]
    finite_trial_definition: Literal["L_V_infinity=beta*(D_P+C_V_star*M_infinity^-1*C_V)"]
    finite_trial_bracket: Literal[
        "beta*(D_P+C_V_star*M_plus^-1*C_V)<=L_V_infinity<=beta*(D_P+C_V_star*M_minus^-1*C_V)"
    ]
    lower_certificate_direction: Literal["beta*(D_P+C_V_star*M_plus^-1*C_V)<=L_V_infinity<=Herm(F)"]
    exterior_reentry_rule: Literal[
        "full_first_action_Gram_already_contains_exterior_reentry_and_must_not_be_double_counted"
    ]
    exact_theorem_proved: Literal[True]


class IndefiniteCyclicCorrectionSentinel(_B248Model):
    role: Literal["exact_rational_cyclic_to_linear_Gram_indefiniteness_sentinel"]
    linear_action_rows: tuple[
        tuple[b227.ExactRational, b227.ExactRational],
        tuple[b227.ExactRational, b227.ExactRational],
        tuple[b227.ExactRational, b227.ExactRational],
    ]
    cyclic_action_rows: tuple[
        tuple[b227.ExactRational, b227.ExactRational],
        tuple[b227.ExactRational, b227.ExactRational],
    ]
    linear_gram_rows: tuple[
        tuple[b227.ExactRational, b227.ExactRational],
        tuple[b227.ExactRational, b227.ExactRational],
    ]
    cyclic_gram_rows: tuple[
        tuple[b227.ExactRational, b227.ExactRational],
        tuple[b227.ExactRational, b227.ExactRational],
    ]
    correction_rows: tuple[
        tuple[b227.ExactRational, b227.ExactRational],
        tuple[b227.ExactRational, b227.ExactRational],
    ]
    positive_witness: tuple[b227.ExactRational, b227.ExactRational]
    negative_witness: tuple[b227.ExactRational, b227.ExactRational]
    positive_quadratic_value: b227.ExactRational
    negative_quadratic_value: b227.ExactRational
    correction_determinant: b227.ExactRational

    @model_validator(mode="after")
    def identities_reconstruct(self: Self) -> Self:
        linear = _fraction_matrix(self.linear_action_rows)
        cyclic = _fraction_matrix(self.cyclic_action_rows)
        linear_gram = _matrix_multiply(_matrix_transpose(linear), linear)
        cyclic_gram = _matrix_multiply(_matrix_transpose(cyclic), cyclic)
        correction = _matrix_subtract(linear_gram, cyclic_gram)
        expected_correction = (
            (Fraction(0), Fraction(-1)),
            (Fraction(-1), Fraction(0)),
        )
        if linear_gram != _fraction_matrix(self.linear_gram_rows):
            raise ValueError("the B248 exact linear Gram drifted")
        if cyclic_gram != _fraction_matrix(self.cyclic_gram_rows):
            raise ValueError("the B248 exact cyclic Gram drifted")
        if (
            correction != _fraction_matrix(self.correction_rows)
            or correction != expected_correction
        ):
            raise ValueError("the B248 exact Gram correction drifted")

        positive = _fraction_row(self.positive_witness)
        negative = _fraction_row(self.negative_witness)
        if _quadratic(correction, positive) != self.positive_quadratic_value.as_fraction():
            raise ValueError("the B248 positive Gram witness drifted")
        if _quadratic(correction, negative) != self.negative_quadratic_value.as_fraction():
            raise ValueError("the B248 negative Gram witness drifted")
        determinant = correction[0][0] * correction[1][1] - correction[0][1] * correction[1][0]
        if determinant != self.correction_determinant.as_fraction() or determinant >= 0:
            raise ValueError("the B248 indefinite determinant sentinel drifted")
        if self.positive_quadratic_value.as_fraction() <= 0:
            raise ValueError("the B248 positive witness lost its sign")
        if self.negative_quadratic_value.as_fraction() >= 0:
            raise ValueError("the B248 negative witness lost its sign")
        return self


class NearNyquistShellRow(_B248Model):
    absolute_vertical_frequency_strictly_above: PositiveInteger
    basis_shell_gram_spectral_norm: PositiveFloat


class FullGridUnaliasingDiagnostic(_B248Model):
    cyclic_metric_minimum_eigenvalue: PositiveFloat
    cyclic_metric_maximum_eigenvalue: PositiveFloat
    cyclic_lower_minimum_eigenvalue: PositiveFloat
    z_convolution_metric_minimum_eigenvalue: PositiveFloat
    z_convolution_metric_maximum_eigenvalue: PositiveFloat
    z_convolution_lower_minimum_eigenvalue: PositiveFloat
    lower_minimum_delta: PositiveFloat
    metric_change_spectral_norm: PositiveFloat
    near_nyquist_shells: tuple[NearNyquistShellRow, NearNyquistShellRow, NearNyquistShellRow]
    wall_seconds: PositiveFloat
    user_cpu_seconds: PositiveFloat
    system_cpu_seconds: PositiveFloat
    maximum_resident_kib: PositiveInteger
    process_swap_count: NonnegativeInteger
    script_sha256_abbreviation: Literal["224f...7724"]
    npz_sha256_abbreviation: Literal["995d...ec1"]
    full_script_sha256_recorded: Literal[False]
    full_npz_sha256_recorded: Literal[False]

    @model_validator(mode="after")
    def diagnostic_values_reconstruct(self: Self) -> Self:
        if self.cyclic_metric_minimum_eigenvalue >= self.cyclic_metric_maximum_eigenvalue:
            raise ValueError("the B248 cyclic metric endpoints are not ordered")
        if (
            self.z_convolution_metric_minimum_eigenvalue
            >= self.z_convolution_metric_maximum_eigenvalue
        ):
            raise ValueError("the B248 Z-convolution metric endpoints are not ordered")
        observed_delta = (
            self.z_convolution_lower_minimum_eigenvalue - self.cyclic_lower_minimum_eigenvalue
        )
        if observed_delta != self.lower_minimum_delta:
            raise ValueError("the B248 diagnostic lower-matrix delta does not reconstruct")
        thresholds = tuple(
            row.absolute_vertical_frequency_strictly_above for row in self.near_nyquist_shells
        )
        shell_norms = tuple(row.basis_shell_gram_spectral_norm for row in self.near_nyquist_shells)
        if thresholds != (3968, 4080, 4090):
            raise ValueError("the B248 near-Nyquist shell thresholds drifted")
        if not shell_norms[0] > shell_norms[1] > shell_norms[2] > 0.0:
            raise ValueError("the B248 near-Nyquist shell norms are not strictly decreasing")
        endpoint_change = max(
            abs(
                self.z_convolution_metric_minimum_eigenvalue - self.cyclic_metric_minimum_eigenvalue
            ),
            abs(
                self.z_convolution_metric_maximum_eigenvalue - self.cyclic_metric_maximum_eigenvalue
            ),
        )
        if self.metric_change_spectral_norm < endpoint_change:
            raise ValueError("the B248 diagnostic metric-change norm is below an endpoint change")
        if self.process_swap_count != 0:
            raise ValueError("the B248 full-grid diagnostic unexpectedly used process swap")
        return self


class CompactTrialCheckpoint(_B248Model):
    maximum_absolute_trial_vertical_frequency: Literal[512]
    active_trial_rows: Literal[271616]
    full_cyclic_lower_minimum_eigenvalue: PositiveFloat
    compact_z_metric_minimum_eigenvalue: PositiveFloat
    compact_z_metric_maximum_eigenvalue: PositiveFloat
    compact_z_lower_minimum_eigenvalue: PositiveFloat
    lower_minimum_delta_from_full_cyclic: PositiveFloat
    metric_change_from_full_cyclic_spectral_norm: PositiveFloat
    source_cross_change_spectral_norm: PositiveFloat
    wall_seconds: PositiveFloat
    user_cpu_seconds: PositiveFloat
    system_cpu_seconds: PositiveFloat
    maximum_resident_kib: PositiveInteger
    process_swap_count: NonnegativeInteger
    scratch_script_sha256: Sha256Digest
    scratch_npz_sha256: Sha256Digest

    @model_validator(mode="after")
    def checkpoint_values_reconstruct(self: Self) -> Self:
        if self.compact_z_metric_minimum_eigenvalue >= self.compact_z_metric_maximum_eigenvalue:
            raise ValueError("the B248 compact metric endpoints are not ordered")
        observed_delta = (
            self.compact_z_lower_minimum_eigenvalue - self.full_cyclic_lower_minimum_eigenvalue
        )
        if observed_delta != self.lower_minimum_delta_from_full_cyclic:
            raise ValueError("the B248 compact lower-matrix delta does not reconstruct")
        if self.compact_z_lower_minimum_eigenvalue <= 0.0:
            raise ValueError("the B248 compact sampled lower minimum lost positivity")
        if self.process_swap_count != 0:
            raise ValueError("the B248 compact checkpoint unexpectedly used process swap")
        return self


class SampledReconnaissance(_B248Model):
    arithmetic: Literal["binary64_nondirected_unsealed_local_reconnaissance"]
    coefficient_model: Literal["finite_DFT_coefficients_with_true_Z_output_convolution"]
    trial_rank: Literal[153]
    vertical_grid: Literal[8192]
    signed_vertical_lower: Literal[-4096]
    signed_vertical_upper: Literal[4095]
    headline_checkpoint: Literal["hard_truncated_trial_abs_m_le_512"]
    full_grid_diagnostic: FullGridUnaliasingDiagnostic
    compact_trial_checkpoint: CompactTrialCheckpoint
    scratch_script_persisted: Literal[False]
    scratch_npz_persisted: Literal[False]
    numerical_replay_artifact_sealed: Literal[False]
    calculation_directed: Literal[False]
    result_used_as_proof: Literal[False]

    @model_validator(mode="after")
    def reconnaissance_scope_reconstructs(self: Self) -> Self:
        if (
            self.compact_trial_checkpoint.full_cyclic_lower_minimum_eigenvalue
            != self.full_grid_diagnostic.cyclic_lower_minimum_eigenvalue
        ):
            raise ValueError("the B248 compact checkpoint does not reuse the cyclic baseline")
        return self


class TruthBoundary(_B248Model):
    cyclic_to_z_action_decomposition_proved: Literal[True]
    retained_gram_correction_indefinite_in_general: Literal[True]
    exterior_output_gram_positive_semidefinite: Literal[True]
    expanded_window_metric_upper_gives_lower_certificate: Literal[True]
    exact_rational_sign_sentinel_reconstructed: Literal[True]
    finite_dft_z_convolution_observed_positive: Literal[True]
    finite_dft_z_convolution_is_intended_infinite_analytic_profile: Literal[False]
    binary64_reconnaissance_directed: Literal[False]
    scratch_basis_or_action_persisted: Literal[False]
    numerical_replay_artifact_sealed: Literal[False]
    analytic_profile_action_gram_directed: Literal[False]
    exact_current_profile_lower_matrix_positive: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B248Payload(_B248Model):
    dependencies: DependencyLedger
    theorem: TrueActionGramTheorem
    exact_sentinel: IndefiniteCyclicCorrectionSentinel
    reconnaissance: SampledReconnaissance
    truth: TruthBoundary

    @model_validator(mode="after")
    def identity_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B248 frozen payload identity drifted")
        return self


class B248TrueActionGramBoundaryReport(_B248Model):
    schema_version: Literal["b248-true-action-gram-boundary-v1"]
    verdict: Literal["CYCLIC_TO_Z_GRAM_BOUNDARY_PROVED_FINITE_DFT_RECONNAISSANCE_NONDIRECTED"]
    payload: B248Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B248 report digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _sealed_b239_report() -> b239.B239AnalyticVerticalTailCertificate:
    path = ROOT / "research/runs/b239-analytic-vertical-tail/b239-certificate.json"
    return b239.B239AnalyticVerticalTailCertificate.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )


@cache
def _sealed_b242_report() -> b242.B242RetainedGridOperatorEnclosureReport:
    path = ROOT / "research/runs/b242-retained-grid-operator-enclosure/b242-certificate.json"
    return b242.B242RetainedGridOperatorEnclosureReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )


@cache
def _sealed_b247_report() -> b247.B247NormalEnergyVariationalReport:
    path = ROOT / "research/runs/b247-normal-energy-variational/b247-report.json"
    return b247.B247NormalEnergyVariationalReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )


def _fraction_row(values: tuple[b227.ExactRational, ...]) -> ExactRow:
    return tuple(value.as_fraction() for value in values)


def _fraction_matrix(rows: tuple[tuple[b227.ExactRational, ...], ...]) -> ExactMatrix:
    matrix = tuple(_fraction_row(row) for row in rows)
    if not matrix or not matrix[0] or any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("the B248 exact matrix must be nonempty and rectangular")
    return matrix


def _matrix_transpose(matrix: ExactMatrix) -> ExactMatrix:
    return tuple(
        tuple(matrix[row][column] for row in range(len(matrix))) for column in range(len(matrix[0]))
    )


def _matrix_multiply(left: ExactMatrix, right: ExactMatrix) -> ExactMatrix:
    if len(left[0]) != len(right):
        raise ValueError("the B248 exact matrix product dimensions do not agree")
    return tuple(
        tuple(
            sum(
                (left[row][inner] * right[inner][column] for inner in range(len(right))), Fraction()
            )
            for column in range(len(right[0]))
        )
        for row in range(len(left))
    )


def _matrix_subtract(left: ExactMatrix, right: ExactMatrix) -> ExactMatrix:
    if len(left) != len(right) or any(
        len(left_row) != len(right_row) for left_row, right_row in zip(left, right, strict=True)
    ):
        raise ValueError("the B248 exact matrix difference dimensions do not agree")
    return tuple(
        tuple(
            left_value - right_value
            for left_value, right_value in zip(left_row, right_row, strict=True)
        )
        for left_row, right_row in zip(left, right, strict=True)
    )


def _quadratic(matrix: ExactMatrix, vector: ExactRow) -> ExactScalar:
    if len(matrix) != len(vector) or any(len(row) != len(vector) for row in matrix):
        raise ValueError("the B248 exact quadratic-form dimensions do not agree")
    return sum(
        (
            vector[row] * matrix[row][column] * vector[column]
            for row in range(len(vector))
            for column in range(len(vector))
        ),
        Fraction(),
    )


def _exact(value: ExactScalar | int) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(Fraction(value))


def _payload_fields() -> tuple[
    DependencyLedger,
    TrueActionGramTheorem,
    IndefiniteCyclicCorrectionSentinel,
    SampledReconnaissance,
    TruthBoundary,
]:
    dependencies = DependencyLedger(
        b239_source_sha256=B239_SOURCE_SHA256,
        b239_report_sha256=B239_REPORT_SHA256,
        b239_mathematical_sha256=B239_MATHEMATICAL_SHA256,
        b242_source_sha256=B242_SOURCE_SHA256,
        b242_report_sha256=B242_REPORT_SHA256,
        b242_payload_sha256=B242_PAYLOAD_SHA256,
        b247_source_sha256=B247_SOURCE_SHA256,
        b247_report_sha256=B247_REPORT_SHA256,
        b247_payload_sha256=B247_PAYLOAD_SHA256,
        b247_proof_sha256=B247_PROOF_SHA256,
        proof_sha256=PROOF_SHA256,
    )
    theorem = TrueActionGramTheorem(
        complex_inner_product="<x,y>=x_star*y_conjugate_linear_in_the_first_slot",
        beta_assumption="beta>0",
        normalized_transport_entry="+i*(m-(n/ell)*r)*hat_Q_p(r)/sqrt(d_out*d_in)",
        adjoint_transport_relation="B233_L_beta_transport=-T_and_has_global_factor_-i",
        vertical_grid="L=8192_and_S=[-4096,4095]",
        trial_support="V=P_S*V_is_injective_and_finite_rank",
        ideal_sample_alias="D_p_k=sum_a_in_Z_hat_Q_p(k+8192*a)",
        cyclic_multiplier="k=wrap_8192(s-m)_including_+4096_to_-4096",
        retained_entry_defect=("m*(hat_Q_p(r)-D_p_k)-(n/ell)*(r*hat_Q_p(r)-k*D_p_k)"),
        action_decomposition="T_infinity*V=Y_cyclic+D_retained+W_exterior",
        gram_decomposition=("G_infinity=Yc_star*Yc+Yc_star*D+D_star*Yc+D_star*D+W_star*W"),
        retained_correction_sign=("Yc_star*D+D_star*Yc+D_star*D_is_indefinite_in_general"),
        exterior_gram_sign="W_star*W_is_positive_semidefinite",
        true_retained_order=("G_infinity=(P_S*T_infinity*V)_star*(P_S*T_infinity*V)+W_star*W"),
        cyclic_loewner_order_available=False,
        resolved_boundary_obstruction=(
            "m=4095_and_profile_shift_1_exits_to_4096_but_cyclic_action_wraps_to_-4096"
        ),
        expanded_window="S_R=[-4096-R,4095+R]",
        expanded_gram_split="G_infinity=Y_R_star*Y_R+W_R_star*W_R",
        analytic_tail_upper=("norm(W_R)<=epsilon_R_implies_0<=W_R_star*W_R<=epsilon_R^2*I"),
        exact_trial_metric_definition=(
            "M_infinity=beta^2*V_star*V+(T_infinity*V)_star*(T_infinity*V)"
        ),
        metric_bracket="M_minus<=M_infinity<=M_plus=M_minus+epsilon_R^2*I",
        finite_trial_definition=("L_V_infinity=beta*(D_P+C_V_star*M_infinity^-1*C_V)"),
        finite_trial_bracket=(
            "beta*(D_P+C_V_star*M_plus^-1*C_V)<=L_V_infinity<=beta*(D_P+C_V_star*M_minus^-1*C_V)"
        ),
        lower_certificate_direction=("beta*(D_P+C_V_star*M_plus^-1*C_V)<=L_V_infinity<=Herm(F)"),
        exterior_reentry_rule=(
            "full_first_action_Gram_already_contains_exterior_reentry_and_must_not_be_double_counted"
        ),
        exact_theorem_proved=True,
    )
    sentinel = IndefiniteCyclicCorrectionSentinel(
        role="exact_rational_cyclic_to_linear_Gram_indefiniteness_sentinel",
        linear_action_rows=(
            (_exact(1), _exact(0)),
            (_exact(1), _exact(1)),
            (_exact(0), _exact(1)),
        ),
        cyclic_action_rows=((_exact(1), _exact(1)), (_exact(1), _exact(1))),
        linear_gram_rows=((_exact(2), _exact(1)), (_exact(1), _exact(2))),
        cyclic_gram_rows=((_exact(2), _exact(2)), (_exact(2), _exact(2))),
        correction_rows=((_exact(0), _exact(-1)), (_exact(-1), _exact(0))),
        positive_witness=(_exact(1), _exact(-1)),
        negative_witness=(_exact(1), _exact(1)),
        positive_quadratic_value=_exact(2),
        negative_quadratic_value=_exact(-2),
        correction_determinant=_exact(-1),
    )
    reconnaissance = SampledReconnaissance(
        arithmetic="binary64_nondirected_unsealed_local_reconnaissance",
        coefficient_model="finite_DFT_coefficients_with_true_Z_output_convolution",
        trial_rank=153,
        vertical_grid=8192,
        signed_vertical_lower=-4096,
        signed_vertical_upper=4095,
        headline_checkpoint="hard_truncated_trial_abs_m_le_512",
        full_grid_diagnostic=FullGridUnaliasingDiagnostic(
            cyclic_metric_minimum_eigenvalue=0.9846037172335281,
            cyclic_metric_maximum_eigenvalue=1.0158225194338335,
            cyclic_lower_minimum_eigenvalue=1.35639077508740517e-10,
            z_convolution_metric_minimum_eigenvalue=0.9846037172350404,
            z_convolution_metric_maximum_eigenvalue=1.0158225194354091,
            z_convolution_lower_minimum_eigenvalue=1.35639077534777216e-10,
            lower_minimum_delta=2.6036698852237091e-20,
            metric_change_spectral_norm=1.8108398562988323e-10,
            near_nyquist_shells=(
                NearNyquistShellRow(
                    absolute_vertical_frequency_strictly_above=3968,
                    basis_shell_gram_spectral_norm=3.910694558140222e-18,
                ),
                NearNyquistShellRow(
                    absolute_vertical_frequency_strictly_above=4080,
                    basis_shell_gram_spectral_norm=4.317140735556503e-19,
                ),
                NearNyquistShellRow(
                    absolute_vertical_frequency_strictly_above=4090,
                    basis_shell_gram_spectral_norm=1.8393561198092262e-19,
                ),
            ),
            wall_seconds=382.87,
            user_cpu_seconds=2304.01,
            system_cpu_seconds=53.93,
            maximum_resident_kib=56_038_628,
            process_swap_count=0,
            script_sha256_abbreviation="224f...7724",
            npz_sha256_abbreviation="995d...ec1",
            full_script_sha256_recorded=False,
            full_npz_sha256_recorded=False,
        ),
        compact_trial_checkpoint=CompactTrialCheckpoint(
            maximum_absolute_trial_vertical_frequency=512,
            active_trial_rows=271_616,
            full_cyclic_lower_minimum_eigenvalue=1.35639077508740517e-10,
            compact_z_metric_minimum_eigenvalue=0.984603717235040143,
            compact_z_metric_maximum_eigenvalue=1.01582251943540913,
            compact_z_lower_minimum_eigenvalue=1.35639077534495768e-10,
            lower_minimum_delta_from_full_cyclic=2.57552506488159234e-20,
            metric_change_from_full_cyclic_spectral_norm=1.81084087191450872e-10,
            source_cross_change_spectral_norm=3.06808685982528185e-19,
            wall_seconds=369.63,
            user_cpu_seconds=2168.15,
            system_cpu_seconds=44.79,
            maximum_resident_kib=56_037_836,
            process_swap_count=0,
            scratch_script_sha256=(
                "895ce5eb1b40903d2317faa92f0efa1bc89f182ecd48c8d79d19ad01cc89604c"
            ),
            scratch_npz_sha256=("bdfb96d4623b087f3ed55d796e16b82d7d4a38e2afc2fc766bdaa074fa5f2cf0"),
        ),
        scratch_script_persisted=False,
        scratch_npz_persisted=False,
        numerical_replay_artifact_sealed=False,
        calculation_directed=False,
        result_used_as_proof=False,
    )
    truth = TruthBoundary(
        cyclic_to_z_action_decomposition_proved=True,
        retained_gram_correction_indefinite_in_general=True,
        exterior_output_gram_positive_semidefinite=True,
        expanded_window_metric_upper_gives_lower_certificate=True,
        exact_rational_sign_sentinel_reconstructed=True,
        finite_dft_z_convolution_observed_positive=True,
        finite_dft_z_convolution_is_intended_infinite_analytic_profile=False,
        binary64_reconnaissance_directed=False,
        scratch_basis_or_action_persisted=False,
        numerical_replay_artifact_sealed=False,
        analytic_profile_action_gram_directed=False,
        exact_current_profile_lower_matrix_positive=False,
        current_adjoint_kernel_decided=False,
        external_source_compatibility_decided=False,
        stationary_root_constructed=False,
        trajectory_controlled=False,
        navier_stokes_regularity_proved=False,
        clay_problem_solved=False,
        literature_novelty_claimed=False,
    )
    return dependencies, theorem, sentinel, reconnaissance, truth


def build_b248_true_action_gram_boundary() -> B248TrueActionGramBoundaryReport:
    dependencies, theorem, sentinel, reconnaissance, truth = _payload_fields()
    payload = B248Payload(
        dependencies=dependencies,
        theorem=theorem,
        exact_sentinel=sentinel,
        reconnaissance=reconnaissance,
        truth=truth,
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B248TrueActionGramBoundaryReport(
        schema_version="b248-true-action-gram-boundary-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the exact B248 Gram-boundary checkpoint.")
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = build_b248_true_action_gram_boundary()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B248 report=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
