from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import centered_incompressibility_depletion as b191

type ExactScalar = Fraction
type DependencyRole = Literal[
    "b191_source",
    "b191_proof",
    "b191_research",
    "b191_evidence_readme",
    "b191_certificate",
    "b191_summary",
    "b191_test",
]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B191_COMMIT: Literal["79b3163982fb12b070f2bbb9dd8ca38b6e22dc14"] = (
    "79b3163982fb12b070f2bbb9dd8ca38b6e22dc14"
)
B191_MATHEMATICAL_SHA256: Literal[
    "27b4e2d05d7b0e39b485094eef08343bfb09e8e342cbe89d9c344dd0dfc97a4b"
] = "27b4e2d05d7b0e39b485094eef08343bfb09e8e342cbe89d9c344dd0dfc97a4b"
B191_CERTIFICATE_PATH = (
    "research/runs/b191-centered-incompressibility-depletion/b191-certificate.json"
)
B191_SUMMARY_PATH = "research/runs/b191-centered-incompressibility-depletion/b191-summary.json"

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b191_source",
        "src/ns_persistence/certification/centered_incompressibility_depletion.py",
        "e9a917bca37c6455584228f895b1ac45c3947e65766801bd4b319ab6a05c95f4",
    ),
    (
        "b191_proof",
        "proofs/b191-centered-incompressibility-depletion.md",
        "c0b1cafe6d4b3324e9b847af224ac45b699e30cfa600a6afe1fdda043d6f4511",
    ),
    (
        "b191_research",
        "research/b191-centered-incompressibility-depletion.md",
        "1e82e18ea56375b90733eade60de1985cb65897c1581ac5b1fc7cd49da18ac46",
    ),
    (
        "b191_evidence_readme",
        "research/runs/b191-centered-incompressibility-depletion/README.md",
        "7eccaf91b1fc51f16cd1845f1faff3ce8978e342c837292552f33819966bc9bb",
    ),
    (
        "b191_certificate",
        B191_CERTIFICATE_PATH,
        "91326229ad490b1388e137e78adc396d17d25b2a832c2107cd605278dec74980",
    ),
    (
        "b191_summary",
        B191_SUMMARY_PATH,
        "a3e52a98ee3f539603f86d953805f001ba6265ee632b464c7553c4c87dcdc430",
    ),
    (
        "b191_test",
        "tests/test_b191_centered_incompressibility_depletion.py",
        "507a6f6b6afbe8839a7682fded79904bf117801c06684e2eb052563218360e36",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    ("python_source", "src/ns_persistence/certification/sharpened_incompressibility_depletion.py"),
    ("proof", "proofs/b193-sharpened-incompressibility-depletion.md"),
    ("research_record", "research/b193-sharpened-incompressibility-depletion.md"),
    ("evidence_readme", "research/runs/b193-sharpened-incompressibility-depletion/README.md"),
    (
        "certificate",
        "research/runs/b193-sharpened-incompressibility-depletion/b193-certificate.json",
    ),
    ("test", "tests/test_b193_sharpened_incompressibility_depletion.py"),
)

KAPPA = Fraction(97, 100)
KAPPA_SQUARED = KAPPA**2
KAPPA_FOURTH = KAPPA**4
DEFECT_D = 1 - KAPPA_FOURTH
DEFECT_E = 1 - KAPPA_SQUARED
DEFECT_E_SQUARED = DEFECT_E**2
SQRT_D_UPPER = Fraction(5_297, 15_625)
SQRT_E_UPPER = Fraction(152, 625)
SQRT_ONE_PLUS_KAPPA_SQUARED_UPPER = Fraction(697, 500)
BRANCH_SUBSTITUTION_UPPER = Fraction(9_462_394, 9_765_625)
HAND_BRANCH_UPPER = Fraction(94_626_669, 97_656_250)
CRITICAL_Y = Fraction(2, 3)
CRITICAL_DELTA = KAPPA_FOURTH * Fraction(1024, 2187)
NO_GROWTH_PRODUCT_COEFFICIENT = Fraction(27, 64) / KAPPA_FOURTH
MONOTONE_PRODUCT_COEFFICIENT = Fraction(1, 1) / KAPPA_FOURTH
MONOTONE_ENVELOPE = KAPPA_FOURTH * Fraction(16, 27)


class _B193Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B193Model):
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


class DependencyArtifact(_B193Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(_B193Model):
    sealed_b191_commit: Literal["79b3163982fb12b070f2bbb9dd8ca38b6e22dc14"]
    b191_mathematical_sha256: Literal[
        "27b4e2d05d7b0e39b485094eef08343bfb09e8e342cbe89d9c344dd0dfc97a4b"
    ]
    b191_summary_verified: Literal[True]
    b191_certificate_parsed: Literal[True]
    b191_transitive_closure_verified: Literal[True]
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
            raise ValueError("B193 dependency closure drifted")
        return self


class SharpDefectLedger(_B193Model):
    inherited_fixed_direction_identity: Literal[
        "Q<=m(r,s)=min(g,h)_g=(1-r)^(1/4)*(1-s)^(1/4)_h=2*g*sqrt(r)+(r*s)^(1/4)*(sqrt(1-r)+sqrt(r))"
    ]
    kappa: ExactRational
    kappa_squared: ExactRational
    kappa_fourth: ExactRational
    defect_d: ExactRational
    defect_e: ExactRational
    defect_e_squared: ExactRational
    threshold_implication: Literal["g>=kappa_implies_r<=d_and_s<=(d-r)/(1-r)"]
    identity: Literal["e^2-r*(d-r)/(1-r)=(r-e)^2/(1-r)"]
    product_consequence: Literal["r*s<=r*(d-r)/(1-r)<=e^2"]
    monotonic_branch: Literal["h<=2*kappa*sqrt(d)+sqrt(e)*(kappa^2+sqrt(d))"]
    sqrt_d_upper: ExactRational
    sqrt_e_upper: ExactRational
    sqrt_one_plus_kappa_squared_upper: ExactRational
    branch_substitution_upper: ExactRational
    branch_rational_upper: ExactRational
    strict_conclusion: Literal["sup_[0,1]^2_m(r,s)<97/100"]

    @model_validator(mode="after")
    def exact_hand_proof(self) -> Self:
        observed = (
            self.kappa.as_fraction(),
            self.kappa_squared.as_fraction(),
            self.kappa_fourth.as_fraction(),
            self.defect_d.as_fraction(),
            self.defect_e.as_fraction(),
            self.defect_e_squared.as_fraction(),
            self.sqrt_d_upper.as_fraction(),
            self.sqrt_e_upper.as_fraction(),
            self.sqrt_one_plus_kappa_squared_upper.as_fraction(),
            self.branch_substitution_upper.as_fraction(),
            self.branch_rational_upper.as_fraction(),
        )
        expected = (
            KAPPA,
            KAPPA_SQUARED,
            KAPPA_FOURTH,
            DEFECT_D,
            DEFECT_E,
            DEFECT_E_SQUARED,
            SQRT_D_UPPER,
            SQRT_E_UPPER,
            SQRT_ONE_PLUS_KAPPA_SQUARED_UPPER,
            BRANCH_SUBSTITUTION_UPPER,
            HAND_BRANCH_UPPER,
        )
        if observed != expected:
            raise ValueError("B193 sharp defect ledger drifted")
        if not SQRT_E_UPPER**2 > DEFECT_E:
            raise ValueError("B193 square-root e enclosure failed")
        if not SQRT_D_UPPER**2 > DEFECT_D:
            raise ValueError("B193 square-root d enclosure failed")
        if not SQRT_ONE_PLUS_KAPPA_SQUARED_UPPER**2 > 1 + KAPPA_SQUARED:
            raise ValueError("B193 square-root one-plus enclosure failed")
        if BRANCH_SUBSTITUTION_UPPER != (
            2 * KAPPA * SQRT_D_UPPER + SQRT_E_UPPER * (KAPPA_SQUARED + SQRT_D_UPPER)
        ):
            raise ValueError("B193 branch substitution reconstruction failed")
        if not BRANCH_SUBSTITUTION_UPPER < HAND_BRANCH_UPPER:
            raise ValueError("B193 branch substitution comparison failed")
        if not HAND_BRANCH_UPPER < KAPPA:
            raise ValueError("B193 rational branch comparison failed")
        return self


class GeneralizedEnvelopeLedger(_B193Model):
    normalized_stretching: Literal[
        "abs(S)<=(97/100)*(2^(5/4)/pi)*E^(3/4)*D^(3/4)*sqrt(1-alpha/x)_with_strictness_when_x>alpha"
    ]
    scaling: Literal["X=81*rho^2/(16*pi^4)_delta=alpha/X_q=x/X_q>=delta"]
    statewise_bound: Literal["theta<=(388/100)*q^(1/4)*sqrt(q-delta)-3*q"]
    centered_equality_case: Literal["x=alpha_implies_q=delta_centered_vector=0_and_S=0"]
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
            raise ValueError("B193 generalized envelope threshold drifted")
        if generalized_delta_from_y(CRITICAL_Y) != CRITICAL_DELTA:
            raise ValueError("B193 critical delta identity failed")
        if generalized_envelope_from_y(CRITICAL_Y) != 0:
            raise ValueError("B193 no-growth envelope identity failed")
        if generalized_product_coefficient_from_y(CRITICAL_Y) != NO_GROWTH_PRODUCT_COEFFICIENT:
            raise ValueError("B193 no-growth product identity failed")
        return self


class ContinuationLedger(_B193Model):
    no_growth_region: Literal["p<=42187500*pi^4/88529281_implies_E_prime<=0"]
    forward_invariant_region: Literal["p<=100000000*pi^4/88529281_is_forward_invariant"]
    equality_endpoint: Literal[
        "p(0)=100000000*pi^4/88529281_implies_dp_dtau(0)<0_then_local_existence_enters_the_strict_region"
    ]
    continuation: Literal[
        "p(0)<=100000000*pi^4/88529281_implies_global_smooth_continuation_for_the_stated_periodic_unforced_class"
    ]
    high_product_limit: ExactRational
    high_product_no_go: Literal[
        "M_kappa_to_kappa^4_and_gamma*p*M_kappa-2_is_asymptotic_to_gamma*kappa^4*p-2_so_this_scalar_method_does_not_close_all_data"
    ]

    @model_validator(mode="after")
    def exact_high_product_limit(self) -> Self:
        if self.high_product_limit.as_fraction() != KAPPA_FOURTH:
            raise ValueError("B193 high-product limit drifted")
        return self


class TruthBoundary(_B193Model):
    exact_uniform_depletion_certified: Literal[True]
    generalized_product_envelope_certified: Literal[True]
    closed_small_data_endpoint_continuation_certified: Literal[True]
    sharp_kappa_certified: Literal[False]
    b191_primary_source_bytes_packaged: Literal[False]
    saturating_nse_fields_constructed: Literal[False]
    all_data_continuation_certified: Literal[False]
    unrestricted_regularity_or_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal[
        "EXACT_SHARPER_NONSHARP_INCOMPRESSIBILITY_DEPLETION_AND_CLOSED_SMALL_DATA_CONTINUATION_ONLY"
    ]


class MathematicalPayload(_B193Model):
    source: SourceLedger
    defect: SharpDefectLedger
    envelope: GeneralizedEnvelopeLedger
    continuation: ContinuationLedger
    truth: TruthBoundary


class B193SharpenedIncompressibilityDepletionCertificate(MathematicalPayload):
    schema_version: Literal["b193-sharpened-incompressibility-depletion-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B193 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B193Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B193EvidenceSummary(_B193Model):
    schema_version: Literal["b193-sharpened-incompressibility-depletion-summary-v1"]
    scope: Literal[
        "sharper_nonsharp_incompressibility_depletion_and_closed_small_data_continuation_only"
    ]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal["EH<=100000000*pi^4*nu^4/88529281_is_a_closed_global_continuation_region"]
    next_gate: Literal["certify_or_refute_a_still_sharper_incompressibility_defect_constant"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        if (
            tuple((artifact.role, artifact.path) for artifact in self.artifacts)
            != EXPECTED_EVIDENCE_ARTIFACTS
        ):
            raise ValueError("B193 summary artifact roles or paths drifted")
        return self


class B193DependencyPaths(_B193Model):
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


def sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mathematical_digest(payload: MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _verified_b191(root: Path) -> b191.B191CenteredIncompressibilityDepletionCertificate:
    summary = b191.verify_b191_summary(
        b191.B191DependencyPaths(root=root), root / B191_SUMMARY_PATH
    )
    certificate = b191.B191CenteredIncompressibilityDepletionCertificate.model_validate_json(
        (root / B191_CERTIFICATE_PATH).read_text(), strict=True
    )
    if summary.mathematical_sha256 != B191_MATHEMATICAL_SHA256:
        raise ValueError("B193 inherited B191 summary mathematical digest mismatch")
    if certificate.mathematical_sha256 != B191_MATHEMATICAL_SHA256:
        raise ValueError("B193 inherited B191 certificate mathematical digest mismatch")
    if not certificate.truth.closed_small_data_endpoint_continuation_certified:
        raise ValueError("B193 inherited B191 continuation theorem is not certified")
    return certificate


def _source(root: Path) -> SourceLedger:
    dependencies = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256(root / path))
        for role, path, _ in EXPECTED_DEPENDENCIES
    )
    return SourceLedger(
        sealed_b191_commit=SEALED_B191_COMMIT,
        b191_mathematical_sha256=B191_MATHEMATICAL_SHA256,
        b191_summary_verified=True,
        b191_certificate_parsed=True,
        b191_transitive_closure_verified=True,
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


def _defect() -> SharpDefectLedger:
    return SharpDefectLedger(
        inherited_fixed_direction_identity="Q<=m(r,s)=min(g,h)_g=(1-r)^(1/4)*(1-s)^(1/4)_h=2*g*sqrt(r)+(r*s)^(1/4)*(sqrt(1-r)+sqrt(r))",
        kappa=ExactRational.from_fraction(KAPPA),
        kappa_squared=ExactRational.from_fraction(KAPPA_SQUARED),
        kappa_fourth=ExactRational.from_fraction(KAPPA_FOURTH),
        defect_d=ExactRational.from_fraction(DEFECT_D),
        defect_e=ExactRational.from_fraction(DEFECT_E),
        defect_e_squared=ExactRational.from_fraction(DEFECT_E_SQUARED),
        threshold_implication="g>=kappa_implies_r<=d_and_s<=(d-r)/(1-r)",
        identity="e^2-r*(d-r)/(1-r)=(r-e)^2/(1-r)",
        product_consequence="r*s<=r*(d-r)/(1-r)<=e^2",
        monotonic_branch="h<=2*kappa*sqrt(d)+sqrt(e)*(kappa^2+sqrt(d))",
        sqrt_d_upper=ExactRational.from_fraction(SQRT_D_UPPER),
        sqrt_e_upper=ExactRational.from_fraction(SQRT_E_UPPER),
        sqrt_one_plus_kappa_squared_upper=ExactRational.from_fraction(
            SQRT_ONE_PLUS_KAPPA_SQUARED_UPPER
        ),
        branch_substitution_upper=ExactRational.from_fraction(BRANCH_SUBSTITUTION_UPPER),
        branch_rational_upper=ExactRational.from_fraction(HAND_BRANCH_UPPER),
        strict_conclusion="sup_[0,1]^2_m(r,s)<97/100",
    )


def _envelope() -> GeneralizedEnvelopeLedger:
    return GeneralizedEnvelopeLedger(
        normalized_stretching="abs(S)<=(97/100)*(2^(5/4)/pi)*E^(3/4)*D^(3/4)*sqrt(1-alpha/x)_with_strictness_when_x>alpha",
        scaling="X=81*rho^2/(16*pi^4)_delta=alpha/X_q=x/X_q>=delta",
        statewise_bound="theta<=(388/100)*q^(1/4)*sqrt(q-delta)-3*q",
        centered_equality_case="x=alpha_implies_q=delta_centered_vector=0_and_S=0",
        endpoint_value="q=delta_implies_theta=Phi_kappa(delta)=-3*delta",
        strict_envelope="theta<M_kappa(p)_for_every_nonzero_state_by_strict_depletion_when_q>delta_or_by_the_interior_maximum_when_q=delta",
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
    )


def _continuation() -> ContinuationLedger:
    return ContinuationLedger(
        no_growth_region="p<=42187500*pi^4/88529281_implies_E_prime<=0",
        forward_invariant_region="p<=100000000*pi^4/88529281_is_forward_invariant",
        equality_endpoint="p(0)=100000000*pi^4/88529281_implies_dp_dtau(0)<0_then_local_existence_enters_the_strict_region",
        continuation="p(0)<=100000000*pi^4/88529281_implies_global_smooth_continuation_for_the_stated_periodic_unforced_class",
        high_product_limit=ExactRational.from_fraction(KAPPA_FOURTH),
        high_product_no_go="M_kappa_to_kappa^4_and_gamma*p*M_kappa-2_is_asymptotic_to_gamma*kappa^4*p-2_so_this_scalar_method_does_not_close_all_data",
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_uniform_depletion_certified=True,
        generalized_product_envelope_certified=True,
        closed_small_data_endpoint_continuation_certified=True,
        sharp_kappa_certified=False,
        b191_primary_source_bytes_packaged=False,
        saturating_nse_fields_constructed=False,
        all_data_continuation_certified=False,
        unrestricted_regularity_or_blowup_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_SHARPER_NONSHARP_INCOMPRESSIBILITY_DEPLETION_AND_CLOSED_SMALL_DATA_CONTINUATION_ONLY",
    )


def build_b193_sharpened_incompressibility_depletion(
    paths: B193DependencyPaths,
) -> B193SharpenedIncompressibilityDepletionCertificate:
    _verified_b191(paths.root)
    payload = MathematicalPayload(
        source=_source(paths.root),
        defect=_defect(),
        envelope=_envelope(),
        continuation=_continuation(),
        truth=_truth(),
    )
    return B193SharpenedIncompressibilityDepletionCertificate(
        schema_version="b193-sharpened-incompressibility-depletion-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> ArtifactPath:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b193_summary(
    root: Path, evidence_paths: tuple[Path, Path, Path, Path, Path, Path]
) -> B193EvidenceSummary:
    certificate = B193SharpenedIncompressibilityDepletionCertificate.model_validate_json(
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
    return B193EvidenceSummary(
        schema_version="b193-sharpened-incompressibility-depletion-summary-v1",
        scope="sharper_nonsharp_incompressibility_depletion_and_closed_small_data_continuation_only",
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
        mathematical_sha256=certificate.mathematical_sha256,
        conclusion="EH<=100000000*pi^4*nu^4/88529281_is_a_closed_global_continuation_region",
        next_gate="certify_or_refute_a_still_sharper_incompressibility_defect_constant",
        truth_boundary=certificate.truth,
    )


def verify_b193_summary(paths: B193DependencyPaths, summary_path: Path) -> B193EvidenceSummary:
    summary = B193EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B193 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B193 summary artifact digest mismatch: {artifact.role}")
    certificate = B193SharpenedIncompressibilityDepletionCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    _verified_b191(paths.root)
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B193 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B193 summary truth boundary mismatch")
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
        certificate = build_b193_sharpened_incompressibility_depletion(
            B193DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b193_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b193_sharpened_incompressibility_depletion.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b193_summary(B193DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
