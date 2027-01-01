from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b182_near_saturation_portal as b187

type ExactScalar = Fraction
type DependencyRole = Literal[
    "b187_source",
    "b187_proof",
    "b187_certificate",
    "b187_summary",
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

SEALED_B187_COMMIT: Literal["9d816efabed07f345d2073cc1f898984cfda44ed"] = (
    "9d816efabed07f345d2073cc1f898984cfda44ed"
)
SEALED_B187_TAG: Literal["breakthrough-187-b182-near-saturation-portal"] = (
    "breakthrough-187-b182-near-saturation-portal"
)
B187_MATHEMATICAL_SHA256: Literal[
    "c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed"
] = "c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed"
B187_SUMMARY_PATH = "research/runs/b187-b182-near-saturation-portal/b187-summary.json"
B187_CERTIFICATE_PATH = "research/runs/b187-b182-near-saturation-portal/b187-certificate.json"

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b187_source",
        "src/ns_persistence/certification/b182_near_saturation_portal.py",
        "2d20cfcf8268293bf9880ff026e00fb0a3ce7602cdac709dab7f015fbdbbb651",
    ),
    (
        "b187_proof",
        "proofs/b187-b182-near-saturation-final-arc-portal.md",
        "2acbf30521fcac08bd4afa0ffb26cc7e0cb600ca2d910957e46648bb6826a8a5",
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
    ("python_source", "src/ns_persistence/certification/centered_product_envelope.py"),
    ("proof", "proofs/b190-centered-product-envelope-small-data.md"),
    ("research_record", "research/b190-centered-product-envelope-small-data.md"),
    (
        "evidence_readme",
        "research/runs/b190-centered-product-envelope/README.md",
    ),
    (
        "certificate",
        "research/runs/b190-centered-product-envelope/b190-certificate.json",
    ),
    ("test", "tests/test_b190_centered_product_envelope.py"),
)

CRITICAL_Y = Fraction(2, 3)
CRITICAL_DELTA = Fraction(1024, 2187)
NO_GROWTH_PRODUCT_COEFFICIENT = Fraction(27, 64)
MONOTONE_PRODUCT_COEFFICIENT = Fraction(1)
MONOTONE_ENVELOPE = Fraction(16, 27)
B187_REFERENCE_COARSE_UPPER = Fraction(1003, 250)
B187_EXPONENTIAL_UPPER = Fraction(67, 48)
B187_PORTAL_RHO_UPPER = B187_REFERENCE_COARSE_UPPER * B187_EXPONENTIAL_UPPER
PI_COARSE_LOWER = Fraction(157, 50)
B187_PORTAL_RHO_SQUARED = B187_PORTAL_RHO_UPPER**2
NO_GROWTH_PRODUCT_LOWER = Fraction(27, 64) * PI_COARSE_LOWER**4
B187_PORTAL_PRODUCT_MARGIN = NO_GROWTH_PRODUCT_LOWER - B187_PORTAL_RHO_SQUARED


class _B190Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B190Model):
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


class DependencyArtifact(_B190Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class PrimarySourceLedger(_B190Model):
    authors: Literal["Lu_Lu_and_Charles_R_Doering"]
    title: Literal[
        "Limits_on_enstrophy_growth_for_solutions_of_the_three_dimensional_Navier_Stokes_equations"
    ]
    journal: Literal["Indiana_University_Mathematics_Journal_57_6_2008_2693_2728"]
    doi: Literal["10.1512/iumj.2008.57.3716"]
    appendix_locations: Literal["A.7_vector_Agmon_constant_and_A.14_constant_bearing_cubic_route"]
    imported_inequality: Literal[
        "norm_u_infinity<=(sqrt(2)/pi)*norm_grad_u_2^(1/2)*norm_Delta_u_2^(1/2)"
    ]
    unit_to_2pi_transfer: Literal["scale_invariant_under_exact_periodic_box_rescaling"]
    primary_source_bytes_packaged: Literal[False]
    primary_source_hash_claimed: Literal[False]
    b189_dependency_used: Literal[False]


class SourceLedger(_B190Model):
    sealed_b187_commit: Literal["9d816efabed07f345d2073cc1f898984cfda44ed"]
    sealed_b187_tag: Literal["breakthrough-187-b182-near-saturation-portal"]
    b187_mathematical_sha256: Literal[
        "c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed"
    ]
    b187_summary_verified: Literal[True]
    b187_certificate_parsed: Literal[True]
    dependencies: tuple[
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
    ]
    primary_source: PrimarySourceLedger

    @model_validator(mode="after")
    def exact_dependency_closure(self) -> Self:
        expected = tuple(
            DependencyArtifact(role=role, path=path, sha256=digest)
            for role, path, digest in EXPECTED_DEPENDENCIES
        )
        if self.dependencies != expected:
            raise ValueError("B190 dependency closure drifted")
        return self


class NormalizationLedger(_B190Model):
    equation: Literal["smooth_mean_zero_unforced_periodic_3D_NSE_on_T3_side_2pi"]
    kinetic_energy: Literal["H=(1/2)*norm_u_2^2"]
    enstrophy: Literal["E=(1/2)*norm_curl_u_2^2=(1/2)*norm_grad_u_2^2"]
    dissipation: Literal["D=norm_Delta_u_2^2"]
    stretching: Literal["S=integral_(u_dot_grad_u)_dot_Delta_u"]
    balances: Literal["H_prime=-2*nu*E_and_E_prime=S-nu*D"]
    gamma: Literal["gamma=27/(8*pi^4)"]
    theta: Literal["theta=nu^3*E_prime/(gamma*E^3)"]
    state_variables: Literal["rho=E/nu^2_alpha=E/H_x=D/(2E)_p=E*H/nu^4=rho^2/alpha"]
    spectral_constraints: Literal["1<=alpha<=x_for_nonzero_mean_zero_divergence_free_u"]


class CenteredAgmonLedger(_B190Model):
    nonlinear_field: Literal["N=P(u_cross_curl_u)=-P((u_dot_grad)u)"]
    energy_cancellation: Literal["inner_product(u,N)=0"]
    centering: Literal["A=(-Delta-E/H)u_and_S=inner_product(A,N)"]
    centered_norm: Literal["norm_A_2^2=D-2E^2/H=D*(1-alpha/x)"]
    vector_constant_transfer: Literal[
        "at_each_x_choose_constant_unit_e_parallel_to_u(x)_and_apply_scalar_Agmon_to_e_dot_u"
    ]
    nonlinear_norm: Literal["norm_N_2<=norm_(u_dot_grad_u)_2<=norm_u_infinity*norm_grad_u_2"]
    centered_stretching_bound: Literal["abs(S)<=(2^(5/4)/pi)*E^(3/4)*D^(3/4)*sqrt(1-alpha/x)"]
    normalized_stretching: Literal["Lambda=abs(S)/((2^(5/4)/pi)*E^(3/4)*D^(3/4))"]
    exact_deficit: Literal["Lambda^2<=1-alpha/x"]
    no_component_dimension_loss: Literal[True]


class ProductEnvelopeLedger(_B190Model):
    scaling: Literal["X=81*rho^2/(16*pi^4)_delta=alpha/X=16*pi^4/(81*p)_q=x/X"]
    admissible_domain: Literal["q>=delta>0"]
    statewise_bound: Literal["theta<=Phi_delta(q)=4*q^(1/4)*sqrt(q-delta)-3*q"]
    stationary_parameter: Literal["y=1-delta/q_in_(0,1)"]
    stationary_equation: Literal["delta=((y+2)^4*(1-y))/(81*y^2)"]
    uniqueness_derivative: Literal["d_log_delta/dy=-(3*y^2-4*y+4)/(y*(y+2)*(1-y))<0"]
    maximizing_q: Literal["q_star=(y+2)^4/(81*y^2)"]
    exact_envelope: Literal["M(p)=(y+2)^3*(3*y-2)/(27*y^2)"]
    exact_product_parameter: Literal["p=16*pi^4*y^2/((y+2)^4*(1-y))"]
    optimized_inequality: Literal["theta<=M(p)"]
    envelope_is_bound_not_attainability_claim: Literal[True]


class ThresholdLedger(_B190Model):
    critical_y: ExactRational
    critical_delta: ExactRational
    no_growth_product_coefficient: ExactRational
    monotone_product_coefficient: ExactRational
    monotone_envelope: ExactRational
    no_growth_equivalence: Literal["M(p)<=0_iff_p<=27*pi^4/64"]
    contact_free_rho: Literal[
        "rho<=3*sqrt(3)*pi^2/8_implies_theta<=0_and_excludes_every_sigma>=0_canonical_contact"
    ]
    kinetic_clock: Literal["tau=-(1/2)*log(H/H0)_with_tau_prime=nu*alpha"]
    product_dynamics: Literal["dp/dtau=p*(gamma*p*theta-2)"]
    envelope_dynamics: Literal["dp/dtau<=p*B(p)_with_B(p)=gamma*p*M(p)-2"]
    exact_coupling: Literal["gamma*p*M(p)=2*(3*y-2)/((y+2)*(1-y))"]
    coupling_sign: Literal["sign(B)=sign(y^2+4*y-4)"]
    monotone_root: Literal["y0=2*(sqrt(2)-1)_solves_y0^2+4*y0-4=0"]
    monotone_threshold: Literal["p(y0)=pi^4_and_M(pi^4)=16/27"]
    zero_solution_dispatch: Literal[
        "E(0)=0_or_H(0)=0_implies_u(0)=0_by_mean_zero_Poincare_and_the_solution_is_identically_zero"
    ]
    forward_invariance: Literal[
        "p<=pi^4_is_forward_invariant_because_dp/dtau<=p*B(p)<=0_at_every_boundary_approach"
    ]
    strict_small_data: Literal["E(0)*H(0)<pi^4*nu^4_implies_p_reaches_27*pi^4/64_in_finite_tau"]
    continuation: Literal[
        "either_finite_tau_entry_is_reached_or_the_solution_is_already_global_or_a_finite_maximal_time_ends_earlier_with_H_away_from_zero_and_E=nu^4*p/H_bounded_a_contradiction"
    ]
    equality_endpoint_covered: Literal[False]

    @model_validator(mode="after")
    def exact_thresholds(self) -> Self:
        expected = (
            CRITICAL_Y,
            CRITICAL_DELTA,
            NO_GROWTH_PRODUCT_COEFFICIENT,
            MONOTONE_PRODUCT_COEFFICIENT,
            MONOTONE_ENVELOPE,
        )
        observed = (
            self.critical_y.as_fraction(),
            self.critical_delta.as_fraction(),
            self.no_growth_product_coefficient.as_fraction(),
            self.monotone_product_coefficient.as_fraction(),
            self.monotone_envelope.as_fraction(),
        )
        if observed != expected:
            raise ValueError("B190 exact threshold ledger drifted")
        if delta_from_y(CRITICAL_Y) != CRITICAL_DELTA:
            raise ValueError("B190 critical delta identity failed")
        if envelope_from_y(CRITICAL_Y) != 0:
            raise ValueError("B190 no-growth envelope identity failed")
        if product_coefficient_from_y(CRITICAL_Y) != NO_GROWTH_PRODUCT_COEFFICIENT:
            raise ValueError("B190 no-growth product identity failed")
        return self


class B187PortalCorollary(_B190Model):
    inherited_portal: Literal[
        "F=0_with_0<=sigma<1/3_and_theta>19/20_for_any_assumed_smooth_B182_preimage"
    ]
    reference_coarse_upper: ExactRational
    exponential_upper: ExactRational
    portal_rho_upper: ExactRational
    pi_coarse_lower: ExactRational
    portal_rho_squared: ExactRational
    no_growth_product_lower: ExactRational
    strict_margin: ExactRational
    exact_comparison: Literal["rho_portal^2<27*(157/50)^4/64<27*pi^4/64_and_p=rho^2/alpha<=rho^2"]
    conclusion: Literal[
        "B187_required_theta>19/20_contradicts_B190_theta<=0_so_the_assumed_smooth_B182_preimage_is_excluded"
    ]

    @model_validator(mode="after")
    def exact_portal_comparison(self) -> Self:
        observed = (
            self.reference_coarse_upper.as_fraction(),
            self.exponential_upper.as_fraction(),
            self.portal_rho_upper.as_fraction(),
            self.pi_coarse_lower.as_fraction(),
            self.portal_rho_squared.as_fraction(),
            self.no_growth_product_lower.as_fraction(),
            self.strict_margin.as_fraction(),
        )
        expected = (
            B187_REFERENCE_COARSE_UPPER,
            B187_EXPONENTIAL_UPPER,
            B187_PORTAL_RHO_UPPER,
            PI_COARSE_LOWER,
            B187_PORTAL_RHO_SQUARED,
            NO_GROWTH_PRODUCT_LOWER,
            B187_PORTAL_PRODUCT_MARGIN,
        )
        if observed != expected:
            raise ValueError("B190 B187 portal comparison drifted")
        if B187_PORTAL_PRODUCT_MARGIN <= 0:
            raise ValueError("B190 B187 portal comparison is not strict")
        return self


class HighProductBoundary(_B190Model):
    concentration_limit: Literal["p_to_infinity_implies_delta_to_0_y_to_1_q_star_to_1_M(p)_to_1"]
    fixed_alpha_scale: Literal[
        "fixed_alpha_and_rho_to_infinity_imply_X_to_infinity_x_star=X*q_star_to_infinity"
    ]
    centered_loss_limit: Literal["sqrt(1-alpha/x_star)_to_1"]
    comparison_growth: Literal[
        "B(p)=gamma*p*M(p)-2_is_positive_for_p>pi^4_and_asymptotic_to_gamma*p-2"
    ]
    scalar_method_no_go: Literal[
        "the_optimized_centered_envelope_and_direct_p_comparison_have_no_uniform_all_data_deficit_or_decreasing_all_data_barrier"
    ]
    saturating_nse_fields_constructed: Literal[False]
    nse_blowup_constructed: Literal[False]


class TruthBoundary(_B190Model):
    exact_centered_statewise_envelope_certified: Literal[True]
    exact_positive_contact_threshold_certified: Literal[True]
    strict_small_data_continuation_certified: Literal[True]
    b187_portal_excluded_as_corollary: Literal[True]
    assumed_smooth_b182_preimage_excluded: Literal[True]
    equality_endpoint_certified: Literal[False]
    all_canonical_contacts_excluded: Literal[False]
    all_data_continuation_certified: Literal[False]
    cubic_saturation_by_nse_fields_certified: Literal[False]
    unrestricted_regularity_or_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_CENTERED_PRODUCT_ENVELOPE_AND_STRICT_SMALL_DATA_CONTINUATION_ONLY"]


class MathematicalPayload(_B190Model):
    source: SourceLedger
    normalization: NormalizationLedger
    centered_agmon: CenteredAgmonLedger
    envelope: ProductEnvelopeLedger
    thresholds: ThresholdLedger
    b187_corollary: B187PortalCorollary
    high_product_boundary: HighProductBoundary
    truth: TruthBoundary


class B190CenteredProductEnvelopeCertificate(MathematicalPayload):
    schema_version: Literal["b190-centered-product-envelope-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B190 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B190Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B190EvidenceSummary(_B190Model):
    schema_version: Literal["b190-centered-product-envelope-summary-v1"]
    scope: Literal["centered_product_envelope_and_strict_small_data_continuation_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal["EH<pi^4*nu^4_is_a_strict_global_continuation_region"]
    next_gate: Literal["find_new_information_beyond_the_high_product_concentration_boundary"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B190 summary artifact roles or paths drifted")
        return self


class B190DependencyPaths(_B190Model):
    root: Path


def delta_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return (value + 2) ** 4 * (1 - value) / (81 * value**2)


def envelope_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return (value + 2) ** 3 * (3 * value - 2) / (27 * value**2)


def product_coefficient_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return 16 * value**2 / ((value + 2) ** 4 * (1 - value))


def coupling_from_y(value: ExactScalar) -> ExactScalar:
    if not 0 < value < 1:
        raise ValueError("the envelope parameter requires 0<y<1")
    return 2 * (3 * value - 2) / ((value + 2) * (1 - value))


def sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mathematical_digest(payload: MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _verified_b187(root: Path) -> b187.B187NearSaturationPortalCertificate:
    summary = b187.verify_b187_summary(
        b187.B187DependencyPaths(root=root), root / B187_SUMMARY_PATH
    )
    certificate = b187.B187NearSaturationPortalCertificate.model_validate_json(
        (root / B187_CERTIFICATE_PATH).read_text(), strict=True
    )
    if summary.mathematical_sha256 != B187_MATHEMATICAL_SHA256:
        raise ValueError("B190 inherited B187 summary mathematical digest mismatch")
    if certificate.mathematical_sha256 != B187_MATHEMATICAL_SHA256:
        raise ValueError("B190 inherited B187 certificate mathematical digest mismatch")
    if not certificate.truth.necessary_near_saturation_portal_certified:
        raise ValueError("B190 inherited B187 portal theorem is not certified")
    return certificate


def _primary_source() -> PrimarySourceLedger:
    return PrimarySourceLedger(
        authors="Lu_Lu_and_Charles_R_Doering",
        title=(
            "Limits_on_enstrophy_growth_for_solutions_of_the_three_dimensional_"
            "Navier_Stokes_equations"
        ),
        journal="Indiana_University_Mathematics_Journal_57_6_2008_2693_2728",
        doi="10.1512/iumj.2008.57.3716",
        appendix_locations="A.7_vector_Agmon_constant_and_A.14_constant_bearing_cubic_route",
        imported_inequality=(
            "norm_u_infinity<=(sqrt(2)/pi)*norm_grad_u_2^(1/2)*norm_Delta_u_2^(1/2)"
        ),
        unit_to_2pi_transfer="scale_invariant_under_exact_periodic_box_rescaling",
        primary_source_bytes_packaged=False,
        primary_source_hash_claimed=False,
        b189_dependency_used=False,
    )


def _source(root: Path) -> SourceLedger:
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
        dependencies=(dependencies[0], dependencies[1], dependencies[2], dependencies[3]),
        primary_source=_primary_source(),
    )


def _normalization() -> NormalizationLedger:
    return NormalizationLedger(
        equation="smooth_mean_zero_unforced_periodic_3D_NSE_on_T3_side_2pi",
        kinetic_energy="H=(1/2)*norm_u_2^2",
        enstrophy="E=(1/2)*norm_curl_u_2^2=(1/2)*norm_grad_u_2^2",
        dissipation="D=norm_Delta_u_2^2",
        stretching="S=integral_(u_dot_grad_u)_dot_Delta_u",
        balances="H_prime=-2*nu*E_and_E_prime=S-nu*D",
        gamma="gamma=27/(8*pi^4)",
        theta="theta=nu^3*E_prime/(gamma*E^3)",
        state_variables="rho=E/nu^2_alpha=E/H_x=D/(2E)_p=E*H/nu^4=rho^2/alpha",
        spectral_constraints="1<=alpha<=x_for_nonzero_mean_zero_divergence_free_u",
    )


def _centered_agmon() -> CenteredAgmonLedger:
    return CenteredAgmonLedger(
        nonlinear_field="N=P(u_cross_curl_u)=-P((u_dot_grad)u)",
        energy_cancellation="inner_product(u,N)=0",
        centering="A=(-Delta-E/H)u_and_S=inner_product(A,N)",
        centered_norm="norm_A_2^2=D-2E^2/H=D*(1-alpha/x)",
        vector_constant_transfer=(
            "at_each_x_choose_constant_unit_e_parallel_to_u(x)_and_apply_scalar_Agmon_to_e_dot_u"
        ),
        nonlinear_norm="norm_N_2<=norm_(u_dot_grad_u)_2<=norm_u_infinity*norm_grad_u_2",
        centered_stretching_bound=("abs(S)<=(2^(5/4)/pi)*E^(3/4)*D^(3/4)*sqrt(1-alpha/x)"),
        normalized_stretching=("Lambda=abs(S)/((2^(5/4)/pi)*E^(3/4)*D^(3/4))"),
        exact_deficit="Lambda^2<=1-alpha/x",
        no_component_dimension_loss=True,
    )


def _envelope() -> ProductEnvelopeLedger:
    return ProductEnvelopeLedger(
        scaling="X=81*rho^2/(16*pi^4)_delta=alpha/X=16*pi^4/(81*p)_q=x/X",
        admissible_domain="q>=delta>0",
        statewise_bound="theta<=Phi_delta(q)=4*q^(1/4)*sqrt(q-delta)-3*q",
        stationary_parameter="y=1-delta/q_in_(0,1)",
        stationary_equation="delta=((y+2)^4*(1-y))/(81*y^2)",
        uniqueness_derivative=("d_log_delta/dy=-(3*y^2-4*y+4)/(y*(y+2)*(1-y))<0"),
        maximizing_q="q_star=(y+2)^4/(81*y^2)",
        exact_envelope="M(p)=(y+2)^3*(3*y-2)/(27*y^2)",
        exact_product_parameter="p=16*pi^4*y^2/((y+2)^4*(1-y))",
        optimized_inequality="theta<=M(p)",
        envelope_is_bound_not_attainability_claim=True,
    )


def _thresholds() -> ThresholdLedger:
    return ThresholdLedger(
        critical_y=ExactRational.from_fraction(CRITICAL_Y),
        critical_delta=ExactRational.from_fraction(CRITICAL_DELTA),
        no_growth_product_coefficient=ExactRational.from_fraction(NO_GROWTH_PRODUCT_COEFFICIENT),
        monotone_product_coefficient=ExactRational.from_fraction(MONOTONE_PRODUCT_COEFFICIENT),
        monotone_envelope=ExactRational.from_fraction(MONOTONE_ENVELOPE),
        no_growth_equivalence="M(p)<=0_iff_p<=27*pi^4/64",
        contact_free_rho=(
            "rho<=3*sqrt(3)*pi^2/8_implies_theta<=0_and_excludes_every_sigma>=0_canonical_contact"
        ),
        kinetic_clock="tau=-(1/2)*log(H/H0)_with_tau_prime=nu*alpha",
        product_dynamics="dp/dtau=p*(gamma*p*theta-2)",
        envelope_dynamics="dp/dtau<=p*B(p)_with_B(p)=gamma*p*M(p)-2",
        exact_coupling="gamma*p*M(p)=2*(3*y-2)/((y+2)*(1-y))",
        coupling_sign="sign(B)=sign(y^2+4*y-4)",
        monotone_root="y0=2*(sqrt(2)-1)_solves_y0^2+4*y0-4=0",
        monotone_threshold="p(y0)=pi^4_and_M(pi^4)=16/27",
        zero_solution_dispatch=(
            "E(0)=0_or_H(0)=0_implies_u(0)=0_by_mean_zero_Poincare_and_the_solution_is_"
            "identically_zero"
        ),
        forward_invariance=(
            "p<=pi^4_is_forward_invariant_because_dp/dtau<=p*B(p)<=0_at_every_boundary_approach"
        ),
        strict_small_data=("E(0)*H(0)<pi^4*nu^4_implies_p_reaches_27*pi^4/64_in_finite_tau"),
        continuation=(
            "either_finite_tau_entry_is_reached_or_the_solution_is_already_global_or_a_"
            "finite_maximal_time_ends_earlier_with_H_away_from_zero_and_E=nu^4*p/H_"
            "bounded_a_contradiction"
        ),
        equality_endpoint_covered=False,
    )


def _b187_corollary(
    certificate: b187.B187NearSaturationPortalCertificate,
) -> B187PortalCorollary:
    bounds = certificate.exact_bounds
    if bounds.reference_coarse_upper.as_fraction() != B187_REFERENCE_COARSE_UPPER:
        raise ValueError("B190 inherited B187 reference coarse upper drifted")
    if bounds.exp_sigma_threshold_upper.as_fraction() != B187_EXPONENTIAL_UPPER:
        raise ValueError("B190 inherited B187 exponential upper drifted")
    if bounds.pi_coarse_lower.as_fraction() != PI_COARSE_LOWER:
        raise ValueError("B190 inherited B187 pi coarse lower drifted")
    return B187PortalCorollary(
        inherited_portal=(
            "F=0_with_0<=sigma<1/3_and_theta>19/20_for_any_assumed_smooth_B182_preimage"
        ),
        reference_coarse_upper=ExactRational.from_fraction(B187_REFERENCE_COARSE_UPPER),
        exponential_upper=ExactRational.from_fraction(B187_EXPONENTIAL_UPPER),
        portal_rho_upper=ExactRational.from_fraction(B187_PORTAL_RHO_UPPER),
        pi_coarse_lower=ExactRational.from_fraction(PI_COARSE_LOWER),
        portal_rho_squared=ExactRational.from_fraction(B187_PORTAL_RHO_SQUARED),
        no_growth_product_lower=ExactRational.from_fraction(NO_GROWTH_PRODUCT_LOWER),
        strict_margin=ExactRational.from_fraction(B187_PORTAL_PRODUCT_MARGIN),
        exact_comparison=("rho_portal^2<27*(157/50)^4/64<27*pi^4/64_and_p=rho^2/alpha<=rho^2"),
        conclusion=(
            "B187_required_theta>19/20_contradicts_B190_theta<=0_so_the_assumed_smooth_"
            "B182_preimage_is_excluded"
        ),
    )


def _high_product_boundary() -> HighProductBoundary:
    return HighProductBoundary(
        concentration_limit="p_to_infinity_implies_delta_to_0_y_to_1_q_star_to_1_M(p)_to_1",
        fixed_alpha_scale=(
            "fixed_alpha_and_rho_to_infinity_imply_X_to_infinity_x_star=X*q_star_to_infinity"
        ),
        centered_loss_limit="sqrt(1-alpha/x_star)_to_1",
        comparison_growth=(
            "B(p)=gamma*p*M(p)-2_is_positive_for_p>pi^4_and_asymptotic_to_gamma*p-2"
        ),
        scalar_method_no_go=(
            "the_optimized_centered_envelope_and_direct_p_comparison_have_no_uniform_all_"
            "data_deficit_or_decreasing_all_data_barrier"
        ),
        saturating_nse_fields_constructed=False,
        nse_blowup_constructed=False,
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_centered_statewise_envelope_certified=True,
        exact_positive_contact_threshold_certified=True,
        strict_small_data_continuation_certified=True,
        b187_portal_excluded_as_corollary=True,
        assumed_smooth_b182_preimage_excluded=True,
        equality_endpoint_certified=False,
        all_canonical_contacts_excluded=False,
        all_data_continuation_certified=False,
        cubic_saturation_by_nse_fields_certified=False,
        unrestricted_regularity_or_blowup_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_CENTERED_PRODUCT_ENVELOPE_AND_STRICT_SMALL_DATA_CONTINUATION_ONLY",
    )


def build_b190_centered_product_envelope(
    paths: B190DependencyPaths,
) -> B190CenteredProductEnvelopeCertificate:
    b187_certificate = _verified_b187(paths.root)
    payload = MathematicalPayload(
        source=_source(paths.root),
        normalization=_normalization(),
        centered_agmon=_centered_agmon(),
        envelope=_envelope(),
        thresholds=_thresholds(),
        b187_corollary=_b187_corollary(b187_certificate),
        high_product_boundary=_high_product_boundary(),
        truth=_truth(),
    )
    return B190CenteredProductEnvelopeCertificate(
        schema_version="b190-centered-product-envelope-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> ArtifactPath:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b190_summary(
    root: Path,
    evidence_paths: tuple[Path, Path, Path, Path, Path, Path],
) -> B190EvidenceSummary:
    certificate = B190CenteredProductEnvelopeCertificate.model_validate_json(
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
    return B190EvidenceSummary(
        schema_version="b190-centered-product-envelope-summary-v1",
        scope="centered_product_envelope_and_strict_small_data_continuation_only",
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
        mathematical_sha256=certificate.mathematical_sha256,
        conclusion="EH<pi^4*nu^4_is_a_strict_global_continuation_region",
        next_gate="find_new_information_beyond_the_high_product_concentration_boundary",
        truth_boundary=certificate.truth,
    )


def verify_b190_summary(
    paths: B190DependencyPaths,
    summary_path: Path,
) -> B190EvidenceSummary:
    summary = B190EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B190 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B190 summary artifact digest mismatch: {artifact.role}")
    certificate = B190CenteredProductEnvelopeCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    for dependency in certificate.source.dependencies:
        dependency_path = paths.root / dependency.path
        if not dependency_path.is_file():
            raise ValueError(f"B190 dependency missing: {dependency.role}")
        if sha256(dependency_path) != dependency.sha256:
            raise ValueError(f"B190 dependency digest mismatch: {dependency.role}")
    b187_summary = b187.verify_b187_summary(
        b187.B187DependencyPaths(root=paths.root), paths.root / B187_SUMMARY_PATH
    )
    b187_certificate = b187.B187NearSaturationPortalCertificate.model_validate_json(
        (paths.root / B187_CERTIFICATE_PATH).read_text(), strict=True
    )
    if b187_summary.mathematical_sha256 != B187_MATHEMATICAL_SHA256:
        raise ValueError("B190 verified B187 summary mathematical digest mismatch")
    if b187_certificate.mathematical_sha256 != certificate.source.b187_mathematical_sha256:
        raise ValueError("B190 verified B187 certificate mathematical digest mismatch")
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B190 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B190 summary truth boundary mismatch")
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
        certificate = build_b190_centered_product_envelope(B190DependencyPaths(root=arguments.root))
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b190_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b190_centered_product_envelope.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b190_summary(B190DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
