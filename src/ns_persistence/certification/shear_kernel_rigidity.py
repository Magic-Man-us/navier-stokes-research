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
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_SHEAR_KERNEL_QUADRATIC_AND_CUBIC_TAYLOR_OBSTRUCTION_ONLY"] = (
    "EXACT_SHEAR_KERNEL_QUADRATIC_AND_CUBIC_TAYLOR_OBSTRUCTION_ONLY"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    ("python_source", "src/ns_persistence/certification/shear_kernel_rigidity.py"),
    ("proof", "proofs/b208-shear-kernel-rigidity.md"),
    ("research_record", "research/b208-shear-kernel-rigidity.md"),
    ("evidence_readme", "research/runs/b208-shear-kernel-rigidity/README.md"),
    ("certificate", "research/runs/b208-shear-kernel-rigidity/b208-certificate.json"),
    ("test", "tests/test_b208_shear_kernel_rigidity.py"),
)
EXPECTED_ANCHORED_ARTIFACT_DIGESTS: tuple[tuple[EvidenceRole, Sha256Digest], ...] = (
    ("proof", "0b009aa3b9f58a27784d53990ad5d5b7d1057e591ffc0a75ae413519092ad439"),
    (
        "research_record",
        "73643aecd1948ff773003765e42d3013463df53fb1ed6e04b582f9c362a74311",
    ),
    (
        "evidence_readme",
        "957e22660938edb9da17d8b0faa2966c14565095979848d74256d7c58a4b3b65",
    ),
    (
        "certificate",
        "a67c7a93ede319ccf498d47bf561afe8ba8f8aec75ab0a03d1f17368d5cc56bb",
    ),
)


class _B208Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B208Model):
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


class RuntimeTargetBinding(_B208Model):
    path: Literal["src/ns_persistence/certification/shear_kernel_rigidity.py"]
    canonical_sha256: Sha256Digest
    normalization: Literal[
        "certificate_artifact_digest_literal_replaced_by_64_ascii_zeroes_before_sha256"
    ]


class SettingLedger(_B208Model):
    equation: Literal[
        "F(v,beta)=N(v)-beta*(L-lambda(v))*v_N(v)=-P((v_dot_grad)v)_L=-Delta_"
        "lambda(v)=inner(v,Lv)/inner(v,v)"
    ]
    base_shear: Literal["v0=(cos(z)+cos(2z))*e1"]
    horizontal_projection: Literal[
        "Pi0_is_full_average_over_x_and_y_equivalently_horizontal_wavevector_(0,0)_"
        "not_the_mean_zero_Leray_projection"
    ]
    domain: Literal["real_smooth_mean_zero_divergence_free_fields_on_the_2pi_cubic_torus"]


class ExactBaseData(_B208Model):
    active_vertical_wavenumbers: tuple[Literal[1], Literal[2]]
    equal_cosine_coefficients: Literal[True]
    lambda0: ExactRational
    g0_cos_z_coefficient: ExactRational
    g0_cos_2z_coefficient: ExactRational
    simple_zero_cosine: ExactRational
    simple_zero_f_second: ExactRational
    double_zero_order: Literal[2]
    double_zero_leading_coefficient: ExactRational

    @model_validator(mode="after")
    def reconstructs_base_data(self) -> Self:
        lambda0 = Fraction(1**2 + 2**2, 2)
        first = Fraction(1) - lambda0
        second = Fraction(2**2) - lambda0
        simple_f_second = -Fraction(1, 2) - 4 * Fraction(-1, 2)
        if self.active_vertical_wavenumbers != (1, 2):
            raise ValueError("B208 vertical support drifted")
        if not self.equal_cosine_coefficients:
            raise ValueError("B208 equal cosine amplitudes drifted")
        if self.lambda0.as_fraction() != lambda0:
            raise ValueError("B208 Rayleigh quotient drifted")
        if self.g0_cos_z_coefficient.as_fraction() != first:
            raise ValueError("B208 first defect coefficient drifted")
        if self.g0_cos_2z_coefficient.as_fraction() != second:
            raise ValueError("B208 second defect coefficient drifted")
        if self.simple_zero_cosine.as_fraction() != Fraction(1, 2):
            raise ValueError("B208 simple zero cosine drifted")
        if self.simple_zero_f_second.as_fraction() != simple_f_second:
            raise ValueError("B208 simple-zero curvature drifted")
        if self.double_zero_order != 2:
            raise ValueError("B208 double-zero order drifted")
        if self.double_zero_leading_coefficient.as_fraction() != Fraction(-3, 2):
            raise ValueError("B208 double-zero leading coefficient drifted")
        return self


class KernelLedger(_B208Model):
    nonzero_streamwise_pressure_equations: Literal[
        "i*xi*f*h1+f_prime*w=i*xi*p_i*xi*f*h2=i*eta*p_p_prime=i*xi*f*w"
    ]
    rayleigh_equation: Literal["f*(w_second-kappa_squared*w)-f_second*w=0"]
    factorization: Literal["w=f*y_implies_(f_squared*y_prime)_prime-kappa_squared*f_squared*y=0"]
    simple_zero_rule: Literal["at_cos_z=1/2_f_second=3/2_so_w=0"]
    double_zero_rule: Literal[
        "at_z=pi_the_regular_Frobenius_exponent_is_2_and_smooth_w_is_divisible_by_f"
    ]
    energy_identity: Literal[
        "integral_f_squared*(abs(y_prime)^2+kappa_squared*abs(y)^2)=0_for_kappa_squared>0"
    ]
    nonzero_streamwise_kernel: Literal["ker_DN_on_every_xi_nonzero_block_is_zero"]
    zero_streamwise_kernel: Literal["ker_DN_on_xi_zero_is_h=(H(y,z),G(z),0)"]
    eta_nonzero_leray_rule: Literal[
        "for_xi_zero_eta_nonzero_f_prime*h3*e1_is_divergence_free_and_P_is_identity"
    ]
    eta_nonzero_rule: Literal["eta_nonzero_implies_h2=0_and_h1_is_arbitrary"]
    zero_block_vertical_rule: Literal[
        "for_(xi,eta)=(0,0)_incompressibility_and_mean_zero_give_h3=0"
    ]
    eta_zero_rule: Literal["eta_zero_allows_h1(z)_and_transverse_h2(z)=G(z)"]


class TaylorLedger(_B208Model):
    first_derivative: Literal["DN(v0)h-beta_prime(0)*g0=0"]
    first_projection: Literal["Pi0_DN(v0)q=0_for_every_divergence_free_q"]
    first_result: Literal["beta_prime(0)=0_because_g0_is_nonzero"]
    second_derivative: Literal["DN(v0)v_second(0)+2*N(h)-beta_second(0)*g0=0"]
    second_projection: Literal["2*Pi0_N(h)=beta_second(0)*g0"]
    quadratic_result: Literal["Pi0_N(h)=0_and_beta_second(0)=0"]
    expansion_convention: Literal[
        "v=v0+epsilon*h+epsilon_squared*k+epsilon_cubed*ell+o(epsilon_cubed)_"
        "beta=c*epsilon_cubed+o(epsilon_cubed)_after_the_first_two_coefficients_vanish"
    ]


class CubicLedger(_B208Model):
    kernel_nonlinearity: Literal["N(H,G,0)=-G*partial_y(H)*e1"]
    quadratic_range_equation: Literal["DN(v0)k+N(h)=0"]
    no_nonzero_streamwise_component_of_k: Literal[
        "horizontal_block_preservation_and_trivial_xi_nonzero_kernel_make_k_x_independent"
    ]
    vertical_range_identity: Literal["f_prime*k3=-G*partial_y(H)"]
    cubic_equation: Literal["DN(v0)ell+B(h,k)=c*g0"]
    cubic_projection: Literal["Pi0_B(h,k)=c*g0"]
    cubic_horizontal_average: Literal["Pi0_B(h,k)=-partial_z(average_y(H*k3))*e1"]
    cancellation_without_division: Literal[
        "f_prime*average_y(H*k3)=-G*average_y(H*partial_y(H))=0_then_continuity"
    ]
    cubic_result: Literal["Pi0_B(h,k)=0_and_beta_third(0)=0_for_C3_branches"]


class QuarticGateLedger(_B208Model):
    expansion: Literal["beta=d*epsilon_fourth+o(epsilon_fourth)_is_the_first_unexcluded_order"]
    full_gate: Literal["DN(v0)m+N(k)+B(h,ell)=d*g0"]
    projected_gate: Literal["Pi0_(N(k)+B(h,ell))=d*g0"]
    necessary_not_sufficient: Literal[True]


class ExactRangeCompatibleWitness(_B208Model):
    h: Literal["h=(sin(y),f_prime(z),0)"]
    k_vertical_component: Literal["k3=-cos(y)"]
    kernel_check: Literal["DN(v0)h=0"]
    quadratic_nonlinearity: Literal["N(h)=-f_prime(z)*cos(y)*e1"]
    range_check: Literal["DN(v0)k=f_prime(z)*cos(y)*e1=-N(h)"]
    product_average: Literal["average_y(sin(y)*(-cos(y)))=0"]
    cubic_projection: Literal["Pi0_B(h,k)=0"]
    exact_fourier_average_zero: Literal[True]

    @model_validator(mode="after")
    def reconstructs_witness(self) -> Self:
        if not self.exact_fourier_average_zero:
            raise ValueError("B208 exact Fourier average cancellation drifted")
        if horizontal_average_of_witness_product() != (Fraction(), Fraction()):
            raise ValueError("B208 exact witness horizontal average drifted")
        return self


class TruthBoundary(_B208Model):
    exact_specific_shear_kernel_certified: Literal[True]
    beta_first_and_second_derivatives_zero_for_c2_branches_certified: Literal[True]
    beta_third_derivative_zero_for_c3_branches_certified: Literal[True]
    quartic_necessary_gate_certified: Literal[True]
    nonzero_branch_excluded: Literal[False]
    all_orders_obstruction_certified: Literal[False]
    continuation_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B208MathematicalPayload(_B208Model):
    setting: SettingLedger
    exact_base: ExactBaseData
    kernel: KernelLedger
    taylor: TaylorLedger
    cubic: CubicLedger
    quartic: QuarticGateLedger
    witness: ExactRangeCompatibleWitness
    truth: TruthBoundary


class B208ShearKernelRigidityCertificate(_B208Model):
    schema_version: Literal["b208-shear-kernel-rigidity-v2"]
    verdict: Literal["EXACT_SHEAR_KERNEL_QUADRATIC_AND_CUBIC_TAYLOR_OBSTRUCTION_ONLY"]
    runtime_target: RuntimeTargetBinding
    mathematics: B208MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B208 mathematical digest drifted")
        return self


class EvidenceArtifact(_B208Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B208EvidenceSummary(_B208Model):
    schema_version: Literal["b208-shear-kernel-rigidity-summary-v2"]
    verdict: Literal["EXACT_SHEAR_KERNEL_QUADRATIC_AND_CUBIC_TAYLOR_OBSTRUCTION_ONLY"]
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
            raise ValueError("B208 evidence artifact roles or paths drifted")
        anchored = tuple(
            (artifact.role, artifact.sha256)
            for artifact in self.artifacts
            if artifact.role not in ("python_source", "test")
        )
        if anchored != EXPECTED_ANCHORED_ARTIFACT_DIGESTS:
            raise ValueError("B208 anchored artifact digest drifted")
        return self


def _complex_add(
    left: tuple[ExactScalar, ExactScalar], right: tuple[ExactScalar, ExactScalar]
) -> tuple[ExactScalar, ExactScalar]:
    return left[0] + right[0], left[1] + right[1]


def _complex_multiply(
    left: tuple[ExactScalar, ExactScalar], right: tuple[ExactScalar, ExactScalar]
) -> tuple[ExactScalar, ExactScalar]:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def horizontal_average_of_witness_product() -> tuple[ExactScalar, ExactScalar]:
    h_positive = Fraction(), Fraction(-1, 2)
    h_negative = Fraction(), Fraction(1, 2)
    k_positive = Fraction(-1, 2), Fraction()
    k_negative = Fraction(-1, 2), Fraction()
    return _complex_add(
        _complex_multiply(h_positive, k_negative),
        _complex_multiply(h_negative, k_positive),
    )


def exact_base_values() -> tuple[ExactScalar, ExactScalar, ExactScalar, ExactScalar]:
    lambda0 = Fraction(1**2 + 2**2, 2)
    return lambda0, Fraction(1) - lambda0, Fraction(4) - lambda0, Fraction(-3, 2)


def mathematical_digest(payload: B208MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _canonical_target_source_sha256(target_source: Path) -> Sha256Digest:
    certificate_digest = next(
        digest for role, digest in EXPECTED_ANCHORED_ARTIFACT_DIGESTS if role == "certificate"
    )
    source = target_source.read_bytes()
    certificate_digest_bytes = certificate_digest.encode()
    if source.count(certificate_digest_bytes) != 1:
        raise ValueError("B208 target source must contain exactly one certificate digest literal")
    normalized = source.replace(certificate_digest_bytes, b"0" * 64, 1)
    return hashlib.sha256(normalized).hexdigest()


def build_b208_shear_kernel_rigidity_certificate(
    target_source: Path = Path(__file__),
) -> B208ShearKernelRigidityCertificate:
    lambda0, first_coefficient, second_coefficient, double_leading = exact_base_values()
    mathematics = B208MathematicalPayload(
        setting=SettingLedger(
            equation=(
                "F(v,beta)=N(v)-beta*(L-lambda(v))*v_N(v)=-P((v_dot_grad)v)_L=-Delta_"
                "lambda(v)=inner(v,Lv)/inner(v,v)"
            ),
            base_shear="v0=(cos(z)+cos(2z))*e1",
            horizontal_projection=(
                "Pi0_is_full_average_over_x_and_y_equivalently_horizontal_wavevector_(0,0)_"
                "not_the_mean_zero_Leray_projection"
            ),
            domain="real_smooth_mean_zero_divergence_free_fields_on_the_2pi_cubic_torus",
        ),
        exact_base=ExactBaseData(
            active_vertical_wavenumbers=(1, 2),
            equal_cosine_coefficients=True,
            lambda0=ExactRational.from_fraction(lambda0),
            g0_cos_z_coefficient=ExactRational.from_fraction(first_coefficient),
            g0_cos_2z_coefficient=ExactRational.from_fraction(second_coefficient),
            simple_zero_cosine=ExactRational.from_fraction(Fraction(1, 2)),
            simple_zero_f_second=ExactRational.from_fraction(Fraction(3, 2)),
            double_zero_order=2,
            double_zero_leading_coefficient=ExactRational.from_fraction(double_leading),
        ),
        kernel=KernelLedger(
            nonzero_streamwise_pressure_equations=(
                "i*xi*f*h1+f_prime*w=i*xi*p_i*xi*f*h2=i*eta*p_p_prime=i*xi*f*w"
            ),
            rayleigh_equation="f*(w_second-kappa_squared*w)-f_second*w=0",
            factorization=("w=f*y_implies_(f_squared*y_prime)_prime-kappa_squared*f_squared*y=0"),
            simple_zero_rule="at_cos_z=1/2_f_second=3/2_so_w=0",
            double_zero_rule=(
                "at_z=pi_the_regular_Frobenius_exponent_is_2_and_smooth_w_is_divisible_by_f"
            ),
            energy_identity=(
                "integral_f_squared*(abs(y_prime)^2+kappa_squared*abs(y)^2)=0_for_kappa_squared>0"
            ),
            nonzero_streamwise_kernel="ker_DN_on_every_xi_nonzero_block_is_zero",
            zero_streamwise_kernel="ker_DN_on_xi_zero_is_h=(H(y,z),G(z),0)",
            eta_nonzero_leray_rule=(
                "for_xi_zero_eta_nonzero_f_prime*h3*e1_is_divergence_free_and_P_is_identity"
            ),
            eta_nonzero_rule="eta_nonzero_implies_h2=0_and_h1_is_arbitrary",
            zero_block_vertical_rule=(
                "for_(xi,eta)=(0,0)_incompressibility_and_mean_zero_give_h3=0"
            ),
            eta_zero_rule="eta_zero_allows_h1(z)_and_transverse_h2(z)=G(z)",
        ),
        taylor=TaylorLedger(
            first_derivative="DN(v0)h-beta_prime(0)*g0=0",
            first_projection="Pi0_DN(v0)q=0_for_every_divergence_free_q",
            first_result="beta_prime(0)=0_because_g0_is_nonzero",
            second_derivative="DN(v0)v_second(0)+2*N(h)-beta_second(0)*g0=0",
            second_projection="2*Pi0_N(h)=beta_second(0)*g0",
            quadratic_result="Pi0_N(h)=0_and_beta_second(0)=0",
            expansion_convention=(
                "v=v0+epsilon*h+epsilon_squared*k+epsilon_cubed*ell+o(epsilon_cubed)_"
                "beta=c*epsilon_cubed+o(epsilon_cubed)_after_the_first_two_coefficients_vanish"
            ),
        ),
        cubic=CubicLedger(
            kernel_nonlinearity="N(H,G,0)=-G*partial_y(H)*e1",
            quadratic_range_equation="DN(v0)k+N(h)=0",
            no_nonzero_streamwise_component_of_k=(
                "horizontal_block_preservation_and_trivial_xi_nonzero_kernel_make_k_x_independent"
            ),
            vertical_range_identity="f_prime*k3=-G*partial_y(H)",
            cubic_equation="DN(v0)ell+B(h,k)=c*g0",
            cubic_projection="Pi0_B(h,k)=c*g0",
            cubic_horizontal_average="Pi0_B(h,k)=-partial_z(average_y(H*k3))*e1",
            cancellation_without_division=(
                "f_prime*average_y(H*k3)=-G*average_y(H*partial_y(H))=0_then_continuity"
            ),
            cubic_result="Pi0_B(h,k)=0_and_beta_third(0)=0_for_C3_branches",
        ),
        quartic=QuarticGateLedger(
            expansion="beta=d*epsilon_fourth+o(epsilon_fourth)_is_the_first_unexcluded_order",
            full_gate="DN(v0)m+N(k)+B(h,ell)=d*g0",
            projected_gate="Pi0_(N(k)+B(h,ell))=d*g0",
            necessary_not_sufficient=True,
        ),
        witness=ExactRangeCompatibleWitness(
            h="h=(sin(y),f_prime(z),0)",
            k_vertical_component="k3=-cos(y)",
            kernel_check="DN(v0)h=0",
            quadratic_nonlinearity="N(h)=-f_prime(z)*cos(y)*e1",
            range_check="DN(v0)k=f_prime(z)*cos(y)*e1=-N(h)",
            product_average="average_y(sin(y)*(-cos(y)))=0",
            cubic_projection="Pi0_B(h,k)=0",
            exact_fourier_average_zero=True,
        ),
        truth=TruthBoundary(
            exact_specific_shear_kernel_certified=True,
            beta_first_and_second_derivatives_zero_for_c2_branches_certified=True,
            beta_third_derivative_zero_for_c3_branches_certified=True,
            quartic_necessary_gate_certified=True,
            nonzero_branch_excluded=False,
            all_orders_obstruction_certified=False,
            continuation_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B208ShearKernelRigidityCertificate(
        schema_version="b208-shear-kernel-rigidity-v2",
        verdict=VERDICT,
        runtime_target=RuntimeTargetBinding(
            path="src/ns_persistence/certification/shear_kernel_rigidity.py",
            canonical_sha256=_canonical_target_source_sha256(target_source),
            normalization=(
                "certificate_artifact_digest_literal_replaced_by_64_ascii_zeroes_before_sha256"
            ),
        ),
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_certificate(root: Path) -> B208ShearKernelRigidityCertificate:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    target_source_path = root / EXPECTED_EVIDENCE_ARTIFACTS[0][1]
    certificate = B208ShearKernelRigidityCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    if certificate != build_b208_shear_kernel_rigidity_certificate(target_source_path):
        raise ValueError("B208 certificate does not match the canonical payload")
    return certificate


def build_b208_summary(root: Path) -> B208EvidenceSummary:
    certificate = _canonical_certificate(root)
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B208EvidenceSummary(
        schema_version="b208-shear-kernel-rigidity-summary-v2",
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


def verify_b208_summary(root: Path, summary_path: Path) -> B208EvidenceSummary:
    summary = B208EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        observed = _sha256(root / artifact.path)
        if observed != artifact.sha256:
            raise ValueError(f"artifact digest mismatch: {artifact.role}")
    certificate = _canonical_certificate(root)
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B208 summary mathematical digest drifted")
    return summary


def _write_model(path: Path, model: _B208Model) -> None:
    path.write_text(model.model_dump_json(indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B208 exact shear-kernel packet.")
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if arguments.command == "build":
        if len(arguments.paths) != 1:
            parser.error("build requires OUTPUT")
        _write_model(Path(arguments.paths[0]), build_b208_shear_kernel_rigidity_certificate())
        return
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and SUMMARY")
    root = Path(arguments.paths[0])
    summary_path = Path(arguments.paths[1])
    if arguments.command == "summary":
        _write_model(summary_path, build_b208_summary(root))
        return
    verify_b208_summary(root, summary_path)


if __name__ == "__main__":
    main()
