from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import finite_mode_nonzero_beta_isolation as b210
from ns_persistence.certification import shear_kernel_rigidity as b208

type GaussianRational = tuple[Fraction, Fraction]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type ExactField = dict[Mode, ExactVector]
type Mode = tuple[int, int, int]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]
type IndependentlyAnchoredRole = Literal["proof", "research_record", "evidence_readme"]
type DependencyRole = Literal[
    "python_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "summary",
    "test",
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_HORIZONTAL_GATE_ESCAPE_AND_INVERSE_NO_GO_ONLY"] = (
    "EXACT_HORIZONTAL_GATE_ESCAPE_AND_INVERSE_NO_GO_ONLY"
)
B208_COMMIT: Literal["e5a9941"] = "e5a9941"
B208_TAG: Literal["breakthrough-208-shear-kernel-taylor-obstruction"] = (
    "breakthrough-208-shear-kernel-taylor-obstruction"
)
B208_VERDICT: Literal["EXACT_SHEAR_KERNEL_QUADRATIC_AND_CUBIC_TAYLOR_OBSTRUCTION_ONLY"] = (
    "EXACT_SHEAR_KERNEL_QUADRATIC_AND_CUBIC_TAYLOR_OBSTRUCTION_ONLY"
)
B208_MATHEMATICAL_SHA256: Sha256Digest = (
    "b1860a38e0192dc91d55c051b602296b93d9b1ce21f65e32333f6b01da1bc998"
)
B210_COMMIT: Literal["c383908"] = "c383908"
B210_TAG: Literal["breakthrough-210-finite-mode-eigenstate-isolation"] = (
    "breakthrough-210-finite-mode-eigenstate-isolation"
)
B210_VERDICT: Literal[
    "EXACT_FIXED_FINITE_MODE_NONZERO_BETA_ISOLATION_AND_FREQUENCY_ESCAPE_ONLY"
] = "EXACT_FIXED_FINITE_MODE_NONZERO_BETA_ISOLATION_AND_FREQUENCY_ESCAPE_ONLY"
B210_MATHEMATICAL_SHA256: Sha256Digest = (
    "0df2093a41e7797ece5a1b56218a508165a394665d147b5d236f2de2d6497a93"
)

EXPECTED_B208_ARTIFACTS: tuple[tuple[DependencyRole, str, Sha256Digest], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/shear_kernel_rigidity.py",
        "e80b0af066b9c39e7180a49e9a8da0c17b4eb34ba1885ba180edc0e78754caca",
    ),
    (
        "proof",
        "proofs/b208-shear-kernel-rigidity.md",
        "0b009aa3b9f58a27784d53990ad5d5b7d1057e591ffc0a75ae413519092ad439",
    ),
    (
        "research_record",
        "research/b208-shear-kernel-rigidity.md",
        "73643aecd1948ff773003765e42d3013463df53fb1ed6e04b582f9c362a74311",
    ),
    (
        "evidence_readme",
        "research/runs/b208-shear-kernel-rigidity/README.md",
        "957e22660938edb9da17d8b0faa2966c14565095979848d74256d7c58a4b3b65",
    ),
    (
        "certificate",
        "research/runs/b208-shear-kernel-rigidity/b208-certificate.json",
        "a67c7a93ede319ccf498d47bf561afe8ba8f8aec75ab0a03d1f17368d5cc56bb",
    ),
    (
        "summary",
        "research/runs/b208-shear-kernel-rigidity/b208-summary.json",
        "b35f651afccc78699e73bb07799ff23310ff964c65e6b17dbffe5ce258b0c135",
    ),
    (
        "test",
        "tests/test_b208_shear_kernel_rigidity.py",
        "55d000642544cae47f5e8d26076e04bb19189d55b176217415ebcd128ebe23df",
    ),
)

EXPECTED_B210_ARTIFACTS: tuple[tuple[DependencyRole, str, Sha256Digest], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/finite_mode_nonzero_beta_isolation.py",
        "bd58fdf82e45dd014e4cbb866b834c07b5b542863c350aea09f34d41e76fc470",
    ),
    (
        "proof",
        "proofs/b210-finite-mode-nonzero-beta-isolation.md",
        "6c725f9879e265ff66d4b3f0a511acd90fa5bf618921a7f53dddb671fa7a40cc",
    ),
    (
        "research_record",
        "research/b210-finite-mode-nonzero-beta-isolation.md",
        "ff4aba468598e9856b5400e49d4066d8da33da82c03f12fe343d2dc8d9db0ab2",
    ),
    (
        "evidence_readme",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/README.md",
        "124d766ef7cabd1807c6f0fe33a12f2d248f7eb6b5b561ba191f77c68e13cb1a",
    ),
    (
        "certificate",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/b210-certificate.json",
        "c95609499a1f8409a2c2e7e0e6fd522c736b5097e7f05787131d56294fc7ab8b",
    ),
    (
        "summary",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/b210-summary.json",
        "adcecefc87ad11c5ca874855611bad15120d17504f19779e4bdba4275f41e4dd",
    ),
    (
        "test",
        "tests/test_b210_finite_mode_nonzero_beta_isolation.py",
        "401dccfb82f691d01626c169763eddb475a2442283df51e7889cfb268bf3d740",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/horizontal_gate_escape_no_go.py",
    ),
    ("proof", "proofs/b211-horizontal-gate-escape-no-go.md"),
    ("research_record", "research/b211-horizontal-gate-escape-no-go.md"),
    (
        "evidence_readme",
        "research/runs/b211-horizontal-gate-escape-no-go/README.md",
    ),
    (
        "certificate",
        "research/runs/b211-horizontal-gate-escape-no-go/b211-certificate.json",
    ),
    ("test", "tests/test_b211_horizontal_gate_escape_no_go.py"),
)

# Literal prose anchors prevent a coordinated artifact-and-summary re-sign from silently
# changing the theorem statement. They are replaced only after the prose is frozen.
EXPECTED_INDEPENDENT_ARTIFACT_SHA256: tuple[
    tuple[IndependentlyAnchoredRole, str, Sha256Digest], ...
] = (
    (
        "proof",
        "proofs/b211-horizontal-gate-escape-no-go.md",
        "e3d2f49c75d8c3b6e3cb727d1e357d82b45eba046c9a9246f3531bf29b245a1a",
    ),
    (
        "research_record",
        "research/b211-horizontal-gate-escape-no-go.md",
        "e006c37b816822d48bb36d11b795c6bf69d8e2d9499f64f9543c312636be39b1",
    ),
    (
        "evidence_readme",
        "research/runs/b211-horizontal-gate-escape-no-go/README.md",
        "123bdad44289dfa6165d59781af5f791a1ef3d967001e27eebc4f015761b7ef5",
    ),
)


class _B211Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B211Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class WaveVector(_B211Model):
    first: SignedInteger
    second: SignedInteger
    third: SignedInteger

    @classmethod
    def from_tuple(cls, value: Mode) -> Self:
        return cls(first=value[0], second=value[1], third=value[2])

    def as_tuple(self) -> Mode:
        return self.first, self.second, self.third


class ExactGaussian(_B211Model):
    real: ExactRational
    imaginary: ExactRational

    @classmethod
    def from_tuple(cls, value: GaussianRational) -> Self:
        return cls(
            real=ExactRational.from_fraction(value[0]),
            imaginary=ExactRational.from_fraction(value[1]),
        )

    def as_tuple(self) -> GaussianRational:
        return self.real.as_fraction(), self.imaginary.as_fraction()


class ExactFourierOutput(_B211Model):
    mode: WaveVector
    first: ExactGaussian
    second: ExactGaussian
    third: ExactGaussian

    @classmethod
    def from_item(cls, item: tuple[Mode, ExactVector]) -> Self:
        mode, vector = item
        return cls(
            mode=WaveVector.from_tuple(mode),
            first=ExactGaussian.from_tuple(vector[0]),
            second=ExactGaussian.from_tuple(vector[1]),
            third=ExactGaussian.from_tuple(vector[2]),
        )


class DependencyArtifact(_B211Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class DependencyLedger(_B211Model):
    b208_commit: Literal["e5a9941"]
    b208_tag: Literal["breakthrough-208-shear-kernel-taylor-obstruction"]
    b208_verdict: Literal["EXACT_SHEAR_KERNEL_QUADRATIC_AND_CUBIC_TAYLOR_OBSTRUCTION_ONLY"]
    b208_mathematical_sha256: Sha256Digest
    b208_artifacts: tuple[DependencyArtifact, ...]
    b210_commit: Literal["c383908"]
    b210_tag: Literal["breakthrough-210-finite-mode-eigenstate-isolation"]
    b210_verdict: Literal[
        "EXACT_FIXED_FINITE_MODE_NONZERO_BETA_ISOLATION_AND_FREQUENCY_ESCAPE_ONLY"
    ]
    b210_mathematical_sha256: Sha256Digest
    b210_artifacts: tuple[DependencyArtifact, ...]

    @model_validator(mode="after")
    def exact_dependencies(self) -> Self:
        observed_b208 = tuple(
            (artifact.role, artifact.path, artifact.sha256) for artifact in self.b208_artifacts
        )
        observed_b210 = tuple(
            (artifact.role, artifact.path, artifact.sha256) for artifact in self.b210_artifacts
        )
        if observed_b208 != EXPECTED_B208_ARTIFACTS:
            raise ValueError("B211 B208 dependency artifact closure drifted")
        if observed_b210 != EXPECTED_B210_ARTIFACTS:
            raise ValueError("B211 B210 dependency artifact closure drifted")
        if self.b208_mathematical_sha256 != B208_MATHEMATICAL_SHA256:
            raise ValueError("B211 B208 mathematical digest drifted")
        if self.b210_mathematical_sha256 != B210_MATHEMATICAL_SHA256:
            raise ValueError("B211 B210 mathematical digest drifted")
        return self


class SettingLedger(_B211Model):
    equation: Literal[
        "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=-P((v_dot_grad)v)_"
        "L=-Delta_lambda(v)=inner(v,Lv)/inner(v,v)"
    ]
    base: Literal["v0=(cos(z)+cos(2z))*e1_lambda0=5/2"]
    spaces: Literal["X=H^(s+2)_sigma_0_Y=H^s_sigma_0_for_fixed_s>3/2"]
    projection: Literal["Pi_h_is_full_xy_average_and_Q=I-Pi_h_so_Pi_h_v_is_a_horizontal_shear"]
    norm: Literal["L2_norm_and_inner_product_are_normalized_by_(2pi)^(-3)"]


class HorizontalGateLedger(_B211Model):
    shear_split: Literal["v=S+r_with_S=Pi_h_v_and_r=Qv"]
    identity: Literal[
        "Pi_h*N(v)=Pi_h*N(r)_because_N(S)=0_and_each_cross_term_has_nonzero_horizontal_wavevector"
    ]
    g0: Literal["g0=(L-5/2)*v0=(3/2)*(cos(2z)-cos(z))*e1"]
    ell: Literal["ell(y)=inner(Pi_h*y,g0)/norm(g0)^2_with_norm(g0)^2=9/4"]
    integration_by_parts: Literal["inner(N(r),g0)=inner((r_dot_grad)g0,r)=average(g0_prime*r3*r1)"]
    sharp_bound: Literal[
        "norm(g0_prime)_infinity<=9/2_and_abs(r1*r3)<=half*(r1^2+r3^2)_give_abs(ell(N(r)))<=norm(r)_L2^2"
    ]
    neighborhood: Literal["U={v_nonzero:ell((L-lambda(v))*v)>1/2}_is_open_and_contains_v0"]
    conclusion: Literal[
        "every_root_with_ell((L-lambda(v))*v)>=1/2_satisfies_abs(beta)<=2*norm(Q(v-v0))_L2^2"
    ]


class HighPairLedger(_B211Model):
    modes: Literal["p1=(N,0,-N)_q1=(-N,0,N+1)_p2=(0,N,-N)_q2=(0,-N,N+2)"]
    polarizations: Literal["a_p1=(1,0,1)_a_q1=(1,0,N/(N+1))_a_p2=(0,1,1)_a_q2=e1"]
    coefficients: Literal[
        "r_p1=A1*a_p1_r_q1=-i*A1*a_q1_r_p2=A2*a_p2_r_q2=+i*A2*a_q2_plus_conjugates"
    ]
    divergence_free_and_Hermitian: Literal[True]
    normalized_nonzero_outputs: tuple[ExactFourierOutput, ...]
    horizontal_output_modes: tuple[WaveVector, WaveVector, WaveVector, WaveVector]
    horizontal_formula: Literal[
        "N(r)_plus_or_minus_e3=-C_N*A1^2*e1_N(r)_plus_or_minus_2e3=2*A2^2*e1_C_N=(2N+1)/(N+1)"
    ]
    zero_output: Literal["N(r)_0=0_exactly"]
    nonhorizontal_mode: WaveVector
    nonhorizontal_formula: Literal[
        "N(r)_(N,N,-2N)=(4i/3)*N*A1*A2*(1,1,1)_and_no_shear_cross_term_has_this_horizontal_wavevector"
    ]
    full_convolution_enumerated: Literal[True]


class ProjectedFamilyLedger(_B211Model):
    sample_N: PositiveInteger
    decay_exponent_d: PositiveInteger
    a1: ExactRational
    C_N: ExactRational
    H1: ExactRational
    D1: ExactRational
    E1: ExactRational
    E2: ExactRational
    A1_squared: ExactRational
    A2_squared: ExactRational
    beta: ExactRational
    rayleigh_quotient: ExactRational
    horizontal_residual_e3: ExactRational
    horizontal_residual_2e3: ExactRational
    nonhorizontal_residual_squared_factor: ExactRational
    exact_definition: Literal[
        "S_N=5/2_a1=1+N^(-2d+2)_A1^2=(3/4)*(a1^2-1)/(E1+C_N*E2/(2a1))_A2^2=C_N*A1^2/(2a1)_beta=(8/3)*A2^2"
    ]
    asymptotic_ledger: Literal[
        "A1^2~(3/56)N^(-2d)_A2^2~(3/56)N^(-2d)_beta~(1/7)N^(-2d)_norm(r)_H^(s+2)=Theta(N^(s+2-d))"
    ]
    convergence_condition: Literal[
        "any_integer_d>s+2_gives_v_N_to_v0_in_X_and_beta_N_to_zero_and_d=s+4_when_integral_gives_norm(r)=Theta(N^-2)"
    ]
    projected_equation_only: Literal[True]
    full_root: Literal[False]

    @model_validator(mode="after")
    def exact_sample(self) -> Self:
        values = projected_family_values(self.sample_N, self.decay_exponent_d)
        observed = (
            self.a1.as_fraction(),
            self.C_N.as_fraction(),
            self.H1.as_fraction(),
            self.D1.as_fraction(),
            self.E1.as_fraction(),
            self.E2.as_fraction(),
            self.A1_squared.as_fraction(),
            self.A2_squared.as_fraction(),
            self.beta.as_fraction(),
            self.rayleigh_quotient.as_fraction(),
            self.horizontal_residual_e3.as_fraction(),
            self.horizontal_residual_2e3.as_fraction(),
            self.nonhorizontal_residual_squared_factor.as_fraction(),
        )
        if observed != values:
            raise ValueError("B211 projected family exact sample drifted")
        if self.projected_equation_only is not True or self.full_root is not False:
            raise ValueError("B211 projected/full truth boundary drifted")
        return self


class SequentialNoGoLedger(_B211Model):
    hypothesis: Literal[
        "exact_roots_(v_j,beta_j)_to_(v0,0)_in_X_times_R_with_beta_j_nonzero_"
        "r_j=Q(v_j-v0)_epsilon_j=norm(r_j)_X"
    ]
    epsilon_positive: Literal[
        "eventually_epsilon_j>0_because_epsilon=0_and_beta_nonzero_force_a_horizontal_single_Stokes_shell_but_lambda_near_5/2_lies_strictly_between_2_and_4"
    ]
    normalized_equation: Literal[
        "DN0*q_j+Q*B(Pi_h(v_j)-v0,q_j)+epsilon_j*Q*N(q_j)=beta_j*(L-lambda(v_j))*q_j"
    ]
    compactness: Literal[
        "q_j_weakly_compact_in_X_and_Rellich_strong_in_H^(s+1)_so_every_subsequence_has_a_limit_in_ker(DN0)_intersect_range(Q)"
    ]
    kernel_use: Literal["B208_gives_each_limit_h=H(y,z)*e1_with_zero_y_mean_and_therefore_N(h)=0"]
    nonlinear_limit: Literal["continuity_H^(s+1)_to_H^s_gives_Pi_h*N(q_j)_to_zero"]
    exact_scalar_equation: Literal["epsilon_j^2*ell(Pi_h*N(q_j))=beta_j*ell((L-lambda(v_j))*v_j)"]
    conclusion: Literal["beta_j/epsilon_j^2_to_zero"]


class InverseNoGoLedger(_B211Model):
    toroidal_packet: Literal[
        "h_delta=(0,phi((z-pi)/delta)*sin(x),0)_is_divergence_free_and_N(h_delta)=0"
    ]
    exact_linearization: Literal[
        "DN(v0)h_delta=(0,-f(z)*phi((z-pi)/delta)*cos(x),0)_with_f=cos(z)+cos(2z)"
    ]
    double_zero: Literal["f(pi+x)=-(3/2)*x^2+O(x^4)"]
    quasimode_ratio: Literal[
        "for_nonzero_smooth_compactly_supported_phi_the_H^s_output_over_H^(s+2)_input_ratio_is_Theta(delta^4)"
    ]
    compact_operator: Literal[
        "DN(v0):H^(s+2)_streamwise_nonzero_to_H^s_factors_through_H^(s+1)_and_is_compact"
    ]
    nonclosed_range: Literal[
        "B208_injectivity_on_streamwise_nonzero_blocks_plus_infinite_dimension_imply_the_compact_range_is_not_closed_and_no_bounded_inverse_exists"
    ]
    fourier_witness: Literal["h_N=cos(Nx)*e2_has_N(h_N)=0_and_inverse_ratio_Theta(N^-1)"]
    fourier_ratio_squared: Literal["N^2*((1+N^2+1)^s+(1+N^2+4)^s)/(2*(1+N^2)^(s+2))"]
    sampled_inequalities_role: Literal["none_needed_the_theorem_is_analytic_not_numerical"]


class AbstractModelLedger(_B211Model):
    spaces: Literal["X=ell2_1_with_norm_X^2=sum_n_n^2*x_n^2_and_Y=R_times_ell2"]
    polynomial: Literal["G0(x,beta)=beta-sum_n_n^2*x_n^2_and_Gn(x,beta)=(1-n*beta)*x_n"]
    degree: Literal[2]
    escaping_roots: Literal[
        "beta_n=1/n_and_x^(n)=n^(-3/2)*e_n_are_exact_roots_with_norm_X=n^(-1/2)_to_zero"
    ]
    fixed_support: Literal[
        "on_each_fixed_finite_coordinate_set_nonzero_beta_roots_have_beta_in_{1/n}_and_are_isolated_away_from_beta=0"
    ]
    analytic_branch: Literal[
        "every_real_analytic_root_branch_through_(0,0)_has_beta_identically_zero_and_then_x_identically_zero"
    ]
    logical_conclusion: Literal[
        "fixed_support_isolation_plus_analytic_branch_rigidity_do_not_by_themselves_exclude_escaping_infinite_dimensional_root_sequences"
    ]


class TailEnvelopeLedger(_B211Model):
    definitions: Literal["A0=sum_k_abs(v_k)_and_T1(R)=sum_(abs(k)>=R)_abs(k)*abs(v_k)"]
    hypothesis: Literal["beta_nonzero_exact_root_and_(2R)^2>=2*lambda(v)"]
    inequality: Literal["T1(2R)<=4*A0/(abs(beta)*R)*T1(R)"]
    dyadic_choice: Literal[
        "R0_also_at_least_8*A0/abs(beta)_gives_T1(2^j*R0)<=2^(-j*(j+1)/2)*T1(R0)"
    ]
    boundary: Literal[
        "the_onset_R0_is_order_1/abs(beta)_and_degenerates_as_beta_to_zero_so_the_bound_is_compatible_with_frequency_escape"
    ]


class HeuristicLedger(_B211Model):
    critical_layer: Literal[
        "pure_poloidal_width_delta_balancing_suggests_beta~delta^4_but_horizontal_stress_suggests_beta~epsilon^2*delta^(2s+5)"
    ]
    incompatibility: Literal[
        "equating_the_two_pure_layer_scales_would_require_1~epsilon^2*delta^(2s+1)_which_fails_as_epsilon_and_delta_go_to_zero"
    ]
    loophole: Literal[
        "a_mixed_low_kernel_component_and_high_frequency_correction_can_balance_cross_terms_and_is_not_excluded"
    ]
    theorem_status: Literal["heuristic_only_not_used_in_any_certified_theorem"]


class TruthBoundary(_B211Model):
    horizontal_identity_and_quadratic_bound_certified: Literal[True]
    projected_high_pair_family_certified: Literal[True]
    nonhorizontal_residual_nonzero_certified: Literal[True]
    high_pair_full_root_certified: Literal[False]
    sequential_superquadratic_beta_certified: Literal[True]
    uniform_inverse_certified: Literal[False]
    no_uniform_inverse_certified: Literal[True]
    nonhorizontal_equations_solved: Literal[False]
    exact_nonzero_beta_root_constructed: Literal[False]
    infinite_support_root_excluded: Literal[False]
    branch_existence_certified: Literal[False]
    continuation_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B211MathematicalPayload(_B211Model):
    dependency: DependencyLedger
    setting: SettingLedger
    horizontal_gate: HorizontalGateLedger
    high_pair: HighPairLedger
    projected_family: ProjectedFamilyLedger
    sequential_no_go: SequentialNoGoLedger
    inverse_no_go: InverseNoGoLedger
    abstract_model: AbstractModelLedger
    tail_envelope: TailEnvelopeLedger
    heuristic: HeuristicLedger
    truth: TruthBoundary


class B211HorizontalGateEscapeNoGoCertificate(_B211Model):
    schema_version: Literal["b211-horizontal-gate-escape-no-go-v1"]
    verdict: Literal["EXACT_HORIZONTAL_GATE_ESCAPE_AND_INVERSE_NO_GO_ONLY"]
    target_source_sha256: Sha256Digest
    mathematics: B211MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B211 mathematical digest drifted")
        return self


class EvidenceArtifact(_B211Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B211EvidenceSummary(_B211Model):
    schema_version: Literal["b211-horizontal-gate-escape-no-go-summary-v1"]
    verdict: Literal["EXACT_HORIZONTAL_GATE_ESCAPE_AND_INVERSE_NO_GO_ONLY"]
    mathematical_sha256: Sha256Digest
    artifacts: tuple[EvidenceArtifact, ...]

    @model_validator(mode="after")
    def artifact_closure(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B211 evidence artifact roles or paths drifted")
        return self


def _gadd(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return left[0] + right[0], left[1] + right[1]


def _gmul(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return left[0] * right[0] - left[1] * right[1], left[0] * right[1] + left[1] * right[0]


def _gscale(value: GaussianRational, scalar: Fraction) -> GaussianRational:
    return scalar * value[0], scalar * value[1]


def _gconjugate(value: GaussianRational) -> GaussianRational:
    return value[0], -value[1]


def _vadd(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _gadd(left[0], right[0]),
        _gadd(left[1], right[1]),
        _gadd(left[2], right[2]),
    )


def _gdot_mode(vector: ExactVector, mode: Mode) -> GaussianRational:
    result = (Fraction(), Fraction())
    for value, component in zip(vector, mode, strict=True):
        result = _gadd(result, _gscale(value, Fraction(component)))
    return result


def _project(mode: Mode, vector: ExactVector) -> ExactVector:
    norm_squared = sum(component * component for component in mode)
    if norm_squared == 0:
        return vector
    coefficient = _gdot_mode(vector, mode)
    correction = tuple(
        _gscale(coefficient, Fraction(-component, norm_squared)) for component in mode
    )
    return _vadd(vector, (correction[0], correction[1], correction[2]))


def _real_vector(values: tuple[Fraction, Fraction, Fraction]) -> ExactVector:
    return tuple((value, Fraction()) for value in values)  # type: ignore[return-value]


def _multiply_vector(value: ExactVector, scalar: GaussianRational) -> ExactVector:
    return tuple(_gmul(scalar, component) for component in value)  # type: ignore[return-value]


def _opposite(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _conjugate_vector(value: ExactVector) -> ExactVector:
    return tuple(_gconjugate(component) for component in value)  # type: ignore[return-value]


def exact_high_field(N: PositiveInteger) -> ExactField:
    if N < 2:
        raise ValueError("B211 high-pair scale N must be at least two")
    p1 = (N, 0, -N)
    q1 = (-N, 0, N + 1)
    p2 = (0, N, -N)
    q2 = (0, -N, N + 2)
    positive: ExactField = {
        p1: _real_vector((Fraction(1), Fraction(), Fraction(1))),
        q1: _multiply_vector(
            _real_vector((Fraction(1), Fraction(), Fraction(N, N + 1))),
            (Fraction(), Fraction(-1)),
        ),
        p2: _real_vector((Fraction(), Fraction(1), Fraction(1))),
        q2: _multiply_vector(
            _real_vector((Fraction(1), Fraction(), Fraction())),
            (Fraction(), Fraction(1)),
        ),
    }
    field = dict(positive)
    for mode, vector in positive.items():
        field[_opposite(mode)] = _conjugate_vector(vector)
    return field


def exact_nonlinearity(field: ExactField) -> ExactField:
    zero: ExactVector = (
        (Fraction(), Fraction()),
        (Fraction(), Fraction()),
        (Fraction(), Fraction()),
    )
    raw: ExactField = {}
    negative_i = (Fraction(), Fraction(-1))
    for left_mode, left_vector in field.items():
        for right_mode, right_vector in field.items():
            mode = tuple(
                left_component + right_component
                for left_component, right_component in zip(left_mode, right_mode, strict=True)
            )
            output_mode = (mode[0], mode[1], mode[2])
            scalar = _gmul(negative_i, _gdot_mode(left_vector, right_mode))
            contribution = _multiply_vector(right_vector, scalar)
            raw[output_mode] = _vadd(raw.get(output_mode, zero), contribution)
    return {mode: _project(mode, vector) for mode, vector in raw.items()}


def nonzero_outputs(N: PositiveInteger) -> tuple[tuple[Mode, ExactVector], ...]:
    zero = (Fraction(), Fraction())
    outputs = exact_nonlinearity(exact_high_field(N))
    return tuple(
        sorted(
            (
                (mode, vector)
                for mode, vector in outputs.items()
                if any(component != zero for component in vector)
            ),
            key=lambda item: item[0],
        )
    )


def horizontal_outputs(N: PositiveInteger) -> tuple[tuple[Mode, ExactVector], ...]:
    return tuple(item for item in nonzero_outputs(N) if item[0][0:2] == (0, 0))


def projected_family_values(
    N: PositiveInteger, decay_exponent_d: PositiveInteger
) -> tuple[Fraction, ...]:
    if N < 2:
        raise ValueError("B211 projected family scale N must be at least two")
    if decay_exponent_d < 2:
        raise ValueError("B211 projected family exponent must be at least two")
    a1 = Fraction(1) + Fraction(1, N ** (2 * decay_exponent_d - 2))
    C_N = Fraction(2 * N + 1, N + 1)
    H1 = 2 * (Fraction(3) + Fraction(N * N, (N + 1) ** 2))
    D1 = 8 * N * N + 2 * Fraction((N * N + (N + 1) ** 2) ** 2, (N + 1) ** 2)
    E1 = D1 - Fraction(5, 2) * H1
    E2 = Fraction(12 * N * N + 8 * N - 7)
    denominator = E1 + C_N * E2 / (2 * a1)
    A1_squared = Fraction(3, 4) * (a1 * a1 - 1) / denominator
    A2_squared = C_N * A1_squared / (2 * a1)
    beta = Fraction(8, 3) * A2_squared
    horizontal_H = Fraction(a1 * a1 + 1, 2)
    horizontal_D = Fraction(a1 * a1 + 4, 2)
    total_H = horizontal_H + A1_squared * H1 + A2_squared * 6
    total_D = horizontal_D + A1_squared * D1 + A2_squared * (12 * N * N + 8 * N + 8)
    rayleigh = total_D / total_H
    residual_e3 = -C_N * A1_squared + Fraction(3, 4) * beta * a1
    residual_2e3 = 2 * A2_squared - Fraction(3, 4) * beta
    nonhorizontal_squared_factor = Fraction(16, 3) * N * N * A1_squared * A2_squared
    return (
        a1,
        C_N,
        H1,
        D1,
        E1,
        E2,
        A1_squared,
        A2_squared,
        beta,
        rayleigh,
        residual_e3,
        residual_2e3,
        nonhorizontal_squared_factor,
    )


def mathematical_digest(payload: B211MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_dependencies(root: Path) -> None:
    for label, artifacts in (("B208", EXPECTED_B208_ARTIFACTS), ("B210", EXPECTED_B210_ARTIFACTS)):
        for role, relative_path, expected_sha256 in artifacts:
            if _sha256(root / relative_path) != expected_sha256:
                raise ValueError(f"B211 sealed {label} dependency digest mismatch: {role}")
    b208_summary = b208.verify_b208_summary(root, root / EXPECTED_B208_ARTIFACTS[5][1])
    b210_summary = b210.verify_b210_summary(root, root / EXPECTED_B210_ARTIFACTS[5][1])
    if b208_summary.verdict != B208_VERDICT:
        raise ValueError("B211 sealed B208 verdict drifted")
    if b208_summary.mathematical_sha256 != B208_MATHEMATICAL_SHA256:
        raise ValueError("B211 sealed B208 mathematical digest drifted")
    if b210_summary.verdict != B210_VERDICT:
        raise ValueError("B211 sealed B210 verdict drifted")
    if b210_summary.mathematical_sha256 != B210_MATHEMATICAL_SHA256:
        raise ValueError("B211 sealed B210 mathematical digest drifted")


def _dependency_artifacts(
    source: tuple[tuple[DependencyRole, str, Sha256Digest], ...],
) -> tuple[DependencyArtifact, ...]:
    return tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256) for role, path, sha256 in source
    )


def _dependency_ledger() -> DependencyLedger:
    return DependencyLedger(
        b208_commit=B208_COMMIT,
        b208_tag=B208_TAG,
        b208_verdict=B208_VERDICT,
        b208_mathematical_sha256=B208_MATHEMATICAL_SHA256,
        b208_artifacts=_dependency_artifacts(EXPECTED_B208_ARTIFACTS),
        b210_commit=B210_COMMIT,
        b210_tag=B210_TAG,
        b210_verdict=B210_VERDICT,
        b210_mathematical_sha256=B210_MATHEMATICAL_SHA256,
        b210_artifacts=_dependency_artifacts(EXPECTED_B210_ARTIFACTS),
    )


def _high_pair_ledger() -> HighPairLedger:
    sample_N = 5
    outputs = nonzero_outputs(sample_N)
    horizontal = horizontal_outputs(sample_N)
    expected_horizontal_modes = ((0, 0, -2), (0, 0, -1), (0, 0, 1), (0, 0, 2))
    if tuple(mode for mode, _vector in horizontal) != expected_horizontal_modes:
        raise ValueError("B211 horizontal output support drifted")
    return HighPairLedger(
        modes="p1=(N,0,-N)_q1=(-N,0,N+1)_p2=(0,N,-N)_q2=(0,-N,N+2)",
        polarizations=("a_p1=(1,0,1)_a_q1=(1,0,N/(N+1))_a_p2=(0,1,1)_a_q2=e1"),
        coefficients=("r_p1=A1*a_p1_r_q1=-i*A1*a_q1_r_p2=A2*a_p2_r_q2=+i*A2*a_q2_plus_conjugates"),
        divergence_free_and_Hermitian=True,
        normalized_nonzero_outputs=tuple(ExactFourierOutput.from_item(item) for item in outputs),
        horizontal_output_modes=(
            WaveVector.from_tuple(expected_horizontal_modes[0]),
            WaveVector.from_tuple(expected_horizontal_modes[1]),
            WaveVector.from_tuple(expected_horizontal_modes[2]),
            WaveVector.from_tuple(expected_horizontal_modes[3]),
        ),
        horizontal_formula=(
            "N(r)_plus_or_minus_e3=-C_N*A1^2*e1_N(r)_plus_or_minus_2e3=2*A2^2*e1_C_N=(2N+1)/(N+1)"
        ),
        zero_output="N(r)_0=0_exactly",
        nonhorizontal_mode=WaveVector.from_tuple((sample_N, sample_N, -2 * sample_N)),
        nonhorizontal_formula=(
            "N(r)_(N,N,-2N)=(4i/3)*N*A1*A2*(1,1,1)_and_no_shear_cross_term_has_"
            "this_horizontal_wavevector"
        ),
        full_convolution_enumerated=True,
    )


def _projected_family_ledger() -> ProjectedFamilyLedger:
    sample_N = 5
    decay_exponent = 8
    values = projected_family_values(sample_N, decay_exponent)
    rationals = tuple(ExactRational.from_fraction(value) for value in values)
    return ProjectedFamilyLedger(
        sample_N=sample_N,
        decay_exponent_d=decay_exponent,
        a1=rationals[0],
        C_N=rationals[1],
        H1=rationals[2],
        D1=rationals[3],
        E1=rationals[4],
        E2=rationals[5],
        A1_squared=rationals[6],
        A2_squared=rationals[7],
        beta=rationals[8],
        rayleigh_quotient=rationals[9],
        horizontal_residual_e3=rationals[10],
        horizontal_residual_2e3=rationals[11],
        nonhorizontal_residual_squared_factor=rationals[12],
        exact_definition=(
            "S_N=5/2_a1=1+N^(-2d+2)_A1^2=(3/4)*(a1^2-1)/(E1+C_N*E2/(2a1))_"
            "A2^2=C_N*A1^2/(2a1)_beta=(8/3)*A2^2"
        ),
        asymptotic_ledger=(
            "A1^2~(3/56)N^(-2d)_A2^2~(3/56)N^(-2d)_beta~(1/7)N^(-2d)_"
            "norm(r)_H^(s+2)=Theta(N^(s+2-d))"
        ),
        convergence_condition=(
            "any_integer_d>s+2_gives_v_N_to_v0_in_X_and_beta_N_to_zero_and_d=s+4_when_"
            "integral_gives_norm(r)=Theta(N^-2)"
        ),
        projected_equation_only=True,
        full_root=False,
    )


def build_b211_horizontal_gate_escape_no_go(
    root: Path,
) -> B211HorizontalGateEscapeNoGoCertificate:
    verify_dependencies(root)
    mathematics = B211MathematicalPayload(
        dependency=_dependency_ledger(),
        setting=SettingLedger(
            equation=(
                "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=-P((v_dot_grad)v)_"
                "L=-Delta_lambda(v)=inner(v,Lv)/inner(v,v)"
            ),
            base="v0=(cos(z)+cos(2z))*e1_lambda0=5/2",
            spaces="X=H^(s+2)_sigma_0_Y=H^s_sigma_0_for_fixed_s>3/2",
            projection=("Pi_h_is_full_xy_average_and_Q=I-Pi_h_so_Pi_h_v_is_a_horizontal_shear"),
            norm="L2_norm_and_inner_product_are_normalized_by_(2pi)^(-3)",
        ),
        horizontal_gate=HorizontalGateLedger(
            shear_split="v=S+r_with_S=Pi_h_v_and_r=Qv",
            identity=(
                "Pi_h*N(v)=Pi_h*N(r)_because_N(S)=0_and_each_cross_term_has_nonzero_"
                "horizontal_wavevector"
            ),
            g0="g0=(L-5/2)*v0=(3/2)*(cos(2z)-cos(z))*e1",
            ell="ell(y)=inner(Pi_h*y,g0)/norm(g0)^2_with_norm(g0)^2=9/4",
            integration_by_parts=("inner(N(r),g0)=inner((r_dot_grad)g0,r)=average(g0_prime*r3*r1)"),
            sharp_bound=(
                "norm(g0_prime)_infinity<=9/2_and_abs(r1*r3)<=half*(r1^2+r3^2)_give_"
                "abs(ell(N(r)))<=norm(r)_L2^2"
            ),
            neighborhood="U={v_nonzero:ell((L-lambda(v))*v)>1/2}_is_open_and_contains_v0",
            conclusion=(
                "every_root_with_ell((L-lambda(v))*v)>=1/2_satisfies_abs(beta)<=2*"
                "norm(Q(v-v0))_L2^2"
            ),
        ),
        high_pair=_high_pair_ledger(),
        projected_family=_projected_family_ledger(),
        sequential_no_go=SequentialNoGoLedger(
            hypothesis=(
                "exact_roots_(v_j,beta_j)_to_(v0,0)_in_X_times_R_with_beta_j_nonzero_"
                "r_j=Q(v_j-v0)_epsilon_j=norm(r_j)_X"
            ),
            epsilon_positive=(
                "eventually_epsilon_j>0_because_epsilon=0_and_beta_nonzero_force_a_"
                "horizontal_single_Stokes_shell_but_lambda_near_5/2_lies_strictly_"
                "between_2_and_4"
            ),
            normalized_equation=(
                "DN0*q_j+Q*B(Pi_h(v_j)-v0,q_j)+epsilon_j*Q*N(q_j)=beta_j*(L-lambda(v_j))*q_j"
            ),
            compactness=(
                "q_j_weakly_compact_in_X_and_Rellich_strong_in_H^(s+1)_so_every_"
                "subsequence_has_a_limit_in_ker(DN0)_intersect_range(Q)"
            ),
            kernel_use=("B208_gives_each_limit_h=H(y,z)*e1_with_zero_y_mean_and_therefore_N(h)=0"),
            nonlinear_limit="continuity_H^(s+1)_to_H^s_gives_Pi_h*N(q_j)_to_zero",
            exact_scalar_equation=("epsilon_j^2*ell(Pi_h*N(q_j))=beta_j*ell((L-lambda(v_j))*v_j)"),
            conclusion="beta_j/epsilon_j^2_to_zero",
        ),
        inverse_no_go=InverseNoGoLedger(
            toroidal_packet=(
                "h_delta=(0,phi((z-pi)/delta)*sin(x),0)_is_divergence_free_and_N(h_delta)=0"
            ),
            exact_linearization=(
                "DN(v0)h_delta=(0,-f(z)*phi((z-pi)/delta)*cos(x),0)_with_f=cos(z)+cos(2z)"
            ),
            double_zero="f(pi+x)=-(3/2)*x^2+O(x^4)",
            quasimode_ratio=(
                "for_nonzero_smooth_compactly_supported_phi_the_H^s_output_over_"
                "H^(s+2)_input_ratio_is_Theta(delta^4)"
            ),
            compact_operator=(
                "DN(v0):H^(s+2)_streamwise_nonzero_to_H^s_factors_through_H^(s+1)_and_is_compact"
            ),
            nonclosed_range=(
                "B208_injectivity_on_streamwise_nonzero_blocks_plus_infinite_dimension_"
                "imply_the_compact_range_is_not_closed_and_no_bounded_inverse_exists"
            ),
            fourier_witness=("h_N=cos(Nx)*e2_has_N(h_N)=0_and_inverse_ratio_Theta(N^-1)"),
            fourier_ratio_squared=("N^2*((1+N^2+1)^s+(1+N^2+4)^s)/(2*(1+N^2)^(s+2))"),
            sampled_inequalities_role="none_needed_the_theorem_is_analytic_not_numerical",
        ),
        abstract_model=AbstractModelLedger(
            spaces="X=ell2_1_with_norm_X^2=sum_n_n^2*x_n^2_and_Y=R_times_ell2",
            polynomial=("G0(x,beta)=beta-sum_n_n^2*x_n^2_and_Gn(x,beta)=(1-n*beta)*x_n"),
            degree=2,
            escaping_roots=(
                "beta_n=1/n_and_x^(n)=n^(-3/2)*e_n_are_exact_roots_with_norm_X=n^(-1/2)_to_zero"
            ),
            fixed_support=(
                "on_each_fixed_finite_coordinate_set_nonzero_beta_roots_have_beta_in_"
                "{1/n}_and_are_isolated_away_from_beta=0"
            ),
            analytic_branch=(
                "every_real_analytic_root_branch_through_(0,0)_has_beta_identically_"
                "zero_and_then_x_identically_zero"
            ),
            logical_conclusion=(
                "fixed_support_isolation_plus_analytic_branch_rigidity_do_not_by_"
                "themselves_exclude_escaping_infinite_dimensional_root_sequences"
            ),
        ),
        tail_envelope=TailEnvelopeLedger(
            definitions=("A0=sum_k_abs(v_k)_and_T1(R)=sum_(abs(k)>=R)_abs(k)*abs(v_k)"),
            hypothesis="beta_nonzero_exact_root_and_(2R)^2>=2*lambda(v)",
            inequality="T1(2R)<=4*A0/(abs(beta)*R)*T1(R)",
            dyadic_choice=(
                "R0_also_at_least_8*A0/abs(beta)_gives_T1(2^j*R0)<=2^(-j*(j+1)/2)*T1(R0)"
            ),
            boundary=(
                "the_onset_R0_is_order_1/abs(beta)_and_degenerates_as_beta_to_zero_so_"
                "the_bound_is_compatible_with_frequency_escape"
            ),
        ),
        heuristic=HeuristicLedger(
            critical_layer=(
                "pure_poloidal_width_delta_balancing_suggests_beta~delta^4_but_"
                "horizontal_stress_suggests_beta~epsilon^2*delta^(2s+5)"
            ),
            incompatibility=(
                "equating_the_two_pure_layer_scales_would_require_1~epsilon^2*"
                "delta^(2s+1)_which_fails_as_epsilon_and_delta_go_to_zero"
            ),
            loophole=(
                "a_mixed_low_kernel_component_and_high_frequency_correction_can_balance_"
                "cross_terms_and_is_not_excluded"
            ),
            theorem_status="heuristic_only_not_used_in_any_certified_theorem",
        ),
        truth=TruthBoundary(
            horizontal_identity_and_quadratic_bound_certified=True,
            projected_high_pair_family_certified=True,
            nonhorizontal_residual_nonzero_certified=True,
            high_pair_full_root_certified=False,
            sequential_superquadratic_beta_certified=True,
            uniform_inverse_certified=False,
            no_uniform_inverse_certified=True,
            nonhorizontal_equations_solved=False,
            exact_nonzero_beta_root_constructed=False,
            infinite_support_root_excluded=False,
            branch_existence_certified=False,
            continuation_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B211HorizontalGateEscapeNoGoCertificate(
        schema_version="b211-horizontal-gate-escape-no-go-v1",
        verdict=VERDICT,
        target_source_sha256=_sha256(Path(__file__).resolve()),
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def build_b211_summary(root: Path) -> B211EvidenceSummary:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B211HorizontalGateEscapeNoGoCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b211_horizontal_gate_escape_no_go(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B211 canonical certificate bytes drifted")
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B211EvidenceSummary(
        schema_version="b211-horizontal-gate-escape-no-go-summary-v1",
        verdict=VERDICT,
        mathematical_sha256=certificate.mathematical_sha256,
        artifacts=artifacts,
    )


def verify_b211_summary(root: Path, summary_path: Path) -> B211EvidenceSummary:
    summary_bytes = summary_path.read_bytes()
    summary = B211EvidenceSummary.model_validate_json(summary_bytes, strict=True)
    for artifact in summary.artifacts:
        if _sha256(root / artifact.path) != artifact.sha256:
            raise ValueError(f"B211 artifact digest mismatch: {artifact.role}")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B211HorizontalGateEscapeNoGoCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b211_horizontal_gate_escape_no_go(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B211 canonical certificate bytes drifted")
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B211 summary mathematical digest drifted")
    for role, relative_path, expected_sha256 in EXPECTED_INDEPENDENT_ARTIFACT_SHA256:
        if _sha256(root / relative_path) != expected_sha256:
            raise ValueError(f"B211 independent artifact digest mismatch: {role}")
    verify_dependencies(root)
    canonical_summary = build_b211_summary(root)
    if summary_bytes != _model_bytes(canonical_summary):
        raise ValueError("B211 canonical summary bytes drifted")
    return summary


def _model_bytes(model: _B211Model) -> bytes:
    return (model.model_dump_json(indent=2) + "\n").encode()


def _write_model(path: Path, model: _B211Model) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_model_bytes(model))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B211 horizontal-gate escape packet.")
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and OUTPUT_OR_SUMMARY")
    root = Path(arguments.paths[0])
    output = Path(arguments.paths[1])
    if arguments.command == "build":
        _write_model(output, build_b211_horizontal_gate_escape_no_go(root))
        return
    if arguments.command == "summary":
        _write_model(output, build_b211_summary(root))
        return
    verify_b211_summary(root, output)


if __name__ == "__main__":
    main()
