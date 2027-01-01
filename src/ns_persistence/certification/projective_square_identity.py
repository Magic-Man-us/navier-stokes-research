from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
ArtifactIndex = Annotated[int, Strict(), Field(ge=0, le=5)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_PROJECTIVE_SQUARE_IDENTITY_AND_CONDITIONAL_CONTINUATION_ONLY"] = (
    "EXACT_PROJECTIVE_SQUARE_IDENTITY_AND_CONDITIONAL_CONTINUATION_ONLY"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/projective_square_identity.py",
    ),
    ("proof", "proofs/b201-projective-square-identity.md"),
    ("research_record", "research/b201-projective-square-identity.md"),
    ("evidence_readme", "research/runs/b201-projective-square-identity/README.md"),
    (
        "certificate",
        "research/runs/b201-projective-square-identity/b201-certificate.json",
    ),
    ("test", "tests/test_b201_projective_square_identity.py"),
)

WITNESS_ENSTROPHY = Fraction(2)
WITNESS_DISSIPATION = Fraction(10)
WITNESS_THIRD_STOKES = Fraction(34)
WITNESS_STRETCHING = Fraction(3)
WITNESS_NONLINEAR_PALINSTROPHY = Fraction(21, 2)
WITNESS_NORM_N = Fraction(17)
WITNESS_VISCOSITY = Fraction(2, 3)
WITNESS_X = Fraction(5, 2)
WITNESS_V = Fraction(9, 10)
WITNESS_C = Fraction(3, 5)
WITNESS_N_M = Fraction(3)
WITNESS_M_NORM = Fraction(9)
WITNESS_CENTERED_ACTION = Fraction(17, 20)
WITNESS_LOG_RATE = Fraction(-3, 5)
WITNESS_PHI_SPEED_SQUARED = Fraction(17, 4)
WITNESS_ALIGNMENT_NORM = Fraction(25)
WITNESS_ALIGNMENT_QUOTIENT = Fraction(15, 4)

SHELL_LOW = Fraction(1)
SHELL_HIGH = Fraction(4)
SATURATOR_P_START = Fraction(1, 4)
SATURATOR_P_END = Fraction(5, 6)
SATURATOR_X_START = Fraction(7, 4)
SATURATOR_X_END = Fraction(7, 2)
SATURATOR_RATE_COEFFICIENT = Fraction(6)
SATURATOR_ACTION_OVER_LOG = Fraction(1, 2)
SATURATOR_SPEED_OVER_LOG = Fraction(1, 2)
SATURATOR_Q_OVER_LOG = Fraction(2)

SHEAR_ENSTROPHY = Fraction(2)
SHEAR_DISSIPATION = Fraction(10)
SHEAR_THIRD_STOKES = Fraction(34)
SHEAR_X = Fraction(5, 2)
SHEAR_V = Fraction(9, 10)
SHEAR_SPEED_OVER_VISCOSITY_SQUARED = Fraction(9, 4)
SHEAR_K_DENSITY_OVER_VISCOSITY = Fraction(9, 10)
SHEAR_LOG_RATE_OVER_VISCOSITY = Fraction(-9, 5)
SHEAR_VARIANCE_DENSITY_OVER_VISCOSITY = Fraction(9, 10)


class _B201Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B201Model):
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
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class SettingLedger(_B201Model):
    equation: Literal["u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)"]
    domain: Literal["smooth_unforced_periodic_NSE_on_an_interval_where_E>0"]
    viscosity: Literal["nu>0"]
    pairings: Literal["physical_L2_inner_and_homogeneous_H1_inner_(f,g)_1=inner(f,Lg)"]
    moments: Literal[
        "H=inner(u,u)/2_E=inner(u,Lu)/2_D=inner(Lu,Lu)_Q3=inner(Lu,L2u)_"
        "S=inner(Lu,N)_T=inner(L2u,N)"
    ]
    centered_variables: Literal["x=D/(2E)_V=Q3/D-x_alpha=S/(2E)_n=N-alpha*u_m=Lu-x*u"]
    normalized_shape: Literal["phi=u/sqrt(2E)_with_norm_phi_H1_squared=1"]
    centered_action: Literal["A_c=inner(n,Ln)/(D*E)"]
    zero_branch: Literal[
        "E=0_is_excluded_from_phi_for_mean_zero_data_it_implies_u=0_otherwise_constant_"
        "harmonic_flows_require_separate_dispatch"
    ]


class PointwiseSquareIdentityLedger(_B201Model):
    normalized_derivative: Literal["phi_t=(n-nu*m)/sqrt(2E)"]
    tangent_vector: Literal["g=L*phi-x*phi=m/sqrt(2E)"]
    tangent_norm: Literal["norm_g_H1_squared=x*V"]
    pairings: Literal["inner(n,Ln)=D*E*A_c_inner(n,Lm)=T-x*S=D*C/2_inner(m,Lm)=D*V"]
    speed_identity: Literal["norm_phi_t_H1_squared=x*(E*A_c-nu*C+nu^2*V)"]
    square_identity: Literal["E*A_c/nu=2*d_log_x/dt+norm(n-2nu*m)_H1_squared/(nu*D)"]
    shape_square_identity: Literal["E*A_c/nu=2*d_log_x/dt+norm(phi_t-nu*g)_H1_squared/(nu*x)"]
    witness_enstrophy: ExactRational
    witness_dissipation: ExactRational
    witness_third_stokes: ExactRational
    witness_stretching: ExactRational
    witness_nonlinear_palinstrophy: ExactRational
    witness_n_norm: ExactRational
    witness_viscosity: ExactRational
    witness_x: ExactRational
    witness_v: ExactRational
    witness_c: ExactRational
    witness_n_m: ExactRational
    witness_m_norm: ExactRational
    witness_centered_action: ExactRational
    witness_log_rate: ExactRational
    witness_phi_speed_squared: ExactRational
    witness_alignment_norm: ExactRational
    witness_alignment_quotient: ExactRational

    @model_validator(mode="after")
    def exact_witness(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.witness_enstrophy,
                self.witness_dissipation,
                self.witness_third_stokes,
                self.witness_stretching,
                self.witness_nonlinear_palinstrophy,
                self.witness_n_norm,
                self.witness_viscosity,
                self.witness_x,
                self.witness_v,
                self.witness_c,
                self.witness_n_m,
                self.witness_m_norm,
                self.witness_centered_action,
                self.witness_log_rate,
                self.witness_phi_speed_squared,
                self.witness_alignment_norm,
                self.witness_alignment_quotient,
            )
        )
        if observed != exact_moment_witness():
            raise ValueError("B201 exact pointwise witness drifted")
        _validate_moment_witness()
        return self


class IntegratedIdentityLedger(_B201Model):
    projective_speed: Literal["K=integral_a^b_norm(phi_t)_H1_squared/(nu*x)_dt"]
    variance_action: Literal["A=nu*integral_a^b_V_dt"]
    centered_action: Literal["J=nu^-1*integral_a^b_E*A_c_dt"]
    alignment_defect: Literal["R=integral_a^b_norm(n-2nu*m)_H1_squared/(nu*D)_dt"]
    first_identity: Literal["J=K+log(x_b/x_a)+A"]
    completed_square: Literal["J=2*log(x_b/x_a)+R_with_R>=0"]
    upward_toll: Literal["x_b=q*x_a_q>1_implies_J>=2*log(q)"]
    equality_condition: Literal["J=2*log(q)_iff_n=2nu*m_almost_everywhere"]
    direct_endpoint: Literal["x(t)<=x(0)*exp(J_t/2)"]


class FisherComparisonLedger(_B201Model):
    parseval_convention: Literal[
        "u=sum_k_u_k_exp(ikx)_inner(f,g)=c_T*sum_k_Re(conj(f_k)*g_k)_c_T>0"
    ]
    stokes_eigenvalue: Literal["lambda_k_is_the_L_eigenvalue_of_mode_k"]
    probability: Literal["p_k=c_T*lambda_k*abs(u_k)^2/(2E)_and_sum_k_p_k=1"]
    centered_current: Literal["j_k=c_T*lambda_k*Re(conj(u_k)*n_k)/E_and_sum_k_j_k=inner(Lu,n)/E=0"]
    fisher_information: Literal["I_N=sum_(p_k>0)_j_k^2/p_k"]
    modewise_bound: Literal["j_k^2/p_k<=2*c_T*lambda_k*abs(n_k)^2/E_for_every_p_k>0"]
    summed_bound: Literal["I_N<=2*inner(n,Ln)/E=2*D*A_c=4*E*x*A_c"]
    pointwise_consequence: Literal["I_N/x<=4*E*A_c"]
    fisher_action: Literal["Fisher=(1/nu)*integral_I_N/x_dt"]
    integrated_consequence: Literal["Fisher<=4*J_so_finite_J_implies_finite_Fisher"]
    modewise_factor: Literal[2]
    final_factor: Literal[4]
    witness_two_d_centered_action: ExactRational
    witness_four_e_x_centered_action: ExactRational

    @model_validator(mode="after")
    def exact_constants(self) -> Self:
        two_d_centered_action = 2 * WITNESS_DISSIPATION * WITNESS_CENTERED_ACTION
        four_e_x_centered_action = 4 * WITNESS_ENSTROPHY * WITNESS_X * WITNESS_CENTERED_ACTION
        observed = (
            self.witness_two_d_centered_action.as_fraction(),
            self.witness_four_e_x_centered_action.as_fraction(),
        )
        if observed != (two_d_centered_action, four_e_x_centered_action):
            raise ValueError("B201 Fisher comparison constants drifted")
        if two_d_centered_action != four_e_x_centered_action or (
            WITNESS_DISSIPATION != 2 * WITNESS_ENSTROPHY * WITNESS_X
        ):
            raise ValueError("B201 Fisher comparison substitution failed")
        return self


class ContinuationLedger(_B201Model):
    hypothesis: Literal[
        "J_total=nu^-1*integral_0^Tstar_E*A_c_dt_is_finite_on_a_finite_maximal_smooth_interval"
    ]
    endpoint_control: Literal["sup_t_x(t)<=x(0)*exp(J_total/2)"]
    h1_control: Literal["E<=H*x<=H(0)*x_and_H1_is_bounded"]
    premise: Literal[
        "standard_periodic_strong_solution_blowup_alternative_bounded_H1_implies_continuation"
    ]
    conclusion: Literal["the_strong_solution_continues_past_Tstar"]
    relation_to_fisher: Literal[
        "self_contained_I_N/x<=4E*A_c_implies_Fisher<=4J_and_finite_J_implies_finite_Fisher"
    ]
    total_action_bound_proved: Literal[False]


class AbstractSharpnessLedger(_B201Model):
    path: Literal["phi=sqrt(1-p)*h_1+sqrt(p)*h_4_with_h_1_h_4_H1_orthonormal"]
    shell_eigenvalues: Literal["L*h_1=h_1_and_L*h_4=4*h_4"]
    centroid: Literal["x=1+3p"]
    variance: Literal["x*V=9p*(1-p)"]
    shape_speed: Literal["norm(phi_t)_H1_squared=p_t^2/(4p(1-p))"]
    evolution: Literal["p_t=6nu*p*(1-p)_so_phi_t=nu*(Lphi-xphi)"]
    p_start: ExactRational
    p_end: ExactRational
    x_start: ExactRational
    x_end: ExactRational
    rate_coefficient: ExactRational
    variance_action_over_log_q: ExactRational
    projective_speed_over_log_q: ExactRational
    geometric_q_over_log_q: ExactRational
    alignment_defect: ExactRational
    conclusion: Literal["coefficient_2_is_sharp_for_projective_Hilbert_geometry_alone"]
    nse_trajectory: Literal[False]

    @model_validator(mode="after")
    def exact_saturator(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.p_start,
                self.p_end,
                self.x_start,
                self.x_end,
                self.rate_coefficient,
                self.variance_action_over_log_q,
                self.projective_speed_over_log_q,
                self.geometric_q_over_log_q,
                self.alignment_defect,
            )
        )
        if observed != exact_abstract_sharpness_values():
            raise ValueError("B201 abstract sharpness ledger drifted")
        _validate_abstract_sharpness()
        return self


class ShearNoGoLedger(_B201Model):
    solution: Literal["u(t,z)=(2exp(-nu*t)cos(z)+exp(-4nu*t)cos(2z),0,0)"]
    equation_class: Literal["globally_smooth_periodic_NSE_shear_with_N=0"]
    normalization: Literal["normalized_(2pi)^-3_integral_pairing"]
    initial_enstrophy: ExactRational
    initial_dissipation: ExactRational
    initial_third_stokes: ExactRational
    initial_x: ExactRational
    initial_v: ExactRational
    speed_over_viscosity_squared: ExactRational
    projective_density_over_viscosity: ExactRational
    log_rate_over_viscosity: ExactRational
    variance_density_over_viscosity: ExactRational
    centered_action: ExactRational
    differential_identity_sum: ExactRational
    conclusion: Literal[
        "J_can_equal_zero_while_projective_speed_and_variance_action_are_positive_"
        "so_the_signed_log_endpoint_term_is_essential"
    ]

    @model_validator(mode="after")
    def exact_shear(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.initial_enstrophy,
                self.initial_dissipation,
                self.initial_third_stokes,
                self.initial_x,
                self.initial_v,
                self.speed_over_viscosity_squared,
                self.projective_density_over_viscosity,
                self.log_rate_over_viscosity,
                self.variance_density_over_viscosity,
                self.centered_action,
                self.differential_identity_sum,
            )
        )
        if observed != exact_shear_ledger_values():
            raise ValueError("B201 exact shear ledger drifted")
        _validate_shear()
        return self


class NormalizationScalingLedger(_B201Model):
    pairing_rescaling: Literal[
        "inner_to_c_inner_sends_E_to_cE_phi_to_c^-1/2phi_A_c_to_c^-1A_c_"
        "and_leaves_E*A_c_and_all_identities_invariant"
    ]
    raw_fourier: Literal[
        "physical_raw_Fourier_pairing_uses_c_T_in_E_D_Q3_S_T_and_there_is_no_missing_volume_factor"
    ]
    scaled_domain_map: Literal[
        "u_(nu,Lambda)=nu*Lambda*v(nu*Lambda^2*t,Lambda*x)_on_T_(2pi/Lambda)"
    ]
    scaled_domain_factors: Literal[
        "x,V:Lambda^2_C:nu*Lambda^2_A_c:Lambda_E*A_c:nu^2*Lambda^2_"
        "norm(phi_t)_H1^2:nu^2*Lambda^4_dt:(nu*Lambda^2)^-1"
    ]
    fixed_torus_integer_replication: Literal[
        "u_ell=ell*u(ell^2*t,ell*x)_integer_ell_sends_E:ell^4_D:ell^6_"
        "A_c:ell^-2_E*A_c:ell^2_dt:ell^-2"
    ]
    integrated_quantities: Literal["J_K_A_log_ratio_R_are_scale_invariant"]
    arbitrary_real_fixed_torus_replication_claimed: Literal[False]


class ResidualGapGateLedger(_B201Model):
    residual: Literal["R[a,b]=integral_a^b_norm(n-2nu*m)_H1_squared/(nu*D)_dt"]
    positive_gap_candidate: Literal[
        "R[a,b]>=delta*log(x_b/x_a)_for_every_upward_NSE_episode_and_some_delta>0"
    ]
    counterexample_gate: Literal[
        "construct_smooth_periodic_NSE_upward_episodes_with_R/log(x_b/x_a)_tending_to_zero"
    ]
    geometric_gap_excluded: Literal[True]
    nse_gap_resolved: Literal[False]


class TruthBoundary(_B201Model):
    exact_pointwise_square_identity_certified: Literal[True]
    exact_integrated_identity_certified: Literal[True]
    exact_two_log_upward_toll_certified: Literal[True]
    conditional_centered_action_continuation_certified: Literal[True]
    abstract_two_shell_geometric_saturator_certified: Literal[True]
    abstract_saturator_is_nse_trajectory: Literal[False]
    exact_decaying_nse_shear_no_go_certified: Literal[True]
    stronger_than_two_nse_toll_certified: Literal[False]
    total_centered_action_bound_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B201MathematicalPayload(_B201Model):
    setting: SettingLedger
    pointwise: PointwiseSquareIdentityLedger
    fisher_comparison: FisherComparisonLedger
    integrated: IntegratedIdentityLedger
    continuation: ContinuationLedger
    abstract_sharpness: AbstractSharpnessLedger
    shear_no_go: ShearNoGoLedger
    normalization_scaling: NormalizationScalingLedger
    residual_gap: ResidualGapGateLedger
    truth: TruthBoundary


class B201ProjectiveSquareIdentityCertificate(_B201Model):
    schema_version: Literal["b201-projective-square-identity-v2"]
    verdict: Literal["EXACT_PROJECTIVE_SQUARE_IDENTITY_AND_CONDITIONAL_CONTINUATION_ONLY"]
    mathematics: B201MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B201 mathematical digest drifted")
        return self


class EvidenceArtifact(_B201Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B201EvidenceSummary(_B201Model):
    schema_version: Literal["b201-projective-square-identity-summary-v2"]
    verdict: Literal["EXACT_PROJECTIVE_SQUARE_IDENTITY_AND_CONDITIONAL_CONTINUATION_ONLY"]
    mathematical_sha256: Sha256Digest
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]

    @model_validator(mode="after")
    def artifact_closure(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B201 evidence artifact roles or paths drifted")
        return self


def _rational(value: ExactScalar) -> ExactRational:
    return ExactRational.from_fraction(value)


def exact_moment_witness() -> tuple[Fraction, ...]:
    return (
        WITNESS_ENSTROPHY,
        WITNESS_DISSIPATION,
        WITNESS_THIRD_STOKES,
        WITNESS_STRETCHING,
        WITNESS_NONLINEAR_PALINSTROPHY,
        WITNESS_NORM_N,
        WITNESS_VISCOSITY,
        WITNESS_X,
        WITNESS_V,
        WITNESS_C,
        WITNESS_N_M,
        WITNESS_M_NORM,
        WITNESS_CENTERED_ACTION,
        WITNESS_LOG_RATE,
        WITNESS_PHI_SPEED_SQUARED,
        WITNESS_ALIGNMENT_NORM,
        WITNESS_ALIGNMENT_QUOTIENT,
    )


def _validate_moment_witness() -> None:
    if WITNESS_X != WITNESS_DISSIPATION / (2 * WITNESS_ENSTROPHY):
        raise ValueError("B201 witness x identity failed")
    if WITNESS_V != WITNESS_THIRD_STOKES / WITNESS_DISSIPATION - WITNESS_X:
        raise ValueError("B201 witness variance identity failed")
    expected_c = (
        2 * WITNESS_NONLINEAR_PALINSTROPHY / WITNESS_DISSIPATION
        - WITNESS_STRETCHING / WITNESS_ENSTROPHY
    )
    if WITNESS_C != expected_c:
        raise ValueError("B201 witness centered transfer identity failed")
    if WITNESS_N_M != (WITNESS_NONLINEAR_PALINSTROPHY - WITNESS_X * WITNESS_STRETCHING):
        raise ValueError("B201 witness n-m pairing failed")
    if WITNESS_M_NORM != WITNESS_DISSIPATION * WITNESS_V:
        raise ValueError("B201 witness m norm failed")
    if WITNESS_CENTERED_ACTION != (WITNESS_NORM_N / (WITNESS_DISSIPATION * WITNESS_ENSTROPHY)):
        raise ValueError("B201 witness centered action failed")
    if WITNESS_LOG_RATE != WITNESS_C - 2 * WITNESS_VISCOSITY * WITNESS_V:
        raise ValueError("B201 witness log rate failed")
    speed = (
        WITNESS_NORM_N - 2 * WITNESS_VISCOSITY * WITNESS_N_M + WITNESS_VISCOSITY**2 * WITNESS_M_NORM
    ) / (2 * WITNESS_ENSTROPHY)
    if WITNESS_PHI_SPEED_SQUARED != speed:
        raise ValueError("B201 witness shape speed failed")
    speed_rhs = WITNESS_X * (
        WITNESS_ENSTROPHY * WITNESS_CENTERED_ACTION
        - WITNESS_VISCOSITY * WITNESS_C
        + WITNESS_VISCOSITY**2 * WITNESS_V
    )
    if speed != speed_rhs:
        raise ValueError("B201 witness speed square identity failed")
    alignment_norm = (
        WITNESS_NORM_N
        - 4 * WITNESS_VISCOSITY * WITNESS_N_M
        + 4 * WITNESS_VISCOSITY**2 * WITNESS_M_NORM
    )
    if WITNESS_ALIGNMENT_NORM != alignment_norm:
        raise ValueError("B201 witness alignment norm failed")
    alignment_quotient = alignment_norm / (WITNESS_VISCOSITY * WITNESS_DISSIPATION)
    if WITNESS_ALIGNMENT_QUOTIENT != alignment_quotient:
        raise ValueError("B201 witness alignment quotient failed")
    square_left = WITNESS_ENSTROPHY * WITNESS_CENTERED_ACTION / WITNESS_VISCOSITY
    if square_left != 2 * WITNESS_LOG_RATE + alignment_quotient:
        raise ValueError("B201 witness completed square failed")


def exact_abstract_sharpness_values() -> tuple[Fraction, ...]:
    return (
        SATURATOR_P_START,
        SATURATOR_P_END,
        SATURATOR_X_START,
        SATURATOR_X_END,
        SATURATOR_RATE_COEFFICIENT,
        SATURATOR_ACTION_OVER_LOG,
        SATURATOR_SPEED_OVER_LOG,
        SATURATOR_Q_OVER_LOG,
        Fraction(),
    )


def _validate_abstract_sharpness() -> None:
    if SATURATOR_X_START != 1 + 3 * SATURATOR_P_START:
        raise ValueError("B201 saturator start centroid failed")
    if SATURATOR_X_END != 1 + 3 * SATURATOR_P_END:
        raise ValueError("B201 saturator end centroid failed")
    if SATURATOR_X_END != 2 * SATURATOR_X_START:
        raise ValueError("B201 saturator endpoint ratio failed")
    if SATURATOR_RATE_COEFFICIENT != 2 * (SHELL_HIGH - SHELL_LOW):
        raise ValueError("B201 saturator logistic rate failed")
    if SATURATOR_ACTION_OVER_LOG != Fraction(1, 2):
        raise ValueError("B201 saturator variance action failed")
    if SATURATOR_SPEED_OVER_LOG != SATURATOR_ACTION_OVER_LOG:
        raise ValueError("B201 saturator projective speed failed")
    if SATURATOR_Q_OVER_LOG != (SATURATOR_ACTION_OVER_LOG + 1 + SATURATOR_SPEED_OVER_LOG):
        raise ValueError("B201 saturator geometric Q failed")


def exact_shear_values() -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction]:
    first_amplitude = Fraction(2)
    second_amplitude = Fraction(1)
    enstrophy = (SHELL_LOW * first_amplitude**2 + SHELL_HIGH * second_amplitude**2) / 4
    dissipation = (SHELL_LOW**2 * first_amplitude**2 + SHELL_HIGH**2 * second_amplitude**2) / 2
    third_stokes = (SHELL_LOW**3 * first_amplitude**2 + SHELL_HIGH**3 * second_amplitude**2) / 2
    x = dissipation / (2 * enstrophy)
    v = third_stokes / dissipation - x
    return enstrophy, dissipation, third_stokes, x, v


def exact_shear_ledger_values() -> tuple[Fraction, ...]:
    return (
        *exact_shear_values(),
        SHEAR_SPEED_OVER_VISCOSITY_SQUARED,
        SHEAR_K_DENSITY_OVER_VISCOSITY,
        SHEAR_LOG_RATE_OVER_VISCOSITY,
        SHEAR_VARIANCE_DENSITY_OVER_VISCOSITY,
        Fraction(),
        Fraction(),
    )


def _validate_shear() -> None:
    if exact_shear_values() != (
        SHEAR_ENSTROPHY,
        SHEAR_DISSIPATION,
        SHEAR_THIRD_STOKES,
        SHEAR_X,
        SHEAR_V,
    ):
        raise ValueError("B201 shear moment reconstruction failed")
    if SHEAR_SPEED_OVER_VISCOSITY_SQUARED != SHEAR_X * SHEAR_V:
        raise ValueError("B201 shear projective speed failed")
    if SHEAR_K_DENSITY_OVER_VISCOSITY != (SHEAR_SPEED_OVER_VISCOSITY_SQUARED / SHEAR_X):
        raise ValueError("B201 shear K density failed")
    if SHEAR_LOG_RATE_OVER_VISCOSITY != -2 * SHEAR_V:
        raise ValueError("B201 shear log rate failed")
    if SHEAR_VARIANCE_DENSITY_OVER_VISCOSITY != SHEAR_V:
        raise ValueError("B201 shear variance density failed")
    if (
        SHEAR_K_DENSITY_OVER_VISCOSITY
        + SHEAR_LOG_RATE_OVER_VISCOSITY
        + SHEAR_VARIANCE_DENSITY_OVER_VISCOSITY
    ):
        raise ValueError("B201 shear integrated-density identity failed")


def mathematical_digest(payload: B201MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _pointwise() -> PointwiseSquareIdentityLedger:
    return PointwiseSquareIdentityLedger(
        normalized_derivative="phi_t=(n-nu*m)/sqrt(2E)",
        tangent_vector="g=L*phi-x*phi=m/sqrt(2E)",
        tangent_norm="norm_g_H1_squared=x*V",
        pairings=("inner(n,Ln)=D*E*A_c_inner(n,Lm)=T-x*S=D*C/2_inner(m,Lm)=D*V"),
        speed_identity="norm_phi_t_H1_squared=x*(E*A_c-nu*C+nu^2*V)",
        square_identity=("E*A_c/nu=2*d_log_x/dt+norm(n-2nu*m)_H1_squared/(nu*D)"),
        shape_square_identity=("E*A_c/nu=2*d_log_x/dt+norm(phi_t-nu*g)_H1_squared/(nu*x)"),
        witness_enstrophy=_rational(WITNESS_ENSTROPHY),
        witness_dissipation=_rational(WITNESS_DISSIPATION),
        witness_third_stokes=_rational(WITNESS_THIRD_STOKES),
        witness_stretching=_rational(WITNESS_STRETCHING),
        witness_nonlinear_palinstrophy=_rational(WITNESS_NONLINEAR_PALINSTROPHY),
        witness_n_norm=_rational(WITNESS_NORM_N),
        witness_viscosity=_rational(WITNESS_VISCOSITY),
        witness_x=_rational(WITNESS_X),
        witness_v=_rational(WITNESS_V),
        witness_c=_rational(WITNESS_C),
        witness_n_m=_rational(WITNESS_N_M),
        witness_m_norm=_rational(WITNESS_M_NORM),
        witness_centered_action=_rational(WITNESS_CENTERED_ACTION),
        witness_log_rate=_rational(WITNESS_LOG_RATE),
        witness_phi_speed_squared=_rational(WITNESS_PHI_SPEED_SQUARED),
        witness_alignment_norm=_rational(WITNESS_ALIGNMENT_NORM),
        witness_alignment_quotient=_rational(WITNESS_ALIGNMENT_QUOTIENT),
    )


def _abstract_sharpness() -> AbstractSharpnessLedger:
    values = exact_abstract_sharpness_values()
    return AbstractSharpnessLedger(
        path="phi=sqrt(1-p)*h_1+sqrt(p)*h_4_with_h_1_h_4_H1_orthonormal",
        shell_eigenvalues="L*h_1=h_1_and_L*h_4=4*h_4",
        centroid="x=1+3p",
        variance="x*V=9p*(1-p)",
        shape_speed="norm(phi_t)_H1_squared=p_t^2/(4p(1-p))",
        evolution="p_t=6nu*p*(1-p)_so_phi_t=nu*(Lphi-xphi)",
        p_start=_rational(values[0]),
        p_end=_rational(values[1]),
        x_start=_rational(values[2]),
        x_end=_rational(values[3]),
        rate_coefficient=_rational(values[4]),
        variance_action_over_log_q=_rational(values[5]),
        projective_speed_over_log_q=_rational(values[6]),
        geometric_q_over_log_q=_rational(values[7]),
        alignment_defect=_rational(values[8]),
        conclusion="coefficient_2_is_sharp_for_projective_Hilbert_geometry_alone",
        nse_trajectory=False,
    )


def _shear_no_go() -> ShearNoGoLedger:
    values = exact_shear_ledger_values()
    return ShearNoGoLedger(
        solution="u(t,z)=(2exp(-nu*t)cos(z)+exp(-4nu*t)cos(2z),0,0)",
        equation_class="globally_smooth_periodic_NSE_shear_with_N=0",
        normalization="normalized_(2pi)^-3_integral_pairing",
        initial_enstrophy=_rational(values[0]),
        initial_dissipation=_rational(values[1]),
        initial_third_stokes=_rational(values[2]),
        initial_x=_rational(values[3]),
        initial_v=_rational(values[4]),
        speed_over_viscosity_squared=_rational(values[5]),
        projective_density_over_viscosity=_rational(values[6]),
        log_rate_over_viscosity=_rational(values[7]),
        variance_density_over_viscosity=_rational(values[8]),
        centered_action=_rational(values[9]),
        differential_identity_sum=_rational(values[10]),
        conclusion=(
            "J_can_equal_zero_while_projective_speed_and_variance_action_are_positive_"
            "so_the_signed_log_endpoint_term_is_essential"
        ),
    )


def build_b201_projective_square_identity() -> B201ProjectiveSquareIdentityCertificate:
    mathematics = B201MathematicalPayload(
        setting=SettingLedger(
            equation="u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)",
            domain="smooth_unforced_periodic_NSE_on_an_interval_where_E>0",
            viscosity="nu>0",
            pairings="physical_L2_inner_and_homogeneous_H1_inner_(f,g)_1=inner(f,Lg)",
            moments=(
                "H=inner(u,u)/2_E=inner(u,Lu)/2_D=inner(Lu,Lu)_Q3=inner(Lu,L2u)_"
                "S=inner(Lu,N)_T=inner(L2u,N)"
            ),
            centered_variables=("x=D/(2E)_V=Q3/D-x_alpha=S/(2E)_n=N-alpha*u_m=Lu-x*u"),
            normalized_shape="phi=u/sqrt(2E)_with_norm_phi_H1_squared=1",
            centered_action="A_c=inner(n,Ln)/(D*E)",
            zero_branch=(
                "E=0_is_excluded_from_phi_for_mean_zero_data_it_implies_u=0_otherwise_constant_"
                "harmonic_flows_require_separate_dispatch"
            ),
        ),
        pointwise=_pointwise(),
        fisher_comparison=FisherComparisonLedger(
            parseval_convention=(
                "u=sum_k_u_k_exp(ikx)_inner(f,g)=c_T*sum_k_Re(conj(f_k)*g_k)_c_T>0"
            ),
            stokes_eigenvalue="lambda_k_is_the_L_eigenvalue_of_mode_k",
            probability="p_k=c_T*lambda_k*abs(u_k)^2/(2E)_and_sum_k_p_k=1",
            centered_current=("j_k=c_T*lambda_k*Re(conj(u_k)*n_k)/E_and_sum_k_j_k=inner(Lu,n)/E=0"),
            fisher_information="I_N=sum_(p_k>0)_j_k^2/p_k",
            modewise_bound=("j_k^2/p_k<=2*c_T*lambda_k*abs(n_k)^2/E_for_every_p_k>0"),
            summed_bound="I_N<=2*inner(n,Ln)/E=2*D*A_c=4*E*x*A_c",
            pointwise_consequence="I_N/x<=4*E*A_c",
            fisher_action="Fisher=(1/nu)*integral_I_N/x_dt",
            integrated_consequence="Fisher<=4*J_so_finite_J_implies_finite_Fisher",
            modewise_factor=2,
            final_factor=4,
            witness_two_d_centered_action=_rational(
                2 * WITNESS_DISSIPATION * WITNESS_CENTERED_ACTION
            ),
            witness_four_e_x_centered_action=_rational(
                4 * WITNESS_ENSTROPHY * WITNESS_X * WITNESS_CENTERED_ACTION
            ),
        ),
        integrated=IntegratedIdentityLedger(
            projective_speed="K=integral_a^b_norm(phi_t)_H1_squared/(nu*x)_dt",
            variance_action="A=nu*integral_a^b_V_dt",
            centered_action="J=nu^-1*integral_a^b_E*A_c_dt",
            alignment_defect=("R=integral_a^b_norm(n-2nu*m)_H1_squared/(nu*D)_dt"),
            first_identity="J=K+log(x_b/x_a)+A",
            completed_square="J=2*log(x_b/x_a)+R_with_R>=0",
            upward_toll="x_b=q*x_a_q>1_implies_J>=2*log(q)",
            equality_condition="J=2*log(q)_iff_n=2nu*m_almost_everywhere",
            direct_endpoint="x(t)<=x(0)*exp(J_t/2)",
        ),
        continuation=ContinuationLedger(
            hypothesis=(
                "J_total=nu^-1*integral_0^Tstar_E*A_c_dt_is_finite_on_a_finite_maximal_"
                "smooth_interval"
            ),
            endpoint_control="sup_t_x(t)<=x(0)*exp(J_total/2)",
            h1_control="E<=H*x<=H(0)*x_and_H1_is_bounded",
            premise=(
                "standard_periodic_strong_solution_blowup_alternative_bounded_H1_implies_continuation"
            ),
            conclusion="the_strong_solution_continues_past_Tstar",
            relation_to_fisher=(
                "self_contained_I_N/x<=4E*A_c_implies_Fisher<=4J_and_finite_J_implies_finite_Fisher"
            ),
            total_action_bound_proved=False,
        ),
        abstract_sharpness=_abstract_sharpness(),
        shear_no_go=_shear_no_go(),
        normalization_scaling=NormalizationScalingLedger(
            pairing_rescaling=(
                "inner_to_c_inner_sends_E_to_cE_phi_to_c^-1/2phi_A_c_to_c^-1A_c_"
                "and_leaves_E*A_c_and_all_identities_invariant"
            ),
            raw_fourier=(
                "physical_raw_Fourier_pairing_uses_c_T_in_E_D_Q3_S_T_and_there_is_no_missing_volume_factor"
            ),
            scaled_domain_map=(
                "u_(nu,Lambda)=nu*Lambda*v(nu*Lambda^2*t,Lambda*x)_on_T_(2pi/Lambda)"
            ),
            scaled_domain_factors=(
                "x,V:Lambda^2_C:nu*Lambda^2_A_c:Lambda_E*A_c:nu^2*Lambda^2_"
                "norm(phi_t)_H1^2:nu^2*Lambda^4_dt:(nu*Lambda^2)^-1"
            ),
            fixed_torus_integer_replication=(
                "u_ell=ell*u(ell^2*t,ell*x)_integer_ell_sends_E:ell^4_D:ell^6_"
                "A_c:ell^-2_E*A_c:ell^2_dt:ell^-2"
            ),
            integrated_quantities="J_K_A_log_ratio_R_are_scale_invariant",
            arbitrary_real_fixed_torus_replication_claimed=False,
        ),
        residual_gap=ResidualGapGateLedger(
            residual=("R[a,b]=integral_a^b_norm(n-2nu*m)_H1_squared/(nu*D)_dt"),
            positive_gap_candidate=(
                "R[a,b]>=delta*log(x_b/x_a)_for_every_upward_NSE_episode_and_some_delta>0"
            ),
            counterexample_gate=(
                "construct_smooth_periodic_NSE_upward_episodes_with_R/log(x_b/x_a)_tending_to_zero"
            ),
            geometric_gap_excluded=True,
            nse_gap_resolved=False,
        ),
        truth=TruthBoundary(
            exact_pointwise_square_identity_certified=True,
            exact_integrated_identity_certified=True,
            exact_two_log_upward_toll_certified=True,
            conditional_centered_action_continuation_certified=True,
            abstract_two_shell_geometric_saturator_certified=True,
            abstract_saturator_is_nse_trajectory=False,
            exact_decaying_nse_shear_no_go_certified=True,
            stronger_than_two_nse_toll_certified=False,
            total_centered_action_bound_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B201ProjectiveSquareIdentityCertificate(
        schema_version="b201-projective-square-identity-v2",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_b201_summary(root: Path) -> B201EvidenceSummary:
    def artifact(index: ArtifactIndex) -> EvidenceArtifact:
        role, path = EXPECTED_EVIDENCE_ARTIFACTS[index]
        return EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))

    artifacts = tuple(artifact(index) for index in range(6))
    certificate = B201ProjectiveSquareIdentityCertificate.model_validate_json(
        (root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]).read_text(), strict=True
    )
    return B201EvidenceSummary(
        schema_version="b201-projective-square-identity-summary-v2",
        verdict=VERDICT,
        mathematical_sha256=certificate.mathematical_sha256,
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
    )


def verify_b201_summary(root: Path, summary_path: Path) -> B201EvidenceSummary:
    summary = B201EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        if _sha256(root / artifact.path) != artifact.sha256:
            raise ValueError(f"B201 artifact digest mismatch: {artifact.role}")
    certificate = B201ProjectiveSquareIdentityCertificate.model_validate_json(
        (root / summary.artifacts[4].path).read_text(), strict=True
    )
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B201 summary mathematical digest mismatch")
    return summary


def _write_model(path: Path, model: _B201Model) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(model.model_dump_json(indent=2) + "\n")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build = subparsers.add_parser("build")
    build.add_argument("output", type=Path)
    summary = subparsers.add_parser("summary")
    summary.add_argument("root", type=Path)
    summary.add_argument("output", type=Path)
    verify = subparsers.add_parser("verify")
    verify.add_argument("root", type=Path)
    verify.add_argument("summary", type=Path)
    return parser.parse_args()


def main() -> None:
    arguments = _parse_args()
    if arguments.command == "build":
        _write_model(arguments.output, build_b201_projective_square_identity())
    elif arguments.command == "summary":
        _write_model(arguments.output, build_b201_summary(arguments.root))
    else:
        verify_b201_summary(arguments.root, arguments.summary)


if __name__ == "__main__":
    main()
