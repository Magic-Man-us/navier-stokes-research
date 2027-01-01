from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from math import isclose, sqrt
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.experiments import b245_block_schur_continuation as b245
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type ExactVector = tuple[ExactScalar, ExactScalar]
type ExactMatrix = tuple[ExactVector, ExactVector]

PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]

B227_SOURCE_SHA256: Sha256Digest = (
    "752573e8b3be58e5105b30e08fb7461074fa13e063258a3c65db26593048eec0"
)
B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B234_SOURCE_SHA256: Sha256Digest = (
    "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
)
B244_SOURCE_SHA256: Sha256Digest = (
    "ffb11bbd8d5abed655be7d3323e8238252c57b08e6f82ee120e192933392cc07"
)
B244_REPORT_SHA256: Sha256Digest = (
    "95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1"
)
B244_PAYLOAD_SHA256: Sha256Digest = (
    "2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd"
)
B245_SOURCE_SHA256: Sha256Digest = (
    "cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85"
)
B245_NUMERICAL_SHA256: Sha256Digest = (
    "5cb464402f0cdaf6b3fa0445a64a42e162e01b46249b0c868eae4785a0eb1126"
)
B245_REPORT_SHA256: Sha256Digest = (
    "4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a"
)
B245_PAYLOAD_SHA256: Sha256Digest = (
    "df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af"
)
B245_COMMIT: Literal["1c3377ce66b33cfa398e8ceb25d843b6e7b9e0aa"] = (
    "1c3377ce66b33cfa398e8ceb25d843b6e7b9e0aa"
)
PAYLOAD_SHA256: Sha256Digest = "a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5"
VERTICAL_GRID: Literal[8192] = 8192
ALIAS_FREQUENCY: Literal[8192] = 8192
FINAL_MAXIMUM_Y_FREQUENCY: Literal[129] = 129
FINAL_MAXIMUM_Z_FREQUENCY: Literal[224] = 224
FINAL_CORRECTED_MARGIN = 7.56563177597209e-8
PRIMAL_HORIZONTAL_WEIGHTED_NORM = 7.477746341366733e-7
DUAL_HORIZONTAL_WEIGHTED_NORM = 7.532539147053918e-7
PRIMAL_VERTICAL_WEIGHTED_NORM = 5.9498604860805685e-6
DUAL_VERTICAL_WEIGHTED_NORM = 6.04373858882644e-6
VERDICT: Literal["ENERGY_NORMALIZED_GATE_PROVED_IDEAL_SAMPLES_TAIL_UNCONTROLLED"] = (
    "ENERGY_NORMALIZED_GATE_PROVED_IDEAL_SAMPLES_TAIL_UNCONTROLLED"
)
ROOT = Path(__file__).resolve().parents[3]


class _B246Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B246Model):
    b227_source_sha256: Sha256Digest
    b233_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b244_source_sha256: Sha256Digest
    b244_report_sha256: Sha256Digest
    b244_payload_sha256: Sha256Digest
    b245_source_sha256: Sha256Digest
    b245_numerical_sha256: Sha256Digest
    b245_report_sha256: Sha256Digest
    b245_payload_sha256: Sha256Digest
    b245_commit: Literal["1c3377ce66b33cfa398e8ceb25d843b6e7b9e0aa"]

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        observed = (
            self.b227_source_sha256,
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b244_source_sha256,
            self.b244_report_sha256,
            self.b244_payload_sha256,
            self.b245_source_sha256,
            self.b245_numerical_sha256,
            self.b245_report_sha256,
            self.b245_payload_sha256,
            self.b245_commit,
        )
        expected = (
            B227_SOURCE_SHA256,
            B233_SOURCE_SHA256,
            B234_SOURCE_SHA256,
            B244_SOURCE_SHA256,
            B244_REPORT_SHA256,
            B244_PAYLOAD_SHA256,
            B245_SOURCE_SHA256,
            B245_NUMERICAL_SHA256,
            B245_REPORT_SHA256,
            B245_PAYLOAD_SHA256,
            B245_COMMIT,
        )
        if observed != expected:
            raise ValueError("the B246 sealed dependency identities drifted")
        paths = (
            ROOT / "src/ns_persistence/certification/b227_point_layer_resonance.py",
            ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py",
            ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py",
            ROOT / "src/ns_persistence/experiments/b244_primal_dual_schur_preflight.py",
            ROOT / "research/runs/b244-primal-dual-schur-preflight/b244-report.json",
            ROOT / "src/ns_persistence/experiments/b245_block_schur_continuation.py",
            ROOT / "research/runs/b245-block-schur-continuation/b245-report.json",
        )
        if tuple(_sha256(path) for path in paths) != (
            self.b227_source_sha256,
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b244_source_sha256,
            self.b244_report_sha256,
            self.b245_source_sha256,
            self.b245_report_sha256,
        ):
            raise ValueError("the B246 runtime dependency bytes drifted")
        sealed_b245 = _sealed_b245_report()
        if (
            sealed_b245.payload_sha256 != self.b245_payload_sha256
            or sealed_b245.payload.numerical_sha256 != self.b245_numerical_sha256
        ):
            raise ValueError("B246 requires the sealed B245 payload and numerical evidence")
        return self


class EnergyNormalizedGalerkinTheorem(_B246Model):
    high_space: Literal["H_Q=Q*L2_0(T2;C)"]
    diffusion: Literal["D_Q=-Delta-5/2>=3/2*I"]
    transport: Literal["A=Q*A_q*Q_is_skew_adjoint_on_the_form_domain"]
    normalized_transport: Literal["T=D_Q^-1/2*A*D_Q^-1/2"]
    compactness: Literal["T_is_bounded_compact_and_skew_adjoint"]
    compactness_reason: Literal[
        "D_Q^-1/2_maps_L2_to_H1_A_maps_H1_to_L2_and_the_left_D_Q^-1/2_has_compact_L2_embedding"
    ]
    primal_factorization: Literal["B=D_Q^1/2*(beta*I-T)*D_Q^1/2"]
    dual_factorization: Literal["B_star=D_Q^1/2*(beta*I+T)*D_Q^1/2"]
    projection_hypothesis: Literal["Pi_N_is_finite_Fourier_projection_in_H_Q_commuting_with_D_Q"]
    normalized_source: Literal["f=D_Q^-1/2*K"]
    primal_equation: Literal["(beta*I-Pi_N*T*Pi_N)*x_N=Pi_N*f"]
    dual_equation: Literal["(beta*I+Pi_N*T*Pi_N)*y_N=Pi_N*f"]
    primal_response: Literal["Y_N=D_Q^-1/2*x_N"]
    dual_response: Literal["W_N=D_Q^-1/2*y_N"]
    primal_residual_identity: Literal["D_Q^-1/2*R_N=E_N*f+E_N*T*Pi_N*x_N"]
    dual_residual_identity: Literal["D_Q^-1/2*R_dagger_N=E_N*f-E_N*T*Pi_N*y_N"]
    response_bound: Literal["norm(x_N),norm(y_N)<=norm(Pi_N*f)/beta"]
    residual_bound: Literal["delta_N=norm(E_N*f)+norm(E_N*T*Pi_N)*norm(Pi_N*f)/beta"]
    source_tail_norm_domains: Literal[
        "kappa_N_and_epsilon_N_are_operator_norms_from_the_eight_dimensional_low_space_to_H_Q"
    ]
    coupling_norm_domain: Literal[
        "eta_N_is_the_high_to_high_operator_norm_from_Pi_N*H_Q_to_E_N*H_Q"
    ]
    primal_dual_schur_bound: Literal["norm(F-F_pd_N)<=delta_dagger_N*delta_primal_N/beta"]
    joint_exhaustion_convergence: Literal[
        "jointly_exhausting_Fourier_rectangles_imply_E_N*f_to_0_E_N*T*Pi_N_to_0_and_F_pd_N_to_F_in_norm"
    ]
    directed_promotion_gate: Literal[
        "sigma_min_lower(F_pd_N)=mu_N>0_and_delta_dagger_N*delta_primal_N<beta*mu_N_imply_F_and_L_beta_invertible"
    ]
    fixed_ny_vertical_limit: Literal[
        "fixed_Ny_with_Nz_to_infinity_exhausts_only_a_vertical_strip_not_H_Q"
    ]
    exact_theorem_proved: Literal[True]


class RationalIdentityDemonstrator(_B246Model):
    role: Literal["exact_rational_sign_and_residual_identity_demonstrator"]
    beta: b227.ExactRational
    normalized_transport_rows: tuple[tuple[b227.ExactRational, b227.ExactRational], ...]
    source: tuple[b227.ExactRational, b227.ExactRational]
    primal_response: tuple[b227.ExactRational, b227.ExactRational]
    dual_response: tuple[b227.ExactRational, b227.ExactRational]
    primal_residual: tuple[b227.ExactRational, b227.ExactRational]
    dual_residual: tuple[b227.ExactRational, b227.ExactRational]
    exact_schur: b227.ExactRational
    corrected_schur: b227.ExactRational
    exact_remainder: b227.ExactRational

    @model_validator(mode="after")
    def identities_reconstruct(self: Self) -> Self:
        beta = self.beta.as_fraction()
        transport = _fraction_matrix(self.normalized_transport_rows)
        source = _fraction_vector(self.source)
        primal = _fraction_vector(self.primal_response)
        dual = _fraction_vector(self.dual_response)
        if transport != ((Fraction(0), Fraction(1)), (Fraction(-1), Fraction(0))):
            raise ValueError("the B246 rational transport drifted")
        if source != (Fraction(3), Fraction(5)) or beta != 2:
            raise ValueError("the B246 rational source problem drifted")
        primal_matrix = _matrix_subtract(_scaled_identity(beta), transport)
        dual_matrix = _matrix_add(_scaled_identity(beta), transport)
        primal_residual = _vector_subtract(source, _matrix_vector(primal_matrix, primal))
        dual_residual = _vector_subtract(source, _matrix_vector(dual_matrix, dual))
        if primal_residual != _fraction_vector(self.primal_residual):
            raise ValueError("the B246 primal residual sign drifted")
        if dual_residual != _fraction_vector(self.dual_residual):
            raise ValueError("the B246 dual residual sign drifted")
        exact_schur = Fraction(7) + _dot(source, _solve_two_by_two(primal_matrix, source))
        corrected_schur = Fraction(7) + _dot(source, primal) + _dot(dual, primal_residual)
        remainder = _dot(dual_residual, _solve_two_by_two(primal_matrix, primal_residual))
        if exact_schur != self.exact_schur.as_fraction():
            raise ValueError("the B246 rational exact Schur value drifted")
        if corrected_schur != self.corrected_schur.as_fraction():
            raise ValueError("the B246 rational corrected Schur value drifted")
        if (
            remainder != self.exact_remainder.as_fraction()
            or exact_schur - corrected_schur != remainder
        ):
            raise ValueError("the B246 rational primal-dual remainder identity drifted")
        return self


class SampleAliasingNoGo(_B246Model):
    coefficient_class: Literal["B233_smooth_real_divergence_free_profiles"]
    sampled_interface: Literal["ideal_exact_Q_values_at_z_j=2*pi*j/G_with_the_B234_grid_size"]
    vertical_grid: Literal[8192]
    alias_frequency: Literal[8192]
    amplitude: b227.ExactRational
    perturbation_Q: Literal["delta_Q=cos(y)*sin(L*z)"]
    perturbation_V: Literal["delta_V=-L*sin(y)*cos(L*z)"]
    divergence_identity: Literal["partial_y(delta_V)+partial_z(delta_Q)=0"]
    horizontal_shift_set: tuple[Literal[-1], Literal[1]]
    reflection: Literal["delta_Q_is_even_y_and_delta_V_is_odd_y"]
    ideal_exact_sampled_Q_values_zero: Literal[True]
    ideal_exact_sample_values_and_exact_dft_unchanged: Literal[True]
    b234_binary64_sample_bytes_proved_unchanged: Literal[False]
    input_mode: tuple[Literal[1], Literal[0]]
    selected_shift: tuple[Literal[-1], Literal[8192]]
    output_mode: tuple[Literal[0], Literal[8192]]
    exact_output_coefficient_magnitude: b227.ExactRational
    diffusion_weighted_magnitude_squared: b227.ExactRational
    weighted_magnitude_strictly_above_one_quarter: Literal[True]
    asymptotic_weighted_magnitude: Literal["abs(amplitude)/4"]
    ideal_exact_samples_uniformly_control_analytic_tail: Literal[False]
    exact_ideal_sampled_tail_no_go_proved: Literal[True]

    @model_validator(mode="after")
    def alias_family_reconstructs(self: Self) -> Self:
        amplitude = self.amplitude.as_fraction()
        frequency = self.alias_frequency
        if frequency % self.vertical_grid != 0:
            raise ValueError("the B246 perturbation is not invisible on the sampled grid")
        if amplitude != 1 or self.horizontal_shift_set != (-1, 1):
            raise ValueError("the B246 canonical alias perturbation drifted")
        if self.output_mode != (0, frequency):
            raise ValueError("the B246 alias output mode drifted")
        coefficient = abs(amplitude) * frequency / 4
        weighted_squared = amplitude**2 * frequency**2 / (16 * (frequency**2 - Fraction(5, 2)))
        if self.exact_output_coefficient_magnitude.as_fraction() != coefficient:
            raise ValueError("the B246 alias output coefficient drifted")
        if self.diffusion_weighted_magnitude_squared.as_fraction() != weighted_squared:
            raise ValueError("the B246 weighted alias coefficient drifted")
        if weighted_squared <= Fraction(1, 16):
            raise ValueError("the B246 alias lower bound no longer survives diffusion weighting")
        return self


class B245DiagnosticBoundary(_B246Model):
    arithmetic: Literal["sealed_B245_binary64_nondirected_sampled_model"]
    maximum_y_frequency: Literal[129]
    maximum_z_frequency: Literal[224]
    beta: b227.ExactRational
    corrected_margin: PositiveFloat
    beta_times_margin: PositiveFloat
    balanced_residual_target: PositiveFloat
    primal_horizontal_weighted_norm: PositiveFloat
    dual_horizontal_weighted_norm: PositiveFloat
    primal_vertical_weighted_norm: PositiveFloat
    dual_vertical_weighted_norm: PositiveFloat
    horizontal_only_product_to_margin_ratio: PositiveFloat
    primal_vertical_to_balanced_target_ratio: PositiveFloat
    dual_vertical_to_balanced_target_ratio: PositiveFloat
    sampled_values_used_as_analytic_bounds: Literal[False]

    @model_validator(mode="after")
    def diagnostics_reconstruct(self: Self) -> Self:
        final = _sealed_b245_report().payload.numerical.cutoffs[-1]
        observed = (
            self.maximum_y_frequency,
            self.maximum_z_frequency,
            self.corrected_margin,
            self.primal_horizontal_weighted_norm,
            self.dual_horizontal_weighted_norm,
            self.primal_vertical_weighted_norm,
            self.dual_vertical_weighted_norm,
        )
        expected = (
            final.maximum_y_frequency,
            final.maximum_z_frequency,
            final.corrected_margin,
            final.primal_weighted_horizontal_exterior_operator_norm,
            final.dual_weighted_horizontal_exterior_operator_norm,
            final.primal_weighted_vertical_exterior_operator_norm,
            final.dual_weighted_vertical_exterior_operator_norm,
        )
        if observed != expected:
            raise ValueError("the B246 B245 diagnostic boundary drifted")
        beta = self.beta.as_fraction()
        if beta != Fraction(1, 100_000_000):
            raise ValueError("the B246 beta drifted")
        beta_margin = float(beta) * self.corrected_margin
        balanced = sqrt(beta_margin)
        horizontal_ratio = (
            self.primal_horizontal_weighted_norm * self.dual_horizontal_weighted_norm / beta_margin
        )
        primal_vertical_ratio = self.primal_vertical_weighted_norm / balanced
        dual_vertical_ratio = self.dual_vertical_weighted_norm / balanced
        reconstructed = (
            beta_margin,
            balanced,
            horizontal_ratio,
            primal_vertical_ratio,
            dual_vertical_ratio,
        )
        declared = (
            self.beta_times_margin,
            self.balanced_residual_target,
            self.horizontal_only_product_to_margin_ratio,
            self.primal_vertical_to_balanced_target_ratio,
            self.dual_vertical_to_balanced_target_ratio,
        )
        if any(
            not isclose(left, right, rel_tol=5e-15, abs_tol=0.0)
            for left, right in zip(reconstructed, declared, strict=True)
        ):
            raise ValueError("the B246 derived B245 diagnostics drifted")
        return self


class TruthBoundary(_B246Model):
    energy_normalized_compact_galerkin_theorem_proved: Literal[True]
    jointly_exhausting_galerkin_schur_norm_convergence_proved: Literal[True]
    directed_finite_invertibility_gate_proved: Literal[True]
    ideal_uniform_samples_only_tail_control_no_go_proved_for_b233_class: Literal[True]
    b234_binary64_sample_bytes_proved_unchanged_by_alias: Literal[False]
    fixed_ny_vertical_ladder_exhausts_high_space: Literal[False]
    b234_intended_analytic_profile_tail_directed: Literal[False]
    b245_corrected_margin_directed: Literal[False]
    b246_directed_gate_closed: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B246Payload(_B246Model):
    dependencies: DependencyLedger
    theorem: EnergyNormalizedGalerkinTheorem
    exact_demonstrator: RationalIdentityDemonstrator
    sampled_tail_no_go: SampleAliasingNoGo
    b245_diagnostic_boundary: B245DiagnosticBoundary
    truth: TruthBoundary

    @model_validator(mode="after")
    def identity_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B246 frozen payload identity drifted")
        return self


class B246EnergyNormalizedGalerkinReport(_B246Model):
    schema_version: Literal["b246-energy-normalized-galerkin-v1"]
    verdict: Literal["ENERGY_NORMALIZED_GATE_PROVED_IDEAL_SAMPLES_TAIL_UNCONTROLLED"]
    payload: B246Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B246 report digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _sealed_b245_report() -> b245.B245BlockSchurContinuationReport:
    path = ROOT / "research/runs/b245-block-schur-continuation/b245-report.json"
    return b245.B245BlockSchurContinuationReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )


def _fraction_vector(
    values: tuple[b227.ExactRational, b227.ExactRational],
) -> ExactVector:
    return values[0].as_fraction(), values[1].as_fraction()


def _fraction_matrix(
    rows: tuple[tuple[b227.ExactRational, b227.ExactRational], ...],
) -> ExactMatrix:
    if len(rows) != 2:
        raise ValueError("the B246 exact matrix must have two rows")
    return _fraction_vector(rows[0]), _fraction_vector(rows[1])


def _scaled_identity(value: ExactScalar) -> ExactMatrix:
    return (value, Fraction(0)), (Fraction(0), value)


def _matrix_add(left: ExactMatrix, right: ExactMatrix) -> ExactMatrix:
    return (
        (left[0][0] + right[0][0], left[0][1] + right[0][1]),
        (left[1][0] + right[1][0], left[1][1] + right[1][1]),
    )


def _matrix_subtract(left: ExactMatrix, right: ExactMatrix) -> ExactMatrix:
    return (
        (left[0][0] - right[0][0], left[0][1] - right[0][1]),
        (left[1][0] - right[1][0], left[1][1] - right[1][1]),
    )


def _matrix_vector(matrix: ExactMatrix, vector: ExactVector) -> ExactVector:
    return (
        matrix[0][0] * vector[0] + matrix[0][1] * vector[1],
        matrix[1][0] * vector[0] + matrix[1][1] * vector[1],
    )


def _vector_subtract(left: ExactVector, right: ExactVector) -> ExactVector:
    return left[0] - right[0], left[1] - right[1]


def _dot(left: ExactVector, right: ExactVector) -> ExactScalar:
    return left[0] * right[0] + left[1] * right[1]


def _solve_two_by_two(matrix: ExactMatrix, right: ExactVector) -> ExactVector:
    determinant = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    if determinant == 0:
        raise ArithmeticError("the B246 exact demonstrator matrix is singular")
    return (
        (matrix[1][1] * right[0] - matrix[0][1] * right[1]) / determinant,
        (-matrix[1][0] * right[0] + matrix[0][0] * right[1]) / determinant,
    )


def _exact(value: ExactScalar | int) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(Fraction(value))


def build_b246_energy_normalized_galerkin() -> B246EnergyNormalizedGalerkinReport:
    beta = Fraction(1, 100_000_000)
    beta_margin = float(beta) * FINAL_CORRECTED_MARGIN
    balanced = sqrt(beta_margin)
    payload = B246Payload(
        dependencies=DependencyLedger(
            b227_source_sha256=B227_SOURCE_SHA256,
            b233_source_sha256=B233_SOURCE_SHA256,
            b234_source_sha256=B234_SOURCE_SHA256,
            b244_source_sha256=B244_SOURCE_SHA256,
            b244_report_sha256=B244_REPORT_SHA256,
            b244_payload_sha256=B244_PAYLOAD_SHA256,
            b245_source_sha256=B245_SOURCE_SHA256,
            b245_numerical_sha256=B245_NUMERICAL_SHA256,
            b245_report_sha256=B245_REPORT_SHA256,
            b245_payload_sha256=B245_PAYLOAD_SHA256,
            b245_commit=B245_COMMIT,
        ),
        theorem=EnergyNormalizedGalerkinTheorem(
            high_space="H_Q=Q*L2_0(T2;C)",
            diffusion="D_Q=-Delta-5/2>=3/2*I",
            transport="A=Q*A_q*Q_is_skew_adjoint_on_the_form_domain",
            normalized_transport="T=D_Q^-1/2*A*D_Q^-1/2",
            compactness="T_is_bounded_compact_and_skew_adjoint",
            compactness_reason=(
                "D_Q^-1/2_maps_L2_to_H1_A_maps_H1_to_L2_and_the_left_D_Q^-1/2_has_compact_L2_embedding"
            ),
            primal_factorization="B=D_Q^1/2*(beta*I-T)*D_Q^1/2",
            dual_factorization="B_star=D_Q^1/2*(beta*I+T)*D_Q^1/2",
            projection_hypothesis=("Pi_N_is_finite_Fourier_projection_in_H_Q_commuting_with_D_Q"),
            normalized_source="f=D_Q^-1/2*K",
            primal_equation="(beta*I-Pi_N*T*Pi_N)*x_N=Pi_N*f",
            dual_equation="(beta*I+Pi_N*T*Pi_N)*y_N=Pi_N*f",
            primal_response="Y_N=D_Q^-1/2*x_N",
            dual_response="W_N=D_Q^-1/2*y_N",
            primal_residual_identity="D_Q^-1/2*R_N=E_N*f+E_N*T*Pi_N*x_N",
            dual_residual_identity="D_Q^-1/2*R_dagger_N=E_N*f-E_N*T*Pi_N*y_N",
            response_bound="norm(x_N),norm(y_N)<=norm(Pi_N*f)/beta",
            residual_bound=("delta_N=norm(E_N*f)+norm(E_N*T*Pi_N)*norm(Pi_N*f)/beta"),
            source_tail_norm_domains=(
                "kappa_N_and_epsilon_N_are_operator_norms_from_the_eight_dimensional_low_space_to_H_Q"
            ),
            coupling_norm_domain=(
                "eta_N_is_the_high_to_high_operator_norm_from_Pi_N*H_Q_to_E_N*H_Q"
            ),
            primal_dual_schur_bound=("norm(F-F_pd_N)<=delta_dagger_N*delta_primal_N/beta"),
            joint_exhaustion_convergence=(
                "jointly_exhausting_Fourier_rectangles_imply_E_N*f_to_0_E_N*T*Pi_N_to_0_and_F_pd_N_to_F_in_norm"
            ),
            directed_promotion_gate=(
                "sigma_min_lower(F_pd_N)=mu_N>0_and_delta_dagger_N*delta_primal_N<beta*mu_N_imply_F_and_L_beta_invertible"
            ),
            fixed_ny_vertical_limit=(
                "fixed_Ny_with_Nz_to_infinity_exhausts_only_a_vertical_strip_not_H_Q"
            ),
            exact_theorem_proved=True,
        ),
        exact_demonstrator=RationalIdentityDemonstrator(
            role="exact_rational_sign_and_residual_identity_demonstrator",
            beta=_exact(2),
            normalized_transport_rows=(
                (_exact(0), _exact(1)),
                (_exact(-1), _exact(0)),
            ),
            source=(_exact(3), _exact(5)),
            primal_response=(_exact(Fraction(3, 2)), _exact(0)),
            dual_response=(_exact(Fraction(3, 2)), _exact(0)),
            primal_residual=(_exact(0), _exact(Fraction(7, 2))),
            dual_residual=(_exact(0), _exact(Fraction(13, 2))),
            exact_schur=_exact(Fraction(103, 5)),
            corrected_schur=_exact(Fraction(23, 2)),
            exact_remainder=_exact(Fraction(91, 10)),
        ),
        sampled_tail_no_go=SampleAliasingNoGo(
            coefficient_class="B233_smooth_real_divergence_free_profiles",
            sampled_interface=("ideal_exact_Q_values_at_z_j=2*pi*j/G_with_the_B234_grid_size"),
            vertical_grid=VERTICAL_GRID,
            alias_frequency=ALIAS_FREQUENCY,
            amplitude=_exact(1),
            perturbation_Q="delta_Q=cos(y)*sin(L*z)",
            perturbation_V="delta_V=-L*sin(y)*cos(L*z)",
            divergence_identity="partial_y(delta_V)+partial_z(delta_Q)=0",
            horizontal_shift_set=(-1, 1),
            reflection="delta_Q_is_even_y_and_delta_V_is_odd_y",
            ideal_exact_sampled_Q_values_zero=True,
            ideal_exact_sample_values_and_exact_dft_unchanged=True,
            b234_binary64_sample_bytes_proved_unchanged=False,
            input_mode=(1, 0),
            selected_shift=(-1, ALIAS_FREQUENCY),
            output_mode=(0, ALIAS_FREQUENCY),
            exact_output_coefficient_magnitude=_exact(Fraction(ALIAS_FREQUENCY, 4)),
            diffusion_weighted_magnitude_squared=_exact(
                Fraction(
                    ALIAS_FREQUENCY**2,
                    8 * (2 * ALIAS_FREQUENCY**2 - 5),
                )
            ),
            weighted_magnitude_strictly_above_one_quarter=True,
            asymptotic_weighted_magnitude="abs(amplitude)/4",
            ideal_exact_samples_uniformly_control_analytic_tail=False,
            exact_ideal_sampled_tail_no_go_proved=True,
        ),
        b245_diagnostic_boundary=B245DiagnosticBoundary(
            arithmetic="sealed_B245_binary64_nondirected_sampled_model",
            maximum_y_frequency=FINAL_MAXIMUM_Y_FREQUENCY,
            maximum_z_frequency=FINAL_MAXIMUM_Z_FREQUENCY,
            beta=_exact(beta),
            corrected_margin=FINAL_CORRECTED_MARGIN,
            beta_times_margin=beta_margin,
            balanced_residual_target=balanced,
            primal_horizontal_weighted_norm=PRIMAL_HORIZONTAL_WEIGHTED_NORM,
            dual_horizontal_weighted_norm=DUAL_HORIZONTAL_WEIGHTED_NORM,
            primal_vertical_weighted_norm=PRIMAL_VERTICAL_WEIGHTED_NORM,
            dual_vertical_weighted_norm=DUAL_VERTICAL_WEIGHTED_NORM,
            horizontal_only_product_to_margin_ratio=(
                PRIMAL_HORIZONTAL_WEIGHTED_NORM * DUAL_HORIZONTAL_WEIGHTED_NORM / beta_margin
            ),
            primal_vertical_to_balanced_target_ratio=(PRIMAL_VERTICAL_WEIGHTED_NORM / balanced),
            dual_vertical_to_balanced_target_ratio=DUAL_VERTICAL_WEIGHTED_NORM / balanced,
            sampled_values_used_as_analytic_bounds=False,
        ),
        truth=TruthBoundary(
            energy_normalized_compact_galerkin_theorem_proved=True,
            jointly_exhausting_galerkin_schur_norm_convergence_proved=True,
            directed_finite_invertibility_gate_proved=True,
            ideal_uniform_samples_only_tail_control_no_go_proved_for_b233_class=True,
            b234_binary64_sample_bytes_proved_unchanged_by_alias=False,
            fixed_ny_vertical_ladder_exhausts_high_space=False,
            b234_intended_analytic_profile_tail_directed=False,
            b245_corrected_margin_directed=False,
            b246_directed_gate_closed=False,
            current_adjoint_kernel_decided=False,
            external_source_compatibility_decided=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B246EnergyNormalizedGalerkinReport(
        schema_version="b246-energy-normalized-galerkin-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = build_b246_energy_normalized_galerkin()
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
