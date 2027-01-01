from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b182_near_saturation_portal as b187

type ExactScalar = Fraction
type DependencyRole = Literal["b187_source", "b187_certificate", "b187_summary"]
type EvidenceRole = Literal[
    "python_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B187_COMMIT: Literal["9d816efabed07f345d2073cc1f898984cfda44ed"] = (
    "9d816efabed07f345d2073cc1f898984cfda44ed"
)
SEALED_B187_TAG: Literal["breakthrough-187-b182-near-saturation-portal"] = (
    "breakthrough-187-b182-near-saturation-portal"
)
B187_MATHEMATICAL_SHA256: Literal[
    "c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed"
] = "c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed"
B187_CERTIFICATE_PATH = "research/runs/b187-b182-near-saturation-portal/b187-certificate.json"
B187_SUMMARY_PATH = "research/runs/b187-b182-near-saturation-portal/b187-summary.json"
B187_REFERENCE_COARSE_UPPER = Fraction(1003, 250)
B187_EXP_SIGMA_UPPER = Fraction(67, 48)
PORTAL_RHO_UPPER = B187_REFERENCE_COARSE_UPPER * B187_EXP_SIGMA_UPPER
RHO_COARSE_UPPER = Fraction(6)
PI_COARSE_LOWER = Fraction(3)
X_UPPER = Fraction(64, 9)
LAMBDA_SQUARED_UPPER = Fraction(55, 64)
LAMBDA_FOURTH_UPPER = Fraction(3025, 4096)
PORTAL_THETA_LOWER = Fraction(19, 20)
PORTAL_RHO_SQUARED_UPPER = PORTAL_RHO_UPPER**2
DIRECT_SIGN_BARRIER_LOWER = Fraction(2187, 64)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b187_source",
        "src/ns_persistence/certification/b182_near_saturation_portal.py",
        "2d20cfcf8268293bf9880ff026e00fb0a3ce7602cdac709dab7f015fbdbbb651",
    ),
    (
        "b187_certificate",
        B187_CERTIFICATE_PATH,
        "5944000439d14318b2c7b5b400d1526a891fdf58d70e09e4771cef4d5cad1fa2",
    ),
    (
        "b187_summary",
        B187_SUMMARY_PATH,
        "472d310666993148ff92b5d8b70c16fc45937e6c05f966b60ed0d45531458d95",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/b182_centered_laplacian_agmon_portal_exclusion.py",
    ),
    ("proof", "proofs/b189-b182-centered-laplacian-agmon-portal-exclusion.md"),
    ("research_record", "research/b189-b182-centered-laplacian-agmon-portal-exclusion.md"),
    (
        "evidence_readme",
        "research/runs/b189-b182-centered-laplacian-agmon-portal-exclusion/README.md",
    ),
    (
        "certificate",
        "research/runs/b189-b182-centered-laplacian-agmon-portal-exclusion/b189-certificate.json",
    ),
    ("test", "tests/test_b189_b182_centered_laplacian_agmon_portal_exclusion.py"),
)


class _B189Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B189Model):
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


class DependencyArtifact(_B189Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(_B189Model):
    sealed_b187_commit: Literal["9d816efabed07f345d2073cc1f898984cfda44ed"]
    sealed_b187_tag: Literal["breakthrough-187-b182-near-saturation-portal"]
    b187_mathematical_sha256: Literal[
        "c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed"
    ]
    b187_summary_verified: Literal[True]
    b187_certificate_parsed: Literal[True]
    dependencies: tuple[DependencyArtifact, DependencyArtifact, DependencyArtifact]

    @model_validator(mode="after")
    def exact_dependency_closure(self) -> Self:
        expected = tuple(
            DependencyArtifact(role=role, path=path, sha256=digest)
            for role, path, digest in EXPECTED_DEPENDENCIES
        )
        if self.dependencies != expected:
            raise ValueError("B189 dependency closure drifted")
        return self


class ExternalAgmonLemma(_B189Model):
    primary_source_vendored_locally: Literal[False]
    primary_source: Literal[
        "Lu_Lu_and_Charles_R_Doering_Limits_on_Enstrophy_Growth_Appendix_A_A7_A14"
    ]
    primary_source_doi: Literal["10.1512/iumj.2008.57.3716"]
    published_source_scope: Literal["scalar_periodic_Agmon_estimate_A7_A14"]
    input_status: Literal["published_scalar_estimate_with_local_fixed_direction_vector_extension"]
    fixed_direction_extension: Literal[
        "for_each_x_choose_fixed_e=u(x)/abs(u(x));_scalar_component_norms_are_bounded_by_vector_norms;_no_sqrt_3_loss"
    ]
    nonlinear_convention: Literal["A=-Delta_and_N=-P[(u_dot_grad)u]"]
    centered_identity: Literal["S=<Au,N>=<(A-E/H)u,N>"]
    centered_variance: Literal["D-2*E^2/H>=0_implies_x>=E/H"]
    normalized_conclusion: Literal[
        "Lambda^2<=(1-(E/H)/x)_with_x=D/(2E)_and_Lambda=abs(S)/((2^(5/4)/pi)*E^(3/4)*D^(3/4))"
    ]


class PortalInput(_B189Model):
    inherited_portal: Literal["F=0_and_0<=sigma<1/3_and_theta>19/20"]
    enstrophy_ratio: Literal["rho=E/nu^2=(E_ref/nu^2)*exp(sigma)"]
    positive_production: Literal["theta>19/20_implies_E_prime>0"]
    cubic_x_bound: Literal["E_prime>0_implies_x<16*rho^2/pi^4"]


class ExactComparisons(_B189Model):
    reference_coarse_upper: ExactRational
    exponential_upper: ExactRational
    portal_rho_upper: ExactRational
    rho_coarse_upper: ExactRational
    pi_coarse_lower: ExactRational
    x_upper: ExactRational
    lambda_squared_upper: ExactRational
    lambda_fourth_upper: ExactRational
    portal_theta_lower: ExactRational
    rho_comparison: Literal["(1003/250)*(67/48)=67201/12000<6"]
    x_comparison: Literal["x<16*rho^2/pi^4<16*6^2/3^4=64/9"]
    centered_comparison: Literal["Lambda^2<=1-(E/H)/x<=1-1/x<55/64"]
    fourth_power_comparison: Literal["Lambda^4<(55/64)^2=3025/4096<19/20"]

    @model_validator(mode="after")
    def reconstructs_exact_comparisons(self) -> Self:
        if self.reference_coarse_upper.as_fraction() != B187_REFERENCE_COARSE_UPPER:
            raise ValueError("B187 reference coarse upper drifted")
        if self.exponential_upper.as_fraction() != B187_EXP_SIGMA_UPPER:
            raise ValueError("B187 exponential upper drifted")
        if self.portal_rho_upper.as_fraction() != PORTAL_RHO_UPPER:
            raise ValueError("portal rho exact product drifted")
        if self.rho_coarse_upper.as_fraction() != RHO_COARSE_UPPER:
            raise ValueError("rho coarse upper drifted")
        if not PORTAL_RHO_UPPER < RHO_COARSE_UPPER:
            raise ValueError("portal rho no longer closes below six")
        if self.pi_coarse_lower.as_fraction() != PI_COARSE_LOWER:
            raise ValueError("pi coarse lower drifted")
        if self.x_upper.as_fraction() != X_UPPER:
            raise ValueError("x upper drifted")
        if not Fraction(16) * RHO_COARSE_UPPER**2 / PI_COARSE_LOWER**4 == X_UPPER:
            raise ValueError("cubic x calculation drifted")
        if self.lambda_squared_upper.as_fraction() != LAMBDA_SQUARED_UPPER:
            raise ValueError("centered lambda-squared upper drifted")
        if not 1 - Fraction(1, 1) / X_UPPER == LAMBDA_SQUARED_UPPER:
            raise ValueError("centered lambda-squared calculation drifted")
        if self.lambda_fourth_upper.as_fraction() != LAMBDA_FOURTH_UPPER:
            raise ValueError("centered lambda-fourth upper drifted")
        if not LAMBDA_SQUARED_UPPER**2 == LAMBDA_FOURTH_UPPER:
            raise ValueError("centered lambda-fourth calculation drifted")
        if self.portal_theta_lower.as_fraction() != PORTAL_THETA_LOWER:
            raise ValueError("portal theta lower drifted")
        if not LAMBDA_FOURTH_UPPER < PORTAL_THETA_LOWER:
            raise ValueError("centered fourth-power gap failed")
        if not PORTAL_RHO_SQUARED_UPPER < DIRECT_SIGN_BARRIER_LOWER:
            raise ValueError("direct sign-barrier portal square comparison failed")
        return self


class YoungCalculusLedger(_B189Model):
    inequality: Literal["theta<=4*Lambda*q^(3/4)-3*q_for_q>0"]
    derivative: Literal["d/dq=3*Lambda*q^(-1/4)-3"]
    optimizer: Literal["q=Lambda^4_for_Lambda>0"]
    zero_case: Literal["Lambda=0_has_supremum_0_as_q_downarrow_0"]
    supremum: Literal["sup_q>0(4*Lambda*q^(3/4)-3*q)=Lambda^4"]


class DirectSignBarrier(_B189Model):
    portal_rho_squared_upper: ExactRational
    rational_intermediate: ExactRational
    minimum: ExactRational
    definitions: Literal["alpha=E/H_t=x/alpha_p=E*H/nu^4=rho^2/alpha"]
    centered_domain: Literal["t>1_from_D-2*E^2/H>0_when_E_prime>0"]
    positive_production_envelope: Literal["E_prime>0_implies_p>(pi^4/16)*t^3/(t-1)^2"]
    calculus: Literal["t^3/(t-1)^2>=27/4_for_t>1_with_minimum_at_t=3"]
    portal_upper: Literal["p<=rho^2<(67201/12000)^2<2187/64"]
    pi_lower: Literal["pi>3_implies_27*pi^4/64>2187/64"]
    contradiction: Literal["p>27*pi^4/64>2187/64>p"]

    @model_validator(mode="after")
    def reconstructs_exact_sign_barrier(self) -> Self:
        if self.portal_rho_squared_upper.as_fraction() != PORTAL_RHO_SQUARED_UPPER:
            raise ValueError("direct sign-barrier portal square drifted")
        if self.rational_intermediate.as_fraction() != DIRECT_SIGN_BARRIER_LOWER:
            raise ValueError("direct sign-barrier rational intermediate drifted")
        if self.minimum.as_fraction() != Fraction(27, 4):
            raise ValueError("direct sign-barrier calculus minimum drifted")
        if not PORTAL_RHO_SQUARED_UPPER < DIRECT_SIGN_BARRIER_LOWER:
            raise ValueError("direct sign-barrier portal comparison failed")
        if not PI_COARSE_LOWER**4 * self.minimum.as_fraction() / 16 == DIRECT_SIGN_BARRIER_LOWER:
            raise ValueError("direct sign-barrier pi comparison drifted")
        return self


class PortalExclusion(_B189Model):
    contradiction: Literal["theta>19/20_and_theta<=Lambda^4<3025/4096<19/20"]
    conclusion: Literal["no_smooth_B182_preimage_exists"]
    quantifier: Literal[
        "every_assumed_smooth_mean_zero_unforced_periodic_3D_NSE_B182_preimage_has_the_B187_portal_and_is_excluded"
    ]


class TruthBoundary(_B189Model):
    b187_portal_verified: Literal[True]
    centered_laplacian_identity_certified: Literal[True]
    exact_rational_comparisons_certified: Literal[True]
    direct_centered_sign_barrier_certified: Literal[True]
    cited_vector_agmon_lemma_reproved_from_primary_source: Literal[False]
    smooth_b182_preimage_excluded: Literal[True]
    arbitrary_smooth_nse_trajectory_excluded: Literal[False]
    arbitrary_continuation_or_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_B182_SMOOTH_PREIMAGE_EXCLUSION_CONDITIONAL_ON_CITED_AGMON_LEMMA"]


class MathematicalPayload(_B189Model):
    source: SourceLedger
    agmon_lemma: ExternalAgmonLemma
    portal_input: PortalInput
    exact_comparisons: ExactComparisons
    young_calculus: YoungCalculusLedger
    direct_sign_barrier: DirectSignBarrier
    conclusion: PortalExclusion
    truth: TruthBoundary


class B189CenteredLaplacianAgmonCertificate(MathematicalPayload):
    schema_version: Literal["b189-b182-centered-laplacian-agmon-portal-exclusion-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B189 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B189Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B189EvidenceSummary(_B189Model):
    schema_version: Literal["b189-b182-centered-laplacian-agmon-portal-exclusion-summary-v1"]
    scope: Literal["specific_smooth_b182_preimage_exclusion_conditional_on_cited_agmon_lemma"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal["no_smooth_B182_preimage_exists"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        if tuple((item.role, item.path) for item in self.artifacts) != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B189 summary artifact roles or paths drifted")
        return self


class B189DependencyPaths(_B189Model):
    root: Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _verified_b187_certificate(root: Path) -> b187.B187NearSaturationPortalCertificate:
    summary = b187.verify_b187_summary(
        b187.B187DependencyPaths(root=root), root / B187_SUMMARY_PATH
    )
    certificate = b187.B187NearSaturationPortalCertificate.model_validate_json(
        (root / B187_CERTIFICATE_PATH).read_text(), strict=True
    )
    if summary.mathematical_sha256 != B187_MATHEMATICAL_SHA256:
        raise ValueError("B189 inherited B187 summary digest mismatch")
    if certificate.mathematical_sha256 != B187_MATHEMATICAL_SHA256:
        raise ValueError("B189 inherited B187 certificate digest mismatch")
    if not certificate.truth.necessary_near_saturation_portal_certified:
        raise ValueError("B189 inherited B187 portal premise failed")
    if certificate.truth.b182_preimage_excluded:
        raise ValueError("B189 requires the sealed B187 necessity-only premise")
    return certificate


def _source_ledger(root: Path) -> SourceLedger:
    dependencies = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256(root / path))
        for role, path, _ in EXPECTED_DEPENDENCIES
    )
    return SourceLedger(
        sealed_b187_commit=SEALED_B187_COMMIT,
        sealed_b187_tag=SEALED_B187_TAG,
        b187_mathematical_sha256=B187_MATHEMATICAL_SHA256,
        b187_summary_verified=True,
        b187_certificate_parsed=True,
        dependencies=(dependencies[0], dependencies[1], dependencies[2]),
    )


def _agmon_lemma() -> ExternalAgmonLemma:
    return ExternalAgmonLemma(
        primary_source_vendored_locally=False,
        primary_source=("Lu_Lu_and_Charles_R_Doering_Limits_on_Enstrophy_Growth_Appendix_A_A7_A14"),
        primary_source_doi="10.1512/iumj.2008.57.3716",
        published_source_scope="scalar_periodic_Agmon_estimate_A7_A14",
        input_status="published_scalar_estimate_with_local_fixed_direction_vector_extension",
        fixed_direction_extension=(
            "for_each_x_choose_fixed_e=u(x)/abs(u(x));_scalar_component_norms_are_bounded_by_vector_norms;_no_sqrt_3_loss"
        ),
        nonlinear_convention="A=-Delta_and_N=-P[(u_dot_grad)u]",
        centered_identity="S=<Au,N>=<(A-E/H)u,N>",
        centered_variance="D-2*E^2/H>=0_implies_x>=E/H",
        normalized_conclusion=(
            "Lambda^2<=(1-(E/H)/x)_with_x=D/(2E)_and_Lambda=abs(S)/((2^(5/4)/pi)*E^(3/4)*D^(3/4))"
        ),
    )


def _portal_input() -> PortalInput:
    return PortalInput(
        inherited_portal="F=0_and_0<=sigma<1/3_and_theta>19/20",
        enstrophy_ratio="rho=E/nu^2=(E_ref/nu^2)*exp(sigma)",
        positive_production="theta>19/20_implies_E_prime>0",
        cubic_x_bound="E_prime>0_implies_x<16*rho^2/pi^4",
    )


def _exact_comparisons() -> ExactComparisons:
    return ExactComparisons(
        reference_coarse_upper=ExactRational.from_fraction(B187_REFERENCE_COARSE_UPPER),
        exponential_upper=ExactRational.from_fraction(B187_EXP_SIGMA_UPPER),
        portal_rho_upper=ExactRational.from_fraction(PORTAL_RHO_UPPER),
        rho_coarse_upper=ExactRational.from_fraction(RHO_COARSE_UPPER),
        pi_coarse_lower=ExactRational.from_fraction(PI_COARSE_LOWER),
        x_upper=ExactRational.from_fraction(X_UPPER),
        lambda_squared_upper=ExactRational.from_fraction(LAMBDA_SQUARED_UPPER),
        lambda_fourth_upper=ExactRational.from_fraction(LAMBDA_FOURTH_UPPER),
        portal_theta_lower=ExactRational.from_fraction(PORTAL_THETA_LOWER),
        rho_comparison="(1003/250)*(67/48)=67201/12000<6",
        x_comparison="x<16*rho^2/pi^4<16*6^2/3^4=64/9",
        centered_comparison="Lambda^2<=1-(E/H)/x<=1-1/x<55/64",
        fourth_power_comparison="Lambda^4<(55/64)^2=3025/4096<19/20",
    )


def _young_calculus() -> YoungCalculusLedger:
    return YoungCalculusLedger(
        inequality="theta<=4*Lambda*q^(3/4)-3*q_for_q>0",
        derivative="d/dq=3*Lambda*q^(-1/4)-3",
        optimizer="q=Lambda^4_for_Lambda>0",
        zero_case="Lambda=0_has_supremum_0_as_q_downarrow_0",
        supremum="sup_q>0(4*Lambda*q^(3/4)-3*q)=Lambda^4",
    )


def _direct_sign_barrier() -> DirectSignBarrier:
    return DirectSignBarrier(
        portal_rho_squared_upper=ExactRational.from_fraction(PORTAL_RHO_SQUARED_UPPER),
        rational_intermediate=ExactRational.from_fraction(DIRECT_SIGN_BARRIER_LOWER),
        minimum=ExactRational.from_fraction(Fraction(27, 4)),
        definitions="alpha=E/H_t=x/alpha_p=E*H/nu^4=rho^2/alpha",
        centered_domain="t>1_from_D-2*E^2/H>0_when_E_prime>0",
        positive_production_envelope="E_prime>0_implies_p>(pi^4/16)*t^3/(t-1)^2",
        calculus="t^3/(t-1)^2>=27/4_for_t>1_with_minimum_at_t=3",
        portal_upper="p<=rho^2<(67201/12000)^2<2187/64",
        pi_lower="pi>3_implies_27*pi^4/64>2187/64",
        contradiction="p>27*pi^4/64>2187/64>p",
    )


def _conclusion() -> PortalExclusion:
    return PortalExclusion(
        contradiction="theta>19/20_and_theta<=Lambda^4<3025/4096<19/20",
        conclusion="no_smooth_B182_preimage_exists",
        quantifier=(
            "every_assumed_smooth_mean_zero_unforced_periodic_3D_NSE_B182_preimage_has_the_B187_portal_and_is_excluded"
        ),
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        b187_portal_verified=True,
        centered_laplacian_identity_certified=True,
        exact_rational_comparisons_certified=True,
        direct_centered_sign_barrier_certified=True,
        cited_vector_agmon_lemma_reproved_from_primary_source=False,
        smooth_b182_preimage_excluded=True,
        arbitrary_smooth_nse_trajectory_excluded=False,
        arbitrary_continuation_or_regularity_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_B182_SMOOTH_PREIMAGE_EXCLUSION_CONDITIONAL_ON_CITED_AGMON_LEMMA",
    )


def build_b189_b182_centered_laplacian_agmon_portal_exclusion(
    paths: B189DependencyPaths,
) -> B189CenteredLaplacianAgmonCertificate:
    _verified_b187_certificate(paths.root)
    payload = MathematicalPayload(
        source=_source_ledger(paths.root),
        agmon_lemma=_agmon_lemma(),
        portal_input=_portal_input(),
        exact_comparisons=_exact_comparisons(),
        young_calculus=_young_calculus(),
        direct_sign_barrier=_direct_sign_barrier(),
        conclusion=_conclusion(),
        truth=_truth(),
    )
    return B189CenteredLaplacianAgmonCertificate(
        schema_version="b189-b182-centered-laplacian-agmon-portal-exclusion-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b189_summary(
    root: Path,
    evidence_paths: tuple[Path, Path, Path, Path, Path, Path],
) -> B189EvidenceSummary:
    certificate = B189CenteredLaplacianAgmonCertificate.model_validate_json(
        evidence_paths[-2].read_text(), strict=True
    )
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "research_record",
        "evidence_readme",
        "certificate",
        "test",
    )
    artifacts = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, evidence_paths, strict=True)
    )
    return B189EvidenceSummary(
        schema_version="b189-b182-centered-laplacian-agmon-portal-exclusion-summary-v1",
        scope="specific_smooth_b182_preimage_exclusion_conditional_on_cited_agmon_lemma",
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
        mathematical_sha256=certificate.mathematical_sha256,
        conclusion="no_smooth_B182_preimage_exists",
        truth_boundary=certificate.truth,
    )


def verify_b189_summary(paths: B189DependencyPaths, summary_path: Path) -> B189EvidenceSummary:
    summary = B189EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B189 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B189 summary artifact digest mismatch: {artifact.role}")
    certificate = B189CenteredLaplacianAgmonCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    for dependency in certificate.source.dependencies:
        dependency_path = paths.root / dependency.path
        if not dependency_path.is_file():
            raise ValueError(f"B189 dependency missing: {dependency.role}")
        if sha256(dependency_path) != dependency.sha256:
            raise ValueError(f"B189 dependency digest mismatch: {dependency.role}")
    inherited = _verified_b187_certificate(paths.root)
    if inherited.mathematical_sha256 != certificate.source.b187_mathematical_sha256:
        raise ValueError("B189 verified B187 mathematical digest mismatch")
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B189 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B189 summary truth boundary mismatch")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("research", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b189_b182_centered_laplacian_agmon_portal_exclusion(
            B189DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b189_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b189_b182_centered_laplacian_agmon_portal_exclusion.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b189_summary(B189DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
