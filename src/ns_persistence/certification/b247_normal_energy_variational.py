from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b246_energy_normalized_galerkin as b246
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type ExactVector = tuple[ExactScalar, ExactScalar]
type ExactMatrix = tuple[ExactVector, ExactVector]

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]

B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B246_SOURCE_SHA256: Sha256Digest = (
    "09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131"
)
B246_REPORT_SHA256: Sha256Digest = (
    "6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4"
)
B246_PAYLOAD_SHA256: Sha256Digest = (
    "a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5"
)
B246_COMMIT: Literal["9271de6f30d1c16efc3efe2877ac159e62308553"] = (
    "9271de6f30d1c16efc3efe2877ac159e62308553"
)
PROOF_SHA256: Sha256Digest = "323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5"
PAYLOAD_SHA256: Sha256Digest = "b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61"
VERDICT: Literal["NORMAL_ENERGY_VARIATIONAL_THEOREM_PROVED_SAMPLED_CANDIDATE_NONDIRECTED"] = (
    "NORMAL_ENERGY_VARIATIONAL_THEOREM_PROVED_SAMPLED_CANDIDATE_NONDIRECTED"
)
ROOT = Path(__file__).resolve().parents[3]


class _B247Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B247Model):
    b233_source_sha256: Sha256Digest
    b246_source_sha256: Sha256Digest
    b246_report_sha256: Sha256Digest
    b246_payload_sha256: Sha256Digest
    b246_commit: Literal["9271de6f30d1c16efc3efe2877ac159e62308553"]
    proof_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        observed = (
            self.b233_source_sha256,
            self.b246_source_sha256,
            self.b246_report_sha256,
            self.b246_payload_sha256,
            self.b246_commit,
            self.proof_sha256,
        )
        expected = (
            B233_SOURCE_SHA256,
            B246_SOURCE_SHA256,
            B246_REPORT_SHA256,
            B246_PAYLOAD_SHA256,
            B246_COMMIT,
            PROOF_SHA256,
        )
        if observed != expected:
            raise ValueError("the B247 sealed dependency identities drifted")
        paths = (
            ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py",
            ROOT / "src/ns_persistence/certification/b246_energy_normalized_galerkin.py",
            ROOT / "research/runs/b246-energy-normalized-galerkin/b246-report.json",
            ROOT / "proofs/drafts/b247-normal-energy-variational.md",
        )
        if tuple(_sha256(path) for path in paths) != (
            self.b233_source_sha256,
            self.b246_source_sha256,
            self.b246_report_sha256,
            self.proof_sha256,
        ):
            raise ValueError("the B247 runtime dependency bytes drifted")
        if _sealed_b246_report().payload_sha256 != self.b246_payload_sha256:
            raise ValueError("B247 requires the sealed B246 payload")
        return self


class NormalEnergyVariationalTheorem(_B247Model):
    high_space: Literal["H_Q=Q*L2_0(T2;C)"]
    normalized_transport: Literal["T=D_Q^-1/2*Q*A_q*Q*D_Q^-1/2_and_T_star=-T"]
    normalized_source: Literal["f=D_Q^-1/2*K_from_the_eight_dimensional_low_space"]
    normal_operator: Literal["H=(beta*I-T)_star*(beta*I-T)=beta^2*I+T_star*T"]
    coercivity: Literal["H>=beta^2*I"]
    hermitian_inverse_identity: Literal["Herm((beta*I-T)^-1)=beta*H^-1"]
    feshbach_operator: Literal["F=beta*D_P-P*A_q*P+f_star*(beta*I-T)^-1*f"]
    low_low_transport: Literal["P*A_q*P_is_skew_adjoint_and_has_zero_Hermitian_part"]
    feshbach_identity: Literal["Herm(F)=beta*(D_P+f_star*H^-1*f)"]
    trial_metric: Literal["M_V=V_star*H*V=beta^2*V_star*V+(T*V)_star*(T*V)"]
    finite_lower_bound: Literal[
        "L_V=beta*(D_P+(V_star*f)_star*M_V^-1*(V_star*f))<=Herm(F)_in_Loewner_order"
    ]
    nesting_monotonicity: Literal[
        "range(V)_subset_range(W)_implies_L_V<=L_W<=Herm(F)_in_Loewner_order"
    ]
    normal_residual: Literal["R_V=f-H*V*M_V^-1*V_star*f"]
    residual_gap: Literal["f_star*H^-1*f-(V_star*f)_star*M_V^-1*(V_star*f)=R_V_star*H^-1*R_V"]
    targeted_residual: Literal["r=f*c-beta^2*v+T*(T*v)_for_v=V*M_V^-1*V_star*f*c"]
    finite_action_data: Literal["V_star*V_(T*V)_star*(T*V)_and_V_star*f_only"]
    directed_promotion_gate: Literal[
        "directed_L_V>=mu*I_with_mu>0_implies_exact_F_and_B233_full_adjoint_are_invertible"
    ]
    full_high_to_high_tail_norm_required: Literal[False]
    exact_theorem_proved: Literal[True]


class NaiveGalerkinCounterexample(_B247Model):
    role: Literal["exact_rational_false_naive_galerkin_and_residual_sign_sentinel"]
    beta: b227.ExactRational
    transport_rows: tuple[tuple[b227.ExactRational, b227.ExactRational], ...]
    source: tuple[b227.ExactRational, b227.ExactRational]
    first_trial: tuple[b227.ExactRational, b227.ExactRational]
    normal_rows: tuple[tuple[b227.ExactRational, b227.ExactRational], ...]
    naive_first_correction: b227.ExactRational
    naive_full_correction: b227.ExactRational
    variational_first_correction: b227.ExactRational
    variational_full_correction: b227.ExactRational
    optimized_first_response: tuple[b227.ExactRational, b227.ExactRational]
    correct_normal_residual: tuple[b227.ExactRational, b227.ExactRational]
    wrong_sign_residual: tuple[b227.ExactRational, b227.ExactRational]
    exact_residual_gap: b227.ExactRational
    low_term: b227.ExactRational
    false_naive_lower_value: b227.ExactRational
    exact_lower_value: b227.ExactRational

    @model_validator(mode="after")
    def identities_reconstruct(self: Self) -> Self:
        beta = self.beta.as_fraction()
        transport = _fraction_matrix(self.transport_rows)
        source = _fraction_vector(self.source)
        trial = _fraction_vector(self.first_trial)
        if beta != 1:
            raise ValueError("the B247 exact beta drifted")
        if transport != ((Fraction(0), Fraction(-2)), (Fraction(2), Fraction(0))):
            raise ValueError("the B247 exact skew transport drifted")
        if source != (Fraction(1), Fraction(1)) or trial != (Fraction(1), Fraction(0)):
            raise ValueError("the B247 exact source or first trial drifted")
        if _matrix_transpose(transport) != _matrix_scale(transport, Fraction(-1)):
            raise ValueError("the B247 exact transport is not skew")

        identity = _scaled_identity(beta)
        normal = _matrix_multiply(
            _matrix_add(identity, transport),
            _matrix_subtract(identity, transport),
        )
        if normal != _fraction_matrix(self.normal_rows) or normal != _scaled_identity(Fraction(5)):
            raise ValueError("the B247 exact normal operator drifted")

        first_projected_transport = _dot(trial, _matrix_vector(transport, trial))
        naive_first = _dot(trial, source) ** 2 / (beta - first_projected_transport)
        full_resolvent = _solve_two_by_two(_matrix_subtract(identity, transport), source)
        naive_full = _dot(source, full_resolvent)
        first_metric = _dot(trial, _matrix_vector(normal, trial))
        variational_first = beta * _dot(trial, source) ** 2 / first_metric
        variational_full = beta * _dot(source, _solve_two_by_two(normal, source))
        if (
            naive_first != self.naive_first_correction.as_fraction()
            or naive_full != self.naive_full_correction.as_fraction()
            or variational_first != self.variational_first_correction.as_fraction()
            or variational_full != self.variational_full_correction.as_fraction()
        ):
            raise ValueError("the B247 exact Galerkin corrections drifted")

        response = _vector_scale(trial, _dot(trial, source) / first_metric)
        transport_response = _matrix_vector(transport, response)
        second_transport_response = _matrix_vector(transport, transport_response)
        correct_residual = _vector_add(
            _vector_subtract(source, _vector_scale(response, beta**2)),
            second_transport_response,
        )
        wrong_residual = _vector_subtract(
            _vector_subtract(source, _vector_scale(response, beta**2)),
            second_transport_response,
        )
        if response != _fraction_vector(self.optimized_first_response):
            raise ValueError("the B247 exact trial response drifted")
        if correct_residual != _fraction_vector(self.correct_normal_residual):
            raise ValueError("the B247 correct residual sign drifted")
        if wrong_residual != _fraction_vector(self.wrong_sign_residual):
            raise ValueError("the B247 wrong-sign sentinel drifted")
        if _dot(trial, correct_residual) != 0 or _dot(trial, wrong_residual) == 0:
            raise ValueError("the B247 normal-equation orthogonality drifted")
        residual_gap = beta * _dot(
            correct_residual,
            _solve_two_by_two(normal, correct_residual),
        )
        if (
            residual_gap != self.exact_residual_gap.as_fraction()
            or variational_full - variational_first != residual_gap
        ):
            raise ValueError("the B247 exact residual-gap identity drifted")

        low_term = self.low_term.as_fraction()
        if (
            low_term + naive_first != self.false_naive_lower_value.as_fraction()
            or low_term + variational_full != self.exact_lower_value.as_fraction()
            or self.false_naive_lower_value.as_fraction() <= 0
            or self.exact_lower_value.as_fraction() >= 0
        ):
            raise ValueError("the B247 exact false-positivity sentinel drifted")
        return self


class TargetedScoutRow(_B247Model):
    trial_column_count: PositiveInteger
    minimum_lower_eigenvalue: FiniteFloat


class SampledCandidateBoundary(_B247Model):
    arithmetic: Literal["binary64_nondirected_unsealed_local_reconnaissance"]
    maximum_y_frequency: Literal[129]
    maximum_z_frequency: Literal[224]
    beta: b227.ExactRational
    initial_optimal_minimum: FiniteFloat
    primal_dual_basis_minimum: FiniteFloat
    source_enriched_minimum: FiniteFloat
    final_block_krylov_minimum: FiniteFloat
    targeted_rows: tuple[
        TargetedScoutRow,
        TargetedScoutRow,
        TargetedScoutRow,
        TargetedScoutRow,
        TargetedScoutRow,
        TargetedScoutRow,
    ]
    final_positive_margin: PositiveFloat
    wall_seconds: PositiveFloat
    user_cpu_seconds: PositiveFloat
    system_cpu_seconds: PositiveFloat
    maximum_resident_kib: PositiveInteger
    process_swap_count: NonnegativeInteger
    output_truncated_between_transport_actions: Literal[True]
    exterior_reentry_analytically_enclosed: Literal[False]
    normal_metric_directed: Literal[False]
    final_low_matrix_directed: Literal[False]
    numerical_replay_artifact_sealed: Literal[False]
    candidate_used_as_proof: Literal[False]

    @model_validator(mode="after")
    def candidate_scope_reconstructs(self: Self) -> Self:
        if self.beta.as_fraction() != Fraction(1, 100_000_000):
            raise ValueError("the B247 scout beta drifted")
        counts = tuple(row.trial_column_count for row in self.targeted_rows)
        minima = tuple(row.minimum_lower_eigenvalue for row in self.targeted_rows)
        if counts != (152, 153, 154, 155, 156, 157):
            raise ValueError("the B247 targeted column schedule drifted")
        if any(right <= left for left, right in pairwise(minima)):
            raise ValueError("the B247 sampled targeted minima are not strictly increasing")
        if minima[0] != self.final_block_krylov_minimum:
            raise ValueError("the B247 Krylov-to-targeted handoff drifted")
        if minima[-1] != self.final_positive_margin or minima[-1] <= 0.0:
            raise ValueError("the B247 final sampled candidate margin drifted")
        if self.process_swap_count != 0:
            raise ValueError("the B247 recorded scout unexpectedly used process swap")
        return self


class TruthBoundary(_B247Model):
    normal_energy_hermitian_identity_proved: Literal[True]
    finite_trial_loewner_lower_bound_proved: Literal[True]
    nested_trial_monotonicity_proved: Literal[True]
    exact_normal_residual_gap_proved: Literal[True]
    naive_first_order_galerkin_monotonicity_disproved: Literal[True]
    full_high_to_high_eta_required_by_b247_gate: Literal[False]
    unsealed_sampled_binary64_candidate_observed_positive: Literal[True]
    sampled_binary64_candidate_directed: Literal[False]
    exterior_reentry_enclosed: Literal[False]
    intended_profile_action_tails_directed: Literal[False]
    exact_current_profile_lower_matrix_positive: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B247Payload(_B247Model):
    dependencies: DependencyLedger
    theorem: NormalEnergyVariationalTheorem
    exact_counterexample: NaiveGalerkinCounterexample
    sampled_candidate: SampledCandidateBoundary
    truth: TruthBoundary

    @model_validator(mode="after")
    def identity_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B247 frozen payload identity drifted")
        return self


class B247NormalEnergyVariationalReport(_B247Model):
    schema_version: Literal["b247-normal-energy-variational-v1"]
    verdict: Literal["NORMAL_ENERGY_VARIATIONAL_THEOREM_PROVED_SAMPLED_CANDIDATE_NONDIRECTED"]
    payload: B247Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B247 report digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _sealed_b246_report() -> b246.B246EnergyNormalizedGalerkinReport:
    path = ROOT / "research/runs/b246-energy-normalized-galerkin/b246-report.json"
    return b246.B246EnergyNormalizedGalerkinReport.model_validate_json(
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
        raise ValueError("the B247 exact matrix must have two rows")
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


def _matrix_scale(matrix: ExactMatrix, scale: ExactScalar) -> ExactMatrix:
    return (
        (matrix[0][0] * scale, matrix[0][1] * scale),
        (matrix[1][0] * scale, matrix[1][1] * scale),
    )


def _matrix_transpose(matrix: ExactMatrix) -> ExactMatrix:
    return (matrix[0][0], matrix[1][0]), (matrix[0][1], matrix[1][1])


def _matrix_multiply(left: ExactMatrix, right: ExactMatrix) -> ExactMatrix:
    return (
        (
            left[0][0] * right[0][0] + left[0][1] * right[1][0],
            left[0][0] * right[0][1] + left[0][1] * right[1][1],
        ),
        (
            left[1][0] * right[0][0] + left[1][1] * right[1][0],
            left[1][0] * right[0][1] + left[1][1] * right[1][1],
        ),
    )


def _matrix_vector(matrix: ExactMatrix, vector: ExactVector) -> ExactVector:
    return (
        matrix[0][0] * vector[0] + matrix[0][1] * vector[1],
        matrix[1][0] * vector[0] + matrix[1][1] * vector[1],
    )


def _vector_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return left[0] + right[0], left[1] + right[1]


def _vector_subtract(left: ExactVector, right: ExactVector) -> ExactVector:
    return left[0] - right[0], left[1] - right[1]


def _vector_scale(vector: ExactVector, scale: ExactScalar) -> ExactVector:
    return vector[0] * scale, vector[1] * scale


def _dot(left: ExactVector, right: ExactVector) -> ExactScalar:
    return left[0] * right[0] + left[1] * right[1]


def _solve_two_by_two(matrix: ExactMatrix, right: ExactVector) -> ExactVector:
    determinant = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    if determinant == 0:
        raise ArithmeticError("the B247 exact demonstrator matrix is singular")
    return (
        (matrix[1][1] * right[0] - matrix[0][1] * right[1]) / determinant,
        (-matrix[1][0] * right[0] + matrix[0][0] * right[1]) / determinant,
    )


def _exact(value: ExactScalar | int) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(Fraction(value))


def _payload_fields() -> tuple[
    DependencyLedger,
    NormalEnergyVariationalTheorem,
    NaiveGalerkinCounterexample,
    SampledCandidateBoundary,
    TruthBoundary,
]:
    theorem = NormalEnergyVariationalTheorem(
        high_space="H_Q=Q*L2_0(T2;C)",
        normalized_transport="T=D_Q^-1/2*Q*A_q*Q*D_Q^-1/2_and_T_star=-T",
        normalized_source="f=D_Q^-1/2*K_from_the_eight_dimensional_low_space",
        normal_operator="H=(beta*I-T)_star*(beta*I-T)=beta^2*I+T_star*T",
        coercivity="H>=beta^2*I",
        hermitian_inverse_identity="Herm((beta*I-T)^-1)=beta*H^-1",
        feshbach_operator="F=beta*D_P-P*A_q*P+f_star*(beta*I-T)^-1*f",
        low_low_transport="P*A_q*P_is_skew_adjoint_and_has_zero_Hermitian_part",
        feshbach_identity="Herm(F)=beta*(D_P+f_star*H^-1*f)",
        trial_metric="M_V=V_star*H*V=beta^2*V_star*V+(T*V)_star*(T*V)",
        finite_lower_bound=(
            "L_V=beta*(D_P+(V_star*f)_star*M_V^-1*(V_star*f))<=Herm(F)_in_Loewner_order"
        ),
        nesting_monotonicity=(
            "range(V)_subset_range(W)_implies_L_V<=L_W<=Herm(F)_in_Loewner_order"
        ),
        normal_residual="R_V=f-H*V*M_V^-1*V_star*f",
        residual_gap=("f_star*H^-1*f-(V_star*f)_star*M_V^-1*(V_star*f)=R_V_star*H^-1*R_V"),
        targeted_residual="r=f*c-beta^2*v+T*(T*v)_for_v=V*M_V^-1*V_star*f*c",
        finite_action_data="V_star*V_(T*V)_star*(T*V)_and_V_star*f_only",
        directed_promotion_gate=(
            "directed_L_V>=mu*I_with_mu>0_implies_exact_F_and_B233_full_adjoint_are_invertible"
        ),
        full_high_to_high_tail_norm_required=False,
        exact_theorem_proved=True,
    )
    counterexample = NaiveGalerkinCounterexample(
        role="exact_rational_false_naive_galerkin_and_residual_sign_sentinel",
        beta=_exact(1),
        transport_rows=((_exact(0), _exact(-2)), (_exact(2), _exact(0))),
        source=(_exact(1), _exact(1)),
        first_trial=(_exact(1), _exact(0)),
        normal_rows=((_exact(5), _exact(0)), (_exact(0), _exact(5))),
        naive_first_correction=_exact(1),
        naive_full_correction=_exact(Fraction(2, 5)),
        variational_first_correction=_exact(Fraction(1, 5)),
        variational_full_correction=_exact(Fraction(2, 5)),
        optimized_first_response=(_exact(Fraction(1, 5)), _exact(0)),
        correct_normal_residual=(_exact(0), _exact(1)),
        wrong_sign_residual=(_exact(Fraction(8, 5)), _exact(1)),
        exact_residual_gap=_exact(Fraction(1, 5)),
        low_term=_exact(Fraction(-1, 2)),
        false_naive_lower_value=_exact(Fraction(1, 2)),
        exact_lower_value=_exact(Fraction(-1, 10)),
    )
    sampled_candidate = SampledCandidateBoundary(
        arithmetic="binary64_nondirected_unsealed_local_reconnaissance",
        maximum_y_frequency=129,
        maximum_z_frequency=224,
        beta=_exact(Fraction(1, 100_000_000)),
        initial_optimal_minimum=-9.88049221e-9,
        primal_dual_basis_minimum=-9.61994456e-9,
        source_enriched_minimum=-9.30994722e-9,
        final_block_krylov_minimum=-3.58672274e-9,
        targeted_rows=(
            TargetedScoutRow(
                trial_column_count=152,
                minimum_lower_eigenvalue=-3.58672274e-9,
            ),
            TargetedScoutRow(
                trial_column_count=153,
                minimum_lower_eigenvalue=-2.74763272e-9,
            ),
            TargetedScoutRow(
                trial_column_count=154,
                minimum_lower_eigenvalue=-1.94023735e-9,
            ),
            TargetedScoutRow(
                trial_column_count=155,
                minimum_lower_eigenvalue=-1.14505948e-9,
            ),
            TargetedScoutRow(
                trial_column_count=156,
                minimum_lower_eigenvalue=-4.56190991e-10,
            ),
            TargetedScoutRow(
                trial_column_count=157,
                minimum_lower_eigenvalue=1.39342520e-10,
            ),
        ),
        final_positive_margin=1.39342520e-10,
        wall_seconds=291.13,
        user_cpu_seconds=1857.72,
        system_cpu_seconds=41.58,
        maximum_resident_kib=56_037_468,
        process_swap_count=0,
        output_truncated_between_transport_actions=True,
        exterior_reentry_analytically_enclosed=False,
        normal_metric_directed=False,
        final_low_matrix_directed=False,
        numerical_replay_artifact_sealed=False,
        candidate_used_as_proof=False,
    )
    truth = TruthBoundary(
        normal_energy_hermitian_identity_proved=True,
        finite_trial_loewner_lower_bound_proved=True,
        nested_trial_monotonicity_proved=True,
        exact_normal_residual_gap_proved=True,
        naive_first_order_galerkin_monotonicity_disproved=True,
        full_high_to_high_eta_required_by_b247_gate=False,
        unsealed_sampled_binary64_candidate_observed_positive=True,
        sampled_binary64_candidate_directed=False,
        exterior_reentry_enclosed=False,
        intended_profile_action_tails_directed=False,
        exact_current_profile_lower_matrix_positive=False,
        current_adjoint_kernel_decided=False,
        external_source_compatibility_decided=False,
        stationary_root_constructed=False,
        trajectory_controlled=False,
        navier_stokes_regularity_proved=False,
        clay_problem_solved=False,
        literature_novelty_claimed=False,
    )
    dependencies = DependencyLedger(
        b233_source_sha256=B233_SOURCE_SHA256,
        b246_source_sha256=B246_SOURCE_SHA256,
        b246_report_sha256=B246_REPORT_SHA256,
        b246_payload_sha256=B246_PAYLOAD_SHA256,
        b246_commit=B246_COMMIT,
        proof_sha256=PROOF_SHA256,
    )
    return dependencies, theorem, counterexample, sampled_candidate, truth


def build_b247_normal_energy_variational() -> B247NormalEnergyVariationalReport:
    dependencies, theorem, counterexample, sampled_candidate, truth = _payload_fields()
    payload = B247Payload(
        dependencies=dependencies,
        theorem=theorem,
        exact_counterexample=counterexample,
        sampled_candidate=sampled_candidate,
        truth=truth,
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B247NormalEnergyVariationalReport(
        schema_version="b247-normal-energy-variational-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = build_b247_normal_energy_variational()
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
