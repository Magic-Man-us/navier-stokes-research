from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import pressure_riccati_depletion_no_go as riccati
from ns_persistence.certification import quartic_strain_pressure_coercivity_no_go as quartic

type ExactScalar = Fraction
type GaussianRational = riccati.GaussianRational
type ExactVector = riccati.ExactVector
type ExactMatrix = riccati.ExactMatrix
type Mode = riccati.Mode
type ScalarField = riccati.ScalarField
type VectorField = riccati.VectorField
type MatrixField = riccati.MatrixField
type Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
type ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]
type EvidenceRole = Literal[
    "python_source",
    "pressure_source_certificate",
    "pressure_source_summary",
    "quartic_source_certificate",
    "quartic_source_summary",
    "proof",
    "research_record",
    "python_design",
    "python_findings",
    "evidence_readme",
    "certificate",
    "test",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]

ZERO = riccati.ZERO
MINUS_I: GaussianRational = (Fraction(), Fraction(-1))
PLUS_I: GaussianRational = (Fraction(), Fraction(1))
PRESSURE_SOURCE_SHA256: Sha256Digest = (
    "bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67"
)
QUARTIC_SOURCE_SHA256: Sha256Digest = (
    "5c592ea369fbcc383507f5109140e3a312ae6e15c232a0fdb2cfb4a55ce733bf"
)
EXPECTED_Q_FIELD_SHA256: Sha256Digest = (
    "9896cb9a4e05f0f19c7de1abe9a16e3d185e2b430e93a23c2fdab98f5b4abc01"
)
EXPECTED_HDEV_FIELD_SHA256: Sha256Digest = (
    "440251847d3a20a70f83fd23a0a9cb840356c2808aa8406ef82f55b102f48900"
)
PRESSURE_SOURCE_CERTIFICATE_PATH = (
    "research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go.json"
)
PRESSURE_SOURCE_SUMMARY_PATH = (
    "research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go-summary.json"
)
QUARTIC_SOURCE_CERTIFICATE_PATH = (
    "research/runs/quartic-strain-pressure-coercivity-no-go/"
    "quartic-strain-pressure-coercivity-no-go.json"
)
QUARTIC_SOURCE_SUMMARY_PATH = (
    "research/runs/quartic-strain-pressure-coercivity-no-go/"
    "quartic-strain-pressure-coercivity-no-go-summary.json"
)
CERTIFICATE_PATH = (
    "research/runs/pressure-hessian-maximum-strain-discriminator/"
    "pressure-hessian-maximum-strain-discriminator.json"
)
SUMMARY_PATH = (
    "research/runs/pressure-hessian-maximum-strain-discriminator/"
    "pressure-hessian-maximum-strain-discriminator-summary.json"
)
SOURCE_DEPENDENCY_PATHS: tuple[str, ...] = tuple(
    dict.fromkeys(
        (
            PRESSURE_SOURCE_SUMMARY_PATH,
            *(path for _, path in riccati.EXPECTED_EVIDENCE_ARTIFACTS),
            QUARTIC_SOURCE_SUMMARY_PATH,
            *(path for _, path in quartic.EXPECTED_EVIDENCE_ARTIFACTS),
        )
    )
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/pressure_hessian_maximum_strain_discriminator.py",
    ),
    ("pressure_source_certificate", PRESSURE_SOURCE_CERTIFICATE_PATH),
    ("pressure_source_summary", PRESSURE_SOURCE_SUMMARY_PATH),
    ("quartic_source_certificate", QUARTIC_SOURCE_CERTIFICATE_PATH),
    ("quartic_source_summary", QUARTIC_SOURCE_SUMMARY_PATH),
    ("proof", "proofs/pressure-hessian-maximum-strain-discriminator.md"),
    ("research_record", "research/pressure-hessian-maximum-strain-discriminator.md"),
    (
        "python_design",
        "research/pressure-hessian-maximum-strain-discriminator-python-design.md",
    ),
    (
        "python_findings",
        "research/pressure-hessian-maximum-strain-discriminator-python-findings.md",
    ),
    ("evidence_readme", "research/runs/pressure-hessian-maximum-strain-discriminator/README.md"),
    ("certificate", CERTIFICATE_PATH),
    ("test", "tests/test_pressure_hessian_maximum_strain_discriminator.py"),
)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "pressure_closure",
    "material_invariants",
    "maximum_strain",
    "shear_guard",
    "conditional_continuation",
    "truth_boundary",
)


class _DiscriminatorModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ExactRational(_DiscriminatorModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: ExactScalar) -> Self:
        if not isinstance(value, Fraction):
            raise ValueError("exact rational source must be a Fraction")
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class SourceAuthentication(_DiscriminatorModel):
    pressure_source_schema: Literal["pressure-riccati-depletion-no-go-v1"]
    pressure_source_mathematical_sha256: Sha256Digest
    pressure_source_summary_required: Literal[True]
    pressure_source_transitive_closure_required: Literal[True]
    quartic_source_schema: Literal["quartic-strain-pressure-coercivity-no-go-v1"]
    quartic_source_mathematical_sha256: Sha256Digest
    quartic_source_summary_required: Literal[True]
    quartic_source_transitive_closure_required: Literal[True]

    @model_validator(mode="after")
    def authenticated_sources(self) -> Self:
        pressure = _authenticated_pressure_source()
        source_quartic = _authenticated_quartic_source()
        if (
            self.pressure_source_mathematical_sha256 != PRESSURE_SOURCE_SHA256
            or pressure.mathematical_sha256 != self.pressure_source_mathematical_sha256
        ):
            raise ValueError("pressure Riccati source changed")
        if (
            self.quartic_source_mathematical_sha256 != QUARTIC_SOURCE_SHA256
            or source_quartic.mathematical_sha256 != self.quartic_source_mathematical_sha256
        ):
            raise ValueError("quartic pressure source changed")
        if not (
            pressure.source.divergence_free
            and pressure.source.smooth_trigonometric_polynomial
            and source_quartic.identity.exact_f4_identity_certified
        ):
            raise ValueError("authenticated pressure source truth changed")
        return self


class PressureClosureCertificate(_DiscriminatorModel):
    gradient_convention: Literal["A_ij=partial_j(u_i)"]
    q_definition: Literal["Q=-trace(A^2)/2"]
    pressure_poisson: Literal["Delta(p)=2*Q"]
    hdev_definition: Literal["Hdev=2*(Hessian*Delta^-1-I/3)*Q"]
    hessian_decomposition: Literal["Hessian(p)=Hdev+(2*Q/3)*I"]
    signed_source_modes: Literal[6]
    positive_source_modes: Literal["(1,0,0);(0,1,0);(1,0,1)"]
    positive_source_coefficients: Literal["(0,-i,-i);(-i,0,-i);(-i,-i,i)"]
    source_derivation: Literal[
        "phase_rotate_first_two_quartic_modes_by_i_and_retain_fifth_quartic_mode"
    ]
    source_lattice_rank: Literal[3]
    determinant_witness: Literal[1]
    source_vanishes_at_origin: Literal[True]
    q_zero_mode: ExactRational
    q_support_count: PositiveInteger
    q_field_sha256: Sha256Digest
    hdev_support_count: PositiveInteger
    hdev_field_sha256: Sha256Digest
    laplacian_p_equals_two_q: Literal[True]
    hdev_symmetric_trace_free_mean_zero: Literal[True]
    hdev_structured_row_curl: Literal[
        "partial_k(Hdev_ij)-partial_j(Hdev_ik)=(2/3)*(delta_ik*partial_j(Q)-delta_ij*partial_k(Q))"
    ]
    hdev_divergence: Literal["partial_j(Hdev_ij)=(4/3)*partial_i(Q)"]
    full_hessian_row_curl_free: Literal[True]
    closure_residual_support_count: Literal[0]

    @model_validator(mode="after")
    def exact_pressure_closure(self) -> Self:
        exact = _reconstruct_exact_values()
        observed = (
            self.q_zero_mode.as_fraction(),
            self.q_support_count,
            self.q_field_sha256,
            self.hdev_support_count,
            self.hdev_field_sha256,
            self.closure_residual_support_count,
        )
        expected = (
            Fraction(),
            exact.q_support_count,
            exact.q_digest,
            exact.hdev_support_count,
            exact.hdev_digest,
            exact.closure_residual_count,
        )
        if observed != expected:
            raise ValueError("true pressure closure reconstruction changed")
        return self


class MaterialInvariantCertificate(_DiscriminatorModel):
    r_a_definition: Literal["R_A=-trace(A^3)/3"]
    q_material_identity: Literal["D_t(Q)=-3*R_A+S:Hdev-nu*trace(A*Delta(A))"]
    r_a_material_identity: Literal["D_t(R_A)=2*Q^2/3+(S^2+Omega^2):Hdev-nu*trace(A^2*Delta(A))"]
    viscous_q_contraction: Literal["-nu*trace(A*Delta(A))"]
    viscous_r_a_contraction: Literal["-nu*trace(A^2*Delta(A))"]
    discriminant_variable: Literal["V=4*Q^3+27*R_A^2"]
    discriminant_material_identity: Literal[
        "D_t(V)=12*Q^2*Pi+54*R_A*Xi-nu*[12*Q^2*trace(A*Delta(A))+54*R_A*trace(A^2*Delta(A))]"
    ]
    restricted_euler_cancellation: Literal["12*Q^2*(-3*R_A)+54*R_A*(2*Q^2/3)=0"]
    q_origin: ExactRational
    r_a_origin: ExactRational
    pi_origin: ExactRational
    xi_origin: ExactRational
    euler_q_material_origin: ExactRational
    euler_r_a_material_origin: ExactRational
    euler_v_material_origin: ExactRational
    q_viscous_trace_origin: ExactRational
    r_a_viscous_trace_origin: ExactRational
    direct_q_residual_support_count: Literal[0]
    direct_r_a_residual_support_count: Literal[0]
    restricted_euler_residual_support_count: Literal[0]
    full_v_residual_support_count: Literal[0]

    @model_validator(mode="after")
    def exact_material_invariants(self) -> Self:
        exact = _reconstruct_exact_values()
        observed = (
            self.q_origin.as_fraction(),
            self.r_a_origin.as_fraction(),
            self.pi_origin.as_fraction(),
            self.xi_origin.as_fraction(),
            self.euler_q_material_origin.as_fraction(),
            self.euler_r_a_material_origin.as_fraction(),
            self.euler_v_material_origin.as_fraction(),
            self.q_viscous_trace_origin.as_fraction(),
            self.r_a_viscous_trace_origin.as_fraction(),
            self.direct_q_residual_support_count,
            self.direct_r_a_residual_support_count,
            self.restricted_euler_residual_support_count,
            self.full_v_residual_support_count,
        )
        expected = (
            exact.q_origin,
            exact.r_a_origin,
            exact.pi_origin,
            exact.xi_origin,
            exact.euler_q_origin,
            exact.euler_r_a_origin,
            exact.euler_v_origin,
            exact.q_viscous_origin,
            exact.r_a_viscous_origin,
            exact.q_material_residual_count,
            exact.r_a_material_residual_count,
            exact.restricted_residual_count,
            exact.full_v_residual_count,
        )
        if observed != expected:
            raise ValueError("material invariant reconstruction changed")
        return self


class MaximumStrainCertificate(_DiscriminatorModel):
    x_definition: Literal["X=abs(S)^2/2"]
    complete_euler_source: Literal["B=-trace(S^3)-(1/4)*omega_transpose*S*omega"]
    pressure_alignment: Literal["Pi=S:Hdev"]
    exact_identity: Literal["D_t(X)=B-Pi+nu*Delta(X)-nu*abs(gradient(S))^2"]
    rotation_identity: Literal["Omega^2=(omega_tensor_omega-abs(omega)^2*I)/4"]
    exact_global_maximum_formula: Literal[
        "X=2*a^2+2*b^2+6*c^2+2*a*b+2*a*c+4*b*c<=18_for_a_b_c_in_[-1,1]"
    ]
    x_origin_global_maximum: ExactRational
    trace_s_cubed_origin: ExactRational
    strain_rotation_square_origin: ExactRational
    b_origin: ExactRational
    pressure_alignment_origin: ExactRational
    euler_material_x_origin: ExactRational
    viscous_material_x_origin: ExactRational
    direct_euler_residual_support_count: Literal[0]
    direct_viscous_residual_support_count: Literal[0]
    rotation_residual_support_count: Literal[0]
    exact_formula_residual_support_count: Literal[0]

    @model_validator(mode="after")
    def exact_maximum_strain_identity(self) -> Self:
        exact = _reconstruct_exact_values()
        observed = (
            self.x_origin_global_maximum.as_fraction(),
            self.trace_s_cubed_origin.as_fraction(),
            self.strain_rotation_square_origin.as_fraction(),
            self.b_origin.as_fraction(),
            self.pressure_alignment_origin.as_fraction(),
            self.euler_material_x_origin.as_fraction(),
            self.viscous_material_x_origin.as_fraction(),
            self.direct_euler_residual_support_count,
            self.direct_viscous_residual_support_count,
            self.rotation_residual_support_count,
            self.exact_formula_residual_support_count,
        )
        expected = (
            exact.x_origin,
            exact.trace_s_cubed_origin,
            exact.strain_rotation_origin,
            exact.b_origin,
            exact.pi_origin,
            exact.euler_x_origin,
            exact.viscous_x_origin,
            exact.x_euler_residual_count,
            exact.x_viscous_residual_count,
            exact.rotation_residual_count,
            exact.x_formula_residual_count,
        )
        if observed != expected:
            raise ValueError("maximum-strain reconstruction changed")
        return self


class ShearGuardCertificate(_DiscriminatorModel):
    field: Literal["u=(2*sin(y),0,0)"]
    signed_mode_count: Literal[2]
    gradient_at_y_zero: Literal["A_12=2_and_all_other_entries_zero"]
    nilpotent_gradient: Literal["A^2=0"]
    q: ExactRational
    r_a: ExactRational
    discriminant_v: ExactRational
    pressure_hessian_deviator: Literal["identically_zero"]
    x_maximum: ExactRational
    b_at_maximum: ExactRational
    pi_at_maximum: ExactRational
    gradient_s_at_maximum_squared: ExactRational
    laplacian_x_at_maximum: ExactRational
    material_x_at_maximum_for_nu_one: ExactRational
    pressure_ratio_defined: Literal[False]
    guard_conclusion: Literal[
        "large_strain_does_not_imply_pressure_depletion_or_danger_from_Q_R_A_or_V_alone"
    ]

    @model_validator(mode="after")
    def exact_shear_guard(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.q,
                self.r_a,
                self.discriminant_v,
                self.x_maximum,
                self.b_at_maximum,
                self.pi_at_maximum,
                self.gradient_s_at_maximum_squared,
                self.laplacian_x_at_maximum,
                self.material_x_at_maximum_for_nu_one,
            )
        )
        if observed != _reconstruct_shear_values():
            raise ValueError("nilpotent shear guard changed")
        return self


class ConditionalDiniOsgoodStatement(_DiscriminatorModel):
    trajectory_interval: Literal["u_is_smooth_on_its_maximal_interval_[0,T*)"]
    maximum: Literal["Y(t)=max_x_X(t,x)"]
    maximizing_set: Literal["M(t)={x:X(t,x)=Y(t)}"]
    phi_hypothesis: Literal[
        "Phi_is_positive_continuous_nondecreasing_and_integral_1^infinity_dy/Phi(y)=infinity"
    ]
    coefficient_hypothesis: Literal[
        "a_is_nonnegative_in_L1(0,T*)_and_its_bound_is_external_to_Y_and_the_target_norm"
    ]
    pressure_hypothesis: Literal[
        "max_over_all_x_in_M(t)_[B(t,x)-Pi(t,x)]_+<=a(t)*Phi(Y(t))_almost_everywhere"
    ]
    dini_consequence: Literal["Dini_plus(Y)<=a(t)*Phi(Y)"]
    osgood_consequence: Literal["Y_is_bounded_on_[0,T*)_if_T*_is_finite"]
    named_continuation_norm: Literal["L1_t_Linfinity_x_strain"]
    enstrophy_bridge: Literal["E_prime<=2*norm(S)_Linfinity*E"]
    continuation_conclusion_if_hypotheses_hold: Literal[True]
    maximum_dini_lemma_analytic_only: Literal[True]
    osgood_comparison_analytic_only: Literal[True]
    continuation_criterion_analytic_only: Literal[True]
    maximum_point_pressure_hypothesis_proved: Literal[False]


class TruthBoundary(_DiscriminatorModel):
    exact_finite_fourier_pressure_closure_replayed: Literal[True]
    structured_hdev_curl_and_divergence_replayed: Literal[True]
    full_pressure_hessian_row_curl_replayed: Literal[True]
    exact_material_q_r_a_v_identities_replayed: Literal[True]
    exact_maximum_strain_identity_replayed: Literal[True]
    exact_nilpotent_shear_guard_replayed: Literal[True]
    finite_fourier_prefilter_only: Literal[True]
    generic_continuum_maximizers_certified: Literal[False]
    all_data_maximum_point_pressure_inequality_proved: Literal[False]
    dini_osgood_hypotheses_proved_for_navier_stokes: Literal[False]
    actual_averaged_operator_defined: Literal[False]
    tao_filter_passed: Literal[False]
    named_continuation_norm_controlled_for_all_data: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    finite_time_blowup_proved: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["EXACT_TRUE_PRESSURE_MAXIMUM_STRAIN_PREFILTER_ONLY"]


class PressureHessianMaximumStrainPayload(_DiscriminatorModel):
    source: SourceAuthentication
    pressure_closure: PressureClosureCertificate
    material_invariants: MaterialInvariantCertificate
    maximum_strain: MaximumStrainCertificate
    shear_guard: ShearGuardCertificate
    conditional_continuation: ConditionalDiniOsgoodStatement
    truth_boundary: TruthBoundary


class PressureHessianMaximumStrainDiscriminator(PressureHessianMaximumStrainPayload):
    schema_version: Literal["pressure-hessian-maximum-strain-discriminator-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = PressureHessianMaximumStrainPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("pressure-Hessian discriminator mathematical digest mismatch")
        return self


class EvidenceArtifact(_DiscriminatorModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class PressureHessianMaximumStrainEvidenceSummary(_DiscriminatorModel):
    schema_version: Literal["pressure-hessian-maximum-strain-discriminator-summary-v1"]
    scope: Literal["exact_true_pressure_maximum_strain_prefilter_only"]
    artifacts: tuple[EvidenceArtifact, ...]
    mathematical_sha256: Sha256Digest
    conclusion: Literal[
        "true_pressure_closure_material_invariants_maximum_strain_identity_and_shear_guard_replayed"
    ]
    next_gate: Literal[
        "prove_a_noncircular_all_data_maximum_point_pressure_bound_and_freeze_an_actual_averaged_operator"
    ]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("pressure-Hessian discriminator artifact roles or paths drifted")
        return self


class _ExactReconstruction(_DiscriminatorModel):
    q_support_count: PositiveInteger
    q_digest: Sha256Digest
    hdev_support_count: PositiveInteger
    hdev_digest: Sha256Digest
    closure_residual_count: Literal[0]
    q_origin: ExactScalar
    r_a_origin: ExactScalar
    pi_origin: ExactScalar
    xi_origin: ExactScalar
    euler_q_origin: ExactScalar
    euler_r_a_origin: ExactScalar
    euler_v_origin: ExactScalar
    q_viscous_origin: ExactScalar
    r_a_viscous_origin: ExactScalar
    q_material_residual_count: Literal[0]
    r_a_material_residual_count: Literal[0]
    restricted_residual_count: Literal[0]
    full_v_residual_count: Literal[0]
    x_origin: ExactScalar
    trace_s_cubed_origin: ExactScalar
    strain_rotation_origin: ExactScalar
    b_origin: ExactScalar
    euler_x_origin: ExactScalar
    viscous_x_origin: ExactScalar
    x_euler_residual_count: Literal[0]
    x_viscous_residual_count: Literal[0]
    rotation_residual_count: Literal[0]
    x_formula_residual_count: Literal[0]


@cache
def _authenticated_pressure_source() -> riccati.PressureRiccatiDepletionNoGoCertificate:
    return riccati.build_pressure_riccati_depletion_no_go()


@cache
def _authenticated_quartic_source() -> quartic.QuarticStrainPressureCoercivityNoGoCertificate:
    return quartic.build_quartic_strain_pressure_coercivity_no_go()


def _scalar_add(left: ScalarField, right: ScalarField) -> ScalarField:
    result = dict(left)
    for mode, value in right.items():
        riccati._scalar_field_add(result, mode, value)
    return result


def _scalar_scale(field: ScalarField, scalar: ExactScalar) -> ScalarField:
    result: ScalarField = {}
    for mode, value in field.items():
        riccati._scalar_field_add(result, mode, riccati._gscale(value, scalar))
    return result


def _scalar_product(left: ScalarField, right: ScalarField) -> ScalarField:
    result: ScalarField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            riccati._scalar_field_add(
                result,
                riccati._mode_add(left_mode, right_mode),
                riccati._gmul(left_value, right_value),
            )
    return result


def _scalar_derivative(field: ScalarField, direction: SignedInteger) -> ScalarField:
    return {
        mode: riccati._gscale(riccati._gi(value), Fraction(mode[direction]))
        for mode, value in field.items()
        if mode[direction] != 0
    }


def _scalar_laplacian(field: ScalarField) -> ScalarField:
    return {
        mode: riccati._gscale(value, Fraction(-riccati._mode_norm_squared(mode)))
        for mode, value in field.items()
    }


def _matrix_scale(field: MatrixField, scalar: ExactScalar) -> MatrixField:
    result: MatrixField = {}
    for mode, matrix in field.items():
        scaled = tuple(tuple(riccati._gscale(value, scalar) for value in row) for row in matrix)
        riccati._matrix_field_add(result, mode, scaled)
    return result


def _matrix_add(left: MatrixField, right: MatrixField) -> MatrixField:
    result = dict(left)
    for mode, matrix in right.items():
        riccati._matrix_field_add(result, mode, matrix)
    return result


def _matrix_frobenius(left: MatrixField, right: MatrixField) -> ScalarField:
    result: ScalarField = {}
    for left_mode, left_matrix in left.items():
        for right_mode, right_matrix in right.items():
            value = ZERO
            for row in range(3):
                for column in range(3):
                    value = riccati._gadd(
                        value,
                        riccati._gmul(left_matrix[row][column], right_matrix[row][column]),
                    )
            riccati._scalar_field_add(result, riccati._mode_add(left_mode, right_mode), value)
    return result


def _matrix_trace(field: MatrixField) -> ScalarField:
    result: ScalarField = {}
    for mode, matrix in field.items():
        value = ZERO
        for index in range(3):
            value = riccati._gadd(value, matrix[index][index])
        riccati._scalar_field_add(result, mode, value)
    return result


def _matrix_trace_product(left: MatrixField, right: MatrixField) -> ScalarField:
    return _matrix_trace(riccati._matrix_product(left, right))


def _matrix_component(field: MatrixField, row: SignedInteger, column: SignedInteger) -> ScalarField:
    return {
        mode: matrix[row][column] for mode, matrix in field.items() if matrix[row][column] != ZERO
    }


def _diagonal_matrix(field: ScalarField, scalar: ExactScalar) -> MatrixField:
    result: MatrixField = {}
    for mode, value in field.items():
        result[mode] = tuple(
            tuple(riccati._gscale(value, scalar) if row == column else ZERO for column in range(3))
            for row in range(3)
        )
    return result


def _directional_scalar(field: VectorField, scalar: ScalarField) -> ScalarField:
    result: ScalarField = {}
    derivatives = tuple(_scalar_derivative(scalar, direction) for direction in range(3))
    for velocity_mode, velocity in field.items():
        for direction, derivative in enumerate(derivatives):
            for scalar_mode, value in derivative.items():
                riccati._scalar_field_add(
                    result,
                    riccati._mode_add(velocity_mode, scalar_mode),
                    riccati._gmul(velocity[direction], value),
                )
    return result


def _vector_matrix_vector(
    left: VectorField, matrix: MatrixField, right: VectorField
) -> ScalarField:
    result: ScalarField = {}
    for left_mode, left_vector in left.items():
        for matrix_mode, matrix_value in matrix.items():
            for right_mode, right_vector in right.items():
                value = ZERO
                for row in range(3):
                    for column in range(3):
                        value = riccati._gadd(
                            value,
                            riccati._gmul(
                                riccati._gmul(left_vector[row], matrix_value[row][column]),
                                right_vector[column],
                            ),
                        )
                output_mode = riccati._mode_add(
                    riccati._mode_add(left_mode, matrix_mode), right_mode
                )
                riccati._scalar_field_add(result, output_mode, value)
    return result


def _q_field(gradient: MatrixField) -> ScalarField:
    square = riccati._matrix_product(gradient, gradient)
    return _scalar_scale(_matrix_trace(square), Fraction(-1, 2))


def _r_a_field(gradient: MatrixField) -> ScalarField:
    square = riccati._matrix_product(gradient, gradient)
    return _scalar_scale(_matrix_trace(riccati._matrix_product(square, gradient)), Fraction(-1, 3))


def _directional_q(gradient: MatrixField, direction_gradient: MatrixField) -> ScalarField:
    return _scalar_scale(_matrix_trace_product(gradient, direction_gradient), Fraction(-1))


def _directional_r_a(gradient: MatrixField, direction_gradient: MatrixField) -> ScalarField:
    square = riccati._matrix_product(gradient, gradient)
    first = _matrix_trace(riccati._matrix_product(square, direction_gradient))
    second = _matrix_trace(
        riccati._matrix_product(riccati._matrix_product(gradient, direction_gradient), gradient)
    )
    third = _matrix_trace(riccati._matrix_product(direction_gradient, square))
    return _scalar_scale(_scalar_add(_scalar_add(first, second), third), Fraction(-1, 3))


def _deviatoric_hessian_from_q(q_field: ScalarField) -> MatrixField:
    result: MatrixField = {}
    for mode, value in q_field.items():
        if mode == (0, 0, 0):
            continue
        norm_squared = riccati._mode_norm_squared(mode)
        result[mode] = tuple(
            tuple(
                riccati._gscale(
                    value,
                    2
                    * (
                        Fraction(mode[row] * mode[column], norm_squared)
                        - (Fraction(1, 3) if row == column else Fraction())
                    ),
                )
                for column in range(3)
            )
            for row in range(3)
        )
    return result


def _field_digest(field: ScalarField | MatrixField) -> Sha256Digest:
    rows: list[object] = []
    for mode in sorted(field):
        value = field[mode]
        encoded: list[tuple[str, str]] = []
        if isinstance(value[0], Fraction):
            scalar_value = cast(GaussianRational, value)
            encoded.append((str(scalar_value[0]), str(scalar_value[1])))
        else:
            matrix_value = cast(ExactMatrix, value)
            encoded.extend(
                (str(component[0]), str(component[1]))
                for matrix_row in matrix_value
                for component in matrix_row
            )
        rows.append((mode, encoded))
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def _origin(field: ScalarField) -> ExactScalar:
    value = ZERO
    for coefficient in field.values():
        value = riccati._gadd(value, coefficient)
    if value[1] != 0:
        raise ValueError("origin evaluation acquired an imaginary part")
    return value[0]


def _source_field() -> VectorField:
    first = cast(
        ExactVector,
        tuple(riccati._gmul(PLUS_I, value) for value in quartic.POSITIVE_COEFFICIENTS[0]),
    )
    second = cast(
        ExactVector,
        tuple(riccati._gmul(PLUS_I, value) for value in quartic.POSITIVE_COEFFICIENTS[1]),
    )
    positives: tuple[tuple[Mode, ExactVector], ...] = (
        (quartic.POSITIVE_MODES[0], first),
        (quartic.POSITIVE_MODES[1], second),
        (quartic.POSITIVE_MODES[4], quartic.POSITIVE_COEFFICIENTS[4]),
    )
    field: VectorField = {}
    for mode, coefficient in positives:
        field[mode] = coefficient
        field[riccati._mode_negate(mode)] = riccati._vector_conjugate(coefficient)
    _validate_source_field(field)
    return field


def _validate_source_field(field: VectorField) -> None:
    if len(field) != 6 or (0, 0, 0) in field:
        raise ValueError("maximum-strain source support drifted")
    positive_modes = ((1, 0, 0), (0, 1, 0), (1, 0, 1))
    expected_modes = {*positive_modes, *(riccati._mode_negate(mode) for mode in positive_modes)}
    if set(field) != expected_modes:
        raise ValueError("maximum-strain source modes drifted")
    origin = [ZERO, ZERO, ZERO]
    for mode, coefficient in field.items():
        if field.get(riccati._mode_negate(mode)) != riccati._vector_conjugate(coefficient):
            raise ValueError("maximum-strain source lost Hermitian reality")
        dot = ZERO
        for component in range(3):
            dot = riccati._gadd(
                dot, riccati._gscale(coefficient[component], Fraction(mode[component]))
            )
            origin[component] = riccati._gadd(origin[component], coefficient[component])
        if dot != ZERO:
            raise ValueError("maximum-strain source lost transversality")
    if origin != [ZERO, ZERO, ZERO]:
        raise ValueError("maximum-strain source no longer vanishes at the origin")
    determinant = (
        positive_modes[0][0]
        * (
            positive_modes[1][1] * positive_modes[2][2]
            - positive_modes[1][2] * positive_modes[2][1]
        )
        - positive_modes[0][1]
        * (
            positive_modes[1][0] * positive_modes[2][2]
            - positive_modes[1][2] * positive_modes[2][0]
        )
        + positive_modes[0][2]
        * (
            positive_modes[1][0] * positive_modes[2][1]
            - positive_modes[1][1] * positive_modes[2][0]
        )
    )
    if determinant != 1:
        raise ValueError("maximum-strain source lattice rank changed")


def _closure_residual_count(
    field: VectorField, q_field: ScalarField, hdev: MatrixField
) -> SignedInteger:
    residuals: list[ScalarField | MatrixField] = []
    full_hessian = _matrix_add(hdev, _diagonal_matrix(q_field, Fraction(2, 3)))
    source = riccati._pressure_source(field)
    residuals.append(_scalar_add(source, _scalar_scale(q_field, Fraction(-2))))
    residuals.append(
        _matrix_add(full_hessian, _matrix_scale(riccati._pressure_hessian(field), Fraction(-1)))
    )
    residuals.append(_matrix_trace(hdev))
    for row in range(3):
        for column in range(3):
            residuals.append(
                _scalar_add(
                    _matrix_component(hdev, row, column),
                    _scalar_scale(_matrix_component(hdev, column, row), Fraction(-1)),
                )
            )
            for direction in range(3):
                structured_curl = _scalar_add(
                    _scalar_derivative(_matrix_component(hdev, row, column), direction),
                    _scalar_scale(
                        _scalar_derivative(_matrix_component(hdev, row, direction), column),
                        Fraction(-1),
                    ),
                )
                right = _scalar_add(
                    _scalar_scale(
                        _scalar_derivative(q_field, column),
                        Fraction(2, 3) if row == direction else Fraction(),
                    ),
                    _scalar_scale(
                        _scalar_derivative(q_field, direction),
                        Fraction(-2, 3) if row == column else Fraction(),
                    ),
                )
                residuals.append(_scalar_add(structured_curl, _scalar_scale(right, Fraction(-1))))
                residuals.append(
                    _scalar_add(
                        _scalar_derivative(_matrix_component(full_hessian, row, column), direction),
                        _scalar_scale(
                            _scalar_derivative(
                                _matrix_component(full_hessian, row, direction), column
                            ),
                            Fraction(-1),
                        ),
                    )
                )
        divergence: ScalarField = {}
        for column in range(3):
            divergence = _scalar_add(
                divergence,
                _scalar_derivative(_matrix_component(hdev, row, column), column),
            )
        residuals.append(
            _scalar_add(
                divergence,
                _scalar_scale(_scalar_derivative(q_field, row), Fraction(-4, 3)),
            )
        )
    if (0, 0, 0) in hdev:
        return 1
    return sum(len(residual) for residual in residuals)


def _gradient_square_sum(strain: MatrixField) -> ScalarField:
    result: ScalarField = {}
    for direction in range(3):
        derivative: MatrixField = {}
        for mode, matrix in strain.items():
            derivative[mode] = tuple(
                tuple(
                    riccati._gscale(riccati._gi(value), Fraction(mode[direction])) for value in row
                )
                for row in matrix
            )
        result = _scalar_add(result, _matrix_frobenius(derivative, derivative))
    return result


def _cosine_field(mode: Mode) -> ScalarField:
    coefficient: GaussianRational = (Fraction(1, 2), Fraction())
    return {mode: coefficient, riccati._mode_negate(mode): coefficient}


def _exact_x_formula() -> ScalarField:
    a = _cosine_field((1, 0, 0))
    b = _cosine_field((0, 1, 0))
    c = _cosine_field((1, 0, 1))
    result = _scalar_scale(_scalar_product(a, a), Fraction(2))
    result = _scalar_add(result, _scalar_scale(_scalar_product(b, b), Fraction(2)))
    result = _scalar_add(result, _scalar_scale(_scalar_product(c, c), Fraction(6)))
    result = _scalar_add(result, _scalar_scale(_scalar_product(a, b), Fraction(2)))
    result = _scalar_add(result, _scalar_scale(_scalar_product(a, c), Fraction(2)))
    return _scalar_add(result, _scalar_scale(_scalar_product(b, c), Fraction(4)))


def _omega_rotation_square(omega: VectorField) -> MatrixField:
    result: MatrixField = {}
    for left_mode, left in omega.items():
        for right_mode, right in omega.items():
            dot = ZERO
            for index in range(3):
                dot = riccati._gadd(dot, riccati._gmul(left[index], right[index]))
            matrix = tuple(
                tuple(
                    riccati._gscale(
                        riccati._gadd(
                            riccati._gmul(left[row], right[column]),
                            riccati._gneg(dot) if row == column else ZERO,
                        ),
                        Fraction(1, 4),
                    )
                    for column in range(3)
                )
                for row in range(3)
            )
            riccati._matrix_field_add(result, riccati._mode_add(left_mode, right_mode), matrix)
    return result


@cache
def _reconstruct_exact_values() -> _ExactReconstruction:
    field = _source_field()
    gradient = riccati._gradient(field)
    strain = riccati._strain(field)
    omega = riccati._curl(field)
    rotation = _matrix_add(gradient, _matrix_scale(strain, Fraction(-1)))
    q_field = _q_field(gradient)
    r_a = _r_a_field(gradient)
    hdev = _deviatoric_hessian_from_q(q_field)
    pi = _matrix_frobenius(strain, hdev)
    strain_square = riccati._matrix_product(strain, strain)
    rotation_square = riccati._matrix_product(rotation, rotation)
    strain_rotation = _matrix_frobenius(strain, rotation_square)
    xi = _matrix_frobenius(_matrix_add(strain_square, rotation_square), hdev)

    euler = riccati._euler_rhs(field)
    euler_gradient = riccati._gradient(euler)
    laplacian = riccati._laplacian_vector(field)
    laplacian_gradient = riccati._gradient(laplacian)
    q_euler_direct = _scalar_add(
        _directional_q(gradient, euler_gradient), _directional_scalar(field, q_field)
    )
    q_euler_formula = _scalar_add(_scalar_scale(r_a, Fraction(-3)), pi)
    q_viscous_trace = _scalar_scale(
        _matrix_trace_product(gradient, laplacian_gradient), Fraction(-1)
    )
    q_viscous_direct = _directional_q(gradient, laplacian_gradient)
    r_a_euler_direct = _scalar_add(
        _directional_r_a(gradient, euler_gradient), _directional_scalar(field, r_a)
    )
    r_a_euler_formula = _scalar_add(
        _scalar_scale(_scalar_product(q_field, q_field), Fraction(2, 3)), xi
    )
    gradient_square = riccati._matrix_product(gradient, gradient)
    r_a_viscous_trace = _scalar_scale(
        _matrix_trace_product(gradient_square, laplacian_gradient), Fraction(-1)
    )
    r_a_viscous_direct = _directional_r_a(gradient, laplacian_gradient)

    q_square = _scalar_product(q_field, q_field)
    restricted = _scalar_add(
        _scalar_scale(_scalar_product(q_square, r_a), Fraction(-36)),
        _scalar_scale(_scalar_product(r_a, q_square), Fraction(36)),
    )
    q_material_direct = _scalar_add(q_euler_direct, q_viscous_direct)
    r_a_material_direct = _scalar_add(r_a_euler_direct, r_a_viscous_direct)
    direct_v = _scalar_add(
        _scalar_scale(_scalar_product(q_square, q_material_direct), Fraction(12)),
        _scalar_scale(_scalar_product(r_a, r_a_material_direct), Fraction(54)),
    )
    formula_v = _scalar_add(
        _scalar_scale(_scalar_product(q_square, pi), Fraction(12)),
        _scalar_scale(_scalar_product(r_a, xi), Fraction(54)),
    )
    formula_v = _scalar_add(
        formula_v,
        _scalar_scale(_scalar_product(q_square, q_viscous_trace), Fraction(12)),
    )
    formula_v = _scalar_add(
        formula_v,
        _scalar_scale(_scalar_product(r_a, r_a_viscous_trace), Fraction(54)),
    )

    x_field = _scalar_scale(_matrix_frobenius(strain, strain), Fraction(1, 2))
    strain_cube_trace = _matrix_trace(riccati._matrix_product(strain_square, strain))
    b_field = _scalar_add(
        _scalar_scale(strain_cube_trace, Fraction(-1)),
        _scalar_scale(_vector_matrix_vector(omega, strain, omega), Fraction(-1, 4)),
    )
    x_euler_direct = _scalar_add(
        _matrix_frobenius(strain, riccati._strain(euler)),
        _directional_scalar(field, x_field),
    )
    x_euler_formula = _scalar_add(b_field, _scalar_scale(pi, Fraction(-1)))
    x_viscous_direct = _matrix_frobenius(strain, riccati._strain(laplacian))
    x_viscous_formula = _scalar_add(
        _scalar_laplacian(x_field), _scalar_scale(_gradient_square_sum(strain), Fraction(-1))
    )
    rotation_identity = _matrix_add(
        rotation_square, _matrix_scale(_omega_rotation_square(omega), Fraction(-1))
    )

    exact = _ExactReconstruction(
        q_support_count=len(q_field),
        q_digest=_field_digest(q_field),
        hdev_support_count=len(hdev),
        hdev_digest=_field_digest(hdev),
        closure_residual_count=cast(Literal[0], _closure_residual_count(field, q_field, hdev)),
        q_origin=_origin(q_field),
        r_a_origin=_origin(r_a),
        pi_origin=_origin(pi),
        xi_origin=_origin(xi),
        euler_q_origin=_origin(q_euler_direct),
        euler_r_a_origin=_origin(r_a_euler_direct),
        euler_v_origin=_origin(
            _scalar_add(
                _scalar_scale(_scalar_product(q_square, q_euler_direct), Fraction(12)),
                _scalar_scale(_scalar_product(r_a, r_a_euler_direct), Fraction(54)),
            )
        ),
        q_viscous_origin=_origin(q_viscous_trace),
        r_a_viscous_origin=_origin(r_a_viscous_trace),
        q_material_residual_count=cast(
            Literal[0],
            len(_scalar_add(q_euler_direct, _scalar_scale(q_euler_formula, Fraction(-1))))
            + len(_scalar_add(q_viscous_direct, _scalar_scale(q_viscous_trace, Fraction(-1)))),
        ),
        r_a_material_residual_count=cast(
            Literal[0],
            len(_scalar_add(r_a_euler_direct, _scalar_scale(r_a_euler_formula, Fraction(-1))))
            + len(_scalar_add(r_a_viscous_direct, _scalar_scale(r_a_viscous_trace, Fraction(-1)))),
        ),
        restricted_residual_count=cast(Literal[0], len(restricted)),
        full_v_residual_count=cast(
            Literal[0], len(_scalar_add(direct_v, _scalar_scale(formula_v, Fraction(-1))))
        ),
        x_origin=_origin(x_field),
        trace_s_cubed_origin=_origin(strain_cube_trace),
        strain_rotation_origin=_origin(strain_rotation),
        b_origin=_origin(b_field),
        euler_x_origin=_origin(x_euler_direct),
        viscous_x_origin=_origin(x_viscous_direct),
        x_euler_residual_count=cast(
            Literal[0],
            len(_scalar_add(x_euler_direct, _scalar_scale(x_euler_formula, Fraction(-1)))),
        ),
        x_viscous_residual_count=cast(
            Literal[0],
            len(_scalar_add(x_viscous_direct, _scalar_scale(x_viscous_formula, Fraction(-1)))),
        ),
        rotation_residual_count=cast(Literal[0], len(rotation_identity)),
        x_formula_residual_count=cast(
            Literal[0],
            len(_scalar_add(x_field, _scalar_scale(_exact_x_formula(), Fraction(-1)))),
        ),
    )
    expected_constants = (
        Fraction(-16),
        Fraction(-24),
        Fraction(-56, 3),
        Fraction(-256, 3),
        Fraction(160, 3),
        Fraction(256, 3),
        Fraction(53_248),
        Fraction(44),
        Fraction(96),
        Fraction(18),
        Fraction(66),
        Fraction(2),
        Fraction(-68),
        Fraction(-148, 3),
        Fraction(-54),
    )
    observed_constants = (
        exact.q_origin,
        exact.r_a_origin,
        exact.pi_origin,
        exact.xi_origin,
        exact.euler_q_origin,
        exact.euler_r_a_origin,
        exact.euler_v_origin,
        exact.q_viscous_origin,
        exact.r_a_viscous_origin,
        exact.x_origin,
        exact.trace_s_cubed_origin,
        exact.strain_rotation_origin,
        exact.b_origin,
        exact.euler_x_origin,
        exact.viscous_x_origin,
    )
    if observed_constants != expected_constants:
        raise ValueError("maximum-strain exact source constants changed")
    if exact.q_digest != EXPECTED_Q_FIELD_SHA256 or exact.hdev_digest != EXPECTED_HDEV_FIELD_SHA256:
        raise ValueError("maximum-strain exact field digest changed")
    return exact


def _shear_field() -> VectorField:
    positive: ExactVector = (MINUS_I, ZERO, ZERO)
    negative: ExactVector = (PLUS_I, ZERO, ZERO)
    return {(0, 1, 0): positive, (0, -1, 0): negative}


@cache
def _reconstruct_shear_values() -> tuple[ExactScalar, ...]:
    field = _shear_field()
    gradient = riccati._gradient(field)
    strain = riccati._strain(field)
    omega = riccati._curl(field)
    q_field = _q_field(gradient)
    r_a = _r_a_field(gradient)
    discriminant = _scalar_add(
        _scalar_scale(_scalar_product(_scalar_product(q_field, q_field), q_field), Fraction(4)),
        _scalar_scale(_scalar_product(r_a, r_a), Fraction(27)),
    )
    hdev = _deviatoric_hessian_from_q(q_field)
    x_field = _scalar_scale(_matrix_frobenius(strain, strain), Fraction(1, 2))
    b_field = _scalar_add(
        _scalar_scale(
            _matrix_trace(riccati._matrix_product(riccati._matrix_product(strain, strain), strain)),
            Fraction(-1),
        ),
        _scalar_scale(_vector_matrix_vector(omega, strain, omega), Fraction(-1, 4)),
    )
    pi = _matrix_frobenius(strain, hdev)
    gradient_square = _gradient_square_sum(strain)
    laplacian_x = _scalar_laplacian(x_field)
    material_x = _matrix_frobenius(strain, riccati._strain(riccati._laplacian_vector(field)))
    exact = (
        _origin(q_field),
        _origin(r_a),
        _origin(discriminant),
        _origin(x_field),
        _origin(b_field),
        _origin(pi),
        _origin(gradient_square),
        _origin(laplacian_x),
        _origin(material_x),
    )
    if exact != (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(1),
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(-2),
        Fraction(-2),
    ):
        raise ValueError("exact shear constants changed")
    return exact


def _exact(value: ExactScalar) -> ExactRational:
    return ExactRational.from_fraction(value)


def _build_payload() -> PressureHessianMaximumStrainPayload:
    exact = _reconstruct_exact_values()
    shear = tuple(_exact(value) for value in _reconstruct_shear_values())
    return PressureHessianMaximumStrainPayload(
        source=SourceAuthentication(
            pressure_source_schema="pressure-riccati-depletion-no-go-v1",
            pressure_source_mathematical_sha256=PRESSURE_SOURCE_SHA256,
            pressure_source_summary_required=True,
            pressure_source_transitive_closure_required=True,
            quartic_source_schema="quartic-strain-pressure-coercivity-no-go-v1",
            quartic_source_mathematical_sha256=QUARTIC_SOURCE_SHA256,
            quartic_source_summary_required=True,
            quartic_source_transitive_closure_required=True,
        ),
        pressure_closure=PressureClosureCertificate(
            gradient_convention="A_ij=partial_j(u_i)",
            q_definition="Q=-trace(A^2)/2",
            pressure_poisson="Delta(p)=2*Q",
            hdev_definition="Hdev=2*(Hessian*Delta^-1-I/3)*Q",
            hessian_decomposition="Hessian(p)=Hdev+(2*Q/3)*I",
            signed_source_modes=6,
            positive_source_modes="(1,0,0);(0,1,0);(1,0,1)",
            positive_source_coefficients="(0,-i,-i);(-i,0,-i);(-i,-i,i)",
            source_derivation=(
                "phase_rotate_first_two_quartic_modes_by_i_and_retain_fifth_quartic_mode"
            ),
            source_lattice_rank=3,
            determinant_witness=1,
            source_vanishes_at_origin=True,
            q_zero_mode=_exact(Fraction()),
            q_support_count=exact.q_support_count,
            q_field_sha256=exact.q_digest,
            hdev_support_count=exact.hdev_support_count,
            hdev_field_sha256=exact.hdev_digest,
            laplacian_p_equals_two_q=True,
            hdev_symmetric_trace_free_mean_zero=True,
            hdev_structured_row_curl=(
                "partial_k(Hdev_ij)-partial_j(Hdev_ik)=(2/3)*(delta_ik*partial_j(Q)-delta_ij*partial_k(Q))"
            ),
            hdev_divergence="partial_j(Hdev_ij)=(4/3)*partial_i(Q)",
            full_hessian_row_curl_free=True,
            closure_residual_support_count=0,
        ),
        material_invariants=MaterialInvariantCertificate(
            r_a_definition="R_A=-trace(A^3)/3",
            q_material_identity="D_t(Q)=-3*R_A+S:Hdev-nu*trace(A*Delta(A))",
            r_a_material_identity=("D_t(R_A)=2*Q^2/3+(S^2+Omega^2):Hdev-nu*trace(A^2*Delta(A))"),
            viscous_q_contraction="-nu*trace(A*Delta(A))",
            viscous_r_a_contraction="-nu*trace(A^2*Delta(A))",
            discriminant_variable="V=4*Q^3+27*R_A^2",
            discriminant_material_identity=(
                "D_t(V)=12*Q^2*Pi+54*R_A*Xi-nu*[12*Q^2*trace(A*Delta(A))+54*R_A*trace(A^2*Delta(A))]"
            ),
            restricted_euler_cancellation=("12*Q^2*(-3*R_A)+54*R_A*(2*Q^2/3)=0"),
            q_origin=_exact(exact.q_origin),
            r_a_origin=_exact(exact.r_a_origin),
            pi_origin=_exact(exact.pi_origin),
            xi_origin=_exact(exact.xi_origin),
            euler_q_material_origin=_exact(exact.euler_q_origin),
            euler_r_a_material_origin=_exact(exact.euler_r_a_origin),
            euler_v_material_origin=_exact(exact.euler_v_origin),
            q_viscous_trace_origin=_exact(exact.q_viscous_origin),
            r_a_viscous_trace_origin=_exact(exact.r_a_viscous_origin),
            direct_q_residual_support_count=0,
            direct_r_a_residual_support_count=0,
            restricted_euler_residual_support_count=0,
            full_v_residual_support_count=0,
        ),
        maximum_strain=MaximumStrainCertificate(
            x_definition="X=abs(S)^2/2",
            complete_euler_source="B=-trace(S^3)-(1/4)*omega_transpose*S*omega",
            pressure_alignment="Pi=S:Hdev",
            exact_identity="D_t(X)=B-Pi+nu*Delta(X)-nu*abs(gradient(S))^2",
            rotation_identity="Omega^2=(omega_tensor_omega-abs(omega)^2*I)/4",
            exact_global_maximum_formula=(
                "X=2*a^2+2*b^2+6*c^2+2*a*b+2*a*c+4*b*c<=18_for_a_b_c_in_[-1,1]"
            ),
            x_origin_global_maximum=_exact(exact.x_origin),
            trace_s_cubed_origin=_exact(exact.trace_s_cubed_origin),
            strain_rotation_square_origin=_exact(exact.strain_rotation_origin),
            b_origin=_exact(exact.b_origin),
            pressure_alignment_origin=_exact(exact.pi_origin),
            euler_material_x_origin=_exact(exact.euler_x_origin),
            viscous_material_x_origin=_exact(exact.viscous_x_origin),
            direct_euler_residual_support_count=0,
            direct_viscous_residual_support_count=0,
            rotation_residual_support_count=0,
            exact_formula_residual_support_count=0,
        ),
        shear_guard=ShearGuardCertificate(
            field="u=(2*sin(y),0,0)",
            signed_mode_count=2,
            gradient_at_y_zero="A_12=2_and_all_other_entries_zero",
            nilpotent_gradient="A^2=0",
            q=shear[0],
            r_a=shear[1],
            discriminant_v=shear[2],
            pressure_hessian_deviator="identically_zero",
            x_maximum=shear[3],
            b_at_maximum=shear[4],
            pi_at_maximum=shear[5],
            gradient_s_at_maximum_squared=shear[6],
            laplacian_x_at_maximum=shear[7],
            material_x_at_maximum_for_nu_one=shear[8],
            pressure_ratio_defined=False,
            guard_conclusion=(
                "large_strain_does_not_imply_pressure_depletion_or_danger_from_Q_R_A_or_V_alone"
            ),
        ),
        conditional_continuation=ConditionalDiniOsgoodStatement(
            trajectory_interval="u_is_smooth_on_its_maximal_interval_[0,T*)",
            maximum="Y(t)=max_x_X(t,x)",
            maximizing_set="M(t)={x:X(t,x)=Y(t)}",
            phi_hypothesis=(
                "Phi_is_positive_continuous_nondecreasing_and_integral_1^infinity_dy/Phi(y)=infinity"
            ),
            coefficient_hypothesis=(
                "a_is_nonnegative_in_L1(0,T*)_and_its_bound_is_external_to_Y_and_the_target_norm"
            ),
            pressure_hypothesis=(
                "max_over_all_x_in_M(t)_[B(t,x)-Pi(t,x)]_+<=a(t)*Phi(Y(t))_almost_everywhere"
            ),
            dini_consequence="Dini_plus(Y)<=a(t)*Phi(Y)",
            osgood_consequence="Y_is_bounded_on_[0,T*)_if_T*_is_finite",
            named_continuation_norm="L1_t_Linfinity_x_strain",
            enstrophy_bridge="E_prime<=2*norm(S)_Linfinity*E",
            continuation_conclusion_if_hypotheses_hold=True,
            maximum_dini_lemma_analytic_only=True,
            osgood_comparison_analytic_only=True,
            continuation_criterion_analytic_only=True,
            maximum_point_pressure_hypothesis_proved=False,
        ),
        truth_boundary=TruthBoundary(
            exact_finite_fourier_pressure_closure_replayed=True,
            structured_hdev_curl_and_divergence_replayed=True,
            full_pressure_hessian_row_curl_replayed=True,
            exact_material_q_r_a_v_identities_replayed=True,
            exact_maximum_strain_identity_replayed=True,
            exact_nilpotent_shear_guard_replayed=True,
            finite_fourier_prefilter_only=True,
            generic_continuum_maximizers_certified=False,
            all_data_maximum_point_pressure_inequality_proved=False,
            dini_osgood_hypotheses_proved_for_navier_stokes=False,
            actual_averaged_operator_defined=False,
            tao_filter_passed=False,
            named_continuation_norm_controlled_for_all_data=False,
            continuation_proved=False,
            global_regularity_proved=False,
            finite_time_blowup_proved=False,
            clay_problem_solved=False,
            novelty_claimed=False,
            verdict="EXACT_TRUE_PRESSURE_MAXIMUM_STRAIN_PREFILTER_ONLY",
        ),
    )


def mathematical_digest(payload: PressureHessianMaximumStrainPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_pressure_hessian_maximum_strain_discriminator() -> (
    PressureHessianMaximumStrainDiscriminator
):
    payload = _build_payload()
    return PressureHessianMaximumStrainDiscriminator(
        **payload.model_dump(),
        schema_version="pressure-hessian-maximum-strain-discriminator-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def _sha256_path(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_source_evidence(root: Path) -> None:
    pressure_path = root / PRESSURE_SOURCE_CERTIFICATE_PATH
    stored_pressure = riccati.PressureRiccatiDepletionNoGoCertificate.model_validate_json(
        pressure_path.read_text()
    )
    if stored_pressure != _authenticated_pressure_source():
        raise ValueError("stored pressure source does not match reconstruction")
    riccati.verify_pressure_riccati_evidence_summary(root, root / PRESSURE_SOURCE_SUMMARY_PATH)
    quartic_path = root / QUARTIC_SOURCE_CERTIFICATE_PATH
    stored_quartic = quartic.QuarticStrainPressureCoercivityNoGoCertificate.model_validate_json(
        quartic_path.read_text()
    )
    if stored_quartic != _authenticated_quartic_source():
        raise ValueError("stored quartic source does not match reconstruction")
    quartic.verify_quartic_strain_pressure_evidence_summary(
        root, root / QUARTIC_SOURCE_SUMMARY_PATH
    )


def build_pressure_hessian_maximum_strain_evidence_summary(
    root: Path,
) -> PressureHessianMaximumStrainEvidenceSummary:
    _verify_source_evidence(root)
    stored_certificate = PressureHessianMaximumStrainDiscriminator.model_validate_json(
        (root / CERTIFICATE_PATH).read_text()
    )
    if stored_certificate != build_pressure_hessian_maximum_strain_discriminator():
        raise ValueError("stored pressure-Hessian discriminator does not match reconstruction")
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256_path(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return PressureHessianMaximumStrainEvidenceSummary(
        schema_version="pressure-hessian-maximum-strain-discriminator-summary-v1",
        scope="exact_true_pressure_maximum_strain_prefilter_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        conclusion=(
            "true_pressure_closure_material_invariants_maximum_strain_identity_and_shear_guard_replayed"
        ),
        next_gate=(
            "prove_a_noncircular_all_data_maximum_point_pressure_bound_and_freeze_an_actual_averaged_operator"
        ),
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_pressure_hessian_maximum_strain_evidence_summary(
    root: Path, summary_path: Path
) -> PressureHessianMaximumStrainEvidenceSummary:
    stored = PressureHessianMaximumStrainEvidenceSummary.model_validate_json(
        summary_path.read_text()
    )
    rebuilt = build_pressure_hessian_maximum_strain_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("pressure-Hessian discriminator summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(
        build_pressure_hessian_maximum_strain_discriminator().model_dump_json(indent=2) + "\n"
    )


def _write_summary(root: Path, output: Path) -> None:
    output.write_text(
        build_pressure_hessian_maximum_strain_evidence_summary(root).model_dump_json(indent=2)
        + "\n"
    )


def main() -> SignedInteger:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("output", type=Path)
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("root", type=Path)
    verify_parser.add_argument("summary", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        _write_certificate(arguments.output)
    elif arguments.command == "summary":
        _write_summary(arguments.root, arguments.output)
    else:
        verify_pressure_hessian_maximum_strain_evidence_summary(arguments.root, arguments.summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
