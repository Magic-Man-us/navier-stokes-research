from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactPolynomial = tuple[Fraction, ...]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]
type IndependentlyAnchoredRole = Literal["proof", "research_record", "evidence_readme"]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_COMPENSATED_SHEAR_STRESS_AND_CUBIC_ROOT_TANGENCY_ONLY"] = (
    "EXACT_COMPENSATED_SHEAR_STRESS_AND_CUBIC_ROOT_TANGENCY_ONLY"
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    ("python_source", "src/ns_persistence/certification/compensated_shear_stress.py"),
    ("proof", "proofs/b213-compensated-shear-stress.md"),
    ("research_record", "research/b213-compensated-shear-stress.md"),
    ("evidence_readme", "research/runs/b213-compensated-shear-stress/README.md"),
    ("certificate", "research/runs/b213-compensated-shear-stress/b213-certificate.json"),
    ("test", "tests/test_b213_compensated_shear_stress.py"),
)

# These independent prose anchors are replaced only after the theorem text is frozen.
EXPECTED_INDEPENDENT_ARTIFACT_SHA256: tuple[
    tuple[IndependentlyAnchoredRole, str, Sha256Digest], ...
] = (
    (
        "proof",
        "proofs/b213-compensated-shear-stress.md",
        "60935e3d3341892ceb33794fba58d3411dfb07b41e565a352bff6c8690255571",
    ),
    (
        "research_record",
        "research/b213-compensated-shear-stress.md",
        "f7eeef8682f7e2755d735126b67ea3394bd60beac64dec11396909a99b909c8e",
    ),
    (
        "evidence_readme",
        "research/runs/b213-compensated-shear-stress/README.md",
        "7a9a479bca6660785bb6ce795a775c489df2288cc1e3c86c67ce8b14bedd1069",
    ),
)


class _B213Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B213Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self: Self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("B213 exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls: type[Self], value: Fraction) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self: Self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class PoleArithmeticLedger(_B213Model):
    f_factorization: Literal["f=(cos(z)+1)*(2*cos(z)-1)"]
    shifted_g0_factorization: Literal["g0-3=(3/2)*(cos(z)+1)*(2*cos(z)-3)"]
    reduced_multiplier: Literal["p=(g0-3)/f=(3/2)*(2*cos(z)-3)/(2*cos(z)-1)"]
    simple_root_cosine: ExactRational
    simple_root_f_second_derivative: ExactRational
    simple_root_g0_prime_over_f_prime: ExactRational
    positive_root_residue_sign: Literal[1]
    negative_root_residue_sign: Literal[-1]
    residue_squared: ExactRational
    double_root_cosine: ExactRational
    double_root_multiplier_value: ExactRational
    zero_root_g0_prime_over_f_prime: ExactRational
    other_f_prime_root_cosine: ExactRational
    f_at_other_f_prime_root: ExactRational
    exact_polynomial_replay: Literal[True]

    @model_validator(mode="after")
    def exact_values(self: Self) -> Self:
        observed = (
            self.simple_root_cosine.as_fraction(),
            self.simple_root_f_second_derivative.as_fraction(),
            self.simple_root_g0_prime_over_f_prime.as_fraction(),
            self.residue_squared.as_fraction(),
            self.double_root_cosine.as_fraction(),
            self.double_root_multiplier_value.as_fraction(),
            self.zero_root_g0_prime_over_f_prime.as_fraction(),
            self.other_f_prime_root_cosine.as_fraction(),
            self.f_at_other_f_prime_root.as_fraction(),
        )
        expected = (
            Fraction(1, 2),
            Fraction(3, 2),
            Fraction(1, 2),
            Fraction(3),
            Fraction(-1),
            Fraction(5, 2),
            Fraction(9, 10),
            Fraction(-1, 4),
            Fraction(-9, 8),
        )
        if observed != expected or not exact_polynomial_checks():
            raise ValueError("B213 exact trigonometric arithmetic drifted")
        return self


class FrequencySample(_B213Model):
    xi: SignedInteger
    eta: SignedInteger
    kappa_squared: PositiveInteger
    eta_squared_over_kappa_squared: ExactRational
    transverse_squared_ratio: ExactRational
    frequency_cancellation_squared: ExactRational
    half_lattice_representative: Literal[True]

    @model_validator(mode="after")
    def exact_frequency_values(self: Self) -> Self:
        values = frequency_values(self.xi, self.eta)
        observed = (
            self.kappa_squared,
            self.eta_squared_over_kappa_squared.as_fraction(),
            self.transverse_squared_ratio.as_fraction(),
            self.frequency_cancellation_squared.as_fraction(),
        )
        if observed != values:
            raise ValueError("B213 frequency cancellation sample drifted")
        if not canonical_half_lattice(self.xi, self.eta):
            raise ValueError("B213 frequency sample is not in the canonical half-lattice")
        return self

    @classmethod
    def from_mode(cls: type[Self], xi: SignedInteger, eta: SignedInteger) -> Self:
        kappa_squared, eta_ratio, transverse_ratio, cancellation = frequency_values(xi, eta)
        return cls(
            xi=xi,
            eta=eta,
            kappa_squared=kappa_squared,
            eta_squared_over_kappa_squared=ExactRational.from_fraction(eta_ratio),
            transverse_squared_ratio=ExactRational.from_fraction(transverse_ratio),
            frequency_cancellation_squared=ExactRational.from_fraction(cancellation),
            half_lattice_representative=True,
        )


class SettingLedger(_B213Model):
    equation: Literal[
        "N(v)=beta*(L-lambda(v))*v_with_N=-P((v_dot_grad)v)_L=-Delta_"
        "lambda(v)=inner(v,Lv)/inner(v,v)"
    ]
    base: Literal["v0=(cos(z)+cos(2z))*e1_lambda0=5/2"]
    g0: Literal["g0=(L-5/2)*v0=(3/2)*(cos(2z)-cos(z))*e1"]
    spaces: Literal["X=H^(s+2)_sigma0_and_output=H^s_for_every_fixed_s>3/2"]
    projection: Literal["Pi_h_is_full_xy_average_Q=I-Pi_h_and_h_has_Pi_h*h=0"]


class BlockReductionLedger(_B213Model):
    horizontal_frame: Literal[
        "e_parallel=(xi,eta,0)/kappa_e_perp=(-eta,xi,0)/kappa_kappa^2=xi^2+eta^2"
    ]
    decomposition: Literal["h=(i*w_prime/kappa)*e_parallel+t*e_perp+w*e3"]
    energy_norm: Literal["norm(w)_E_kappa^2=norm(w)_L2^2+kappa^(-2)*norm(w_prime)_L2^2"]
    first_component: Literal["h1=i*xi*w_prime/kappa^2-eta*t/kappa"]
    transverse_output: Literal["(Ah)_perp=-i*xi*f*t+(eta/kappa)*f_prime*w"]
    rayleigh_residual: Literal["R_kappa*w=f*(w_second-kappa^2*w)-f_second*w"]
    curl_identity: Literal["(curl(Ah))_perp=(xi/kappa)*R_kappa*w_up_to_orientation_sign"]
    quadratic_block: Literal[
        "Q_block=-2*cT*integral(g0_prime*((xi/kappa^2)*J+(eta/kappa)*Z))_"
        "J=Im(w_prime*conj(w))_Z=Re(w*conj(t))"
    ]
    transverse_identities: Literal[
        "Re((Ah)_perp*conj(t))=(eta/kappa)*f_prime*Z_and_Im(w*conj((Ah)_perp))=xi*f*Z"
    ]
    transverse_partition: Literal[
        "partition_uses_bounded_g0_prime/f_prime_or_nonzero_f_and_abs(eta)/(kappa*abs(xi))<=1"
    ]
    frequency_samples: tuple[FrequencySample, ...]


class PoleLemmaLedger(_B213Model):
    current_identity: Literal[
        "H=Im(R_kappa*w*conj(w))=f*J_prime_and_integral(g0_prime*J)=-integral(p*H)"
    ]
    root_trace: Literal["at_z=plus_or_minus_pi/3_R_kappa*w=-(3/2)*w_so_H(root)=0"]
    pole_lemma: Literal[
        "for_sigma>1/2_U_in_H^sigma_and_U(root)=0_imply_abs(integral(p*U))<=C*norm(U)_H^sigma"
    ]
    exponent_choice: Literal["choose_1/2<sigma<min(s-1,1)_which_is_possible_exactly_when_s>3/2"]
    product: Literal["H^sigma_times_H^1_maps_continuously_to_H^sigma_for_1/2<sigma<=1"]
    scalar_conclusion: Literal[
        "abs(integral(g0_prime*J))<=C_s*kappa*norm(w)_E_kappa*norm(R_kappa*w)_H^(s-1)"
    ]
    no_cutoff_commutator: Literal[
        "cutoffs_decompose_only_the_fixed_multiplier_p_and_never_commute_through_R_kappa"
    ]
    double_root: Literal[
        "p_is_smooth_at_z=pi_with_value_5/2_so_double_root_concentration_is_regular"
    ]


class SummationLedger(_B213Model):
    nonzero_streamwise_cancellation: Literal[
        "abs(xi)/kappa^2_times_kappa_times_kappa/abs(xi)=1_uniformly"
    ]
    streamwise_zero: Literal[
        "xi=0_eta_nonzero_gives_Ah=-f_prime*w*e1_and_"
        "norm(g0_prime*w)_L2<=C*norm(f_prime*w)_H1_by_Hardy"
    ]
    half_lattice: Literal[
        "Lambda_plus={(xi,eta):xi>0}_union_{(0,eta):eta>0}_counts_each_real_conjugate_pair_once"
    ]
    block_sum: Literal[
        "horizontal_Fourier_orthogonality_and_Cauchy_Schwarz_sum_the_uniform_block_bounds"
    ]
    theorem: Literal["for_every_s>3/2_abs(inner(Pi_h*N(h),g0))<=C_s*norm(h)_L2*norm(DN(v0)h)_H^s"]


class RootCorollaryLedger(_B213Model):
    split: Literal["S=Pi_h*v_r=(I-Pi_h)*v_a=S-v0"]
    cross_term_definition: Literal["B(a,r)=DN(a)r"]
    horizontal_identity: Literal["Pi_h*N(v)=Pi_h*N(r)"]
    nonzero_horizontal_equation: Literal["DN(v0)r=beta*(L-lambda(v))*r-B(a,r)-(I-Pi_h)*N(r)"]
    derivative_safe_bound: Literal[
        "norm(DN(v0)r)_H^s<=C_s*(abs(beta)*norm(r)_X+norm(a)_X*norm(r)_X+norm(r)_X^2)"
    ]
    scalar_bound: Literal["abs(beta)<=C_s*norm(r)_L2*norm(DN(v0)r)_H^s_near_v0"]
    conclusion: Literal[
        "abs(beta)<=C_s*norm(r)_X^2*(norm(Pi_h*v-v0)_X+norm(r)_X)<=C_s*norm(v-v0)_X^3"
    ]


class TruthBoundary(_B213Model):
    compensated_stress_estimate_certified: Literal[True]
    local_cubic_stationary_root_tangency_certified: Literal[True]
    smooth_flat_roots_excluded: Literal[False]
    smooth_flat_branches_excluded: Literal[False]
    uniform_isolation_radius_certified: Literal[False]
    navier_stokes_trajectory_controlled: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B213MathematicalPayload(_B213Model):
    setting: SettingLedger
    pole_arithmetic: PoleArithmeticLedger
    block_reduction: BlockReductionLedger
    pole_lemma: PoleLemmaLedger
    summation: SummationLedger
    root_corollary: RootCorollaryLedger
    truth: TruthBoundary


class B213CompensatedShearStressCertificate(_B213Model):
    schema_version: Literal["b213-compensated-shear-stress-v1"]
    verdict: Literal["EXACT_COMPENSATED_SHEAR_STRESS_AND_CUBIC_ROOT_TANGENCY_ONLY"]
    target_source_sha256: Sha256Digest
    mathematics: B213MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self: Self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B213 mathematical digest drifted")
        return self


class EvidenceArtifact(_B213Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B213EvidenceSummary(_B213Model):
    schema_version: Literal["b213-compensated-shear-stress-summary-v1"]
    verdict: Literal["EXACT_COMPENSATED_SHEAR_STRESS_AND_CUBIC_ROOT_TANGENCY_ONLY"]
    mathematical_sha256: Sha256Digest
    artifacts: tuple[EvidenceArtifact, ...]

    @model_validator(mode="after")
    def artifact_closure(self: Self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B213 evidence artifact roles or paths drifted")
        return self


def _polynomial_multiply(left: ExactPolynomial, right: ExactPolynomial) -> ExactPolynomial:
    output = [Fraction() for _ in range(len(left) + len(right) - 1)]
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            output[left_index + right_index] += left_value * right_value
    return tuple(output)


def _polynomial_scale(value: ExactPolynomial, scalar: Fraction) -> ExactPolynomial:
    return tuple(scalar * coefficient for coefficient in value)


def _polynomial_value(polynomial: ExactPolynomial, value: Fraction) -> Fraction:
    result = Fraction()
    for coefficient in reversed(polynomial):
        result = result * value + coefficient
    return result


def exact_polynomial_checks() -> bool:
    c_plus_one = (Fraction(1), Fraction(1))
    two_c_minus_one = (Fraction(-1), Fraction(2))
    two_c_minus_three = (Fraction(-3), Fraction(2))
    f = (Fraction(-1), Fraction(1), Fraction(2))
    g0_minus_three = (Fraction(-9, 2), Fraction(-3, 2), Fraction(3))
    p_numerator = _polynomial_scale(two_c_minus_three, Fraction(3, 2))
    simple_cosine = Fraction(1, 2)
    double_cosine = Fraction(-1)
    f_second_in_z = (Fraction(4), Fraction(-1), Fraction(-8))

    def f_prime_factor(cosine: Fraction) -> Fraction:
        return -(1 + 4 * cosine)

    def g0_prime_factor(cosine: Fraction) -> Fraction:
        return Fraction(3, 2) * (1 - 4 * cosine)

    residue_numerator = _polynomial_value(p_numerator, simple_cosine)
    residue_denominator_derivative_squared = 4 * (1 - simple_cosine * simple_cosine)
    return all(
        (
            _polynomial_multiply(c_plus_one, two_c_minus_one) == f,
            _polynomial_scale(_polynomial_multiply(c_plus_one, two_c_minus_three), Fraction(3, 2))
            == g0_minus_three,
            _polynomial_value(f_second_in_z, simple_cosine) == Fraction(3, 2),
            g0_prime_factor(simple_cosine) / f_prime_factor(simple_cosine) == Fraction(1, 2),
            residue_numerator * residue_numerator / residue_denominator_derivative_squared
            == Fraction(3),
            _polynomial_value(p_numerator, double_cosine)
            / _polynomial_value(two_c_minus_one, double_cosine)
            == Fraction(5, 2),
            g0_prime_factor(Fraction(1)) / f_prime_factor(Fraction(1)) == Fraction(9, 10),
            _polynomial_value(f, Fraction(-1, 4)) == Fraction(-9, 8),
        )
    )


def canonical_half_lattice(xi: SignedInteger, eta: SignedInteger) -> bool:
    return xi > 0 or (xi == 0 and eta > 0)


def frequency_values(
    xi: SignedInteger,
    eta: SignedInteger,
) -> tuple[PositiveInteger, Fraction, Fraction, Fraction]:
    if xi == 0:
        raise ValueError("B213 nonzero-streamwise frequency sample requires xi nonzero")
    kappa_squared = xi * xi + eta * eta
    eta_ratio = Fraction(eta * eta, kappa_squared)
    transverse_ratio = Fraction(eta * eta, kappa_squared * xi * xi)
    cancellation_squared = Fraction(
        xi * xi * kappa_squared * kappa_squared,
        kappa_squared * kappa_squared * xi * xi,
    )
    return kappa_squared, eta_ratio, transverse_ratio, cancellation_squared


def _rational(value: Fraction) -> ExactRational:
    return ExactRational.from_fraction(value)


def _pole_arithmetic() -> PoleArithmeticLedger:
    return PoleArithmeticLedger(
        f_factorization="f=(cos(z)+1)*(2*cos(z)-1)",
        shifted_g0_factorization="g0-3=(3/2)*(cos(z)+1)*(2*cos(z)-3)",
        reduced_multiplier="p=(g0-3)/f=(3/2)*(2*cos(z)-3)/(2*cos(z)-1)",
        simple_root_cosine=_rational(Fraction(1, 2)),
        simple_root_f_second_derivative=_rational(Fraction(3, 2)),
        simple_root_g0_prime_over_f_prime=_rational(Fraction(1, 2)),
        positive_root_residue_sign=1,
        negative_root_residue_sign=-1,
        residue_squared=_rational(Fraction(3)),
        double_root_cosine=_rational(Fraction(-1)),
        double_root_multiplier_value=_rational(Fraction(5, 2)),
        zero_root_g0_prime_over_f_prime=_rational(Fraction(9, 10)),
        other_f_prime_root_cosine=_rational(Fraction(-1, 4)),
        f_at_other_f_prime_root=_rational(Fraction(-9, 8)),
        exact_polynomial_replay=True,
    )


def mathematical_digest(payload: B213MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_independent_artifacts(root: Path) -> None:
    for role, relative_path, expected_sha256 in EXPECTED_INDEPENDENT_ARTIFACT_SHA256:
        if _sha256(root / relative_path) != expected_sha256:
            raise ValueError(f"B213 independent artifact digest mismatch: {role}")


def build_b213_compensated_shear_stress(root: Path) -> B213CompensatedShearStressCertificate:
    verify_independent_artifacts(root)
    mathematics = B213MathematicalPayload(
        setting=SettingLedger(
            equation=(
                "N(v)=beta*(L-lambda(v))*v_with_N=-P((v_dot_grad)v)_L=-Delta_"
                "lambda(v)=inner(v,Lv)/inner(v,v)"
            ),
            base="v0=(cos(z)+cos(2z))*e1_lambda0=5/2",
            g0="g0=(L-5/2)*v0=(3/2)*(cos(2z)-cos(z))*e1",
            spaces="X=H^(s+2)_sigma0_and_output=H^s_for_every_fixed_s>3/2",
            projection="Pi_h_is_full_xy_average_Q=I-Pi_h_and_h_has_Pi_h*h=0",
        ),
        pole_arithmetic=_pole_arithmetic(),
        block_reduction=BlockReductionLedger(
            horizontal_frame=(
                "e_parallel=(xi,eta,0)/kappa_e_perp=(-eta,xi,0)/kappa_kappa^2=xi^2+eta^2"
            ),
            decomposition="h=(i*w_prime/kappa)*e_parallel+t*e_perp+w*e3",
            energy_norm=("norm(w)_E_kappa^2=norm(w)_L2^2+kappa^(-2)*norm(w_prime)_L2^2"),
            first_component="h1=i*xi*w_prime/kappa^2-eta*t/kappa",
            transverse_output="(Ah)_perp=-i*xi*f*t+(eta/kappa)*f_prime*w",
            rayleigh_residual="R_kappa*w=f*(w_second-kappa^2*w)-f_second*w",
            curl_identity=("(curl(Ah))_perp=(xi/kappa)*R_kappa*w_up_to_orientation_sign"),
            quadratic_block=(
                "Q_block=-2*cT*integral(g0_prime*((xi/kappa^2)*J+(eta/kappa)*Z))_"
                "J=Im(w_prime*conj(w))_Z=Re(w*conj(t))"
            ),
            transverse_identities=(
                "Re((Ah)_perp*conj(t))=(eta/kappa)*f_prime*Z_and_Im(w*conj((Ah)_perp))=xi*f*Z"
            ),
            transverse_partition=(
                "partition_uses_bounded_g0_prime/f_prime_or_nonzero_f_and_"
                "abs(eta)/(kappa*abs(xi))<=1"
            ),
            frequency_samples=tuple(
                FrequencySample.from_mode(xi, eta) for xi, eta in ((1, 0), (1, 1), (2, 5), (7, -3))
            ),
        ),
        pole_lemma=PoleLemmaLedger(
            current_identity=(
                "H=Im(R_kappa*w*conj(w))=f*J_prime_and_integral(g0_prime*J)=-integral(p*H)"
            ),
            root_trace="at_z=plus_or_minus_pi/3_R_kappa*w=-(3/2)*w_so_H(root)=0",
            pole_lemma=(
                "for_sigma>1/2_U_in_H^sigma_and_U(root)=0_imply_"
                "abs(integral(p*U))<=C*norm(U)_H^sigma"
            ),
            exponent_choice=("choose_1/2<sigma<min(s-1,1)_which_is_possible_exactly_when_s>3/2"),
            product="H^sigma_times_H^1_maps_continuously_to_H^sigma_for_1/2<sigma<=1",
            scalar_conclusion=(
                "abs(integral(g0_prime*J))<=C_s*kappa*norm(w)_E_kappa*norm(R_kappa*w)_H^(s-1)"
            ),
            no_cutoff_commutator=(
                "cutoffs_decompose_only_the_fixed_multiplier_p_and_never_commute_through_R_kappa"
            ),
            double_root=(
                "p_is_smooth_at_z=pi_with_value_5/2_so_double_root_concentration_is_regular"
            ),
        ),
        summation=SummationLedger(
            nonzero_streamwise_cancellation=(
                "abs(xi)/kappa^2_times_kappa_times_kappa/abs(xi)=1_uniformly"
            ),
            streamwise_zero=(
                "xi=0_eta_nonzero_gives_Ah=-f_prime*w*e1_and_"
                "norm(g0_prime*w)_L2<=C*norm(f_prime*w)_H1_by_Hardy"
            ),
            half_lattice=(
                "Lambda_plus={(xi,eta):xi>0}_union_{(0,eta):eta>0}_"
                "counts_each_real_conjugate_pair_once"
            ),
            block_sum=(
                "horizontal_Fourier_orthogonality_and_Cauchy_Schwarz_sum_the_uniform_block_bounds"
            ),
            theorem=("for_every_s>3/2_abs(inner(Pi_h*N(h),g0))<=C_s*norm(h)_L2*norm(DN(v0)h)_H^s"),
        ),
        root_corollary=RootCorollaryLedger(
            split="S=Pi_h*v_r=(I-Pi_h)*v_a=S-v0",
            cross_term_definition="B(a,r)=DN(a)r",
            horizontal_identity="Pi_h*N(v)=Pi_h*N(r)",
            nonzero_horizontal_equation=("DN(v0)r=beta*(L-lambda(v))*r-B(a,r)-(I-Pi_h)*N(r)"),
            derivative_safe_bound=(
                "norm(DN(v0)r)_H^s<=C_s*(abs(beta)*norm(r)_X+norm(a)_X*norm(r)_X+norm(r)_X^2)"
            ),
            scalar_bound="abs(beta)<=C_s*norm(r)_L2*norm(DN(v0)r)_H^s_near_v0",
            conclusion=(
                "abs(beta)<=C_s*norm(r)_X^2*(norm(Pi_h*v-v0)_X+norm(r)_X)<=C_s*norm(v-v0)_X^3"
            ),
        ),
        truth=TruthBoundary(
            compensated_stress_estimate_certified=True,
            local_cubic_stationary_root_tangency_certified=True,
            smooth_flat_roots_excluded=False,
            smooth_flat_branches_excluded=False,
            uniform_isolation_radius_certified=False,
            navier_stokes_trajectory_controlled=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B213CompensatedShearStressCertificate(
        schema_version="b213-compensated-shear-stress-v1",
        verdict=VERDICT,
        target_source_sha256=_sha256(Path(__file__).resolve()),
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def _model_bytes(model: _B213Model) -> bytes:
    return (model.model_dump_json(indent=2) + "\n").encode()


def build_b213_summary(root: Path) -> B213EvidenceSummary:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B213CompensatedShearStressCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b213_compensated_shear_stress(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B213 canonical certificate bytes drifted")
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B213EvidenceSummary(
        schema_version="b213-compensated-shear-stress-summary-v1",
        verdict=VERDICT,
        mathematical_sha256=certificate.mathematical_sha256,
        artifacts=artifacts,
    )


def verify_b213_summary(root: Path, summary_path: Path) -> B213EvidenceSummary:
    summary_bytes = summary_path.read_bytes()
    summary = B213EvidenceSummary.model_validate_json(summary_bytes, strict=True)
    for artifact in summary.artifacts:
        if _sha256(root / artifact.path) != artifact.sha256:
            raise ValueError(f"B213 artifact digest mismatch: {artifact.role}")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B213CompensatedShearStressCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b213_compensated_shear_stress(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B213 canonical certificate bytes drifted")
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B213 summary mathematical digest drifted")
    verify_independent_artifacts(root)
    canonical_summary = build_b213_summary(root)
    if summary_bytes != _model_bytes(canonical_summary):
        raise ValueError("B213 canonical summary bytes drifted")
    return summary


def _write_model(path: Path, model: _B213Model) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_model_bytes(model))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B213 compensated shear-stress packet.")
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and OUTPUT_OR_SUMMARY")
    root = Path(arguments.paths[0])
    output = Path(arguments.paths[1])
    if arguments.command == "build":
        _write_model(output, build_b213_compensated_shear_stress(root))
        return
    if arguments.command == "summary":
        _write_model(output, build_b213_summary(root))
        return
    verify_b213_summary(root, output)


if __name__ == "__main__":
    main()
