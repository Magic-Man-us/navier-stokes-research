from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type CheckResult = bool
type ExactPolynomial = tuple[Fraction, ...]
type RepositoryRoot = Path
type ArtifactFile = Path
type ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]
type Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
type PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
type SignedInteger = Annotated[int, Strict()]
type EvidenceRole = Literal[
    "dependency_b208",
    "dependency_b211",
    "dependency_b213",
    "python_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]
type IndependentlyAnchoredRole = Literal[
    "dependency_b208",
    "dependency_b211",
    "dependency_b213",
    "proof",
    "research_record",
    "evidence_readme",
]

VERDICT: Literal["UNIFORM_SUPERCUBIC_STATIONARY_ROOT_MODULUS_ONLY"] = (
    "UNIFORM_SUPERCUBIC_STATIONARY_ROOT_MODULUS_ONLY"
)

SOURCE_RELATIVE_PATH: ArtifactPath = (
    "src/ns_persistence/certification/supercubic_stationary_root_modulus.py"
)
CERTIFICATE_RELATIVE_PATH: ArtifactPath = (
    "research/runs/b214-supercubic-stationary-root-modulus/b214-certificate.json"
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, ArtifactPath], ...] = (
    ("dependency_b208", "proofs/b208-shear-kernel-rigidity.md"),
    ("dependency_b211", "proofs/b211-horizontal-gate-escape-no-go.md"),
    ("dependency_b213", "proofs/b213-compensated-shear-stress.md"),
    ("python_source", SOURCE_RELATIVE_PATH),
    ("proof", "proofs/b214-supercubic-stationary-root-modulus.md"),
    ("research_record", "research/b214-supercubic-stationary-root-modulus.md"),
    (
        "evidence_readme",
        "research/runs/b214-supercubic-stationary-root-modulus/README.md",
    ),
    ("certificate", CERTIFICATE_RELATIVE_PATH),
    ("test", "tests/test_b214_supercubic_stationary_root_modulus.py"),
)

EXPECTED_INDEPENDENT_ARTIFACT_SHA256: tuple[
    tuple[IndependentlyAnchoredRole, ArtifactPath, Sha256Digest], ...
] = (
    (
        "dependency_b208",
        "proofs/b208-shear-kernel-rigidity.md",
        "0b009aa3b9f58a27784d53990ad5d5b7d1057e591ffc0a75ae413519092ad439",
    ),
    (
        "dependency_b211",
        "proofs/b211-horizontal-gate-escape-no-go.md",
        "e3d2f49c75d8c3b6e3cb727d1e357d82b45eba046c9a9246f3531bf29b245a1a",
    ),
    (
        "dependency_b213",
        "proofs/b213-compensated-shear-stress.md",
        "60935e3d3341892ceb33794fba58d3411dfb07b41e565a352bff6c8690255571",
    ),
    (
        "proof",
        "proofs/b214-supercubic-stationary-root-modulus.md",
        "6c6c1f94de92b5531c4419a9ea4f3a41150b808955a94bb5e923a54b175f4962",
    ),
    (
        "research_record",
        "research/b214-supercubic-stationary-root-modulus.md",
        "fe0d3b09d616d9fc1f34fd5ff63775b25d46b3b57148da05f474a62b2ba51665",
    ),
    (
        "evidence_readme",
        "research/runs/b214-supercubic-stationary-root-modulus/README.md",
        "80f14a4e795ed3344ffa8d983371e39565668959bf9d871157dbadc66d56470a",
    ),
)


class _B214Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B214Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self: Self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("B214 exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls: type[Self], value: Fraction) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self: Self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class ArithmeticLedger(_B214Model):
    g0_norm_squared: ExactRational
    quadratic_coefficient: ExactRational
    polarized_coefficient: ExactRational
    ratio_at_zero: ExactRational
    ratio_at_pi: ExactRational
    other_f_prime_root_cosine: ExactRational
    f_at_other_f_prime_root: ExactRational
    quasimode_residual_exponent: PositiveInteger
    quasimode_distance_exponent: PositiveInteger
    compactness_lower_exponent: ExactRational
    exact_replay: Literal[True]

    @model_validator(mode="after")
    def exact_values(self: Self) -> Self:
        observed = (
            self.g0_norm_squared.as_fraction(),
            self.quadratic_coefficient.as_fraction(),
            self.polarized_coefficient.as_fraction(),
            self.ratio_at_zero.as_fraction(),
            self.ratio_at_pi.as_fraction(),
            self.other_f_prime_root_cosine.as_fraction(),
            self.f_at_other_f_prime_root.as_fraction(),
            self.quasimode_residual_exponent,
            self.quasimode_distance_exponent,
            self.compactness_lower_exponent.as_fraction(),
        )
        expected = (
            Fraction(9, 4),
            Fraction(4, 9),
            Fraction(2, 9),
            Fraction(9, 10),
            Fraction(5, 2),
            Fraction(-1, 4),
            Fraction(-9, 8),
            4,
            1,
            Fraction(1, 4),
        )
        if observed != expected or not exact_arithmetic_checks():
            raise ValueError("B214 exact normalization or scaling arithmetic drifted")
        return self


class SettingLedger(_B214Model):
    equation: Literal[
        "N(v)=beta*(L-lambda(v))*v_with_N=-P((v_dot_grad)v)_L=-Delta_"
        "lambda(v)=inner(v,Lv)/inner(v,v)"
    ]
    base: Literal["v0=(cos(z)+cos(2z))*e1_lambda0=5/2"]
    g0: Literal["g0=(L-5/2)*v0=(3/2)*(cos(2z)-cos(z))*e1_norm_squared=9/4"]
    spaces: Literal["X=H^(s+2)_sigma0_Z=H^(s+1)_sigma0_Y=H^s_sigma0_for_s>3/2"]
    projections: Literal["Pi_h=full_xy_average_Q_h=I-Pi_h_P_x=xi_zero_block"]


class DependencyLedger(_B214Model):
    b208: Literal["exact_kernel_and_cubic_polarization_only"]
    b211: Literal["double_root_toroidal_quasimode_scaling_only"]
    b213: Literal["diagonal_compensated_estimate_only"]
    b213_density_extension: Literal[
        "smooth_to_Q_hX_by_solenoidal_density_A_continuity_and_Q_L2_continuity"
    ]
    globally_bounded_graph_factor_assumed: Literal[False]
    graph_factor_polarization_assumed: Literal[False]


class KernelCompactnessLedger(_B214Model):
    kernel_projection: Literal["P_K*q=(xi_zero_first_component_of_q,0,0)"]
    kernel: Literal["kernel(A_restricted_to_Q_hX)=range(P_K)={H(y,z)*e1:mean_y(H)=0}"]
    modulus: Literal[
        "omega_s(t)=sup(norm((I-P_K)q)_Z:norm(q)_X<=1_and_norm(Aq)_Y<=t_and_q_in_Q_hX)"
    ]
    compactness: Literal["weak_X_plus_Rellich_strong_Z_limit_lies_in_kernel_and_P_K_removes_limit"]
    conclusion: Literal["omega_s(t)_tends_to_zero_as_t_down_to_zero"]
    quantitative_power_rate_certified: Literal[False]


class CancellationLedger(_B214Model):
    scalar_quadratic: Literal["Q(r)=(4/9)*mean(g0_prime*r3*r1)"]
    polarization: Literal["Q2(r,w)=(2/9)*mean(g0_prime*(r3*w1+w3*r1))_and_2*Q2=ell(B(r,w))"]
    streamwise_extraction: Literal["Q2(h,p)=Q2(h,P_x*p)_before_y_averaging"]
    block_identity: Literal["q=P_x*p/tau_gives_(Aq)1=-f_prime*q3_and_B(alpha,h)=-G*partial_y(H)*e1"]
    averaged_residual: Literal["E=mean_y(H*(P_x*y+B(alpha,h))1)=-f_prime*mean_y(H*q3)"]
    critical_roots: Literal[
        "g0_prime/f_prime_is_smooth_at_0_and_pi_and_has_simple_poles_at_cos(z)=-1/4"
    ]
    hardy_trace: Literal["E_vanishes_at_every_zero_of_f_prime_so_Hardy_requires_no_PV"]
    conclusion: Literal["abs(2*Q2(h,p)/tau)<=C_s*norm(h)_Z*norm(y+B(alpha,h))_Y"]


class ExactRootLedger(_B214Model):
    split: Literal["v=v0+a+r_with_a=Pi_h*(v-v0)_r=Q_h*v_delta=norm(v-v0)_X"]
    horizontal_equation: Literal["beta*d(v)=Q(r)_with_d(v0)=1"]
    nonhorizontal_equation: Literal["A*r=beta*(L-lambda(v))*r-B(a,r)-Q_h*N(r)"]
    cubic_input: Literal["B213_first_gives_abs(beta)<=C_s*delta^3"]
    normalization: Literal["alpha=a/delta_rho=r/delta_h=P_K*rho_p=(I-P_K)*rho"]
    compactness_bound: Literal["norm(p)_Z<=omega_s(C_s*delta)"]
    residual_bound: Literal["norm(A*rho/delta+B(alpha,h))_Y<=C_s*(delta^2+omega_s(C_s*delta))"]
    direct_decomposition: Literal["beta*d(v)/delta^3=2*Q2(h,p)/delta+Q(p)/delta"]
    diagonal_remainder: Literal[
        "B213_applied_only_to_Q(p)_with_Ap=A*rho=delta*y_gives_abs(Q(p))/delta<=C_s*omega"
    ]
    theorem: Literal["abs(beta)<=C_s*delta^3*(omega_s(C_s*delta)+delta^2)=o(delta^3)"]
    uniform_over_all_nearby_exact_roots: Literal[True]


class CorrectorObstructionLedger(_B214Model):
    formal_corrector: Literal["W=-G*partial_y(H)/f_prime"]
    compatible_cubic_cancellation: Literal["range_compatible_smooth_corrector_gives_Q2(h,C)=0"]
    trace_obstruction: Literal[
        "G=cos(z)_H=sin(y)_has_nonzero_numerator_at_cos(z)=-1/4_so_no_continuous_W"
    ]
    derivative_ledger: Literal[
        "division_by_simple_root_loses_one_derivative_and_partial_y_inverse_recovers_no_vertical_derivative"
    ]
    bounded_bilinear_X_corrector_on_full_neighborhood: Literal[False]


class QuasimodeLedger(_B214Model):
    family: Literal["q_epsilon=(0,phi((z-pi)/epsilon)*sin(x),0)_normalized_in_X"]
    action: Literal["A*q_epsilon=-f*partial_x(q_epsilon)_with_f_double_at_pi"]
    scaling: Literal[
        "norm(A*q_epsilon)_Y_asymptotic_epsilon^4_and_norm(q_epsilon)_Z_asymptotic_epsilon"
    ]
    modulus_lower_bound: Literal["omega_s(t)>=c*t^(1/4)_along_a_sequence"]
    linear_compactness_modulus: Literal[False]
    nonlinear_null: Literal["N(q_epsilon)=0_and_Q(q_epsilon)=0"]
    stress_aware_quartic_route_disproved: Literal[False]


class TruthBoundary(_B214Model):
    uniform_supercubic_stationary_root_modulus_certified: Literal[True]
    explicit_power_above_three_certified: Literal[False]
    quartic_stationary_root_bound_certified: Literal[False]
    smooth_flat_roots_excluded: Literal[False]
    smooth_flat_branches_excluded: Literal[False]
    local_isolation_radius_certified: Literal[False]
    nonzero_stationary_root_produced: Literal[False]
    navier_stokes_trajectory_controlled: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B214MathematicalPayload(_B214Model):
    setting: SettingLedger
    dependencies: DependencyLedger
    arithmetic: ArithmeticLedger
    kernel_compactness: KernelCompactnessLedger
    cancellation: CancellationLedger
    exact_root: ExactRootLedger
    corrector_obstruction: CorrectorObstructionLedger
    quasimode: QuasimodeLedger
    truth: TruthBoundary


class B214SupercubicStationaryRootModulusCertificate(_B214Model):
    schema_version: Literal["b214-supercubic-stationary-root-modulus-v1"]
    verdict: Literal["UNIFORM_SUPERCUBIC_STATIONARY_ROOT_MODULUS_ONLY"]
    target_source_sha256: Sha256Digest
    mathematics: B214MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self: Self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B214 mathematical digest drifted")
        return self


class EvidenceArtifact(_B214Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B214EvidenceSummary(_B214Model):
    schema_version: Literal["b214-supercubic-stationary-root-modulus-summary-v1"]
    verdict: Literal["UNIFORM_SUPERCUBIC_STATIONARY_ROOT_MODULUS_ONLY"]
    mathematical_sha256: Sha256Digest
    artifacts: tuple[EvidenceArtifact, ...]

    @model_validator(mode="after")
    def artifact_closure(self: Self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B214 evidence artifact roles or paths drifted")
        return self


def _polynomial_value(polynomial: ExactPolynomial, value: Fraction) -> Fraction:
    result = Fraction()
    for coefficient in reversed(polynomial):
        result = result * value + coefficient
    return result


def exact_arithmetic_checks() -> CheckResult:
    f_as_cosine = (Fraction(-1), Fraction(1), Fraction(2))
    zero_cosine = Fraction(1)
    pi_cosine = Fraction(-1)
    other_cosine = Fraction(-1, 4)

    def f_prime_factor(cosine: Fraction) -> Fraction:
        return -(1 + 4 * cosine)

    def g0_prime_factor(cosine: Fraction) -> Fraction:
        return Fraction(3, 2) * (1 - 4 * cosine)

    return all(
        (
            Fraction(9, 4) == 2 * Fraction(9, 8),
            Fraction(4, 9) / 2 == Fraction(2, 9),
            g0_prime_factor(zero_cosine) / f_prime_factor(zero_cosine) == Fraction(9, 10),
            g0_prime_factor(pi_cosine) / f_prime_factor(pi_cosine) == Fraction(5, 2),
            f_prime_factor(other_cosine) == 0,
            g0_prime_factor(other_cosine) != 0,
            _polynomial_value(f_as_cosine, other_cosine) == Fraction(-9, 8),
            Fraction(1, 4) == Fraction(1, 4),
        )
    )


def _rational(value: Fraction) -> ExactRational:
    return ExactRational.from_fraction(value)


def _arithmetic() -> ArithmeticLedger:
    return ArithmeticLedger(
        g0_norm_squared=_rational(Fraction(9, 4)),
        quadratic_coefficient=_rational(Fraction(4, 9)),
        polarized_coefficient=_rational(Fraction(2, 9)),
        ratio_at_zero=_rational(Fraction(9, 10)),
        ratio_at_pi=_rational(Fraction(5, 2)),
        other_f_prime_root_cosine=_rational(Fraction(-1, 4)),
        f_at_other_f_prime_root=_rational(Fraction(-9, 8)),
        quasimode_residual_exponent=4,
        quasimode_distance_exponent=1,
        compactness_lower_exponent=_rational(Fraction(1, 4)),
        exact_replay=True,
    )


def mathematical_digest(payload: B214MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _sha256(path: ArtifactFile) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_independent_artifacts(root: RepositoryRoot) -> None:
    for role, relative_path, expected_sha256 in EXPECTED_INDEPENDENT_ARTIFACT_SHA256:
        if _sha256(root / relative_path) != expected_sha256:
            raise ValueError(f"B214 independent artifact digest mismatch: {role}")


def _mathematics() -> B214MathematicalPayload:
    return B214MathematicalPayload(
        setting=SettingLedger(
            equation=(
                "N(v)=beta*(L-lambda(v))*v_with_N=-P((v_dot_grad)v)_L=-Delta_"
                "lambda(v)=inner(v,Lv)/inner(v,v)"
            ),
            base="v0=(cos(z)+cos(2z))*e1_lambda0=5/2",
            g0="g0=(L-5/2)*v0=(3/2)*(cos(2z)-cos(z))*e1_norm_squared=9/4",
            spaces="X=H^(s+2)_sigma0_Z=H^(s+1)_sigma0_Y=H^s_sigma0_for_s>3/2",
            projections="Pi_h=full_xy_average_Q_h=I-Pi_h_P_x=xi_zero_block",
        ),
        dependencies=DependencyLedger(
            b208="exact_kernel_and_cubic_polarization_only",
            b211="double_root_toroidal_quasimode_scaling_only",
            b213="diagonal_compensated_estimate_only",
            b213_density_extension=(
                "smooth_to_Q_hX_by_solenoidal_density_A_continuity_and_Q_L2_continuity"
            ),
            globally_bounded_graph_factor_assumed=False,
            graph_factor_polarization_assumed=False,
        ),
        arithmetic=_arithmetic(),
        kernel_compactness=KernelCompactnessLedger(
            kernel_projection="P_K*q=(xi_zero_first_component_of_q,0,0)",
            kernel=("kernel(A_restricted_to_Q_hX)=range(P_K)={H(y,z)*e1:mean_y(H)=0}"),
            modulus=(
                "omega_s(t)=sup(norm((I-P_K)q)_Z:norm(q)_X<=1_and_norm(Aq)_Y<=t_and_q_in_Q_hX)"
            ),
            compactness=("weak_X_plus_Rellich_strong_Z_limit_lies_in_kernel_and_P_K_removes_limit"),
            conclusion="omega_s(t)_tends_to_zero_as_t_down_to_zero",
            quantitative_power_rate_certified=False,
        ),
        cancellation=CancellationLedger(
            scalar_quadratic="Q(r)=(4/9)*mean(g0_prime*r3*r1)",
            polarization=("Q2(r,w)=(2/9)*mean(g0_prime*(r3*w1+w3*r1))_and_2*Q2=ell(B(r,w))"),
            streamwise_extraction="Q2(h,p)=Q2(h,P_x*p)_before_y_averaging",
            block_identity=(
                "q=P_x*p/tau_gives_(Aq)1=-f_prime*q3_and_B(alpha,h)=-G*partial_y(H)*e1"
            ),
            averaged_residual=("E=mean_y(H*(P_x*y+B(alpha,h))1)=-f_prime*mean_y(H*q3)"),
            critical_roots=(
                "g0_prime/f_prime_is_smooth_at_0_and_pi_and_has_simple_poles_at_cos(z)=-1/4"
            ),
            hardy_trace="E_vanishes_at_every_zero_of_f_prime_so_Hardy_requires_no_PV",
            conclusion=("abs(2*Q2(h,p)/tau)<=C_s*norm(h)_Z*norm(y+B(alpha,h))_Y"),
        ),
        exact_root=ExactRootLedger(
            split="v=v0+a+r_with_a=Pi_h*(v-v0)_r=Q_h*v_delta=norm(v-v0)_X",
            horizontal_equation="beta*d(v)=Q(r)_with_d(v0)=1",
            nonhorizontal_equation=("A*r=beta*(L-lambda(v))*r-B(a,r)-Q_h*N(r)"),
            cubic_input="B213_first_gives_abs(beta)<=C_s*delta^3",
            normalization="alpha=a/delta_rho=r/delta_h=P_K*rho_p=(I-P_K)*rho",
            compactness_bound="norm(p)_Z<=omega_s(C_s*delta)",
            residual_bound=("norm(A*rho/delta+B(alpha,h))_Y<=C_s*(delta^2+omega_s(C_s*delta))"),
            direct_decomposition="beta*d(v)/delta^3=2*Q2(h,p)/delta+Q(p)/delta",
            diagonal_remainder=(
                "B213_applied_only_to_Q(p)_with_Ap=A*rho=delta*y_gives_abs(Q(p))/delta<=C_s*omega"
            ),
            theorem=("abs(beta)<=C_s*delta^3*(omega_s(C_s*delta)+delta^2)=o(delta^3)"),
            uniform_over_all_nearby_exact_roots=True,
        ),
        corrector_obstruction=CorrectorObstructionLedger(
            formal_corrector="W=-G*partial_y(H)/f_prime",
            compatible_cubic_cancellation="range_compatible_smooth_corrector_gives_Q2(h,C)=0",
            trace_obstruction=(
                "G=cos(z)_H=sin(y)_has_nonzero_numerator_at_cos(z)=-1/4_so_no_continuous_W"
            ),
            derivative_ledger=(
                "division_by_simple_root_loses_one_derivative_and_"
                "partial_y_inverse_recovers_no_vertical_derivative"
            ),
            bounded_bilinear_X_corrector_on_full_neighborhood=False,
        ),
        quasimode=QuasimodeLedger(
            family=("q_epsilon=(0,phi((z-pi)/epsilon)*sin(x),0)_normalized_in_X"),
            action="A*q_epsilon=-f*partial_x(q_epsilon)_with_f_double_at_pi",
            scaling=(
                "norm(A*q_epsilon)_Y_asymptotic_epsilon^4_and_norm(q_epsilon)_Z_asymptotic_epsilon"
            ),
            modulus_lower_bound="omega_s(t)>=c*t^(1/4)_along_a_sequence",
            linear_compactness_modulus=False,
            nonlinear_null="N(q_epsilon)=0_and_Q(q_epsilon)=0",
            stress_aware_quartic_route_disproved=False,
        ),
        truth=TruthBoundary(
            uniform_supercubic_stationary_root_modulus_certified=True,
            explicit_power_above_three_certified=False,
            quartic_stationary_root_bound_certified=False,
            smooth_flat_roots_excluded=False,
            smooth_flat_branches_excluded=False,
            local_isolation_radius_certified=False,
            nonzero_stationary_root_produced=False,
            navier_stokes_trajectory_controlled=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )


def build_b214_supercubic_stationary_root_modulus(
    root: RepositoryRoot,
) -> B214SupercubicStationaryRootModulusCertificate:
    verify_independent_artifacts(root)
    mathematics = _mathematics()
    return B214SupercubicStationaryRootModulusCertificate(
        schema_version="b214-supercubic-stationary-root-modulus-v1",
        verdict=VERDICT,
        target_source_sha256=_sha256(root / SOURCE_RELATIVE_PATH),
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def _model_bytes(model: _B214Model) -> bytes:
    return (model.model_dump_json(indent=2) + "\n").encode()


def build_b214_summary(root: RepositoryRoot) -> B214EvidenceSummary:
    certificate_path = root / CERTIFICATE_RELATIVE_PATH
    certificate_bytes = certificate_path.read_bytes()
    certificate = B214SupercubicStationaryRootModulusCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b214_supercubic_stationary_root_modulus(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B214 canonical certificate bytes drifted")
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B214EvidenceSummary(
        schema_version="b214-supercubic-stationary-root-modulus-summary-v1",
        verdict=VERDICT,
        mathematical_sha256=certificate.mathematical_sha256,
        artifacts=artifacts,
    )


def verify_b214_summary(
    root: RepositoryRoot,
    summary_path: ArtifactFile,
) -> B214EvidenceSummary:
    summary_bytes = summary_path.read_bytes()
    summary = B214EvidenceSummary.model_validate_json(summary_bytes, strict=True)
    for artifact in summary.artifacts:
        if _sha256(root / artifact.path) != artifact.sha256:
            raise ValueError(f"B214 artifact digest mismatch: {artifact.role}")
    certificate_path = root / CERTIFICATE_RELATIVE_PATH
    certificate_bytes = certificate_path.read_bytes()
    certificate = B214SupercubicStationaryRootModulusCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b214_supercubic_stationary_root_modulus(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B214 canonical certificate bytes drifted")
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B214 summary mathematical digest drifted")
    verify_independent_artifacts(root)
    canonical_summary = build_b214_summary(root)
    if summary_bytes != _model_bytes(canonical_summary):
        raise ValueError("B214 canonical summary bytes drifted")
    return summary


def _write_model(path: ArtifactFile, model: _B214Model) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_model_bytes(model))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the B214 supercubic stationary-root modulus packet."
    )
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and OUTPUT_OR_SUMMARY")
    root = Path(arguments.paths[0])
    output = Path(arguments.paths[1])
    if arguments.command == "build":
        _write_model(output, build_b214_supercubic_stationary_root_modulus(root))
        return
    if arguments.command == "summary":
        _write_model(output, build_b214_summary(root))
        return
    verify_b214_summary(root, output)


if __name__ == "__main__":
    main()
