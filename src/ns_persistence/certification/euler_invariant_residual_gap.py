from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type ExactVector = tuple[Fraction, Fraction, Fraction]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_STATE_DEPENDENT_EULER_INVARIANT_RESIDUAL_GAP_ONLY"] = (
    "EXACT_STATE_DEPENDENT_EULER_INVARIANT_RESIDUAL_GAP_ONLY"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/euler_invariant_residual_gap.py",
    ),
    ("proof", "proofs/b203-euler-invariant-residual-gap.md"),
    ("research_record", "research/b203-euler-invariant-residual-gap.md"),
    ("evidence_readme", "research/runs/b203-euler-invariant-residual-gap/README.md"),
    (
        "certificate",
        "research/runs/b203-euler-invariant-residual-gap/b203-certificate.json",
    ),
    ("test", "tests/test_b203_euler_invariant_residual_gap.py"),
)

WITNESS_U: ExactVector = (Fraction(1), Fraction(1), Fraction(1))
WITNESS_STOKES_EIGENVALUES: ExactVector = (Fraction(1), Fraction(4), Fraction(9))
WITNESS_CURL_EIGENVALUES: ExactVector = (Fraction(1), Fraction(-2), Fraction(3))
WITNESS_NONLINEARITY: ExactVector = (Fraction(-5), Fraction(2), Fraction(3))


class _B203Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B203Model):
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


class ExactVector3(_B203Model):
    first: ExactRational
    second: ExactRational
    third: ExactRational

    @classmethod
    def from_vector(cls, value: ExactVector) -> Self:
        return cls(
            first=ExactRational.from_fraction(value[0]),
            second=ExactRational.from_fraction(value[1]),
            third=ExactRational.from_fraction(value[2]),
        )

    def as_vector(self) -> ExactVector:
        return (
            self.first.as_fraction(),
            self.second.as_fraction(),
            self.third.as_fraction(),
        )


class ExactGram2(_B203Model):
    g11: ExactRational
    g12: ExactRational
    g22: ExactRational
    determinant: ExactRational

    @model_validator(mode="after")
    def reconstructs_determinant(self) -> Self:
        determinant = self.g11.as_fraction() * self.g22.as_fraction() - self.g12.as_fraction() ** 2
        if self.determinant.as_fraction() != determinant:
            raise ValueError("B203 Gram determinant drifted")
        return self


class SettingLedger(_B203Model):
    equation: Literal["u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)"]
    domain: Literal["mean_zero_smooth_periodic_divergence_free_fields_on_T3"]
    pairing: Literal["physical_L2_inner_product"]
    homogeneous_norms: Literal[
        "norm(f)_1_squared=inner(f,Lf)_norm(f)_minus1_squared=inner(f,L^-1f)"
    ]
    hypotheses: Literal["H>0_E>0_V>0_A_c>0_C>0"]
    moments: Literal[
        "H=inner(u,u)/2_E=inner(u,Lu)/2_D=inner(Lu,Lu)_Q3=inner(Lu,L2u)_"
        "S=inner(Lu,N)_T=inner(L2u,N)"
    ]
    centered_objects: Literal[
        "x=D/(2E)_V=Q3/D-x_n=N-S*u/(2E)_m=(L-x)u_A_c=norm(n)_1_squared/(D*E)_C=2*(T-x*S)/D"
    ]
    inverse_stokes: Literal["L^-1_is_well_defined_on_mean_zero_fields"]


class ResidualIdentityLedger(_B203Model):
    definitions: Literal["b=C/(2V)_r=n-b*m_rho=C^2/(4*E*A_c*V)"]
    base_pairings: Literal["norm(n)_1_squared=D*E*A_c_inner(n,Lm)=D*C/2_norm(m)_1_squared=D*V"]
    exact_square: Literal["norm(r)_1_squared=D*E*A_c*(1-rho)"]
    cauchy_bound: Literal["0<=rho<=1"]


class EulerInvariantLedger(_B203Model):
    energy_orthogonality: Literal["inner(N,u)=0"]
    vorticity_orthogonality: Literal["inner(N,omega)=0"]
    variables: Literal[
        "lambda=E/H_A=D-2*E^2/H_y=(L-lambda)u_K=inner(u,omega)_"
        "M=inner(Lu,omega)_Gamma=M-lambda*K_z=omega-K*u/(2H)"
    ]
    centered_orthogonality: Literal["inner(u,y)=inner(u,z)=inner(n,z)=0"]
    direction_pairings: Literal["inner(m,y)=A_inner(m,z)=Gamma"]
    residual_constraints: Literal["inner(r,y)=S-b*A_inner(r,z)=-b*Gamma"]


class GramBoundLedger(_B203Model):
    vectors: Literal["f1=y_f2=z_v=(S-b*A,-b*Gamma)"]
    gram: Literal["G_ij=inner(f_i,L^-1*f_j)"]
    nondegenerate_diagonals: Literal["V>0_implies_g11>0_and_g22>0"]
    range_proof: Literal[
        "c_in_kernel(G)_implies_sum_i_c_i*f_i=0_in_H^-1_hence_c_dot_v=0_so_v_is_in_Range(G)"
    ]
    pseudoinverse_bound: Literal["norm(r)_1_squared>=v_transpose*G_plus*v"]
    positive_definite_formula: Literal["vT_Ginv_v=(g22*v1^2-2*g12*v1*v2+g11*v2^2)/(g11*g22-g12^2)"]
    rho_gap: Literal["rho<=1-(v_transpose*G_plus*v)/(D*E*A_c)"]
    first_one_constraint: Literal["rho<=1-(S-b*A)^2/(g11*D*E*A_c)"]
    second_one_constraint: Literal["rho<=1-b^2*Gamma^2/(g22*D*E*A_c)"]
    singular_dispatch: Literal[
        "the_Moore_Penrose_formula_remains_exact_for_singular_G_and_the_range_condition_is_automatic"
    ]


class ConsequenceLedger(_B203Model):
    equality_constraints: Literal["rho=1_implies_S=b*A_and_Gamma=0"]
    positive_spectral_variance: Literal["V>0_implies_A>0"]
    nonpositive_stretching: Literal["S<=0_and_A>0_implies_rho<1"]
    helicity_mismatch: Literal["Gamma!=0_implies_rho<1"]
    state_dependent_only: Literal[True]
    uniform_kappa_below_one: Literal[False]


class HomochiralLedger(_B203Model):
    helical_setting: Literal[
        "curl_mode_eigenvalues_are_sigma*abs(k)_with_one_fixed_sigma_in_{-1,1}"
    ]
    spectral_formula: Literal["Gamma=sigma*sum_abs_u_k_squared*(mean(r^3)-mean(r)*mean(r^2))"]
    strict_covariance: Literal["Cov(r,r^2)>0_for_support_on_more_than_one_Stokes_shell"]
    single_shell: Literal["single_shell_implies_V=0"]
    corollary: Literal["under_V>0_a_strictly_homochiral_state_has_Gamma!=0_and_therefore_rho<1"]
    mixed_chirality_required_for_nondegenerate_equality: Literal[True]


class FiniteWitnessLedger(_B203Model):
    interpretation: Literal[
        "rational_finite_dimensional_helical_Hilbert_witness_for_the_algebra_not_an_NSE_state"
    ]
    u: ExactVector3
    stokes_eigenvalues: ExactVector3
    curl_eigenvalues: ExactVector3
    nonlinearity: ExactVector3
    n: ExactVector3
    m: ExactVector3
    r: ExactVector3
    y: ExactVector3
    z: ExactVector3
    kinetic_energy: ExactRational
    enstrophy: ExactRational
    dissipation: ExactRational
    third_stokes: ExactRational
    stretching: ExactRational
    transfer: ExactRational
    x: ExactRational
    variance: ExactRational
    centered_transfer: ExactRational
    centered_action: ExactRational
    rho: ExactRational
    lambda_value: ExactRational
    b: ExactRational
    spectral_variance_a: ExactRational
    helicity: ExactRational
    helicity_stokes: ExactRational
    gamma: ExactRational
    residual_norm_squared: ExactRational
    v1: ExactRational
    v2: ExactRational
    gram: ExactGram2
    gram_quadratic: ExactRational
    first_constraint_bound: ExactRational
    second_constraint_bound: ExactRational

    @model_validator(mode="after")
    def reconstructs_exact_witness(self) -> Self:
        observed_vectors = tuple(
            vector.as_vector()
            for vector in (
                self.u,
                self.stokes_eigenvalues,
                self.curl_eigenvalues,
                self.nonlinearity,
                self.n,
                self.m,
                self.r,
                self.y,
                self.z,
            )
        )
        if observed_vectors != exact_finite_witness_vectors():
            raise ValueError("B203 exact witness vectors drifted")
        observed_scalars = tuple(
            value.as_fraction()
            for value in (
                self.kinetic_energy,
                self.enstrophy,
                self.dissipation,
                self.third_stokes,
                self.stretching,
                self.transfer,
                self.x,
                self.variance,
                self.centered_transfer,
                self.centered_action,
                self.rho,
                self.lambda_value,
                self.b,
                self.spectral_variance_a,
                self.helicity,
                self.helicity_stokes,
                self.gamma,
                self.residual_norm_squared,
                self.v1,
                self.v2,
                self.gram.g11,
                self.gram.g12,
                self.gram.g22,
                self.gram.determinant,
                self.gram_quadratic,
                self.first_constraint_bound,
                self.second_constraint_bound,
            )
        )
        if observed_scalars != exact_finite_witness_scalars():
            raise ValueError("B203 exact witness scalars drifted")
        _validate_finite_witness()
        return self


class SingularGramLedger(_B203Model):
    interpretation: Literal["rational_rank_one_Gram_dispatch_not_an_NSE_state"]
    q1: ExactVector3
    q2: ExactVector3
    trial_h: ExactVector3
    gram: ExactGram2
    v1: ExactRational
    v2: ExactRational
    trial_h_norm_squared: ExactRational
    pseudoinverse_quadratic: ExactRational
    vector_is_in_range: Literal[True]
    inconsistent_vector_is_rejected_by_range_condition: Literal[True]

    @model_validator(mode="after")
    def reconstructs_singular_dispatch(self) -> Self:
        observed_vectors = (self.q1.as_vector(), self.q2.as_vector(), self.trial_h.as_vector())
        if observed_vectors != exact_singular_gram_vectors():
            raise ValueError("B203 singular Gram vectors drifted")
        observed = (
            self.gram.g11.as_fraction(),
            self.gram.g12.as_fraction(),
            self.gram.g22.as_fraction(),
            self.gram.determinant.as_fraction(),
            self.v1.as_fraction(),
            self.v2.as_fraction(),
            self.trial_h_norm_squared.as_fraction(),
            self.pseudoinverse_quadratic.as_fraction(),
        )
        if observed != exact_singular_gram_values():
            raise ValueError("B203 singular Gram dispatch drifted")
        _validate_singular_gram()
        return self


class TruthBoundary(_B203Model):
    exact_residual_identity_certified: Literal[True]
    exact_gram_pseudoinverse_bound_certified: Literal[True]
    exact_one_constraint_bounds_certified: Literal[True]
    exact_homochiral_state_dependent_gap_certified: Literal[True]
    rational_finite_dimensional_algebra_witness_certified: Literal[True]
    rational_witness_is_nse_state: Literal[False]
    uniform_rho_gap_certified: Literal[False]
    centered_action_upper_budget_certified: Literal[False]
    trajectory_history_bound_certified: Literal[False]
    continuation_certified: Literal[False]
    global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B203MathematicalPayload(_B203Model):
    setting: SettingLedger
    residual_identity: ResidualIdentityLedger
    euler_invariants: EulerInvariantLedger
    gram_bound: GramBoundLedger
    consequences: ConsequenceLedger
    homochiral: HomochiralLedger
    finite_witness: FiniteWitnessLedger
    singular_gram: SingularGramLedger
    truth: TruthBoundary


class B203EulerInvariantResidualGapCertificate(_B203Model):
    schema_version: Literal["b203-euler-invariant-residual-gap-v1"]
    verdict: Literal["EXACT_STATE_DEPENDENT_EULER_INVARIANT_RESIDUAL_GAP_ONLY"]
    mathematics: B203MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B203 mathematical digest drifted")
        return self


class EvidenceArtifact(_B203Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B203EvidenceSummary(_B203Model):
    schema_version: Literal["b203-euler-invariant-residual-gap-summary-v1"]
    verdict: Literal["EXACT_STATE_DEPENDENT_EULER_INVARIANT_RESIDUAL_GAP_ONLY"]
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
            raise ValueError("B203 evidence artifact roles or paths drifted")
        return self


def _rational(value: ExactScalar) -> ExactRational:
    return ExactRational.from_fraction(value)


def _dot(left: ExactVector, right: ExactVector) -> Fraction:
    return sum((first * second for first, second in zip(left, right, strict=True)), Fraction())


def _diagonal_product(diagonal: ExactVector, vector: ExactVector) -> ExactVector:
    return (
        diagonal[0] * vector[0],
        diagonal[1] * vector[1],
        diagonal[2] * vector[2],
    )


def _difference(left: ExactVector, scale: Fraction, right: ExactVector) -> ExactVector:
    return (
        left[0] - scale * right[0],
        left[1] - scale * right[1],
        left[2] - scale * right[2],
    )


def _witness_core() -> tuple[ExactVector, ExactVector, ExactVector, Fraction, Fraction, Fraction]:
    lu = _diagonal_product(WITNESS_STOKES_EIGENVALUES, WITNESS_U)
    l2u = _diagonal_product(WITNESS_STOKES_EIGENVALUES, lu)
    omega = _diagonal_product(WITNESS_CURL_EIGENVALUES, WITNESS_U)
    kinetic_energy = _dot(WITNESS_U, WITNESS_U) / 2
    enstrophy = _dot(WITNESS_U, lu) / 2
    dissipation = _dot(lu, lu)
    return lu, l2u, omega, kinetic_energy, enstrophy, dissipation


def exact_finite_witness_vectors() -> tuple[ExactVector, ...]:
    lu, _, omega, kinetic_energy, enstrophy, dissipation = _witness_core()
    stretching = _dot(lu, WITNESS_NONLINEARITY)
    x = dissipation / (2 * enstrophy)
    alpha = stretching / (2 * enstrophy)
    n = _difference(WITNESS_NONLINEARITY, alpha, WITNESS_U)
    m = _difference(lu, x, WITNESS_U)
    third_stokes = _dot(lu, _diagonal_product(WITNESS_STOKES_EIGENVALUES, lu))
    transfer = _dot(_diagonal_product(WITNESS_STOKES_EIGENVALUES, lu), WITNESS_NONLINEARITY)
    variance = third_stokes / dissipation - x
    centered_transfer = 2 * (transfer - x * stretching) / dissipation
    b = centered_transfer / (2 * variance)
    r = _difference(n, b, m)
    lambda_value = enstrophy / kinetic_energy
    y = _difference(lu, lambda_value, WITNESS_U)
    helicity = _dot(WITNESS_U, omega)
    z = _difference(omega, helicity / (2 * kinetic_energy), WITNESS_U)
    return (
        WITNESS_U,
        WITNESS_STOKES_EIGENVALUES,
        WITNESS_CURL_EIGENVALUES,
        WITNESS_NONLINEARITY,
        n,
        m,
        r,
        y,
        z,
    )


def exact_finite_witness_scalars() -> tuple[Fraction, ...]:
    lu, l2u, omega, kinetic_energy, enstrophy, dissipation = _witness_core()
    _, _, _, _, n, _, r, y, z = exact_finite_witness_vectors()
    third_stokes = _dot(lu, _diagonal_product(WITNESS_STOKES_EIGENVALUES, lu))
    stretching = _dot(lu, WITNESS_NONLINEARITY)
    transfer = _dot(l2u, WITNESS_NONLINEARITY)
    x = dissipation / (2 * enstrophy)
    variance = third_stokes / dissipation - x
    centered_transfer = 2 * (transfer - x * stretching) / dissipation
    n_norm = _dot(n, _diagonal_product(WITNESS_STOKES_EIGENVALUES, n))
    centered_action = n_norm / (dissipation * enstrophy)
    rho = centered_transfer**2 / (4 * enstrophy * centered_action * variance)
    lambda_value = enstrophy / kinetic_energy
    b = centered_transfer / (2 * variance)
    spectral_variance_a = dissipation - 2 * enstrophy**2 / kinetic_energy
    helicity = _dot(WITNESS_U, omega)
    helicity_stokes = _dot(lu, omega)
    gamma = helicity_stokes - lambda_value * helicity
    residual_norm = _dot(r, _diagonal_product(WITNESS_STOKES_EIGENVALUES, r))
    v1 = stretching - b * spectral_variance_a
    v2 = -b * gamma
    inverse_y = (
        y[0] / WITNESS_STOKES_EIGENVALUES[0],
        y[1] / WITNESS_STOKES_EIGENVALUES[1],
        y[2] / WITNESS_STOKES_EIGENVALUES[2],
    )
    inverse_z = (
        z[0] / WITNESS_STOKES_EIGENVALUES[0],
        z[1] / WITNESS_STOKES_EIGENVALUES[1],
        z[2] / WITNESS_STOKES_EIGENVALUES[2],
    )
    g11 = _dot(y, inverse_y)
    g12 = _dot(y, inverse_z)
    g22 = _dot(z, inverse_z)
    determinant = g11 * g22 - g12**2
    gram_quadratic = (g22 * v1**2 - 2 * g12 * v1 * v2 + g11 * v2**2) / determinant
    return (
        kinetic_energy,
        enstrophy,
        dissipation,
        third_stokes,
        stretching,
        transfer,
        x,
        variance,
        centered_transfer,
        centered_action,
        rho,
        lambda_value,
        b,
        spectral_variance_a,
        helicity,
        helicity_stokes,
        gamma,
        residual_norm,
        v1,
        v2,
        g11,
        g12,
        g22,
        determinant,
        gram_quadratic,
        v1**2 / g11,
        v2**2 / g22,
    )


def _validate_finite_witness() -> None:
    lu, _, omega, _, enstrophy, dissipation = _witness_core()
    _, _, _, _, _, _, r, y, z = exact_finite_witness_vectors()
    values = exact_finite_witness_scalars()
    centered_action = values[9]
    rho = values[10]
    b = values[12]
    residual_norm = values[17]
    v1 = values[18]
    v2 = values[19]
    gram_quadratic = values[24]
    if _diagonal_product(WITNESS_CURL_EIGENVALUES, omega) != lu:
        raise ValueError("B203 witness curl-square relation failed")
    if _dot(WITNESS_U, WITNESS_NONLINEARITY) or _dot(omega, WITNESS_NONLINEARITY):
        raise ValueError("B203 witness Euler orthogonality failed")
    if residual_norm != dissipation * enstrophy * centered_action * (1 - rho):
        raise ValueError("B203 witness residual square failed")
    if _dot(r, y) != v1 or _dot(r, z) != v2:
        raise ValueError("B203 witness invariant constraints failed")
    if residual_norm != gram_quadratic:
        raise ValueError("B203 witness two-constraint Gram equality failed")
    if b <= 0 or values[7] <= 0 or centered_action <= 0:
        raise ValueError("B203 witness nondegeneracy failed")


def exact_singular_gram_values() -> tuple[Fraction, ...]:
    return (
        Fraction(2),
        Fraction(2),
        Fraction(2),
        Fraction(),
        Fraction(3),
        Fraction(3),
        Fraction(5),
        Fraction(9, 2),
    )


def exact_singular_gram_vectors() -> tuple[ExactVector, ExactVector, ExactVector]:
    q = (Fraction(1), Fraction(1), Fraction())
    h = (Fraction(2), Fraction(1), Fraction())
    return q, q, h


def _validate_singular_gram() -> None:
    g11, g12, g22, determinant, v1, v2, trial_norm, quadratic = exact_singular_gram_values()
    q1, q2, trial_h = exact_singular_gram_vectors()
    if (_dot(q1, q1), _dot(q1, q2), _dot(q2, q2)) != (g11, g12, g22):
        raise ValueError("B203 singular Gram matrix reconstruction failed")
    if (_dot(trial_h, q1), _dot(trial_h, q2), _dot(trial_h, trial_h)) != (
        v1,
        v2,
        trial_norm,
    ):
        raise ValueError("B203 singular constraint reconstruction failed")
    trace = g11 + g22
    reconstructed = (g11 * v1**2 + 2 * g12 * v1 * v2 + g22 * v2**2) / trace**2
    if determinant or v1 != v2:
        raise ValueError("B203 singular range witness failed")
    if reconstructed != quadratic or trial_norm < quadratic:
        raise ValueError("B203 singular pseudoinverse dispatch failed")


def mathematical_digest(payload: B203MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _finite_witness() -> FiniteWitnessLedger:
    vectors = exact_finite_witness_vectors()
    values = exact_finite_witness_scalars()
    return FiniteWitnessLedger(
        interpretation=(
            "rational_finite_dimensional_helical_Hilbert_witness_for_the_algebra_not_an_NSE_state"
        ),
        u=ExactVector3.from_vector(vectors[0]),
        stokes_eigenvalues=ExactVector3.from_vector(vectors[1]),
        curl_eigenvalues=ExactVector3.from_vector(vectors[2]),
        nonlinearity=ExactVector3.from_vector(vectors[3]),
        n=ExactVector3.from_vector(vectors[4]),
        m=ExactVector3.from_vector(vectors[5]),
        r=ExactVector3.from_vector(vectors[6]),
        y=ExactVector3.from_vector(vectors[7]),
        z=ExactVector3.from_vector(vectors[8]),
        kinetic_energy=_rational(values[0]),
        enstrophy=_rational(values[1]),
        dissipation=_rational(values[2]),
        third_stokes=_rational(values[3]),
        stretching=_rational(values[4]),
        transfer=_rational(values[5]),
        x=_rational(values[6]),
        variance=_rational(values[7]),
        centered_transfer=_rational(values[8]),
        centered_action=_rational(values[9]),
        rho=_rational(values[10]),
        lambda_value=_rational(values[11]),
        b=_rational(values[12]),
        spectral_variance_a=_rational(values[13]),
        helicity=_rational(values[14]),
        helicity_stokes=_rational(values[15]),
        gamma=_rational(values[16]),
        residual_norm_squared=_rational(values[17]),
        v1=_rational(values[18]),
        v2=_rational(values[19]),
        gram=ExactGram2(
            g11=_rational(values[20]),
            g12=_rational(values[21]),
            g22=_rational(values[22]),
            determinant=_rational(values[23]),
        ),
        gram_quadratic=_rational(values[24]),
        first_constraint_bound=_rational(values[25]),
        second_constraint_bound=_rational(values[26]),
    )


def _singular_gram() -> SingularGramLedger:
    values = exact_singular_gram_values()
    vectors = exact_singular_gram_vectors()
    return SingularGramLedger(
        interpretation="rational_rank_one_Gram_dispatch_not_an_NSE_state",
        q1=ExactVector3.from_vector(vectors[0]),
        q2=ExactVector3.from_vector(vectors[1]),
        trial_h=ExactVector3.from_vector(vectors[2]),
        gram=ExactGram2(
            g11=_rational(values[0]),
            g12=_rational(values[1]),
            g22=_rational(values[2]),
            determinant=_rational(values[3]),
        ),
        v1=_rational(values[4]),
        v2=_rational(values[5]),
        trial_h_norm_squared=_rational(values[6]),
        pseudoinverse_quadratic=_rational(values[7]),
        vector_is_in_range=True,
        inconsistent_vector_is_rejected_by_range_condition=True,
    )


def build_b203_euler_invariant_residual_gap() -> B203EulerInvariantResidualGapCertificate:
    mathematics = B203MathematicalPayload(
        setting=SettingLedger(
            equation="u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)",
            domain="mean_zero_smooth_periodic_divergence_free_fields_on_T3",
            pairing="physical_L2_inner_product",
            homogeneous_norms=(
                "norm(f)_1_squared=inner(f,Lf)_norm(f)_minus1_squared=inner(f,L^-1f)"
            ),
            hypotheses="H>0_E>0_V>0_A_c>0_C>0",
            moments=(
                "H=inner(u,u)/2_E=inner(u,Lu)/2_D=inner(Lu,Lu)_Q3=inner(Lu,L2u)_"
                "S=inner(Lu,N)_T=inner(L2u,N)"
            ),
            centered_objects=(
                "x=D/(2E)_V=Q3/D-x_n=N-S*u/(2E)_m=(L-x)u_A_c=norm(n)_1_squared/(D*E)_C=2*(T-x*S)/D"
            ),
            inverse_stokes="L^-1_is_well_defined_on_mean_zero_fields",
        ),
        residual_identity=ResidualIdentityLedger(
            definitions="b=C/(2V)_r=n-b*m_rho=C^2/(4*E*A_c*V)",
            base_pairings=("norm(n)_1_squared=D*E*A_c_inner(n,Lm)=D*C/2_norm(m)_1_squared=D*V"),
            exact_square="norm(r)_1_squared=D*E*A_c*(1-rho)",
            cauchy_bound="0<=rho<=1",
        ),
        euler_invariants=EulerInvariantLedger(
            energy_orthogonality="inner(N,u)=0",
            vorticity_orthogonality="inner(N,omega)=0",
            variables=(
                "lambda=E/H_A=D-2*E^2/H_y=(L-lambda)u_K=inner(u,omega)_"
                "M=inner(Lu,omega)_Gamma=M-lambda*K_z=omega-K*u/(2H)"
            ),
            centered_orthogonality="inner(u,y)=inner(u,z)=inner(n,z)=0",
            direction_pairings="inner(m,y)=A_inner(m,z)=Gamma",
            residual_constraints="inner(r,y)=S-b*A_inner(r,z)=-b*Gamma",
        ),
        gram_bound=GramBoundLedger(
            vectors="f1=y_f2=z_v=(S-b*A,-b*Gamma)",
            gram="G_ij=inner(f_i,L^-1*f_j)",
            nondegenerate_diagonals="V>0_implies_g11>0_and_g22>0",
            range_proof=(
                "c_in_kernel(G)_implies_sum_i_c_i*f_i=0_in_H^-1_hence_c_dot_v=0_so_v_is_in_Range(G)"
            ),
            pseudoinverse_bound="norm(r)_1_squared>=v_transpose*G_plus*v",
            positive_definite_formula=("vT_Ginv_v=(g22*v1^2-2*g12*v1*v2+g11*v2^2)/(g11*g22-g12^2)"),
            rho_gap="rho<=1-(v_transpose*G_plus*v)/(D*E*A_c)",
            first_one_constraint="rho<=1-(S-b*A)^2/(g11*D*E*A_c)",
            second_one_constraint="rho<=1-b^2*Gamma^2/(g22*D*E*A_c)",
            singular_dispatch=(
                "the_Moore_Penrose_formula_remains_exact_for_singular_G_"
                "and_the_range_condition_is_automatic"
            ),
        ),
        consequences=ConsequenceLedger(
            equality_constraints="rho=1_implies_S=b*A_and_Gamma=0",
            positive_spectral_variance="V>0_implies_A>0",
            nonpositive_stretching="S<=0_and_A>0_implies_rho<1",
            helicity_mismatch="Gamma!=0_implies_rho<1",
            state_dependent_only=True,
            uniform_kappa_below_one=False,
        ),
        homochiral=HomochiralLedger(
            helical_setting=(
                "curl_mode_eigenvalues_are_sigma*abs(k)_with_one_fixed_sigma_in_{-1,1}"
            ),
            spectral_formula=("Gamma=sigma*sum_abs_u_k_squared*(mean(r^3)-mean(r)*mean(r^2))"),
            strict_covariance="Cov(r,r^2)>0_for_support_on_more_than_one_Stokes_shell",
            single_shell="single_shell_implies_V=0",
            corollary=("under_V>0_a_strictly_homochiral_state_has_Gamma!=0_and_therefore_rho<1"),
            mixed_chirality_required_for_nondegenerate_equality=True,
        ),
        finite_witness=_finite_witness(),
        singular_gram=_singular_gram(),
        truth=TruthBoundary(
            exact_residual_identity_certified=True,
            exact_gram_pseudoinverse_bound_certified=True,
            exact_one_constraint_bounds_certified=True,
            exact_homochiral_state_dependent_gap_certified=True,
            rational_finite_dimensional_algebra_witness_certified=True,
            rational_witness_is_nse_state=False,
            uniform_rho_gap_certified=False,
            centered_action_upper_budget_certified=False,
            trajectory_history_bound_certified=False,
            continuation_certified=False,
            global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B203EulerInvariantResidualGapCertificate(
        schema_version="b203-euler-invariant-residual-gap-v1",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def build_b203_summary(root: Path) -> B203EvidenceSummary:
    certificate = build_b203_euler_invariant_residual_gap()
    artifacts = tuple(
        EvidenceArtifact(
            role=role,
            path=path,
            sha256=hashlib.sha256((root / path).read_bytes()).hexdigest(),
        )
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B203EvidenceSummary(
        schema_version="b203-euler-invariant-residual-gap-summary-v1",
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


def verify_b203_summary(root: Path, summary_path: Path) -> B203EvidenceSummary:
    summary = B203EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        observed = hashlib.sha256((root / artifact.path).read_bytes()).hexdigest()
        if observed != artifact.sha256:
            raise ValueError(f"artifact digest mismatch: {artifact.role}")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate = B203EulerInvariantResidualGapCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B203 summary mathematical digest drifted")
    return summary


def _write_model(path: Path, model: _B203Model) -> None:
    path.write_text(model.model_dump_json(indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B203 exact certificate packet.")
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if arguments.command == "build":
        if len(arguments.paths) != 1:
            parser.error("build requires OUTPUT")
        _write_model(Path(arguments.paths[0]), build_b203_euler_invariant_residual_gap())
        return
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and SUMMARY")
    root = Path(arguments.paths[0])
    summary_path = Path(arguments.paths[1])
    if arguments.command == "summary":
        _write_model(summary_path, build_b203_summary(root))
        return
    verify_b203_summary(root, summary_path)


if __name__ == "__main__":
    main()
