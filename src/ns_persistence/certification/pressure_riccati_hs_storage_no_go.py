from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from math import lcm
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import pressure_riccati_depletion_no_go as instantaneous
from ns_persistence.certification import (
    pressure_riccati_localized_dangerous_storage_no_go as localized,
)

type ExactScalar = Fraction
type VectorField = instantaneous.VectorField
type EvidenceRole = Literal[
    "python_source",
    "localized_source_certificate",
    "localized_source_summary",
    "fourier_source_certificate",
    "fourier_source_summary",
    "proof",
    "research_record",
    "python_design",
    "python_findings",
    "evidence_readme",
    "certificate",
    "test",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
FrequencyBase = Annotated[int, Strict(), Field(gt=1)]
PositiveExactScalar = Annotated[Fraction, Field(gt=0)]
SobolevOrder = Annotated[Fraction, Strict()]
AlphaExponent = Annotated[Fraction, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

LOCALIZED_SOURCE_SHA256: Sha256Digest = (
    "76204b35f812762f9c566af28ace851de9115ce014e7ce75982346d626191a68"
)
FOURIER_SOURCE_SHA256: Sha256Digest = (
    "bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67"
)
LOCALIZED_SOURCE_SUMMARY_PATH = (
    "research/runs/pressure-riccati-localized-dangerous-storage-no-go/"
    "pressure-riccati-localized-dangerous-storage-no-go-summary.json"
)
LOCALIZED_SOURCE_CERTIFICATE_PATH = (
    "research/runs/pressure-riccati-localized-dangerous-storage-no-go/"
    "pressure-riccati-localized-dangerous-storage-no-go.json"
)
FOURIER_SOURCE_SUMMARY_PATH = (
    "research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go-summary.json"
)
FOURIER_SOURCE_CERTIFICATE_PATH = (
    "research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go.json"
)
SOURCE_DEPENDENCY_PATHS: tuple[str, ...] = tuple(
    dict.fromkeys(
        (
            LOCALIZED_SOURCE_SUMMARY_PATH,
            *(path for _, path in localized.EXPECTED_EVIDENCE_ARTIFACTS),
            *localized.SOURCE_DEPENDENCY_PATHS,
            FOURIER_SOURCE_SUMMARY_PATH,
            *(path for _, path in instantaneous.EXPECTED_EVIDENCE_ARTIFACTS),
        )
    )
)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "witness",
    "compactification",
    "uniform_interval",
    "scaling",
    "storage",
    "no_go",
    "truth_boundary",
)
CERTIFICATE_PATH = (
    "research/runs/pressure-riccati-hs-storage-no-go/pressure-riccati-hs-storage-no-go.json"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/pressure_riccati_hs_storage_no_go.py",
    ),
    ("localized_source_certificate", LOCALIZED_SOURCE_CERTIFICATE_PATH),
    ("localized_source_summary", LOCALIZED_SOURCE_SUMMARY_PATH),
    ("fourier_source_certificate", FOURIER_SOURCE_CERTIFICATE_PATH),
    ("fourier_source_summary", FOURIER_SOURCE_SUMMARY_PATH),
    ("proof", "proofs/pressure-riccati-hs-storage-no-go.md"),
    ("research_record", "research/pressure-riccati-hs-storage-no-go.md"),
    ("python_design", "research/pressure-riccati-hs-storage-no-go-python-design.md"),
    ("python_findings", "research/pressure-riccati-hs-storage-no-go-python-findings.md"),
    ("evidence_readme", "research/runs/pressure-riccati-hs-storage-no-go/README.md"),
    ("certificate", CERTIFICATE_PATH),
    ("test", "tests/test_pressure_riccati_hs_storage_no_go.py"),
)


class _HsStorageModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_HsStorageModel):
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
        if not isinstance(value, Fraction):
            raise ValueError("exact rational source must be a Fraction")
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


@cache
def _authenticated_localized_source() -> (
    localized.PressureRiccatiLocalizedDangerousStorageNoGoCertificate
):
    return localized.build_pressure_riccati_localized_dangerous_storage_no_go()


@cache
def _authenticated_fourier_source() -> instantaneous.PressureRiccatiDepletionNoGoCertificate:
    return instantaneous.build_pressure_riccati_depletion_no_go()


class SourceAuthentication(_HsStorageModel):
    localized_source_schema: Literal["pressure-riccati-localized-dangerous-storage-no-go-v1"]
    localized_source_mathematical_sha256: Sha256Digest
    localized_source_summary_required: Literal[True]
    localized_source_transitive_closure_required: Literal[True]
    fourier_source_schema: Literal["pressure-riccati-depletion-no-go-v1"]
    fourier_source_mathematical_sha256: Sha256Digest
    fourier_source_summary_required: Literal[True]
    fourier_source_transitive_closure_required: Literal[True]

    @model_validator(mode="after")
    def authenticated_sources(self) -> Self:
        localized_source = _authenticated_localized_source()
        fourier_source = _authenticated_fourier_source()
        if (
            self.localized_source_mathematical_sha256 != LOCALIZED_SOURCE_SHA256
            or localized_source.mathematical_sha256 != self.localized_source_mathematical_sha256
        ):
            raise ValueError("localized dangerous-storage source changed")
        if (
            self.fourier_source_mathematical_sha256 != FOURIER_SOURCE_SHA256
            or fourier_source.mathematical_sha256 != self.fourier_source_mathematical_sha256
        ):
            raise ValueError("pressure Riccati Fourier source changed")
        if not (
            localized_source.truth_boundary.true_three_dimensional_periodic_trajectory
            and localized_source.truth_boundary.periodic_pressure_source_zero_mode_replayed
            and fourier_source.source.smooth_trigonometric_polynomial
            and fourier_source.source.divergence_free
        ):
            raise ValueError("authenticated source truth boundary changed")
        return self


class TwoScaleWitnessCertificate(_HsStorageModel):
    definition: Literal["w(x)=v(x)-(1/6)*v(3*x)"]
    dimensional_observable_normalization: Literal["per_torus_volume"]
    scale_factor: Literal[3]
    scale_multiplier: ExactRational
    signed_mode_count: Literal[20]
    disjoint_two_scale_support: Literal[True]
    smooth_trigonometric_polynomial: Literal[True]
    real: Literal[True]
    mean_zero: Literal[True]
    divergence_free: Literal[True]
    contains_authenticated_connected_rank_three_subfield: Literal[True]
    pressure_source_zero_mode: Literal[True]
    kinetic_energy: ExactRational
    enstrophy: ExactRational
    palinstrophy: ExactRational
    stretching: ExactRational
    pressure_numerator: ExactRational
    viscous_numerator: ExactRational
    r: ExactRational
    h: ExactRational
    g: ExactRational

    @model_validator(mode="after")
    def exact_witness(self) -> Self:
        values = _exact_two_scale_fractions()
        observed = (
            self.scale_multiplier.as_fraction(),
            self.kinetic_energy.as_fraction(),
            self.enstrophy.as_fraction(),
            self.palinstrophy.as_fraction(),
            self.stretching.as_fraction(),
            self.pressure_numerator.as_fraction(),
            self.viscous_numerator.as_fraction(),
            self.r.as_fraction(),
            self.h.as_fraction(),
            self.g.as_fraction(),
        )
        if observed != (Fraction(-1, 6), *values):
            raise ValueError("two-scale pressure Riccati witness changed")
        return self


class CompactificationStatement(_HsStorageModel):
    periodic_vector_potential: Literal["curl(A_per)=w"]
    cutoff: Literal["W_L=curl(chi_L*A_per)"]
    localization_scale_frozen_before_frequency: Literal[True]
    compact_smooth_divergence_free_mean_zero: Literal[True]
    local_density_limit: Literal["(K,E,P,R,Qnu)(W_L)/volume(Q_L)->(K,E,P,R,Qnu)(w)/volume(T3)"]
    strict_local_signs_preserved: Literal["r(W)>0_and_G(W)>0"]
    pressure_sign_not_used: Literal[True]
    pressure_hessian_bounded_by_degree_zero_multiplier: Literal[True]
    fixed_compact_witness_exists: Literal[True]
    finite_localization_scale_computed: Literal[False]
    compact_witness_coefficients_recorded: Literal[False]
    evidence_kind: Literal["analytic_proof_not_finite_enclosure"]


class UniformLocalIntervalStatement(_HsStorageModel):
    torus: Literal["T_n^3=R^3/(2*pi*n*Z^3)"]
    fixed_compact_witness_periodized_once: Literal[True]
    rescaled_equation: Literal["partial_s(V_n)=Delta(V_n)+eta_n*N_n(V_n)"]
    coefficient_range: Literal["0<=eta<=1"]
    uniform_initial_raw_h5_norm: Literal[True]
    uniform_raw_h5_solution_bound: Literal[True]
    uniform_h3_observable_continuity: Literal[True]
    common_rescaled_interval_analytic: Literal[True]
    uniform_positive_r: Literal["r(V_n(s))>=rho>0"]
    uniform_positive_g: Literal["G(V_n(s))>=g>0"]
    uniform_pressure_remainder_bound: Literal["abs(H(V_n(s))-theta*r(V_n(s))^2)<=C"]
    local_constants_existential: Literal[True]
    numerical_localization_scale_certified: Literal[False]
    numerical_uniform_continuity_modulus_certified: Literal[False]
    numerical_common_interval_certified: Literal[False]


class JointScalingCertificate(_HsStorageModel):
    ns_sign_convention: Literal["u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]"]
    domain_map: Literal["y=n*(x-x0)_from_T_2pi_to_T_(2pi*n)"]
    jacobian: Literal["dx=n^-3*dy"]
    eta_sequence: Literal["eta_n=n^-alpha"]
    physical_amplitude: Literal["b_n=nu*eta_n*n=nu*n^(1-alpha)"]
    physical_solution: Literal["u_n(t,x)=b_n*V_n(nu*n^2*t,n*(x-x0))"]
    hs_norm_squared_powers: Literal["O(n^(2*s-1-2*alpha))"]
    endpoint_hs_norm_powers: Literal["O(n^(s-1/2-alpha))"]
    physical_r_powers: Literal["nu*n^(2-alpha)*r(V_n)"]
    exact_margin: Literal[
        "Qcal_nu-theta*r_+^2=nu^2*eta_n*n^4*[G(V_n)+eta_n*(H(V_n)-theta*r(V_n)^2)]"
    ]
    integrated_margin_powers: Literal["nu*n^(2-alpha)"]
    integrated_constant_powers: Literal["nu*n^-2"]
    hs_squared_exponent: Literal["2*s-1-2*alpha<0"]
    integrated_exponent: Literal["2-alpha>0"]
    parameter_gate: Literal["0<=s<5/2_and_max(0,s-1/2)<alpha<2"]


class LocalHsStorageClass(_HsStorageModel):
    functional_domain: Literal["smooth_mean_zero_divergence_free_fixed_torus_states"]
    one_functional_independent_of_n: Literal[True]
    one_sobolev_order: Literal["fixed_0<=s<5/2"]
    one_ball_radius: Literal["R_star>0"]
    envelope: Literal["M_Z,s(R_star)=sup_(smooth_w:||w||_Hs<=R_star)|Z(w)|<infinity"]
    uniformly_bounded_on_one_whole_local_hs_ball: Literal[True]
    derivative_or_frequency_sensitive_functionals_included_when_locally_hs_bounded: Literal[True]
    endpoint_entry: Literal["||u_n(0)||_Hs+||u_n(T_n)||_Hs->0"]
    endpoint_difference: Literal["abs(Z(u_n(T_n))-Z(u_n(0)))<=2*M_Z,s(R_star)"]
    no_continuity_or_differentiability_required: Literal[True]
    pointwise_finiteness_alone_sufficient: Literal[False]


class HsStorageNoGo(_HsStorageModel):
    candidate_bound: Literal[
        "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt<=plus_or_minus_[Z(u(T))-Z(u(0))]"
    ]
    quantifiers: Literal[
        "for_every_fixed_finite_real_theta_and_0<=s<5/2_choose_fixed_"
        "max(0,s-1/2)<alpha<2_then_one_fixed_compact_W_exists_and_for_every_"
        "fixed_nu,lambda1>0_finite_C0>=0_R_star>0_and_single_n_independent_"
        "Z_with_M_Z,s(R_star)<infinity_all_sufficiently_large_n_fail"
    ]
    fixed_parameters_independent_of_frequency: Literal["theta,s,alpha,W,nu,lambda1,C0,R_star,Z"]
    interval: Literal["T_n=c/(nu*n^2)"]
    pointwise_dangerous_region: Literal["r(u_n(t))>=nu*rho*n^(2-alpha)>0"]
    lower_bound: Literal["integral_candidate>=c*nu*g/2*n^(2-alpha)-C0*c*nu*lambda1^2*n^-2"]
    endpoint_hs_ball_entry: Literal["n^(s-1/2-alpha)->0"]
    adverse_integral_divergence: Literal["n^(2-alpha)->infinity"]
    either_endpoint_orientation_refuted: Literal[True]
    result_status: Literal["analytic_theorem_with_machine_replayed_source_and_exponents"]


class TruthBoundary(_HsStorageModel):
    localized_source_replayed_and_transitively_verified: Literal[True]
    exact_fourier_source_replayed_and_transitively_verified: Literal[True]
    two_scale_periodic_witness_machine_replayed: Literal[True]
    pressure_source_zero_mode_machine_replayed: Literal[True]
    rational_exponent_scaling_machine_replayed: Literal[True]
    compactification_analytic: Literal[True]
    expanding_torus_uniform_local_continuity_analytic: Literal[True]
    finite_compact_witness_constructed: Literal[False]
    numerical_localization_scale_certified: Literal[False]
    numerical_uniform_continuity_modulus_certified: Literal[False]
    numerical_common_interval_certified: Literal[False]
    true_three_dimensional_periodic_trajectory: Literal[True]
    hs_below_five_halves_locally_bounded_endpoint_storage_refuted: Literal[True]
    s_equals_five_halves_refuted: Literal[False]
    storage_unbounded_on_every_hs_ball_below_five_halves_refuted: Literal[False]
    n_dependent_storage_refuted: Literal[False]
    history_term_refuted: Literal[False]
    fixed_positive_physical_horizon_refuted: Literal[False]
    tao_filter_passed: Literal[False]
    continuation_norm_controlled: Literal[False]
    global_regularity_certified: Literal[False]
    finite_time_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["HS_BELOW_FIVE_HALVES_LOCALLY_BOUNDED_ENDPOINT_STORAGE_NO_GO_ONLY"]


class PressureRiccatiHsMathematicalPayload(_HsStorageModel):
    source: SourceAuthentication
    witness: TwoScaleWitnessCertificate
    compactification: CompactificationStatement
    uniform_interval: UniformLocalIntervalStatement
    scaling: JointScalingCertificate
    storage: LocalHsStorageClass
    no_go: HsStorageNoGo
    truth_boundary: TruthBoundary


class PressureRiccatiHsStorageNoGoCertificate(PressureRiccatiHsMathematicalPayload):
    schema_version: Literal["pressure-riccati-hs-storage-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = PressureRiccatiHsMathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("pressure Riccati Hs mathematical payload digest mismatch")
        return self


class ScalingExponentParameters(_HsStorageModel):
    sobolev_order: SobolevOrder
    alpha: AlphaExponent
    theta: Fraction
    viscosity: PositiveExactScalar
    frequency_base: FrequencyBase

    @model_validator(mode="after")
    def exponent_window(self) -> Self:
        if self.sobolev_order < 0:
            raise ValueError("sobolev order must be greater than or equal to 0")
        if self.sobolev_order >= Fraction(5, 2):
            raise ValueError("sobolev order must be less than 5/2")
        if self.alpha <= 0:
            raise ValueError("alpha must be greater than 0")
        if self.alpha >= 2:
            raise ValueError("alpha must be less than 2")
        lower_bound = max(Fraction(), self.sobolev_order - Fraction(1, 2))
        if self.alpha <= lower_bound:
            raise ValueError("alpha must lie strictly above max(0,s-1/2)")
        return self


class HsScalingValues(_HsStorageModel):
    frequency_power: PositiveInteger
    frequency: PositiveInteger
    eta: ExactRational
    physical_amplitude: ExactRational
    hs_squared_exponent: ExactRational
    integrated_margin_exponent: ExactRational
    hs_squared_factor: ExactRational
    integrated_growth_factor: ExactRational
    source_bracket: ExactRational
    source_bracket_positive: bool
    physical_r: ExactRational
    physical_candidate_margin: ExactRational
    integrated_margin_per_rescaled_time: ExactRational
    endpoint_hs_norms_shrink: Literal[True]
    adverse_integral_diverges: Literal[True]


class EvidenceArtifact(_HsStorageModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class PressureRiccatiHsEvidenceSummary(_HsStorageModel):
    schema_version: Literal["pressure-riccati-hs-storage-no-go-summary-v1"]
    scope: Literal["Hs_below_5_over_2_locally_bounded_endpoint_storage_no_go_only"]
    artifacts: tuple[EvidenceArtifact, ...]
    mathematical_sha256: Sha256Digest
    evidence_kind: Literal["analytic_theorem_with_machine_replayed_source_and_exponents"]
    conclusion: Literal[
        "for_every_fixed_finite_theta_and_0<=s<5/2_no_fixed_endpoint_storage_uniformly_"
        "bounded_on_one_local_Hs_ball_repairs_the_dangerous_region_bound"
    ]
    next_gate: Literal[
        "s_equals_5_over_2_or_unbounded_storage_history_and_true_pressure_Tao_filter"
    ]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("pressure Riccati Hs artifact roles or paths drifted")
        return self


def _scale_vector(
    vector: instantaneous.ExactVector, multiplier: ExactScalar
) -> instantaneous.ExactVector:
    return cast(
        instantaneous.ExactVector,
        tuple(instantaneous._gscale(component, multiplier) for component in vector),
    )


@cache
def _two_scale_field() -> VectorField:
    base = instantaneous._base_field()
    field = dict(base)
    for mode, vector in base.items():
        scaled_mode = cast(instantaneous.Mode, tuple(3 * component for component in mode))
        if scaled_mode in field:
            raise ValueError("two-scale pressure Riccati supports overlap")
        field[scaled_mode] = _scale_vector(vector, Fraction(-1, 6))
    _validate_two_scale_field(field)
    return field


def _validate_two_scale_field(field: VectorField) -> None:
    base_support = set(instantaneous._base_field())
    expected_support = base_support | {
        cast(instantaneous.Mode, tuple(3 * component for component in mode))
        for mode in base_support
    }
    if len(field) != 20 or set(field) != expected_support or (0, 0, 0) in field:
        raise ValueError("two-scale pressure Riccati witness support drifted")
    for mode, vector in field.items():
        if field.get(instantaneous._mode_negate(mode)) != instantaneous._vector_conjugate(vector):
            raise ValueError("two-scale pressure Riccati witness lost Hermitian reality")
        dot = instantaneous.ZERO
        for index in range(3):
            dot = instantaneous._gadd(
                dot,
                instantaneous._gscale(vector[index], Fraction(mode[index])),
            )
        if dot != instantaneous.ZERO:
            raise ValueError("two-scale pressure Riccati witness lost transversality")


@cache
def _exact_two_scale_fractions() -> tuple[
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
]:
    field = _two_scale_field()
    omega = instantaneous._curl(field)
    kinetic = instantaneous._zero_vector_dot(field, field) / 2
    enstrophy = instantaneous._zero_vector_dot(omega, omega) / 2
    palinstrophy = -instantaneous._zero_vector_dot(omega, instantaneous._laplacian_vector(omega))
    stretching = instantaneous._stretching(field)
    pressure_numerator = sum(instantaneous._pressure_terms(field), Fraction())
    viscous_numerator = sum(instantaneous._viscous_terms(field), Fraction())
    r = stretching / enstrophy
    h = pressure_numerator / enstrophy
    g = viscous_numerator / enstrophy + r * palinstrophy / enstrophy
    values = (
        kinetic,
        enstrophy,
        palinstrophy,
        stretching,
        pressure_numerator,
        viscous_numerator,
        r,
        h,
        g,
    )
    expected = (
        Fraction(37, 3),
        Fraction(45, 2),
        Fraction(195),
        Fraction(7, 2),
        Fraction(150_377, 546),
        Fraction(2),
        Fraction(7, 45),
        Fraction(150_377, 12_285),
        Fraction(194, 135),
    )
    if values != expected:
        raise ValueError("independent two-scale pressure Riccati reconstruction changed")
    pressure_source = instantaneous._pressure_source(field)
    if pressure_source.get((0, 0, 0), instantaneous.ZERO) != instantaneous.ZERO:
        raise ValueError("two-scale pressure-Poisson source acquired a zero mode")
    return values


def _exact_rationals(values: tuple[ExactScalar, ...]) -> tuple[ExactRational, ...]:
    return tuple(ExactRational.from_fraction(value) for value in values)


def _build_witness() -> TwoScaleWitnessCertificate:
    values = _exact_rationals(_exact_two_scale_fractions())
    return TwoScaleWitnessCertificate(
        definition="w(x)=v(x)-(1/6)*v(3*x)",
        dimensional_observable_normalization="per_torus_volume",
        scale_factor=3,
        scale_multiplier=ExactRational.from_fraction(Fraction(-1, 6)),
        signed_mode_count=20,
        disjoint_two_scale_support=True,
        smooth_trigonometric_polynomial=True,
        real=True,
        mean_zero=True,
        divergence_free=True,
        contains_authenticated_connected_rank_three_subfield=True,
        pressure_source_zero_mode=True,
        kinetic_energy=values[0],
        enstrophy=values[1],
        palinstrophy=values[2],
        stretching=values[3],
        pressure_numerator=values[4],
        viscous_numerator=values[5],
        r=values[6],
        h=values[7],
        g=values[8],
    )


def _build_mathematical_payload() -> PressureRiccatiHsMathematicalPayload:
    return PressureRiccatiHsMathematicalPayload(
        source=SourceAuthentication(
            localized_source_schema="pressure-riccati-localized-dangerous-storage-no-go-v1",
            localized_source_mathematical_sha256=LOCALIZED_SOURCE_SHA256,
            localized_source_summary_required=True,
            localized_source_transitive_closure_required=True,
            fourier_source_schema="pressure-riccati-depletion-no-go-v1",
            fourier_source_mathematical_sha256=FOURIER_SOURCE_SHA256,
            fourier_source_summary_required=True,
            fourier_source_transitive_closure_required=True,
        ),
        witness=_build_witness(),
        compactification=CompactificationStatement(
            periodic_vector_potential="curl(A_per)=w",
            cutoff="W_L=curl(chi_L*A_per)",
            localization_scale_frozen_before_frequency=True,
            compact_smooth_divergence_free_mean_zero=True,
            local_density_limit=("(K,E,P,R,Qnu)(W_L)/volume(Q_L)->(K,E,P,R,Qnu)(w)/volume(T3)"),
            strict_local_signs_preserved="r(W)>0_and_G(W)>0",
            pressure_sign_not_used=True,
            pressure_hessian_bounded_by_degree_zero_multiplier=True,
            fixed_compact_witness_exists=True,
            finite_localization_scale_computed=False,
            compact_witness_coefficients_recorded=False,
            evidence_kind="analytic_proof_not_finite_enclosure",
        ),
        uniform_interval=UniformLocalIntervalStatement(
            torus="T_n^3=R^3/(2*pi*n*Z^3)",
            fixed_compact_witness_periodized_once=True,
            rescaled_equation="partial_s(V_n)=Delta(V_n)+eta_n*N_n(V_n)",
            coefficient_range="0<=eta<=1",
            uniform_initial_raw_h5_norm=True,
            uniform_raw_h5_solution_bound=True,
            uniform_h3_observable_continuity=True,
            common_rescaled_interval_analytic=True,
            uniform_positive_r="r(V_n(s))>=rho>0",
            uniform_positive_g="G(V_n(s))>=g>0",
            uniform_pressure_remainder_bound=("abs(H(V_n(s))-theta*r(V_n(s))^2)<=C"),
            local_constants_existential=True,
            numerical_localization_scale_certified=False,
            numerical_uniform_continuity_modulus_certified=False,
            numerical_common_interval_certified=False,
        ),
        scaling=JointScalingCertificate(
            ns_sign_convention="u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]",
            domain_map="y=n*(x-x0)_from_T_2pi_to_T_(2pi*n)",
            jacobian="dx=n^-3*dy",
            eta_sequence="eta_n=n^-alpha",
            physical_amplitude="b_n=nu*eta_n*n=nu*n^(1-alpha)",
            physical_solution="u_n(t,x)=b_n*V_n(nu*n^2*t,n*(x-x0))",
            hs_norm_squared_powers="O(n^(2*s-1-2*alpha))",
            endpoint_hs_norm_powers="O(n^(s-1/2-alpha))",
            physical_r_powers="nu*n^(2-alpha)*r(V_n)",
            exact_margin=(
                "Qcal_nu-theta*r_+^2=nu^2*eta_n*n^4*[G(V_n)+eta_n*(H(V_n)-theta*r(V_n)^2)]"
            ),
            integrated_margin_powers="nu*n^(2-alpha)",
            integrated_constant_powers="nu*n^-2",
            hs_squared_exponent="2*s-1-2*alpha<0",
            integrated_exponent="2-alpha>0",
            parameter_gate="0<=s<5/2_and_max(0,s-1/2)<alpha<2",
        ),
        storage=LocalHsStorageClass(
            functional_domain="smooth_mean_zero_divergence_free_fixed_torus_states",
            one_functional_independent_of_n=True,
            one_sobolev_order="fixed_0<=s<5/2",
            one_ball_radius="R_star>0",
            envelope="M_Z,s(R_star)=sup_(smooth_w:||w||_Hs<=R_star)|Z(w)|<infinity",
            uniformly_bounded_on_one_whole_local_hs_ball=True,
            derivative_or_frequency_sensitive_functionals_included_when_locally_hs_bounded=True,
            endpoint_entry="||u_n(0)||_Hs+||u_n(T_n)||_Hs->0",
            endpoint_difference="abs(Z(u_n(T_n))-Z(u_n(0)))<=2*M_Z,s(R_star)",
            no_continuity_or_differentiability_required=True,
            pointwise_finiteness_alone_sufficient=False,
        ),
        no_go=HsStorageNoGo(
            candidate_bound=(
                "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt"
                "<=plus_or_minus_[Z(u(T))-Z(u(0))]"
            ),
            quantifiers=(
                "for_every_fixed_finite_real_theta_and_0<=s<5/2_choose_fixed_"
                "max(0,s-1/2)<alpha<2_then_one_fixed_compact_W_exists_and_for_every_"
                "fixed_nu,lambda1>0_finite_C0>=0_R_star>0_and_single_n_independent_"
                "Z_with_M_Z,s(R_star)<infinity_all_sufficiently_large_n_fail"
            ),
            fixed_parameters_independent_of_frequency=("theta,s,alpha,W,nu,lambda1,C0,R_star,Z"),
            interval="T_n=c/(nu*n^2)",
            pointwise_dangerous_region="r(u_n(t))>=nu*rho*n^(2-alpha)>0",
            lower_bound=("integral_candidate>=c*nu*g/2*n^(2-alpha)-C0*c*nu*lambda1^2*n^-2"),
            endpoint_hs_ball_entry="n^(s-1/2-alpha)->0",
            adverse_integral_divergence="n^(2-alpha)->infinity",
            either_endpoint_orientation_refuted=True,
            result_status="analytic_theorem_with_machine_replayed_source_and_exponents",
        ),
        truth_boundary=TruthBoundary(
            localized_source_replayed_and_transitively_verified=True,
            exact_fourier_source_replayed_and_transitively_verified=True,
            two_scale_periodic_witness_machine_replayed=True,
            pressure_source_zero_mode_machine_replayed=True,
            rational_exponent_scaling_machine_replayed=True,
            compactification_analytic=True,
            expanding_torus_uniform_local_continuity_analytic=True,
            finite_compact_witness_constructed=False,
            numerical_localization_scale_certified=False,
            numerical_uniform_continuity_modulus_certified=False,
            numerical_common_interval_certified=False,
            true_three_dimensional_periodic_trajectory=True,
            hs_below_five_halves_locally_bounded_endpoint_storage_refuted=True,
            s_equals_five_halves_refuted=False,
            storage_unbounded_on_every_hs_ball_below_five_halves_refuted=False,
            n_dependent_storage_refuted=False,
            history_term_refuted=False,
            fixed_positive_physical_horizon_refuted=False,
            tao_filter_passed=False,
            continuation_norm_controlled=False,
            global_regularity_certified=False,
            finite_time_blowup_certified=False,
            clay_problem_solved=False,
            novelty_claimed=False,
            verdict="HS_BELOW_FIVE_HALVES_LOCALLY_BOUNDED_ENDPOINT_STORAGE_NO_GO_ONLY",
        ),
    )


def mathematical_digest(payload: PressureRiccatiHsMathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_pressure_riccati_hs_storage_no_go() -> PressureRiccatiHsStorageNoGoCertificate:
    payload = _build_mathematical_payload()
    return PressureRiccatiHsStorageNoGoCertificate(
        **payload.model_dump(),
        schema_version="pressure-riccati-hs-storage-no-go-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def _integer_power(base: PositiveInteger, exponent: SignedInteger) -> ExactScalar:
    if exponent >= 0:
        return Fraction(base**exponent)
    return Fraction(1, base ** (-exponent))


def exact_hs_scaling_values(parameters: ScalingExponentParameters) -> HsScalingValues:
    s = parameters.sobolev_order
    alpha = parameters.alpha
    q = lcm(s.denominator, alpha.denominator)
    frequency = parameters.frequency_base**q
    eta_exponent = -q * alpha
    if eta_exponent.denominator != 1:
        raise ValueError("perfect-power eta exponent did not become integral")
    eta = _integer_power(parameters.frequency_base, eta_exponent.numerator)
    hs_exponent = 2 * s - 1 - 2 * alpha
    integrated_exponent = 2 - alpha
    hs_base_exponent = q * hs_exponent
    integrated_base_exponent = q * integrated_exponent
    if hs_base_exponent.denominator != 1 or integrated_base_exponent.denominator != 1:
        raise ValueError("perfect-power scaling exponent did not become integral")
    hs_factor = _integer_power(parameters.frequency_base, hs_base_exponent.numerator)
    integrated_factor = _integer_power(
        parameters.frequency_base, integrated_base_exponent.numerator
    )
    _, _, _, _, _, _, source_r, source_h, source_g = _exact_two_scale_fractions()
    bracket = source_g + eta * (source_h - parameters.theta * source_r**2)
    amplitude = parameters.viscosity * eta * frequency
    physical_r = parameters.viscosity * eta * frequency**2 * source_r
    candidate_margin = parameters.viscosity**2 * eta * frequency**4 * bracket
    integrated_margin = candidate_margin / (parameters.viscosity * frequency**2)
    return HsScalingValues(
        frequency_power=q,
        frequency=frequency,
        eta=ExactRational.from_fraction(eta),
        physical_amplitude=ExactRational.from_fraction(amplitude),
        hs_squared_exponent=ExactRational.from_fraction(hs_exponent),
        integrated_margin_exponent=ExactRational.from_fraction(integrated_exponent),
        hs_squared_factor=ExactRational.from_fraction(hs_factor),
        integrated_growth_factor=ExactRational.from_fraction(integrated_factor),
        source_bracket=ExactRational.from_fraction(bracket),
        source_bracket_positive=bracket > 0,
        physical_r=ExactRational.from_fraction(physical_r),
        physical_candidate_margin=ExactRational.from_fraction(candidate_margin),
        integrated_margin_per_rescaled_time=ExactRational.from_fraction(integrated_margin),
        endpoint_hs_norms_shrink=True,
        adverse_integral_diverges=True,
    )


def _sha256_path(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_source_evidence(root: Path) -> None:
    stored_localized = (
        localized.PressureRiccatiLocalizedDangerousStorageNoGoCertificate.model_validate_json(
            (root / LOCALIZED_SOURCE_CERTIFICATE_PATH).read_text()
        )
    )
    if stored_localized != _authenticated_localized_source():
        raise ValueError("stored localized source does not match reconstruction")
    localized.verify_pressure_riccati_localized_dangerous_evidence_summary(
        root, root / LOCALIZED_SOURCE_SUMMARY_PATH
    )
    stored_fourier = instantaneous.PressureRiccatiDepletionNoGoCertificate.model_validate_json(
        (root / FOURIER_SOURCE_CERTIFICATE_PATH).read_text()
    )
    if stored_fourier != _authenticated_fourier_source():
        raise ValueError("stored Fourier source does not match reconstruction")
    instantaneous.verify_pressure_riccati_evidence_summary(root, root / FOURIER_SOURCE_SUMMARY_PATH)


def build_pressure_riccati_hs_evidence_summary(root: Path) -> PressureRiccatiHsEvidenceSummary:
    _verify_source_evidence(root)
    certificate_path = root / CERTIFICATE_PATH
    stored_certificate = PressureRiccatiHsStorageNoGoCertificate.model_validate_json(
        certificate_path.read_text()
    )
    if stored_certificate != build_pressure_riccati_hs_storage_no_go():
        raise ValueError("stored pressure Riccati Hs certificate does not match reconstruction")
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256_path(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return PressureRiccatiHsEvidenceSummary(
        schema_version="pressure-riccati-hs-storage-no-go-summary-v1",
        scope="Hs_below_5_over_2_locally_bounded_endpoint_storage_no_go_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        evidence_kind="analytic_theorem_with_machine_replayed_source_and_exponents",
        conclusion=(
            "for_every_fixed_finite_theta_and_0<=s<5/2_no_fixed_endpoint_storage_uniformly_"
            "bounded_on_one_local_Hs_ball_repairs_the_dangerous_region_bound"
        ),
        next_gate=("s_equals_5_over_2_or_unbounded_storage_history_and_true_pressure_Tao_filter"),
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_pressure_riccati_hs_evidence_summary(
    root: Path, summary_path: Path
) -> PressureRiccatiHsEvidenceSummary:
    stored = PressureRiccatiHsEvidenceSummary.model_validate_json(summary_path.read_text())
    rebuilt = build_pressure_riccati_hs_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("pressure Riccati Hs evidence summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(build_pressure_riccati_hs_storage_no_go().model_dump_json(indent=2) + "\n")


def _write_summary(root: Path, output: Path) -> None:
    output.write_text(
        build_pressure_riccati_hs_evidence_summary(root).model_dump_json(indent=2) + "\n"
    )


def main() -> SignedInteger:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("output", type=Path)
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("root", type=Path)
    verify_parser.add_argument("summary", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        _write_certificate(arguments.output)
    elif arguments.command == "summary":
        _write_summary(arguments.root, arguments.output)
    else:
        verify_pressure_riccati_hs_evidence_summary(arguments.root, arguments.summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
