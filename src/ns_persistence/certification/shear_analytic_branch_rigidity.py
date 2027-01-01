from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]
type IndependentlyAnchoredRole = Literal["proof", "research_record", "evidence_readme"]
type ShellMass = tuple[int, Fraction]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"] = (
    "EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/shear_analytic_branch_rigidity.py",
    ),
    ("proof", "proofs/b209-shear-analytic-branch-rigidity.md"),
    ("research_record", "research/b209-shear-analytic-branch-rigidity.md"),
    (
        "evidence_readme",
        "research/runs/b209-shear-analytic-branch-rigidity/README.md",
    ),
    (
        "certificate",
        "research/runs/b209-shear-analytic-branch-rigidity/b209-certificate.json",
    ),
    ("test", "tests/test_b209_shear_analytic_branch_rigidity.py"),
)
EXPECTED_INDEPENDENT_ARTIFACT_SHA256: tuple[
    tuple[IndependentlyAnchoredRole, str, Sha256Digest], ...
] = (
    (
        "proof",
        "proofs/b209-shear-analytic-branch-rigidity.md",
        "5778891fc1b5ad0ed6cd8e51c5e5cfeb5d54d935d7c8e0fece178ae42fe77f21",
    ),
    (
        "research_record",
        "research/b209-shear-analytic-branch-rigidity.md",
        "6f4b84c7330841153d7d746b25b9f5774922fe1342845a5d3fedfcd6ea0d6c45",
    ),
    (
        "evidence_readme",
        "research/runs/b209-shear-analytic-branch-rigidity/README.md",
        "bab0ea103f80dd1d7e0e6fe0011e22bc94c0c8cfb8215e2df1917959dc67f456",
    ),
)


class _B209Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B209Model):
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


class SettingLedger(_B209Model):
    equation: Literal[
        "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=P(v_cross_curl_v)_L=-Delta_"
        "lambda(v)=inner(v,Lv)/inner(v,v)"
    ]
    domain: Literal["standard_2pi_periodic_cubic_torus_real_mean_zero_divergence_free_fields"]
    function_spaces: Literal[
        "fix_s>3/2_X=H^(s+2)_sigma_0_Y=H^s_sigma_0_and_F_is_real_analytic_"
        "from_the_nonzero_part_of_X_times_R_to_Y"
    ]
    base: Literal["v0=(cos(z)+cos(2z))*e1_with_lambda0=5/2_and_g0=(L-lambda0)*v0_nonzero"]


class StreamwiseKernelLedger(_B209Model):
    fourier_block: Literal[
        "for_streamwise_integer_xi_nonzero_and_transverse_integer_eta_set_"
        "kappa^2=xi^2+eta^2_at_least_1"
    ]
    rayleigh_equation: Literal["f*(W_second-kappa^2*W)-f_second*W=0"]
    divergence_identity: Literal[
        "on_each_component_where_f_nonzero_phi=W/f_satisfies_"
        "derivative(f^2*phi_prime)-kappa^2*f^2*phi=0"
    ]
    root_factorization: Literal["f=cos(z)+cos(2z)=(2*cos(z)-1)*(cos(z)+1)"]
    root_control: Literal[
        "at_simple_roots_cos(z)=1/2_f_second=3/2_forces_W=0_"
        "and_at_the_double_root_z=pi_f_second=-3_forces_W=W_prime=0"
    ]
    boundary_flux: Literal["f^2*phi_prime=f*W_prime-f_prime*W_vanishes_at_every_root"]
    positive_integral: Literal[
        "sum_over_root_intervals_integral(f^2*abs(phi_prime)^2+kappa^2*f^2*abs(phi)^2)=0_so_W=0"
    ]
    pressure_recovery: Literal[
        "with_W=0_the_gradient_pressure_is_z_constant_and_evaluation_at_a_root_of_f_"
        "forces_pressure=0_then_all_remaining_velocity_components_vanish"
    ]
    conclusion: Literal["kernel(DN(v0)_restricted_to_streamwise_xi_nonzero)=zero"]
    proved_inside_b209_without_b208_artifact_dependency: Literal[True]


class LeraySplitLedger(_B209Model):
    decomposition: Literal[
        "for_x_independent_v=(U,q)_U_is_streamwise_scalar_q_is_yz_planar_"
        "divergence_free_and_L=-Delta_(y,z)"
    ]
    projection: Literal[
        "the_3D_Leray_projector_on_xi=0_is_identity_on_the_streamwise_component_"
        "and_the_2D_planar_Leray_projector_P2_on_q"
    ]
    exact_nonlinearity: Literal["N(v)=(-q_dot_grad(U),-P2(q_dot_grad(q)))"]
    pressure_boundary: Literal[
        "the_pressure_has_no_streamwise_derivative_and_drops_from_pairings_with_"
        "the_divergence_free_planar_fields_q_and_Lq"
    ]


class PlanarPairingLedger(_B209Model):
    planar_nonlinearity: Literal["N2(q)=-P2(q_dot_grad(q))"]
    energy_cancellation: Literal["inner(N2(q),q)=0"]
    enstrophy_cancellation: Literal[
        "inner(N2(q),Lq)=inner(curl(N2(q)),curl(q))=-integral((q_dot_grad(omega))*omega)=0"
    ]
    beta_nonzero_equations: Literal[
        "if_beta_nonzero_then_inner(q,Lq)=lambda*norm(q)^2_and_norm(Lq)^2=lambda*inner(q,Lq)"
    ]
    variance_identity: Literal[
        "norm((L-lambda)*q)^2=norm(Lq)^2-2*lambda*inner(q,Lq)+lambda^2*norm(q)^2=0"
    ]


class ClassificationLedger(_B209Model):
    q_nonzero_case: Literal[
        "if_beta_nonzero_and_q_nonzero_then_Lq=lambda(v)*q_and_lambda(v)="
        "a^2+b^2_for_some_integer_pair_(a,b)_not_(0,0)"
    ]
    streamwise_distinction: Literal[
        "in_the_q_nonzero_case_the_global_quotient_only_adds_"
        "inner(U,LU)=lambda*norm(U)^2_and_does_not_force_LU=lambda*U"
    ]
    q_zero_case: Literal["if_beta_nonzero_and_q=0_then_N(v)=0_and_(L-lambda(v))*U=0"]
    local_gap: Literal[
        "the_planar_spectrum_is_sums_of_two_integer_squares_shell_3_is_absent_"
        "and_no_beta_nonzero_x_independent_state_has_2<lambda(v)<4"
    ]
    endpoints: Literal["the_exclusion_is_the_maximal_strict_open_spectral_gap_2<lambda<4"]


class AnalyticInductionLedger(_B209Model):
    branch: Literal[
        "t_maps_to_(v(t),beta(t))_is_real_analytic_in_the_Banach_norm_of_X_times_R_"
        "with_F(v(t),beta(t))=0_and_v(0)=v0"
    ]
    beta_zero_order: Literal["F(v0,beta(0))=-beta(0)*g0=0_and_g0_nonzero_so_beta(0)=0"]
    coefficient_step: Literal[
        "if_all_lower_v_coefficients_are_x_independent_then_the_streamwise_nonzero_"
        "part_at_order_n_is_DN(v0)*(I-Pix)*v_n=0"
    ]
    kernel_use: Literal["the_internal_streamwise_kernel_theorem_gives_(I-Pix)*v_n=0_for_every_n"]
    convergence: Literal[
        "Banach_norm_convergence_and_boundedness_of_Pix_turn_coefficientwise_"
        "x_independence_into_x_independence_of_v(t)"
    ]
    lambda_neighborhood: Literal[
        "continuity_of_lambda_at_lambda(v0)=5/2_gives_2<lambda(v(t))<4_for_small_abs(t)"
    ]
    conclusion: Literal[
        "the_x_independent_classification_then_forces_beta(t)=0_for_every_small_abs(t)"
    ]
    formal_or_modewise_analyticity_is_insufficient: Literal[True]


class SmoothJetLedger(_B209Model):
    streamwise_flatness: Literal[
        "for_a_C_infinity_solution_branch_the_same_finite_order_induction_gives_"
        "every_derivative_at_0_of_(I-Pix)*v_equal_to_zero"
    ]
    projected_equation: Literal[
        "writing_a=Pix*v_and_r=(I-Pix)*v_the_exact_projection_is_"
        "Pix*N(v)=N(a)+Pix*N(r)_with_Pix*N(r)_flat"
    ]
    nonzero_q_jet_case: Literal[
        "if_beta_has_a_first_nonzero_jet_and_q_has_a_first_nonzero_jet_q_d_then_"
        "the_q_and_Lq_pairing_jets_force_L*q_d=(5/2)*q_d_which_is_impossible_"
        "because_5/2_is_not_in_the_planar_spectrum"
    ]
    zero_q_jet_case: Literal[
        "if_every_q_jet_is_zero_then_the_projected_streamwise_equation_at_the_first_"
        "nonzero_beta_jet_forces_that_coefficient_times_g0=0_which_is_impossible"
    ]
    conclusion: Literal["every_derivative_beta^(n)(0)=0_for_every_nonnegative_integer_n"]
    flat_branch_excluded: Literal[False]


class ExactWitnessLedger(_B209Model):
    base_raw_mass: ExactRational
    base_raw_stokes_mass: ExactRational
    lambda0: ExactRational
    lower_gap_endpoint: ExactRational
    upper_gap_endpoint: ExactRational
    simple_root_cosine: ExactRational
    simple_root_second_derivative: ExactRational
    double_root_cosine: ExactRational
    double_root_second_derivative: ExactRational
    variance_example_mass: ExactRational
    variance_example_stokes_mass: ExactRational
    variance_example_second_stokes_mass: ExactRational
    variance_example_energy_defect: ExactRational
    variance_example_enstrophy_defect: ExactRational
    distinction_u_mass: ExactRational
    distinction_u_stokes_mass: ExactRational
    distinction_u_quotient: ExactRational
    distinction_q_mass: ExactRational
    distinction_q_stokes_mass: ExactRational
    distinction_q_quotient: ExactRational
    distinction_u_is_multishell: Literal[True]
    distinction_is_pairing_only_not_exact_eigenstate: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_witnesses(self) -> Self:
        base = (
            self.base_raw_mass.as_fraction(),
            self.base_raw_stokes_mass.as_fraction(),
            self.lambda0.as_fraction(),
        )
        if base != exact_base_values():
            raise ValueError("B209 base spectral witness drifted")
        roots = (
            self.simple_root_cosine.as_fraction(),
            self.simple_root_second_derivative.as_fraction(),
            self.double_root_cosine.as_fraction(),
            self.double_root_second_derivative.as_fraction(),
        )
        if roots != exact_root_values():
            raise ValueError("B209 Rayleigh root witness drifted")
        variance = (
            self.variance_example_mass.as_fraction(),
            self.variance_example_stokes_mass.as_fraction(),
            self.variance_example_second_stokes_mass.as_fraction(),
            self.variance_example_energy_defect.as_fraction(),
            self.variance_example_enstrophy_defect.as_fraction(),
        )
        if variance != exact_variance_values():
            raise ValueError("B209 pairing variance witness drifted")
        distinction = (
            self.distinction_u_mass.as_fraction(),
            self.distinction_u_stokes_mass.as_fraction(),
            self.distinction_u_quotient.as_fraction(),
            self.distinction_q_mass.as_fraction(),
            self.distinction_q_stokes_mass.as_fraction(),
            self.distinction_q_quotient.as_fraction(),
        )
        if distinction != exact_distinction_values():
            raise ValueError("B209 streamwise distinction witness drifted")
        gap = (
            self.lower_gap_endpoint.as_fraction(),
            self.upper_gap_endpoint.as_fraction(),
        )
        if gap != (Fraction(2), Fraction(4)):
            raise ValueError("B209 local gap witness drifted")
        return self


class TruthBoundary(_B209Model):
    streamwise_kernel_proved_self_contained: Literal[True]
    exact_2d3c_leray_split_certified: Literal[True]
    planar_energy_enstrophy_pairings_certified: Literal[True]
    q_nonzero_forces_q_single_shell_not_full_v: Literal[True]
    q_zero_forces_u_single_shell: Literal[True]
    local_x_independent_gap_certified: Literal[True]
    local_real_analytic_beta_zero_certified: Literal[True]
    smooth_beta_jets_zero_certified: Literal[True]
    flat_smooth_branch_excluded: Literal[False]
    beta_zero_deformations_excluded: Literal[False]
    nonlocal_beta_nonzero_states_excluded: Literal[False]
    full_state_single_shell_in_q_nonzero_case_certified: Literal[False]
    uniform_residual_gap_certified: Literal[False]
    continuation_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B209MathematicalPayload(_B209Model):
    setting: SettingLedger
    streamwise_kernel: StreamwiseKernelLedger
    leray_split: LeraySplitLedger
    planar_pairings: PlanarPairingLedger
    classification: ClassificationLedger
    analytic_induction: AnalyticInductionLedger
    smooth_jets: SmoothJetLedger
    witness: ExactWitnessLedger
    truth: TruthBoundary


class B209ShearAnalyticBranchRigidityCertificate(_B209Model):
    schema_version: Literal["b209-shear-analytic-branch-rigidity-v1"]
    verdict: Literal["EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"]
    target_source_sha256: Sha256Digest
    mathematics: B209MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B209 mathematical digest drifted")
        return self


class EvidenceArtifact(_B209Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B209EvidenceSummary(_B209Model):
    schema_version: Literal["b209-shear-analytic-branch-rigidity-summary-v1"]
    verdict: Literal["EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"]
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
            raise ValueError("B209 evidence artifact roles or paths drifted")
        return self


def _weighted_moments(shell_masses: tuple[ShellMass, ...]) -> tuple[Fraction, Fraction, Fraction]:
    mass = sum((weight for _, weight in shell_masses), Fraction())
    stokes_mass = sum((Fraction(shell) * weight for shell, weight in shell_masses), Fraction())
    second_stokes_mass = sum(
        (Fraction(shell * shell) * weight for shell, weight in shell_masses), Fraction()
    )
    return mass, stokes_mass, second_stokes_mass


def exact_base_values() -> tuple[Fraction, Fraction, Fraction]:
    mass, stokes_mass, _ = _weighted_moments(((1, Fraction(1, 2)), (4, Fraction(1, 2))))
    return mass, stokes_mass, stokes_mass / mass


def exact_root_values() -> tuple[Fraction, Fraction, Fraction, Fraction]:
    return Fraction(1, 2), Fraction(3, 2), Fraction(-1), Fraction(-3)


def exact_variance_values() -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction]:
    mass, stokes_mass, second_stokes_mass = _weighted_moments(
        ((1, Fraction(1, 2)), (4, Fraction(1, 2)))
    )
    lambda0 = stokes_mass / mass
    return (
        mass,
        stokes_mass,
        second_stokes_mass,
        stokes_mass - lambda0 * mass,
        second_stokes_mass - lambda0 * stokes_mass,
    )


def exact_distinction_values() -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction, Fraction]:
    u_mass, u_stokes_mass, _ = _weighted_moments(
        ((1, Fraction(1, 2)), (1, Fraction(1, 2)), (4, Fraction(1, 2)))
    )
    q_mass, q_stokes_mass, _ = _weighted_moments(((2, Fraction(1)),))
    return (
        u_mass,
        u_stokes_mass,
        u_stokes_mass / u_mass,
        q_mass,
        q_stokes_mass,
        q_stokes_mass / q_mass,
    )


def is_planar_stokes_eigenvalue(value: int) -> bool:
    if value < 0:
        return False
    limit = isqrt(value)
    return any(
        first * first + second * second == value
        for first in range(limit + 1)
        for second in range(limit + 1)
    )


def mathematical_digest(payload: B209MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _exact_witness() -> ExactWitnessLedger:
    base = exact_base_values()
    roots = exact_root_values()
    variance = exact_variance_values()
    distinction = exact_distinction_values()
    return ExactWitnessLedger(
        base_raw_mass=ExactRational.from_fraction(base[0]),
        base_raw_stokes_mass=ExactRational.from_fraction(base[1]),
        lambda0=ExactRational.from_fraction(base[2]),
        lower_gap_endpoint=ExactRational.from_fraction(Fraction(2)),
        upper_gap_endpoint=ExactRational.from_fraction(Fraction(4)),
        simple_root_cosine=ExactRational.from_fraction(roots[0]),
        simple_root_second_derivative=ExactRational.from_fraction(roots[1]),
        double_root_cosine=ExactRational.from_fraction(roots[2]),
        double_root_second_derivative=ExactRational.from_fraction(roots[3]),
        variance_example_mass=ExactRational.from_fraction(variance[0]),
        variance_example_stokes_mass=ExactRational.from_fraction(variance[1]),
        variance_example_second_stokes_mass=ExactRational.from_fraction(variance[2]),
        variance_example_energy_defect=ExactRational.from_fraction(variance[3]),
        variance_example_enstrophy_defect=ExactRational.from_fraction(variance[4]),
        distinction_u_mass=ExactRational.from_fraction(distinction[0]),
        distinction_u_stokes_mass=ExactRational.from_fraction(distinction[1]),
        distinction_u_quotient=ExactRational.from_fraction(distinction[2]),
        distinction_q_mass=ExactRational.from_fraction(distinction[3]),
        distinction_q_stokes_mass=ExactRational.from_fraction(distinction[4]),
        distinction_q_quotient=ExactRational.from_fraction(distinction[5]),
        distinction_u_is_multishell=True,
        distinction_is_pairing_only_not_exact_eigenstate=True,
    )


def build_b209_shear_analytic_branch_rigidity() -> B209ShearAnalyticBranchRigidityCertificate:
    mathematics = B209MathematicalPayload(
        setting=SettingLedger(
            equation=(
                "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=P(v_cross_curl_v)_"
                "L=-Delta_lambda(v)=inner(v,Lv)/inner(v,v)"
            ),
            domain=("standard_2pi_periodic_cubic_torus_real_mean_zero_divergence_free_fields"),
            function_spaces=(
                "fix_s>3/2_X=H^(s+2)_sigma_0_Y=H^s_sigma_0_and_F_is_real_analytic_"
                "from_the_nonzero_part_of_X_times_R_to_Y"
            ),
            base=("v0=(cos(z)+cos(2z))*e1_with_lambda0=5/2_and_g0=(L-lambda0)*v0_nonzero"),
        ),
        streamwise_kernel=StreamwiseKernelLedger(
            fourier_block=(
                "for_streamwise_integer_xi_nonzero_and_transverse_integer_eta_set_"
                "kappa^2=xi^2+eta^2_at_least_1"
            ),
            rayleigh_equation="f*(W_second-kappa^2*W)-f_second*W=0",
            divergence_identity=(
                "on_each_component_where_f_nonzero_phi=W/f_satisfies_"
                "derivative(f^2*phi_prime)-kappa^2*f^2*phi=0"
            ),
            root_factorization="f=cos(z)+cos(2z)=(2*cos(z)-1)*(cos(z)+1)",
            root_control=(
                "at_simple_roots_cos(z)=1/2_f_second=3/2_forces_W=0_"
                "and_at_the_double_root_z=pi_f_second=-3_forces_W=W_prime=0"
            ),
            boundary_flux="f^2*phi_prime=f*W_prime-f_prime*W_vanishes_at_every_root",
            positive_integral=(
                "sum_over_root_intervals_integral(f^2*abs(phi_prime)^2+"
                "kappa^2*f^2*abs(phi)^2)=0_so_W=0"
            ),
            pressure_recovery=(
                "with_W=0_the_gradient_pressure_is_z_constant_and_evaluation_at_a_root_of_f_"
                "forces_pressure=0_then_all_remaining_velocity_components_vanish"
            ),
            conclusion="kernel(DN(v0)_restricted_to_streamwise_xi_nonzero)=zero",
            proved_inside_b209_without_b208_artifact_dependency=True,
        ),
        leray_split=LeraySplitLedger(
            decomposition=(
                "for_x_independent_v=(U,q)_U_is_streamwise_scalar_q_is_yz_planar_"
                "divergence_free_and_L=-Delta_(y,z)"
            ),
            projection=(
                "the_3D_Leray_projector_on_xi=0_is_identity_on_the_streamwise_component_"
                "and_the_2D_planar_Leray_projector_P2_on_q"
            ),
            exact_nonlinearity="N(v)=(-q_dot_grad(U),-P2(q_dot_grad(q)))",
            pressure_boundary=(
                "the_pressure_has_no_streamwise_derivative_and_drops_from_pairings_with_"
                "the_divergence_free_planar_fields_q_and_Lq"
            ),
        ),
        planar_pairings=PlanarPairingLedger(
            planar_nonlinearity="N2(q)=-P2(q_dot_grad(q))",
            energy_cancellation="inner(N2(q),q)=0",
            enstrophy_cancellation=(
                "inner(N2(q),Lq)=inner(curl(N2(q)),curl(q))=-integral((q_dot_grad(omega))*omega)=0"
            ),
            beta_nonzero_equations=(
                "if_beta_nonzero_then_inner(q,Lq)=lambda*norm(q)^2_and_"
                "norm(Lq)^2=lambda*inner(q,Lq)"
            ),
            variance_identity=(
                "norm((L-lambda)*q)^2=norm(Lq)^2-2*lambda*inner(q,Lq)+lambda^2*norm(q)^2=0"
            ),
        ),
        classification=ClassificationLedger(
            q_nonzero_case=(
                "if_beta_nonzero_and_q_nonzero_then_Lq=lambda(v)*q_and_lambda(v)="
                "a^2+b^2_for_some_integer_pair_(a,b)_not_(0,0)"
            ),
            streamwise_distinction=(
                "in_the_q_nonzero_case_the_global_quotient_only_adds_"
                "inner(U,LU)=lambda*norm(U)^2_and_does_not_force_LU=lambda*U"
            ),
            q_zero_case=("if_beta_nonzero_and_q=0_then_N(v)=0_and_(L-lambda(v))*U=0"),
            local_gap=(
                "the_planar_spectrum_is_sums_of_two_integer_squares_shell_3_is_absent_"
                "and_no_beta_nonzero_x_independent_state_has_2<lambda(v)<4"
            ),
            endpoints=("the_exclusion_is_the_maximal_strict_open_spectral_gap_2<lambda<4"),
        ),
        analytic_induction=AnalyticInductionLedger(
            branch=(
                "t_maps_to_(v(t),beta(t))_is_real_analytic_in_the_Banach_norm_of_"
                "X_times_R_with_F(v(t),beta(t))=0_and_v(0)=v0"
            ),
            beta_zero_order=("F(v0,beta(0))=-beta(0)*g0=0_and_g0_nonzero_so_beta(0)=0"),
            coefficient_step=(
                "if_all_lower_v_coefficients_are_x_independent_then_the_streamwise_nonzero_"
                "part_at_order_n_is_DN(v0)*(I-Pix)*v_n=0"
            ),
            kernel_use=("the_internal_streamwise_kernel_theorem_gives_(I-Pix)*v_n=0_for_every_n"),
            convergence=(
                "Banach_norm_convergence_and_boundedness_of_Pix_turn_coefficientwise_"
                "x_independence_into_x_independence_of_v(t)"
            ),
            lambda_neighborhood=(
                "continuity_of_lambda_at_lambda(v0)=5/2_gives_2<lambda(v(t))<4_for_small_abs(t)"
            ),
            conclusion=(
                "the_x_independent_classification_then_forces_beta(t)=0_for_every_small_abs(t)"
            ),
            formal_or_modewise_analyticity_is_insufficient=True,
        ),
        smooth_jets=SmoothJetLedger(
            streamwise_flatness=(
                "for_a_C_infinity_solution_branch_the_same_finite_order_induction_gives_"
                "every_derivative_at_0_of_(I-Pix)*v_equal_to_zero"
            ),
            projected_equation=(
                "writing_a=Pix*v_and_r=(I-Pix)*v_the_exact_projection_is_"
                "Pix*N(v)=N(a)+Pix*N(r)_with_Pix*N(r)_flat"
            ),
            nonzero_q_jet_case=(
                "if_beta_has_a_first_nonzero_jet_and_q_has_a_first_nonzero_jet_q_d_then_"
                "the_q_and_Lq_pairing_jets_force_L*q_d=(5/2)*q_d_which_is_impossible_"
                "because_5/2_is_not_in_the_planar_spectrum"
            ),
            zero_q_jet_case=(
                "if_every_q_jet_is_zero_then_the_projected_streamwise_equation_at_the_first_"
                "nonzero_beta_jet_forces_that_coefficient_times_g0=0_which_is_impossible"
            ),
            conclusion=("every_derivative_beta^(n)(0)=0_for_every_nonnegative_integer_n"),
            flat_branch_excluded=False,
        ),
        witness=_exact_witness(),
        truth=TruthBoundary(
            streamwise_kernel_proved_self_contained=True,
            exact_2d3c_leray_split_certified=True,
            planar_energy_enstrophy_pairings_certified=True,
            q_nonzero_forces_q_single_shell_not_full_v=True,
            q_zero_forces_u_single_shell=True,
            local_x_independent_gap_certified=True,
            local_real_analytic_beta_zero_certified=True,
            smooth_beta_jets_zero_certified=True,
            flat_smooth_branch_excluded=False,
            beta_zero_deformations_excluded=False,
            nonlocal_beta_nonzero_states_excluded=False,
            full_state_single_shell_in_q_nonzero_case_certified=False,
            uniform_residual_gap_certified=False,
            continuation_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B209ShearAnalyticBranchRigidityCertificate(
        schema_version="b209-shear-analytic-branch-rigidity-v1",
        verdict=VERDICT,
        target_source_sha256=_sha256(Path(__file__).resolve()),
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_b209_summary(root: Path) -> B209EvidenceSummary:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B209ShearAnalyticBranchRigidityCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b209_shear_analytic_branch_rigidity()
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B209 canonical certificate bytes drifted")
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B209EvidenceSummary(
        schema_version="b209-shear-analytic-branch-rigidity-summary-v1",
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


def verify_b209_summary(root: Path, summary_path: Path) -> B209EvidenceSummary:
    summary_bytes = summary_path.read_bytes()
    summary = B209EvidenceSummary.model_validate_json(summary_bytes, strict=True)
    for artifact in summary.artifacts:
        observed = _sha256(root / artifact.path)
        if observed != artifact.sha256:
            raise ValueError(f"artifact digest mismatch: {artifact.role}")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B209ShearAnalyticBranchRigidityCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b209_shear_analytic_branch_rigidity()
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B209 canonical certificate bytes drifted")
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B209 summary mathematical digest drifted")
    for role, relative_path, expected_sha256 in EXPECTED_INDEPENDENT_ARTIFACT_SHA256:
        if _sha256(root / relative_path) != expected_sha256:
            raise ValueError(f"independent artifact digest mismatch: {role}")
    canonical_summary = build_b209_summary(root)
    if summary_bytes != _model_bytes(canonical_summary):
        raise ValueError("B209 canonical summary bytes drifted")
    return summary


def _model_bytes(model: _B209Model) -> bytes:
    return (model.model_dump_json(indent=2) + "\n").encode()


def _write_model(path: Path, model: _B209Model) -> None:
    path.write_bytes(_model_bytes(model))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the B209 exact local analytic shear-branch rigidity packet."
    )
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if arguments.command == "build":
        if len(arguments.paths) != 1:
            parser.error("build requires OUTPUT")
        _write_model(
            Path(arguments.paths[0]),
            build_b209_shear_analytic_branch_rigidity(),
        )
        return
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and SUMMARY")
    root = Path(arguments.paths[0])
    summary_path = Path(arguments.paths[1])
    if arguments.command == "summary":
        _write_model(summary_path, build_b209_summary(root))
        return
    verify_b209_summary(root, summary_path)


if __name__ == "__main__":
    main()
