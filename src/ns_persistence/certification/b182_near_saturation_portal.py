from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b182_first_contact_fuel_obstruction as b184
from ns_persistence.certification.stationary_tail_multiplier import machin_pi_bounds

type ExactScalar = Fraction
type RootInterval = Literal["32<z_star<100"]
type DependencyRole = Literal[
    "b184_source",
    "b184_certificate",
    "b184_summary",
    "machin_pi_source",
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
DecisionFlag = Annotated[bool, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B184_COMMIT: Literal["8350897c20ffb18382e583096120807786e37bac"] = (
    "8350897c20ffb18382e583096120807786e37bac"
)
SEALED_B184_TAG: Literal["breakthrough-184-accumulated-kinetic-first-contact-exclusion"] = (
    "breakthrough-184-accumulated-kinetic-first-contact-exclusion"
)
B184_MATHEMATICAL_SHA256: Literal[
    "31c070f81782a388ad8149e6e43fd89ab68077dc1adc5b9c1bd41e869a828a89"
] = "31c070f81782a388ad8149e6e43fd89ab68077dc1adc5b9c1bd41e869a828a89"
B184_SUMMARY_PATH = (
    "research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/b184-summary.json"
)
B184_CERTIFICATE_PATH = (
    "research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/"
    "b184-b182-accumulated-kinetic-first-contact-exclusion.json"
)
B184_REFERENCE_UPPER = Fraction(
    6_141_946_279_742_773_657_600_000_000_000,
    1_531_093_146_204_250_943_738_539_293_717,
)
REFERENCE_COARSE_UPPER = Fraction(1003, 250)
PI_COARSE_LOWER = Fraction(157, 50)
FUEL_CAP = Fraction(9, 32)
PORTAL_SIGMA_UPPER = Fraction(1, 3)
PORTAL_THETA_LOWER = Fraction(19, 20)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b184_source",
        "src/ns_persistence/certification/b182_first_contact_fuel_obstruction.py",
        "0e9e8d09406d8f3e41aba2495be8b7c0919c9cf2d3815dd21247fa922877fde4",
    ),
    (
        "b184_certificate",
        B184_CERTIFICATE_PATH,
        "04c76f88db750dd97a9b7eac3cd936a41ad044007589b58a2ba74f40de74f376",
    ),
    (
        "b184_summary",
        B184_SUMMARY_PATH,
        "7a2aee2edadc68855b3581350ab372b5f48e8cf545384f45ae1e3541981018b1",
    ),
    (
        "machin_pi_source",
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    ("python_source", "src/ns_persistence/certification/b182_near_saturation_portal.py"),
    ("proof", "proofs/b187-b182-near-saturation-final-arc-portal.md"),
    ("research_record", "research/b187-b182-near-saturation-portal.md"),
    ("evidence_readme", "research/runs/b187-b182-near-saturation-portal/README.md"),
    (
        "certificate",
        "research/runs/b187-b182-near-saturation-portal/b187-certificate.json",
    ),
    ("test", "tests/test_b187_b182_near_saturation_portal.py"),
)


class _B187Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B187Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: ExactScalar) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class DependencyArtifact(_B187Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(_B187Model):
    sealed_b184_commit: Literal["8350897c20ffb18382e583096120807786e37bac"]
    sealed_b184_tag: Literal["breakthrough-184-accumulated-kinetic-first-contact-exclusion"]
    b184_mathematical_sha256: Literal[
        "31c070f81782a388ad8149e6e43fd89ab68077dc1adc5b9c1bd41e869a828a89"
    ]
    inherited_root_interval: RootInterval
    b184_summary_verified: Literal[True]
    b184_certificate_parsed: Literal[True]
    dependencies: tuple[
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
            raise ValueError("B187 dependency closure drifted")
        return self


class NormalizationLedger(_B187Model):
    torus: Literal["T3=(R/(2*pi*Z))^3"]
    kinetic_energy: Literal["H=(1/2)*sum_k_abs(u_k)^2"]
    enstrophy: Literal["E=(1/2)*sum_k_abs(k)^2*abs(u_k)^2"]
    energy_identity: Literal["H_prime=-2*nu*E"]
    poincare: Literal["H<=E_for_mean_zero_fields"]
    gamma: Literal["gamma=27/(8*pi^4)"]
    theta: Literal["theta=nu^3*E_prime/(gamma*E^3)"]
    logarithmic_enstrophy: Literal["sigma=log(E/E0)"]
    normalized_cubic_term: Literal["Acal=L*nu*E_prime/E^2"]
    reference_coefficient: Literal["C0=gamma*L*E0/nu^2>0"]
    canonical_gap: Literal["F=Acal-C0*(1+sigma)"]
    gap_identity: Literal["F/C0=theta*exp(sigma)-(1+sigma)"]


class HypothesisLedger(_B187Model):
    equation: Literal["smooth_mean_zero_unforced_periodic_3D_NSE_on_[0,T]"]
    launch: Literal["E(0)=E0=E_ref>0"]
    target: Literal["E(T)=E0*exp(z_star)_with_z_star>32_and_F(T)=0"]
    logarithmic_enstrophy: Literal["sigma(t)=log(E(t)/E0)"]
    last_return: Literal["t0=max{t_in_[0,T]:E(t)=E0}"]
    last_return_consequences: Literal["t0<T_and_sigma(t)>0_for_t_in_(t0,T]_and_F(t0)<=0"]
    last_return_gap_reason: Literal[
        "sigma(t0)=0_and_global_cubic_barrier_theta(t0)<=1_imply_F(t0)<=0"
    ]


class FinalArcLemmaLedger(_B187Model):
    hypotheses: Literal[
        "E(t0)=E0_and_sigma>=0_and_F<=0_on_[t0,t1]_with_smooth_unforced_periodic_NSE"
    ]
    fuel: Literal["kappa=gamma*E0*(H(t0)-H(t))/(2*nu^4)"]
    height: Literal["Y=log(1+sigma)"]
    normalized_speed: Literal["b=nu^3*E_prime/(gamma*E0*E^2*(1+sigma))"]
    exact_speed_law: Literal["dY/dkappa=b_without_dividing_by_E_prime"]
    local_speed_limit: Literal["F<=0_and_sigma>=0_imply_b<=1_on_the_final_arc"]
    conclusion: Literal["log(1+sigma(t1))<=gamma*E0*(H(t0)-H(t1))/(2*nu^4)"]
    coarse_conclusion: Literal["log(1+sigma(t1))<=gamma*(E0/nu^2)^2/2_using_H(t0)<=H(0)<=E0"]
    requires_global_first_contact: Literal[False]
    permits_negative_enstrophy_production: Literal[True]


class ExactPortalBounds(_B187Model):
    b184_reference_upper: ExactRational
    reference_coarse_upper: ExactRational
    machin_pi_lower: ExactRational
    machin_pi_upper: ExactRational
    pi_coarse_lower: ExactRational
    gamma_rho_squared_half_upper: ExactRational
    fuel_cap: ExactRational
    exp_fuel_cap_upper: ExactRational
    exp_sigma_threshold_upper: ExactRational
    exp_sigma_auxiliary_upper: ExactRational
    theta_rational_lower: ExactRational
    theta_portal_lower: ExactRational
    factorial_tail_bound: Literal["n!>=2*3^(n-2)_for_every_integer_n>=2"]
    exponential_bound: Literal["exp(x)<=1+x+(x^2/2)/(1-x/3)_for_0<=x<3"]
    reference_comparison: Literal["E_ref/nu^2<U<1003/250"]
    pi_comparison: Literal["machin_pi_lower>157/50"]
    fuel_comparison: Literal["gamma*(E_ref/nu^2)^2/2<679056075/2430292804<9/32"]
    sigma_comparison: Literal["exp(9/32)<=2459/1856<4/3_implies_sigma_portal<1/3"]
    theta_comparison: Literal["exp(1/3)<=67/48<80/57_implies_theta_portal>64/67>19/20"]

    @model_validator(mode="after")
    def reconstructs_exact_bounds(self) -> Self:
        pi_lower, pi_upper = machin_pi_bounds()
        if self.b184_reference_upper.as_fraction() != B184_REFERENCE_UPPER:
            raise ValueError("B184 reference upper drifted")
        if self.reference_coarse_upper.as_fraction() != REFERENCE_COARSE_UPPER:
            raise ValueError("reference coarse upper drifted")
        if not B184_REFERENCE_UPPER < REFERENCE_COARSE_UPPER:
            raise ValueError("B184 reference upper no longer closes below 1003/250")
        if self.machin_pi_lower.as_fraction() != pi_lower:
            raise ValueError("Machin pi lower endpoint drifted")
        if self.machin_pi_upper.as_fraction() != pi_upper:
            raise ValueError("Machin pi upper endpoint drifted")
        if self.pi_coarse_lower.as_fraction() != PI_COARSE_LOWER:
            raise ValueError("pi coarse lower drifted")
        if not pi_lower > PI_COARSE_LOWER:
            raise ValueError("Machin pi lower endpoint no longer exceeds 157/50")
        exact_a_upper = Fraction(27) * REFERENCE_COARSE_UPPER**2 / (16 * PI_COARSE_LOWER**4)
        if self.gamma_rho_squared_half_upper.as_fraction() != exact_a_upper:
            raise ValueError("near-saturation fuel upper drifted")
        if self.fuel_cap.as_fraction() != FUEL_CAP or not exact_a_upper < FUEL_CAP:
            raise ValueError("near-saturation fuel cap failed")
        exp_fuel_cap = exp_upper_geometric(FUEL_CAP)
        if self.exp_fuel_cap_upper.as_fraction() != exp_fuel_cap:
            raise ValueError("fuel-cap exponential bound drifted")
        if not exp_fuel_cap < Fraction(4, 3):
            raise ValueError("fuel-cap exponential comparison failed")
        exp_sigma_threshold = exp_upper_geometric(PORTAL_SIGMA_UPPER)
        if self.exp_sigma_threshold_upper.as_fraction() != exp_sigma_threshold:
            raise ValueError("sigma-threshold exponential bound drifted")
        if self.exp_sigma_auxiliary_upper.as_fraction() != Fraction(80, 57):
            raise ValueError("theta auxiliary exponential bound drifted")
        if not exp_sigma_threshold < Fraction(80, 57):
            raise ValueError("theta exponential comparison failed")
        theta_rational = Fraction(64, 67)
        if self.theta_rational_lower.as_fraction() != theta_rational:
            raise ValueError("theta rational lower drifted")
        if self.theta_portal_lower.as_fraction() != PORTAL_THETA_LOWER:
            raise ValueError("theta portal threshold drifted")
        if not theta_rational > PORTAL_THETA_LOWER:
            raise ValueError("theta portal comparison failed")
        return self


class PortalConclusion(_B187Model):
    contact_identity: Literal["F/C0=theta*exp(sigma)-(1+sigma)"]
    first_zero: Literal["if_F(t0)<0_then_tau=min{t_in_[t0,T]:F(t)=0}_exists_and_tau>t0"]
    terminal_zero_excluded: Literal["tau=T_would_force_log(1+z_star)<=9/32_but_z_star>32_so_tau<T"]
    launch_portal: Literal["if_F(t0)=0_then_sigma(t0)=0_and_theta(t0)=1"]
    strict_portal: Literal["if_F(t0)<0_then_t0<tau<T_and_0<sigma(tau)<1/3_and_theta(tau)>19/20"]
    unified_portal: Literal[
        "there_exists_tau_in_[t0,T)_with_F(tau)=0_and_0<=sigma(tau)<1/3_and_theta(tau)>19/20"
    ]
    target_is_not_used_as_a_global_first_contact: Literal[True]


class TruthBoundary(_B187Model):
    exact_final_arc_lemma_certified: Literal[True]
    exact_b184_reference_bound_inherited_after_verification: Literal[True]
    necessary_near_saturation_portal_certified: Literal[True]
    b182_preimage_exists: Literal[False]
    b182_preimage_excluded: Literal[False]
    portal_trajectory_constructed: Literal[False]
    dynamics_constructed: Literal[False]
    global_continuation_certified: Literal[False]
    regularity_or_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_B182_NEAR_SATURATION_FINAL_ARC_PORTAL_NECESSITY_ONLY"]


class MathematicalPayload(_B187Model):
    source: SourceLedger
    normalization: NormalizationLedger
    hypotheses: HypothesisLedger
    final_arc_lemma: FinalArcLemmaLedger
    exact_bounds: ExactPortalBounds
    portal: PortalConclusion
    truth: TruthBoundary


class B187NearSaturationPortalCertificate(MathematicalPayload):
    schema_version: Literal["b187-b182-near-saturation-portal-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B187 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B187Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B187EvidenceSummary(_B187Model):
    schema_version: Literal["b187-b182-near-saturation-portal-summary-v1"]
    scope: Literal["b182_near_saturation_final_arc_portal_necessity_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal["necessary_portal_has_0<=sigma<1/3_and_theta>19/20"]
    next_gate: Literal["construct_or_exclude_the_near_saturation_portal"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B187 summary artifact roles or paths drifted")
        return self


class B187DependencyPaths(_B187Model):
    root: Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exp_upper_geometric(value: ExactScalar) -> ExactScalar:
    if not 0 <= value < 3:
        raise ValueError("the geometric exponential bound requires 0<=x<3")
    return 1 + value + (value**2 / 2) / (1 - value / 3)


def mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _verified_b184_certificate(root: Path) -> b184.B184B182FirstContactFuelObstructionCertificate:
    summary_path = root / B184_SUMMARY_PATH
    summary = b184.verify_b184_summary(b184.B184DependencyPaths(root=root), summary_path)
    certificate_path = root / next(
        artifact.path for artifact in summary.artifacts if artifact.role == "certificate"
    )
    certificate = b184.B184B182FirstContactFuelObstructionCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    if certificate.mathematical_sha256 != B184_MATHEMATICAL_SHA256:
        raise ValueError("B187 inherited B184 mathematical digest mismatch")
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B187 inherited B184 summary digest mismatch")
    return certificate


def _source_ledger(root: Path, root_interval: RootInterval) -> SourceLedger:
    dependencies = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256(root / path))
        for role, path, _ in EXPECTED_DEPENDENCIES
    )
    return SourceLedger(
        sealed_b184_commit=SEALED_B184_COMMIT,
        sealed_b184_tag=SEALED_B184_TAG,
        b184_mathematical_sha256=B184_MATHEMATICAL_SHA256,
        inherited_root_interval=root_interval,
        b184_summary_verified=True,
        b184_certificate_parsed=True,
        dependencies=(dependencies[0], dependencies[1], dependencies[2], dependencies[3]),
    )


def _normalization() -> NormalizationLedger:
    return NormalizationLedger(
        torus="T3=(R/(2*pi*Z))^3",
        kinetic_energy="H=(1/2)*sum_k_abs(u_k)^2",
        enstrophy="E=(1/2)*sum_k_abs(k)^2*abs(u_k)^2",
        energy_identity="H_prime=-2*nu*E",
        poincare="H<=E_for_mean_zero_fields",
        gamma="gamma=27/(8*pi^4)",
        theta="theta=nu^3*E_prime/(gamma*E^3)",
        logarithmic_enstrophy="sigma=log(E/E0)",
        normalized_cubic_term="Acal=L*nu*E_prime/E^2",
        reference_coefficient="C0=gamma*L*E0/nu^2>0",
        canonical_gap="F=Acal-C0*(1+sigma)",
        gap_identity="F/C0=theta*exp(sigma)-(1+sigma)",
    )


def _hypotheses() -> HypothesisLedger:
    return HypothesisLedger(
        equation="smooth_mean_zero_unforced_periodic_3D_NSE_on_[0,T]",
        launch="E(0)=E0=E_ref>0",
        target="E(T)=E0*exp(z_star)_with_z_star>32_and_F(T)=0",
        logarithmic_enstrophy="sigma(t)=log(E(t)/E0)",
        last_return="t0=max{t_in_[0,T]:E(t)=E0}",
        last_return_consequences=("t0<T_and_sigma(t)>0_for_t_in_(t0,T]_and_F(t0)<=0"),
        last_return_gap_reason=("sigma(t0)=0_and_global_cubic_barrier_theta(t0)<=1_imply_F(t0)<=0"),
    )


def _final_arc_lemma() -> FinalArcLemmaLedger:
    return FinalArcLemmaLedger(
        hypotheses=("E(t0)=E0_and_sigma>=0_and_F<=0_on_[t0,t1]_with_smooth_unforced_periodic_NSE"),
        fuel="kappa=gamma*E0*(H(t0)-H(t))/(2*nu^4)",
        height="Y=log(1+sigma)",
        normalized_speed="b=nu^3*E_prime/(gamma*E0*E^2*(1+sigma))",
        exact_speed_law="dY/dkappa=b_without_dividing_by_E_prime",
        local_speed_limit="F<=0_and_sigma>=0_imply_b<=1_on_the_final_arc",
        conclusion="log(1+sigma(t1))<=gamma*E0*(H(t0)-H(t1))/(2*nu^4)",
        coarse_conclusion=("log(1+sigma(t1))<=gamma*(E0/nu^2)^2/2_using_H(t0)<=H(0)<=E0"),
        requires_global_first_contact=False,
        permits_negative_enstrophy_production=True,
    )


def _exact_bounds(reference_upper: ExactScalar) -> ExactPortalBounds:
    pi_lower, pi_upper = machin_pi_bounds()
    exact_a_upper = Fraction(27) * REFERENCE_COARSE_UPPER**2 / (16 * PI_COARSE_LOWER**4)
    return ExactPortalBounds(
        b184_reference_upper=ExactRational.from_fraction(reference_upper),
        reference_coarse_upper=ExactRational.from_fraction(REFERENCE_COARSE_UPPER),
        machin_pi_lower=ExactRational.from_fraction(pi_lower),
        machin_pi_upper=ExactRational.from_fraction(pi_upper),
        pi_coarse_lower=ExactRational.from_fraction(PI_COARSE_LOWER),
        gamma_rho_squared_half_upper=ExactRational.from_fraction(exact_a_upper),
        fuel_cap=ExactRational.from_fraction(FUEL_CAP),
        exp_fuel_cap_upper=ExactRational.from_fraction(exp_upper_geometric(FUEL_CAP)),
        exp_sigma_threshold_upper=ExactRational.from_fraction(
            exp_upper_geometric(PORTAL_SIGMA_UPPER)
        ),
        exp_sigma_auxiliary_upper=ExactRational.from_fraction(Fraction(80, 57)),
        theta_rational_lower=ExactRational.from_fraction(Fraction(64, 67)),
        theta_portal_lower=ExactRational.from_fraction(PORTAL_THETA_LOWER),
        factorial_tail_bound="n!>=2*3^(n-2)_for_every_integer_n>=2",
        exponential_bound="exp(x)<=1+x+(x^2/2)/(1-x/3)_for_0<=x<3",
        reference_comparison="E_ref/nu^2<U<1003/250",
        pi_comparison="machin_pi_lower>157/50",
        fuel_comparison=("gamma*(E_ref/nu^2)^2/2<679056075/2430292804<9/32"),
        sigma_comparison="exp(9/32)<=2459/1856<4/3_implies_sigma_portal<1/3",
        theta_comparison=("exp(1/3)<=67/48<80/57_implies_theta_portal>64/67>19/20"),
    )


def _portal() -> PortalConclusion:
    return PortalConclusion(
        contact_identity="F/C0=theta*exp(sigma)-(1+sigma)",
        first_zero="if_F(t0)<0_then_tau=min{t_in_[t0,T]:F(t)=0}_exists_and_tau>t0",
        terminal_zero_excluded=("tau=T_would_force_log(1+z_star)<=9/32_but_z_star>32_so_tau<T"),
        launch_portal="if_F(t0)=0_then_sigma(t0)=0_and_theta(t0)=1",
        strict_portal=("if_F(t0)<0_then_t0<tau<T_and_0<sigma(tau)<1/3_and_theta(tau)>19/20"),
        unified_portal=(
            "there_exists_tau_in_[t0,T)_with_F(tau)=0_and_0<=sigma(tau)<1/3_and_theta(tau)>19/20"
        ),
        target_is_not_used_as_a_global_first_contact=True,
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_final_arc_lemma_certified=True,
        exact_b184_reference_bound_inherited_after_verification=True,
        necessary_near_saturation_portal_certified=True,
        b182_preimage_exists=False,
        b182_preimage_excluded=False,
        portal_trajectory_constructed=False,
        dynamics_constructed=False,
        global_continuation_certified=False,
        regularity_or_blowup_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_B182_NEAR_SATURATION_FINAL_ARC_PORTAL_NECESSITY_ONLY",
    )


def build_b187_b182_near_saturation_portal(
    paths: B187DependencyPaths,
) -> B187NearSaturationPortalCertificate:
    b184_certificate = _verified_b184_certificate(paths.root)
    reference_upper = (
        b184_certificate.b182_bound.reference_enstrophy_over_nu_squared_upper.as_fraction()
    )
    payload = MathematicalPayload(
        source=_source_ledger(paths.root, b184_certificate.source.b183_root_interval),
        normalization=_normalization(),
        hypotheses=_hypotheses(),
        final_arc_lemma=_final_arc_lemma(),
        exact_bounds=_exact_bounds(reference_upper),
        portal=_portal(),
        truth=_truth(),
    )
    return B187NearSaturationPortalCertificate(
        schema_version="b187-b182-near-saturation-portal-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b187_summary(
    root: Path,
    evidence_paths: tuple[Path, Path, Path, Path, Path, Path],
) -> B187EvidenceSummary:
    certificate_path = evidence_paths[-2]
    certificate = B187NearSaturationPortalCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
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
    return B187EvidenceSummary(
        schema_version="b187-b182-near-saturation-portal-summary-v1",
        scope="b182_near_saturation_final_arc_portal_necessity_only",
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
        mathematical_sha256=certificate.mathematical_sha256,
        conclusion="necessary_portal_has_0<=sigma<1/3_and_theta>19/20",
        next_gate="construct_or_exclude_the_near_saturation_portal",
        truth_boundary=certificate.truth,
    )


def verify_b187_summary(
    paths: B187DependencyPaths,
    summary_path: Path,
) -> B187EvidenceSummary:
    summary = B187EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B187 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B187 summary artifact digest mismatch: {artifact.role}")
    certificate = B187NearSaturationPortalCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    for dependency in certificate.source.dependencies:
        dependency_path = paths.root / dependency.path
        if not dependency_path.is_file():
            raise ValueError(f"B187 dependency missing: {dependency.role}")
        if sha256(dependency_path) != dependency.sha256:
            raise ValueError(f"B187 dependency digest mismatch: {dependency.role}")
    b184_summary = b184.verify_b184_summary(
        b184.B184DependencyPaths(root=paths.root), paths.root / B184_SUMMARY_PATH
    )
    b184_certificate = b184.B184B182FirstContactFuelObstructionCertificate.model_validate_json(
        (paths.root / B184_CERTIFICATE_PATH).read_text(), strict=True
    )
    if b184_summary.mathematical_sha256 != b184_certificate.mathematical_sha256:
        raise ValueError("B187 verified B184 summary/certificate digest mismatch")
    inherited_upper = (
        b184_certificate.b182_bound.reference_enstrophy_over_nu_squared_upper.as_fraction()
    )
    if inherited_upper != certificate.exact_bounds.b184_reference_upper.as_fraction():
        raise ValueError("B187 verified B184 reference upper mismatch")
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B187 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B187 summary truth boundary mismatch")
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
        certificate = build_b187_b182_near_saturation_portal(
            B187DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b187_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b187_b182_near_saturation_portal.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b187_summary(B187DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
