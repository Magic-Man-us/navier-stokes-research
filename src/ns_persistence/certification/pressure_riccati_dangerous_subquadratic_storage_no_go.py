from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import pressure_riccati_depletion_no_go as instantaneous
from ns_persistence.certification import pressure_riccati_kinetic_storage_no_go as kinetic

type ExactScalar = Fraction
type EvidenceRole = Literal[
    "python_source",
    "source_certificate",
    "source_summary",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
ThetaBelowThreshold = Annotated[Fraction, Field(lt=201)]
PositiveExactScalar = Annotated[Fraction, Field(gt=0)]
NonnegativeExactScalar = Annotated[Fraction, Field(ge=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SOURCE_MATHEMATICAL_SHA256: Sha256Digest = (
    "26c5d54a1fb25ceee461c2b8cf6ea85dd7090b9948fde1cb474875108879ad1a"
)
INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256: Sha256Digest = (
    "bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67"
)
SOURCE_SUMMARY_PATH = (
    "research/runs/pressure-riccati-kinetic-storage-no-go/"
    "pressure-riccati-kinetic-storage-no-go-summary.json"
)
SOURCE_CERTIFICATE_PATH = (
    "research/runs/pressure-riccati-kinetic-storage-no-go/"
    "pressure-riccati-kinetic-storage-no-go.json"
)
SOURCE_DEPENDENCY_PATHS: tuple[str, ...] = (
    SOURCE_SUMMARY_PATH,
    *tuple(path for _, path in kinetic.EXPECTED_EVIDENCE_ARTIFACTS),
)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "scaling",
    "initial_values",
    "admissibility",
    "local_continuity",
    "storage_class",
    "no_go",
    "truth_boundary",
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/pressure_riccati_dangerous_subquadratic_storage_no_go.py",
    ),
    ("source_certificate", SOURCE_CERTIFICATE_PATH),
    ("source_summary", SOURCE_SUMMARY_PATH),
    ("proof", "proofs/pressure-riccati-dangerous-subquadratic-storage-no-go.md"),
    (
        "research_record",
        "research/pressure-riccati-dangerous-subquadratic-storage-no-go.md",
    ),
    (
        "evidence_readme",
        "research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go/README.md",
    ),
    (
        "certificate",
        "research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go/"
        "pressure-riccati-dangerous-subquadratic-storage-no-go.json",
    ),
    (
        "test",
        "tests/test_pressure_riccati_dangerous_subquadratic_storage_no_go.py",
    ),
)


class _DangerousStorageModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_DangerousStorageModel):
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


class SourcePacketCertificate(_DangerousStorageModel):
    source_schema: Literal["pressure-riccati-kinetic-storage-no-go-v1"]
    source_mathematical_sha256: Sha256Digest
    instantaneous_source_mathematical_sha256: Sha256Digest
    source_summary_required_for_evidence_seal: Literal[True]
    positive_branch_reconstructed: Literal[True]
    true_three_dimensional_periodic_trajectory: Literal[True]

    @model_validator(mode="after")
    def authenticated_source(self) -> Self:
        source = _authenticated_source_packet()
        if (
            self.source_mathematical_sha256 != SOURCE_MATHEMATICAL_SHA256
            or source.mathematical_sha256 != self.source_mathematical_sha256
        ):
            raise ValueError("kinetic-storage mathematical source changed")
        instantaneous_source = _authenticated_instantaneous_packet()
        if (
            self.instantaneous_source_mathematical_sha256
            != INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256
            or instantaneous_source.mathematical_sha256
            != self.instantaneous_source_mathematical_sha256
        ):
            raise ValueError("instantaneous Fourier source changed")
        if not (
            source.truth_boundary.true_three_dimensional_periodic_trajectory
            and instantaneous_source.truth_boundary.true_three_dimensional_periodic_state
        ):
            raise ValueError("source chain lost its three-dimensional scope")
        return self


@cache
def _authenticated_source_packet() -> kinetic.PressureRiccatiKineticStorageNoGoCertificate:
    return kinetic.build_pressure_riccati_kinetic_storage_no_go()


@cache
def _authenticated_instantaneous_packet() -> instantaneous.PressureRiccatiDepletionNoGoCertificate:
    source = instantaneous.build_pressure_riccati_depletion_no_go()
    kinetic_source = _authenticated_source_packet()
    if kinetic_source.source.instantaneous_source_mathematical_sha256 != source.mathematical_sha256:
        raise ValueError("kinetic-storage packet does not authenticate the Fourier source")
    return source


class JointScalingCertificate(_DangerousStorageModel):
    ns_sign_convention: Literal["u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]"]
    physical_amplitude: Literal["b_n=nu*eta*n"]
    physical_solution: Literal["u_n(t,x)=b_n*V^eta(nu*n^2*t,n*x)"]
    rescaled_equation: Literal["V_s=Delta(V)+eta*N(V)"]
    rescaled_initial_datum: Literal["V(0)=v"]
    frequency_domain: Literal["n_is_a_positive_integer"]
    integer_cover_preserves_torus_integrals: Literal[True]
    kinetic_radius_powers: Literal["nu^1*eta^1*n^1"]
    kinetic_energy_powers: Literal["nu^2*eta^2*n^2"]
    enstrophy_powers: Literal["nu^2*eta^2*n^4"]
    palinstrophy_powers: Literal["nu^2*eta^2*n^6"]
    stretching_powers: Literal["nu^3*eta^3*n^6"]
    r_powers: Literal["nu^1*eta^1*n^2"]
    pressure_numerator_powers: Literal["nu^4*eta^4*n^8"]
    viscous_numerator_powers: Literal["nu^3*eta^3*n^8"]
    qcal_powers: Literal["nu^2*n^4"]
    physical_time_powers: Literal["nu^-1*n^-2"]
    integrated_margin_powers: Literal["nu^1*n^2"]
    integrated_constant_powers: Literal["nu^1*n^-2"]
    h_definition: Literal["H(V)=Q_p(V)/E(V)"]
    g_definition: Literal["G(V)=Q_nu(V)/E(V)+r(V)*P(V)/E(V)"]
    exact_margin_split: Literal[
        "Qcal_nu(u_n)-theta*r_+(u_n)^2=nu^2*n^4*{eta^2*[H(V)-theta*r(V)^2]+eta*G(V)}"
    ]


class PositiveInitialValues(_DangerousStorageModel):
    normalization: Literal["every_integral_is_divided_by_volume_(2pi)^3"]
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
    def exact_values(self) -> Self:
        expected = _reconstruct_positive_initial_values()
        observed = (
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
        derived = (
            self.stretching.as_fraction() / self.enstrophy.as_fraction(),
            self.pressure_numerator.as_fraction() / self.enstrophy.as_fraction(),
            self.viscous_numerator.as_fraction() / self.enstrophy.as_fraction()
            + self.r.as_fraction() * self.palinstrophy.as_fraction() / self.enstrophy.as_fraction(),
        )
        if observed != expected or derived != expected[6:]:
            raise ValueError("positive joint-scaling values drifted")
        return self


@cache
def _reconstruct_positive_initial_values() -> tuple[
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
    _authenticated_instantaneous_packet()
    field = instantaneous._base_field()
    kinetic_energy = instantaneous._zero_vector_dot(field, field) / 2
    source_values = instantaneous._exact_base_values()
    enstrophy = source_values[0]
    palinstrophy = source_values[1]
    stretching = source_values[2]
    pressure_numerator = source_values[3]
    viscous_numerator = source_values[4]
    r = stretching / enstrophy
    h = pressure_numerator / enstrophy
    g = viscous_numerator / enstrophy + r * palinstrophy / enstrophy
    return (
        kinetic_energy,
        enstrophy,
        palinstrophy,
        stretching,
        pressure_numerator,
        viscous_numerator,
        r,
        h,
        g,
    )


class AdmissibilityCertificate(_DangerousStorageModel):
    theta_domain: Literal["theta<201"]
    eta_domain: Literal["eta>3/(201-theta)"]
    initial_brace: Literal["(4*eta/81)*[eta*(201-theta)-3]"]
    normalized_margin_definition: Literal["F_(theta,eta)(V)=H(V)-theta*r(V)^2+G(V)/eta"]
    normalized_initial_margin: Literal["F_(theta,eta)(v)=(4/81)*[201-theta-3/eta]"]
    strict_initial_margin: Literal[True]
    threshold_equality_certified: Literal[False]
    theta_at_least_201_certified: Literal[False]


class FixedEtaLocalContinuityStatement(_DangerousStorageModel):
    parameter_regime: Literal["one_fixed_admissible_(theta,eta)"]
    sufficient_initial_regularity: Literal["v_in_H^5(T^3)_divergence_free"]
    solution_class: Literal["unique_H^5_strong_solution_hence_classical"]
    common_rescaled_interval: Literal["0<=s<=c(theta,eta,v)"]
    continuity_topology: Literal["V_in_C([0,c];H^5)_and_observables_continuous_in_H^3"]
    uniform_positive_r: Literal[True]
    uniform_positive_margin: Literal[True]
    margin_lower_bound: Literal["F_(theta,eta)(V(s))>=delta"]
    local_constants: Literal["rho,delta,c>0_depend_only_on_(v,theta,eta)"]
    heat_limit_used: Literal[False]
    parameter_uniformity_claimed: Literal[False]
    horizon_kind: Literal["existential_not_numerically_certified"]


class SubquadraticStorageClass(_DangerousStorageModel):
    functional_domain: Literal["smooth_mean_zero_divergence_free_periodic_states"]
    one_functional_independent_of_n: Literal[True]
    envelope: Literal["M_Z(R)=sup_(smooth_w:||w||_2<=R)|Z(w)|"]
    finite_on_every_ball: Literal[True]
    subquadratic_condition: Literal["M_Z(R)/R^2->0_as_R->infinity"]
    endpoint_radius: Literal["R_n=nu*eta*n*norm_L2(v)"]
    energy_identity: Literal["norm_L2(u_n(t))<=R_n"]
    endpoint_difference: Literal["abs(Z(u_n(T_n))-Z(u_n(0)))<=2*M_Z(R_n)=o(n^2)"]
    weakest_sequence_condition: Literal["M_Z(R_n)=o(n^2)"]
    quadratic_boundary_refuted: Literal[False]
    scaling_boundary: Literal[
        "R_n^2_and_the_adverse_integral_are_both_order_n^2_so_this_family_cannot_"
        "exclude_arbitrary_O(R^2)_storage"
    ]


class DangerousSubquadraticNoGo(_DangerousStorageModel):
    candidate_bound: Literal[
        "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt<=plus_or_minus_[Z(u(T))-Z(u(0))]"
    ]
    quantifiers: Literal[
        "for_every_theta<201_and_fixed_eta>3/(201-theta)_then_for_every_fixed_"
        "nu,lambda1>0_fixed_finite_C0>=0_and_single_n_independent_Z_with_M_Z(R)=o(R^2)_"
        "all_sufficiently_large_positive_integers_n_violate_the_bound"
    ]
    threshold_dependence: Literal["n0=n0(v,theta,eta,nu,lambda1,C0,Z,subquadratic_modulus)"]
    interval: Literal["T_n=c/(nu*n^2)"]
    pointwise_r_bound: Literal["r(u_n(t))>=nu*eta*n^2*rho>0_on_[0,T_n]"]
    dangerous_region_entire_interval: Literal[True]
    lower_bound: Literal["integral_candidate>=c*nu*eta^2*delta*n^2-C0*c*nu*lambda1^2/n^2"]
    either_endpoint_orientation_refuted: Literal[True]
    no_differentiability_of_storage_required: Literal[True]
    result_status: Literal["proven_from_exact_covariance_and_fixed_eta_local_continuity"]


class TruthBoundary(_DangerousStorageModel):
    exact_same_torus_joint_covariance_certified: Literal[True]
    exact_positive_source_signs_certified: Literal[True]
    fixed_eta_local_continuity_explicit: Literal[True]
    true_three_dimensional_periodic_trajectory: Literal[True]
    dangerous_region_subquadratic_storage_refuted: Literal[True]
    arbitrary_quadratic_storage_refuted: Literal[False]
    superquadratic_storage_refuted: Literal[False]
    derivative_sensitive_storage_refuted: Literal[False]
    frequency_dependent_storage_refuted: Literal[False]
    history_term_refuted: Literal[False]
    threshold_equality_refuted: Literal[False]
    theta_at_least_201_refuted: Literal[False]
    fixed_positive_physical_horizon_refuted: Literal[False]
    tao_averaged_equation_discriminator_identified: Literal[False]
    continuation_norm_controlled: Literal[False]
    global_regularity_certified: Literal[False]
    finite_time_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["DANGEROUS_REGION_SUBQUADRATIC_STORAGE_NO_GO_ONLY"]


class PressureRiccatiDangerousSubquadraticMathematicalPayload(_DangerousStorageModel):
    source: SourcePacketCertificate
    scaling: JointScalingCertificate
    initial_values: PositiveInitialValues
    admissibility: AdmissibilityCertificate
    local_continuity: FixedEtaLocalContinuityStatement
    storage_class: SubquadraticStorageClass
    no_go: DangerousSubquadraticNoGo
    truth_boundary: TruthBoundary


class PressureRiccatiDangerousSubquadraticStorageNoGoCertificate(
    PressureRiccatiDangerousSubquadraticMathematicalPayload
):
    schema_version: Literal["pressure-riccati-dangerous-subquadratic-storage-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = PressureRiccatiDangerousSubquadraticMathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("dangerous subquadratic mathematical payload digest mismatch")
        return self


class PositiveJointScalingParameters(_DangerousStorageModel):
    theta: ThetaBelowThreshold
    eta: PositiveExactScalar
    viscosity: PositiveExactScalar
    frequency: PositiveInteger
    c0: NonnegativeExactScalar
    lambda1: PositiveExactScalar

    @model_validator(mode="after")
    def admissible_eta(self) -> Self:
        if self.eta <= Fraction(3, 1) / (Fraction(201, 1) - self.theta):
            raise ValueError("eta must lie strictly above the admissibility threshold")
        return self


class PositiveJointScalingValues(_DangerousStorageModel):
    theta: ExactRational
    eta: ExactRational
    viscosity: ExactRational
    frequency: PositiveInteger
    c0: ExactRational
    lambda1: ExactRational
    physical_amplitude: ExactRational
    admissibility_gap: ExactRational
    physical_r: ExactRational
    physical_r_positive_part_squared: ExactRational
    physical_qcal: ExactRational
    physical_candidate_margin: ExactRational
    integrated_margin_per_rescaled_time: ExactRational
    integrated_constant_per_rescaled_time: ExactRational
    kinetic_energy_per_volume: ExactRational
    l2_radius_squared_per_volume: ExactRational


class EvidenceArtifact(_DangerousStorageModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class PressureRiccatiDangerousSubquadraticEvidenceSummary(_DangerousStorageModel):
    schema_version: Literal["pressure-riccati-dangerous-subquadratic-storage-no-go-summary-v1"]
    scope: Literal["dangerous_region_subquadratic_endpoint_storage_no_go_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal[
        "for_theta<201_the_dangerous_region_bound_cannot_be_repaired_by_any_fixed_"
        "endpoint_storage_with_subquadratic_L2_ball_envelope"
    ]
    next_gate: Literal["quadratic_or_derivative_sensitive_storage_and_true_pressure_Tao_filter"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("dangerous subquadratic artifact roles or paths drifted")
        return self


def _build_mathematical_payload() -> PressureRiccatiDangerousSubquadraticMathematicalPayload:
    values = _reconstruct_positive_initial_values()
    return PressureRiccatiDangerousSubquadraticMathematicalPayload(
        source=SourcePacketCertificate(
            source_schema="pressure-riccati-kinetic-storage-no-go-v1",
            source_mathematical_sha256=SOURCE_MATHEMATICAL_SHA256,
            instantaneous_source_mathematical_sha256=(INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256),
            source_summary_required_for_evidence_seal=True,
            positive_branch_reconstructed=True,
            true_three_dimensional_periodic_trajectory=True,
        ),
        scaling=JointScalingCertificate(
            ns_sign_convention="u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]",
            physical_amplitude="b_n=nu*eta*n",
            physical_solution="u_n(t,x)=b_n*V^eta(nu*n^2*t,n*x)",
            rescaled_equation="V_s=Delta(V)+eta*N(V)",
            rescaled_initial_datum="V(0)=v",
            frequency_domain="n_is_a_positive_integer",
            integer_cover_preserves_torus_integrals=True,
            kinetic_radius_powers="nu^1*eta^1*n^1",
            kinetic_energy_powers="nu^2*eta^2*n^2",
            enstrophy_powers="nu^2*eta^2*n^4",
            palinstrophy_powers="nu^2*eta^2*n^6",
            stretching_powers="nu^3*eta^3*n^6",
            r_powers="nu^1*eta^1*n^2",
            pressure_numerator_powers="nu^4*eta^4*n^8",
            viscous_numerator_powers="nu^3*eta^3*n^8",
            qcal_powers="nu^2*n^4",
            physical_time_powers="nu^-1*n^-2",
            integrated_margin_powers="nu^1*n^2",
            integrated_constant_powers="nu^1*n^-2",
            h_definition="H(V)=Q_p(V)/E(V)",
            g_definition="G(V)=Q_nu(V)/E(V)+r(V)*P(V)/E(V)",
            exact_margin_split=(
                "Qcal_nu(u_n)-theta*r_+(u_n)^2=nu^2*n^4*{eta^2*[H(V)-theta*r(V)^2]+eta*G(V)}"
            ),
        ),
        initial_values=PositiveInitialValues(
            normalization="every_integral_is_divided_by_volume_(2pi)^3",
            kinetic_energy=ExactRational.from_fraction(values[0]),
            enstrophy=ExactRational.from_fraction(values[1]),
            palinstrophy=ExactRational.from_fraction(values[2]),
            stretching=ExactRational.from_fraction(values[3]),
            pressure_numerator=ExactRational.from_fraction(values[4]),
            viscous_numerator=ExactRational.from_fraction(values[5]),
            r=ExactRational.from_fraction(values[6]),
            h=ExactRational.from_fraction(values[7]),
            g=ExactRational.from_fraction(values[8]),
        ),
        admissibility=AdmissibilityCertificate(
            theta_domain="theta<201",
            eta_domain="eta>3/(201-theta)",
            initial_brace="(4*eta/81)*[eta*(201-theta)-3]",
            normalized_margin_definition=("F_(theta,eta)(V)=H(V)-theta*r(V)^2+G(V)/eta"),
            normalized_initial_margin=("F_(theta,eta)(v)=(4/81)*[201-theta-3/eta]"),
            strict_initial_margin=True,
            threshold_equality_certified=False,
            theta_at_least_201_certified=False,
        ),
        local_continuity=FixedEtaLocalContinuityStatement(
            parameter_regime="one_fixed_admissible_(theta,eta)",
            sufficient_initial_regularity="v_in_H^5(T^3)_divergence_free",
            solution_class="unique_H^5_strong_solution_hence_classical",
            common_rescaled_interval="0<=s<=c(theta,eta,v)",
            continuity_topology=("V_in_C([0,c];H^5)_and_observables_continuous_in_H^3"),
            uniform_positive_r=True,
            uniform_positive_margin=True,
            margin_lower_bound="F_(theta,eta)(V(s))>=delta",
            local_constants="rho,delta,c>0_depend_only_on_(v,theta,eta)",
            heat_limit_used=False,
            parameter_uniformity_claimed=False,
            horizon_kind="existential_not_numerically_certified",
        ),
        storage_class=SubquadraticStorageClass(
            functional_domain="smooth_mean_zero_divergence_free_periodic_states",
            one_functional_independent_of_n=True,
            envelope="M_Z(R)=sup_(smooth_w:||w||_2<=R)|Z(w)|",
            finite_on_every_ball=True,
            subquadratic_condition="M_Z(R)/R^2->0_as_R->infinity",
            endpoint_radius="R_n=nu*eta*n*norm_L2(v)",
            energy_identity="norm_L2(u_n(t))<=R_n",
            endpoint_difference=("abs(Z(u_n(T_n))-Z(u_n(0)))<=2*M_Z(R_n)=o(n^2)"),
            weakest_sequence_condition="M_Z(R_n)=o(n^2)",
            quadratic_boundary_refuted=False,
            scaling_boundary=(
                "R_n^2_and_the_adverse_integral_are_both_order_n^2_so_this_family_"
                "cannot_exclude_arbitrary_O(R^2)_storage"
            ),
        ),
        no_go=DangerousSubquadraticNoGo(
            candidate_bound=(
                "integral_0^T(Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2)dt"
                "<=plus_or_minus_[Z(u(T))-Z(u(0))]"
            ),
            quantifiers=(
                "for_every_theta<201_and_fixed_eta>3/(201-theta)_then_for_every_"
                "fixed_nu,lambda1>0_fixed_finite_C0>=0_and_single_n_independent_Z_"
                "with_M_Z(R)=o(R^2)_all_sufficiently_large_positive_integers_n_"
                "violate_the_bound"
            ),
            threshold_dependence=("n0=n0(v,theta,eta,nu,lambda1,C0,Z,subquadratic_modulus)"),
            interval="T_n=c/(nu*n^2)",
            pointwise_r_bound="r(u_n(t))>=nu*eta*n^2*rho>0_on_[0,T_n]",
            dangerous_region_entire_interval=True,
            lower_bound=("integral_candidate>=c*nu*eta^2*delta*n^2-C0*c*nu*lambda1^2/n^2"),
            either_endpoint_orientation_refuted=True,
            no_differentiability_of_storage_required=True,
            result_status=("proven_from_exact_covariance_and_fixed_eta_local_continuity"),
        ),
        truth_boundary=TruthBoundary(
            exact_same_torus_joint_covariance_certified=True,
            exact_positive_source_signs_certified=True,
            fixed_eta_local_continuity_explicit=True,
            true_three_dimensional_periodic_trajectory=True,
            dangerous_region_subquadratic_storage_refuted=True,
            arbitrary_quadratic_storage_refuted=False,
            superquadratic_storage_refuted=False,
            derivative_sensitive_storage_refuted=False,
            frequency_dependent_storage_refuted=False,
            history_term_refuted=False,
            threshold_equality_refuted=False,
            theta_at_least_201_refuted=False,
            fixed_positive_physical_horizon_refuted=False,
            tao_averaged_equation_discriminator_identified=False,
            continuation_norm_controlled=False,
            global_regularity_certified=False,
            finite_time_blowup_certified=False,
            clay_problem_solved=False,
            novelty_claimed=False,
            verdict="DANGEROUS_REGION_SUBQUADRATIC_STORAGE_NO_GO_ONLY",
        ),
    )


def mathematical_digest(
    payload: PressureRiccatiDangerousSubquadraticMathematicalPayload,
) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_pressure_riccati_dangerous_subquadratic_storage_no_go() -> (
    PressureRiccatiDangerousSubquadraticStorageNoGoCertificate
):
    payload = _build_mathematical_payload()
    return PressureRiccatiDangerousSubquadraticStorageNoGoCertificate(
        **payload.model_dump(),
        schema_version="pressure-riccati-dangerous-subquadratic-storage-no-go-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def exact_positive_joint_scaling_values(
    parameters: PositiveJointScalingParameters,
) -> PositiveJointScalingValues:
    theta = parameters.theta
    eta = parameters.eta
    viscosity = parameters.viscosity
    frequency = parameters.frequency
    c0 = parameters.c0
    lambda1 = parameters.lambda1
    initial = _reconstruct_positive_initial_values()
    kinetic_energy, r, h, g = initial[0], initial[6], initial[7], initial[8]
    amplitude = viscosity * eta * frequency
    gap = eta * (Fraction(201) - theta) - 3
    physical_r = viscosity * eta * frequency**2 * r
    physical_r_squared = physical_r**2
    physical_qcal = viscosity**2 * frequency**4 * (eta**2 * h + eta * g)
    physical_candidate_margin = physical_qcal - theta * physical_r_squared
    return PositiveJointScalingValues(
        theta=ExactRational.from_fraction(theta),
        eta=ExactRational.from_fraction(eta),
        viscosity=ExactRational.from_fraction(viscosity),
        frequency=frequency,
        c0=ExactRational.from_fraction(c0),
        lambda1=ExactRational.from_fraction(lambda1),
        physical_amplitude=ExactRational.from_fraction(amplitude),
        admissibility_gap=ExactRational.from_fraction(gap),
        physical_r=ExactRational.from_fraction(physical_r),
        physical_r_positive_part_squared=ExactRational.from_fraction(physical_r_squared),
        physical_qcal=ExactRational.from_fraction(physical_qcal),
        physical_candidate_margin=ExactRational.from_fraction(physical_candidate_margin),
        integrated_margin_per_rescaled_time=ExactRational.from_fraction(
            physical_candidate_margin / (viscosity * frequency**2)
        ),
        integrated_constant_per_rescaled_time=ExactRational.from_fraction(
            c0 * viscosity * lambda1**2 / frequency**2
        ),
        kinetic_energy_per_volume=ExactRational.from_fraction(kinetic_energy * amplitude**2),
        l2_radius_squared_per_volume=ExactRational.from_fraction(2 * kinetic_energy * amplitude**2),
    )


def _sha256_path(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_source_evidence(root: Path) -> None:
    source_certificate_path = root / SOURCE_CERTIFICATE_PATH
    stored_source = kinetic.PressureRiccatiKineticStorageNoGoCertificate.model_validate_json(
        source_certificate_path.read_text()
    )
    if stored_source != _authenticated_source_packet():
        raise ValueError("stored kinetic-storage source does not match reconstruction")
    kinetic.verify_pressure_riccati_kinetic_storage_evidence_summary(
        root, root / SOURCE_SUMMARY_PATH
    )


def build_pressure_riccati_dangerous_subquadratic_evidence_summary(
    root: Path,
) -> PressureRiccatiDangerousSubquadraticEvidenceSummary:
    _verify_source_evidence(root)
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[6][1]
    stored_certificate = (
        PressureRiccatiDangerousSubquadraticStorageNoGoCertificate.model_validate_json(
            certificate_path.read_text()
        )
    )
    if stored_certificate != build_pressure_riccati_dangerous_subquadratic_storage_no_go():
        raise ValueError("stored dangerous subquadratic certificate does not match reconstruction")
    artifacts = cast(
        tuple[
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
        ],
        tuple(
            EvidenceArtifact(role=role, path=path, sha256=_sha256_path(root / path))
            for role, path in EXPECTED_EVIDENCE_ARTIFACTS
        ),
    )
    return PressureRiccatiDangerousSubquadraticEvidenceSummary(
        schema_version=("pressure-riccati-dangerous-subquadratic-storage-no-go-summary-v1"),
        scope="dangerous_region_subquadratic_endpoint_storage_no_go_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        conclusion=(
            "for_theta<201_the_dangerous_region_bound_cannot_be_repaired_by_any_"
            "fixed_endpoint_storage_with_subquadratic_L2_ball_envelope"
        ),
        next_gate=("quadratic_or_derivative_sensitive_storage_and_true_pressure_Tao_filter"),
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_pressure_riccati_dangerous_subquadratic_evidence_summary(
    root: Path,
    summary_path: Path,
) -> PressureRiccatiDangerousSubquadraticEvidenceSummary:
    stored = PressureRiccatiDangerousSubquadraticEvidenceSummary.model_validate_json(
        summary_path.read_text()
    )
    rebuilt = build_pressure_riccati_dangerous_subquadratic_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("dangerous subquadratic evidence summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(
        build_pressure_riccati_dangerous_subquadratic_storage_no_go().model_dump_json(indent=2)
        + "\n"
    )


def _write_summary(root: Path, output: Path) -> None:
    output.write_text(
        build_pressure_riccati_dangerous_subquadratic_evidence_summary(root).model_dump_json(
            indent=2
        )
        + "\n"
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
        verify_pressure_riccati_dangerous_subquadratic_evidence_summary(
            arguments.root, arguments.summary
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
