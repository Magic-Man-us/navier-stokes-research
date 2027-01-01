from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import centered_product_envelope as b190

type ExactScalar = Fraction
type DependencyRole = Literal[
    "b190_source",
    "b190_proof",
    "b190_research",
    "b190_evidence_readme",
    "b190_certificate",
    "b190_summary",
    "b190_test",
]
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

B190_MATHEMATICAL_SHA256: Literal[
    "1bccfb3138791535a39a3bb5df1777bb475bffd470ed35019e0de77f63317615"
] = "1bccfb3138791535a39a3bb5df1777bb475bffd470ed35019e0de77f63317615"
B190_CERTIFICATE_PATH = "research/runs/b190-centered-product-envelope/b190-certificate.json"
B190_SUMMARY_PATH = "research/runs/b190-centered-product-envelope/b190-summary.json"

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b190_source",
        "src/ns_persistence/certification/centered_product_envelope.py",
        "ae9f43bd3961d6f87167338575c56b79e12db0194b3af13f624c6766372b3368",
    ),
    (
        "b190_proof",
        "proofs/b190-centered-product-envelope-small-data.md",
        "89f2164dca233cc163c2429d028740c7c260307c5f942d04848e14a3ad7267c8",
    ),
    (
        "b190_research",
        "research/b190-centered-product-envelope-small-data.md",
        "991bbab46d79475c9469f61891fc1e2d1b49841daeb688bafcece765b90d5d2b",
    ),
    (
        "b190_evidence_readme",
        "research/runs/b190-centered-product-envelope/README.md",
        "f11e11ae4e9ab85b11adc2afc65c878e6d128b2dbb0987f8427efda338e078ab",
    ),
    (
        "b190_certificate",
        B190_CERTIFICATE_PATH,
        "bcf065dbbf27b392db1c0597791f368ee68fa742b4b67a458ee7df050d203d5c",
    ),
    (
        "b190_summary",
        B190_SUMMARY_PATH,
        "908fa746489acd911c21b69f0a886ce73c802dc05951df474eb6139e5f8da059",
    ),
    (
        "b190_test",
        "tests/test_b190_centered_product_envelope.py",
        "6a485b6354fdef55bf6a22d5ec9b517addbc5c5fa321fe02dece8805b909f9f2",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/centered_incompressibility_depletion.py",
    ),
    ("proof", "proofs/b191-centered-incompressibility-depletion.md"),
    ("research_record", "research/b191-centered-incompressibility-depletion.md"),
    ("evidence_readme", "research/runs/b191-centered-incompressibility-depletion/README.md"),
    (
        "certificate",
        "research/runs/b191-centered-incompressibility-depletion/b191-certificate.json",
    ),
    ("test", "tests/test_b191_centered_incompressibility_depletion.py"),
)

KAPPA = Fraction(49, 50)
KAPPA_FOURTH = KAPPA**4
DEFECT_D = 1 - KAPPA_FOURTH
DEFECT_SQUARE_COMPARISON_LEFT = 12 * DEFECT_D
DEFECT_SQUARE_COMPARISON_RIGHT = KAPPA**2
CRITICAL_Y = Fraction(2, 3)
CRITICAL_DELTA = KAPPA_FOURTH * Fraction(1024, 2187)
NO_GROWTH_PRODUCT_COEFFICIENT = Fraction(27, 64) / KAPPA_FOURTH
MONOTONE_PRODUCT_COEFFICIENT = Fraction(1, 1) / KAPPA_FOURTH
MONOTONE_ENVELOPE = KAPPA_FOURTH * Fraction(16, 27)


class _B191Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B191Model):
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


class DependencyArtifact(_B191Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(_B191Model):
    b190_mathematical_sha256: Literal[
        "1bccfb3138791535a39a3bb5df1777bb475bffd470ed35019e0de77f63317615"
    ]
    b190_summary_verified: Literal[True]
    b190_certificate_parsed: Literal[True]
    dependencies: tuple[
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
    ]

    @model_validator(mode="after")
    def exact_dependency_closure(self) -> Self:
        expected = tuple(
            DependencyArtifact(role=role, path=path, sha256=digest)
            for role, path, digest in EXPECTED_DEPENDENCIES
        )
        if self.dependencies != expected:
            raise ValueError("B191 dependency closure drifted")
        return self


class IncompressibilityDefectLedger(_B191Model):
    scalar_agmon_premise: Literal[
        "mean_zero_scalar_periodic_Agmon_norm_phi_infinity<=(sqrt(2)/pi)*norm_grad_phi_2^(1/2)*norm_Delta_phi_2^(1/2)"
    ]
    vector_transfer: Literal[
        "at_a_maximum_choose_constant_unit_e_parallel_to_u_and_apply_scalar_Agmon_to_f=e_dot_u_and_to_w=u-e*f"
    ]
    mean_zero_components: Literal[True]
    divergence_identity: Literal["partial_e_f=-div_w_and_norm_div_w_2<=norm_grad_w_2"]
    defect_parameters: Literal[
        "r=norm_grad_w_2^2/norm_grad_u_2^2_s=norm_Delta_w_2^2/norm_Delta_u_2^2_a=norm_u_infinity/((sqrt(2)/pi)*norm_grad_u_2^(1/2)*norm_Delta_u_2^(1/2))"
    ]
    agmon_component_bound: Literal["a<=g=(1-r)^(1/4)*(1-s)^(1/4)"]
    nonlinear_defect: Literal["Q<=min(a,2*a*sqrt(r)+(r*s)^(1/4)*(sqrt(1-r)+sqrt(r)))<=m(r,s)"]
    kappa: ExactRational
    kappa_fourth: ExactRational
    defect_d: ExactRational
    square_comparison_left: ExactRational
    square_comparison_right: ExactRational
    strict_conclusion: Literal["sup_[0,1]^2_m(r,s)<49/50"]

    @model_validator(mode="after")
    def exact_defect_comparison(self) -> Self:
        observed = (
            self.kappa.as_fraction(),
            self.kappa_fourth.as_fraction(),
            self.defect_d.as_fraction(),
            self.square_comparison_left.as_fraction(),
            self.square_comparison_right.as_fraction(),
        )
        expected = (
            KAPPA,
            KAPPA_FOURTH,
            DEFECT_D,
            DEFECT_SQUARE_COMPARISON_LEFT,
            DEFECT_SQUARE_COMPARISON_RIGHT,
        )
        if observed != expected:
            raise ValueError("B191 incompressibility defect ledger drifted")
        if not DEFECT_SQUARE_COMPARISON_LEFT < DEFECT_SQUARE_COMPARISON_RIGHT:
            raise ValueError("B191 exact defect comparison is not strict")
        return self


class GeneralizedEnvelopeLedger(_B191Model):
    normalized_stretching: Literal[
        "abs(S)<=(49/50)*(2^(5/4)/pi)*E^(3/4)*D^(3/4)*sqrt(1-alpha/x)_with_strictness_when_x>alpha"
    ]
    scaling: Literal["X=81*rho^2/(16*pi^4)_delta=alpha/X_q=x/X_q>=delta"]
    statewise_bound: Literal["theta<=(196/50)*q^(1/4)*sqrt(q-delta)-3*q"]
    centered_equality_case: Literal["x=alpha_implies_q=delta_centered_vector=0_and_S=0"]
    one_shell_shear_regression: Literal[
        "u=(sin(x3),0,0)_has_alpha=x=1_S=0_and_realizes_0<=0_not_0<0"
    ]
    endpoint_value: Literal["q=delta_implies_theta=Phi_kappa(delta)=-3*delta"]
    strict_envelope: Literal[
        "theta<M_kappa(p)_for_every_nonzero_state_by_strict_depletion_when_q>delta_or_by_the_interior_maximum_when_q=delta"
    ]
    stationary_parameter: Literal["y=1-delta/q_in_(0,1)"]
    stationary_equation: Literal["delta=kappa^4*(y+2)^4*(1-y)/(81*y^2)"]
    maximizing_q: Literal["q_star=kappa^4*(y+2)^4/(81*y^2)"]
    exact_envelope: Literal["M_kappa=kappa^4*(y+2)^3*(3*y-2)/(27*y^2)"]
    exact_product_parameter: Literal["p=16*pi^4*y^2/(kappa^4*(y+2)^4*(1-y))"]
    critical_y: ExactRational
    critical_delta: ExactRational
    no_growth_product_coefficient: ExactRational
    monotone_product_coefficient: ExactRational
    monotone_envelope: ExactRational
    coupling: Literal["gamma*p*M_kappa=2*(3*y-2)/((y+2)*(1-y))"]
    coupling_sign: Literal["sign(gamma*p*M_kappa-2)=sign(y^2+4*y-4)"]

    @model_validator(mode="after")
    def exact_optimizer_thresholds(self) -> Self:
        observed = (
            self.critical_y.as_fraction(),
            self.critical_delta.as_fraction(),
            self.no_growth_product_coefficient.as_fraction(),
            self.monotone_product_coefficient.as_fraction(),
            self.monotone_envelope.as_fraction(),
        )
        expected = (
            CRITICAL_Y,
            CRITICAL_DELTA,
            NO_GROWTH_PRODUCT_COEFFICIENT,
            MONOTONE_PRODUCT_COEFFICIENT,
            MONOTONE_ENVELOPE,
        )
        if observed != expected:
            raise ValueError("B191 generalized envelope threshold drifted")
        if generalized_delta_from_y(CRITICAL_Y) != CRITICAL_DELTA:
            raise ValueError("B191 critical delta identity failed")
        if generalized_envelope_from_y(CRITICAL_Y) != 0:
            raise ValueError("B191 no-growth envelope identity failed")
        if generalized_product_coefficient_from_y(CRITICAL_Y) != NO_GROWTH_PRODUCT_COEFFICIENT:
            raise ValueError("B191 no-growth product identity failed")
        return self


class ContinuationLedger(_B191Model):
    no_growth_region: Literal["p<=10546875*pi^4/23059204_implies_E_prime<=0"]
    forward_invariant_region: Literal["p<=6250000*pi^4/5764801_is_forward_invariant"]
    equality_endpoint: Literal[
        "p(0)=6250000*pi^4/5764801_implies_dp_dtau(0)<0_then_local_existence_enters_the_strict_region"
    ]
    continuation: Literal[
        "p(0)<=6250000*pi^4/5764801_implies_global_smooth_continuation_for_the_stated_periodic_unforced_class"
    ]
    high_product_limit: ExactRational
    high_product_no_go: Literal[
        "M_kappa_to_kappa^4_and_gamma*p*M_kappa-2_is_asymptotic_to_gamma*kappa^4*p-2_so_this_scalar_method_does_not_close_all_data"
    ]

    @model_validator(mode="after")
    def exact_high_product_limit(self) -> Self:
        if self.high_product_limit.as_fraction() != KAPPA_FOURTH:
            raise ValueError("B191 high-product limit drifted")
        return self


class TruthBoundary(_B191Model):
    exact_uniform_depletion_certified: Literal[True]
    generalized_product_envelope_certified: Literal[True]
    closed_small_data_endpoint_continuation_certified: Literal[True]
    sharp_kappa_certified: Literal[False]
    b190_primary_source_bytes_packaged: Literal[False]
    saturating_nse_fields_constructed: Literal[False]
    all_data_continuation_certified: Literal[False]
    unrestricted_regularity_or_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal[
        "EXACT_NONSHARP_INCOMPRESSIBILITY_DEPLETION_AND_CLOSED_SMALL_DATA_CONTINUATION_ONLY"
    ]


class MathematicalPayload(_B191Model):
    source: SourceLedger
    defect: IncompressibilityDefectLedger
    envelope: GeneralizedEnvelopeLedger
    continuation: ContinuationLedger
    truth: TruthBoundary


class B191CenteredIncompressibilityDepletionCertificate(MathematicalPayload):
    schema_version: Literal["b191-centered-incompressibility-depletion-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B191 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B191Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B191EvidenceSummary(_B191Model):
    schema_version: Literal["b191-centered-incompressibility-depletion-summary-v1"]
    scope: Literal["nonsharp_incompressibility_depletion_and_closed_small_data_continuation_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal["EH<=6250000*pi^4*nu^4/5764801_is_a_closed_global_continuation_region"]
    next_gate: Literal["certify_or_refute_a_sharper_incompressibility_defect_constant"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B191 summary artifact roles or paths drifted")
        return self


class B191DependencyPaths(_B191Model):
    root: Path


def generalized_delta_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return KAPPA_FOURTH * (value + 2) ** 4 * (1 - value) / (81 * value**2)


def generalized_envelope_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return KAPPA_FOURTH * (value + 2) ** 3 * (3 * value - 2) / (27 * value**2)


def generalized_product_coefficient_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return 16 * value**2 / (KAPPA_FOURTH * (value + 2) ** 4 * (1 - value))


def coupling_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return 2 * (3 * value - 2) / ((value + 2) * (1 - value))


def sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mathematical_digest(payload: MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _verified_b190(root: Path) -> b190.B190CenteredProductEnvelopeCertificate:
    summary = b190.verify_b190_summary(
        b190.B190DependencyPaths(root=root), root / B190_SUMMARY_PATH
    )
    certificate = b190.B190CenteredProductEnvelopeCertificate.model_validate_json(
        (root / B190_CERTIFICATE_PATH).read_text(), strict=True
    )
    if summary.mathematical_sha256 != B190_MATHEMATICAL_SHA256:
        raise ValueError("B191 inherited B190 summary mathematical digest mismatch")
    if certificate.mathematical_sha256 != B190_MATHEMATICAL_SHA256:
        raise ValueError("B191 inherited B190 certificate mathematical digest mismatch")
    if not certificate.truth.strict_small_data_continuation_certified:
        raise ValueError("B191 inherited B190 continuation theorem is not certified")
    return certificate


def _source(root: Path) -> SourceLedger:
    dependencies = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256(root / path))
        for role, path, _ in EXPECTED_DEPENDENCIES
    )
    return SourceLedger(
        b190_mathematical_sha256=B190_MATHEMATICAL_SHA256,
        b190_summary_verified=True,
        b190_certificate_parsed=True,
        dependencies=(
            dependencies[0],
            dependencies[1],
            dependencies[2],
            dependencies[3],
            dependencies[4],
            dependencies[5],
            dependencies[6],
        ),
    )


def _defect() -> IncompressibilityDefectLedger:
    return IncompressibilityDefectLedger(
        scalar_agmon_premise=(
            "mean_zero_scalar_periodic_Agmon_norm_phi_infinity<=(sqrt(2)/pi)*norm_grad_"
            "phi_2^(1/2)*norm_Delta_phi_2^(1/2)"
        ),
        vector_transfer=(
            "at_a_maximum_choose_constant_unit_e_parallel_to_u_and_apply_scalar_Agmon_to_"
            "f=e_dot_u_and_to_w=u-e*f"
        ),
        mean_zero_components=True,
        divergence_identity="partial_e_f=-div_w_and_norm_div_w_2<=norm_grad_w_2",
        defect_parameters=(
            "r=norm_grad_w_2^2/norm_grad_u_2^2_s=norm_Delta_w_2^2/norm_Delta_u_2^2_a="
            "norm_u_infinity/((sqrt(2)/pi)*norm_grad_u_2^(1/2)*norm_Delta_u_2^(1/2))"
        ),
        agmon_component_bound="a<=g=(1-r)^(1/4)*(1-s)^(1/4)",
        nonlinear_defect=("Q<=min(a,2*a*sqrt(r)+(r*s)^(1/4)*(sqrt(1-r)+sqrt(r)))<=m(r,s)"),
        kappa=ExactRational.from_fraction(KAPPA),
        kappa_fourth=ExactRational.from_fraction(KAPPA_FOURTH),
        defect_d=ExactRational.from_fraction(DEFECT_D),
        square_comparison_left=ExactRational.from_fraction(DEFECT_SQUARE_COMPARISON_LEFT),
        square_comparison_right=ExactRational.from_fraction(DEFECT_SQUARE_COMPARISON_RIGHT),
        strict_conclusion="sup_[0,1]^2_m(r,s)<49/50",
    )


def _envelope() -> GeneralizedEnvelopeLedger:
    return GeneralizedEnvelopeLedger(
        normalized_stretching=(
            "abs(S)<=(49/50)*(2^(5/4)/pi)*E^(3/4)*D^(3/4)*sqrt(1-alpha/x)_"
            "with_strictness_when_x>alpha"
        ),
        scaling="X=81*rho^2/(16*pi^4)_delta=alpha/X_q=x/X_q>=delta",
        statewise_bound="theta<=(196/50)*q^(1/4)*sqrt(q-delta)-3*q",
        centered_equality_case="x=alpha_implies_q=delta_centered_vector=0_and_S=0",
        one_shell_shear_regression="u=(sin(x3),0,0)_has_alpha=x=1_S=0_and_realizes_0<=0_not_0<0",
        endpoint_value="q=delta_implies_theta=Phi_kappa(delta)=-3*delta",
        strict_envelope=(
            "theta<M_kappa(p)_for_every_nonzero_state_by_strict_depletion_when_q>delta_or_"
            "by_the_interior_maximum_when_q=delta"
        ),
        stationary_parameter="y=1-delta/q_in_(0,1)",
        stationary_equation="delta=kappa^4*(y+2)^4*(1-y)/(81*y^2)",
        maximizing_q="q_star=kappa^4*(y+2)^4/(81*y^2)",
        exact_envelope="M_kappa=kappa^4*(y+2)^3*(3*y-2)/(27*y^2)",
        exact_product_parameter="p=16*pi^4*y^2/(kappa^4*(y+2)^4*(1-y))",
        critical_y=ExactRational.from_fraction(CRITICAL_Y),
        critical_delta=ExactRational.from_fraction(CRITICAL_DELTA),
        no_growth_product_coefficient=ExactRational.from_fraction(NO_GROWTH_PRODUCT_COEFFICIENT),
        monotone_product_coefficient=ExactRational.from_fraction(MONOTONE_PRODUCT_COEFFICIENT),
        monotone_envelope=ExactRational.from_fraction(MONOTONE_ENVELOPE),
        coupling="gamma*p*M_kappa=2*(3*y-2)/((y+2)*(1-y))",
        coupling_sign="sign(gamma*p*M_kappa-2)=sign(y^2+4*y-4)",
    )


def _continuation() -> ContinuationLedger:
    return ContinuationLedger(
        no_growth_region="p<=10546875*pi^4/23059204_implies_E_prime<=0",
        forward_invariant_region="p<=6250000*pi^4/5764801_is_forward_invariant",
        equality_endpoint=(
            "p(0)=6250000*pi^4/5764801_implies_dp_dtau(0)<0_then_local_existence_enters_"
            "the_strict_region"
        ),
        continuation=(
            "p(0)<=6250000*pi^4/5764801_implies_global_smooth_continuation_for_the_stated_"
            "periodic_unforced_class"
        ),
        high_product_limit=ExactRational.from_fraction(KAPPA_FOURTH),
        high_product_no_go=(
            "M_kappa_to_kappa^4_and_gamma*p*M_kappa-2_is_asymptotic_to_gamma*kappa^4*p-2_"
            "so_this_scalar_method_does_not_close_all_data"
        ),
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_uniform_depletion_certified=True,
        generalized_product_envelope_certified=True,
        closed_small_data_endpoint_continuation_certified=True,
        sharp_kappa_certified=False,
        b190_primary_source_bytes_packaged=False,
        saturating_nse_fields_constructed=False,
        all_data_continuation_certified=False,
        unrestricted_regularity_or_blowup_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_NONSHARP_INCOMPRESSIBILITY_DEPLETION_AND_CLOSED_SMALL_DATA_CONTINUATION_ONLY",
    )


def build_b191_centered_incompressibility_depletion(
    paths: B191DependencyPaths,
) -> B191CenteredIncompressibilityDepletionCertificate:
    _verified_b190(paths.root)
    payload = MathematicalPayload(
        source=_source(paths.root),
        defect=_defect(),
        envelope=_envelope(),
        continuation=_continuation(),
        truth=_truth(),
    )
    return B191CenteredIncompressibilityDepletionCertificate(
        schema_version="b191-centered-incompressibility-depletion-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> ArtifactPath:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b191_summary(
    root: Path,
    evidence_paths: tuple[Path, Path, Path, Path, Path, Path],
) -> B191EvidenceSummary:
    certificate = B191CenteredIncompressibilityDepletionCertificate.model_validate_json(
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
    return B191EvidenceSummary(
        schema_version="b191-centered-incompressibility-depletion-summary-v1",
        scope="nonsharp_incompressibility_depletion_and_closed_small_data_continuation_only",
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
        mathematical_sha256=certificate.mathematical_sha256,
        conclusion="EH<=6250000*pi^4*nu^4/5764801_is_a_closed_global_continuation_region",
        next_gate="certify_or_refute_a_sharper_incompressibility_defect_constant",
        truth_boundary=certificate.truth,
    )


def verify_b191_summary(paths: B191DependencyPaths, summary_path: Path) -> B191EvidenceSummary:
    summary = B191EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B191 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B191 summary artifact digest mismatch: {artifact.role}")
    certificate = B191CenteredIncompressibilityDepletionCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    _verified_b190(paths.root)
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B191 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B191 summary truth boundary mismatch")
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
        certificate = build_b191_centered_incompressibility_depletion(
            B191DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b191_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b191_centered_incompressibility_depletion.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b191_summary(B191DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
